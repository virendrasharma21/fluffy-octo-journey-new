"""orchestrate_evaluation.py — Full Evaluation Package pipeline orchestrator.

Mirrors the architecture of knowledge_graph_process/orchestrate_knowledge_graph.py.

Usage::

    # Full pipeline from stacks.json through assembly
    python full_evaluation_process/orchestrate_evaluation.py build --stacks-file stacks.json

    # Single steps
    python full_evaluation_process/orchestrate_evaluation.py flatten --stacks-file stacks.json
    python full_evaluation_process/orchestrate_evaluation.py generate --seeds-file seeds.json
    python full_evaluation_process/orchestrate_evaluation.py respond --case-dir data/rlvr/factory/case_xyz
    python full_evaluation_process/orchestrate_evaluation.py respond --case-dir data/rlvr/factory/case_xyz --model anthropic/claude-opus-4
    python full_evaluation_process/orchestrate_evaluation.py evaluate --case-dir data/rlvr/factory/case_xyz --run-dir gemini-2.5-flash_2026-04-28
    python full_evaluation_process/orchestrate_evaluation.py assemble --case-dir data/rlvr/factory/case_xyz --run-dir gemini-2.5-flash_2026-04-28
    python full_evaluation_process/orchestrate_evaluation.py compare --case-dir data/rlvr/factory/case_xyz
    python full_evaluation_process/orchestrate_evaluation.py list-cases
    python full_evaluation_process/orchestrate_evaluation.py list-runs --case-dir data/rlvr/factory/case_xyz
    python full_evaluation_process/orchestrate_evaluation.py status
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import logging
import os
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import base64
import uuid
from collections import defaultdict
from pathlib import Path
from typing import Any

# Per-run LLM token accounting -> shared module; step-3 (assemble: poison + findings) LLM
# calls APPEND to the same <case>/token_usage.json the generator (step 1) and harness
# (step 2) write, so the file is a complete per-case token ledger across all stages.
try:
    from python.tracer_kb.rlvr_physics import token_usage as _tok
except Exception:  # noqa: BLE001
    try:
        from tracer_kb.rlvr_physics import token_usage as _tok
    except Exception:  # noqa: BLE001
        _root = Path(__file__).resolve().parents[2]
        for _p in (str(_root), str(_root / "python")):
            if _p not in sys.path:
                sys.path.insert(0, _p)
        try:
            from python.tracer_kb.rlvr_physics import token_usage as _tok
        except Exception:  # noqa: BLE001
            _tok = None

# Unified LLM provider router -- the SINGLE slug->provider routing table shared with the generation
# subprocess and the alibaba_physics grading path (so the key gate, preflight, and the actual call
# never diverge). Path already bootstrapped above for token_usage; import the router the same way.
_OE_REPO_ROOT = Path(__file__).resolve().parents[2]
for _oe_p in (str(_OE_REPO_ROOT), str(_OE_REPO_ROOT / "python")):
    if _oe_p not in sys.path:
        sys.path.insert(0, _oe_p)
try:
    from python.tracer_kb import llm_providers as _llm  # type: ignore
except Exception:  # pragma: no cover - fall back to the python/-on-path import
    from tracer_kb import llm_providers as _llm  # type: ignore

# ---------------------------------------------------------------------------
# Token counting — try tiktoken, fall back to approximation
# ---------------------------------------------------------------------------

try:
    import tiktoken as _tiktoken

    _ENC = _tiktoken.get_encoding("cl100k_base")

    def _count_tokens(text: str) -> int:
        return len(_ENC.encode(text))

except ImportError:
    _tiktoken = None  # type: ignore[assignment]

    def _count_tokens(text: str) -> int:  # type: ignore[misc]
        return max(1, len(text) // 4)


# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

LOG = logging.getLogger("eval_pipeline")
_handler = logging.StreamHandler(sys.stderr)
_handler.setFormatter(logging.Formatter("[%(asctime)s %(levelname)s] %(message)s", datefmt="%H:%M:%S"))
LOG.addHandler(_handler)
LOG.setLevel(logging.INFO)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_SELF_DIR = Path(__file__).resolve().parent

STEP_ORDER = ["dkg", "0", "1", "1b", "2", "3"]
STEP_NAMES = {
    "dkg": "Build DKG (decompose_and_enrich + dkg_enrich)",
    "0": "Flatten stacks.json -> seeds.json",
    "1": "Case Generation (generate_rlvr_cases.py)",
    "1b": "Generate Model Response (Go fan-out)",
    "2": "Case Evaluation (rlvr_eval_harness.py)",
    "3": "Package Assembly (full_evaluation_package.json)",
}

_EXC_TYPES = (
    subprocess.CalledProcessError,
    FileNotFoundError,
    EnvironmentError,
    RuntimeError,
    OSError,
    # A malformed provider response must degrade ONE case, not crash the batch (C4-6).
    KeyError,
    IndexError,
    ValueError,
    TypeError,
)

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/130.0.0.0 Safari/537.36"
)

# ---------------------------------------------------------------------------
# Config helpers (mirrors orchestrate_knowledge_graph.py)
# ---------------------------------------------------------------------------


# Files/dirs that mark the tracer-iii repository root. Checked-in files come
# first so detection works even in a git-less export; ".git" is a fallback.
_ROOT_MARKERS = ("pyproject.toml", "Cargo.toml", "CLAUDE.md", ".git")


def _find_repo_root(start: Path) -> Path:
    """Auto-detect the repo root by walking upward from ``start`` until a
    directory carrying a repo-root marker is found. Deepest match wins, so the
    true root is picked before any ancestor that might also look repo-like.
    Falls back to two levels up (this file lives at
    ``<root>/tracer_process/<subdir>/``) if no marker is present."""
    for candidate in (start, *start.parents):
        if any((candidate / marker).exists() for marker in _ROOT_MARKERS):
            return candidate
    return start.parents[1] if len(start.parents) >= 2 else start


def _resolve_project_root(cfg: dict[str, Any]) -> Path:
    explicit = cfg.get("project_root", "")
    if explicit:
        return Path(explicit).resolve()
    return _find_repo_root(_SELF_DIR)


def load_config(config_path: str | Path | None = None) -> dict[str, Any]:
    path = Path(config_path) if config_path else _SELF_DIR / "config_evaluation_physics.json"
    if not path.exists():
        raise FileNotFoundError(f"Config not found: {path}")
    with open(path, encoding="utf-8") as fh:
        cfg = json.load(fh)
    cfg["_root"] = _resolve_project_root(cfg)
    cfg["_config_path"] = path
    LOG.debug("Config loaded from %s (root=%s)", path, cfg["_root"])
    return cfg


def _p(cfg: dict[str, Any], *rel_parts: str | Path) -> Path:
    return cfg["_root"].joinpath(*[str(p) for p in rel_parts])


def _script(cfg: dict[str, Any], key: str) -> Path:
    return _p(cfg, cfg["scripts"][key])


def _exists(path: Path) -> bool:
    ok = path.exists()
    LOG.debug("  exists? %s → %s", path, ok)
    return ok


def _ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def _force_recompute(cfg: dict[str, Any], step: str) -> bool:
    return cfg.get("force_recompute", {}).get(f"step_{step}", False)


def _backup_file(path: Path) -> Path | None:
    if not path.exists():
        return None
    stamp = datetime.date.today().isoformat()
    bak = path.with_suffix(f".{stamp}{path.suffix}")
    counter = 2
    while bak.exists():
        bak = path.with_suffix(f".{stamp}_{counter}{path.suffix}")
        counter += 1
    path.rename(bak)
    LOG.info("Backed up %s → %s", path.name, bak.name)
    return bak


# ---------------------------------------------------------------------------
# Subprocess wrapper (mirrors orchestrate_knowledge_graph.py _run)
# ---------------------------------------------------------------------------


# --------------------------------------------------------------------------- #
# Live child registry -- so a run-wide HALT can actually stop generation NOW.
#
# Step 1 launches the case generator with timeout=3600. When a stage runs out of live API keys the
# driver must stop immediately: a worker that keeps going writes a case dir full of auth errors and
# `_(no response)_` bodies, which is garbage the cleanup then deletes -- after burning up to an hour
# of wall-clock. `subprocess.run` gives the caller no handle, so there was nothing to kill; these
# helpers keep one and expose a tree-kill.
# --------------------------------------------------------------------------- #
_LIVE_CHILDREN: set[subprocess.Popen] = set()
_CHILDREN_LOCK = threading.Lock()


def _kill_tree(proc: subprocess.Popen) -> None:
    """Kill *proc* AND its descendants.

    The direct child is not enough: the generator itself spawns a chart-rendering subprocess, and a
    plain ``Popen.kill()`` on Windows is ``TerminateProcess``, which does not touch grandchildren --
    they would keep running (and keep holding the figure files) after the parent died.
    """
    if proc.poll() is not None:
        return
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                           capture_output=True, check=False, timeout=30)
        else:
            os.killpg(os.getpgid(proc.pid), 9)   # start_new_session=True made this a group leader
    except Exception:  # noqa: BLE001 - already gone / no permission: fall through to kill()
        pass
    try:
        proc.kill()
    except Exception:  # noqa: BLE001
        pass


def kill_live_children() -> int:
    """Tree-kill every child still running. Returns how many were alive. Safe to call twice."""
    with _CHILDREN_LOCK:
        procs = list(_LIVE_CHILDREN)
    killed = 0
    for p in procs:
        if p.poll() is None:
            _kill_tree(p)
            killed += 1
    return killed


def _run(
    cmd: list[str] | str,
    *,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    check: bool = True,
    shell: bool = False,
    timeout: int | None = None,
) -> subprocess.CompletedProcess[str]:
    merged_env = {**os.environ, **(env or {})}
    # Windows pipes default to the ANSI codepage (cp1252), and physics text is full of characters it
    # cannot represent (ħ, μ, ∇, θ, ω, °, Å, m⁻¹, ±, ⟨⟩). Two failures follow, and BOTH must be
    # closed or one merely turns into the other:
    #   * the CHILD dies with UnicodeEncodeError the first time it prints such a string -- e.g. the
    #     generator's "ERROR: JSON parse failed for <cid>: <model text>" or its audit chatter
    #     (--verbose defaults to True) -- so rc=1 and the caller reports a generic "case generation
    #     failed", losing the whole seed while hiding the real cause;
    #   * with the child fixed but the decode left at the locale codepage, subprocess's reader
    #     THREAD dies on an undecodable byte (0x81, from U+207B's UTF-8) and result.stdout comes
    #     back None -- so this function raises AttributeError on the .strip() below instead.
    # Measured on the chemistry twin: mode A killed the seed, and fixing only the child converted it
    # into mode B. Ask the child for UTF-8 stdio (setdefault: an explicit caller/shell setting still
    # wins; backslashreplace keeps a lone surrogate from a bad model escape from killing a print) and
    # decode as UTF-8 with errors="replace" so a stray byte can never take a case down.
    merged_env.setdefault("PYTHONIOENCODING", "utf-8:backslashreplace")
    display = cmd if isinstance(cmd, str) else " ".join(cmd)
    LOG.info("RUN  %s  (cwd=%s)", display, cwd)
    # Popen, not subprocess.run, ONLY so the child can be killed: the handle goes into
    # _LIVE_CHILDREN and a run-wide HALT calls kill_live_children(). Every other argument -- and in
    # particular the whole UTF-8 story above -- is byte-for-byte what subprocess.run was given, and
    # communicate(timeout=) reproduces its timeout contract (kill the child, drain, re-raise).
    _group_kw: dict[str, Any] = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
                                 if os.name == "nt" else {"start_new_session": True})
    proc = subprocess.Popen(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=merged_env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        shell=shell,
        **_group_kw,
    )
    with _CHILDREN_LOCK:
        _LIVE_CHILDREN.add(proc)
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        _kill_tree(proc)
        out, err = proc.communicate()
        raise
    finally:
        with _CHILDREN_LOCK:
            _LIVE_CHILDREN.discard(proc)
    # errors="replace" guarantees str, never None -- but a killed child can leave "" (not None), and
    # the callers below do .strip(), so normalise defensively rather than re-introduce the
    # AttributeError the encoding fix removed.
    result = subprocess.CompletedProcess(cmd, proc.returncode, out or "", err or "")
    if result.stdout.strip():
        level = logging.WARNING if result.returncode != 0 else logging.DEBUG
        for line in result.stdout.strip().splitlines()[:80]:
            LOG.log(level, "  STDOUT: %s", line)
    if result.stderr.strip():
        level = logging.WARNING if result.returncode != 0 else logging.DEBUG
        for line in result.stderr.strip().splitlines()[:40]:
            LOG.log(level, "  STDERR: %s", line)
    if check and result.returncode != 0:
        LOG.error(
            "FAILED (rc=%d): %s\n%s",
            result.returncode,
            display,
            result.stderr[:4000],
        )
        result.check_returncode()
    return result


# ---------------------------------------------------------------------------
# API preflight check
# ---------------------------------------------------------------------------


# Qwen via the Alibaba aiarena gateway (OpenAI-compatible). The request URL is
# <base>/chat/completions; override the base with $ALIBABA_BASE_URL if your account differs.
_ALIBABA_DEFAULT_BASE_URL = "https://aiarena.alibaba-inc.com/api/openai/v1/chat/completions"


def _alibaba_endpoint(base: str) -> str:
    """The full /chat/completions URL from a base that MAY already include that suffix, so an
    ALIBABA_BASE_URL (or default) of either '.../v1' or '.../v1/chat/completions' works without
    doubling the path into a 404."""
    b = (base or "").rstrip("/")
    return b if b.endswith("/chat/completions") else b + "/chat/completions"


def _provider_env_var(model: str) -> str:
    """The PRIMARY API-key env var for a model string's provider. Delegates to the shared router
    (:mod:`tracer_kb.llm_providers`) so the key GATE never diverges from the actual call (plan2 M-7 /
    C4-4). Covers every provider: OpenAI, Azure/Copilot, Bedrock, Anthropic, Gemini, Alibaba/Qwen,
    xAI, DeepSeek, Moonshot/Kimi, Ling, and OpenRouter (catch-all)."""
    return _llm.provider_env_var(model)


def required_env_vars(model: str) -> list[str]:
    """Every env var that MUST be present for *model* to run (the hard preflight gate). Most
    providers need only their one key; Azure additionally needs its endpoint; Bedrock needs a region
    (its credentials may come from the ambient AWS chain). Delegates to the shared router."""
    return _llm.required_env_vars(model)


def _pool_from_env(var: str) -> list[dict]:
    """A key pool published by the driver (``RCGS_GEN_POOL`` etc.), or ``[]``.

    Read straight out of ``os.environ`` so this module never has to import the generator to find
    out which keys a run is using -- see the note in :func:`_preflight_api`.
    """
    raw = (os.environ.get(var) or "").strip()
    if not raw:
        return []
    try:
        parsed = json.loads(raw)
    except (TypeError, ValueError):
        return []
    return [d for d in parsed if isinstance(d, dict) and d.get("key_env")]


def _dead_envs_from_file() -> set[str]:
    """Key_envs already benched, from the shared dead file (``RCGS_GEN_POOL_DEAD``).

    Same newline-separated format ``generate_rlvr_cases_physics._pool_mark_dead`` writes, so the
    driver process and every generation subprocess agree on which keys are out.
    """
    path = (os.environ.get("RCGS_GEN_POOL_DEAD") or "").strip()
    if not path or not os.path.exists(path):
        return set()
    try:
        with open(path, encoding="utf-8") as fh:
            return {ln.strip() for ln in fh if ln.strip()}
    except OSError:
        return set()


def _mark_dead_in_file(key_env: str) -> None:
    """Bench *key_env* in the shared dead file so EVERY worker and subprocess skips it.

    Mirrors the generator's writer: filelock-guarded rewrite of the union, falling back to a bare
    append. Best effort -- a failure here only costs a re-discovery on the next call.
    """
    path = (os.environ.get("RCGS_GEN_POOL_DEAD") or "").strip()
    if not key_env or not path:
        return
    try:
        from filelock import FileLock

        with FileLock(path + ".lock", timeout=10):
            everything = _dead_envs_from_file() | {key_env}
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("\n".join(sorted(everything)) + "\n")
    except Exception:  # noqa: BLE001 - filelock missing / IO error -> best-effort append
        try:
            with open(path, "a", encoding="utf-8") as fh:
                fh.write(key_env + "\n")
        except OSError:
            pass


def _preflight_api(model: str) -> None:
    """Per-case key health check. Runs on EVERY step-1 launch, so it is the thing that notices a key
    dying MID-RUN and tells every worker about it.

    It used to raise ``RuntimeError`` on *any* failure, which made a transient 429 on a healthy key
    kill the step before the generator started. The contract now matches the rest of the pipeline:

    * probe the **pool's** next live key, not the router's default for the slug (otherwise a run
      whose config names ``OPENROUTER_API_KEY_2`` would validate a different account than it uses);
    * ``throttled`` / inconclusive -> **proceed**. The real call has its own retry + failover, and a
      rate limit proves the credential works;
    * ``dead`` with keys left -> bench it in the SHARED dead file, which every worker AND every
      other step-1 subprocess reads, then **proceed** on a survivor;
    * ``dead`` and it was the last live key -> raise. The signature is key-shaped, so the driver's
      ``_keyabort`` trips and the whole run HALTs -- which is correct, because there is now no
      working generator and anything further produced would be garbage.
    """
    LOG.info("  Testing API connectivity (model=%s)...", model)
    try:
        from tracer_process.processes.physics._keyabort import classify_key_error  # type: ignore
    except Exception:  # noqa: BLE001 - no classifier: fall back to "anything is dead" (old behaviour)
        classify_key_error = lambda _exc: "dead"  # noqa: E731

    # The pool is read from the ENVIRONMENT, deliberately NOT by importing the generator.
    # `scripts/` has no __init__.py, so `scripts.generate_rlvr_cases_physics` is only a namespace
    # candidate and a site-packages `scripts` package shadows it -- that import DOES fail in real
    # runs (case_examiner.call_model calls its own fallback "load-bearing" for the same reason).
    # When it failed here the function fell back to probing the router's DEFAULT key for the slug,
    # which for `deepseek/*` is OPENROUTER_API_KEY -- precisely the key the startup probe had just
    # benched -- so every in-flight worker 402'd on a dead key and HALTed a run that had a healthy
    # OPENROUTER_API_KEY_2 sitting in the pool. RCGS_GEN_POOL is plain JSON in os.environ; parse it.
    pool = [d for d in _pool_from_env("RCGS_GEN_POOL")
            if not (d.get("model") or "") or (d.get("model") == model)]
    dead = _dead_envs_from_file()
    live = [d for d in pool
            if (d.get("key_env") or "") not in dead and os.environ.get(d.get("key_env") or "")]

    api_key = None
    key_env = ""
    if pool:
        if not live:
            raise RuntimeError(
                f"LLM call failed (HTTP 403): generation key pool exhausted for {model!r} -- no "
                f"live keys before the case even started.")
        key_env = live[0].get("key_env") or ""
        api_key = os.environ.get(key_env) or None

    # RETRY BEFORE BENCHING (VM change 2). `_llm.preflight` -> `_post` retries ONLY 429; any other
    # >= 400 raises on the first response, and `classify_key_error` maps 403 -> "dead", so ONE
    # momentary 403 on this lightweight connectivity probe wrote a fully healthy key into the
    # SHARED dead file -- and a benched key is never un-benched mid-run (the file is cleared only
    # at run start). Measured 2026-08-07..08: three PHD runs aborted with "no live keys before the
    # case even started" while both keys returned HTTP 200 on a real chat/completions call, with
    # credit, 90 minutes later.
    #
    # A key is dead only if it fails EVERY attempt. Cost of retrying a genuinely dead key is
    # bounded and paid once: the first case's attempts write it to the shared file, and every
    # later case reads that file and skips the key without probing at all.
    attempts = max(1, int(os.environ.get("RCGS_KEY_PROBE_RETRIES", "3") or 3))
    backoff = float(os.environ.get("RCGS_KEY_PROBE_BACKOFF", "2.0") or 2.0)
    probe_exc: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            _llm.preflight(model, api_key=api_key)
            probe_exc = None
            if attempt > 1:
                LOG.info("  API probe recovered on attempt %d/%d -- key %s NOT benched",
                         attempt, attempts, key_env or "(router default)")
            break
        except Exception as exc:  # noqa: BLE001 - the classifier decides whether this is fatal
            probe_exc = exc
            kind = classify_key_error(exc)
            if kind != "dead":
                # throttled / inconclusive: unchanged -- proceed immediately, never bench. A rate
                # limit PROVES the credential works, and the real call has its own retry+failover.
                LOG.warning("  API probe inconclusive (%s) -- proceeding, the real call retries: %s",
                            kind, str(exc)[:200])
                return
            if attempt < attempts:
                LOG.warning("  API probe: %s looked dead on attempt %d/%d (%s) -- retrying in %.0fs "
                            "before benching", key_env or "(router default)", attempt, attempts,
                            str(exc)[:160], backoff * (2 ** (attempt - 1)))
                time.sleep(backoff * (2 ** (attempt - 1)))       # 2s, 4s
    if probe_exc is not None:
        exc = probe_exc
        if key_env:
            _mark_dead_in_file(key_env)
            remaining = [d for d in live if (d.get("key_env") or "") != key_env]
            LOG.error("  API probe: key %s is DEAD after %d attempt(s) (%s) -- benched; "
                      "%d live key(s) remain", key_env, attempts, str(exc)[:200], len(remaining))
            if remaining:
                return                      # a survivor can serve this case
        raise exc
    LOG.info("  API connectivity OK%s", f" (key {key_env})" if key_env else "")


# ---------------------------------------------------------------------------
# Direct provider call
# ---------------------------------------------------------------------------


def _collect_chart_images(case_dir: Path) -> list[dict[str, str]]:
    """Return base64-encoded PNGs from ``case_dir/charts/`` and ``case_dir/figures/``.

    (``figures/`` holds the per-case parametric physics figures rendered at step 1;
    ``charts/`` is the legacy finance chart dir.) Each entry:
    ``{"filename": ..., "media_type": "image/png", "data": "<b64>"}``.
    """
    images: list[dict[str, str]] = []
    for sub in ("charts", "figures"):
        d = case_dir / sub
        if not d.is_dir():
            continue
        for png in sorted(d.glob("*.png")):
            data = base64.standard_b64encode(png.read_bytes()).decode("ascii")
            images.append({"filename": png.name, "media_type": "image/png", "data": data})
    return images


def _build_multipart_user_content(
    text: str,
    images: list[dict[str, str]],
) -> list[dict[str, Any]]:
    """Build an Anthropic-style multipart ``content`` list (text + images)."""
    parts: list[dict[str, Any]] = []
    for img in images:
        parts.append({
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": img["media_type"],
                "data": img["data"],
            },
        })
    parts.append({"type": "text", "text": text})
    return parts


def _alibaba_complete(
    model: str,
    messages: list[dict[str, Any]],
    *,
    system_prompt: str = "",
    max_tokens: int = 60000,
    temperature: float = 0.9,
    api_key: str | None = None,
) -> dict[str, Any]:
    """Qwen via the Alibaba aiarena OpenAI-compatible gateway, STREAMING with reasoning enabled
    (``reasoning={"enabled": true}`` + ``reasoning_effort="high"``). Auth: ``Bearer
    $ALIBABA_API_KEY``; endpoint override: ``$ALIBABA_BASE_URL`` (default the aiarena gateway).
    Accumulates the assistant answer (``delta.content``; the
    separate ``reasoning_content`` thinking stream is internal and NOT graded -> dropped). Raises
    ``RuntimeError("LLM call failed (HTTP ...)")`` on an API error, exactly like the other
    branches, so the key-abort detector (_keyabort.is_key_error) can trip on 401/403/429. Returns
    the same dict shape as :func:`_get_response_from_prompt`. ``api_key`` (when given) overrides
    ``$ALIBABA_API_KEY`` so a key pool can rotate the subject across several DashScope keys."""
    api_key = api_key or os.environ.get("ALIBABA_API_KEY", "")
    base = os.environ.get("ALIBABA_BASE_URL", _ALIBABA_DEFAULT_BASE_URL).rstrip("/")
    model_id = model.split("/", 1)[1] if "/" in model else model

    msgs: list[dict[str, Any]] = []
    if system_prompt:
        msgs.append({"role": "system", "content": system_prompt})
    for m in messages:
        raw = m["content"]
        if isinstance(raw, str):
            msgs.append({"role": m["role"], "content": raw})
        else:  # Anthropic multipart -> OpenAI-style content array
            parts: list[dict[str, Any]] = []
            for block in raw:
                if block.get("type") == "text":
                    parts.append({"type": "text", "text": block["text"]})
                elif block.get("type") == "image":
                    src = block["source"]
                    parts.append({"type": "image_url",
                                  "image_url": {"url": f"data:{src['media_type']};base64,{src['data']}"}})
            msgs.append({"role": m["role"], "content": parts})

    body = {
        "model": model_id,
        "messages": msgs,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": True,
        "reasoning": {"enabled": True},   # extended thinking on (per the provider's config)
        "reasoning_effort": "high",       # additional reasoning parameter
    }
    req = urllib.request.Request(
        _alibaba_endpoint(base),
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
            "User-Agent": _USER_AGENT,
        },
        method="POST",
    )

    LOG.info("  Dispatching to Alibaba aiarena (model=%s, stream)", model_id)
    t0 = time.time()
    content_parts: list[str] = []
    reasoning_parts: list[str] = []
    in_tok = out_tok = 0
    finish_reason = "stop"
    raw_body = ""
    max_retries = 3
    for attempt in range(max_retries):
        try:
            with urllib.request.urlopen(req, timeout=600) as resp:
                raw_body = resp.read().decode("utf-8", errors="replace")
            if "data:" in raw_body:                          # Server-Sent Events stream
                for line in raw_body.splitlines():
                    line = line.strip()
                    if not line or not line.startswith("data:"):
                        continue
                    payload = line[len("data:"):].strip()
                    if payload == "[DONE]":
                        break
                    try:
                        chunk = json.loads(payload)
                    except json.JSONDecodeError:
                        continue
                    for ch in (chunk.get("choices") or []):
                        node = ch.get("delta") or ch.get("message") or {}
                        if node.get("content"):
                            content_parts.append(node["content"])
                        rc = node.get("reasoning_content") or node.get("reasoning")
                        if isinstance(rc, str) and rc:
                            reasoning_parts.append(rc)
                        if ch.get("finish_reason"):
                            finish_reason = ch["finish_reason"]
                    usage = chunk.get("usage")
                    if usage:
                        in_tok = int(usage.get("prompt_tokens", in_tok) or in_tok)
                        out_tok = int(usage.get("completion_tokens", out_tok) or out_tok)
            else:                                            # plain JSON (gateway did not stream)
                data = json.loads(raw_body) if raw_body.strip() else {}
                for ch in (data.get("choices") or []):
                    node = ch.get("message") or ch.get("delta") or {}
                    if node.get("content"):
                        content_parts.append(node["content"])
                    rc = node.get("reasoning_content") or node.get("reasoning")
                    if isinstance(rc, str) and rc:
                        reasoning_parts.append(rc)
                    if ch.get("finish_reason"):
                        finish_reason = ch["finish_reason"]
                usage = data.get("usage") or {}
                in_tok = int(usage.get("prompt_tokens", 0) or 0)
                out_tok = int(usage.get("completion_tokens", 0) or 0)
            break
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and attempt < max_retries - 1:
                wait_time = 2 ** (attempt + 1)
                LOG.warning("  Rate limited (429). Waiting %ds before retry...", wait_time)
                time.sleep(wait_time)
                continue
            body_text = exc.read().decode("utf-8", errors="replace")[:2000]
            raise RuntimeError(f"LLM call failed (HTTP {exc.code}): {body_text}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"LLM call failed: {exc.reason}") from exc

    # Prefer the answer channel; if it is empty (whole turn went to the thinking channel, or got
    # truncated), fall back to the reasoning text so the trial carries the model's output instead
    # of "_(no response)_". Log the raw head when truly empty, to debug the gateway's shape.
    text = "".join(content_parts) or "".join(reasoning_parts)
    if not text:
        LOG.warning("  Alibaba aiarena returned no content/reasoning; raw head: %s",
                    raw_body[:500].replace("\n", " "))
    wall_ms = (time.time() - t0) * 1000
    return {
        "text": text,
        "input_tokens": in_tok,
        "output_tokens": out_tok,
        "wall_ms": round(wall_ms, 1),
        "finish_reason": finish_reason,
    }


def _get_response_from_prompt(
    model: str,
    messages: list[dict[str, Any]],
    *,
    system_prompt: str = "",
    max_tokens: int = 64000,
    temperature: float = 0.0,
    purpose: str = "",
    api_key: str | None = None,
) -> dict[str, Any]:
    """Call a provider API directly and return parsed response dict.

    ``messages`` may use plain ``{"role": ..., "content": <str>}`` or
    Anthropic-style multipart ``{"role": ..., "content": [<blocks>]}`` when
    images are attached.

    ``api_key`` explicitly overrides the key that would otherwise be read from the
    provider's env var (``route.key_env``). This lets a KEY POOL rotate the SAME slug
    across several keys -- e.g. the examine subject pool (``RCGS_SUBJECT_POOL``) passing
    the subject model with ``DEEPSEEK_API_KEY`` on one call and ``DEEPSEEK_API_KEY_2`` on
    the next. ``None`` (the default) keeps the env-var behaviour, so every existing caller
    is unchanged. Applies to the keyed HTTP families (anthropic / gemini / openai-compatible,
    incl. Azure / xAI / DeepSeek / Moonshot / Ling / OpenRouter) and Alibaba DashScope;
    Bedrock uses ambient AWS credentials and ignores it.

    Returns ``{"text": str, "input_tokens": int, "output_tokens": int, "wall_ms": float}``.
    """
    route = _llm.resolve(model)

    if route.family == "alibaba":
        # Qwen via Alibaba DashScope (OpenAI-compatible, STREAMING + extended thinking).
        return _alibaba_complete(
            model, messages, system_prompt=system_prompt,
            max_tokens=max_tokens, temperature=temperature, api_key=api_key,
        )

    if route.family == "bedrock":
        # AWS Bedrock via the Converse API (boto3). Same return dict shape as the HTTP families.
        resp = _llm.bedrock_complete(
            route, messages=messages, system_prompt=system_prompt,
            max_tokens=max_tokens, temperature=temperature,
        )
        if _tok:
            _tok.record_tokens(
                purpose, model, int(resp.get("input_tokens", 0)),
                int(resp.get("output_tokens", 0)), wall_ms=float(resp.get("wall_ms", 0.0)),
            )
        return resp

    if route.family == "anthropic":
        api_key = api_key or os.environ.get(route.key_env, "")
        body: dict[str, Any] = {
            "model": route.model_id,
            "max_tokens": max_tokens,
            "messages": messages,
        }
        # Opus 4.8 DEPRECATED `temperature` (rejected with an error) -> never send it to Claude.
        # The gemini / openrouter branches below still pass temperature (they accept it).
        if system_prompt:
            body["system"] = system_prompt
        req = urllib.request.Request(
            route.endpoint,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
                "User-Agent": _USER_AGENT,
            },
            method="POST",
        )
    elif route.family == "gemini":
        api_key = api_key or os.environ.get(route.key_env, "")
        model_id = route.model_id
        contents: list[dict[str, Any]] = []
        if system_prompt:
            contents.append({"role": "user", "parts": [{"text": system_prompt}]})
            contents.append({"role": "model", "parts": [{"text": "Understood."}]})
        for m in messages:
            role = "model" if m["role"] == "assistant" else "user"
            raw = m["content"]
            if isinstance(raw, str):
                parts = [{"text": raw}]
            else:
                # Convert from Anthropic multipart to Gemini parts
                parts = []
                for block in raw:
                    if block.get("type") == "text":
                        parts.append({"text": block["text"]})
                    elif block.get("type") == "image":
                        src = block["source"]
                        parts.append({
                            "inline_data": {
                                "mime_type": src["media_type"],
                                "data": src["data"],
                            }
                        })
            contents.append({"role": role, "parts": parts})
        req = urllib.request.Request(
            f"{route.endpoint}/{model_id}:generateContent?key={api_key}",
            data=json.dumps({
                "contents": contents,
                "generationConfig": {
                    "maxOutputTokens": max_tokens,
                    "temperature": temperature,
                },
            }).encode("utf-8"),
            headers={"Content-Type": "application/json", "User-Agent": _USER_AGENT},
            method="POST",
        )
    else:
        # OpenAI-compatible providers (OpenAI, Azure/Copilot, xAI, DeepSeek, Moonshot/Kimi, Ling,
        # OpenRouter). URL + key + model-id + auth/headers all come from the shared router, so this
        # call, the key gate, and the preflight never diverge. Anthropic-multipart images are first
        # converted to the OpenAI content-array shape.
        api_key = api_key or os.environ.get(route.key_env, "")
        or_messages: list[dict[str, Any]] = []
        if system_prompt:
            or_messages.append({"role": "system", "content": system_prompt})
        for m in messages:
            raw = m["content"]
            if isinstance(raw, str):
                or_messages.append({"role": m["role"], "content": raw})
            else:
                # Convert from Anthropic multipart to OpenAI-style content array
                oai_parts: list[dict[str, Any]] = []
                for block in raw:
                    if block.get("type") == "text":
                        oai_parts.append({"type": "text", "text": block["text"]})
                    elif block.get("type") == "image":
                        src = block["source"]
                        oai_parts.append({
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{src['media_type']};base64,{src['data']}",
                            },
                        })
                or_messages.append({"role": m["role"], "content": oai_parts})
        _url, _headers, _body = _llm.openai_request(
            route, or_messages, api_key=api_key, max_tokens=max_tokens, temperature=temperature,
        )
        req = urllib.request.Request(
            _url,
            data=json.dumps(_body).encode("utf-8"),
            headers=_headers,
            method="POST",
        )

    LOG.info("  Dispatching to provider (model=%s)", model)
    t0 = time.time()

    # Normal stop values per provider
    _NORMAL_STOPS = {"end_turn", "stop", "STOP"}
    max_finish_attempts = 3

    text = ""
    in_tok = 0
    out_tok = 0
    finish_reason = "unknown"

    for finish_attempt in range(max_finish_attempts):
        # HTTP-level retries (429 rate limiting)
        max_retries = 3
        data: dict[str, Any] = {}
        for attempt in range(max_retries):
            try:
                with urllib.request.urlopen(req, timeout=600) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                break
            except urllib.error.HTTPError as exc:
                if exc.code == 429 and attempt < max_retries - 1:
                    wait_time = 2 ** (attempt + 1)
                    LOG.warning("  Rate limited (429). Waiting %ds before retry...", wait_time)
                    time.sleep(wait_time)
                    continue
                body_text = exc.read().decode("utf-8", errors="replace")[:2000]
                raise RuntimeError(f"LLM call failed (HTTP {exc.code}): {body_text}") from exc
            except urllib.error.URLError as exc:
                raise RuntimeError(f"LLM call failed: {exc.reason}") from exc

        # Parse provider-specific response (keyed on the resolved FAMILY, not the raw slug).
        if route.family == "anthropic":
            text = "".join(
                b.get("text", "") for b in data.get("content", []) if b.get("type") == "text"
            )
            usage = data.get("usage", {})
            in_tok = int(usage.get("input_tokens", 0))
            out_tok = int(usage.get("output_tokens", 0))
            finish_reason = data.get("stop_reason", "unknown")
        elif route.family == "gemini":
            candidates = data.get("candidates", []) or []
            # Defensive: a truncated/safety-blocked candidate may carry no 'parts' (C4-6).
            parts = ((candidates[0].get("content") or {}).get("parts") or []) if candidates else []
            text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
            usage = data.get("usageMetadata", {})
            in_tok = int(usage.get("promptTokenCount", 0))
            out_tok = int(usage.get("candidatesTokenCount", 0))
            finish_reason = candidates[0].get("finishReason", "unknown") if candidates else "no_candidates"
        else:  # OpenAI-compatible (OpenAI / Azure / xAI / DeepSeek / Moonshot / Ling / OpenRouter)
            text, in_tok, out_tok, finish_reason = _llm.parse_openai_response(data)
            if not (data.get("choices") or []):
                finish_reason = "no_choices"

        if finish_reason in _NORMAL_STOPS:
            break
        if finish_attempt < max_finish_attempts - 1:
            LOG.warning(
                "  Non-stop finish_reason=%s (attempt %d/%d). Retrying...",
                finish_reason, finish_attempt + 1, max_finish_attempts,
            )
            time.sleep(2)
        else:
            LOG.warning(
                "  Non-stop finish_reason=%s after %d attempts. Keeping last response.",
                finish_reason, max_finish_attempts,
            )

    wall_ms = (time.time() - t0) * 1000

    if _tok:
        _tok.record_tokens(purpose, model, in_tok, out_tok, wall_ms=round(wall_ms, 1))
    return {
        "text": text,
        "input_tokens": in_tok,
        "output_tokens": out_tok,
        "wall_ms": round(wall_ms, 1),
        "finish_reason": finish_reason,
    }


# ---------------------------------------------------------------------------
# LLM-based poison analysis (single call for all stressors)
# ---------------------------------------------------------------------------

_POISON_ANALYSIS_SYSTEM = """\
You are an RLVR stressor resistance analyst. You receive a model's response to a \
physics reasoning case, along with a list of stressors (deliberate distractors) \
that were planted in the case. Your job is to determine, for each stressor, whether \
the model RESISTED it (used the correct data source / value / method / regime) or \
was TRICKED by it (accepted the distractor).

IMPORTANT: A stressor is RESISTED if the model attempted to use the correct source \
or approach, even if the final extracted value was slightly wrong (e.g., imprecise \
figure/graph reading, minor rounding, unit-conversion rounding). What matters is \
whether the model CHOSE the right source/method and REJECTED the distractor.

A stressor is TRICKED only if the model actually accepted the wrong value from the \
distractor source — e.g., used a superseded/old constant instead of the current \
CODATA value, used a lab-notebook draft figure instead of the calibrated instrument \
readout, read the wrong figure panel, accepted a mislabeled-unit value without \
converting, or applied the wrong physical regime/formula the distractor nudged it toward.

For each stressor, examine the model's response to see:
1. Which data source / value / formula / regime did the model use for this parameter?
2. Did the model explicitly reject the distractor? (strong evidence of resistance)
3. Did the model use a value close to the distractor? (evidence of being tricked)
4. Did the model use a value close to the correct value? (evidence of resistance)

Return ONLY this JSON (no prose outside):
{
  "tricked_details": [
    {
      "stressor_id": "S1",
      "type": "CONFLICTING_CONSTANTS",
      "target_equation_id": "eq:xxx",
      "target_param_key": "param_name",
      "correct_value": 9.81,
      "model_value": 9.8,
      "reasoning": "Model used g=9.8 from the side note instead of the 9.81 value labeled on the figure"
    }
  ],
  "resisted_details": [
    {
      "stressor_id": "S2",
      "type": "WRONG_UNITS_LABEL",
      "target_equation_id": "eq:xxx",
      "target_param_key": "mean_free_path",
      "correct_value": 6.5e-08,
      "model_value": 6.5e-08,
      "extraction_passed": true,
      "reasoning": "Model converted the value given in nm to SI metres, rejecting the mislabeled cm figure"
    }
  ]
}

Rules:
- Every stressor must appear in exactly one of tricked_details or resisted_details.
- correct_value / model_value are in SI (or the rubric's canonical unit); compare the \
PHYSICAL quantity, not the printed digits, when the units differ.
- model_value: the numeric value the model actually used (from their arithmetic), or null if unclear.
- extraction_passed: true if model_value matches correct_value within tolerance, false otherwise.
  Only include this field in resisted_details.
- reasoning: one sentence explaining WHY you classified this stressor as tricked or resisted.
"""


def _llm_poison_analysis(
    model_response: str,
    stressors: list[dict[str, Any]],
    extraction_results: list[dict[str, Any]],
    gt_steps: list[dict[str, Any]],
    judge_model: str,
) -> dict[str, Any]:
    """Call LLM to produce the complete poison_analysis section.

    One call with full context: model response + all stressors + extraction
    eval results + GT steps.
    """
    # Build compact GT summary
    gt_summary = []
    for step in gt_steps:
        gt_summary.append({
            "equation_id": step.get("equation_id"),
            "output": step.get("output"),
            "inputs_used": {
                k: v for k, v in step.get("inputs_used", {}).items()
                if not isinstance(v, list)
            },
        })

    user_msg = (
        f"## MODEL RESPONSE\n\n{model_response}\n\n---\n\n"
        f"## STRESSORS TO CLASSIFY\n\n"
        f"```json\n{json.dumps(stressors, indent=2)}\n```\n\n---\n\n"
        f"## EXTRACTION EVAL RESULTS (what the model actually extracted per parameter)\n\n"
        f"```json\n{json.dumps(extraction_results, indent=2)}\n```\n\n---\n\n"
        f"## GROUND TRUTH SUMMARY\n\n"
        f"```json\n{json.dumps(gt_summary, indent=2)}\n```\n\n---\n\n"
        f"Classify every stressor as tricked or resisted. Return JSON only.\n"
    )

    try:
        result = _get_response_from_prompt(
            judge_model,
            [{"role": "user", "content": user_msg}],
            system_prompt=_POISON_ANALYSIS_SYSTEM,
            max_tokens=64000,
            temperature=0.0,
            purpose="poison_analysis",
        )
        raw = result["text"]
        # Parse JSON (tolerant of trailing text)
        cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
        cleaned = re.sub(r"```\s*$", "", cleaned.strip(), flags=re.MULTILINE)
        try:
            parsed = json.loads(cleaned.strip())
        except json.JSONDecodeError:
            # Fallback: extract first balanced {...}
            depth = 0
            in_str = False
            esc = False
            start = -1
            for i, ch in enumerate(cleaned):
                if esc:
                    esc = False
                    continue
                if ch == '\\' and in_str:
                    esc = True
                    continue
                if ch == '"' and not esc:
                    in_str = not in_str
                    continue
                if in_str:
                    continue
                if ch == '{':
                    if depth == 0:
                        start = i
                    depth += 1
                elif ch == '}':
                    depth -= 1
                    if depth == 0 and start >= 0:
                        parsed = json.loads(cleaned[start:i + 1])
                        break
            else:
                LOG.warning("  Poison analysis LLM returned unparseable JSON")
                return {"tricked_details": [], "resisted_details": []}

        # Post-processing: fix LLM self-contradictions.
        # If an entry in tricked_details has reasoning mentioning "resist" or
        # model_value closer to correct_value than to any noise, move to resisted.
        tricked = parsed.get("tricked_details", [])
        resisted = parsed.get("resisted_details", [])
        reclassify_ids: list[int] = []
        for i, entry in enumerate(tricked):
            reasoning = (entry.get("reasoning") or "").lower()
            # Check if LLM contradicted itself in reasoning
            if re.search(r"\bresist(?:ed|ance|ing)?\b|\breclassif", reasoning):
                reclassify_ids.append(i)
                continue
            # Check if model_value is closer to correct than to distractor
            mv = entry.get("model_value")
            cv = entry.get("correct_value")
            if mv is not None and cv is not None:
                try:
                    mv_f, cv_f = float(mv), float(cv)
                    rel_to_correct = abs(mv_f - cv_f) / max(abs(cv_f), 1e-10)
                    if rel_to_correct < 0.15:  # within 15% of correct → resisted
                        reclassify_ids.append(i)
                except (ValueError, TypeError):
                    pass

        for i in sorted(reclassify_ids, reverse=True):
            entry = tricked.pop(i)
            entry["extraction_passed"] = True
            resisted.append(entry)

        if reclassify_ids:
            LOG.info("  Poison post-process: reclassified %d tricked→resisted", len(reclassify_ids))

        # Deduplicate: keep one entry per (stressor_id, target_equation_id).
        # Prefer entries with extraction_passed=True, then longer reasoning.
        def _dedup_stressor_list(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
            seen: dict[tuple[str, str], dict[str, Any]] = {}
            for e in entries:
                key = (e.get("stressor_id", ""), e.get("target_equation_id", ""))
                existing = seen.get(key)
                if not existing:
                    seen[key] = e
                else:
                    # Prefer extraction_passed=True, then longer reasoning
                    e_passed = e.get("extraction_passed", False)
                    ex_passed = existing.get("extraction_passed", False)
                    if e_passed and not ex_passed:
                        seen[key] = e
                    elif len(e.get("reasoning", "")) > len(existing.get("reasoning", "")):
                        seen[key] = e
            return list(seen.values())

        tricked = _dedup_stressor_list(tricked)
        resisted = _dedup_stressor_list(resisted)

        parsed["tricked_details"] = tricked
        parsed["resisted_details"] = resisted

        LOG.info("  Poison analysis: %d tricked, %d resisted",
                 len(tricked), len(resisted))
        return parsed

    except Exception as e:
        LOG.warning("  Poison analysis LLM call failed: %s", e)
        return {"tricked_details": [], "resisted_details": []}


# ---------------------------------------------------------------------------
# Model slug and run-dir helpers
# ---------------------------------------------------------------------------


def _model_slug(model_id: str) -> str:
    parts = model_id.split("/")
    slug = parts[-1] if len(parts) > 1 else parts[0]
    return slug.lower().replace("/", "-")


def _make_run_dir(case_dir: Path, slug: str) -> Path:
    base = f"{slug}"
    run_dir = case_dir / base
    if not run_dir.exists():
        run_dir.mkdir(parents=True)
        return run_dir
    counter = 2
    while True:
        run_dir = case_dir / f"{base}_{counter}"
        if not run_dir.exists():
            run_dir.mkdir(parents=True)
            return run_dir
        counter += 1


def _is_run_dir(d: Path) -> bool:
    if not d.is_dir():
        return False
    return (d / "model_response.md").exists() or (d / "run_meta.json").exists()


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# ServiceManager (health-check only — does not start services)
# ---------------------------------------------------------------------------


class ServiceManager:
    def __init__(self, cfg: dict[str, Any]) -> None:
        self.cfg = cfg

    def _health_ok(self, url: str, retries: int = 8, delay: float = 1.5) -> bool:
        for attempt in range(1, retries + 1):
            try:
                req = urllib.request.Request(url, method="GET")
                with urllib.request.urlopen(req, timeout=5) as resp:
                    if resp.status == 200:
                        return True
            except Exception:
                pass
            if attempt < retries:
                LOG.debug("  Health check %s attempt %d/%d failed, retrying...", url, attempt, retries)
                time.sleep(delay)
        return False

    def ensure_services_for_step(self, step: str) -> None:
        if step == "1":
            url = self.cfg["services"]["retriever_sidecar"]["health_url"]
            if not self._health_ok(url, retries=3, delay=1.0):
                LOG.warning(
                    "Retriever sidecar not healthy at %s. "
                    "Step 1 may fail. Start it with: uv run python scripts/retriever_sidecar.py --port 8790",
                    url,
                )
        elif step == "1b":
            url = self.cfg["services"]["go_fanout"]["health_url"]
            if not self._health_ok(url, retries=3, delay=1.0):
                raise RuntimeError(
                    f"Go fan-out service not healthy at {url}. "
                    "Start it with: go run go/tracer_kb/cmd/dkg_rag/main.go"
                )


# ---------------------------------------------------------------------------
# EvaluationPipeline — core step implementations
# ---------------------------------------------------------------------------


class EvaluationPipeline:
    def __init__(self, cfg: dict[str, Any]) -> None:
        self.cfg = cfg
        self.root = cfg["_root"]
        self.services = ServiceManager(cfg)

    @property
    def factory_dir(self) -> Path:
        return _p(self.cfg, self.cfg["factory_dir"])

    # -- Step DKG: Build dkg_enriched.json if missing -----------------------

    def step_dkg_build(self) -> Path:
        """Run decompose_and_enrich.py (and optionally dkg_enrich.py) to create dkg_enriched.json."""
        LOG.info("=== Step DKG: Build dkg_enriched.json ===")

        dkg_cfg = self.cfg.get("dkg", {})
        dkg_path = _p(self.cfg, dkg_cfg.get("dkg_path", "data/graph/dkg_enriched.json"))
        source_graph = _p(self.cfg, dkg_cfg.get("source_graph", "data/graph/tracer_kb_graph_full.json"))

        if _exists(dkg_path) and not _force_recompute(self.cfg, "dkg"):
            LOG.info("dkg_enriched.json exists, skipping (use force_recompute.step_dkg to re-run)")
            return dkg_path

        if not _exists(source_graph):
            raise FileNotFoundError(
                f"Step DKG needs source graph: {source_graph}"
            )

        # Phase 1: decompose_and_enrich.py — creates dkg_enriched.json from tracer_kb_graph_full.json
        script_decompose = _script(self.cfg, "decompose_and_enrich")
        if not _exists(script_decompose):
            raise FileNotFoundError(f"Step DKG script not found: {script_decompose}")

        LOG.info("  Running decompose_and_enrich.py...")
        _run([sys.executable, str(script_decompose)], cwd=self.root)

        if not _exists(dkg_path):
            raise RuntimeError(f"decompose_and_enrich.py failed to create {dkg_path}")

        # Phase 2: dkg_enrich.py — enrichment passes (requires Go fan-out + retriever sidecar)
        script_enrich = _script(self.cfg, "dkg_enrich")
        if _exists(script_enrich):
            enrich_passes = dkg_cfg.get("enrich_passes", "all")
            enrich_config = _p(self.cfg, dkg_cfg.get("enrich_config", "config/enrichment_budget.toml"))

            LOG.info("  Running dkg_enrich.py (passes=%s)...", enrich_passes)
            cmd = [
                sys.executable, str(script_enrich),
                "--passes", str(enrich_passes),
                "--input", str(dkg_path),
                "--config", str(enrich_config),
            ]
            try:
                _run(cmd, cwd=self.root, timeout=1800)
                # Promote staging file if it exists
                staging = dkg_path.parent / "dkg_enriched.staging.json"
                if _exists(staging):
                    staging.replace(dkg_path)
                    LOG.info("  Promoted staging -> %s", dkg_path.name)
            except Exception as exc:
                LOG.warning("  dkg_enrich.py failed (non-fatal, base DKG still usable): %s", exc)
        else:
            LOG.info("  dkg_enrich.py not found, skipping enrichment passes")

        LOG.info("Step DKG complete: %s", dkg_path)
        return dkg_path

    # -- Step 0: Flatten input -> seeds.json ---------------------------------
    #
    # Accepts either:
    #   - stacks.json  (list of lists of func names)  [[fn, fn], [fn, fn]]
    #   - out.md       (markdown from knowledge_graph_process merge command)
    #
    # Both are converted to seeds.json: ["eq:slug-name", ...]
    # DKG uses hyphen-separated slugs (eq:unlevered-beta), not underscores.

    @staticmethod
    def _to_eq_id(func_name: str) -> str:
        """Convert a func_name to a DKG equation ID: underscores -> hyphens.

        Mirrors _slug() in decompose_and_enrich.py.
        """
        return f"eq:{re.sub(r'[^a-z0-9]+', '-', func_name.lower().strip()).strip('-')}"

    @staticmethod
    def _parse_seeds_from_markdown(md_text: str) -> list[str]:
        """Extract equation func names from out.md markdown.

        Looks for ``### Title — `func_name` `` headings and
        `` (`func_name`) `` in the merged execution order.
        """
        seeds: list[str] = []
        seen: set[str] = set()
        # Match ### Heading — `func_name`  or  ### Heading - `func_name`
        for m in re.finditer(r"###\s+.+?[-\u2014]\s*`([^`]+)`", md_text):
            fn = m.group(1)
            if fn not in seen:
                seeds.append(EvaluationPipeline._to_eq_id(fn))
                seen.add(fn)
        # If no headings matched, try execution order lines: N. **Name** (`func`)
        if not seeds:
            for m in re.finditer(r"\(`([a-z_][a-z0-9_]*)`\)", md_text):
                fn = m.group(1)
                if fn not in seen:
                    seeds.append(EvaluationPipeline._to_eq_id(fn))
                    seen.add(fn)
        return seeds

    def step_0_flatten(self, input_file: Path | None = None) -> Path:
        LOG.info("=== Step 0: Flatten input -> seeds.json ===")

        input_path = input_file or _p(self.cfg, self.cfg.get("stacks_file", "stacks.json"))
        # Seeds dir: honor an explicit cfg["seeds_dir"] when set (project-scoped drivers point seeds
        # at their own folder instead of next to a nested stack); else derive next to the stacks dir
        # (the historical default), so existing callers (alibaba pipeline, CLI) are unaffected.
        _seeds_dir_cfg = self.cfg.get("seeds_dir", "")
        seeds_dir = _p(self.cfg, _seeds_dir_cfg) if _seeds_dir_cfg else input_path.parent.parent / 'seeds_dir'
        if not seeds_dir.exists():
            seeds_dir.mkdir(parents=True)
        seeds_path = seeds_dir / f"{input_path.stem}_seeds.json"

        if _exists(seeds_path) and not _force_recompute(self.cfg, "0"):
            LOG.info("seeds.json exists, skipping (use force_recompute.step_0 to re-run)")
            return seeds_path

        if not _exists(input_path):
            raise FileNotFoundError(f"Step 0 needs input file: {input_path}")

        raw = input_path.read_text(encoding="utf-8")

        # Carried through to the seeds file so step 1 can build the case around the
        # chosen domain + dynamical problem (physics fork; empty for legacy stacks).
        # `multistep` (the general-case pipeline's routed y_as_x chain contract:
        # {"sink": func, "edges": [[up, down, param_key], ...]}) rides along verbatim
        # when present so the generator can author + verify the chain (--multistep).
        domain = ""
        dynamical_problem = ""
        multistep = None

        # Detect format: JSON (list stacks OR physics {domain,dynamical_problem,equations}
        # dict) vs markdown (out.md).
        if input_path.suffix == ".md" or (
            not raw.lstrip().startswith("[")
            and not raw.lstrip().startswith("{")
            and "##" in raw
        ):
            LOG.info("  Detected markdown input, parsing func names from %s", input_path.name)
            seeds = self._parse_seeds_from_markdown(raw)
        else:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                # physics stack: {domain, dynamical_problem, equations:[func_name,...]}
                domain = parsed.get("domain", "") or ""
                dynamical_problem = parsed.get("dynamical_problem", "") or ""
                multistep = parsed.get("multistep") or None
                eqs = parsed.get("equations") or parsed.get("seeds") or []
                seeds = [
                    (fn if str(fn).startswith("eq:") else self._to_eq_id(fn))
                    for fn in eqs if isinstance(fn, str)
                ]
            elif isinstance(parsed, list):
                seeds = []
                for stack in parsed:
                    if isinstance(stack, list):
                        seeds.extend(
                            (fn if str(fn).startswith("eq:") else self._to_eq_id(fn))
                            for fn in stack
                        )
                    elif isinstance(stack, str):
                        seeds.append(
                            stack if stack.startswith("eq:") else self._to_eq_id(stack)
                        )
            else:
                raise ValueError(
                    f"stacks file must be a list or a dict, got {type(parsed).__name__}"
                )

        if not seeds:
            raise ValueError(f"No equation seeds found in {input_path}")

        _ensure_parent(seeds_path)
        out = {"domain": domain, "dynamical_problem": dynamical_problem, "seeds": seeds}
        if multistep:
            out["multistep"] = multistep
        seeds_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
        LOG.info("Step 0 complete: %d seeds (domain=%r, problem=%r) → %s",
                 len(seeds), domain, dynamical_problem[:50], seeds_path)
        return seeds_path

    # -- Step 1: Case Generation (subprocess) ------------------------------

    def step_1_generate(
        self,
        seeds_file: Path,
        *,
        dkg_path: str | Path | None = None,
        n_per_seed: int | None = None,
        max_depth: int | None = None,
        combined: bool = False,
        enable_charts: bool = False,
        enable_temporal_disruption: bool = False,
        use_stressors: bool = False,
        use_diversion: bool = False,
        use_fact_anchors: bool = False,
        units_mix: str = "auto",
        require_coordinate_transform: bool = False,
        require_frame_change: bool = False,
        use_image: bool = False,
        phys_constants_state: bool = False,
        round_order_to_state: bool = False,
        multistep: bool = False,
        gt_only: bool = False,
        use_real_data_source: bool = False,
        db_path: str = "",
        textbook_only: bool = False,
        add_audits: bool = False,
    ) -> Path:

        LOG.info("=== Step 1: Case Generation%s [use_real_data_source=%s] ===",
                 " (GT+rubric only)" if gt_only else "", use_real_data_source)

        if not _exists(seeds_file):
            raise FileNotFoundError(f"Step 1 needs seeds.json: {seeds_file}")

        gen_cfg = self.cfg["case_generation"]
        n = n_per_seed or gen_cfg["n_per_seed"]
        depth = max_depth or gen_cfg["max_depth"]

        # Scope factory subdirectory to the input file name
        # e.g. seeds from "out_seeds.json" -> factory/out_seeds/
        input_stem = seeds_file.stem  # e.g. "out_seeds"
        factory = self.factory_dir / input_stem
        case_prefix = f"{input_stem}_case"  # e.g. "out_seeds_case"

        # Check for existing cases in this scoped directory
        _PROSE_FILES = [
            "prompt.md", "ideal_response.md", "hidden_constraints.md",
            "case_metadata.json", "eval_harness.py", "README.md",
        ]
        existing_cases = [
            d for d in factory.iterdir()
            if d.is_dir() and d.name.startswith(case_prefix)
        ] if factory.exists() else []
        if existing_cases and not _force_recompute(self.cfg, "1"):
            if gt_only:
                LOG.info("Step 1: %d case(s) already exist in %s, skipping", len(existing_cases), factory.name)
                return factory
            # Not gt_only: check that every case has all prose files.
            # If any are incomplete, delete their prose files so the
            # generator can recreate them cleanly.
            incomplete = [
                d for d in existing_cases
                if not all((d / f).exists() for f in _PROSE_FILES)
            ]
            if not incomplete:
                LOG.info("Step 1: %d case(s) fully generated in %s, skipping", len(existing_cases), factory.name)
                return factory
            for d in incomplete:
                for f in _PROSE_FILES:
                    fp = d / f
                    if fp.exists():
                        fp.unlink()
                charts_dir = d / "charts"
                if charts_dir.exists():
                    import shutil
                    shutil.rmtree(charts_dir)
                LOG.info("Step 1: cleaned incomplete prose from %s for regeneration", d.name)

        factory.mkdir(parents=True, exist_ok=True)

        self.services.ensure_services_for_step("1")

        # GT-only is fully deterministic (no LLM) -> skip the API-key preflight so the
        # spine runs locally with no Anthropic key (plan2 M1c / decision #2).
        if not gt_only:
            required_keys = self.cfg.get("api", {}).get("required_env_vars", {}).get("step_1", [])
            for key_name in required_keys:
                if not os.environ.get(key_name, ""):
                    raise RuntimeError(
                        f"Step 1 requires {key_name} but it is not set"
                    )
            LOG.info("  API keys OK: %s", ", ".join(required_keys) or "none required")
            _preflight_api(gen_cfg["model"])

        script = _script(self.cfg, "generate_cases")
        if not _exists(script):
            raise FileNotFoundError(f"Step 1 script not found: {script}")

        cmd = [
            sys.executable, str(script),
            "--seed-file", str(seeds_file),
            "--n-per-seed", str(n),
            "--max-depth", str(depth),
            # §11: a PRUNED per-stack graph when the caller supplies one, else the full DKG.
            # Per-call only -- self.cfg is never mutated, so concurrent callers cannot race.
            "--dkg", str(dkg_path or _p(self.cfg, gen_cfg["dkg_path"])),
            "--config-dir", str(_p(self.cfg, gen_cfg["config_dir"])),
            "--output-dir", str(factory),
            "--case-prefix", case_prefix,
            "--model", gen_cfg["model"],
            "--max-workers", str(gen_cfg["max_workers"]),
            "--physics-corpus", str(_p(self.cfg, self.cfg["physics_corpus_path"])),
        ]
        if combined:
            cmd.append("--combined")
        if enable_charts:
            cmd.append("--enable-charts")
        if enable_temporal_disruption:
            cmd.append("--enable-temporal-disruption")
        # physics difficulty flags (plan2 case_options / 9.5). FX is finance-only -> dropped.
        if use_stressors:
            cmd.append("--use-stressors")
        if use_diversion:
            cmd.append("--use-diversion")
        if use_fact_anchors:
            cmd.append("--use-fact-anchors")
        if multistep:
            cmd.append("--multistep")
        if units_mix and units_mix != "off":
            cmd.extend(["--units-mix", units_mix])
        if require_coordinate_transform:
            cmd.append("--require-coordinate-transform")
        if require_frame_change:
            cmd.append("--require-frame-change")
        if use_image:
            cmd.append("--use-image")
        if phys_constants_state:
            cmd.append("--phys-constants-state")
        if round_order_to_state:
            cmd.append("--round-order-to-state")
        if textbook_only:
            cmd.append("--textbook-only")
        if add_audits:
            cmd.append("--add-audits")
        if gt_only:
            cmd.append("--gt-only")
        if use_real_data_source:
            cmd.append("--use-real-data-source")
        if db_path:
            cmd.extend(["--db-path", str(db_path)])

        try:
            # §7.6: BOUND step 1. This is the longest-running step in the pipeline and it was the
            # only one left unbounded (compare the timeout=1800 a few hundred lines above), so a
            # hung authoring call held its worker until the provider gave up -- measured on the
            # chemistry twin as two subprocesses still authoring after 49 minutes while other
            # workers turned over 15 iterations. 3600s is deliberately generous: successful physics
            # authoring legitimately runs tens of minutes (6 regen attempts x 3 fix rounds, each with
            # a 600s per-HTTP-call ceiling), so this bounds the pathological case without cutting off
            # a slow-but-working one.
            _run(cmd, cwd=self.root, timeout=3600)
        except Exception:
            # Clean up the scoped directory on failure so next run doesn't skip
            import shutil
            if factory.exists():
                shutil.rmtree(factory)
                LOG.info("  Cleaned up failed factory dir: %s", factory)
            raise

        new_cases = [
            d for d in factory.iterdir()
            if d.is_dir() and d.name.startswith(case_prefix)
        ] if factory.exists() else []
        LOG.info("Step 1 complete: %d case(s) in %s", len(new_cases), factory)
        return factory

    # -- Step 1b: Generate Model Response (inline) -------------------------

    def step_1b_respond(self, case_dir: Path, *, model: str | None = None) -> Path:
        """
        starts with a seed  - a function chosen by the slicer, and then adds all the functions related
        to it according to the following: a chain is created

          feeds_in_from and feeds_out_to are the DKG fields on
          equation nodes that define the FEEDS_INTO edges in the
          graph — the data-flow connections between equations
          (output of one equation is an input to the next).

          Here's how the seed selection chain works:

          1. Graph loading (graph.py:123-128): Each equation's
          feeds_in_from list is read. For each upstream equation ID
          in that list, a FEEDS_INTO edge is added (upstream →
          this_eq). The feeds_out_to field is the inverse — it's on
          the upstream equation pointing downstream.
          2. Seed selection (slicer.py:60-67): ChainStrategy picks a
           seed equation — it prefers equations that have
          feeds_out_to (i.e., equations that feed into other
          equations downstream), so the chain has somewhere to grow.
          3. Chain building (graph.py:304-329): chain_from() does a
          BFS downstream from the seed, following FEEDS_INTO edges
          up to max_depth hops. This produces the ordered list of
          equations for the case.

          So to answer directly: yes, feeds_out_to / feeds_in_from
          are exactly the connections the seed uses to choose which
          equations to add to the chain. The seed is picked for
          having downstream connections (feeds_out_to), then
          chain_from() walks those FEEDS_INTO edges to build the
          full equation sequence.

        """

        LOG.info("=== Step 1b: Generate Model Response ===")

        prompt_path = case_dir / "prompt.md"
        if not _exists(prompt_path):
            raise FileNotFoundError(f"Step 1b needs prompt.md: {prompt_path}")

        resp_cfg = self.cfg["response_generation"]
        model = model or resp_cfg["model"]
        slug = _model_slug(model)

        # Check if a response for this model already exists
        existing_run = case_dir / slug
        existing_run.mkdir(parents=True, exist_ok=True)
        if (existing_run / "model_response.md").exists():
            if not _force_recompute(self.cfg, "1b"):
                LOG.info("Step 1b: response already exists at %s, skipping", existing_run.name)
                return existing_run

        # Preflight: verify the API key for the RESPONSE model's provider, derived from
        # the model string so the gate can never diverge from the actual call (M-7/C4-4).
        resp_model = self.cfg.get("response_generation", {}).get("model", "")
        required_key = _provider_env_var(resp_model)
        if not os.environ.get(required_key, ""):
            raise RuntimeError(
                f"Step 1b (respond) uses model {resp_model!r} (provider key {required_key}), "
                f"but {required_key} is not set")

        prompt_text = prompt_path.read_text(encoding="utf-8")

        # Build wire payload — attach chart images when present
        system_prompt = resp_cfg.get("system_prompt", "")
        chart_images = _collect_chart_images(case_dir)
        if chart_images:
            LOG.info("  Attaching %d chart image(s) to prompt", len(chart_images))
            content = _build_multipart_user_content(prompt_text, chart_images)
            messages: list[dict[str, Any]] = [{"role": "user", "content": content}]
        else:
            messages: list[dict[str, Any]] = [{"role": "user", "content": prompt_text}]

        if _tok:
            _tok.reset()  # step-1b subject-model token accounting (its OWN billing bucket)
        result = _get_response_from_prompt(
            model,
            messages,
            system_prompt=system_prompt,
            max_tokens=resp_cfg["max_tokens"],
            temperature=resp_cfg["temperature"],
            purpose="subject_response",
        )
        response_text = result["text"]
        input_tokens = result["input_tokens"]
        output_tokens = result["output_tokens"]
        wall_ms = result["wall_ms"]
        finish_reason = result.get("finish_reason", "unknown")
        cost_usd = 0.0
        if _tok:
            # SEPARATE bucket (subject_totals_by_model): the model-under-test is never summed
            # into the factory's same-model total -- distinct billing / cost attribution.
            _tok.flush(case_dir, model, stage="step1b_subject")


        # Write model response
        (existing_run / "model_response.md").write_text(response_text, encoding="utf-8")

        # Write run metadata
        run_meta = {
            "model": model,
            "provider": resp_cfg.get("provider", "openrouter"),
            "temperature": resp_cfg["temperature"],
            "max_tokens": resp_cfg["max_tokens"],
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "finish_reason": finish_reason,
            "cost_usd": cost_usd,
            "wall_ms": round(wall_ms, 1),
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "run_dir": existing_run.name,
        }
        (existing_run / "run_meta.json").write_text(
            json.dumps(run_meta, indent=2), encoding="utf-8"
        )

        LOG.info(
            "Step 1b complete: %s (%d in / %d out tokens, $%.4f, %.1fs)",
            existing_run.name,
            input_tokens,
            output_tokens,
            cost_usd,
            wall_ms / 1000,
        )
        return existing_run

    # -- Step 2: Case Evaluation (subprocess) ------------------------------

    def step_2_evaluate(self, case_dir: Path, run_dir: Path) -> Path:
        LOG.info("=== Step 2: Case Evaluation ===")

        response_path = run_dir / "model_response.md"
        if not _exists(response_path):
            raise FileNotFoundError(f"Step 2 needs model_response.md: {response_path}")

        rubric_path = case_dir / "rubric.json"
        if not _exists(rubric_path):
            raise FileNotFoundError(f"Step 2 needs rubric.json: {rubric_path}")

        report_path = run_dir / "eval_report.json"
        if _exists(report_path) and not _force_recompute(self.cfg, "2"):
            LOG.info("eval_report.json exists in %s, skipping", run_dir.name)
            return report_path

        harness_cfg = self.cfg["eval_harness_config"]
        script = _script(self.cfg, "eval_harness")
        if not _exists(script):
            raise FileNotFoundError(f"Step 2 script not found: {script}")

        cmd = [
            sys.executable, str(script),
            "--case-dir", str(case_dir),
            "--response", str(response_path),
            "--output-report", str(report_path),
            "--output-markdown", str(run_dir / "eval_report.md"),
        ]
        if harness_cfg.get("judge_model"):
            cmd.extend(["--judge-model", harness_cfg["judge_model"]])

        _run(cmd, cwd=self.root)

        if not _exists(report_path):
            raise RuntimeError(f"Step 2 failed to create {report_path}")

        LOG.info("Step 2 complete: %s", report_path)
        return report_path

    # -- Step 3: Package Assembly (inline) ---------------------------------

    def step_3_assemble(self, case_dir: Path, run_dir: Path) -> Path:
        LOG.info("=== Step 3: Package Assembly ===")

        pkg_path = run_dir / "full_evaluation_package.json"
        if _exists(pkg_path) and not _force_recompute(self.cfg, "3"):
            LOG.info("full_evaluation_package.json exists in %s, skipping", run_dir.name)
            return pkg_path

        if _tok:
            _tok.reset()  # step-3 LLM token accounting (poison + findings)

        # Load case files
        prompt_text = (case_dir / "prompt.md").read_text(encoding="utf-8")
        ideal_text = ""
        if (case_dir / "ideal_response.md").exists():
            ideal_text = (case_dir / "ideal_response.md").read_text(encoding="utf-8")
        hidden_text = ""
        if (case_dir / "hidden_constraints.md").exists():
            hidden_text = (case_dir / "hidden_constraints.md").read_text(encoding="utf-8")

        gt = json.loads((case_dir / "ground_truth.json").read_text(encoding="utf-8"))
        rubric = json.loads((case_dir / "rubric.json").read_text(encoding="utf-8"))
        metadata: dict[str, Any] = {}
        if (case_dir / "case_metadata.json").exists():
            metadata = json.loads((case_dir / "case_metadata.json").read_text(encoding="utf-8"))

        # Load run files
        response_text = (run_dir / "model_response.md").read_text(encoding="utf-8")
        run_meta = json.loads((run_dir / "run_meta.json").read_text(encoding="utf-8"))
        eval_report: dict[str, Any] = {}
        if (run_dir / "eval_report.json").exists():
            eval_report = json.loads((run_dir / "eval_report.json").read_text(encoding="utf-8"))

        case_id = case_dir.name
        model_name = run_meta.get("model", "unknown")
        rubric_items = rubric.get("items", [])
        gt_steps = gt.get("steps", [])
        # Poison/stressor detection — prefer case_metadata exhibits, fall back to legacy gt field
        poison_variants = gt.get("poison_variants", [])
        stressor_manifest = metadata.get("stressor_manifest", [])
        exhibits = metadata.get("exhibits", [])

        # Extract eval results for rubric items
        eval_results: dict[str, dict[str, Any]] = {}
        for item in eval_report.get("results", eval_report.get("items", [])):
            item_id = item.get("item_id", "")
            if item_id:
                eval_results[item_id] = item

        summary = eval_report.get("summary", {})

        # --- Build the package ---
        pkg: dict[str, Any] = {}

        # KEY
        pkg["key"] = {
            "meta": "Case identity, model under evaluation, covered domains.",
            "prompt": "The full case prompt.",
            "response": "The model's complete response.",
            "scores": "Aggregate pass/fail rates by check type and rubric category, with difficulty-weighted composite.",
            "scoring_methodology": "Formulas and definitions for each scoring dimension, including cascade attribution.",
            "category_breakdown": "Per-category pass rates across the 7 TRACER rubric categories.",
            "key_findings": "Per-finding diagnosis (detail: what went wrong, training_signal: how to do it correctly).",
            "files": "References to companion files with sha256 hashes.",
            "rubric_items": f"{len(rubric_items)} binary evaluation criteria with verdict, explanation, error metrics.",
            "step_by_step": f"{len(gt_steps)}-step ground truth computation chain with rubric cross-references.",
            "poison_analysis": f"{len(stressor_manifest)} stressors with tricked/resisted tracking.",
            "sft_pair": "The gold standard for the base model.",
           # "cd_grpo": "Constraint-Driven GRPO training feedback.",
        }

        # META
        pkg["meta"] = {
            "case_id": case_id,
            "model": model_name,
            "evaluation_date": datetime.date.today().isoformat(),
            "rubric_items": len(rubric_items),
            "gt_steps": gt.get("n_steps", len(gt_steps)),
            "poison_variants": len(stressor_manifest),
            "domain": metadata.get("domain", ""),
            "domains_covered": metadata.get("domains_covered", []),
        }

        # PROMPT + RESPONSE
        pkg["prompt"] = prompt_text
        pkg["response"] = response_text

        # SCORES — read from eval_report (harness already computed these; X1-X3 fix)
        n_total = len(rubric_items)
        overall_pass = summary.get("n_pass", 0)
        overall_fail = summary.get("n_fail", n_total)

        def _safe_pct(num: int | float, den: int | float) -> float:
            return round(num / den * 100, 2) if den > 0 else 0.0

        # Per check-type counts + d_c weights: read from harness passes[] data
        # instead of re-scanning rubric_items (eliminates X2 duplication).
        passes_data = eval_report.get("passes", [])
        _check_counts: dict[str, dict[str, int]] = {}
        d_c_weighted_pass = 0.0
        d_c_weighted_total = 0.0

        if passes_data:
            # Tally per CHECK-TYPE from the per-item results. The harness now emits a
            # single 'llm_per_item' pass, so the old pass_name map left every lane at
            # 0/0 (dead formula_pct/extraction_pct/categorical_pct). A lane's total
            # counts graded (PASS+FAIL) items, matching the d_c-weight convention. [C9-a]
            def _bucket(ct: str) -> str:
                if ct in ("extraction", "chart_extraction", "figure_extraction"):
                    return "extraction"
                if ct in ("formula", "categorical", "llm_judge"):
                    return ct
                return "other"
            for pd in passes_data:
                for it in pd.get("items", []):
                    res = it.get("result")
                    if res not in ("PASS", "FAIL"):
                        continue
                    b = _bucket(it.get("check_type", "") or "other")
                    cc = _check_counts.setdefault(b, {"pass": 0, "total": 0})
                    cc["total"] += 1
                    dc = float(it.get("d_c_weight", 1.0))
                    d_c_weighted_total += dc
                    if res == "PASS":
                        cc["pass"] += 1
                        d_c_weighted_pass += dc
        else:
            # Fallback for empty eval_report: count totals from rubric_items
            for ct_key in ("formula", "extraction", "categorical"):
                _check_counts[ct_key] = {
                    "pass": 0,
                    "total": sum(1 for i in rubric_items if i.get("check_type") == ct_key),
                }

        formula_pass = _check_counts.get("formula", {}).get("pass", 0)
        n_formula = _check_counts.get("formula", {}).get("total", 0)
        extraction_pass = _check_counts.get("extraction", {}).get("pass", 0)
        n_extraction = _check_counts.get("extraction", {}).get("total", 0)
        categorical_pass = _check_counts.get("categorical", {}).get("pass", 0)
        n_categorical = _check_counts.get("categorical", {}).get("total", 0)

        pkg["scores"] = {
            "overall_pct": _safe_pct(overall_pass, overall_pass + overall_fail),
            "overall_pass": overall_pass,
            "overall_fail": overall_fail,
            "overall_total": n_total,
            "formula_pct": _safe_pct(formula_pass, n_formula),
            "formula_pass": formula_pass,
            "formula_total": n_formula,
            "extraction_pct": _safe_pct(extraction_pass, n_extraction),
            "extraction_pass": extraction_pass,
            "extraction_total": n_extraction,
            "categorical_pct": _safe_pct(categorical_pass, n_categorical),
            "categorical_pass": categorical_pass,
            "categorical_total": n_categorical,
            "d_c_weighted_pass": round(d_c_weighted_pass, 2),
            "d_c_weighted_total": round(d_c_weighted_total, 2),
            "d_c_weighted_pct": _safe_pct(d_c_weighted_pass, d_c_weighted_total),
        }

        # SCORING METHODOLOGY
        pkg["scoring_methodology"] = {
            "overall_score": {
                "formula": "overall_pct = sum(verdict) / count(rubric_items) * 100",
                "description": "Unweighted pass rate across all binary rubric items.",
            },
            "d_c_weighted_score": {
                "formula": "d_c_weighted_pct = sum(d_c_weight * verdict) / sum(d_c_weight) * 100",
                "description": "Difficulty-weighted pass rate.",
                "weight_range": "0.4 to 1.5",
            },
            "category_breakdown": {
                "formula": "cat_pct = sum(verdict in category) / count(items in category) * 100",
                "categories": {
                    "quantitative_precision": "Numeric accuracy within tolerance bands.",
                    "content_quality_domain_knowledge": "Correct domain concepts and terminology.",
                    "distractor_resistance": "Rejection of planted wrong values and corrupted formulas.",
                    "formula_selection_and_application": "Correct formula variant selection.",
                    "cross_check_and_consistency": "Internal consistency.",
                    "judgment_and_threshold_evaluation": "Regime/limit validity and threshold judgment.",
                    "communication_clarity": "Report structure and presentation quality.",
                },
            },
            "cascade_attribution": {
                "description": "Failures connected by cascade edges are classified as root or downstream.",
                "root_failure_definition": "A failure not downstream of another failure.",
                "cascade_failure_definition": "A failure with an incoming edge from another failure.",
            },
        }

        # CATEGORY BREAKDOWN — read from harness summary.by_category (X1 fix)
        harness_cats = summary.get("by_category", {})
        cats: dict[str, dict[str, Any]] = {}
        if harness_cats:
            for cat, cv in harness_cats.items():
                p = cv.get("pass", 0)
                f = cv.get("fail", 0)
                total = p + f
                cats[cat] = {"pass": p, "fail": f, "total": total, "pct": _safe_pct(p, total)}
        else:
            # Fallback: recompute from rubric_items (old eval reports without by_category)
            for item in rubric_items:
                iid = item.get("item_id", "")
                er = eval_results.get(iid, {})
                passed = er.get("pass", er.get("verdict", False))
                if isinstance(passed, str):
                    passed = passed.upper() == "PASS"
                for cat in item.get("categories", []):
                    if cat not in cats:
                        cats[cat] = {"pass": 0, "fail": 0, "total": 0, "pct": 0.0}
                    cats[cat]["total"] += 1
                    if passed:
                        cats[cat]["pass"] += 1
                    else:
                        cats[cat]["fail"] += 1
            for v in cats.values():
                v["pct"] = _safe_pct(v["pass"], v["total"])
        pkg["category_breakdown"] = cats

        # KEY FINDINGS — cascade analysis using execution_order dependency graph (the topological ordering of the
        #   equations in the slice's dependency graph)
        execution_order = gt.get("execution_order", [s.get("equation_id", "") for s in gt_steps])
        failed_items = [
            item for item in rubric_items
            if not eval_results.get(item.get("item_id", ""), {}).get("pass", False)
        ]

        # Build equation dependency map: each equation depends on all preceding ones
        eq_deps: dict[str, list[str]] = {}
        for i, eid in enumerate(execution_order):
            eq_deps[eid] = execution_order[:i]

        # Identify which equations have failures
        failed_eqs: set[str] = set()
        for item in failed_items:
            eq = item.get("equation_id", "")
            if eq:
                failed_eqs.add(eq)

        # Classify root vs cascade failures
        root_failures: set[str] = set()
        cascade_failures: set[str] = set()
        for eq in failed_eqs:
            deps = eq_deps.get(eq, [])
            if any(d in failed_eqs for d in deps):
                cascade_failures.add(eq)
            else:
                root_failures.add(eq)

        # key_findings
        findings: list[dict[str, Any]] = []
        idx = 0

        # Build stressor detection: map noise_values to equations, detect tricked
        # Step 1: Collect all noise_values from exhibits keyed by exhibit_id
        _noise_by_exhibit: dict[str, dict[str, Any]] = {}
        for ex in exhibits:
            eid = ex.get("exhibit_id", "")
            nv = ex.get("noise_values", {})
            if eid and nv:
                _noise_by_exhibit[eid] = nv

        # Step 2: Link each stressor to its target param_key and equation.
        # One entry per stressor (deduplicated by stressor_id).
        # Build unified input map from ALL steps (not just gt["inputs"] which only has step 0)
        gt_inputs: dict[str, Any] = {}
        for _step in gt_steps:
            for _pk, _pv in _step.get("inputs_used", {}).items():
                if _pk not in gt_inputs:
                    gt_inputs[_pk] = _pv

        # Build exhibit lookup: exhibit_id -> exhibit dict
        _exhibit_by_id: dict[str, dict[str, Any]] = {
            ex.get("exhibit_id", ""): ex for ex in exhibits if ex.get("exhibit_id")
        }

        _stressor_by_eq: dict[str, list[dict[str, Any]]] = defaultdict(list)
        _seen_stressor_eq: set[tuple[str, str]] = set()  # (stressor_id, eq_id) dedup

        for st in stressor_manifest:
            sid = st.get("stressor_id", "")
            sources = st.get("reinforcement_sources", [])
            st_type = st.get("type", "")
            st_desc = st.get("description", "")

            # Collect all noise_values from exhibits referenced by this stressor
            noise_entries: list[dict[str, Any]] = []  # [{noise_key, noise_value, exhibit_id}]
            for src in sources:
                for ex_id, nv_dict in _noise_by_exhibit.items():
                    if ex_id not in src:
                        continue
                    for nk, nv in nv_dict.items():
                        if isinstance(nv, (dict, set, list, tuple)):
                            items = nv.values() if isinstance(nv, dict) else nv
                            for v in items:
                                noise_entries.append({"noise_key": nk, "noise_value": v, "exhibit_id": ex_id})
                        else:
                            noise_entries.append({"noise_key": nk, "noise_value": nv, "exhibit_id": ex_id})

            if not noise_entries:
                # Stressor has no numeric noise_values in exhibits (e.g. S4 FORMULA_TRAP
                # where the noise is conceptual, not a numeric alternative).
                # Use the same coverage-weighted scoring as the noise path to find
                # the single best param+equation match.
                desc_words = set(re.findall(r"[a-z]{3,}", st_desc.lower()))
                type_words = set(re.findall(r"[a-z]{3,}", st_type.lower()))
                _best_score_nne = 0.0
                _best_pk_nne: str | None = None
                _best_eq_nne: str = ""

                for step in gt_steps:
                    eq_id = step.get("equation_id", "")
                    eq_words = set(re.findall(r"[a-z]{3,}", eq_id.lower()))
                    eq_bonus = len(eq_words & type_words) * 10 + len(eq_words & desc_words)
                    for pk in step.get("inputs_used", {}):
                        pk_words = set(re.findall(r"[a-z]{3,}", pk.lower()))
                        if not pk_words:
                            continue
                        pk_overlap = len(pk_words & desc_words)
                        coverage = pk_overlap / len(pk_words)
                        score = coverage * 3.0 + eq_bonus
                        if score > _best_score_nne:
                            _best_score_nne = score
                            _best_pk_nne = pk
                            _best_eq_nne = eq_id

                if _best_pk_nne and (_best_score_nne > 0) and (sid, _best_eq_nne) not in _seen_stressor_eq:
                    _seen_stressor_eq.add((sid, _best_eq_nne))
                    _stressor_by_eq[_best_eq_nne].append({
                        "stressor_id": sid,
                        "type": st_type,
                        "description": st_desc,
                        "target_param_key": _best_pk_nne,
                        "correct_value": gt_inputs.get(_best_pk_nne, gt_steps[0].get("inputs_used", {}).get(_best_pk_nne)),
                    })
                continue

            # Find the best matching GT param_key for this stressor's noise values.
            # (a) Same-exhibit: exhibit has both embedded_values and noise_values
            #     → the noise targets the embedded param_keys in that exhibit.
            # (b) Cross-exhibit: exhibit has noise only (e.g. stressor chart)
            #     → pick the single best GT param_key by word overlap scoring.
            best_pk: str | None = None
            best_ex_id = ""
            best_noise = noise_entries[0]

            # Try same-exhibit match first
            for ne in noise_entries:
                ex_data = _exhibit_by_id.get(ne["exhibit_id"], {})
                embedded_keys = [pk for pk in ex_data.get("embedded_values", {}) if pk in gt_inputs]
                if embedded_keys:
                    best_pk = embedded_keys[0]
                    best_ex_id = ne["exhibit_id"]
                    best_noise = ne
                    break

            # If no same-exhibit match, score by word overlap at the STEP level
            # (param_key words + equation_id words vs stressor description).
            # This ensures e.g. a UNIT_CURRENCY_MISMATCH stressor matches
            # fx:currency_conversion's params over eq:black-swaption-price's params.
            if not best_pk:
                best_score = 0
                best_step_eq: str = ""
                all_noise_words: set[str] = set()
                for ne in noise_entries:
                    all_noise_words.update(re.findall(r"[a-z]{3,}", ne["noise_key"].lower()))
                desc_words = set(re.findall(r"[a-z]{3,}", st_desc.lower()))
                # Also include stressor type words for matching
                type_words = set(re.findall(r"[a-z]{3,}", st_type.lower()))

                for step in gt_steps:
                    eq_id = step.get("equation_id", "")
                    eq_words = set(re.findall(r"[a-z]{3,}", eq_id.lower()))
                    # Equation-level bonus: type match is strongest signal (stressor
                    # intent), desc match is weak (stressor may mention multiple eqs)
                    eq_bonus = len(eq_words & type_words) * 10 + len(eq_words & desc_words)

                    for pk, correct_val in step.get("inputs_used", {}).items():
                        pk_words = set(re.findall(r"[a-z]{3,}", pk.lower()))
                        if not pk_words:
                            continue
                        # Score: coverage-weighted overlap (rewards params where ALL
                        # pk_words match) + noise bonus + eq_id bonus.
                        # Coverage breaks ties: "pv_annuity" (1/1 match) beats
                        # "swap_rate" (1/2 match) when both score 1 raw overlap.
                        combined_words = desc_words | all_noise_words
                        pk_overlap = len(pk_words & combined_words)
                        coverage = pk_overlap / len(pk_words)
                        score = (
                            coverage * 3.0
                            + len(pk_words & all_noise_words) * 3
                            + eq_bonus
                        )
                        if score > best_score:
                            best_score = score
                            best_pk = pk
                            best_step_eq = eq_id
                            best_noise = noise_entries[0]

            if not best_pk:
                continue

            # Link stressor to the equation that matched best (or all that use the param)
            for step in gt_steps:
                eq_id = step.get("equation_id", "")
                if best_pk in step.get("inputs_used", {}) and (sid, eq_id) not in _seen_stressor_eq:
                    _seen_stressor_eq.add((sid, eq_id))
                    _stressor_by_eq[eq_id].append({
                        "stressor_id": sid,
                        "type": st_type,
                        "description": st_desc,
                        "target_param_key": best_pk,
                        "correct_value": step["inputs_used"][best_pk],
                    })

        # Step 4: Poison analysis — LLM judges all stressors in one call
        _tricked: list[dict[str, Any]] = []
        _resisted: list[dict[str, Any]] = []
        _pv_by_eq: dict[str, list[str]] = defaultdict(list)

        # Build extraction summary for LLM context
        _ext_summary: list[dict[str, Any]] = []
        for item in rubric_items:
            ct = item.get("check_type", "")
            if ct not in ("extraction", "chart_extraction"):
                continue
            iid = item.get("item_id", "")
            er = eval_results.get(iid, {})
            _ext_summary.append({
                "item_id": iid,
                "description": item.get("description", ""),
                "expected": item.get("expected"),
                "model_value": er.get("model_value", er.get("extracted")),
                "verdict": er.get("verdict", ""),
            })

        # Flatten all stressors for the LLM
        _all_stressors: list[dict[str, Any]] = []
        for eq_id, stressors in _stressor_by_eq.items():
            for sn in stressors:
                _all_stressors.append({
                    "stressor_id": sn["stressor_id"],
                    "type": sn["type"],
                    "description": sn["description"],
                    "target_equation_id": eq_id,
                    "target_param_key": sn["target_param_key"],
                    "correct_value": sn["correct_value"],
                })

        judge_model = self.cfg.get("eval_harness_config", {}).get("judge_model", "")
        if _all_stressors and judge_model:
            poison_result = _llm_poison_analysis(
                model_response=response_text,
                stressors=_all_stressors,
                extraction_results=_ext_summary,
                gt_steps=gt_steps,
                judge_model=judge_model,
            )
            _tricked = poison_result.get("tricked_details", [])
            _resisted = poison_result.get("resisted_details", [])
            for t in _tricked:
                eq_id = t.get("target_equation_id", "")
                sid = t.get("stressor_id", "")
                if eq_id and sid:
                    _pv_by_eq[eq_id].append(sid)

        # Backward compat: if legacy poison_variants exist in GT, use those too
        for pv in poison_variants:
            target_eq = pv.get("target_equation", pv.get("equation_id", ""))
            pid = pv.get("poison_id", pv.get("id", ""))
            if target_eq and pid and pid not in _pv_by_eq.get(target_eq, []):
                _pv_by_eq[target_eq].append(pid)

        def _eq_error_summary(eq_id: str) -> dict[str, Any]:
            """Compute model_value, ground_truth, and relative_error for an equation."""
            for step in gt_steps:
                if step.get("equation_id") != eq_id:
                    continue
                gt_val = step.get("output")
                if gt_val is None:
                    continue
                # Find the closest model value from eval results
                for item in rubric_items:
                    if item.get("equation_id") != eq_id or item.get("check_type") != "formula":
                        continue
                    iid = item.get("item_id", "")
                    er = eval_results.get(iid, {})
                    mv = er.get("model_value", er.get("extracted", None))
                    if mv is not None:
                        try:
                            gt_f = float(gt_val)
                            mv_f = float(mv)
                            rel_err = abs(mv_f - gt_f) / max(abs(gt_f), 1e-10) * 100
                            return {
                                "model_value": mv,
                                "ground_truth": gt_val,
                                "relative_error_pct": round(rel_err, 1),
                            }
                        except (ValueError, TypeError):
                            return {"model_value": mv, "ground_truth": gt_val, "relative_error_pct": None}
            return {"model_value": "", "ground_truth": "", "relative_error_pct": ""}

        # Rubric item description lookup (for cascade_effects)
        _item_desc: dict[str, str] = {
            i.get("item_id", ""): i.get("description", "") for i in rubric_items
        }

        # --- Intra-equation cascade analysis ---
        # Classify rubric items by role within their equation using item_id prefix:
        #   ext_*/chart_extraction → extraction (level 0, inputs)
        #   int_*                  → intermediate (level 1)
        #   gt_*                   → final output (level 2)
        #   ic_*/fx_*             → constraint/output (level 2)
        def _item_level(item: dict[str, Any]) -> int:
            iid = item.get("item_id", "")
            if iid.startswith("ext_") or item.get("check_type") in ("extraction", "chart_extraction"):
                return 0
            if iid.startswith("int_"):
                return 1
            return 2

        def _item_error_pct(item: dict[str, Any]) -> float | None:
            """Get relative error % for a failed item from eval results."""
            iid = item.get("item_id", "")
            er = eval_results.get(iid, {})
            rel = er.get("relative_error_pct")
            if rel is not None:
                try:
                    return abs(float(rel))
                except (ValueError, TypeError):
                    pass
            return None

        # For each equation, split failed items into independent root-cause chains
        # using error magnitude attribution.
        # Heuristic: if an extraction (level 0) failed and a downstream intermediate
        # (level 1) also failed with a similar or smaller relative error, the
        # intermediate is a cascade of the extraction. If the final output (level 2)
        # has an error orders of magnitude larger than the intermediates, it has
        # an independent root cause (e.g., scaling, unit mismatch).
        _ERROR_CASCADE_THRESHOLD = 10.0  # if output error > 10x intermediate error → independent

        # Build findings per equation with intra-equation splitting
        for eq_id in execution_order:
            eq_failed = [i for i in failed_items if i.get("equation_id") == eq_id]
            if not eq_failed:
                continue

            is_root_eq = eq_id in root_failures
            downstream_eqs = [e for e in cascade_failures if eq_id in eq_deps.get(e, [])] if is_root_eq else []
            pv_ids = _pv_by_eq.get(eq_id, [])

            # If this equation is a cascade of an upstream equation, emit one finding
            if eq_id in cascade_failures:
                idx += 1
                upstream_roots = [r for r in root_failures if r in eq_deps.get(eq_id, [])]
                err = _eq_error_summary(eq_id)
                findings.append({
                    "id": idx,
                    "title": f"Cascade failure: {eq_id} ({len(eq_failed)} items)",
                    "severity": "medium",
                    "rubric_items": [i.get("item_id", "") for i in eq_failed[:10]],
                    **err,
                    "poison_variant": pv_ids[0] if len(pv_ids) == 1 else pv_ids if pv_ids else "",
                    "detail": (
                        f"Cascade failure in {eq_id} — caused by upstream root "
                        f"failure(s): {', '.join(upstream_roots)}."
                    ),
                    "training_signal": "",
                    "cascade_effects": [],
                })
                continue

            # --- Intra-equation root cause splitting for root equations ---
            level0 = [i for i in eq_failed if _item_level(i) == 0]  # extractions
            level1 = [i for i in eq_failed if _item_level(i) == 1]  # intermediates
            level2 = [i for i in eq_failed if _item_level(i) == 2]  # output/constraints

            # Compute max error at each level
            l0_errors = [_item_error_pct(i) for i in level0]
            l1_errors = [_item_error_pct(i) for i in level1]
            l2_errors = [_item_error_pct(i) for i in level2]
            max_l0 = max((e for e in l0_errors if e is not None), default=0)
            max_l1 = max((e for e in l1_errors if e is not None), default=0)
            max_l2 = max((e for e in l2_errors if e is not None), default=0)
            max_intermediate = max(max_l0, max_l1) if (max_l0 or max_l1) else 0

            # Determine if output error is independent of intermediate errors
            output_is_independent = (
                max_l2 > 0
                and max_intermediate > 0
                and max_l2 > max_intermediate * _ERROR_CASCADE_THRESHOLD
            )

            if not output_is_independent:
                # All failures in this equation share one root cause chain
                idx += 1
                err = _eq_error_summary(eq_id)
                downstream_item_count = sum(
                    1 for i in failed_items if i.get("equation_id", "") in downstream_eqs
                )
                # Root item is the earliest level with a failure
                root_items = level0 if level0 else (level1 if level1 else level2)
                all_items = level0 + level1 + level2
                findings.append({
                    "id": idx,
                    "title": f"Root failure: {eq_id} ({len(all_items)} items)",
                    "severity": "critical" if downstream_eqs else "high",
                    "rubric_items": [i.get("item_id", "") for i in all_items[:10]],
                    **err,
                    "poison_variant": pv_ids[0] if len(pv_ids) == 1 else pv_ids if pv_ids else "",
                    "detail": (
                        f"Root failure in {eq_id} — {len(all_items)} rubric items failed. "
                        f"Root cause at {'extraction' if level0 else 'intermediate' if level1 else 'output'} level."
                        + (f" Cascades to {len(downstream_eqs)} downstream equation(s) ({downstream_item_count} items)."
                           if downstream_eqs else "")
                    ),
                    "training_signal": "",
                    "cascade_effects": [
                        {
                            "downstream_eq": e,
                            "n_affected_items": sum(
                                1 for i in failed_items if i.get("equation_id") == e
                            ),
                        }
                        for e in downstream_eqs
                    ],
                })
            else:
                # Split: extraction/intermediate chain is one finding,
                # output error is a separate independent finding
                # Finding A: extraction → intermediate cascade
                if level0 or level1:
                    idx += 1
                    chain_items = level0 + level1
                    # The root of this chain is at level 0 (extraction) if present
                    root_err: dict[str, Any] = {}
                    if level0:
                        iid = level0[0].get("item_id", "")
                        er = eval_results.get(iid, {})
                        mv = er.get("model_value", er.get("extracted"))
                        exp = level0[0].get("expected")
                        root_err = {"model_value": mv, "ground_truth": exp, "relative_error_pct": _item_error_pct(level0[0])}
                    elif level1:
                        iid = level1[0].get("item_id", "")
                        er = eval_results.get(iid, {})
                        mv = er.get("model_value", er.get("extracted"))
                        exp = level1[0].get("expected")
                        root_err = {"model_value": mv, "ground_truth": exp, "relative_error_pct": _item_error_pct(level1[0])}

                    # Downstream: the level-2 items that are attributable to this chain
                    # (those whose error is proportional to the intermediate error)
                    proportional_l2 = [
                        i for i in level2
                        if (_item_error_pct(i) or 0) <= max_intermediate * _ERROR_CASCADE_THRESHOLD
                    ]

                    findings.append({
                        "id": idx,
                        "title": f"{'Extraction' if level0 else 'Intermediate'} error: {eq_id}",
                        "severity": "high",
                        "rubric_items": [i.get("item_id", "") for i in (chain_items + proportional_l2)[:10]],
                        **root_err,
                        "poison_variant": pv_ids[0] if len(pv_ids) == 1 else pv_ids if pv_ids else "",
                        "detail": (
                            f"{'Extraction' if level0 else 'Intermediate'} error in {eq_id} — "
                            f"{len(chain_items)} items failed at extraction/intermediate level "
                            f"(~{max_intermediate:.1f}% relative error). "
                            f"Cascades to {len(proportional_l2)} downstream items within this equation."
                        ),
                        "training_signal": "",
                        "cascade_effects": [
                            {
                                "downstream_item": i.get("item_id", ""),
                                "description": _item_desc.get(i.get("item_id", ""), ""),
                                "type": "intra_equation",
                            }
                            for i in (level1 if level0 else []) + level2
                        ],
                    })

                # Finding B: independent output/scaling error
                independent_l2 = [
                    i for i in level2
                    if (_item_error_pct(i) or 0) > max_intermediate * _ERROR_CASCADE_THRESHOLD
                ]
                if independent_l2:
                    idx += 1
                    iid = independent_l2[0].get("item_id", "")
                    er = eval_results.get(iid, {})
                    mv = er.get("model_value", er.get("extracted"))
                    exp = independent_l2[0].get("expected")
                    rel = _item_error_pct(independent_l2[0])
                    findings.append({
                        "id": idx,
                        "title": f"Independent output error: {eq_id}",
                        "severity": "critical" if downstream_eqs else "high",
                        "rubric_items": [i.get("item_id", "") for i in independent_l2[:10]],
                        "model_value": mv,
                        "ground_truth": exp,
                        "relative_error_pct": rel,
                        "poison_variant": pv_ids[0] if len(pv_ids) == 1 else pv_ids if pv_ids else "",
                        "detail": (
                            f"Independent output error in {eq_id} — "
                            f"output error (~{max_l2:.0f}%) is {max_l2 / max(max_intermediate, 0.01):.0f}x larger "
                            f"than intermediate errors (~{max_intermediate:.1f}%), indicating a separate root cause "
                            f"(e.g., unit/scaling mismatch, notional multiplication)."
                            + (f" Cascades to {len(downstream_eqs)} downstream equation(s)."
                               if downstream_eqs else "")
                        ),
                        "training_signal": "",
                        "cascade_effects": [
                            {
                                "downstream_eq": e,
                                "n_affected_items": sum(
                                    1 for i in failed_items if i.get("equation_id") == e
                                ),
                            }
                            for e in downstream_eqs
                        ],
                    })

        # Remaining failures not tied to a specific equation (grouped by check_type)
        accounted_eqs = set(execution_order) & (root_failures | cascade_failures)
        accounted_ids = {
            i.get("item_id", "") for i in failed_items if i.get("equation_id") in accounted_eqs
        }
        unaccounted = [i for i in failed_items if i.get("item_id", "") not in accounted_ids and not i.get("equation_id")]
        if unaccounted:
            by_type: dict[str, list[dict[str, Any]]] = defaultdict(list)
            for item in unaccounted:
                by_type[item.get("check_type", "unknown")].append(item)
            for ct, ct_items in sorted(by_type.items(), key=lambda kv: -len(kv[1])):
                idx += 1
                findings.append({
                    "id": idx,
                    "title": f"{ct} failures ({len(ct_items)} items)",
                    "severity": "high" if len(ct_items) > 10 else "medium" if len(ct_items) > 3 else "low",
                    "rubric_items": [i.get("item_id", "") for i in ct_items[:10]],
                    "model_value": "",
                    "ground_truth": "",
                    "poison_variant": "",
                    "detail": f"{len(ct_items)} rubric items of type '{ct}' failed.",
                    "training_signal": "",
                    "cascade_effects": [],
                })

        # LLM enrichment — generate accurate detail + training_signal
        findings = self._enrich_findings_with_llm(
            findings, metadata, model_name,
            response_text, ideal_text, rubric_items, eval_results, gt_steps,
        )

        pkg["key_findings"] = findings

        # FILES
        files_section: dict[str, Any] = {
            "prompt": {"ref": "prompt.md", "sha256": _sha256_text(prompt_text), "chars": len(prompt_text)},
            "response": {"ref": f"{run_dir.name}/model_response.md", "sha256": _sha256_text(response_text), "chars": len(response_text)},
            "ground_truth": {"ref": "ground_truth.json", "sha256": _sha256_file(case_dir / "ground_truth.json")},
            "rubric": {"ref": "rubric.json", "sha256": _sha256_file(case_dir / "rubric.json")},
        }
        if ideal_text:
            files_section["ideal_response"] = {"ref": "ideal_response.md", "sha256": _sha256_text(ideal_text), "chars": len(ideal_text)}
        if hidden_text:
            files_section["hidden_constraints"] = {"ref": "hidden_constraints.md", "sha256": _sha256_text(hidden_text), "chars": len(hidden_text)}
        if (run_dir / "eval_report.json").exists():
            files_section["ground_truth_validation"] = {
                "ref": f"{run_dir.name}/eval_report.json",
                "sha256": _sha256_file(run_dir / "eval_report.json"),
            }
        # Point to the actual eval harness script used by this orchestrator
        harness_script = _script(self.cfg, "eval_harness")
        files_section["eval_harness"] = {"ref": str(harness_script.relative_to(self.root))}
        if harness_script.exists():
            files_section["eval_harness"]["sha256"] = _sha256_file(harness_script)
        pkg["files"] = files_section

        # RUBRIC ITEMS (with verdicts from eval)
        clean_items: list[dict[str, Any]] = []
        for item in rubric_items:
            iid = item.get("item_id", "")
            er = eval_results.get(iid, {})
            passed = er.get("pass", er.get("verdict", None))
            if isinstance(passed, str):
                passed = passed.upper() == "PASS"
            ci: dict[str, Any] = {
                "item_id": iid,
                "check_type": item.get("check_type", ""),
                "description": item.get("description", ""),
                "d_c_weight": item.get("d_c_weight", 1.0),
                "categories": item.get("categories", []),
                "step_id": item.get("step_id", 0),
                "capability_ids": item.get("capability_ids", []),
                "verdict": 1 if passed else 0,
                "expected": item.get("expected", ""),
                "model_value": er.get("model_value", er.get("extracted", "")),
                "relative_error_pct": er.get("relative_error_pct", 0),
                "absolute_error": er.get("absolute_error", 0),
                "explanation": er.get("explanation", er.get("reasoning", "")),
                "verdict_str": "PASS" if passed else "FAIL",
            }
            clean_items.append(ci)
        pkg["rubric_items"] = clean_items

        # STEP BY STEP — compute per-step verdicts from rubric item eval results
        clean_steps: list[dict[str, Any]] = []
        for step_num, step in enumerate(gt_steps):
            eq_id = step.get("equation_id", "")

            # Collect rubric items for this step and tally verdicts
            step_item_ids: list[str] = []
            step_pass = 0
            step_total = 0
            closest_model_value: dict[str, Any] = {}
            step_output = step.get("output")
            for item in rubric_items:
                if item.get("equation_id") == eq_id or item.get("step_id") == step_num:
                    iid = item.get("item_id", "")
                    step_item_ids.append(iid)
                    er = eval_results.get(iid, {})
                    passed = er.get("pass", er.get("verdict", False))
                    if isinstance(passed, str):
                        passed = passed.upper() == "PASS"
                    step_total += 1
                    if passed:
                        step_pass += 1

            # Find model_value_closest: prefer the item whose expected == step output
            # (the final output rubric item for this step), fall back to closest numeric
            _candidates: list[tuple[float, str, Any]] = []
            for item in rubric_items:
                if item.get("equation_id") != eq_id and item.get("step_id") != step_num:
                    continue
                if item.get("check_type") != "formula":
                    continue
                iid = item.get("item_id", "")
                er = eval_results.get(iid, {})
                mv = er.get("model_value", er.get("extracted", None))
                if mv is None:
                    continue
                # Exact match on expected == step output → this is the output item
                if item.get("expected") == step_output:
                    closest_model_value = {"value": mv, "item_id": iid}
                    break
                try:
                    dist = abs(float(mv) - float(step_output)) if step_output is not None else float("inf")
                except (ValueError, TypeError):
                    dist = float("inf")
                _candidates.append((dist, iid, mv))

            if not closest_model_value and _candidates:
                _candidates.sort(key=lambda x: x[0])
                closest_model_value = {"value": _candidates[0][2], "item_id": _candidates[0][1]}

            step_verdict = 1 if (step_total > 0 and step_pass == step_total) else 0
            if step_total == 0:
                status = "no_rubric_items"
            elif step_verdict == 1:
                status = "correct"
            elif step_pass > 0:
                status = "partial"
            else:
                status = "incorrect"

            cs: dict[str, Any] = {
                "step_number": step_num,
                "step_name": step.get("step_name", step.get("func_name", "")),
                "equation_id": eq_id,
                "description": step.get("description", ""),
                "ground_truth": step.get("output", {}),
                "tolerance": step.get("tolerance", 0.001),
                "verdict": step_verdict,
                "rubric_item_ids": step_item_ids,
                "model_value_closest": closest_model_value,
                "poison_sources_detected": _pv_by_eq.get(eq_id, []),
                "commentary": f"{step_pass}/{step_total} rubric items passed" if step_total > 0 else "",
                "model_status": status,
            }
            clean_steps.append(cs)
        pkg["step_by_step"] = clean_steps

        # POISON ANALYSIS — uses stressor detection results from key_findings builder
        # _tricked and _resisted were computed earlier alongside _pv_by_eq
        # Enrich each entry with reinforcement_sources from the stressor manifest
        _stressor_sources: dict[str, list[str]] = {
            s.get("stressor_id", ""): s.get("reinforcement_sources", [])
            for s in stressor_manifest
        }
        for entry in _tricked + _resisted:
            sid = entry.get("stressor_id", "")
            if sid in _stressor_sources:
                entry["reinforcement_sources"] = _stressor_sources[sid]

        total_stressors = len(stressor_manifest)
        if _tricked or _resisted or total_stressors:
            pkg["poison_analysis"] = {
                "total_stressors": total_stressors,
                "tricked": len(_tricked),
                "resisted": len(_resisted),
                "tricked_details": _tricked,
                "resisted_details": _resisted,
            }
        elif poison_variants:
            # Legacy fallback for old cases with poison_variants in ground_truth.json
            tricked_details: list[dict[str, Any]] = []
            clean_count = len(poison_variants)
            for pv in poison_variants:
                pid = pv.get("poison_id", pv.get("id", ""))
                target_eq = pv.get("target_equation", pv.get("equation_id", ""))
                poison_val = pv.get("value", pv.get("wrong_value", None))
                if poison_val is None:
                    continue
                for item in rubric_items:
                    if item.get("equation_id") != target_eq:
                        continue
                    if item.get("check_type") != "formula":
                        continue
                    iid = item.get("item_id", "")
                    er = eval_results.get(iid, {})
                    mv = er.get("model_value", er.get("extracted", None))
                    if mv is None:
                        continue
                    try:
                        pf = float(poison_val)
                        mf = float(mv)
                        if abs(mf - pf) / max(abs(pf), 1e-10) < 0.01:
                            tricked_details.append({
                                "poison_id": pid,
                                "step": target_eq,
                                "source": pv.get("source", pv.get("exhibit", "")),
                                "wrong_value": poison_val,
                            })
                            clean_count -= 1
                            break
                    except (ValueError, TypeError):
                        pass
            pkg["poison_analysis"] = {
                "total_variants": len(poison_variants),
                "clean": clean_count,
                "detected_tricked": len(tricked_details),
                "tricked_details": tricked_details,
            }
        else:
            pkg["poison_analysis"] = {
                "total_stressors": 0,
                "tricked": 0,
                "resisted": 0,
                "tricked_details": [],
                "resisted_details": [],
            }

        # SFT PAIR
        pkg["sft_pair"] = ideal_text

        # CD-GRPO — enriched with metadata, execution_order, stressor data
        # pkg["cd_grpo"] = self._build_cd_grpo(
        #     case_id, model_name, rubric_items, eval_results,
        #     gt_steps, poison_variants, metadata, cats, pkg["scores"],
        #     execution_order, tricked_details,
        # )

        # Write
        _ensure_parent(pkg_path)
        pkg_path.write_text(json.dumps(pkg, indent=2, ensure_ascii=False), encoding="utf-8")

        LOG.info(
            "Step 3 complete: %s (%s bytes, %d rubric items, %d steps)",
            pkg_path,
            f"{pkg_path.stat().st_size:,}",
            len(clean_items),
            len(clean_steps),
        )
        if _tok:
            _tok.flush(case_dir, judge_model, stage="step3_assemble")
        return pkg_path

    def _enrich_findings_with_llm(
        self,
        findings: list[dict[str, Any]],
        metadata: dict[str, Any],
        model_name: str,
        response_text: str,
        ideal_text: str,
        rubric_items: list[dict[str, Any]],
        eval_results: dict[str, dict[str, Any]],
        gt_steps: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Two-pass LLM enrichment: detail (what went wrong) then training_signal (how to fix).

        Call 1 — detail + title: receives model response, failed rubric items, GT steps.
        Call 2 — training_signal: receives the detail from Call 1 + ideal response.

        Falls back to the original findings if an LLM call fails.
        """
        if not findings:
            return findings

        judge_model = self.cfg.get("eval_harness_config", {}).get("judge_model", "")
        if not judge_model:
            LOG.warning("No judge_model configured — skipping findings enrichment")
            return findings

        domain = metadata.get("domain", "physics")

        # Build GT step lookup by equation_id
        gt_by_eq: dict[str, dict[str, Any]] = {}
        for step in gt_steps:
            eq_id = step.get("equation_id", "")
            if eq_id:
                gt_by_eq[eq_id] = step

        LOG.info("  Enriching %d findings via LLM (%s)...", len(findings), judge_model)

        for f in findings:
            finding_id = f["id"]
            finding_item_ids = set(f.get("rubric_items", []))

            # Collect failed rubric items relevant to this finding
            failed_context: list[dict[str, Any]] = []
            for item in rubric_items:
                iid = item.get("item_id", "")
                if iid not in finding_item_ids:
                    continue
                er = eval_results.get(iid, {})
                failed_context.append({
                    "item_id": iid,
                    "check_type": item.get("check_type", ""),
                    "description": item.get("description", ""),
                    "expected": item.get("expected"),
                    "model_value": er.get("model_value", er.get("extracted")),
                    "relative_error_pct": er.get("relative_error_pct", 0),
                    "explanation": er.get("explanation", er.get("reasoning", "")),
                })

            # Collect relevant GT steps
            relevant_gt: list[dict[str, Any]] = []
            seen_eqs: set[str] = set()
            for item in rubric_items:
                if item.get("item_id", "") not in finding_item_ids:
                    continue
                eq_id = item.get("equation_id", "")
                if eq_id and eq_id not in seen_eqs:
                    seen_eqs.add(eq_id)
                    step = gt_by_eq.get(eq_id)
                    if step:
                        relevant_gt.append({
                            "equation_id": eq_id,
                            "inputs_used": step.get("inputs_used", {}),
                            "output": step.get("output"),
                            "step_name": step.get("step_name", step.get("func_name", "")),
                        })

            # Poison info
            poison_info = ""
            pv = f.get("poison_variant")
            if pv:
                poison_info = f"\n## Stressor/Poison Variants Active\n{json.dumps(pv)}\n"

            # ----- Call 1: detail + title -----
            detail_prompt = (
                "You are a precision evaluation diagnostician for physics computations.\n\n"
                f"Domain: {domain}. Model under evaluation: {model_name}.\n\n"
                f"## Model Response\n\n{response_text}\n\n"
                f"## Failed Rubric Items for This Finding\n\n"
                f"{json.dumps(failed_context, indent=2)}\n\n"
                f"## Ground Truth Computation Steps\n\n"
                f"{json.dumps(relevant_gt, indent=2)}\n"
                f"{poison_info}\n"
                "For this finding, generate:\n"
                "1. **title**: Concise domain-specific title describing the error. "
                "Do NOT use generic labels like 'Root failure' or equation IDs.\n"
                "2. **detail**: 2-4 sentences. Be precise about:\n"
                "   - What value the model computed and where in its response\n"
                "   - What the correct value is (from ground truth)\n"
                "   - The specific computational/extraction error "
                "(wrong input used, formula misapplied, dimensional/unit-system error, "
                "sign error, missing factor [2*pi, c^2, hbar, 1/2, 4*pi*eps0], wrong regime/limit, "
                "boundary-condition error, coordinate/frame error, etc.)\n"
                "   - If a stressor was active, how specifically it misled the model\n\n"
                f"Return ONLY this JSON (no markdown fences):\n"
                f'  {{"id": {finding_id}, "title": "<str>", "detail": "<str>"}}'
            )

            try:
                resp = _get_response_from_prompt(
                    judge_model,
                    [{"role": "user", "content": detail_prompt}],
                    max_tokens=64000,
                    temperature=0.0,
                    purpose="findings_detail",
                )
                raw = resp.get("text", "").strip()
                raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.MULTILINE)
                raw = re.sub(r"\s*```\s*$", "", raw, flags=re.MULTILINE)
                parsed = json.loads(raw.strip())
                if parsed.get("title"):
                    f["title"] = parsed["title"]
                if parsed.get("detail"):
                    f["detail"] = parsed["detail"]
            except Exception as exc:
                LOG.warning("  Finding #%d detail enrichment failed: %s", finding_id, exc)

            # ----- Call 2: training_signal (only if we have ideal_text and detail) -----
            if not ideal_text or not f.get("detail"):
                continue

            signal_prompt = (
                "You are an RLVR training data specialist for physics reasoning models.\n\n"
                f"## What Went Wrong\n\n{f['detail']}\n\n"
                f"## Ideal Response (Gold Standard)\n\n{ideal_text}\n\n"
                f"## Finding Context\n\n"
                f"- Finding ID: {finding_id}\n"
                f"- Severity: {f.get('severity', '')}\n"
                f"- Failed rubric items: {f.get('rubric_items', [])}\n\n"
                "Generate a **training_signal**: 2-4 sentences explaining how to perform "
                "this computation correctly. Reference the ideal response's approach. "
                "Be specific about:\n"
                "- The correct sequence of steps\n"
                "- Which values to use and which to reject\n"
                "- The key check the model must apply (dimensional/units consistency, "
                "conservation, regime/limit validity, or normalization)\n"
                "- What distinguishes the correct approach from the error\n\n"
                f"Return ONLY this JSON (no markdown fences):\n"
                f'  {{"id": {finding_id}, "training_signal": "<str>"}}'
            )

            try:
                resp = _get_response_from_prompt(
                    judge_model,
                    [{"role": "user", "content": signal_prompt}],
                    max_tokens=64000,
                    temperature=0.0,
                    purpose="findings_signal",
                )
                raw = resp.get("text", "").strip()
                raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.MULTILINE)
                raw = re.sub(r"\s*```\s*$", "", raw, flags=re.MULTILINE)
                parsed = json.loads(raw.strip())
                if parsed.get("training_signal"):
                    f["training_signal"] = parsed["training_signal"]
            except Exception as exc:
                LOG.warning("  Finding #%d training_signal enrichment failed: %s", finding_id, exc)

        LOG.info("  Findings enrichment complete (%d findings processed)", len(findings))
        return findings

    def _build_cd_grpo(
        self,
        case_id: str,
        model_name: str,
        rubric_items: list[dict[str, Any]],
        eval_results: dict[str, dict[str, Any]],
        gt_steps: list[dict[str, Any]],
        poison_variants: list[Any],
        metadata: dict[str, Any],
        cats: dict[str, dict[str, Any]],
        scores: dict[str, Any],
        execution_order: list[str] | None = None,
        tricked_details: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        n_items = len(rubric_items)
        n_pass = scores.get("overall_pass", 0)
        n_fail = scores.get("overall_fail", 0)
        if not execution_order:
            execution_order = [s.get("equation_id", "") for s in gt_steps]
        tricked_details = tricked_details or []

        # --- Reward heads from category breakdown (with d_c weights) ---
        heads: list[dict[str, Any]] = []
        head_rewards: dict[str, dict[str, float]] = {}
        for idx, (cat, cv) in enumerate(sorted(cats.items()), 1):
            raw = cv["pct"] / 100.0 if cv["total"] > 0 else 0.0
            head_id = f"H{idx}_{cat}"

            # Compute d_c weights for this category
            total_dc = 0.0
            failed_dc = 0.0
            root_fails: list[str] = []
            downstream_fails: list[str] = []
            for item in rubric_items:
                if cat not in item.get("categories", []):
                    continue
                dc = float(item.get("d_c_weight", 1.0))
                total_dc += dc
                iid = item.get("item_id", "")
                er = eval_results.get(iid, {})
                passed = er.get("pass", er.get("verdict", False))
                if isinstance(passed, str):
                    passed = passed.upper() == "PASS"
                if not passed:
                    failed_dc += dc
                    eq = item.get("equation_id", "")
                    deps = execution_order[:execution_order.index(eq)] if eq in execution_order else []
                    failed_eqs_set = {
                        it.get("equation_id", "") for it in rubric_items
                        if not eval_results.get(it.get("item_id", ""), {}).get("pass", False)
                    }
                    if any(d in failed_eqs_set for d in deps):
                        downstream_fails.append(iid)
                    else:
                        root_fails.append(iid)

            dc_weighted = (total_dc - failed_dc) / total_dc if total_dc > 0 else 0.0
            cascade_penalty = len(downstream_fails) * 0.5 if downstream_fails else 0

            heads.append({
                "head_id": head_id,
                "tracer_category": cat,
                "node_count": cv["total"],
                "pass": cv["pass"],
                "fail": cv["fail"],
                "raw_score": round(raw, 4),
                "d_c_weighted_score": round(dc_weighted, 4),
                "total_d_c_weight": round(total_dc, 2),
                "failed_d_c_weight": round(failed_dc, 2),
                "cascade_adjusted_penalty": cascade_penalty,
                "cascade_adjusted_penalty_note": (
                    f"{len(downstream_fails)} downstream failure(s) discounted at 0.5x"
                    if downstream_fails else "no cascade failures"
                ),
                "rewrite_required": cv["fail"] > 0,
                "constraint_violations": {
                    "root_failures": root_fails[:10],
                    "downstream_failures": downstream_fails[:10],
                },
            })
            head_rewards[head_id] = {
                "raw": round(raw, 4),
                "cascade_adjusted": round(dc_weighted, 4),
                "weight_in_composite": round(1.0 / max(len(cats), 1), 4),
            }

        composite = scores.get("d_c_weighted_pct", 0.0) / 100.0

        # --- Difficulty vector from metadata ---
        diff_scores = metadata.get("difficulty_scores", metadata.get("difficulty_breakdown", {}))
        chain_depth = len(execution_order)
        network_density = round(n_items / max(chain_depth, 1), 2) if chain_depth > 0 else 0
        stressor_map_raw = metadata.get("stressor_map", metadata.get("trap_descriptions", []))
        stressor_precision = round(len(stressor_map_raw) / max(chain_depth, 1), 2)
        composite_diff = diff_scores.get("average", diff_scores.get("composite_difficulty", 0))

        # --- Constraint graph edges from execution_order ---
        edges: list[dict[str, Any]] = []
        for i in range(1, len(execution_order)):
            edges.append({
                "edge_id": f"e_{i}",
                "from": execution_order[i - 1],
                "to": execution_order[i],
                "type": "FEEDS_INTO",
                "description": f"{execution_order[i - 1]} feeds into {execution_order[i]}",
                "cascade_discount": 0.5,
            })

        # Per-equation pass/fail for verification lane breakdown
        by_lane: dict[str, dict[str, int]] = defaultdict(lambda: {"pass": 0, "fail": 0})
        for item in rubric_items:
            ct = item.get("check_type", "unknown")
            iid = item.get("item_id", "")
            er = eval_results.get(iid, {})
            passed = er.get("pass", er.get("verdict", False))
            if isinstance(passed, str):
                passed = passed.upper() == "PASS"
            by_lane[ct]["pass" if passed else "fail"] += 1

        # --- Stressor analysis from metadata ---
        stressor_analysis_items: list[dict[str, Any]] = []
        for sm in stressor_map_raw:
            stype = sm.get("type", sm.get("stressor_type", ""))
            sid = sm.get("id", "")
            desc = sm.get("description", "")
            # Find rubric items related to this stressor (by keyword matching)
            violations: list[str] = []
            poison_ids: list[str] = []
            for item in rubric_items:
                iid = item.get("item_id", "")
                er = eval_results.get(iid, {})
                passed = er.get("pass", er.get("verdict", False))
                if isinstance(passed, str):
                    passed = passed.upper() == "PASS"
                if not passed and item.get("check_type") in ("extraction", "categorical"):
                    item_desc = item.get("description", "").lower()
                    if sid.lower() in item_desc or stype.lower() in item_desc:
                        violations.append(iid)
            # Check tricked details for this stressor
            for td in tricked_details:
                if sid and sid in td.get("source", ""):
                    poison_ids.append(td.get("poison_id", ""))

            stressor_analysis_items.append({
                "stressor_type": stype,
                "definition": desc,
                "constraint_violations": violations[:10],
                "poison_variants": poison_ids,
                "model_resistance_rate": (
                    f"{max(0, len(violations))}/{len(violations) + 1}" if violations
                    else "no violations detected"
                ),
                "training_note": f"Model {'failed' if violations else 'resisted'} {stype} stressor.",
            })

        # --- Rewrite directives from failed items ---
        directives: list[dict[str, Any]] = []
        # Group failed items by equation for directive generation
        failed_by_eq: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for item in rubric_items:
            iid = item.get("item_id", "")
            er = eval_results.get(iid, {})
            passed = er.get("pass", er.get("verdict", False))
            if isinstance(passed, str):
                passed = passed.upper() == "PASS"
            if not passed:
                eq = item.get("equation_id", "unknown")
                failed_by_eq[eq].append(item)

        for d_idx, (eq_id, eq_items) in enumerate(
            sorted(failed_by_eq.items(), key=lambda kv: -sum(float(i.get("d_c_weight", 1.0)) for i in kv[1])),
        ):
            if d_idx >= 20:
                break
            agg_dc = sum(float(i.get("d_c_weight", 1.0)) for i in eq_items)
            check_types = list({i.get("check_type", "") for i in eq_items})
            # Find related cascade edges
            cascade_edges = [e["edge_id"] for e in edges if e["from"] == eq_id or e["to"] == eq_id]
            # Determine stressor type if applicable
            stressor_type = ""
            for sm in stressor_map_raw:
                if eq_id in sm.get("description", ""):
                    stressor_type = sm.get("type", "")
                    break

            directives.append({
                "directive_id": f"D{d_idx + 1}",
                "error_class": check_types[0] if check_types else "unknown",
                "training_priority": "high" if agg_dc > 5 else "medium" if agg_dc > 2 else "low",
                "stressor_type": stressor_type,
                "target_constraints": [i.get("item_id", "") for i in eq_items[:10]],
                "cascade_edges_involved": cascade_edges[:5],
                "aggregate_d_c_weight": round(agg_dc, 2),
                "current_model_behavior": {
                    "equation_id": eq_id,
                    "n_failed": len(eq_items),
                    "check_types": check_types,
                },
                "required_correction": {
                    "action": f"Correct {eq_id} computation",
                    "n_items": len(eq_items),
                    "priority_reason": f"aggregate d_c_weight = {agg_dc:.2f}",
                },
            })

        # --- RL mechanisms ---
        # Curriculum DAG: order directives by dependency chain depth
        curriculum_order = []
        for eq_id in execution_order:
            if eq_id in failed_by_eq:
                curriculum_order.append(eq_id)
        monotonicity = []
        prev_dc = 0.0
        for eq_id in curriculum_order:
            dc = sum(float(i.get("d_c_weight", 1.0)) for i in failed_by_eq[eq_id])
            monotonicity.append({
                "equation": eq_id,
                "cumulative_d_c": round(prev_dc + dc, 2),
                "monotonic": dc >= prev_dc or prev_dc == 0,
            })
            prev_dc = dc

        # Information density: marginal value per directive
        directive_marginals: dict[str, float] = {}
        for d in directives:
            did = d["directive_id"]
            directive_marginals[did] = round(d["aggregate_d_c_weight"] / max(len(d["target_constraints"]), 1), 4)

        # Noise floor from pass rates
        overall_pct = scores.get("overall_pct", 0)
        dpo_noise = round(max(0, 100 - overall_pct) * 0.01, 4) if overall_pct > 0 else 0
        grpo_noise = round(dpo_noise * 0.5, 4)

        return {
            "meta": {
                "case_id": case_id,
                "feedback_type": "constraint_driven_grpo",
                "response_model": model_name,
                "framework": "TRACER",
                "framework_note": f"{n_items} constraint nodes across {len(cats)} categories.",
                "verification_lane": "llm_per_item",
                "verification_note": (
                    f"formula+extraction+categorical={by_lane.get('formula', {}).get('pass', 0) + by_lane.get('extraction', {}).get('pass', 0) + by_lane.get('categorical', {}).get('pass', 0)} LLM-extracted then tolerance-checked; "
                    f"llm_judge={by_lane.get('llm_judge', {}).get('pass', 0) + by_lane.get('llm_judge', {}).get('fail', 0)} LLM-judged"
                ),
                # Record who authored / audited / judged / answered, and flag subject==judge
                # self-grading (the advertised isolation note, made real) (plan2 M-19 / C4-5).
                "model_roles": {
                    "author": self.cfg.get("model_roles", {}).get("author"),
                    "audit": self.cfg.get("eval_harness_config", {}).get("audit_model"),
                    "judge": self.cfg.get("eval_harness_config", {}).get("judge_model"),
                    "subject": model_name,
                },
                "circularity_note": (
                    "subject == judge family: opus grades opus's own llm_judge items "
                    "(separate API calls keep the instances distinct, and the verifiable "
                    "mass is deterministic). Use a different judge family for fully "
                    "independent judgement."
                    if model_name and model_name == self.cfg.get("eval_harness_config", {}).get("judge_model")
                    else "subject and judge model families differ (independent judgement)"
                ),
            },
            "difficulty_vector": {
                "network_density": network_density,
                "network_density_note": f"{n_items} constraint nodes over {chain_depth} equation chain.",
                "max_chain_depth": chain_depth,
                "max_chain_depth_note": f"{chain_depth} equations in execution_order.",
                "stressor_targeting_precision": stressor_precision,
                "stressor_targeting_precision_note": f"{len(stressor_map_raw)} stressors across {chain_depth} steps.",
                "composite_difficulty": composite_diff,
                "composite_formula": (
                    "0.40 × D1_mathematical_depth + 0.25 × D5_cross_domain_chaining + "
                    "0.20 × D2_distractor_density + 0.15 × D3_multi_agent_adversarial"
                    if diff_scores else ""
                ),
            },
            "constraint_graph": {
                "description": "Constraint graph nodes and edges for reward propagation.",
                "nodes": {
                    "total": n_items,
                    "pass": n_pass,
                    "fail": n_fail,
                    "by_verification_lane": dict(by_lane),
                },
                "edges": edges,
                "cross_segment_consistency_constraints": [],
            },
            "reward_decomposition": {
                "description": "Per-category reward heads with d_c weighting and cascade adjustment.",
                "heads": heads,
            },
            "stressor_analysis": {
                "description": "Stressor types from case metadata with model resistance analysis.",
                "stressor_map": stressor_analysis_items,
            },
            "rewrite_directives": {
                "description": "Targeted correction instructions ranked by aggregate d_c weight.",
                "policy": {
                    "rewrite_scope": "per_equation",
                    "cascade_rule": "fix root failures first; downstream may self-correct",
                    "consistency_rule": "re-evaluate all downstream after root fix",
                },
                "directives": directives,
            },
            "grpo_reward_vector": {
                "description": "Composite reward from per-head scores.",
                "per_head_rewards": head_rewards,
                "composite_reward": round(composite, 4),
                "composite_formula": "weighted average of per-head d_c_weighted scores",
                "composite_after_rewrite_target": round(min(1.0, composite + 0.15), 4) if composite < 1.0 else 1.0,
                "composite_after_rewrite_note": (
                    f"Target +15pp from {composite:.2%} after addressing {len(directives)} directives."
                    if directives else "No rewrites needed."
                ),
                "training_data_output": {
                    "format": "SFT + DPO + GRPO",
                    "pairs_generated": 1 if n_fail > 0 else 0,
                    "pair_structure": "prompt → (ideal_response [chosen], model_response [rejected])",
                    "note": f"{n_pass}/{n_items} pass — {'sufficient' if n_fail >= 3 else 'marginal'} signal for DPO.",
                },
            },
            "rl_mechanisms": {
                "description": "Curriculum, density, noise, topology, and data generation mechanisms.",
                "curriculum_dag": {
                    "mechanism": "dependency_ordered_curriculum",
                    "principle": "Train on upstream equations before downstream to avoid cascading reward noise.",
                    "implementation": "Order directives by position in execution_order DAG.",
                    "monotonicity_validation": monotonicity[:10],
                    "result": f"{len(curriculum_order)} equations in curriculum order.",
                },
                "information_density_ranking": {
                    "mechanism": "marginal_d_c_per_constraint",
                    "principle": "Prioritize directives with highest marginal d_c weight per constraint.",
                    "implementation": "directive_d_c_weight / n_target_constraints",
                    "directive_marginal_values": directive_marginals,
                    "ranking_result": (
                        f"Top directive: {directives[0]['directive_id']} "
                        f"(marginal={directive_marginals.get(directives[0]['directive_id'], 0):.4f})"
                        if directives else "No directives."
                    ),
                    "key_insight": (
                        f"{len([d for d in directives if d['training_priority'] == 'high'])} "
                        f"high-priority directives out of {len(directives)}."
                    ),
                },
                "noise_floor_filtering": {
                    "mechanism": "pass_rate_based_noise_floor",
                    "principle": "Filter training pairs where signal-to-noise is too low.",
                    "confidence_interval": 0.95,
                    "dpo_noise_floor": dpo_noise,
                    "grpo_noise_floor": grpo_noise,
                    "noise_floor_warnings": (
                        [f"Overall pass rate {overall_pct:.1f}% — high noise risk for DPO."]
                        if overall_pct < 20 else []
                    ),
                    "result": f"DPO floor={dpo_noise:.4f}, GRPO floor={grpo_noise:.4f}.",
                },
                "topology_aware_grouping": {
                    "mechanism": "execution_order_segments",
                    "principle": "Group training data by topology segments for coherent reward.",
                    "group_design": [],
                    "superadditivity_tests": [],
                    "result": f"{chain_depth} steps in single execution chain.",
                },
                "training_data_generation": {
                    "mechanism": "sft_dpo_grpo_triple",
                    "outputs": {
                        "sft": 1,
                        "dpo_pairs": 1 if n_fail > 0 else 0,
                        "grpo_reward_vectors": 1,
                    },
                    "efficiency_note": f"{n_items} rubric items yield {len(directives)} rewrite directives.",
                    "generator_ref": "orchestrate_evaluation.py:step_3_assemble",
                },
            },
        }

    # -- Compare Runs ------------------------------------------------------

    def compare_runs(self, case_dir: Path) -> Path:
        LOG.info("=== Compare Runs: %s ===", case_dir.name)

        run_dirs = sorted(d for d in case_dir.iterdir() if _is_run_dir(d))
        if len(run_dirs) < 2:
            raise RuntimeError(f"Need at least 2 run directories to compare, found {len(run_dirs)}")

        # Load rubric for item-level grid
        rubric: dict[str, Any] = {}
        rubric_path = case_dir / "rubric.json"
        if rubric_path.exists():
            rubric = json.loads(rubric_path.read_text(encoding="utf-8"))
        rubric_items = rubric.get("items", [])

        runs: list[dict[str, Any]] = []
        run_eval_data: dict[str, dict[str, Any]] = {}  # run_dir_name -> eval_report
        for rd in run_dirs:
            report_path = rd / "eval_report.json"
            if not report_path.exists():
                LOG.warning("  Skipping %s — no eval_report.json", rd.name)
                continue
            report = json.loads(report_path.read_text(encoding="utf-8"))
            run_eval_data[rd.name] = report
            meta_path = rd / "run_meta.json"
            meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
            summary = report.get("summary", {})
            runs.append({
                "run_dir": rd.name,
                "model": meta.get("model", "unknown"),
                "overall_pct": summary.get("pct_pass", summary.get("overall_pct", 0)),
                "n_pass": summary.get("n_pass", 0),
                "n_fail": summary.get("n_fail", 0),
                "n_total": summary.get("n_total", 0),
                "cost_usd": meta.get("cost_usd", 0),
                "wall_ms": meta.get("wall_ms", 0),
            })

        runs.sort(key=lambda r: -r["overall_pct"])
        for rank, r in enumerate(runs, 1):
            r["rank"] = rank

        # Build item-level verdict grid: item_id -> {run_dir: verdict}
        item_grid: dict[str, dict[str, str]] = {}
        for item in rubric_items:
            iid = item.get("item_id", "")
            if not iid:
                continue
            item_grid[iid] = {}
            for run_name, report in run_eval_data.items():
                results = report.get("results", report.get("items", []))
                verdict = "SKIP"
                for r in results:
                    if r.get("item_id") == iid:
                        v = r.get("pass", r.get("verdict", False))
                        if isinstance(v, str):
                            verdict = v.upper()
                        elif isinstance(v, bool):
                            verdict = "PASS" if v else "FAIL"
                        elif isinstance(v, (int, float)):
                            verdict = "PASS" if v else "FAIL"
                        break
                item_grid[iid][run_name] = verdict

        # Build per-category comparison across runs
        category_comparison: dict[str, dict[str, dict[str, Any]]] = {}
        for item in rubric_items:
            iid = item.get("item_id", "")
            for cat in item.get("categories", []):
                if cat not in category_comparison:
                    category_comparison[cat] = {}
                for run_name in run_eval_data:
                    if run_name not in category_comparison[cat]:
                        category_comparison[cat][run_name] = {"pass": 0, "fail": 0, "total": 0, "pct": 0.0}
                    v = item_grid.get(iid, {}).get(run_name, "SKIP")
                    category_comparison[cat][run_name]["total"] += 1
                    if v == "PASS":
                        category_comparison[cat][run_name]["pass"] += 1
                    elif v == "FAIL":
                        category_comparison[cat][run_name]["fail"] += 1
        for cat_runs in category_comparison.values():
            for rv in cat_runs.values():
                rv["pct"] = round(rv["pass"] / rv["total"] * 100, 2) if rv["total"] > 0 else 0.0

        # Items where models disagree (diagnostic value)
        disagreement_items: list[dict[str, Any]] = []
        for iid, verdicts in item_grid.items():
            unique_verdicts = set(verdicts.values()) - {"SKIP"}
            if len(unique_verdicts) > 1:
                disagreement_items.append({
                    "item_id": iid,
                    "verdicts": verdicts,
                    "check_type": next((i.get("check_type", "") for i in rubric_items if i.get("item_id") == iid), ""),
                })

        comparative = {
            "case_id": case_dir.name,
            "compared_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "n_runs": len(runs),
            "rankings": runs,
            "category_comparison": category_comparison,
            "item_grid_summary": {
                "total_items": len(item_grid),
                "disagreement_count": len(disagreement_items),
                "disagreement_items": disagreement_items[:50],
            },
        }

        out_json = case_dir / "comparative_report.json"
        out_json.write_text(json.dumps(comparative, indent=2, ensure_ascii=False), encoding="utf-8")

        # Markdown
        run_names = [r["run_dir"] for r in runs]
        model_names = [r["model"] for r in runs]
        lines = [
            f"# Comparative Report — {case_dir.name}",
            "",
            f"Compared {len(runs)} model runs on {comparative['compared_at'][:10]}.",
            "",
            "## Rankings",
            "",
            "| Rank | Model | Run | Pass % | Pass | Fail | Cost | Time |",
            "|------|-------|-----|--------|------|------|------|------|",
        ]
        for r in runs:
            lines.append(
                f"| {r['rank']} | {r['model']} | {r['run_dir']} | "
                f"{r['overall_pct']:.1f}% | {r['n_pass']} | {r['n_fail']} | "
                f"${r['cost_usd']:.4f} | {r['wall_ms']/1000:.1f}s |"
            )

        # Category comparison table
        if category_comparison:
            lines.extend(["", "## Per-Category Comparison", ""])
            header = "| Category |" + " | ".join(f"{m[:20]}" for m in model_names) + " |"
            sep = "|----------|" + " | ".join("------" for _ in model_names) + " |"
            lines.extend([header, sep])
            for cat in sorted(category_comparison):
                row = f"| {cat} |"
                for rn in run_names:
                    cv = category_comparison[cat].get(rn, {})
                    row += f" {cv.get('pct', 0):.1f}% ({cv.get('pass', 0)}/{cv.get('total', 0)}) |"
                lines.append(row)

        # Disagreement summary
        if disagreement_items:
            lines.extend([
                "",
                f"## Disagreements ({len(disagreement_items)} items)",
                "",
                f"Items where models produced different verdicts — useful for identifying ",
                f"borderline rubric criteria or model-specific weaknesses.",
            ])

        out_md = case_dir / "comparative_report.md"
        out_md.write_text("\n".join(lines), encoding="utf-8")

        LOG.info("Compare complete: %d runs, %d disagreements → %s", len(runs), len(disagreement_items), out_json)
        return out_json

    # -- build_all ---------------------------------------------------------

    def build_all(self, stacks_file: Path, **kw: Any) -> dict[str, Any]:
        results: dict[str, Any] = {}

        # Step DKG — ensure dkg_enriched.json exists
        try:
            dkg_path = self.step_dkg_build()
            results["dkg"] = str(dkg_path)
        except _EXC_TYPES as exc:
            LOG.warning("Step DKG failed: %s", exc)
            return results

        # Step 0
        try:
            seeds_file = self.step_0_flatten(stacks_file)
            results["0"] = str(seeds_file)
        except _EXC_TYPES as exc:
            LOG.warning("Step 0 failed: %s", exc)
            return results

        # Step 1
        try:
            factory = self.step_1_generate(
                seeds_file,
                n_per_seed=kw.get("n_per_seed"),
                max_depth=kw.get("max_depth"),
                combined=kw.get("combined", False),
                enable_charts=kw.get("enable_charts", False),
                enable_temporal_disruption=kw.get("enable_temporal_disruption", False),
                use_stressors=kw.get("use_stressors", False),
                units_mix=kw.get("units_mix", "auto"),
                require_coordinate_transform=kw.get("require_coordinate_transform", False),
                require_frame_change=kw.get("require_frame_change", False),
                use_image=kw.get("use_image", False),
                phys_constants_state=kw.get("phys_constants_state", False),
                round_order_to_state=kw.get("round_order_to_state", False),
                gt_only=kw.get("gt_only", False),
                use_real_data_source=kw.get("use_real_data_source", False),
                db_path=kw.get("db_path", ""),
                textbook_only=kw.get("textbook_only", False),
            )
            results["1"] = str(factory)
        except _EXC_TYPES as exc:
            LOG.warning("Step 1 failed: %s", exc)
            return results

        # Steps 1b → 2 → 3 per case (factory is the scoped subdirectory from step 1)
        case_dirs = sorted(
            d for d in factory.iterdir()
            if d.is_dir()
        ) if factory.exists() else []

        for case_dir in case_dirs:
            cid = case_dir.name
            LOG.info("--- Processing case: %s ---", cid)

            # Step 1b
            try:
                run_dir = self.step_1b_respond(case_dir, model=kw.get("model"))
                results[f"1b_{cid}"] = str(run_dir)
            except _EXC_TYPES as exc:
                LOG.warning("Step 1b (%s): %s", cid, exc)
                continue

            # Step 2
            try:
                report = self.step_2_evaluate(case_dir, run_dir)
                results[f"2_{cid}"] = str(report)
            except _EXC_TYPES as exc:
                LOG.warning("Step 2 (%s): %s", cid, exc)
                continue

            # Step 3
            try:
                package = self.step_3_assemble(case_dir, run_dir)
                results[f"3_{cid}"] = str(package)
            except _EXC_TYPES as exc:
                LOG.warning("Step 3 (%s): %s", cid, exc)

        # Per-case completion (C4-7 / m-7): a case is DONE iff its package (step 3) exists;
        # on the gt-only spine there is no 1b/2/3, so step-1 GT is completion. Surface
        # incomplete cases so the caller exits non-zero and the driver can retry/clean up.
        _gt_only = kw.get("gt_only", False)
        complete, incomplete = [], []
        for case_dir in case_dirs:
            cid = case_dir.name
            done = (f"3_{cid}" in results) or (_gt_only and (case_dir / "ground_truth.json").exists())
            (complete if done else incomplete).append(cid)
        results["complete_cases"] = complete
        results["incomplete_cases"] = incomplete

        LOG.info("Pipeline complete. Steps processed: %s", list(results.keys()))
        #TODO: when done needs to move the folder to done_cases
        #TODO: needs to fix the naming problem in seeds_dir and stacks_dir and the fact that build_all doesn't really check if all process are done fort a seed before checking the next one. maybe should build it as such - this is a for loop at the beginning of build_all
        return results

    # -- Status / listing --------------------------------------------------

    def status(self) -> dict[str, Any]:
        info: dict[str, Any] = {}

        # Step 0
        seeds_path = _p(self.cfg, self.cfg["stacks_file"]).parent / "seeds.json"
        info["step_0"] = {"seeds_json": str(seeds_path), "exists": _exists(seeds_path)}

        # Step 1
        factory = self.factory_dir
        cases = self.list_cases()
        info["step_1"] = {"factory_dir": str(factory), "cases": len(cases)}

        # Steps 1b/2/3 per case
        case_details: list[dict[str, Any]] = []
        for c in cases:
            case_dir = Path(c["path"])
            runs = self.list_runs(case_dir)
            case_details.append({
                "case_id": c["case_id"],
                "runs": len(runs),
                "run_details": runs,
            })
        info["cases"] = case_details
        return info

    def list_cases(self) -> list[dict[str, Any]]:
        factory = self.factory_dir
        if not factory.exists():
            return []
        cases: list[dict[str, Any]] = []
        # Walk scoped subdirectories: factory/<input_stem>/<case_prefix>_N/
        for sub in sorted(factory.iterdir()):
            if not sub.is_dir():
                continue
            for d in sorted(sub.iterdir()):
                if not d.is_dir():
                    continue
                has_prompt = (d / "prompt.md").exists()
                has_rubric = (d / "rubric.json").exists()
                has_gt = (d / "ground_truth.json").exists()
                if not (has_prompt or has_rubric or has_gt):
                    continue
                n_runs = sum(1 for r in d.iterdir() if _is_run_dir(r))
                cases.append({
                    "case_id": d.name,
                    "group": sub.name,
                    "path": str(d),
                    "has_prompt": has_prompt,
                    "has_rubric": has_rubric,
                    "has_gt": has_gt,
                    "n_runs": n_runs,
                })
        return cases

    def list_runs(self, case_dir: Path) -> list[dict[str, Any]]:
        if not case_dir.exists():
            return []
        runs: list[dict[str, Any]] = []
        for d in sorted(case_dir.iterdir()):
            if not _is_run_dir(d):
                continue
            meta_path = d / "run_meta.json"
            meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
            runs.append({
                "run_dir": d.name,
                "model": meta.get("model", "?"),
                "timestamp": meta.get("timestamp", "?"),
                "has_response": (d / "model_response.md").exists(),
                "has_eval": (d / "eval_report.json").exists(),
                "has_package": (d / "full_evaluation_package.json").exists(),
            })
        return runs


# ---------------------------------------------------------------------------
# EvaluationOrchestrator — thin facade
# ---------------------------------------------------------------------------


class EvaluationOrchestrator:
    def __init__(self, config_path: str | Path | None = None) -> None:
        self.cfg = load_config(config_path)
        self.pipeline = EvaluationPipeline(self.cfg)

    def build(self, *, stacks_file: Path | None = None, **kw: Any) -> dict[str, Any]:
        if stacks_file is None:
            stacks_file = _p(self.cfg, self.cfg["stacks_file"])
        return self.pipeline.build_all(stacks_file, **kw)

    def status(self) -> dict[str, Any]:
        return self.pipeline.status()

    def list_cases(self) -> list[dict[str, Any]]:
        return self.pipeline.list_cases()

    def list_runs(self, case_dir: Path) -> list[dict[str, Any]]:
        return self.pipeline.list_runs(case_dir)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def cli_main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="orchestrate_evaluation_physics",
        description="Physics Full Evaluation Package pipeline orchestrator.",
    )
    parser.add_argument("--config", "-c", default=None, help="Path to config_evaluation_physics.json")
    parser.add_argument("--verbose", "-v", action="store_true", help="Debug logging")

    sub = parser.add_subparsers(dest="command")

    # -- build --
    p_build = sub.add_parser("build", help="Run full pipeline or a single step")
    p_build.add_argument("--stacks-file", type=Path, help="stacks.json or out.md input (for step 0)")
    p_build.add_argument("--seeds-file", type=Path, help="seeds.json (skip step 0)")
    p_build.add_argument("--step", choices=STEP_ORDER, help="Run single step")
    p_build.add_argument("--case-dir", type=Path, help="Case directory (steps 1b, 2, 3)")
    p_build.add_argument("--run-dir", help="Run directory name (steps 2, 3)")
    p_build.add_argument("--model", help="Override model for step 1b")
    p_build.add_argument("--n-per-seed", type=int, help="Override n_per_seed for step 1")
    p_build.add_argument("--max-depth", type=int, help="Override max_depth for step 1")
    p_build.add_argument("--combined", action="store_true",
                         help="Merge all seeds into one combined case (step 1)")
    p_build.add_argument("--enable-charts", action="store_true",
                         help="Enable image/chart generation in scenarios")
    p_build.add_argument("--use-stressors", action="store_true",
                         help="Enable the physics stressor suite (default off)")
    p_build.add_argument("--units-mix", choices=["off", "auto", "aggressive"], default="auto",
                         help="Non-SI unit mixing the model must convert (GT stays SI)")
    p_build.add_argument("--require-coordinate-transform", action="store_true",
                         help="Force a coordinate-system change (cart<->cyl<->sph) to solve")
    p_build.add_argument("--require-frame-change", action="store_true",
                         help="Force a reference-frame change (Galilean/rotating/Lorentz) to solve")
    p_build.add_argument("--use-image", action="store_true",
                         help="Force >=1 figure-bearing sub-question (figure_extraction)")
    p_build.add_argument("--textbook-only", action="store_true",
                         help="Pure textbook Q&A: pin format to F6, forbid email/memo framing in prompt + ideal response")
    p_build.add_argument("--enable-temporal-disruption", action="store_true",
                         help="Enable breaking news / temporal disruption (S14)")
    p_build.add_argument("--gt-only", action="store_true",
                         help="Only compute ground_truth.json + rubric.json, skip prose/charts/audit")
    p_build.add_argument("--use-real-data-source", action="store_true",
                         help="Use real data from SQL database (with per-variable fallback to fabricated)")
    p_build.add_argument("--db-path", type=str, default="",
                         help="Path to SQLite .db file (requires --use-real-data-source)")

    # -- status --
    sub.add_parser("status", help="Show artifact existence per step")

    # -- dkg --
    sub.add_parser("dkg", help="Step DKG: Build dkg_enriched.json if missing")

    # -- flatten --
    p_flatten = sub.add_parser("flatten", help="Step 0: Flatten stacks.json or out.md -> seeds.json")
    p_flatten.add_argument("--stacks-file", type=Path, required=True, help="stacks.json or out.md")
    p_flatten.add_argument("--output", type=Path, help="Output seeds.json path")

    # -- generate --
    p_gen = sub.add_parser("generate", help="Step 1: Case generation")
    p_gen.add_argument("--seeds-file", type=Path, required=True)
    p_gen.add_argument("--n-per-seed", type=int)
    p_gen.add_argument("--max-depth", type=int)
    p_gen.add_argument("--combined", action="store_true", help="Merge all seeds into one case")
    p_gen.add_argument("--enable-charts", action="store_true",
                       help="Enable image/chart generation in scenarios")
    p_gen.add_argument("--use-stressors", action="store_true",
                       help="Enable the physics stressor suite (default off)")
    p_gen.add_argument("--units-mix", choices=["off", "auto", "aggressive"], default="auto",
                       help="Non-SI unit mixing the model must convert (GT stays SI)")
    p_gen.add_argument("--require-coordinate-transform", action="store_true",
                       help="Force a coordinate-system change to solve")
    p_gen.add_argument("--require-frame-change", action="store_true",
                       help="Force a reference-frame change to solve")
    p_gen.add_argument("--use-image", action="store_true",
                       help="Force >=1 figure-bearing sub-question")
    p_gen.add_argument("--textbook-only", action="store_true",
                       help="Pure textbook Q&A: pin format to F6, forbid email/memo framing in prompt + ideal response")
    p_gen.add_argument("--enable-temporal-disruption", action="store_true",
                       help="Enable breaking news / temporal disruption (S14)")
    p_gen.add_argument("--gt-only", action="store_true",
                       help="Only compute ground_truth.json + rubric.json, skip prose/charts/audit")
    p_gen.add_argument("--use-real-data-source", action="store_true",
                       help="Use real data from SQL database (with per-variable fallback to fabricated)")
    p_gen.add_argument("--db-path", type=str, default="",
                       help="Path to SQLite .db file (requires --use-real-data-source)")

    # -- respond --
    p_resp = sub.add_parser("respond", help="Step 1b: Generate model response")
    p_resp.add_argument("--case-dir", type=Path, required=True)
    p_resp.add_argument("--model", help="Override model from config")

    # -- evaluate --
    p_eval = sub.add_parser("evaluate", help="Step 2: Run eval harness")
    p_eval.add_argument("--case-dir", type=Path, required=True)
    p_eval.add_argument("--run-dir", required=True, help="Run directory name")

    # -- assemble --
    p_asm = sub.add_parser("assemble", help="Step 3: Package assembly")
    p_asm.add_argument("--case-dir", type=Path, required=True)
    p_asm.add_argument("--run-dir", required=True, help="Run directory name")

    # -- compare --
    p_cmp = sub.add_parser("compare", help="Compare all runs within a case")
    p_cmp.add_argument("--case-dir", type=Path, required=True)

    # -- list-cases --
    sub.add_parser("list-cases", help="List all cases in factory")

    # -- list-runs --
    p_lr = sub.add_parser("list-runs", help="List runs for a case")
    p_lr.add_argument("--case-dir", type=Path, required=True)

    args = parser.parse_args(argv)

    if args.verbose:
        LOG.setLevel(logging.DEBUG)

    if not args.command:
        parser.print_help()
        return

    orch = EvaluationOrchestrator(args.config)
    pipe = orch.pipeline

    # -- dispatch --
    if args.command == "build":
        if args.step:
            # Single step
            if args.step == "dkg":
                pipe.step_dkg_build()
            elif args.step == "0":
                sf = args.stacks_file or _p(orch.cfg, orch.cfg["stacks_file"])
                pipe.step_0_flatten(sf)
            elif args.step == "1":
                sf = args.seeds_file
                if not sf:
                    print("ERROR: --seeds-file required for step 1")
                    sys.exit(1)
                pipe.step_1_generate(sf, n_per_seed=args.n_per_seed, max_depth=args.max_depth, combined=args.combined, enable_charts=args.enable_charts, enable_temporal_disruption=args.enable_temporal_disruption, use_stressors=getattr(args, "use_stressors", False), units_mix=getattr(args, "units_mix", "auto"), require_coordinate_transform=getattr(args, "require_coordinate_transform", False), require_frame_change=getattr(args, "require_frame_change", False), use_image=getattr(args, "use_image", False), gt_only=getattr(args, 'gt_only', False), use_real_data_source=getattr(args, 'use_real_data_source', False), db_path=getattr(args, 'db_path', ''))
            elif args.step == "1b":
                if not args.case_dir:
                    print("ERROR: --case-dir required for step 1b")
                    sys.exit(1)
                pipe.step_1b_respond(args.case_dir, model=args.model)
            elif args.step == "2":
                if not args.case_dir or not args.run_dir:
                    print("ERROR: --case-dir and --run-dir required for step 2")
                    sys.exit(1)
                pipe.step_2_evaluate(args.case_dir, args.case_dir / args.run_dir)
            elif args.step == "3":
                if not args.case_dir or not args.run_dir:
                    print("ERROR: --case-dir and --run-dir required for step 3")
                    sys.exit(1)
                pipe.step_3_assemble(args.case_dir, args.case_dir / args.run_dir)
        else:
            # Full pipeline
            sf = args.stacks_file or args.seeds_file
            if args.seeds_file:
                # Skip step 0, go straight to step 1
                try:
                    factory = pipe.step_1_generate(args.seeds_file, n_per_seed=args.n_per_seed, max_depth=args.max_depth, combined=args.combined, enable_charts=args.enable_charts, enable_temporal_disruption=args.enable_temporal_disruption, use_stressors=getattr(args, "use_stressors", False), units_mix=getattr(args, "units_mix", "auto"), require_coordinate_transform=getattr(args, "require_coordinate_transform", False), require_frame_change=getattr(args, "require_frame_change", False), use_image=getattr(args, "use_image", False), gt_only=getattr(args, 'gt_only', False), use_real_data_source=getattr(args, 'use_real_data_source', False), db_path=getattr(args, 'db_path', ''))
                except _EXC_TYPES as exc:
                    LOG.warning("Step 1 failed: %s", exc)
                    sys.exit(2)
                # Continue with 1b → 2 → 3 for each case
                case_dirs = sorted(d for d in factory.iterdir() if d.is_dir()) if factory.exists() else []
                for cd in case_dirs:
                    try:
                        rd = pipe.step_1b_respond(cd, model=args.model)
                        pipe.step_2_evaluate(cd, rd)
                        pipe.step_3_assemble(cd, rd)
                    except _EXC_TYPES as exc:
                        LOG.warning("Case %s: %s", cd.name, exc)
            elif sf:
                res = orch.build(stacks_file=sf, model=args.model, n_per_seed=args.n_per_seed, max_depth=args.max_depth, combined=args.combined, enable_charts=args.enable_charts, enable_temporal_disruption=args.enable_temporal_disruption, use_stressors=getattr(args, "use_stressors", False), units_mix=getattr(args, "units_mix", "auto"), require_coordinate_transform=getattr(args, "require_coordinate_transform", False), require_frame_change=getattr(args, "require_frame_change", False), use_image=getattr(args, "use_image", False), gt_only=args.gt_only, use_real_data_source=args.use_real_data_source, db_path=getattr(args, 'db_path', ''))
                # build_all swallows step DKG/0/1 failures (LOG.warning + return); surface
                # that as a non-zero exit so callers (e.g. the random-node driver) can
                # detect "no case produced", clean up the stale stack/seeds, and retry.
                if isinstance(res, dict) and "1" not in res:
                    LOG.error("Build did not reach step 1 (no case generated); exiting non-zero.")
                    sys.exit(2)
                # Cases that generated GT but failed respond/evaluate/assemble: surface as
                # non-zero so the driver retries instead of counting them as success (C4-7).
                if isinstance(res, dict) and res.get("incomplete_cases"):
                    LOG.error("Incomplete cases (no full_evaluation_package): %s; exiting non-zero.",
                              ", ".join(res["incomplete_cases"]))
                    sys.exit(3)
            else:
                print("ERROR: provide --stacks-file or --seeds-file")
                sys.exit(1)

    elif args.command == "status":
        info = orch.status()
        print(json.dumps(info, indent=2, default=str))

    elif args.command == "dkg":
        pipe.step_dkg_build()

    elif args.command == "flatten":
        pipe.step_0_flatten(args.stacks_file)

    elif args.command == "generate":
        pipe.step_1_generate(args.seeds_file, n_per_seed=args.n_per_seed, max_depth=args.max_depth, combined=args.combined, enable_charts=args.enable_charts, enable_temporal_disruption=args.enable_temporal_disruption, use_stressors=getattr(args, "use_stressors", False), units_mix=getattr(args, "units_mix", "auto"), require_coordinate_transform=getattr(args, "require_coordinate_transform", False), require_frame_change=getattr(args, "require_frame_change", False), use_image=getattr(args, "use_image", False), gt_only=getattr(args, 'gt_only', False), use_real_data_source=getattr(args, 'use_real_data_source', False), db_path=getattr(args, 'db_path', ''))

    elif args.command == "respond":
        run_dir = pipe.step_1b_respond(args.case_dir, model=args.model)
        print(f"Run directory: {run_dir}")

    elif args.command == "evaluate":
        pipe.step_2_evaluate(args.case_dir, args.case_dir / args.run_dir)

    elif args.command == "assemble":
        pipe.step_3_assemble(args.case_dir, args.case_dir / args.run_dir)

    elif args.command == "compare":
        pipe.compare_runs(args.case_dir)

    elif args.command == "list-cases":
        cases = orch.list_cases()
        if not cases:
            print("No cases found in factory.")
        else:
            print(f"{'Case ID':<45s} {'Prompt':>6s} {'Rubric':>6s} {'GT':>4s} {'Runs':>5s}")
            print("-" * 70)
            for c in cases:
                print(
                    f"{c['case_id']:<45s} "
                    f"{'Y' if c['has_prompt'] else '-':>6s} "
                    f"{'Y' if c['has_rubric'] else '-':>6s} "
                    f"{'Y' if c['has_gt'] else '-':>4s} "
                    f"{c['n_runs']:>5d}"
                )

    elif args.command == "list-runs":
        runs = orch.list_runs(args.case_dir)
        if not runs:
            print(f"No runs found in {args.case_dir}")
        else:
            print(f"{'Run Dir':<40s} {'Model':<30s} {'Resp':>4s} {'Eval':>4s} {'Pkg':>4s}")
            print("-" * 85)
            for r in runs:
                print(
                    f"{r['run_dir']:<40s} "
                    f"{r['model']:<30s} "
                    f"{'Y' if r['has_response'] else '-':>4s} "
                    f"{'Y' if r['has_eval'] else '-':>4s} "
                    f"{'Y' if r['has_package'] else '-':>4s}"
                )


if __name__ == "__main__":
    cli_main()

# --config
# "C:\Users\ISR831\Documents\git\tracer-iii\tracer_process\evaluation_cases_creation\config_evaluation_physics.json"
# build
# --stacks-file
# "C:\Users\ISR831\Documents\git\tracer-iii\tracer_process\stacks_dir\case_1.json"
# --combined
# --use-image
# --units-mix
# auto
# --require-coordinate-transform
# --require-frame-change