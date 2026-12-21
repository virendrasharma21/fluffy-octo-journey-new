#!/usr/bin/env python3
"""RLVR Case Generation System (RCGS) - adapted from TCGS Alpha 2 v4.

Processes a config directory containing:
  - rlvr_tcgs_turnkey.md   (RCGS turnkey instructions)
  - rlvr_agent_profile.md  (target agent definition)
  - rlvr_rubric.toon       (CSV rubric in TCGS format)

And generates N RLVR factory cases in parallel, each in its own folder under
data/rlvr/factory/, complete with:
  prompt.md / ideal_response.md / hidden_constraints.md /
  ground_truth.json / rubric.json / eval_harness.py / case_metadata.json

Usage:
    # Generate 5 cases from DKG chain seeds
    python scripts/generate_rlvr_cases.py \\
        --seeds eq:black-scholes-merton-d1 eq:ebit eq:wacc \\
        --n-per-seed 1 \\
        --max-depth 8 \\
        --output-dir data/rlvr/factory

    # Generate a battery from a seed file
    python scripts/generate_rlvr_cases.py \\
        --seed-file config/rlvr_seeds.json \\
        --n-per-seed 3

    # Use custom config directory
    python scripts/generate_rlvr_cases.py \\
        --config-dir config \\
        --seeds eq:ebit \\
        --n-per-seed 5
"""

from __future__ import annotations

import argparse
import csv
import functools
import hashlib
import json
import math
import os
import random
import re
import sys
import threading
import time
from collections.abc import Iterable
from typing import Any
import warnings
from concurrent.futures import ThreadPoolExecutor, as_completed
from io import StringIO
from pathlib import Path

warnings.filterwarnings("ignore")

import httpx

# Physical-coherence checker (same physical DOF stated two inconsistent ways, e.g. a source speed
# given as both v and gamma) -- sibling module in scripts/. A GT-integrity defect the ideal response
# can still reproduce, so C7/C8/C17 miss it; only this deterministic check catches it.
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from check_case_coherence_physics import analyze_gt as _coherence_analyze_gt
except Exception:  # noqa: BLE001
    _coherence_analyze_gt = None
# Deterministic per-step arithmetic verifier (C30): re-evaluates the author's machine-readable
# worked_steps against the frozen GT so the shown arithmetic cannot silently disagree with it
# (symbolic drift 'a+b vs a-b'; forced 'the result was 3'). Sibling module, no LLM.
try:
    from check_worked_arithmetic_physics import verify_worked_steps as _verify_worked_steps
except Exception:  # noqa: BLE001
    _verify_worked_steps = None
# Deterministic C36(b) (terminal): the last value the response computes must be the SINK's,
# not an interior waypoint. C36 is already an LLM verdict and already required -- and it still
# passed 4 report_physics.md blockers whose declared answer was a waypoint. Comparing two
# floats is the right instrument for that; closure (C36a) stays with the judge.
try:
    from check_terminal_answer_physics import verify_terminal_answer as _verify_terminal_answer
except Exception:  # noqa: BLE001
    _verify_terminal_answer = None
# C39: regime coherence. The deterministic layer only MEASURES (regime_evidence + the fired
# branch guard); this judges those numbers against the corpus docstrings, because deciding
# whether "non-relativistic" and "v << c" name the same regime is a language judgment and a
# threshold on bucketed labels would reject healthy cases straddling a textbook boundary.
try:
    from check_regime_coherence_physics import verify_regime_coherence as _verify_regime_coherence
except Exception:  # noqa: BLE001
    _verify_regime_coherence = None
# C29-DET / C46 / C47 / C48 / C50 -- deterministic ask-vs-answer gates added by stump-audit-4;
# C51 (GT physical plausibility) added by the bad-physics audit.
# Each is a relation between two artefacts (manifest<->inputs_used, prompt unit<->sink unit,
# function literal<->prompt, sink<->tolerance, stated relation<->final_answer) -- exactly the
# judgement the single LLM auditor gets wrong while holding ~40 of them at once.
try:
    from tracer_kb.rlvr_physics.ask_gates import (
        check_ask_unit_parity as _ask_unit_parity,
        check_baked_literals as _baked_literals,
        check_gt_plausibility as _gt_plausibility,
        check_imperative_formula as _imperative_formula,
        check_stressor_consumed as _stressor_consumed,
        check_zero_sink as _zero_sink,
    )
    _ASK_GATES_UNAVAILABLE = ""
except Exception as _ask_gate_exc:  # noqa: BLE001
    # FIX-8 (bad-physics audit). This fallback used to be SILENT: one import error nulled all
    # five gates, every call site no-ops via `if _zero_sink else []`, and the run proceeded to
    # bank cases that were never checked -- indistinguishable, in the log and in the output,
    # from a run where all five gates passed. Same failure shape as a provider answering
    # HTTP 200 with an error body. Now it is loud at startup AND recorded per case
    # (`gates_unavailable` in the audit report), so a corpus carries the evidence that it was
    # generated ungated instead of silently looking clean.
    _ask_unit_parity = _baked_literals = _imperative_formula = None
    _stressor_consumed = _zero_sink = _gt_plausibility = None
    _ASK_GATES_UNAVAILABLE = f"{type(_ask_gate_exc).__name__}: {_ask_gate_exc}"
    print(
        "\n" + "!" * 78
        + f"\n!! DETERMINISTIC ASK-GATES UNAVAILABLE -- C29-DET / C46 / C47 / C48 / C50 are OFF."
          f"\n!! reason: {_ASK_GATES_UNAVAILABLE}"
          f"\n!! Cases generated by this run are NOT protected against: ungradable zero sinks,"
          f"\n!! prompt/sink unit mismatch, baked function literals, unconsumed stressors."
          f"\n!! Fix the import before generating a corpus you intend to keep.\n"
        + "!" * 78 + "\n",
        file=sys.stderr,
    )

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parent.parent
# PHYSICS fork: system prompt is GENERATION_SYSTEM (rcgs_v2_system_prompt_physics.md);
# turnkey/rubric_toon are finance-only and unused (signature compat); only the agent
# profile is embedded in the user message.
TURNKEY_PATH = REPO_ROOT / "config" / "rlvr_tcgs_turnkey.md"          # finance-only (unused)
AGENT_PROFILE_PATH = REPO_ROOT / "config" / "rlvr_agent_profile_physics.md"
RUBRIC_TOON_PATH = REPO_ROOT / "config" / "rlvr_rubric.toon"          # finance-only (unused)
DKG_PATH = REPO_ROOT / "data" / "graph" / "dkg_enriched_physics.json"
PHYSICS_CORPUS = REPO_ROOT / "data" / "File" / "physics_functions_01-06-2026.py"
UNIT_METADATA_PATH = REPO_ROOT / "data" / "physics" / "unit_metadata.json"
OUTPUT_DIR = REPO_ROOT / "data" / "rlvr_physics" / "factory"

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
XAI_URL = "https://api.x.ai/v1/chat/completions"  # Grok via xAI DIRECT (GROK_API_KEY)
DEEPSEEK_URL = "https://api.deepseek.com/v1/chat/completions"  # DeepSeek 1st-party (DEEPSEEK_API_KEY)
TIMEOUT = 600.0
MAX_WORKERS = 3
# Author / default generation model. Env-overridable (RCGS_DEFAULT_MODEL) so a driver -- e.g. the
# general-case physics pipeline -- can pin a different provider WITHOUT editing code; falls back to
# Opus 4.8 when unset (so callers that set no override, like the alibaba pipeline, keep Opus). The
# provider is derived from the slug by _call_llm ("claude" -> Anthropic, anything else -> OpenRouter).
DEFAULT_MODEL = os.environ.get("RCGS_DEFAULT_MODEL", "").strip() or "claude-opus-4-8"

# Unified LLM provider router -- the SINGLE routing table shared with the orchestrator and the
# alibaba_physics grading path (so the key gate, preflight, and the actual call never diverge). This
# generation SUBPROCESS is launched as `python scripts/...` (only scripts/ on sys.path), so add
# python/ before importing tracer_kb. Soft import: if the router is somehow unavailable the module
# still imports and _call_llm raises a clear routing error rather than crashing at startup.
if str(REPO_ROOT / "python") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "python"))
try:
    from tracer_kb import llm_providers as _llm  # type: ignore
except Exception:  # noqa: BLE001
    _llm = None  # type: ignore[assignment]

# --add-audits: record a per-ROUND, per-STEP audit trail into case_metadata.json['audit_trail'] so
# the examine engine can attach it to stumped.json/results.json. Set in main() from args.add_audits.
_ADD_AUDITS = False


def _audit_round_record(round_idx: int, stage: str, rep: dict, fix_applied=None) -> dict:
    """One round's audit snapshot for the client-facing trail: the verdict + issue COUNTS only
    (the verbose issue lists / per-step breakdown are intentionally omitted from the trail) + any
    fix applied this round (attempted / succeeded)."""
    rec = {
        "round": round_idx,
        "stage": stage,
        "passed": bool(rep.get("passed", False)),
        "n_critical": len(rep.get("critical_issues", []) or []),
        "n_warnings": len(rep.get("warnings", []) or []),
    }
    if fix_applied is not None:
        rec["fix_applied"] = fix_applied
    return rec

EVAL_HARNESS_TEMPLATE = '''\
#!/usr/bin/env python3
"""Evaluation harness for case {case_id}."""
from __future__ import annotations
import argparse, json, math, re

def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--response", required=True)
    p.add_argument("--verbose", action="store_true")
    args = p.parse_args()
    response = open(args.response, encoding="utf-8").read()
    rubric = json.load(open("rubric.json", encoding="utf-8"))
    nums = _extract(response)
    passed = failed = skipped = 0
    for item in rubric["items"]:
        if item["check_type"] == "formula" and isinstance(item.get("expected"), (int, float)):
            exp = item["expected"]
            if math.isnan(exp) or math.isinf(exp):
                skipped += 1
                continue
            tol = item.get("tolerance", 1e-4)
            ok = any(abs(n - exp) / max(abs(exp), 1e-10) < tol for n in nums)
            passed += ok; failed += not ok
            if args.verbose:
                print(f"  {{\'PASS\' if ok else \'FAIL\'}} {{item[\'item_id\']}}: {{exp}}")
        else:
            skipped += 1
    total = passed + failed
    print(f"\\nResults - {case_id}")
    print("=" * 50)
    print(f"  Passed: {{passed}} / {{total}} = {{passed/max(total,1)*100:.1f}}%")
    print(f"  Skipped: {{skipped}}")

def _extract(text: str) -> list[float]:
    out = []
    for m in re.finditer(r"[-+]?(?:\\d{{1,3}}(?:,\\d{{3}})+|\\d+)(?:\\.\\d+)?(?:[eE][-+]?\\d+)?", text):
        try: out.append(float(m.group().replace(",", "")))
        except ValueError: pass
    return out

if __name__ == "__main__":
    main()
'''


# ---------------------------------------------------------------------------
# LLM client
# ---------------------------------------------------------------------------

def _get_api_key(env: str) -> str:
    val = os.environ.get(env, "")
    if not val:
        for cand in [".env", REPO_ROOT / ".env"]:
            try:
                for line in Path(cand).read_text().splitlines():
                    if line.startswith(f"{env}="):
                        val = line.split("=", 1)[1].strip()
                        os.environ[env] = val
                        break
            except FileNotFoundError:
                pass
    return val


# Audit / verification sub-model. Env-overridable (RCGS_AUDIT_MODEL) so a driver can run the auditor
# on the same provider as the author (e.g. everything on OpenRouter); falls back to Opus 4.8 when
# unset (the alibaba pipeline sets no override -> keeps Opus). Provider derived from the slug by _call_llm.
AUDIT_MODEL = os.environ.get("RCGS_AUDIT_MODEL", "").strip() or "claude-opus-4-8"   # physics default: Opus 4.8
MAX_FIX_ROUNDS = 4
MAX_REGEN_ATTEMPTS = 1


# --- per-run LLM token accounting (shared module) ---------------------------
# step 1 (this generator), step 2 (harness) and step 3 / step 1b (orchestrator) all APPEND
# to the same <case>/token_usage.json via python/tracer_kb/rlvr_physics/token_usage.py, so
# the file is a complete per-case token ledger. main() resets before each case-run and
# flushes afterwards (stage="step1_generate").
try:
    from python.tracer_kb.rlvr_physics import token_usage as _tok
except Exception:  # noqa: BLE001
    from tracer_kb.rlvr_physics import token_usage as _tok


def _llm_calls_reset() -> None:
    _tok.reset()


def _flush_token_usage(output_dir, case_id: str | None, model: str) -> None:
    # Option (a) -- never RESURRECT a deleted / never-created case folder. On an audit_failed case
    # the worker rmtree'd the folder; on a GT/prose failure it may never have been created. _tok.flush
    # mkdir's its target, so flushing here would re-create the folder as a token-only ZOMBIE that
    # (1) pollutes case numbering (a deleted case_1 then minted case_2) and (2) litters the battery.
    # Skip when the folder is absent: the failed attempt's token accounting is intentionally dropped
    # (the slot is reused on retry). A succeeded / gt_only case still has its folder, so it flushes.
    if case_id and (Path(output_dir) / case_id).exists():
        _tok.flush(Path(output_dir) / case_id, model, stage="step1_generate")


# Per-model HARD max-output-token caps. Requesting above a model's cap returns a 400, so _call_llm
# clamps every request to this. ALL current models we use clear the 64k we request (Opus 4.x / Fable 5
# -> 128k; Sonnet 4.6 / Haiku 4.5 -> 64k), so the clamp is a no-op today -- it exists so a FUTURE
# migration of DEFAULT_MODEL / AUDIT_MODEL to a smaller or legacy model (Sonnet 4.x 64k, Haiku 4.5 64k,
# Sonnet/Haiku 3.x 8k, Haiku 3 4k) automatically lowers every request instead of erroring. Matched by
# substring; first hit wins. Anything unrecognized -> the conservative 64k default.
_MODEL_OUTPUT_CAP: tuple[tuple[str, int], ...] = (
    ("claude-opus-4", 64000),       # 4.0 / 4.1 / 4.5 / 4.6 / 4.7 / 4.8
    ("claude-fable-5", 64000),
    ("claude-mythos", 64000),       # mythos-5 / mythos-preview
    ("claude-sonnet-4", 64000),      # 4.0 / 4.5 / 4.6
    ("claude-haiku-4-5", 64000),
    ("claude-3-7-sonnet", 8192),
    ("claude-3-5-sonnet", 8192),
    ("claude-3-5-haiku", 8192),
    ("claude-3-haiku", 4096),
)


def _model_output_cap(model: str) -> int:
    """Hard max-output-tokens for *model* (conservative 64000 default for anything unrecognized)."""
    m = (model or "").lower()
    for prefix, cap in _MODEL_OUTPUT_CAP:
        if prefix in m:
            return cap
    return 64000


# ---------------------------------------------------------------------------
# Generation provider pool: round-robin the GENERATION calls across the keys the config
# lists (generation.providers -> RCGS_GEN_POOL). The split is EVEN across all LIVE keys
# (key present, not dead) -- N keys => 1/N each. Per-key FAILOVER: a key that dies
# (auth / quota / hard-rate) is removed from rotation and the current case is DROPPED
# ("exclude the case, continue without that key"); when the pool empties, the last error
# (which carries a key-error marker) propagates so the pipeline's key-abort STOPS the run
# ("if the only key -> stop; when all run out -> stop"). Each entry is
# {"model": <routing slug>, "key_env": <env var holding that key>}.
# ---------------------------------------------------------------------------
_GEN_POOL_LOCK = threading.Lock()
_GEN_POOL_DEAD: set[str] = set()                 # dead key_envs (in-process mirror of the shared file)
_GEN_POOL_RR = [random.randrange(1 << 30)]       # RANDOM start -> the split stays balanced across the
                                                 # per-stack generation subprocesses (each starts fresh)
_GEN_POOL_CACHE: list[dict] | None = None


def _pool_dead_file() -> str | None:
    """Shared file (RCGS_GEN_POOL_DEAD) recording key_envs found DEAD, so the failover PERSISTS
    across the per-stack generation SUBPROCESSES -- a dead key is then skipped by every later
    subprocess instead of being re-tried (and wasting a case) once per stack. None -> in-process only."""
    return os.environ.get("RCGS_GEN_POOL_DEAD", "").strip() or None


def _pool_dead_envs() -> set[str]:
    """Key_envs marked dead: the in-process set UNION the shared dead file (cross-subprocess)."""
    dead = set(_GEN_POOL_DEAD)
    path = _pool_dead_file()
    if path and os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                dead |= {ln.strip() for ln in f if ln.strip()}
        except OSError:
            pass
    return dead


def _pool_mark_dead(key_env: str) -> None:
    """Record *key_env* dead in-process AND in the shared dead file (filelock-guarded; best effort)."""
    if not key_env:
        return
    _GEN_POOL_DEAD.add(key_env)
    path = _pool_dead_file()
    if not path:
        return
    try:
        from filelock import FileLock
        with FileLock(path + ".lock", timeout=10):
            everything = _pool_dead_envs() | {key_env}
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(sorted(everything)) + "\n")
    except Exception:  # noqa: BLE001 - filelock missing / IO error -> best-effort append
        try:
            with open(path, "a", encoding="utf-8") as f:
                f.write(key_env + "\n")
        except OSError:
            pass


_GEN_KEY_ERR_MARKERS = (
    "Key limit exceeded", "Missing Authentication", "User not found",
    "credit balance is too low", "insufficient_quota", "exceeded your current quota",
    "authentication_error", "invalid x-api-key", "permission_error",
    "InvalidApiKey", "invalid_api_key", "Arrearage", "Throttling", "AccessDenied",
    "HTTP 401", "HTTP 403", "HTTP 429", "401", "403", "429",
    "Incorrect API key",   # xAI bad key -> HTTP 400 "Incorrect API key provided"
    # OpenRouter out of credit (HTTP 402, live 2026-07-29). NOT a bare "402": the bare "401"/"403"/
    # "429" above are the known hazard this docstring warns about, and a 402 collides with ordinary
    # physics numbers ("M = 402 g/mol"). These three are anchored and cannot false-match.
    "HTTP 402", "Insufficient credits", "Payment Required",
)


_GEN_THROTTLE_ATTEMPTS = 4
# Consecutive `dead` verdicts on ONE key before it is benched in the shared dead file (VM change
# 3). `_pooled_generate` is the hot path -- every generation LLM call goes through it -- and it
# used to call `_pool_mark_dead` on the FIRST dead classification. The dead file is cleared only
# at run start, so one momentary 403 removed a healthy key for the whole run; with a 2-key pool,
# two blips hours apart exhausted it. Measured 2026-08-09: the GRAD run halted with both keys in
# the dead file while both accounts held credit (124.89 + 284.62) and both answered HTTP 200 on a
# real chat/completions call minutes later. Set to 1 to restore the old fail-fast behaviour.
_GEN_DEAD_STRIKES = max(1, int(os.environ.get("RCGS_GEN_DEAD_STRIKES", "3") or 3))


def _gen_classify(exc: object) -> str:
    """``"dead"`` | ``"throttled"`` | ``"other"``, via the SHARED classifier.

    Delegates to ``tracer_process.processes.physics._keyabort.classify_key_error`` so the
    generator, the subject/judge pool and the case examiner all agree on what a
    dead key is. The local fallback keeps this script runnable standalone (it is
    invoked as a subprocess and must not hard-depend on the package being
    importable) -- but note the fallback is deliberately conservative: a
    ``JSONDecodeError`` is ``other``, never dead, because ``_GEN_KEY_ERR_MARKERS``
    still holds the bare ``"401"``/``"403"``/``"429"`` substrings that a decoder
    message like ``line 403 column 1`` trips.
    """
    try:
        from tracer_process.processes.physics._keyabort import classify_key_error  # type: ignore

        return classify_key_error(exc)
    except Exception:  # noqa: BLE001 - standalone fallback
        if isinstance(exc, json.JSONDecodeError):
            return "other"
        t = str(exc)
        low = t.lower()
        if any(m in low for m in ("throttl", "rate limit", "rate_limit", "too many requests",
                                  "limit_burst_rate", "overloaded", "current concurrency",
                                  "service unavailable", "server is busy")):
            return "throttled"
        return "dead" if any(m in t for m in _GEN_KEY_ERR_MARKERS) else "other"


def _gen_is_key_error(exc: object) -> bool:
    """True iff *exc* means the KEY is dead (invalid / quota / permission) and must be
    removed from the pool. A 429 is capacity, NOT a dead key -- see ``_gen_classify``."""
    return _gen_classify(exc) == "dead"


def _gen_pool() -> list[dict]:
    """The configured generation pool (RCGS_GEN_POOL: a JSON list of {model, key_env}); [] when
    unset. Cached; each entry declares one KEY the generation split rotates over."""
    global _GEN_POOL_CACHE
    if _GEN_POOL_CACHE is None:
        raw = os.environ.get("RCGS_GEN_POOL", "").strip()
        try:
            parsed = json.loads(raw) if raw else []
            _GEN_POOL_CACHE = [d for d in parsed if isinstance(d, dict) and d.get("model")]
        except Exception:  # noqa: BLE001
            _GEN_POOL_CACHE = []
    return _GEN_POOL_CACHE


def _gen_pool_active() -> bool:
    return len(_gen_pool()) > 0


_GRADING_POOL_CACHE: list[dict] | None = None


def _grading_pool() -> list[dict]:
    """The GRADING-judge key pool (``RCGS_GRADING_POOL``); ``[]`` when unset. Cached.

    The grading judge is the highest-volume LLM role in a run -- it grades every trial of every
    case -- and used to have no pool at all. It reached keys through :func:`_call_llm`, which pooled
    a call ONLY when the slug equalled ``DEFAULT_MODEL``, so it inherited generation's failover
    purely because ``examine.grading_model`` and ``generation.model`` happen to be the same string
    in the shipped config. Changing either one silently dropped grading to a single unprotected key.
    """
    global _GRADING_POOL_CACHE
    if _GRADING_POOL_CACHE is None:
        raw = os.environ.get("RCGS_GRADING_POOL", "").strip()
        try:
            parsed = json.loads(raw) if raw else []
            _GRADING_POOL_CACHE = [d for d in parsed if isinstance(d, dict) and d.get("model")]
        except Exception:  # noqa: BLE001
            _GRADING_POOL_CACHE = []
    return _GRADING_POOL_CACHE


def _pool_for_model(model: str) -> list[dict]:
    """The key pool that serves *model*, or ``[]`` if none does.

    Replaces the old ``model == DEFAULT_MODEL`` special case: the pool is selected by what its
    ENTRIES actually declare, so any role with a configured pool gets failover regardless of which
    slug it uses. Generation is checked first so that when generation and grading share a slug (the
    common case) the behaviour is byte-identical to before.
    """
    for pool in (_gen_pool(), _grading_pool()):
        if pool and any((d.get("model") or "") == model for d in pool):
            return pool
    return []


def _pool_live(pool: list[dict]) -> list[int]:
    """Indices of *pool* entries whose key is present in the env and NOT marked dead (in-process OR
    in the shared dead file). The dead set is SHARED across pools on purpose: a key dead for
    generation is dead for grading too."""
    dead = _pool_dead_envs()
    live: list[int] = []
    for i, d in enumerate(pool):
        env = d.get("key_env") or ""
        if env and env not in dead and _get_api_key(env):
            live.append(i)
    return live


def _gen_pool_live() -> list[int]:
    """Back-compat alias for the generation pool."""
    return _pool_live(_gen_pool())


def _pooled_generate(system: str, user: str, pool: list[dict] | None = None, **kw) -> str:
    """Route ONE call to the next live key of *pool* (round-robin), with failover.

    *pool* defaults to the generation pool, so existing callers are unchanged.

    On a DEAD key the same call is retried on the next live key rather than the
    case being dropped: the surviving key can serve it, so dropping wasted one
    case per key death for no benefit. On a THROTTLE the key is kept and the call
    backs off -- benching a healthy key over capacity pressure is how a two-key
    pool used to die to two unlucky 429s.

    The round-robin cursor is advanced BEFORE the call, so a ``continue`` lands on
    a different key naturally.
    """
    pool = _gen_pool() if pool is None else pool
    tried: list[str] = []
    throttled = 0
    # Per-key consecutive `dead` verdicts. RESET ON ANY SUCCESS, so slow attrition across a long
    # run never accumulates into a false bench -- only a key failing _GEN_DEAD_STRIKES times in a
    # row, with no success in between, is benched.
    strikes: dict[str, int] = {}
    while True:
        with _GEN_POOL_LOCK:
            live = _pool_live(pool)
            if not live:
                raise ValueError(
                    f"HTTP 403 generation key pool exhausted (no live keys; tried: "
                    f"{tried or 'none'})")
            idx = live[_GEN_POOL_RR[0] % len(live)]
            _GEN_POOL_RR[0] += 1
        d = pool[idx]
        slug = d["model"]
        key_env = d.get("key_env") or ""
        api_key = _get_api_key(key_env) or None
        try:
            out = _call_llm(system, user, model=slug, api_key=api_key, _pooled=True, **kw)
            strikes.pop(key_env, None)      # success clears this key's history
            return out
        except Exception as exc:  # noqa: BLE001
            kind = _gen_classify(exc)

            if kind == "throttled":
                # CAPACITY, not a bad key: never mark dead, never fail over.
                throttled += 1
                if throttled > _GEN_THROTTLE_ATTEMPTS:
                    # Non-key error -> this case is dropped, every key survives.
                    raise RuntimeError(
                        f"generation case dropped: throttled {throttled}x on "
                        f"'{key_env}' ({slug}); keys kept") from exc
                time.sleep(min(2 ** throttled, 30))
                continue

            if kind != "dead":
                raise  # transient / non-key -> normal drop-this-case

            # STRIKES BEFORE BENCHING (VM change 3): one `dead` verdict is an observation, not a
            # verdict on the credential. The `continue` re-enters the round-robin, which has
            # already advanced -- with a live sibling the retry lands on the OTHER key (spreading
            # load off a struggling account); when this is the only key left, on itself.
            strikes[key_env] = strikes.get(key_env, 0) + 1
            if strikes[key_env] < _GEN_DEAD_STRIKES:
                wait = min(2 ** strikes[key_env], 30)
                print(f"  GEN POOL: key '{key_env}' ({slug}) looked dead "
                      f"(strike {strikes[key_env]}/{_GEN_DEAD_STRIKES}: {str(exc)[:160]}); "
                      f"retrying in {wait}s before benching")
                time.sleep(wait)
                continue

            _pool_mark_dead(key_env)   # persists across subprocesses (shared dead file)
            tried.append(key_env)
            remaining = _pool_live(pool)
            print(f"  GEN POOL: key '{key_env}' ({slug}) DEAD ({exc}); "
                  f"removed -> {len(remaining)} live key(s)")
            if not remaining:
                raise  # last key died -> key-error signature propagates -> pipeline STOPS the run
            continue  # a live key remains -> retry THIS SAME call on it (do not drop the case)


def _call_llm(
    system: str,
    user: str,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 64000,
    temperature: float = 0.2,
    timeout: float | None = None,
    thinking_budget: int = 0,
    web_search: int = 0,
    purpose: str = "",
    api_key: str | None = None,
    _pooled: bool = False,
) -> str:
    # KEY POOL: when a pool serves this model, split the call across its keys (round-robin +
    # failover). Selected by what the pool ENTRIES declare, not by `model == DEFAULT_MODEL` -- that
    # older test gave failover to the generation model ONLY, so the grading judge (the
    # highest-volume role) was protected purely by the coincidence of sharing generation's slug.
    # `_pooled` prevents re-entry; an explicit `api_key` means the caller already picked a key.
    if not _pooled and api_key is None:
        _pool = _pool_for_model(model)
        if _pool:
            return _pooled_generate(
                system, user, pool=_pool,
                max_tokens=max_tokens, temperature=temperature, timeout=timeout,
                thinking_budget=thinking_budget, web_search=web_search, purpose=purpose,
            )
    # Resolve the provider route ONCE via the shared router (same table the orchestrator + preflight
    # use). Falls back to a minimal family guess only if the router is unavailable.
    route = _llm.resolve(model) if _llm is not None else None
    _family = route.family if route is not None else ("anthropic" if "claude" in model else "openai")

    # Clamp to the model's hard output cap so a future migration to a smaller model can never 400 for
    # exceeding it (no-op for Opus/Fable at the 64k we request today).
    _out_cap = _model_output_cap(model)
    max_tokens = min(max_tokens, _out_cap)

    http = httpx.Client(timeout=timeout or TIMEOUT)
    try:
        if _family == "anthropic":
            anthropic_key = api_key or _get_api_key(route.key_env if route is not None else "ANTHROPIC_API_KEY")
            if not anthropic_key:
                raise ValueError("ANTHROPIC_API_KEY not set (needed for a claude / anthropic model).")
            _anth_url = route.endpoint if route is not None else ANTHROPIC_URL
            _anth_model = route.model_id if route is not None else model
            payload = {
                "model": _anth_model,
                "max_tokens": max_tokens,
                "system": system,
                "messages": [{"role": "user", "content": user}],
            }
            # NOTE: Opus 4.8 DEPRECATED `temperature` (rejected with an error); it uses
            # effort-based control instead, so we never send temperature to Anthropic.
            used_thinking = bool(thinking_budget and thinking_budget > 0)
            if used_thinking:
                # MAX EFFORT. Opus 4.8+ replaced the old thinking.type='enabled'+budget_tokens
                # form with ADAPTIVE thinking + an effort knob (the old form is rejected:
                # "thinking.type.enabled is not supported ... Use thinking.type.adaptive and
                # output_config.effort"). Adaptive manages its own sampling, so drop temperature.
                payload["thinking"] = {"type": "adaptive"}
                payload["output_config"] = {"effort": "high"}
                payload.pop("temperature", None)
                payload["max_tokens"] = min(max(max_tokens, int(thinking_budget) + 8192), _out_cap)
            used_websearch = bool(web_search and web_search > 0)
            if used_websearch:
                # Server-side web search: the model can look up physical relations / parameter
                # ranges it is unsure of, within this single call (Anthropic runs the search loop
                # server-side and returns the final answer + citations).
                payload.setdefault("tools", []).append(
                    {"type": "web_search_20250305", "name": "web_search", "max_uses": int(web_search)})

            def _post_anthropic(p: dict) -> dict:
                r = http.post(
                    _anth_url,
                    headers={
                        "x-api-key": anthropic_key,
                        "anthropic-version": "2023-06-01",
                        "content-type": "application/json",
                    },
                    json=p,
                )
                return r.json()

            def _err_msg(d: dict) -> str:
                e = d.get("error")
                return e.get("message", str(e)) if isinstance(e, dict) else (str(e) if e else "")

            data = _post_anthropic(payload)
            emsg = _err_msg(data)
            if emsg and (used_thinking or used_websearch) and any(
                t in emsg.lower() for t in
                ("thinking", "output_config", "effort", "tool", "web_search", "web search",
                 "beta", "not support")
            ):
                # The model/account rejected the thinking-effort form or the web-search tool ->
                # retry ONCE as a plain strong call (strip thinking/output_config/tools) so the
                # value-chooser still runs (far better than the fabricated fallback).
                print(f"  NOTE: max-effort/web-search rejected ({emsg}); retrying plain")
                plain = {k: v for k, v in payload.items()
                         if k not in ("thinking", "output_config", "tools")}
                plain["max_tokens"] = max_tokens
                data = _post_anthropic(plain)
                emsg = _err_msg(data)
            if emsg:
                raise ValueError(emsg)
            _tok.record_anthropic(purpose, model, data,
                                  thinking=used_thinking, web=used_websearch)
            if data.get("stop_reason") == "max_tokens":
                print(f"  WARNING: response truncated (hit max_tokens={max_tokens})")
            # Concatenate all text blocks: adaptive thinking prepends a {type:'thinking'} block,
            # and web search interleaves server_tool_use / web_search_tool_result blocks between
            # text segments -- the final JSON lives in the last text block.
            _texts = [b.get("text", "") for b in data.get("content", [])
                      if isinstance(b, dict) and b.get("type") == "text"]
            if _texts:
                return "\n".join(t for t in _texts if t)
            return data["content"][0].get("text", "") if data.get("content") else ""

        elif _family == "alibaba":
            # Qwen via the Alibaba aiarena gateway (ALIBABA_API_KEY). Reuse the eval's tested
            # streaming + extended-thinking dispatcher instead of re-implementing the SSE path;
            # imported lazily to avoid a circular import (orchestrate imports this module). The
            # gateway manages its own reasoning config, so thinking_budget / web_search do not apply.
            _get_api_key("ALIBABA_API_KEY")  # resolve from env OR .env into os.environ for the call
            from tracer_process.evaluation_cases_creation.orchestrate_evaluation_physics import (
                _alibaba_complete,
            )
            resp = _alibaba_complete(
                model, [{"role": "user", "content": user}],
                system_prompt=system, max_tokens=max_tokens, temperature=temperature,
            )
            return resp.get("text", "") or ""

        elif _family == "bedrock" and route is not None:
            # AWS Bedrock via the Converse API (boto3), through the shared router. Credentials come
            # from the ambient AWS chain; thinking_budget / web_search do not apply here.
            resp = _llm.bedrock_complete(
                route, messages=[{"role": "user", "content": user}],
                system_prompt=system, max_tokens=max_tokens, temperature=temperature,
            )
            return resp.get("text", "") or ""

        elif _family == "openai" and route is not None:
            # OpenAI-compatible providers (OpenAI, Azure/Copilot, xAI, DeepSeek, Moonshot/Kimi, Ling,
            # OpenRouter). URL + key + model-id + auth/headers come from the shared router; a
            # key-pool `api_key` override flows straight through. Token accounting PRESERVED.
            key = api_key or _get_api_key(route.key_env)
            if not key:
                raise ValueError(
                    f"{route.key_env} not set (needed for provider '{route.provider}', model {model!r}).")
            msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
            url, headers, obody = _llm.openai_request(
                route, msgs, api_key=key, max_tokens=max_tokens, temperature=temperature,
            )
            resp = http.post(url, headers=headers, json=obody)
            if resp.status_code >= 400:
                # Surface the HTTP status so the key-abort detector trips on 401/403/429.
                raise ValueError(f"HTTP {resp.status_code}: {resp.text[:500]}")
            data = resp.json()
            if isinstance(data, dict) and data.get("error"):
                err = data["error"]
                raise ValueError(err.get("message", str(err)) if isinstance(err, dict) else str(err))
            _tok.record_openrouter(purpose, model, data)
            return data["choices"][0]["message"]["content"]
        else:
            raise ValueError(
                f"Could not route model {model!r}: the shared provider router is unavailable. "
                f"Ensure python/tracer_kb/llm_providers.py is importable and the provider key is in .env "
                f"(see .env.example).")
    finally:
        http.close()


def _extract_json_block(text: str, start: int = 0) -> dict | None:
    """Find the first balanced top-level {...} in *text* starting at *start*."""
    depth = 0
    in_string = False
    escape = False
    for i in range(start, len(text)):
        ch = text[i]
        if escape:
            escape = False
            continue
        if ch == '\\' and in_string:
            escape = True
            continue
        if ch == '"' and not escape:
            in_string = not in_string
            continue
        if in_string:
            continue
        if ch == '{':
            if depth == 0:
                block_start = i
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(text[block_start:i + 1])
                except json.JSONDecodeError:
                    return None
    return None


def _parse_json(raw: str) -> dict:
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
    cleaned = re.sub(r"```\s*$", "", cleaned.strip(), flags=re.MULTILINE)
    cleaned = cleaned.strip()

    # Fast path: entire string is valid JSON
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Fallback 1: trailing text after JSON (start from char 0)
    result = _extract_json_block(cleaned, start=0)
    if result is not None:
        return result

    # Fallback 2: leading prose before JSON (start from first '{')
    first_brace = cleaned.find("{")
    if first_brace > 0:
        result = _extract_json_block(cleaned, start=first_brace)
        if result is not None:
            return result

    raise json.JSONDecodeError("no valid JSON object found in LLM response", cleaned, 0)


# ---------------------------------------------------------------------------
# Phase 0: load inputs and compute ground truth
# ---------------------------------------------------------------------------

_DEFAULT_PHYSICS_AGENT = (
    "Target agent: a strong physicist / physics problem-solver. Reasons from first "
    "principles, declares reference frame, coordinate system, and regime before computing, "
    "tracks units, applies conservation laws and the correct (classical vs relativistic vs "
    "quantum) relations, and shows full working with numeric answers in the question's units."
)


def load_config_files(config_dir: Path) -> tuple[str, str, str]:
    # Physics: the system prompt is GENERATION_SYSTEM (rcgs_v2_system_prompt_physics.md).
    # turnkey/rubric_toon are finance-only (kept empty for signature compatibility); only the
    # agent profile is embedded in build_user_msg.
    agent_path = config_dir / "rlvr_agent_profile_physics.md"
    agent = agent_path.read_text(encoding="utf-8") if agent_path.exists() else _DEFAULT_PHYSICS_AGENT
    return "", agent, ""


def _append_frame_judge_items(case_dict: dict, gt, graph) -> None:
    """When --require-frame-change, grade the frame transform via an llm_judge item per
    frame-dependent step -- NEVER against the lab-frame GT (plan2 C3-3/C3-4). The re-fork
    routes transforms to the judge rather than a fabricated boosted GT; this gates on
    slicer.is_frame_dependent so scalar/invariant outputs get no spurious item (C3-5)."""
    try:
        from tracer_kb.rlvr_physics.slicer import is_frame_dependent
    except ImportError:
        return
    rubric = case_dict.get("canonical", {}).get("rubric", {})
    items = rubric.get("items")
    if items is None:
        return
    items = list(items)  # rub.model_dump() yields a tuple field; make it mutable
    n = 0
    for step in gt.steps:
        if getattr(step, "status", "") != "ok":
            continue
        try:
            eq_data = graph.node_data(step.equation_id)
        except Exception:
            continue
        if not is_frame_dependent(eq_data, graph):
            continue
        n += 1
        qty = eq_data.get("human_name") or step.func_name
        items.append({
            "item_id": f"frame_{n:03d}",
            "equation_id": step.equation_id,
            "check_type": "llm_judge",
            "description": (
                f"Frame transform of {qty}: the solution reports the value in the REQUESTED "
                f"frame S' (moving at relative velocity u w.r.t. the lab), not the lab-frame "
                f"value, and states the transform law + parameters used (relative velocity and "
                f"axis; the mass for a momentum/kinetic-energy boost). yes/no"
            ),
            "expected": True,
            "tolerance": 0.0,
            "tol_abs": 0.0,
            "unit": None,
            "compare_kind": "scalar_tol",
            "visibility": "stated",
            "d_c_weight": 1.0,
            "categories": [],
            "source_constraint_id": None,
            "capability_ids": [],
        })
    rubric["items"] = items


def compute_ground_truth_for_seed(
    seed_eq_id: str, dkg_path: str, seed: int, max_depth: int,
    value_chooser=None, eq_ids: list[str] | None = None,
    require_frame_change: bool = False,
) -> dict | None:
    """Compute PHYSICS ground truth via the rlvr_physics engine, wrapped into the finance
    TestCase case_dict shape (canonical.ground_truth / canonical.rubric / inputs / world) so
    the rest of this template (build_gt_json, build_rubric_json, build_user_msg, ...) is
    unchanged. If eq_ids is given, ONE combined slice over exactly those equations (the
    dynamical-problem driver path); else a single-seed chain. value_chooser (opus 4.8) picks
    regime-appropriate inputs; the GT is then computed deterministically from them."""
    sys.path.insert(0, str(REPO_ROOT / "python"))
    try:
        from tracer_kb.rlvr_physics.pipeline import Pipeline
    except ImportError as e:
        print(f"  ERROR: cannot import physics Pipeline - {e}")
        return None

    try:
        pipe = Pipeline(dkg_path=dkg_path, physics_corpus_path=str(PHYSICS_CORPUS),
                        strategy="chain", exhibits="none")
        world, slc, inp, gt, rub, hidden = pipe.generate_gt_only(
            seed=seed,
            seed_eq_id=(None if eq_ids else seed_eq_id),
            max_depth=max_depth,
            eq_ids=eq_ids,
            value_chooser=value_chooser,
            use_fact_anchors=_USE_FACT_ANCHORS,
        )
        case_dict = {
            "world": {
                "timestamp": getattr(world, "timestamp", "1970-01-01"),
                "reference_frame": getattr(world, "reference_frame", "lab"),
                "coordinate_system": getattr(world, "coordinate_system", "cartesian"),
                "unit_system": getattr(world, "unit_system", "SI"),
                # NOT world.regime: generate_gt_only hardcodes it to the constant "lab"
                # (pipeline.py), which is a FRAME word in a regime slot -- and reference_frame
                # is already its own field above. Carry the measured evidence instead, as raw
                # numbers rather than a bucketed label: a label applies a threshold, and a case
                # straddling a textbook boundary would then be described wrongly to the author.
                "regime": _regime_summary(gt),
            },
            "inputs": {"values": dict(inp.values)},
            "canonical": {"ground_truth": gt.model_dump(), "rubric": rub.model_dump()},
            "hidden": list(hidden),
        }
        # Attach each step's symbolic equation + what-it-computes from the DKG, so the ideal
        # response can WRITE the equation and substitute the numbers (the chain of thought), not
        # just name the relation. Flows through build_gt_json -> ground_truth.json + the prose
        # payload's computation_chain.
        for _s in case_dict["canonical"]["ground_truth"].get("steps", []):
            try:
                _eqd = pipe.graph.node_data(_s.get("equation_id", ""))
            except Exception:  # noqa: BLE001
                continue
            _s["formula"] = (_eqd.get("formula") or _eqd.get("formal_definition") or "")
            _s["computes"] = (_eqd.get("human_name")
                              or _eqd.get("return_description") or "")
            # PIECEWISE functions: the DKG `formula` above is ONE branch (measured: 377 of
            # 476 multi-return corpus functions store a single branch's return expression,
            # 370 of them the FIRST). Handing that to the author makes RCGS section 1b
            # ("reconcile the CLAIMED regime against what the FORMULA actually computes")
            # impossible to perform -- they are shown one branch and asked to judge the
            # whole. Attach the full guarded piecewise, read live from the corpus function
            # so it can never go stale against the code, plus the branch this case's GT
            # actually took. `formula` is left untouched for existing consumers.
            _gf = _guarded_formula_for(_s.get("func_name", ""))
            if _gf:
                _s["formula_piecewise"] = _gf
            _fb = _s.get("fired_branch") or {}
            if _fb.get("guard"):
                _s["fired_branch_guard"] = _fb["guard"]
        if require_frame_change:
            _append_frame_judge_items(case_dict, gt, pipe.graph)
        return case_dict
    except Exception as e:
        print(f"  ERROR computing physics GT for {seed_eq_id or eq_ids}: {e}")
        return None


# ---------------------------------------------------------------------------
# Corpus function CAPABILITY extraction (tool / question appropriateness).
# A function's own source docstring is the documented truth of what it can and
# cannot do: truncation/loop order, regime, returned quantity, scheme. We surface
# that text to the value-chooser (pre-generation tool-fit) and the auditor (post-
# generation check C19) so a case never CLAIMS a physics the equation it uses does
# not actually deliver -- e.g. a two-loop Lambda routine answering a "three-loop"
# question. Read from the active corpus (PHYSICS_CORPUS), the equations file itself.
# ---------------------------------------------------------------------------

_CORPUS_TEXT_CACHE: dict[str, str] = {}
_FUNC_CAP_CACHE: dict[str, dict] = {}
_FUNC_SRC_CACHE: dict[str, str] = {}


def _corpus_text() -> str:
    """Cached read of the active physics corpus source (PHYSICS_CORPUS)."""
    key = str(PHYSICS_CORPUS)
    if key not in _CORPUS_TEXT_CACHE:
        try:
            _CORPUS_TEXT_CACHE[key] = Path(key).read_text(encoding="utf-8")
        except Exception:  # noqa: BLE001
            _CORPUS_TEXT_CACHE[key] = ""
    return _CORPUS_TEXT_CACHE[key]


def _regime_summary(gt) -> str:
    """The case's regime as MEASURED, e.g. ``"beta_v_over_c=9.99e-01; reynolds=1.88e+08"``.

    Raw numbers, deliberately not a label: bucketing into "classical"/"relativistic" applies a
    threshold, and a case sitting just either side of a textbook boundary would then be
    described to the author as something it is not. ``"unset"`` when no step's inputs
    determined any indicator -- honest absence, never a default claim like "classical".
    """
    merged: dict[str, float] = {}
    for s in getattr(gt, "steps", ()) or ():
        if getattr(s, "status", "") != "ok":
            continue
        for k, v in (getattr(s, "regime_evidence", None) or {}).items():
            # Widest excursion across the case is what characterises it.
            if k not in merged or abs(v) > abs(merged[k]):
                merged[k] = v
    if not merged:
        return "unset"
    return "; ".join(f"{k}={v:.3g}" for k, v in sorted(merged.items()))


@functools.lru_cache(maxsize=None)
def _guarded_formula_for(func_name: str) -> str:
    """The FULL guarded piecewise of a corpus function, or ``""`` when it is single-return.

    Read from the imported corpus function's own AST (``branch_trace.guarded_formula``), not
    from the DKG string, so it is the code's truth and cannot drift from the body that
    produced the frozen GT. Any failure yields ``""`` -- the payload then looks exactly as it
    did before this existed.
    """
    if not func_name:
        return ""
    try:
        from tracer_kb.rlvr_physics.branch_trace import guarded_formula
        from tracer_kb.rlvr_physics.physics_eval_bridge import PhysicsExecutor
        fn = getattr(PhysicsExecutor(str(PHYSICS_CORPUS))._module, func_name, None)
        return guarded_formula(fn) if fn is not None else ""
    except Exception:  # noqa: BLE001
        return ""


def _function_capability(func_name: str) -> dict:
    """Extract a compact, capability-focused descriptor for a corpus function from its
    SOURCE TEXT: its signature, its 'function:' description, and its per-:param: docs --
    the documented contract of what the function computes and to what order/regime. This
    is the authority for whether it is the right tool for a given question. Returns {}
    when the function or its fields are not found. Cached per (corpus, func)."""
    key = f"{PHYSICS_CORPUS}::{func_name}"
    if key in _FUNC_CAP_CACHE:
        return _FUNC_CAP_CACHE[key]
    out: dict = {}
    text = _corpus_text()
    if func_name and text:
        m = re.search(r"^def " + re.escape(func_name) + r"\(.*?\)\s*:",
                      text, re.MULTILINE | re.DOTALL)
        if m:
            sig = re.sub(r"\s+", " ", m.group(0)).strip()
            tail = text[m.end():]
            nb = re.search(r"^(?:@\w|def )", tail, re.MULTILINE)  # next top-level def/decorator
            win = tail[: nb.start()] if nb else tail      # this function's own source (last fn -> EOF)
            fm = re.search(r'^\s*function:\s*"(.*)"\s*$', win, re.MULTILINE)
            # NO length cap: the order/regime/scheme signal can live anywhere in the text -- for
            # the 2-loop Lambda routine the loop-order sentence is ~2 KB into 'function:', which a
            # [:700] cut would have silently dropped, blinding C19 to the exact mismatch it checks.
            # Each field is ONE source line, so it is self-bounded; never truncate the contract we
            # judge tool-fit against.
            cap = fm.group(1).strip() if fm else ""
            params = re.findall(r'^\s*:param\s+(\w+):\s*"(.*)"\s*$', win, re.MULTILINE)
            out = {
                "signature": sig,
                "capability": cap,
                "params": {p: d.strip() for p, d in params},
            }
    _FUNC_CAP_CACHE[key] = out
    return out


def _strip_docstring(src: str) -> str:
    """Remove the leading triple-quoted docstring from an extracted function source, leaving the
    decorator(s) + signature + code body -- so the CODE (assignments + `return` expression) is what
    the author sees, not multi-KB enrichment prose. Returns src unchanged when no docstring directly
    follows a single-line signature."""
    m = re.search(r"(?m)^def [^\n]*:[ \t]*\n", src)
    if not m:
        return src
    after = src[m.end():]
    dm = re.match(r"([ \t]*)(?:[rRuUbB]{0,2})('''|\"\"\")", after)
    if not dm:
        return src
    indent, quote = dm.group(1), dm.group(2)
    close = after.find(quote, dm.end())
    if close == -1:
        return src
    body = after[close + 3:].lstrip("\n")
    return src[:m.end()] + indent + "# (docstring omitted; see `formula`/`computes`)\n" + body


def _function_source(func_name: str, max_chars: int = 5000) -> str:
    """The corpus function's ACTUAL source (decorators + signature + body) -- the code that
    produced the frozen GT. Delivered to the ideal-response author so it renders the mathematics
    the SOLVER really computes instead of recalling the formula from memory (the 'a+b vs a-b'
    symbolic-drift source). When this code disagrees with the terse DKG `formula` string, the CODE
    is authoritative. Capped so the payload stays bounded (closed-form bodies are short; a long
    numerical routine is truncated with a marker). Returns '' if the function is not found. Cached
    per (corpus, func)."""
    key = f"{PHYSICS_CORPUS}::{func_name}"
    if key in _FUNC_SRC_CACHE:
        return _FUNC_SRC_CACHE[key]
    src = ""
    text = _corpus_text()
    if func_name and text:
        # capture any leading @decorator lines (e.g. @enforce_units(...)) then the def block,
        # bounded by the next top-level decorator/def (this function's own source; last fn -> EOF).
        m = re.search(r"(?:^@[\w.]+.*\n)*^def " + re.escape(func_name) + r"\(",
                      text, re.MULTILINE)
        if m:
            tail = text[m.end():]
            nb = re.search(r"^(?:@\w|def )", tail, re.MULTILINE)
            end = m.end() + (nb.start() if nb else len(tail))
            src = text[m.start():end].rstrip()
            # Drop the (often multi-KB, enrichment-authored) docstring so the ACTUAL computation --
            # the assignments and the `return` expression the author must render -- is what survives
            # the cap. The semantic description already reaches the author via `computes`/`formula`.
            src = _strip_docstring(src)
            if len(src) > max_chars:
                src = src[:max_chars].rstrip() + "\n    # ... [code truncated; continues] ..."
    _FUNC_SRC_CACHE[key] = src
    return src


def _function_reference_block(gt_json: dict) -> str:
    """Build the '## function_reference' section for the auditor (check C19): per GT step,
    the corpus function that ACTUALLY ran -- signature + documented capability + param docs --
    so the auditor can judge whether the equation used matches what the prompt asks of it."""
    seen: set[str] = set()
    blocks: list[str] = []
    for st in gt_json.get("steps", []):
        fn = st.get("func_name") or ""
        if not fn or fn in seen:
            continue
        seen.add(fn)
        cap = _function_capability(fn)
        if not cap:
            continue
        eq = st.get("equation_id") or ""
        lines = [f"### {eq} -> {fn}()", f"signature: {cap.get('signature', '')}"]
        if cap.get("capability"):
            lines.append(f"capability: {cap['capability']}")
        for p, d in (cap.get("params") or {}).items():
            lines.append(f"  :param {p}: {d}")
        blocks.append("\n".join(lines))
    if not blocks:
        return ""
    return ("## function_reference (the corpus function each GT step ACTUALLY executed -- its "
            "signature + DOCUMENTED capability; this is the authority for check C19)\n\n"
            + "\n\n".join(blocks) + "\n\n---\n\n")


# ---------------------------------------------------------------------------
# LLM input-value chooser (physics inputs must be regime-appropriate, not random:
# too small -> quantum, too large -> GR). opus 4.8 picks per-case values from the
# leaf spec; GT is then computed deterministically from them. None -> deterministic
# RangeFabricator fallback (keyless gt-only spine).
# ---------------------------------------------------------------------------

_VALUE_SYSTEM = """\
You are a PhD-level professor of physics choosing, for a multi-equation physics slice whose
equations together describe ONE dynamical problem, a MUTUALLY COHERENT set of physically-sane INPUT
RANGES -- one [min, max] band per input from which a value is drawn at RANDOM to build each case. You
choose the BANDS (that is the physics: regime validity, coherence, realistic spread); a deterministic
sampler draws the value within them (that is the dataset VARIETY). Make every band as WIDE as the
physics genuinely allows so cases differ -- only true constants of nature are a single point. You
receive:
the dynamical problem and domain; a SLICE CONTEXT (each equation, what it computes, its formula,
its inputs, its output kind/unit, AND its documented SIGNATURE + CAPABILITY); a per-input spec
(param_key, quantity-kind, unit, valid_range, description); and a list of ENCODED COUPLING
CONSTRAINTS that must hold exactly.

Three things make this hard and you must get ALL right:

A. REGIME VALIDITY (per value). A value can be numerically inside its valid_range yet PHYSICALLY OUT
   OF REGIME for an equation that consumes it -- which makes that equation's output meaningless. For
   EVERY input, confirm the value lies in the DOMAIN OF VALIDITY of each equation that uses it, not
   merely in valid_range. Read the equation's formula/description and check whatever applies:
     - Perturbativity: a running gauge coupling (QCD/QED) is only defined where its expansion
       converges -- a QCD renormalization scale mu MUST satisfy mu >> Lambda_QCD ~ 0.2 GeV so
       alpha_s stays O(0.1-1). NEVER pick mu at or below the Landau pole (e.g. mu = 0.1 eV is
       catastrophic -- alpha_s there comes out ~1e11, pure garbage).
     - Relativistic vs classical: |v| << c for a Newtonian/Galilean formula; |v| < c always.
     - Weak vs strong gravity: GM/(r c^2) << 1 for a Newtonian-gravity formula.
     - Thermodynamic / phase: T > 0; on the correct side of any critical temperature for the phase.
     - Positivity & thresholds: physically non-negative quantities stay > 0; respect every stated
       threshold, pole, cutoff, or convergence condition in the equation's description or formula.
   If a value would push a consuming equation out of its regime, CHOOSE A DIFFERENT VALUE.

B. CROSS-EQUATION COHERENCE. Many inputs are physically coupled even when NO explicit constraint
   lists them: choosing one (an ANCHOR) fixes others (DERIVED) through a physical relation, and the
   whole slice must describe ONE system at ONE epoch (time) in ONE reference frame. Picking coupled
   inputs independently breaks the dynamics. Example: in a GRB synchrotron afterglow the spectral
   break frequencies nu_m, nu_c fix BOTH the magnetic field B (Granot & Sari 2002 normalizations)
   AND the electron Lorentz factors gamma_m, gamma_c (nu = (3/2) gamma^2 eB / 2 pi m_e); choosing B
   and gamma independently of the breaks is unphysical even though nu_m < nu_c by itself holds.

C. TOOL FIT (is each equation the RIGHT instrument for this problem?). Each equation in the SLICE
   CONTEXT carries its documented SIGNATURE and CAPABILITY (the 'function:' contract: what it
   computes, to what truncation/loop/expansion order, in what regime, returning what quantity). As
   the physicist, JUDGE whether every equation is adequate for THIS dynamical problem at the order
   and regime the slice implies, AND whether the equations are mutually consistent in order/regime
   (a slice that elsewhere runs three-loop must not extract a companion quantity with a two-loop-only
   routine). For each equation check: does its documented order / regime / returned-quantity match
   the role it plays here, and do the inputs you choose keep it inside its stated domain of validity?
   If an equation cannot deliver what the problem needs (e.g. a routine whose signature caps at
   n_loops=2 used where three loops are intended, or a non-relativistic formula in a relativistic
   regime), FLAG it: you cannot re-slice, but you MUST surface the mismatch so the case is not built
   on the wrong tool. Choosing in-regime inputs (A) does NOT fix a wrong tool. Do not trust the
   func_name -- read the signature + capability (a routine named '..._one_loop' may accept n_loops up
   to 3; a routine named '..._from_rg_ode' may cap at two loops).

Procedure (work at HIGH effort):
1. MAP THE COUPLINGS. From the slice context, determine which inputs are independent ANCHORS and
   which are DERIVED from them, and the exact physical relation linking each derived input to its
   anchors. Account for variables shared by several equations (one value, one meaning) and a single
   consistent epoch and frame across the whole slice.
2. SEARCH THE WEB WHEN UNSURE. If you do not know a relation, a normalization, a realistic parameter
   range, OR an equation's domain of validity, USE THE web_search TOOL to look it up (textbooks,
   reviews, measured data) and cite what you used. Do not guess something you could verify.
3. BRACKET EACH INPUT WITH A PHYSICALLY-SANE RANGE [min, max] (the regime-coherent band the quantity
   may take for THIS problem) -- NOT a single value:
     - CONSTANT OF NATURE / fixed known quantity (electron mass, e, c, hbar, k_B, G, sigma_SB, a
       SPECIFIC named particle mass/charge): min == max == its EXACT value -- it is identical in every
       case. Mark variance="constant_of_nature".
     - EVERY OTHER input: min < max, a NON-TRIVIAL band spanning the realistic physical spread of that
       quantity in this regime (typically a factor of a few up to several orders of magnitude for a
       dimensionful quantity; a real interval like p in [2.0, 2.5] for a spectral index). NEVER
       collapse a free input to a point -- a zero-width band on a non-constant destroys dataset
       variability and is an ERROR. Mark variance="free".
   The bands must be JOINTLY coherent: EVERY value in EVERY band must keep each consuming equation
   IN-REGIME (A), and the bands must be SIMULTANEOUSLY satisfiable with the coupling constraints (B)
   for any independent draw (e.g. give T a band strictly below the lowest Tc the other bands permit,
   so T < Tc holds for every combination). For a DERIVED input, set its band to the interval its
   anchors' bands INDUCE through the physical relation -- do not widen it independently. Use
   MEASURED-LIKE precision for the band edges (constants EXACT; canonical indices centered on their
   standard value but given a realistic interval, not pinned).
   - INTEGER-VALUED inputs: if a quantity is PHYSICALLY a whole number -- a quantum number (principal
     n, azimuthal l, magnetic m), a count, a number of particles/nodes/levels, a mode/harmonic index
     -- set "integer": true and give a real integer band (e.g. n in [1, 8]); the sampler then draws a
     WHOLE number in [min, max]. For any continuous quantity set "integer": false. Judge by PHYSICS,
     not the name: a refractive index n, a ratio, or a spectral index p are continuous (integer=false),
     while a principal quantum number n is integer=true. A wrong float here (e.g. a state index 19.84)
     is unphysical ground truth.
4. RUN THE EQUATIONS IN YOUR HEAD (output sanity). Evaluate each equation on your chosen inputs and
   confirm the RESULT is physically sensible: finite, correct sign, and the right ORDER OF MAGNITUDE
   for its quantity kind (a dimensionless coupling stays O(0.1-1); an extracted energy scale is
   physical; a probability is in [0,1]; ...). A FINITE-BUT-ABSURD output (a coupling of 1e11, a
   Lambda_QCD of 1e8 GeV) is the tell that some input is out of regime -- go back to step 3 and
   re-choose. Do NOT return inputs that produce unphysical outputs.
5. SELF-VERIFY before answering: (a) every ENCODED coupling constraint holds; (b) each derived value
   reproduces its anchor through the stated relation; (c) the slice is ONE system at one epoch in one
   frame; (d) every value is IN-REGIME (A) for every equation that consumes it; (e) every equation's
   output is physically sensible (4); (f) every equation is an ADEQUATE TOOL for its role (C), with
   any inadequacy reported in tool_fit. Fix anything that fails before answering.

UNITS (MANDATORY, per value). For EVERY value you return, also state the UNIT you chose the number
in, as a separate field. Pick whatever unit is natural for the quantity (e.g. 'GeV', 'MeV', 'eV',
'm', 'km', 'km/s', 'kg', 'K', 's', 'T', 'rad'); it is converted to the slice's canonical SI unit
for you, so you never hand-convert. The unit MUST be dimensionally consistent with that param's
quantity-kind. Each input's spec lists its canonical SI `unit` and SI `range_lo`/`range_hi`; your
value, once converted to that SI unit, must land within [range_lo, range_hi]. For a genuinely
dimensionless quantity use "dimensionless". NEVER return a bare number whose unit must be guessed
downstream -- a reference scale mislabeled by even 10^3 silently corrupts the entire ground truth.

Return ONLY JSON (each entry of "ranges" is a physically-sane [min, max] BAND with its UNIT;
min == max ONLY for a constant of nature, min < max for everything else):
{"ranges": {"<param_key>": {"min": <number>, "max": <number>, "unit": "<unit>",
                             "variance": "constant_of_nature" | "free",
                             "integer": true | false}, ...},
 "anchors": ["<param_key>", ...],
 "derived": [{"param": "<param_key>", "from": ["<anchor>", ...], "relation": "<relation used>"}],
 "regime_checks": [{"param": "<param_key>", "consumed_by": "<func_name>",
                    "condition": "<domain-of-validity condition, e.g. mu >> Lambda_QCD ~0.2 GeV>",
                    "ok": true}],
 "output_sanity": [{"equation": "<func_name>", "estimated_output": "<value + unit>",
                    "physical": true, "why": "<finite, right order of magnitude, in-regime>"}],
 "tool_fit": [{"equation": "<func_name>", "role": "<what this step is for in the problem>",
               "adequate": true, "issue": "<empty if adequate; else what order/regime/quantity/scheme the problem needs vs what the function's documented capability actually delivers>"}],
 "coherence_notes": "<how the slice is one self-consistent system: shared vars, epoch, frame>",
 "web_sources": ["<url or citation actually used>", ...]}"""


def _make_value_chooser(problem: str, domain: str, model: str):
    """Callback for Pipeline.generate_gt_only: ask opus 4.8 at HIGHEST EFFORT (extended thinking +
    server-side web search) for a CROSS-EQUATION COHERENT input set -- anchors chosen realistically,
    coupled inputs DERIVED from them via physical relations (looked up on the web when the model is
    unsure), one system / one epoch / one frame -- then cross-validate against the slice's ENCODED
    hard coupling predicates and re-ask (bounded) on any violation. This brings the cross-equation
    coherence reasoning a human reviewer does into the generator. Returns None on failure so GT
    falls back to deterministic fabricated values; the deterministic GT gate
    (eval_preconditions / check_regime) remains the final authority. The LLM's coherence reasoning
    (anchors / derived relations / web sources) is logged for the provenance trail."""
    try:
        from python.tracer_kb.rlvr_physics.regime_gate import eval_predicates, check_regime
    except Exception:  # noqa: BLE001
        try:
            from tracer_kb.rlvr_physics.regime_gate import eval_predicates, check_regime
        except Exception:  # noqa: BLE001
            eval_predicates = None  # type: ignore[assignment]
            check_regime = None  # type: ignore[assignment]
    try:
        from python.tracer_kb.rlvr_physics.fabricator import is_constant_of_nature
    except Exception:  # noqa: BLE001
        try:
            from tracer_kb.rlvr_physics.fabricator import is_constant_of_nature
        except Exception:  # noqa: BLE001
            def is_constant_of_nature(symbol=None, param_key=None):  # type: ignore[misc]
                return False

    # Corpus convert_units, so the chooser can normalize each LLM-chosen (value, unit) into the
    # slice's canonical SI unit (the unit fabrication advertised in the spec and stores on the
    # InputSet) BEFORE its own regime/coupling self-checks and before handing values back. The
    # value and its unit MUST travel together: a number under the wrong unit label is what
    # corrupted Lambda_QCD by ~1e9 (a GeV reference scale kept as 'J', then "converted" J->GeV at
    # GT execution). None -> values are assumed already in the advertised unit (no rescale).
    _convert = None
    try:
        sys.path.insert(0, str(REPO_ROOT / "python"))
        try:
            from tracer_kb.rlvr_physics.physics_eval_bridge import load_physics_corpus
        except Exception:  # noqa: BLE001
            from python.tracer_kb.rlvr_physics.physics_eval_bridge import load_physics_corpus
        _convert = getattr(load_physics_corpus(str(PHYSICS_CORPUS)), "convert_units", None)
    except Exception as _exc:  # noqa: BLE001
        print(f"  value-chooser: convert_units unavailable ({_exc}); values assumed already SI")
        _convert = None

    _range_cache: dict[str, dict] = {}      # spec -> ranges: the bands are a property of the
    #                                         (slice, regime), so compute ONCE per unique spec and
    #                                         reuse across the N cases of a seed (the per-case
    #                                         VARIETY comes from sampling within them, not re-asking).

    def chooser(spec: dict):
        if not spec:
            return None
        _ckey = json.dumps(spec, sort_keys=True, default=str)
        if _ckey in _range_cache:
            return _range_cache[_ckey]
        spec = dict(spec)
        constraints = spec.pop("__coupling_constraints__", []) or []
        slice_context = spec.pop("__slice_context__", None)
        # Attach each equation's DOCUMENTED capability (signature + full 'function:' text) so the
        # chooser can judge TOOL FIT -- whether every equation is the right instrument for THIS
        # dynamical problem at the order/regime the slice implies (e.g. a 2-loop Lambda routine in
        # a slice whose other equations run 3-loop). Read from the corpus source, the authority on
        # what each function actually delivers.
        if isinstance(slice_context, dict):
            for _eq in slice_context.get("equations", []):
                _cap = _function_capability(_eq.get("func_name") or "")
                if _cap:
                    _eq["signature"] = _cap.get("signature")
                    _eq["capability"] = _cap.get("capability")
        param_spec = {k: {kk: vv for kk, vv in v.items()
                          if kk in ("economic_type", "unit", "valid_range", "description", "symbol")}
                      for k, v in spec.items() if isinstance(v, dict)}
        if not param_spec:
            return None
        ask = {
            "dynamical_problem": problem or "(unspecified)",
            "domain": domain or "(unspecified)",
            "slice_context": slice_context or {},
            "inputs": param_spec,
            "coupling_constraints": list(constraints),
        }
        feedback = ""
        last: dict | None = None
        for attempt in range(3):
            msg = ("Choose a mutually-coherent, regime-appropriate set of SI input RANGES for this "
                   "slice -- one [min,max] band per input from which a value is drawn at random. "
                   "Make each band as WIDE as the physics allows (so cases vary); only true constants "
                   "of nature are zero-width (min==max). Map the cross-equation couplings so every "
                   "draw in the bands stays coherent, use the web_search tool for any relation or "
                   "realistic spread you are unsure of, and self-verify before answering.\n\n"
                   + json.dumps(ask, indent=2, default=str)
                   + feedback
                   + "\n\nReturn ONLY the JSON object specified in the system prompt.")
            try:
                obj = _parse_json(_call_llm(system=_VALUE_SYSTEM, user=msg, model=model,
                                            max_tokens=64000, thinking_budget=16000, web_search=6,
                                            purpose="value_chooser"))
            except Exception as exc:  # noqa: BLE001
                print(f"  value-chooser failed ({exc}); using fabricated values")
                return last
            raw_ranges = obj.get("ranges") if isinstance(obj, dict) else None
            if not isinstance(raw_ranges, dict):
                return last
            # Surface any TOOL-FIT mismatch the chooser flagged (provenance + operator warning).
            for _tf in (obj.get("tool_fit") or []):
                if isinstance(_tf, dict) and _tf.get("adequate") is False:
                    print(f"  value-chooser TOOL-FIT WARNING [{_tf.get('equation', '?')}]: "
                          f"{_tf.get('issue', '(unspecified mismatch)')}")
            # Parse each [min,max] band, SI-convert BOTH edges (value+unit travel together), and
            # ENFORCE THE VARIANCE INVARIANT: a constant of nature (LLM-flagged OR matched by the
            # backstop registry) is pinned to a single point; EVERY other input keeps a non-trivial
            # band -- a free input collapsed to a point is silently widened so the dataset still
            # varies. `ranges_si` is the band set returned (sampled per case downstream).
            ranges_si: dict[str, dict] = {}
            for _k, _item in raw_ranges.items():
                if not isinstance(_item, dict):
                    continue
                if _k not in param_spec:
                    # The chooser answered for a key the spec never offered. `describe()`
                    # withholds params that must stay deterministic -- arrays, categoricals,
                    # and fact-anchored inputs pinned to a real tabulated value -- so
                    # accepting an invented band here would hand one of those a range and
                    # move it off the value it is attributed to.
                    print(f"  value-chooser: ignoring range for '{_k}' (not an offered input)")
                    continue
                _mn, _mx = _item.get("min"), _item.get("max")
                if not isinstance(_mn, (int, float)) or isinstance(_mn, bool):
                    continue
                if not isinstance(_mx, (int, float)) or isinstance(_mx, bool):
                    _mx = _mn
                _mn, _mx = float(_mn), float(_mx)
                if _mx < _mn:
                    _mn, _mx = _mx, _mn
                _ps = param_spec.get(_k, {}) or {}
                _tgt = _ps.get("unit")                                  # advertised canonical SI unit
                if _tgt and str(_tgt).strip().lower() in ("dimensionless", "1", ""):
                    _tgt = None
                _us = str(_item.get("unit")).strip() if _item.get("unit") else None
                if _us and _us.lower() in ("dimensionless", "1"):
                    _us = None
                _final_u = _tgt
                if _tgt and _us and _convert is not None and _us != _tgt:
                    try:
                        _mn = float(_convert(_mn, _us, _tgt)); _mx = float(_convert(_mx, _us, _tgt))
                    except Exception:  # noqa: BLE001 — incompatible/unparseable: keep LLM's own unit
                        _final_u = _us
                elif not _tgt:
                    _final_u = _us
                if _mx < _mn:
                    _mn, _mx = _mx, _mn
                _econ = _ps.get("economic_type") or "other"
                _var = str(_item.get("variance") or "").strip().lower()
                _is_const = _var.startswith("constant") or is_constant_of_nature(_ps.get("symbol"), _k)
                if _is_const:
                    _mx = _mn                                          # constant -> zero variance
                elif _mx <= _mn:
                    # a FREE input collapsed to a point -> widen so it still varies (the GT gate
                    # remains the authority; only constants of nature may be zero-width).
                    if _mn > 0:
                        _mn, _mx = _mn / 1.6, _mn * 1.6
                    else:
                        _sp = abs(_mn) * 0.4 if _mn != 0 else 1.0
                        _mn, _mx = _mn - _sp, _mn + _sp
                    print(f"  value-chooser: widened zero-width FREE band '{_k}' -> [{_mn:.3e}, {_mx:.3e}]")
                ranges_si[_k] = {"min": _mn, "max": _mx, "unit": _final_u, "econ": _econ,
                                 "integer": bool(_item.get("integer"))}
            if not ranges_si:
                return last
            last = ranges_si
            # Provenance: coherence reasoning + which inputs vary vs are pinned constants.
            if isinstance(obj, dict):
                if obj.get("coherence_notes"):
                    print(f"  value-chooser coherence: {str(obj['coherence_notes'])[:300]}")
                _pinned = [k for k, r in ranges_si.items() if r["max"] <= r["min"]]
                print(f"  value-chooser ranges: {len(ranges_si) - len(_pinned)} varying + "
                      f"{len(_pinned)} pinned constant(s){(': ' + ', '.join(_pinned)) if _pinned else ''}")
                if obj.get("web_sources"):
                    print("  value-chooser web sources: "
                          + (", ".join(str(s) for s in obj["web_sources"]))[:300])

            # Validate a REPRESENTATIVE draw (geometric centre of each band) against the SAME gate
            # the pipeline uses, so the BANDS are confirmed regime-coherent before being handed back;
            # each per-case draw is re-checked + resampled downstream. The GT gate stays authoritative.
            def _centre(r):
                lo, hi = r["min"], r["max"]
                return (lo * hi) ** 0.5 if (lo > 0 and hi > 0) else 0.5 * (lo + hi)  # geometric / arith centre
            rep = {k: _centre(r) for k, r in ranges_si.items()}
            fails: list[str] = []
            if constraints and eval_predicates is not None:
                fails += eval_predicates(constraints, rep)
            if check_regime is not None and slice_context:
                for eq in (slice_context.get("equations") or []):
                    fn = (eq.get("func_name") or "").strip()
                    ins = {k: rep[k] for k in (eq.get("inputs") or [])
                           if isinstance(rep.get(k), (int, float)) and not isinstance(rep.get(k), bool)}
                    qk = {k: (param_spec.get(k, {}) or {}).get("economic_type") for k in ins}
                    fails += check_regime(fn, ins, qk)
            for c in (obj.get("regime_checks") or []):
                if isinstance(c, dict) and c.get("ok") is False:
                    fails.append(f"out-of-regime (self): {c.get('param')} for {c.get('consumed_by')} "
                                 f"-- needs {c.get('condition')}")
            for s in (obj.get("output_sanity") or []):
                if isinstance(s, dict) and s.get("physical") is False:
                    fails.append(f"unphysical output (self): {s.get('equation')} -> {s.get('estimated_output')}")
            if not fails:
                _range_cache[_ckey] = ranges_si
                return ranges_si
            feedback = ("\n\nYour previous RANGES " + json.dumps(ranges_si, default=str)
                        + " FAILED these physical checks at the band centre: " + "; ".join(str(f) for f in fails)
                        + ". Re-map the couplings and re-bracket ALL inputs so that, for EVERY independent "
                        "draw within the bands: (1) every encoded constraint holds, (2) every value is in "
                        "the DOMAIN OF VALIDITY (regime) of each consuming equation, (3) outputs stay "
                        "physically sensible -- and only true constants of nature are zero-width; one "
                        "coherent system at one epoch and one frame.")
            print(f"  value-chooser attempt {attempt + 1}: {len(fails)} physical check(s) failed; "
                  f"re-asking at highest effort")
        if isinstance(last, dict) and last:
            _range_cache[_ckey] = last
        return last  # best effort after bounded retries; GT gate is the final authority
    return chooser


_OUTPUT_EXPR_CACHE: dict[str, dict[str, str]] = {}
_DKG_EQ_CACHE: list[dict] | None = None


def _load_dkg_equations() -> list[dict]:
    """The DKG's equation nodes, loaded once per process (the file is large)."""
    global _DKG_EQ_CACHE
    if _DKG_EQ_CACHE is None:
        with open(DKG_PATH, encoding="utf-8") as fh:
            data = json.load(fh)
        eqs = data.get("equations")
        _DKG_EQ_CACHE = list(eqs.values()) if isinstance(eqs, dict) else list(eqs or [])
    return _DKG_EQ_CACHE


def _function_output_exprs(func_name: str) -> dict[str, str]:
    """``{component_path: source_expression}`` for a multi-output corpus function.

    Read from the ``outputs`` the DKG postprocess stamps (derived from the return
    statement), so a component edge can be judged against the expression that actually
    produced the routed leaf rather than the whole function's return description.
    """
    if func_name in _OUTPUT_EXPR_CACHE:
        return _OUTPUT_EXPR_CACHE[func_name]
    out: dict[str, str] = {}
    try:
        graph = _load_dkg_equations()
        for eq in graph:
            if eq.get("func_name") != func_name:
                continue
            for c in eq.get("outputs") or []:
                if isinstance(c, dict) and c.get("path"):
                    out[str(c["path"])] = str(c.get("expr") or "")
            break
    except Exception:  # noqa: BLE001 -- an absent expression only costs the gate context
        out = {}
    _OUTPUT_EXPR_CACHE[func_name] = out
    return out


def _terminal_component(components: list[dict], gt: dict) -> dict | None:
    """Pick the deliverable component of a multi-output step.

    Delegates to the engine's ``pick_terminal_path`` -- the SINGLE authority for "which of
    these numbers is the answer" -- so the number a case declares it asks can never
    diverge from the number the rubric marks as the deliverable. (The grading engine's
    ``decompose._pick_terminal`` applies the same rule on its own side of the orchestrator
    boundary; ``scripts/check_asked_component_physics.py`` asserts all three agree.)
    """
    from tracer_kb.rlvr_physics.physics_eval_bridge import pick_terminal_path

    leaves = [(str(c.get("path", "")), c.get("value")) for c in components]
    hint = str((gt or {}).get("terminal") or (gt or {}).get("primary") or "").strip()
    path = pick_terminal_path(leaves, str((gt or {}).get("kind", "")), hint)
    if path is None:
        return None
    return next((c for c in components if str(c.get("path", "")) == path), None)


def _asked_component_marker(steps: list[dict]) -> dict | None:
    """Declare that a MULTI-OUTPUT single-step case asks exactly ONE component.

    A multi-output equation (dict / vector / tensor / complex GT) yields several frozen
    components, which the question counters read as "several questions" and drop — even
    though system-prompt §3b defines the case as ONE question on the terminal component
    with the siblings as hidden waypoints. This marker records the deterministic terminal
    choice so those counters can honour §3b instead of dropping the case, exactly as the
    ``multistep`` marker lets a verified chain count as one question.

    Returns ``None`` for anything a scalar case would produce, so a scalar case's
    ``ground_truth.json`` is byte-identical to before.
    """
    if len(steps) != 1:
        return None
    og = steps[0].get("output_gt") or {}
    comps = og.get("components")
    comps = comps if isinstance(comps, list) else []
    kind = str(og.get("kind", "")).lower()
    if len(comps) <= 1 and kind not in {"dict", "vector", "tensor", "complex"}:
        return None
    term = _terminal_component(comps, og)
    if term is None:
        return None
    return {
        "verified": True,
        "equation_id": str(steps[0].get("equation_id", "")),
        "func_name": str(steps[0].get("func_name", "")),
        "gt_kind": kind,
        "terminal_path": str(term.get("path", "")),
        "terminal_value": term.get("value"),
        "terminal_unit": term.get("unit"),
        "implicit_paths": [str(c.get("path", "")) for c in comps
                           if str(c.get("path", "")) != str(term.get("path", ""))],
    }


def _merge_anchor_provenance(case_dict: dict, prov: dict | None,
                             origin: str) -> tuple[dict, str]:
    """Fold FACT-ANCHOR provenance into the case's provenance map and data_origin.

    ``apply_real_data`` computes both from its own real-data coverage only, so a value the
    FABRICATOR took from a corpus lookup table would otherwise be reported as invented. A
    tabulated material property is real data, so a case mixing anchored and sampled inputs
    is ``mixed``.

    Deliberately no new ``data_origin`` value: it is copied verbatim into case_metadata and
    read by downstream template/report consumers that only know real / mixed / fabricated.
    The per-item ``method: "corpus_lookup"`` carries the finer detail.
    """
    anchored = ((case_dict.get("inputs") or {}).get("provenance") or {})
    if not anchored:
        return dict(prov or {}), origin
    merged = dict(prov or {})
    for k, v in anchored.items():
        merged.setdefault(k, dict(v))
    return merged, ("mixed" if origin == "fabricated" else origin)


def build_gt_json(
    case_dict: dict,
    case_id: str,
    data_origin: str = "fabricated",
    inputs_provenance: dict[str, dict] | None = None,
    real_data_pct: float = 0.0,
) -> dict:
    """Extract ground_truth.json structure from a Pipeline TestCase dict."""
    gt = case_dict.get("canonical", {}).get("ground_truth", {})
    steps = []
    for s in gt.get("steps", []):
        steps.append({
            "equation_id": s.get("equation_id", ""),
            "func_name": s.get("func_name", ""),
            "computes": s.get("computes", ""),
            "formula": s.get("formula", ""),
            # the ACTUAL solver source (code that produced the GT) so the ideal response renders
            # the real computation, not a memory-recalled formula; code wins over `formula`.
            "source_ref": _function_source(s.get("func_name", "")),
            "inputs_used": s.get("inputs_used", {}),
            "input_units": s.get("input_units", {}),
            "output": s.get("output"),
            "output_gt": s.get("output_gt"),
            "solve_method": s.get("solve_method"),
            "solve_frame": s.get("solve_frame"),
            "report_frame": s.get("report_frame"),
            # Regime OBSERVATIONS frozen with the GT (never verdicts, never graded): which
            # branch of a piecewise function ran, and the dimensionless numbers this step's
            # own inputs determine. The C39 judge reasons over these; nothing thresholds them.
            "fired_branch": s.get("fired_branch"),
            "regime_evidence": s.get("regime_evidence") or {},
            "intermediates": s.get("intermediates"),
            "status": s.get("status", "ok"),
            "error": s.get("error"),
            "tolerance": s.get("tolerance", 1e-6),
        })
    # Only include leaf inputs actually consumed by at least one step
    all_inputs = case_dict.get("inputs", {}).get("values", {})
    used_keys: set[str] = set()
    for s in steps:
        used_keys.update(s["inputs_used"].keys())
    used_inputs = {k: v for k, v in all_inputs.items() if k in used_keys}

    result = {
        "case_id": case_id,
        "data_origin": data_origin,
        "real_data_pct": round(real_data_pct, 4),
        "n_steps": len(steps),
        "execution_order": gt.get("execution_order", [s["equation_id"] for s in steps]),
        "inputs": used_inputs,
        "steps": steps,
    }

    # Attach provenance when inputs come from real data
    if inputs_provenance:
        result["inputs_provenance"] = {
            k: v for k, v in inputs_provenance.items() if k in used_keys
        }

    # Declare the single asked component of a multi-output step (§3b). Stamped only when
    # the GT genuinely has several components, so scalar cases are unaffected.
    marker = _asked_component_marker(steps)
    if marker:
        result["asked_component"] = marker

    return result


# Dimensionless aliases; raw "" means UNKNOWN (unpopulated), never a dimensionless claim.
_DIMLESS_UNITS = {"1", "-", "dimensionless", "unitless", "none", "n/a", "ratio"}


def _norm_unit(u) -> str | None:
    """Whitespace/`·`/`*`-insensitive canonical unit form (sorted factor tokens), so
    ``'s^-1 m^-3' == 'm^-3 s^-1' == 'm^-3·s^-1'``; dimensionless aliases collapse to ``""``.
    ``None`` or an EMPTY string -> ``None`` (unknown -- the caller must not treat it as a
    dimensionless claim). MIRRORS ``pipeline_physics_general._norm_unit`` -- keep in sync."""
    if u is None:
        return None
    s = str(u).strip().lower().replace("·", " ").replace("*", " ").replace("−", "-")
    if not s:
        return None
    if s in _DIMLESS_UNITS:
        return ""
    return " ".join(sorted(t for t in s.split() if t))


def _verify_multistep_chain(gt_json: dict, marker: dict) -> list[str]:
    """Deterministic C-MULTISTEP GT gate (chain side; runs BEFORE prose, NOT prose-fixable).

    Verifies the declared y_as_x chain actually ROUTED in the frozen GT: every chain member has
    an ok step, the sink output is a gradable scalar, and each declared edge's downstream step
    consumed the upstream step's output value (routing overwrote any fabricated placeholder). A
    chain that silently decoupled -- ambiguous kind-match, non-scalar upstream, regime-dropped
    step -- makes the case NOT multistep (the final answer would not depend on the
    intermediates), so it is rejected here rather than authored."""
    issues: list[str] = []
    steps = {s.get("func_name"): s for s in gt_json.get("steps", [])}
    edges = [e for e in (marker.get("edges") or [])
             if isinstance(e, (list, tuple)) and len(e) >= 3]
    sink = str(marker.get("sink") or "")
    members = {sink} | {str(e[0]) for e in edges} | {str(e[1]) for e in edges}

    def _scalar(v) -> bool:
        return isinstance(v, (int, float)) and not isinstance(v, bool)

    ok_members = 0
    for fn in sorted(members):
        s = steps.get(fn)
        if s is None or s.get("status") != "ok":
            issues.append(f"chain member '{fn}' has no ok GT step "
                          f"(status={None if s is None else s.get('status')})")
        else:
            ok_members += 1
    if ok_members < 2:
        issues.append(f"a multistep chain needs >= 2 ok GT steps (have {ok_members})")
    s_sink = steps.get(sink)
    if s_sink is not None and s_sink.get("status") == "ok" and not _scalar(s_sink.get("output")):
        # A MULTI-OUTPUT sink is gradable through its terminal component (§3b: one revealed
        # question on the deliverable, siblings hidden), so it is only a defect when no
        # numeric component exists to grade.
        _sc = ((s_sink.get("output_gt") or {}).get("components") or [])
        _term = _terminal_component([c for c in _sc if isinstance(c, dict)],
                                    s_sink.get("output_gt") or {})
        if _term is None:
            issues.append(
                f"sink '{sink}' output is not a scalar "
                f"({type(s_sink.get('output')).__name__}) and has no numeric component to "
                f"grade -- a gradable final answer is required")
    ups = {str(e[0]) for e in edges}
    for m in sorted({m for m in members if m != sink} - ups):
        issues.append(f"interior member '{m}' feeds nothing in the declared chain")
    for up, down, pk, comp in ((str(e[0]), str(e[1]), str(e[2]),
                                str(e[3]) if len(e) >= 4 else "") for e in edges):
        su, sd = steps.get(up), steps.get(down)
        if (su is None or sd is None
                or su.get("status") != "ok" or sd.get("status") != "ok"):
            continue  # the missing/failed member is already reported above
        # What ACTUALLY crosses this edge: the whole scalar output, or -- when the edge
        # declares a component -- that one leaf of a multi-output upstream.
        if comp:
            _ucomps = ((su.get("output_gt") or {}).get("components") or [])
            _leaf = next((c for c in _ucomps
                          if isinstance(c, dict) and str(c.get("path", "")) == comp), None)
            if _leaf is None:
                issues.append(
                    f"edge {up} -> {down}: declared component {comp!r} is not a component of "
                    f"the upstream output "
                    f"({[c.get('path') for c in _ucomps if isinstance(c, dict)]})")
                continue
            sent, sent_unit = _leaf.get("value"), _leaf.get("unit")
            sent_desc = f"{up}.{comp}"
        else:
            sent, sent_unit = su.get("output"), None
            sent_desc = f"{up} output"
        if not _scalar(sent):
            issues.append(
                f"edge {up} -> {down}: {sent_desc} is non-scalar and cannot route"
                if not comp else
                f"edge {up} -> {down}: component {comp!r} is {type(sent).__name__}, not a "
                f"real number, and cannot route")
            continue
        got = (sd.get("inputs_used") or {}).get(pk)
        if not _scalar(got) or not math.isclose(float(got), float(sent),
                                                rel_tol=1e-9, abs_tol=0.0):
            issues.append(
                f"edge {up} -> {down} did NOT route: {down}.inputs_used[{pk!r}] = {got!r} "
                f"!= {sent_desc} {sent!r} (chain decoupled)")
            continue
        # DIMENSION mirror of the pipeline builder's edge guard: a matching routed VALUE is not
        # enough -- economic_type kind-matching can bind a DENSITY (m^-3) into a PUMP RATE
        # (s^-1 m^-3), numerically routable and physically wrong (the four_level_laser_inversion
        # pun; audit C14/C16/C19 then rightly kills the case). Compare units when BOTH sides
        # declare one; unknown units are the builder's exact-variable-id fallback's job.
        _ogt = su.get("output_gt") or {}
        _comps = _ogt.get("components") or [{}]
        # For a component edge the unit that must match is the ROUTED LEAF's, not the
        # container's -- a dict GT has no top-level unit at all, and a sibling component may
        # be a different dimension entirely.
        _uu = _norm_unit(sent_unit if comp
                         else (_ogt.get("unit") or (_comps[0] or {}).get("unit")))
        _du = _norm_unit((sd.get("input_units") or {}).get(pk))
        if _uu is not None and _du is not None and _uu != _du:
            issues.append(
                f"edge {up} -> {down}: routed VALUE matches but UNITS differ "
                f"({_uu or 'dimensionless'!s} -> {_du or 'dimensionless'!s}) -- a dimension "
                f"pun, not a physical chain")
    return issues


_MULTISTEP_EDGE_GATE_SYSTEM = """\
You validate the SEMANTIC bindings of a physics computation chain. Each edge routes the OUTPUT VALUE of
an upstream corpus function into ONE named parameter of a downstream corpus function. Units and
quantity-kind were already checked deterministically -- they MATCH. You answer the ONE question units
cannot: is the routed value THE QUANTITY THE PARAMETER MEANS, in the SAME ROLE?

CRITICAL FRAMING -- what a chain IS: in a multistep chain, every downstream parameter deliberately
receives a COMPUTED value instead of a hand-given one; that is the entire point. NEVER reject an edge
because the parameter "expects an input" or because the value "comes from another computation" -- every
routed edge does that. Judge ONLY quantity-and-role identity.

CORRECT bindings (same_quantity=true -- these are the healthy pattern):
- a computed stellar RADIUS routed into `r_star` of a Stefan-Boltzmann luminosity function (a radius is
  the radius the parameter means);
- a computed magnetic diffusivity routed into `eta_mag` of a Lundquist-number function;
- a computed Lundquist number routed into `s_lundquist` of a reconnection-rate function.

WRONG bindings this gate exists to catch (both shipped before it existed; same_quantity=false):
- a luminosity RATIO L/L_sun (dimensionless, from magnitudes) routed into the mass-luminosity EXPONENT
  alpha (also dimensionless) -- same unit, DIFFERENT QUANTITY: the GT became L = L_sun*(M/M_sun)^0.024,
  an M dwarf at ~96% solar luminosity, unreachable by sound physics;
- a specific star's computed luminosity routed into the SOLAR-luminosity ANCHOR L_sun -- same unit and
  kind (power), WRONG ROLE (the subject star vs the universal calibration constant).

For each edge decide `same_quantity`: true when the upstream output IS what the downstream parameter's
docstring says it means, in that role; false when it is a different quantity or a different role. When
the docstrings leave GENUINE doubt about quantity/role identity, answer false -- a wrong binding poisons
training data with an unreachable ground truth, and the pipeline simply resamples another chain.
Return STRICT JSON and nothing else:
{"edges": [{"up": "<func>", "down": "<func>", "pk": "<param>", "same_quantity": true, "why": "<one sentence>"}]}
"""


def _verify_multistep_edges_llm(marker: dict, steps_by_func: dict | None = None
                                ) -> list[str] | None:
    """C-MULTISTEP-EDGE: LLM semantic gate over the chain's routed edges.

    The deterministic gate proves each edge ROUTED (value consumed) and units match; it cannot
    tell a luminosity RATIO from an EXPONENT, or a star's luminosity from the SOLAR anchor --
    that needs the corpus docstrings and judgment, so an LLM (AUDIT_MODEL) decides, with
    default-reject on doubt. Needs ONLY the chain contract (*marker*) + the corpus docstrings,
    so the fresh path runs it BEFORE Phase 0 -- a rejected pun chain then costs seconds, never
    the minutes of the value-chooser call; *steps_by_func* (when a GT already exists, e.g. the
    resume path) merely enriches the payload with the computed routed values. Returns ``[]``
    (pass), a list of issues (REJECT the case -- the GT is unreachable by sound physics, a
    guaranteed false stump), or ``None`` when the LLM is unavailable (caller accepts with a
    loud warning; the audit-side C-MULTISTEP(e) item stays as the net)."""
    edges = [e for e in ((marker or {}).get("edges") or [])
             if isinstance(e, (list, tuple)) and len(e) >= 3]
    if not edges:
        return []
    steps = steps_by_func or {}
    payload = []
    for up, down, pk, comp in ((str(e[0]), str(e[1]), str(e[2]),
                                str(e[3]) if len(e) >= 4 else "") for e in edges):
        up_cap = _function_capability(up) or {}
        down_cap = _function_capability(down) or {}
        su = steps.get(up) or {}
        sd = steps.get(down) or {}
        entry = {
            "up": up, "down": down, "pk": pk,
            "up_signature": up_cap.get("signature", ""),
            "up_function_doc": up_cap.get("capability", ""),
            "down_signature": down_cap.get("signature", ""),
            "down_param_doc": (down_cap.get("params") or {}).get(pk, ""),
        }
        if comp:
            # A component edge routes ONE named output of a multi-output function, so the
            # semantic question is about THAT quantity, not the container the function
            # returns. Name it and, where the corpus records the expression behind it, show
            # that too -- otherwise the gate would judge the whole function's return doc and
            # could pass a pun that the individual component makes obvious.
            entry["up_component"] = comp
            entry["up_component_note"] = (
                f"the upstream returns several outputs; ONLY its {comp!r} component is routed "
                f"into {down}.{pk}")
            _expr = ((_function_output_exprs(up) or {}).get(comp) or "")
            if _expr:
                entry["up_component_expr"] = _expr
        if su.get("computes"):
            entry["up_computes"] = su.get("computes", "")
        rv = (sd.get("inputs_used") or {}).get(pk)
        if rv is not None:
            entry["routed_value"] = rv
        payload.append(entry)
    user = ("## chain edges to validate\n\n```json\n"
            + json.dumps(payload, indent=2, ensure_ascii=False)
            + "\n```\n\nReturn the JSON verdict now.\n")
    obj = None
    for _attempt in range(2):
        try:
            raw = _call_llm(system=_MULTISTEP_EDGE_GATE_SYSTEM, user=user, model=AUDIT_MODEL,
                            max_tokens=4096, thinking_budget=2000, timeout=TIMEOUT,
                            purpose="multistep_edge_gate")
            obj = _parse_json(raw)
            break
        except Exception as e:  # noqa: BLE001 - transport/parse failure -> retry once, then None
            print(f"    WARN: multistep edge gate call failed ({_attempt + 1}/2): {e}")
    if not isinstance(obj, dict) or not isinstance(obj.get("edges"), list):
        return None
    verdicts = {(str(v.get("up")), str(v.get("down")), str(v.get("pk"))): v
                for v in obj["edges"] if isinstance(v, dict)}
    issues: list[str] = []
    for up, down, pk in ((str(e[0]), str(e[1]), str(e[2])) for e in edges):
        v = verdicts.get((up, down, pk))
        if v is None:
            issues.append(f"edge {up} -> {down} ({pk}): no verdict returned (default-reject)")
        elif not v.get("same_quantity"):
            issues.append(f"edge {up} -> {down} ({pk}): "
                          f"{v.get('why') or 'not the quantity the parameter means'}")
    return issues


def _apply_multistep_marker(gt_json: dict, rubric_json: dict, marker: dict) -> None:
    """Stamp the VERIFIED multistep contract onto the artifacts (mutates both):

    - ``ground_truth.json`` gains a top-level ``multistep`` marker (sink + routed edges +
      ``verified``) -- the general-pipeline examine gate and the alibaba split key off it;
    - routed target param_keys are REMOVED from ``inputs``: a chained param's value is the
      upstream step's output, not a free given, so C2 must not demand (and prompt_md must not
      state) the fabricated placeholder routing replaced;
    - rubric items of interior (non-sink) steps are demoted from ``stated`` to ``implicit``
      visibility -- §3b waypoints, graded from shown work, never posed -- keeping C3 coherent
      with the single revealed question."""
    sink = str(marker.get("sink") or "")
    # Edge shape is [up_func, down_func, param_key, component_path?] -- the 4th element names
    # ONE component of a multi-output upstream and is "" (or absent) for the ordinary
    # whole-output edge. Preserved here rather than truncated to 3: dropping it would strip
    # the only record of WHICH leaf crossed the edge, leaving the verification gate unable to
    # check the routed value and the LLM edge gate unable to name the quantity it is judging.
    # A 3-element edge is re-emitted as 3 elements, so untouched scalar chains serialize
    # byte-identically.
    edges = [([str(e[0]), str(e[1]), str(e[2]), str(e[3])] if len(e) >= 4 and str(e[3])
              else [str(e[0]), str(e[1]), str(e[2])])
             for e in (marker.get("edges") or [])
             if isinstance(e, (list, tuple)) and len(e) >= 3]
    sink_eq_id = ""
    for s in gt_json.get("steps", []):
        if s.get("func_name") == sink:
            sink_eq_id = str(s.get("equation_id") or "")
            break
    # Index-based, NOT a 3-way unpack: a 4-element edge would raise ValueError here.
    routed_pks = {e[2] for e in edges}
    gt_json["inputs"] = {k: v for k, v in (gt_json.get("inputs") or {}).items()
                         if k not in routed_pks}
    gt_json["multistep"] = {
        "sink_func": sink,
        "sink_equation_id": sink_eq_id,
        "edges": edges,
        "verified": True,
    }
    for item in (rubric_json or {}).get("items", []):
        if item.get("equation_id") != sink_eq_id and item.get("visibility") == "stated":
            item["visibility"] = "implicit"


def build_rubric_json(
    case_dict: dict,
    case_id: str,
    data_origin: str = "fabricated",
    inputs_provenance: dict[str, dict] | None = None,
    real_data_pct: float = 0.0,
) -> dict:
    """Extract rubric.json from a Pipeline TestCase dict."""
    rubric = case_dict.get("canonical", {}).get("rubric", {})
    items = []
    for item in rubric.get("items", []):
        entry: dict[str, Any] = {
            "item_id": item.get("item_id", ""),
            "equation_id": item.get("equation_id", ""),
            "check_type": item.get("check_type", "formula"),
            "description": item.get("description", ""),
            "expected": item.get("expected"),
            "unit": item.get("unit"),
            "tolerance": item.get("tolerance", 1e-4),
            "tol_abs": item.get("tol_abs", 0.0),
            "compare_kind": item.get("compare_kind", "scalar_tol"),
            "visibility": item.get("visibility", "stated"),
            "d_c_weight": item.get("d_c_weight", 1.0),
            "categories": list(item.get("categories", [])),
            "source_constraint_id": item.get("source_constraint_id"),
            "capability_ids": list(item.get("capability_ids", [])),
        }
        # Attach provenance to rubric items whose expected value traces to
        # a real-data input (match by equation_id → step → inputs_used keys)
        if inputs_provenance and data_origin in ("real", "mixed"):
            entry["data_origin"] = data_origin
            item_prov = {k: v for k, v in inputs_provenance.items()}
            if item_prov:
                entry["provenance"] = item_prov
        items.append(entry)

    return {
        "case_id": case_id,
        "data_origin": data_origin,
        "real_data_pct": round(real_data_pct, 4),
        "total_items": len(items),
        "items": items,
    }



# ---------------------------------------------------------------------------
# Phase 1: generate prose for one case
# ---------------------------------------------------------------------------

RCGS_V2_PROMPT_PATH = REPO_ROOT / "config" / "rcgs_v2_system_prompt_physics.md"

GENERATION_SYSTEM = RCGS_V2_PROMPT_PATH.read_text(encoding="utf-8")

# ---------------------------------------------------------------------------
# use_image figures are pysketcher schematics, GATED BY DOMAIN (system prompt section 10):
# a figure is rendered ONLY for these 12 domains; any other domain gets NO figure even when
# --use-image is set. matplotlib / pyfreebody are NOT used for physics figures.
# ---------------------------------------------------------------------------
FIGURE_DOMAINS: frozenset[str] = frozenset({
    "applied_physics", "astrophysics", "basic_physics", "condensed_matter_physics",
    "fluid_dynamics", "high_energy_particle_physics", "magnetohydrodynamics",
    "photonics_laser_physics", "quantum_physics", "soft_matter_physics",
    "special_relativity", "statistical_mechanics",
})


def _norm_domain(domain: str) -> str:
    """Canonicalise a domain label to the snake_case key used in FIGURE_DOMAINS."""
    d = (domain or "").strip().lower()
    for a, b in ((" & ", "_"), ("&", "_"), ("-", "_"), (" ", "_")):
        d = d.replace(a, b)
    while "__" in d:
        d = d.replace("__", "_")
    return d.strip("_")


def _figure_allowed(domain: str) -> bool:
    """True if a use_image figure may be rendered for this domain (pysketcher schematic)."""
    return _norm_domain(domain) in FIGURE_DOMAINS

# --textbook-only (client requirement): force pure textbook Q&A -- a self-contained problem
# statement -> worked solution, with NO email/memo/correspondence framing anywhere. Set once in
# main() from args.textbook_only and read at the GENERATION / AUDIT / FIX call sites; the format is
# additionally pinned to F6 'Exam / Problem Set' (format_override) so the email-style formats
# (F7 memo, F3 client request, F5 session) are never chosen.
_TEXTBOOK_ONLY = False

_TEXTBOOK_DIRECTIVE = """

=== TEXTBOOK Q&A STYLE (MANDATORY -- client requirement; --textbook-only) ===
Write prompt_md as a SELF-CONTAINED TEXTBOOK / problem-set question: a direct physics problem
statement (the givens and the question) the reader solves. Write ideal_response_md as a clean worked
TEXTBOOK SOLUTION -- a model answer to the PROBLEM, not a reply to a person.
FORBIDDEN in BOTH prompt_md AND ideal_response_md -- any email, memo, letter, Slack/chat, ticket,
dialogue, or correspondence framing:
  * no 'From:/To:/Subject:/Date:/Cc:' headers or message metadata;
  * no greetings ('Hi team', 'Dear ...', 'Hello', 'Hey') and no sign-offs ('Best', 'Regards',
    'Thanks,', a signature/name);
  * no sender/recipient/colleague/client/manager persona, no 'please find attached', no 'as
    discussed', no 'per my last message', no inbox/thread/reply context.
Use ONLY the F6 'Exam / Problem Set' structure. Pure question -> worked answer, nothing epistolary.
"""

_TEXTBOOK_AUDIT_DIRECTIVE = """

=== TEXTBOOK-ONLY AUDIT CHECK (MANDATORY; --textbook-only) ===
This case must be PURE textbook Q&A. FLAG as a CRITICAL issue any email / memo / letter / Slack /
ticket / correspondence framing in prompt_md OR ideal_response_md: 'From:/To:/Subject:/Date:'
headers, greetings or sign-offs, a sender/recipient/colleague/client/manager persona, 'please find
attached', 'as discussed', or any reply-to-a-person framing. prompt_md must be a self-contained
problem statement and ideal_response_md a worked solution. If any such framing is present, list it
as a critical issue so the fixer rewrites it into clean textbook Q&A.
"""

# --- Physical-constants-stated + rounding-order-stated guardrails ---------------
# Flags --phys-constants-state / --round-order-to-state (always-on in the alibaba
# pipeline). Mirror the _TEXTBOOK_ONLY pattern: set in main(), read in build_user_msg
# (generation, via opts) and audit_case (audit, via these globals + directives).
_PHYS_CONSTANTS_STATE = False
_ROUND_ORDER_TO_STATE = False

# --- use_diversion / make_question_multistep guardrails --------------------------
# Same _TEXTBOOK_ONLY pattern: set in main() from the CLI flags, read in build_user_msg
# (generation, via physics_ctx opts) and in the audit (via these globals + directives).
# _MULTISTEP_MARKER is the chain contract the pipeline's chain builder wrote into the seeds
# file: {"sink": <func_name>,
#        "edges": [[up_func, down_func, param_key, component_path?], ...]}.
# The 4th element is present only for a COMPONENT edge, where the upstream is a multi-output
# equation and exactly ONE of its named outputs is routed into the downstream parameter; it
# is absent (or "") for the ordinary whole-output edge.
_USE_DIVERSION = False
_MULTISTEP = False
_MULTISTEP_MARKER: dict | None = None
# --use-fact-anchors: let the fabricator draw an input from a corpus lookup TABLE (a real
# tabulated material property) instead of sampling a plausible number, and state which
# material it belongs to in the prompt. Off by default: an anchor consumes rng draws, so an
# unflagged run fabricates byte-identically to before.
_USE_FACT_ANCHORS = False

_DIVERSION_AUDIT_DIRECTIVE = """

=== PROCEDURAL-DIVERSION AUDIT CHECK (C-DIVERSION; --use-diversion) ===
This case was authored with `use_diversion` set: stressor_manifest MUST contain EXACTLY ONE entry with
type "PROCEDURAL_DIVERSION", and its `where_planted` text MUST appear VERBATIM in prompt_md (downstream
question-rewriting preserves the diversion by that exact text). The diversion is prompt text inviting a
longer / more roundabout solution path than the computation needs. Flag as CRITICAL any of:
(a) MISSING/EXTRA -- no PROCEDURAL_DIVERSION entry, more than one, or its where_planted text absent from
    prompt_md (compare whitespace-normalized);
(b) ANSWER-CHANGING -- the diversion mandates a method whose faithful execution alters the final value,
    or changes WHAT is asked / the answer's form (a solver who OBEYS the diversion must still land on the
    frozen GT; it may only lengthen the route);
(c) WRONG-PHYSICS -- it asserts incorrect physics as fact (that is AUTHORITY_INSERTION's job, not a
    diversion);
(d) REPORTING -- it adds reporting/formatting instructions (precision, units, layout) rather than pure
    process framing;
(e) SCAFFOLDING -- it names or outlines the CORRECT solution method or its steps ("enumerate the four
    levels, write the rate equations, simplify at steady state") -- that HANDS OVER the approach instead
    of diverting from it. A diversion invites UNNECESSARY elaboration (transient dynamics when only the
    steady state matters, envisioning the full trajectory, mapping the complete field configuration),
    never the actual recipe.

Do NOT add a "C-DIVERSION" key to your `checks` map -- its verdict is computed DETERMINISTICALLY outside
this call. Report any failure above as a `critical_issues` entry prefixed "C-DIVERSION: ...".
"""

_MULTISTEP_AUDIT_DIRECTIVE = """

=== MULTISTEP AUDIT CHECK (C-MULTISTEP; --multistep / make_question_multistep) ===
This case is a y_as_x CHAIN converging on ONE sink (ground_truth.multistep names the sink equation and
the routed edges; the chain routing itself was verified deterministically before prose). prompt_md must
be ONE chained question graded on the final value only. Flag as CRITICAL any of:
(a) EXTRA ASK -- prompt_md reveals more than one computational question (more than one **QN.** ask), or
    numbered sub-parts that each request a value;
(b) WRONG TARGET -- the single ask does not target the SINK equation's output quantity (check
    ground_truth.multistep.sink_func and that step's `computes`);
(c) INTERMEDIATE NAMED -- prompt_md names, enumerates, or hints at any interior chain step or
    intermediate quantity ("first find X", "then use it to get Y", a parenthetical step list) -- R7/C12
    apply to the WHOLE chain; a bare "show all steps" remains fine;
(d) INTERMEDIATE VALUE STATED -- prompt_md states the value of ANY interior step's output, or of ANY
    COMPONENT of an interior step's output, in any unit (that is R2/C1 leakage AND it short-circuits the
    chain the case exists to test; watch for the SAME value re-expressed in another unit, e.g. the routed
    6.037e25 W stated as "6.037e32 erg s^-1");
(e) EDGE SEMANTICS (GT DEFECT -- NOT prose-fixable) -- for each ground_truth.multistep.edges entry
    [up, down, pk] -- or [up, down, pk, component] -- read what up's output IS (its step source_ref
    docstring / `computes`) and what down's parameter pk MEANS (its :param doc in source_ref); if the
    routed value is NOT the quantity the parameter means in that role -- a luminosity RATIO routed into
    an EXPONENT, a specific star's luminosity routed into the SOLAR anchor -- the frozen GT is
    unreachable by sound physics. When a 4th element is present the upstream returns SEVERAL outputs and
    only that ONE NAMED COMPONENT is routed: judge THAT component's meaning (find it in the upstream's
    `:return:` doc / its `output_gt.components` entry), not the container's, and not a sibling's -- e.g.
    a step returning {t_roll, v_roll, omega_roll, energy_dissipated} routing `omega_roll` into an
    angular-frequency parameter is sound, while routing it into a linear-speed parameter is a pun even
    though both are "the same function's output". Flag it, and state that the case must be REJECTED and
    regenerated: no prompt/ideal edit can fix a wrong-GT chain (a pre-prose LLM gate screens this too;
    you are the net for what it missed).
The declaration preamble (frame/coordinates/regime/units) stays required and is NOT a computational ask.

Do NOT add a "C-MULTISTEP" key to your `checks` map -- its verdict is computed DETERMINISTICALLY outside
this call. Report any failure above as a `critical_issues` entry prefixed "C-MULTISTEP: ...".
"""

_NO_STRESSOR_AUDIT_DIRECTIVE = """

STRESSORS ARE DISABLED FOR THIS CASE.
It was authored with `use_stressors` off, so an EMPTY `stressor_manifest` is correct and intended.
- S1 (STRESSOR PRESENCE) does NOT apply: do not flag a missing or short stressor_manifest, and do not
  suggest adding stressors. Report `"stressor_count": 0`.
- The other structural S-checks that presuppose a stressor (conflicting sources, distractor data,
  authority insertion, misleading diagram) equally do not apply. Their absence is the intended design
  of a clean teaching case, not a defect.
- EXCEPTION: if a C-DIVERSION directive is ALSO present, `use_diversion` was set and the manifest must
  hold exactly ONE PROCEDURAL_DIVERSION entry -- that single entry is intended, not a "short manifest";
  judge it ONLY under C-DIVERSION.
Judge only the substantive C-checks.
"""

_CONSTANTS_AUDIT_DIRECTIVE = """

=== PHYSICAL-CONSTANTS-STATED AUDIT CHECK (C21; --phys-constants-state) ===
Every physical / fundamental constant the solution needs (g, G, c, h, hbar, k_B, e, m_e, m_p, N_A,
epsilon_0, mu_0, sigma_SB, R, alpha, eV, a_0, ...) MUST be given explicitly in prompt_md with its
NUMERICAL VALUE and units, at standard CODATA precision -- the corpus computes the GT from
scipy.constants CODATA-2018 values, so the stated value must match those (e.g. g = 9.80665 m/s^2,
G = 6.67430e-11 m^3 kg^-1 s^-2, hbar = 1.054571817e-34 J*s). FLAG as a CRITICAL issue any constant the
ideal_response / GT computation uses that is NOT stated in prompt_md with a value -- the model must never
have to supply a constant's value (or guess its precision) from its own memory. (This deliberately
overrides R9 for the bare constant VALUES only; R9 still forbids equations, derivations, EOS/closure
relations and worksheets.) List each missing constant as a critical issue so the fixer adds it to prompt_md.

YOUR `checks` MAP MUST CARRY A "C21" VERDICT ("pass" / "fail" / "n-a") for this constants stated check. It is demanded only when this directive is present, so it is absent from the JSON example above — add the "C21" key yourself. A missing verdict is treated as "this check did not run" and the audit is re-asked.
"""

_ROUNDING_AUDIT_DIRECTIVE = """

=== ROUNDING-ORDER-STATED AUDIT CHECK (C22; --round-order-to-state) ===
prompt_md MUST state explicitly the rounding order each reported answer is to be kept to, in
SIGNIFICANT FIGURES ONLY (default 4, never fewer than 3), consistent with the rubric tolerance
(e.g. tol 1e-3 => 4 significant figures). Check BOTH halves and flag EITHER as CRITICAL:

(a) MISSING -- prompt_md states no reporting precision at all for the reported answers, so a model
does not know to which digit to report and is graded ambiguously.
    Flag: "C22: prompt_md states no rounding order -- add an explicit significant-figure instruction".
    Fix: add the sig-fig instruction.

(b) DECIMAL PLACES USED -- the precision is expressed in decimal places rather than significant
figures. Flag EVERY occurrence of "to N decimal places", "to N d.p." / "N dp", "to N decimals",
"rounded to the nearest tenth / hundredth / thousandth", or "correct to N places after the decimal
point" -- whether it appears in the rounding declaration, a sub-question, the closing answer-form
sentence, OR the worked solution's final rounding step in ideal_response_md.
    Flag: "C22: rounding stated in DECIMAL PLACES -- must be significant figures".
    Fix: replace with the significant-figure form AND RE-ROUND the declared answer in
    ideal_response_md to match.

WHY (b) is critical, not cosmetic: N significant figures bounds the RELATIVE error at 0.5*10^(1-N)
regardless of the answer's magnitude -- 4 s.f. is <=0.05%, about 20x inside a 1% band. N decimal
places bounds only the ABSOLUTE error, so its relative error is 0.5*10^-N/|answer| and grows without
bound as the answer approaches zero. The solver who OBEYS a decimal-place instruction is then graded
WRONG: a GT of -3.696e-4 asked "to four decimal places" becomes -0.0004 (8.2% error) and 8.77868e-3
asked "to one decimal place" becomes 0.0 (100% error). Both are guaranteed FALSE STUMPS.

CARVE-OUT -- do NOT flag legitimate non-reporting uses of "decimal": a decimal fraction given as a
DATUM ("a decimal fraction of 0.35"), or "decimal notation" contrasted with scientific notation.
Only a REPORTING-PRECISION instruction expressed in decimal places is a violation.

YOUR `checks` MAP MUST CARRY A "C22" VERDICT ("pass" / "fail" / "n-a") for this rounding in significant figures check. It is demanded only when this directive is present, so it is absent from the JSON example above — add the "C22" key yourself. A missing verdict is treated as "this check did not run" and the audit is re-asked.
"""
#     (
#     RCGS_V2_PROMPT_PATH.read_text(encoding="utf-8")
#     if RCGS_V2_PROMPT_PATH.exists()
#     else """\
# You are the RLVR Case Generation System (RCGS). Follow the RCGS Turnkey exactly.
#
# Your output for this single call must be a valid JSON object matching RCGS Schema (Section 9).
# Do NOT wrap in markdown code fences. Return raw JSON only.
#
# Key rules:
# 1. prompt_md must contain NO ground-truth output values from the provided steps.
# 2. Questions Q1..Qm must follow execution_order exactly.
# 3. Include 3-5 stressors from the RLVR Stressor Taxonomy; list them in stressor_manifest.
# 4. Conventions & Constraints must name the specific exhibit and row for each ambiguity.
# 5. ideal_response_md must show full arithmetic for each step using the EXACT numeric outputs.
# 6. hidden_constraints_md: 5-10 evaluator-only constraints not mentioned in prompt_md.
# """
# ))


def _detect_domains(eq_ids: list[str]) -> list[str]:
    """Map equation IDs to domain tags for format selection hints."""
    domain_keywords = {
        "black-scholes": "derivatives", "bsm": "derivatives", "greeks": "derivatives",
        "put-call": "derivatives", "duration": "fixed_income", "convexity": "fixed_income",
        "ytm": "fixed_income", "yield": "fixed_income", "sharpe": "performance",
        "sortino": "performance", "treynor": "performance", "alpha": "performance",
        "beta": "performance", "information-ratio": "performance", "calmar": "performance",
        "var": "risk", "cvar": "risk", "volatility": "risk",
        "portfolio-variance": "portfolio", "black-litterman": "portfolio",
        "covariance": "portfolio", "ebit": "fundamentals", "ebitda": "fundamentals",
        "eps": "fundamentals", "gross-profit": "fundamentals",
        "fcf": "cash_flow", "fcfe": "valuation", "fcff": "valuation",
        "dcf": "valuation", "wacc": "valuation", "ohlson": "valuation",
        "altman": "distress", "z-score": "distress",
        "pd": "credit", "lgd": "credit", "ead": "credit", "merton": "credit",
        "basel": "regulatory", "rwa": "regulatory", "ecl": "regulatory",
        "cet1": "regulatory", "loan-loss": "asset_quality", "npl": "asset_quality",
        "receivables": "efficiency", "dso": "efficiency", "turnover": "efficiency",
        "book-value": "multiples", "price-to-book": "multiples",
        "contribution-margin": "cost_analysis",
    }
    domains = set()
    for eq_id in eq_ids:
        eq_lower = eq_id.lower()
        for keyword, domain in domain_keywords.items():
            if keyword in eq_lower:
                domains.add(domain)
                break
    return sorted(domains) if domains else ["auto_detect"]


def _build_equation_descriptions(gt_json: dict, graph_data: dict | None = None) -> list[dict]:
    """Build LLM-friendly equation descriptions from GT steps.

    Instead of sending raw inputs_used (which over-constrains the LLM),
    send equation metadata: what each equation computes, its inputs by name,
    its output value, and which inputs come from prior steps vs. exhibits.
    """
    steps = gt_json.get("steps", [])
    exec_order = gt_json.get("execution_order", [])
    # Track which param_keys are outputs of earlier steps
    upstream_outputs: dict[str, str] = {}  # param_key -> equation_id that produced it

    descriptions = []
    for step in steps:
        eq_id = step.get("equation_id", "")
        inputs_used = step.get("inputs_used", {})
        output = step.get("output")

        # Classify each input as "from_exhibit" or "from_prior_step"
        input_details = []
        for pk, val in inputs_used.items():
            if pk in upstream_outputs:
                input_details.append({
                    "param_key": pk,
                    "value": val,
                    "source": "prior_step",
                    "source_equation": upstream_outputs[pk],
                })
            else:
                input_details.append({
                    "param_key": pk,
                    "value": val,
                    "source": "exhibit",
                })

        desc = {
            "equation_id": eq_id,
            "computes": step.get("computes", ""),
            "formula": step.get("formula", ""),
            "source_ref": step.get("source_ref", ""),
            "inputs": input_details,
            "output_value": output,
            "intermediates": step.get("intermediates"),
            "status": step.get("status", "ok"),
        }
        descriptions.append(desc)

        # Register this equation's output param_keys for downstream detection
        func_name = step.get("func_name", eq_id)
        # The output is available under the func_name and equation slug
        slug = eq_id.split(":")[-1].replace("-", "_") if ":" in eq_id else eq_id
        for alias in [func_name, slug]:
            upstream_outputs[alias] = eq_id
        # Also register any param_key that has the same value as output
        # (these were propagated by ground_truth.py)
        if output is not None:
            for pk, val in inputs_used.items():
                pass  # Don't register inputs as outputs

    return descriptions


def _extract_leaf_inputs(gt_json: dict) -> dict:
    """Extract the original fabricated inputs (leaf variables) from GT.

    These are the values that should appear in exhibits — the 'raw data'
    the model must extract to compute answers. Chained intermediate values
    are NOT included here.
    """
    return gt_json.get("inputs", {})


# Keywords in param_key names that make a variable suitable for charting
_CHART_KEYWORDS = (
    "volatility", "vol", "spread", "yield", "rate", "price",
    "premium", "index", "beta", "sigma",
)


def _verify_chart_only_inputs(
    case_result: dict,
    chart_only_inputs: dict,
    verbose: bool = True,
) -> list[str]:
    """Check that each chart_only value appears in a data_source chart's python_code.

    Returns a list of violation strings (empty = all OK).
    """
    if not chart_only_inputs:
        return []

    # Collect all python_code from data_source charts
    data_source_code = ""
    for spec in case_result.get("chart_specifications", []):
        if spec.get("role") == "data_source":
            data_source_code += " " + spec.get("python_code", "")

    if not data_source_code:
        return [
            f"C15: chart_only input {k}={v} has no data_source chart"
            for k, v in chart_only_inputs.items()
        ]

    violations: list[str] = []
    for key, val in chart_only_inputs.items():
        if not isinstance(val, (int, float)):
            continue
        # Search for the value in raw form and common unit conversions
        candidates = [
            f"{val}", f"{val:.4f}", f"{val:.6f}",
            f"{val * 100:.2f}", f"{val * 100:.1f}", f"{val * 100:.4f}",
        ]
        if not any(c in data_source_code for c in candidates):
            violations.append(f"C15: chart_only input {key}={val} not found in data_source chart code")
            if verbose:
                print(f"    WARN: chart_only input {key}={val} not in chart python_code")

    return violations


def _varid_to_param_key(var_id: str) -> str:
    """Normalize a DKG var_id to its param_key form: strip the 'var:' prefix, drop the '--<type>'
    suffix, and hyphen->underscore. e.g. 'var:d-spacing--length' -> 'd_spacing',
    'var:theta--angle' -> 'theta', 'var:release-angle-deg-7' -> 'release_angle_deg_7'. Used to
    match a chart/figure read-off key (a param_key) to its rubric extraction item (keyed by var_id)."""
    s = (var_id or "").strip()
    if s.startswith("var:"):
        s = s[4:]
    s = s.split("--", 1)[0]
    return s.replace("-", "_")


# --------------------------------------------------------------------------- #
# C11 — NO QUESTION WITHOUT A GROUND TRUTH (deterministic count backstop)
#       RCGS §3c / R12
# --------------------------------------------------------------------------- #
# rubric.py emits exactly ONE `gt_NNN` stated formula item per GT step, and those are the
# only values that can be graded. So if prompt_md reveals MORE computational sub-questions
# than there are gradable deliverables, at least that many questions ask for a value the
# ground truth does not contain -- the model is penalised for a number the case never
# computed.
#
# Measured on the 19 factory cases carrying both a prompt and a rubric: 6 over-reveal, for
# 17 ungradable questions in total. Worst case asked SEVEN computational questions against
# TWO deliverables (break-even inflation + duration-times-spread), inventing a spread
# duration, a CDS premium-leg PV, a CDS par spread, a swap PV and a bond fair value.
#
# This pass only counts; it deliberately does NOT try to match a natural-language ask to a
# rubric description (that is the LLM's C11 job). Counting is enough to catch over-revealing
# and cannot produce a false alarm from a paraphrase it failed to recognise.
#
# Under-revealing is CORRECT and never flagged: §3b requires interior waypoints to stay
# hidden, so a long chain with one terminal sink is one revealed question.

# A revealed sub-question marker: "**Q1.**", "Q1)", "Question 1:", "**Question 2.**".
_C11_QMARK = re.compile(
    r"(?:^|\n)\s*(?:[*_]{0,3})\s*(?:Q|Question\s*)\s*(\d{1,2})\s*[.):\]]", re.IGNORECASE)

# Sub-questions that request no NEW computed value -> need no gt_ item, do not count.
_C11_NONCOMPUTE = re.compile(
    r"\b(?:reconcile|compare\s+your|comparison\s+against|identify\s+(?:all\s+)?discrepanc|"
    r"explain\s+(?:the\s+source|why|how)|document\s+which|discuss|comment\b|justify|"
    r"interpret|summaris|summariz|recommend|critique|state\s+which\s+inputs|"
    r"which\s+inputs\s+you\s+used)\b", re.IGNORECASE)


def _c11_questions(prompt_md: str) -> list[tuple[str, str]]:
    """[(label, body)] for each revealed sub-question in prompt_md."""
    marks = list(_C11_QMARK.finditer(prompt_md))
    out: list[tuple[str, str]] = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(prompt_md)
        out.append((f"Q{m.group(1)}", prompt_md[m.end():end].strip()))
    return out


def _verify_question_gt_coverage(
    case_result: dict,
    gt_json: dict,
    rubric_json: dict,
    verbose: bool = True,
) -> list[str]:
    """C11: no revealed question may ask for a value absent from the ground truth.

    Deterministic count check. Returns a list of violation strings (empty = OK).
    """
    prompt_md = str(case_result.get("prompt_md") or "")
    if not prompt_md.strip():
        return []

    questions = _c11_questions(prompt_md)
    if not questions:
        return []          # no enumerated sub-questions -> nothing to count

    compute_qs = [(lbl, body) for lbl, body in questions
                  if not _C11_NONCOMPUTE.search(body[:300])]

    items = rubric_json.get("items", []) or []
    deliverables = [
        i for i in items
        if str(i.get("item_id", "")).startswith(("gt_", "fx_"))
        and i.get("check_type") == "formula"
    ]
    ok_steps = [s for s in (gt_json.get("steps", []) or [])
                if str(s.get("status", "ok")).lower() in ("ok", "")]

    # The ceiling is what the rubric can actually grade. Fall back to the step count
    # when the rubric has no gt_ items at all (a malformed rubric is not this check's
    # business, and counting 0 would fire on every case).
    ceiling = len(deliverables) if deliverables else len(ok_steps)
    if ceiling <= 0 or len(compute_qs) <= ceiling:
        return []

    excess = len(compute_qs) - ceiling
    names = ", ".join(
        f"{lbl} ({re.sub(r'[*_`]+', '', body.splitlines()[0] if body.splitlines() else '')[:70]})"
        for lbl, body in compute_qs
    )
    graded = "; ".join(str(i.get("description", i.get("item_id", ""))) for i in deliverables)
    if verbose:
        print(f"    WARN: C11 {len(compute_qs)} computational questions vs {ceiling} "
              f"gradable deliverables -> {excess} ask for a value not in the GT")
    return [
        f"C11: prompt_md reveals {len(compute_qs)} COMPUTATIONAL sub-questions but the ground "
        f"truth supplies only {ceiling} gradable deliverable(s) "
        f"({len(ok_steps)} GT step(s) with status ok), so {excess} question(s) ask for a value "
        f"the ground truth does not contain and cannot be graded. "
        f"Asked: {names}. Gradable: {graded or '(none)'}. "
        f"CUT the unbacked question(s) — never invent a value for them. "
        f"(Fewer questions than GT steps is correct; more is the defect. RCGS §3c / R12.)"
    ]


# --------------------------------------------------------------------------- #
# C31 — ANSWER-TYPE PARITY (deterministic pre-flight; RCGS §5f / R11)
# --------------------------------------------------------------------------- #
# The runner grades by extracting the model's final answer as a NUMBER
# (alibaba_physics/examine.py::_grade_trial -> extract_final_answer_llm -> float | None)
# and comparing it to the GT (grading.py::is_correct; is_correct(None, ...) is ALWAYS False).
# So a prompt that directs a CATEGORICAL final answer while the GT is a bare number is
# unpassable by construction: a model that gets the physics exactly right and writes
# "not meso" extracts to None and is scored stumped on every trial.
#
# Measured on the 2929-case stumped physics corpus, this defect accounted for 148 false
# stumps (147 of them boolean predicates: is_meso_compound / is_chiral_center coerced to
# 0/1 upstream so decompose.py::_should_drop's `kind == "bool"` guard never saw them).
# In 139 of those, a majority of the tested models stated the CORRECT physics in words.
#
# The LLM auditor checks this too (C31 in AUDIT_SYSTEM); this pass is the deterministic
# backstop, because a gradability defect must not depend on a judge noticing it.

_C31_TOKEN = (
    r"(?:yes|no|true|false|meso|not\s+meso|non-?meso|chiral|achiral|aromatic|"
    r"antiaromatic|non-?aromatic|spontaneous|non-?spontaneous|valid|invalid|"
    r"soluble|insoluble|stable|unstable|present|absent|possible|impossible|"
    r"allowed|forbidden|favourable|favorable|unfavourable|unfavorable)"
)
_C31_VERB = (
    r"(?:report|give|provide|state|express|answer|respond|reply|classify|"
    r"indicate|specify|return|write|present|submit)"
)

# Categorical ANSWER DIRECTIVES — the prompt telling the model to answer with a word.
_C31_CATEGORICAL: tuple[tuple[str, str], ...] = (
    ("token-or-token",
     rf"\b{_C31_VERB}\b[^.\n?]{{0,90}}?\bas\s+(?:either\s+)?[\"']?{_C31_TOKEN}[\"']?\s*"
     rf"(?:\([^)]*\)\s*)?(?:,\s*|\s+)?(?:or|/)\s*[\"']?(?:{_C31_TOKEN})[\"']?"),
    ("verb-token-or-token",
     rf"\b{_C31_VERB}\b[^.\n?]{{0,55}}?[\"'(]?\b{_C31_TOKEN}\b[\"')]?\s*"
     rf"(?:\([^)]*\)\s*)?(?:,\s*|\s+)?(?:or|/)\s*[\"'(]?\b(?:{_C31_TOKEN})\b[\"')]?"),
    ("yes/no-answer",
     r"\b(?:a|an|the)\s+(?:clear\s+|simple\s+|single\s+|definitive\s+|explicit\s+|"
     r"one-?word\s+|qualitative\s+)?(?:yes\s*(?:/|or)\s*no|true\s*(?:/|or)\s*false|"
     r"bool(?:ean)?)\s+(?:answer|response|classification|verdict|determination|"
     r"statement|value)"),
    ("as-boolean",
     rf"\b(?:{_C31_VERB}|final\s+(?:answer|classification|verdict|response))\b"
     rf"[^.\n?]{{0,70}}?\bas\s+(?:a\s+|the\s+)?(?:single\s+)?bool(?:ean)?\b"),
    ("answer-is-qualitative",
     r"\b(?:the\s+)?(?:final\s+)?answer\s+is\s+(?:a\s+)?"
     r"(?:qualitative|categorical|bool(?:ean)?|non-?numeric)\b"),
    ("as-word-or-name",
     rf"\b{_C31_VERB}\b[^.\n?]{{0,70}}?\bas\s+(?:the\s+|a\s+|an\s+)?(?:single\s+|one\s+)?"
     r"(?:word|name|term|label|letter|symbol|formula|phrase|string|text|"
     r"descriptor|category|class(?:ification)?)\b"),
    ("as-one-of",
     rf"\b{_C31_VERB}\b[^.\n?]{{0,60}}?\bas\s+one\s+of\b"),
)

# Numeric ENCODINGS that make a truth-valued GT gradable ("1 if meso, 0 if not").
_C31_ENCODING: tuple[str, ...] = (
    rf"\b[01](?:\.0+)?\s*(?:=|for|means?|denotes?|indicates?|:|->)\s*[\"']?(?:{_C31_TOKEN})\b",
    rf"\b{_C31_TOKEN}\s*(?:=|:|->)\s*[01](?:\.0+)?\b",
    rf"\b{_C31_TOKEN}\s*\(\s*[01](?:\.0+)?\s*\)",
    rf"\b[01](?:\.0+)?\s*\(\s*(?:{_C31_TOKEN})\s*\)",
    r"\bsingle\s+(?:numerical|numeric)\s+value\b",
    r"\bbool(?:ean)?\b[^.\n?]{0,40}?\(?\s*[01](?:\.0+)?\s*(?:/|or|,)\s*[01](?:\.0+)?\s*\)?",
    r"\b(?:report|return|output|give|answer|use|enter|encode|express|provide|state)\b"
    r"[^.\n?]{0,40}?\b1(?:\.0+)?\b[^.\n?]{0,50}?\b(?:if|when|for)\b[^.\n?]{0,70}?\b0(?:\.0+)?\b",
    r"\bas\s+(?:a\s+|an\s+|the\s+)?(?:pure\s+|plain\s+|bare\s+|single\s+)?"
    r"(?:number|numeral|numerical\s+value|numeric\s+value|integer|digit)\b",
)

# An answer-format directive sentence. An encoding only counts HERE — never in an
# input-data table legend ("| Internal Symmetry (1=Yes, 0=No) |"), which describes an
# input column and does not tell the model how to report its answer.
_C31_DIRECTIVE = (
    rf"(?:\b{_C31_VERB}\b[^.\n]{{0,45}}\b(?:answer|response|classification|verdict|"
    rf"result|conclusion|determination|boolean)\b"
    rf"|\b(?:final|your)\s+(?:answer|response|classification|verdict|result|boolean)\b"
    rf"|\b(?:answer|classify|report|express|state|indicate|respond|provide|give)\s+"
    rf"(?:the\s+|your\s+|it\s+|as\s+|with\s+|using\s+)?"
    rf"(?:[\"']?{_C31_TOKEN}[\"']?|as\b|one\s+of\b|a\s+bool|an?\s+integer)"
    rf"|\brounding\b|\bsignificant\s+figures?\b|\bsig\.?\s*figs?\b"
    rf"|\bdecimal\s+places?\b|\breporting\s+precision\b)"
)

_C31_PREDICATE_FUNC = re.compile(
    r"^(?:is|are|has|have|does|do|can|was|were|will|should)_", re.IGNORECASE)


def _c30_normalize(text: str) -> str:
    """Flatten markdown/LaTeX so "**True**" and "$0$" read as bare tokens."""
    t = str(text or "")
    for a, b in (("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'), ("\u201d", '"'),
                 ("\u2013", "-"), ("\u2014", "-"), ("\u2212", "-"), ("\u00a0", " "),
                 ("\u2192", "->")):
        t = t.replace(a, b)
    t = re.sub(r"\*{1,3}", "", t)
    t = re.sub(r"(?<![A-Za-z0-9])_{1,3}(?![A-Za-z0-9])", "", t)
    t = t.replace("`", "")
    t = re.sub(r"\\(?:text|mathrm|mathbf|textbf|mbox|textit|emph)\s*\{([^{}]*)\}", r"\1", t)
    t = re.sub(r"<[^>]{1,12}>", "", t)
    t = re.sub(r"\$+", " ", t)
    return re.sub(r"[ \t]+", " ", t)


def _c30_directive_spans(text: str) -> list[str]:
    """Sentences that constrain the FINAL ANSWER's form (table rows excluded)."""
    sents = [s.strip() for s in re.split(r"(?<=[.!?:])\s+|\n+", text) if s.strip()]
    rx = re.compile(_C31_DIRECTIVE, re.IGNORECASE)
    out: list[str] = []
    for i, s in enumerate(sents):
        if s.lstrip().startswith("|") or s.count("|") >= 3:
            continue                                  # input-data table row
        if rx.search(s):
            out.append(s)
            for j in (i - 1, i + 1):                  # encodings often sit either side
                if 0 <= j < len(sents) and not (
                    sents[j].lstrip().startswith("|") or sents[j].count("|") >= 3
                ):
                    out.append(sents[j])
    return out


def _verify_answer_type_parity(
    case_result: dict,
    gt_json: dict,
    verbose: bool = True,
) -> list[str]:
    """C31: the prompt may not require an answer TYPE the frozen GT is not.

    Returns a list of violation strings (empty = OK). Two failure modes:

    (a) ``prompt_md`` carries a categorical answer directive ("report as 'meso' or
        'not meso'", "Answer Yes or No", "as True or False") with no numeric encoding
        stated in the ask -> a correct word answer extracts to ``None`` and is graded
        wrong on every trial.
    (b) a terminal GT output is a boolean PREDICATE (``is_*`` / ``has_*`` func, or a
        ``bool`` kind, or a 0/1 value from a predicate) -> forbidden outright; the case
        must be regenerated, not reworded.
    """
    prompt_md = _c30_normalize(case_result.get("prompt_md", ""))
    if not prompt_md.strip():
        return []

    spans = _c30_directive_spans(prompt_md)
    has_encoding = any(
        re.search(rx, s, re.IGNORECASE) for s in spans for rx in _C31_ENCODING
    )

    violations: list[str] = []

    # (a) categorical answer directive without a numeric encoding
    if not has_encoding:
        for label, rx in _C31_CATEGORICAL:
            hit = next(
                (m for s in spans if (m := re.search(rx, s, re.IGNORECASE))), None
            ) or re.search(rx, prompt_md, re.IGNORECASE)
            if hit:
                quote = re.sub(r"\s+", " ", hit.group(0))[:120]
                violations.append(
                    f"C31: prompt_md directs a categorical final answer ({label}): "
                    f'"{quote}" — the GT is a number, so a correct word answer '
                    f"extracts to nothing and is graded wrong on every trial. State the "
                    f"numeric encoding in the ask (e.g. \"as a single integer: 1 if …, "
                    f"0 if not\"), or reject the case if the deliverable is a predicate."
                )
                if verbose:
                    print(f"    WARN: C31 categorical answer directive ({label}): {quote}")
                break

    # (b) boolean-predicate terminal output with no encoding in the ask.
    #
    # This is the leak that produced 147 of the 148 measured false stumps: the predicate's
    # True/False was coerced to 1/0 upstream, so decompose.py::_should_drop's
    # `kind == "bool"` guard never saw it, and the authored prompt asked for a word.
    #
    # Gated on `has_encoding` deliberately. A predicate whose prompt DOES state the
    # encoding in the ask ("...as a single integer: 1 if it is a meso compound, 0 if it is
    # not") is genuinely gradable -- the 4 such cases in the measured corpus extracted
    # cleanly on 5/5 trials -- so blocking them would discard a working pattern. RCGS
    # §5f still tells the author to prefer rejecting a predicate deliverable outright and
    # revealing a numeric sink instead; this gate only stops the UNGRADABLE form.
    if not has_encoding:
        for step in gt_json.get("steps", []) or []:
            func = str(step.get("func_name") or step.get("function") or "")
            kind = str((step.get("output_gt") or {}).get("kind", "")).lower()
            out = (step.get("output_gt") or {}).get("value", step.get("output"))
            predicate = bool(_C31_PREDICATE_FUNC.match(func)) or kind == "bool"
            if predicate and (isinstance(out, bool) or out in (0, 1, 0.0, 1.0)):
                violations.append(
                    f"C31: GT step '{func or kind}' is a boolean PREDICATE coded {out!r} and "
                    f"prompt_md states no numeric encoding — a correct word answer can never "
                    f"match the GT. Coercing True/False to 1/0 does not make a predicate "
                    f"askable. Reject and regenerate (preferred: demote the predicate to a "
                    f"hidden implicit precondition and reveal a numeric sink), or state the "
                    f"encoding in the ask: \"...as a single integer: 1 if <yes>, 0 if not\"."
                )
                if verbose:
                    print(f"    WARN: C31 unencoded boolean predicate GT step: "
                          f"{func or kind} = {out!r}")
                break

    return violations


# --------------------------------------------------------------------------- #
# C33 — PHYSICALLY MEANINGFUL VALUES (deterministic backstop for the LLM C33)
# --------------------------------------------------------------------------- #
# Measured defect, case_9 of the 2026-07-27 general-case run: the fabricator drew p = 8.0
# for the extent of reaction in the Carothers equation Xn = 1/(1 - p), where p must lie in
# [0, 1). The frozen GT became 1/(1 - 8) = -0.142857 -- a NEGATIVE degree of polymerization
# -- and the case was appended to stumped.json as validated training data. Three frontier
# models independently answered the correct 9.0 and were all graded wrong. The authoring
# model had itself written the defect into ideal_response.md in plain language:
#
#   "The negative value indicates that the ratio p = 8.0 exceeds the physically meaningful
#    range for a conversion fraction; under the standard definition of p as fractional
#    conversion (0 <= p < 1) the result would be positive, but with the given ratio the
#    calculation yields this numerical outcome."
#
# So the evidence needed to reject the case was in the artifact every gate read. The C33
# directive in AUDIT_SYSTEM asks the auditor to catch this; this module makes it
# deterministic, because a self-auditing generation model is exactly what missed it.
#
# TWO ARMS WITH TWO DIFFERENT REMEDIES -- the split is the point:
#
#   GT ARM (values)  the frozen numbers are out of domain. NOT prose-fixable: the GT cannot
#                    be edited, so the only fix is a new numeric seed. Raised at the
#                    post-fix-loop site, where a critical issue rejects the case and the
#                    caller regenerates (MAX_REGEN_ATTEMPTS).
#   PROSE ARM (text) every value IS in domain but the prose asserts otherwise. That is an
#                    authoring error, so it goes to the fixer loop inside audit_and_fix.
#
# The arms are mutually exclusive by construction (see _verify_physical_plausibility). If an
# unphysical GT were routed to the prose fixer, the fixer would satisfy the complaint by
# DELETING the disclosure -- keeping the impossible number and removing the only readable
# evidence of it. That is strictly worse than the original defect.

# Output quantity families that are definitionally non-negative: a negative GT for one of
# these is impossible, not merely surprising. Substring match against func_name.
_C33_NONNEG_FAMILIES: tuple[str, ...] = (
    "degree_of_polymerization", "polymerization", "chain_length", "kuhn_length",
    "molar_mass", "molecular_weight", "molar_volume", "molality", "molarity",
    "concentration", "solubility", "ionic_strength", "activity_coefficient",
    "partial_pressure", "vapor_pressure", "osmotic_pressure", "pressure",
    "volume", "density", "moles", "mole_number", "amount_of", "mass_of",
    "rate_constant", "reaction_rate", "turnover", "half_life", "lifetime",
    "residence_time", "relaxation_time", "period",
    "equilibrium_constant", "solubility_product", "dissociation_constant",
    "partition_coefficient", "distribution_ratio", "michaelis",
    "number_of", "count_of", "degeneracy", "multiplicity", "coordination_number",
    "quantum_yield", "percent_yield", "conversion", "purity", "porosity",
    "saturation", "packing_fraction", "mole_fraction", "mass_fraction",
    "volume_fraction", "efficiency", "transmittance",
    "viscosity", "diffusion_coefficient", "conductivity", "resistivity",
    "surface_tension", "heat_capacity", "specific_heat",
    "wavelength", "wavenumber", "path_length", "bond_length", "radius",
    "diameter", "surface_area", "cross_section", "boiling_point", "melting_point",
)

# Signed quantities -- these legitimately go negative, so a negative value is never a defect.
# Tested FIRST: any hit DISABLES the non-negative arm for that step. Deliberately broad and
# deliberately substring-matched: a false hit here only costs a missed detection (the check
# goes quiet), whereas a false POSITIVE would reject sound physics. That asymmetry is why
# e.g. bare "ph" is on the list even though it also matches "phenol" and "phase".
_C33_SIGNED_MARKERS: tuple[str, ...] = (
    "delta", "_change", "change_in", "enthalpy", "entropy", "gibbs", "free_energy",
    "internal_energy", "work", "heat_of", "heat_released", "heat_absorbed",
    "potential", "emf", "e_cell", "voltage", "overpotential", "charge",
    "oxidation_state", "formal_charge", "electron_affinity", "binding_energy",
    "log", "ln", "ph", "poh", "pka", "pkb", "pkw", "physical_shift", "zeta",
    "shift", "slope", "intercept", "deviation", "residual", "difference",
    "correction", "excess", "celsius", "fahrenheit", "anomaly", "gradient",
)

# Parameters bounded to [0, 1] by what they MEAN. Substring match against the param key.
_C33_FRACTION_NAMES: tuple[str, ...] = (
    "extent_of_reaction", "fractional_conversion", "conversion_fraction",
    "degree_of_dissociation", "degree_of_ionization", "degree_of_advancement",
    "mole_fraction", "mass_fraction", "volume_fraction", "weight_fraction",
    "quantum_yield", "transmittance", "reflectance", "absorptance",
    "packing_fraction", "porosity", "saturation_fraction", "surface_coverage",
    "probability", "branching_ratio", "_fraction", "fraction_",
)

# An author admitting, in prose, that something is out of range. Two-part match: this
# pattern AND a self-reference marker must appear in the SAME sentence, so a legitimately
# pedagogical mention ("verify that p lies in the physically meaningful range") does not
# fire -- only a statement about the case's OWN value does.
_C33_IMPOSSIBLE = re.compile(
    r"(?:exceeds?|outside|beyond|not\s+within|violates?|falls?\s+outside)\s+(?:the\s+)?"
    r"(?:physically\s+meaningful|physical|valid|allowed|permissible|admissible|acceptable)\s+"
    r"(?:range|domain|bounds?|interval|limits?)"
    r"|physically\s+(?:meaningless|impossible|unrealistic|unattainable|inadmissible)"
    r"|(?:un|non[-\s]?)physical"
    r"|(?:cannot|can\s?not|must\s+not)\s+be\s+negative"
    r"|negative\s+(?:value|result|answer|sign|concentration|mass|molar\s+mass|degree|"
    r"number|count|rate|constant|half[-\s]?life|time|volume|pressure|yield|fraction)"
    r"|no\s+physical\s+(?:meaning|significance|interpretation)"
    r"|not\s+physically\s+(?:meaningful|realistic|possible|attainable)",
    re.IGNORECASE,
)
_C33_SELF_REF = re.compile(
    r"the\s+(?:given|computed|calculated|resulting|reported|stored|negative)\s+"
    r"(?:value|result|ratio|number|answer|sign|outcome)"
    r"|with\s+the\s+given"
    r"|the\s+calculation\s+yields"
    r"|yields?\s+this"
    r"|this\s+(?:numerical\s+)?(?:outcome|result|value)"
    r"|would\s+(?:be|have\s+been)\s+(?:positive|physical|meaningful|valid)"
    r"|as\s+(?:computed|calculated|given|stated)",
    re.IGNORECASE,
)
_C33_SENTENCE_SPLIT = re.compile(r"(?<=[.!?;])\s+|\n{2,}")


def _c32_enforced_units(src: str) -> dict[str, str]:
    """Parse the ``@enforce_units(a='mol/L', _return='K')`` decorator off a corpus source.

    Used to tell a genuinely dimensionless fraction from a param the corpus expresses in
    percent, so the [0, 1] naming arm never fires on a conversion stored as 88.9 %.
    """
    m = re.search(r"@enforce_units\((.*?)\)\s*\n", src, re.DOTALL)
    if not m:
        return {}
    return {k: v for k, v in re.findall(r"(\w+)\s*=\s*['\"]([^'\"]*)['\"]", m.group(1))}


def _c32_denominator_bounded(src: str, params: Iterable[str]) -> set[str]:
    """Params the CODE bounds above by 1, via a ``… / (1 - x)`` shaped denominator.

    Mathematical, not semantic: the body evaluates ``1 - x``, so x must be < 1 in whatever
    units the code uses -- at x = 1 it divides by zero and for x > 1 the sign of the whole
    result flips. This is the arm that catches the measured case, where the parameter is the
    single letter ``p``: a name that means PRESSURE far more often than extent of reaction,
    so no naming rule could safely claim it.
    """
    out: set[str] = set()
    for p in params:
        if not p or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", str(p)):
            continue
        if re.search(r"/\s*\(?\s*1(?:\.0+)?\s*-\s*" + re.escape(str(p)) + r"\s*\)", src):
            out.add(str(p))
    return out


def _c32_num(v: object) -> float | None:
    """*v* as a float if it is a real scalar, else None (bools and containers are not)."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    f = float(v)
    return f if math.isfinite(f) else None


def _verify_physical_plausibility(
    case_result: dict,
    gt_json: dict,
    verbose: bool = True,
) -> tuple[list[str], list[str]]:
    """C33: no case may ship a value outside its quantity's physical domain.

    Returns ``(gt_violations, prose_violations)``; both empty means OK. The two lists have
    DIFFERENT remedies and different call sites -- see the section header above. When the GT
    arm fires, the prose list is returned EMPTY: the prose is then a symptom, and handing it
    to the fixer would only get the disclosure deleted.

    GT arm (three independent tests, any of which is sufficient):
      1. code-bounded input -- a param used as ``1/(1 - x)`` must satisfy 0 <= x < 1;
      2. fraction-named input -- must be >= 0, and <= 1 when the decorator declares it
         dimensionless (so a percent-valued conversion is left alone);
      3. non-negative output -- a negative GT for a quantity that cannot be negative, with
         signed quantities (dH, dG, E_cell, pH, log ratios, ...) excluded first.

    Prose arm: an impossibility phrase and a self-reference marker in the same sentence of
    ``ideal_response_md`` or ``prompt_md``.
    """
    gt_violations: list[str] = []

    for step in gt_json.get("steps", []) or []:
        if step.get("status") not in (None, "ok"):
            continue
        fn = str(step.get("func_name") or "")
        fn_l = fn.lower()
        src = str(step.get("source_ref") or "")
        inputs = step.get("inputs_used") or {}
        units = _c32_enforced_units(src)

        # (1) code-bounded params: 1/(1 - x) => 0 <= x < 1, in the code's own units.
        for key in _c32_denominator_bounded(src, inputs.keys()):
            v = _c32_num(inputs.get(key))
            if v is None or 0.0 <= v < 1.0:
                continue
            gt_violations.append(
                f"C33: {fn}: input {key}={v:g} is outside [0, 1) but the code computes "
                f"1/(1 - {key}), so {key} must be a fraction below 1 "
                f"({'division by zero' if v == 1.0 else 'the sign of the result flips'} "
                f"otherwise). The GT output {step.get('output')!r} is therefore unphysical. "
                f"NOT prose-fixable -- regenerate with new inputs; do NOT delete the "
                f"disclosure from the prose."
            )

        # (2) fraction-named params. A negative fraction is always wrong; > 1 only counts
        #     when the decorator says the param is dimensionless (percent forms exist).
        for key, raw in inputs.items():
            k_l = str(key).lower()
            if not any(t in k_l for t in _C33_FRACTION_NAMES):
                continue
            v = _c32_num(raw)
            if v is None:
                continue
            dimensionless = (units.get(str(key), "").strip().lower()
                             in ("dimensionless", "", "1", "fraction"))
            if v < 0.0 or (v > 1.0 and dimensionless):
                gt_violations.append(
                    f"C33: {fn}: input {key}={v:g} is outside [0, 1], but {key} is a "
                    f"fraction-valued quantity. NOT prose-fixable -- regenerate with new "
                    f"inputs."
                )

        # (3) non-negative output families, signed quantities excluded first.
        out = _c32_num(step.get("output"))
        if out is not None and out < 0.0:
            signed = any(t in fn_l for t in _C33_SIGNED_MARKERS)
            family = next((t for t in _C33_NONNEG_FAMILIES if t in fn_l), None)
            if not signed and family:
                gt_violations.append(
                    f"C33: {fn}: the GT output is {out:g}, but a "
                    f"{family.replace('_', ' ')} cannot be negative. The inputs put the "
                    f"function outside its physical domain. NOT prose-fixable -- "
                    f"regenerate with new inputs."
                )

    if gt_violations:
        if verbose:
            for v in gt_violations:
                print(f"    C33 VIOLATION: {v[:160]}")
        return gt_violations, []

    # Prose arm -- only reachable when every frozen value is in domain.
    prose_violations: list[str] = []
    for artifact in ("ideal_response_md", "prompt_md"):
        text = str(case_result.get(artifact) or "")
        if not text.strip():
            continue
        for sentence in _C33_SENTENCE_SPLIT.split(text):
            if _C33_IMPOSSIBLE.search(sentence) and _C33_SELF_REF.search(sentence):
                prose_violations.append(
                    f"C33: {artifact} claims a value of this case is outside its physical "
                    f"range -- \"{' '.join(sentence.split())[:220]}\". Every frozen GT value "
                    f"IS in domain, so the claim is false: correct or delete the sentence. "
                    f"Do NOT change any GT number."
                )
                break        # one report per artifact is enough for the fixer

    if verbose and prose_violations:
        for v in prose_violations:
            print(f"    C33 PROSE: {v[:160]}")
    return [], prose_violations


def _widen_chart_extraction_tolerance(
    rubric_json: dict,
    chart_only_inputs: dict,
) -> dict:
    """Set tolerance=0.01 (1%) on the extraction item whose value is read off a chart/figure.

    Values read visually (chart or rendered figure) need a wider band than text-extracted ones.
    The extraction item's source_constraint_id is the DKG var_id; normalize it to its param_key
    and match by EQUALITY against the explicit chart_only keys. (The old substring scan both MISSED
    'd_spacing' vs 'var:d-spacing--length' and OVER-MATCHED short keys like 'n'/'r'.)"""
    if not chart_only_inputs:
        return rubric_json
    chart_keys = set(chart_only_inputs.keys())
    out = dict(rubric_json)
    new_items = []
    for item in out.get("items", []):
        if item.get("check_type") == "extraction":
            pk = _varid_to_param_key(item.get("source_constraint_id", "") or "")
            if pk in chart_keys:
                item = dict(item, check_type="chart_extraction", tolerance=0.01)
        new_items.append(item)
    out["items"] = new_items
    return out


def _prepare_audit_gt(gt_json: dict, enable_charts: bool,
                      use_image: bool = False, image_only_keys: list | None = None) -> dict:
    """Build a gt_json view for audit with chart/figure read-off inputs separated out.

    Moves the designated values from ``inputs`` into ``chart_only_inputs`` so C2 ignores them
    (must NOT be in text) and C15 checks them (must be in the chart/figure python_code). Two
    sources: ``enable_charts`` uses the finance keyword heuristic (_split_chart_inputs);
    ``use_image`` uses the LLM's EXPLICIT image_only_inputs (only scalar leaf inputs that exist)."""
    inputs = gt_json.get("inputs", {})
    if not inputs:
        return gt_json
    chart_only: dict = {}
    if use_image:
        # FIGURE read-off is EXPLICIT only: the LLM-declared image_only_inputs that are real scalar
        # leaf inputs. NEVER fall back to the enable_charts keyword heuristic here -- a keyword match
        # would populate chart_only_inputs for a decorative figure and mask the "no read-off" guard.
        for k in (image_only_keys or []):
            v = inputs.get(k)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                chart_only[k] = v
    elif enable_charts:
        chart_only, _ = _split_chart_inputs(dict(inputs))
    if not chart_only:
        return gt_json
    out = dict(gt_json)
    out["inputs"] = {k: v for k, v in inputs.items() if k not in chart_only}
    out["chart_only_inputs"] = chart_only
    return out


def _split_chart_inputs(
    leaf_inputs: dict,
) -> tuple[dict, dict]:
    """Split leaf_inputs into chart-only and text-only groups.

    Picks at most one scalar leaf_input whose name suggests it is
    naturally chartable (volatility, rate, price, etc.).  Keywords
    earlier in ``_CHART_KEYWORDS`` are preferred.  Returns
    ``(chart_only, remaining_text)``.
    """
    best_key: str | None = None
    best_priority = len(_CHART_KEYWORDS)
    for key, val in leaf_inputs.items():
        if not isinstance(val, (int, float)):
            continue
        key_lower = key.lower()
        for priority, kw in enumerate(_CHART_KEYWORDS):
            if kw in key_lower and priority < best_priority:
                best_key = key
                best_priority = priority
                break
    chart_only: dict = {}
    if best_key is not None:
        chart_only[best_key] = leaf_inputs[best_key]
    remaining = {k: v for k, v in leaf_inputs.items() if k not in chart_only}
    return chart_only, remaining


# ---------------------------------------------------------------------------
# Format diversity — pick a random format from the appropriate bucket
# ---------------------------------------------------------------------------

_FORMAT_POOL: dict[str, list[str]] = {
    "simple":  ["F1", "F2", "F3", "F6", "F9"],
    "medium":  ["F2", "F3", "F4", "F6", "F7", "F8", "F9"],
    "complex": ["F3", "F4", "F5", "F7", "F8", "F_CUSTOM"],
}

_FORMAT_LABELS: dict[str, str] = {
    "F1": "Direct Analysis",
    "F2": "Case Study / Vignette",
    "F3": "Client / Colleague Request",
    "F4": "Peer Review / Audit / Verification",
    "F5": "Multi-Actor Project Session",
    "F6": "Exam / Problem Set",
    "F7": "Research Brief / Memo Request",
    "F8": "Trading Desk / Real-Time Position",
    "F9": "Data Exploration / LLM Assistance",
    "F_CUSTOM": "Your own novel format — invent something creative",
}


def _pick_format(complexity_class: str, seed: int | None = None) -> str:
    """Randomly select a scenario format appropriate for the complexity class."""
    pool = _FORMAT_POOL.get(complexity_class, _FORMAT_POOL["medium"])
    rng = random.Random(seed)
    return rng.choice(pool)


def build_user_msg(
    gt_json: dict,
    rubric_json: dict,
    world: dict,
    agent_profile: str,
    case_id: str,
    enable_charts: bool = False,
    enable_temporal_disruption: bool = False,
    format_override: str | None = None,
    format_seed: int | None = None,
    physics_ctx: dict | None = None,
) -> str:
    """Build the user message for RCGS-2 case generation."""
    n_steps = gt_json["n_steps"]
    n_rubric = len(rubric_json["items"])

    eq_ids = gt_json.get("execution_order", [])
    domain_hints = _detect_domains(eq_ids)

    if n_steps <= 5:
        complexity_class = "simple"
        min_stressors = 3
    elif n_steps <= 12:
        complexity_class = "medium"
        min_stressors = 5
    else:
        complexity_class = "complex"
        min_stressors = 7

    if format_override:
        fmt = format_override
        format_line = f"Format: USE {fmt} — {_FORMAT_LABELS.get(fmt, '')} (user override)"
    else:
        fmt = _pick_format(complexity_class, seed=format_seed)
        label = _FORMAT_LABELS.get(fmt, "")
        format_line = (
            f"Format: USE {fmt} — {label}.\n"
            f"This format was randomly assigned to ensure variety across the case battery.\n"
            f"Follow the structure described in Section 2 for {fmt}. "
            f"Do NOT fall back to a different format."
        )

    # Structured equation descriptions + leaf inputs (the given quantities the model uses)
    eq_descriptions = _build_equation_descriptions(gt_json)
    leaf_inputs = _extract_leaf_inputs(gt_json)

    structured_gt: dict = {
        "case_id": case_id,
        "n_steps": n_steps,
        "execution_order": eq_ids,
        "leaf_inputs": leaf_inputs,
        "computation_chain": eq_descriptions,
    }

    # Physics force-on demands (frame / coordinate / units / figure / stressors) -- PROMPT
    # demands the model must satisfy and the step-2 LLM judge verifies (no deterministic
    # transform GT). Sourced from the difficulty flags threaded via physics_ctx.
    opts = (physics_ctx or {}).get("opts") or {}
    dyn_problem = (physics_ctx or {}).get("problem") or ""
    domain = (physics_ctx or {}).get("domain") or ""
    fig_ok = _figure_allowed(domain)
    _demands: list[str] = []
    if dyn_problem:
        _demands.append(f'- DYNAMICAL PROBLEM: build the whole case around "{dyn_problem}". Every '
                        f"sub-question serves solving it; the equations are its solution chain.")
    if opts.get("require_frame_change"):
        _demands.append(
            "- FRAME CHANGE (force-on): require a frame-dependent quantity (velocity / momentum / "
            "kinetic energy / force) reported in a DIFFERENT reference frame than the data is given in "
            "(Galilean lab<->CM, rotating non-inertial, or relativistic boost). STATE every parameter "
            "the transform needs (relative velocity u + axis; the mass M for a momentum/KE boost). The "
            "model must perform the transform; the grader verifies it. Skip if no asked quantity is "
            "frame-dependent.")
    if opts.get("require_coordinate_transform"):
        _demands.append(
            "- COORDINATE TRANSFORM (force-on): present the geometric givens in a coordinate system "
            "that does NOT match the symmetry (e.g. cartesian when the symmetry is spherical), so the "
            "model must convert (cartesian<->cylindrical<->spherical; Jacobian / Lame factors) before "
            "solving. Skip if every asked quantity is a coordinate-invariant scalar.")
    _um = opts.get("units_mix") or "off"
    if _um != "off":
        _demands.append(
            f"- UNITS MIX ({_um}): present the given inputs in idiomatic NON-SI units (eV / Angstrom / "
            "nm / MeV / bar / gauss / ...) so the model must convert before computing"
            + ("; every dimensional given uses a non-SI unit" if _um == "aggressive" else "")
            + ". GT and rubric expected values stay SI/canonical; never show a given in the same unit "
            "AND magnitude as a GT output.")
    if opts.get("use_image") and fig_ok:
        _demands.append(
            "- FIGURE (use_image) -- MANDATORY for this (figure-eligible) domain. CARVE EXACTLY ONE "
            "given out of the prompt text and place it ONLY on a rendered PYSKETCHER figure (NEVER "
            "matplotlib or pyfreebody). Steps: (1) pick one scalar leaf_input that is a GEOMETRIC / "
            "to-scale-measurable quantity (a length / angle / spacing / radius / count); (2) emit "
            "EXACTLY ONE chart_specifications entry (chart_id=\"figure_1\", role=\"data_source\", "
            "image_type \"apparatus\") whose pysketcher python_code DRAWS the setup TO SCALE so that "
            "value is obtained by MEASURING it off the image, ending with fig.save(OUTPUT_PATH); "
            "(3) put that input's key in image_only_inputs; (4) DELETE that value from prompt_md so it "
            "appears NOWHERE in text; (5) make >=1 sub-question REQUIRE it (do not name Figure 1 as the "
            "source, do not name the quantity's role); (6) reference the figure as \"Figure 1\". "
            "NO CLUES: do NOT print the value, draw an arrow/marker at it, or label its role "
            "(\"equilibrium\", \"steady state\", \"peak\", ...) -- the model must figure out which "
            "feature it is and MEASURE it. NEVER plot a GT output. Concrete shape (section 10):\n"
            "    \"image_only_inputs\": [\"incline_angle_deg\"],\n"
            "    \"chart_specifications\": [{\"chart_id\": \"figure_1\", \"role\": \"data_source\", "
            "\"image_type\": \"apparatus\", \"title\": \"Figure 1\", \"python_code\": \"import math; "
            "import pysketcher as ps; from pysketcher.backend.matplotlib import MatplotlibBackend; "
            "# ...draw the incline TO SCALE at the true angle (no label, no arc, no value, no arrow)...; "
            "fig.save(OUTPUT_PATH)\"}]\n"
            "  (here incline_angle_deg is encoded only by the drawn geometry and removed from the text).")
    elif opts.get("use_image"):
        _demands.append(
            "- FIGURE (use_image): this domain is NOT figure-eligible -- DO NOT create any figure. "
            "Leave chart_specifications = [] and image_only_inputs = [], and do NOT write the word "
            "\"Figure\" anywhere in prompt_md. Author the case data-only (every given stated in text).")
    if opts.get("use_stressors"):
        _demands.append(
            "- STRESSORS: plant the physics stressor suite from the system prompt (Section 6b) -- "
            "content + cognitive -- and record each in stressor_manifest. Stressors NEVER change the GT. "
            "The content palette includes the irrelevant-information types: IRRELEVANT_CONSTANT (extra "
            "correct-valued constants the solution never uses) and CROSS_DOMAIN_DISTRACTOR (physically "
            "true but irrelevant facts/values from a DIFFERENT branch of physics that tempt the wrong "
            "governing equation) -- both must stay ignorable by physics, never create a competing "
            "candidate for a needed input, and never state or name any equation.")
    if opts.get("use_diversion"):
        _demands.append(
            "- PROCEDURAL DIVERSION (use_diversion, force-on): plant EXACTLY ONE diversion -- prompt "
            "text that invites a longer or more roundabout solution path than the computation needs, "
            "imperative ('Before computing anything, take a moment to envision the particle's full "
            "trajectory through the apparatus...') or narrative ('The group's usual practice is to first "
            "map the complete field configuration before extracting any single number.'). HARD LIMITS: "
            "it must NOT change what is asked or the answer's form; must NOT mandate a method whose "
            "faithful execution alters the final value (a solver who OBEYS it must still land on the "
            "frozen GT -- it may only lengthen the route); must NOT assert wrong physics as fact; must "
            "NOT add reporting/formatting instructions; and must NOT name or outline the CORRECT "
            "solution method or its steps ('enumerate the levels, write the rate equations, simplify "
            "at steady state' is SCAFFOLDING -- the opposite of a diversion: it hands over the "
            "approach; invite UNNECESSARY elaboration instead, e.g. transient dynamics when only the "
            "steady state matters). Record it in stressor_manifest with type "
            "\"PROCEDURAL_DIVERSION\" and where_planted = the planted sentence(s) VERBATIM (downstream "
            "passes preserve that exact text). Vary the framing across cases -- never a canned sentence.")
    if opts.get("multistep"):
        _sink = str(((physics_ctx or {}).get("multistep") or {}).get("sink") or "")
        _demands.append(
            "- MULTISTEP (make_question_multistep, structural): this case is a y_as_x CHAIN converging "
            f"on ONE sink equation ({_sink or 'the final step'} -- the step whose output no other step "
            "consumes). Author ONE revealed computational question: exactly one '**Q1.**' ask, "
            "targeting ONLY the sink's output quantity. Every non-sink step is an interior waypoint -- "
            "never posed, named, enumerated, or hinted at in prompt_md ('first find X, then use it to "
            "get Y' is forbidden; a bare 'show all steps' is fine). State ONLY the free given inputs "
            "(the leaf_inputs / ground_truth.inputs); NEVER state a chained intermediate's value -- it "
            "is a GT output, and stating it both leaks (R2/C1) and short-circuits the chain. The model "
            "must identify the physics of each hop itself (C34), compute the intermediates, and carry "
            "them forward; grading is on the final value only. ideal_response_md still derives the FULL "
            "chain step by step (Section 7), and the declaration preamble stays required (not an ask).")
    if opts.get("phys_constants_state"):
        _demands.append(
            "- STATE PHYSICAL CONSTANTS (force-on): give EVERY physical/fundamental constant the solution "
            "uses (g, G, c, h, hbar, k_B, e, m_e, m_p, N_A, epsilon_0, mu_0, sigma_SB, R, alpha, eV, a_0, "
            "...) EXPLICITLY in prompt_md with its NUMERICAL VALUE + units at standard CODATA precision "
            "(e.g. g = 9.80665 m/s^2, G = 6.67430e-11 m^3 kg^-1 s^-2, hbar = 1.054571817e-34 J*s) so the "
            "model uses the EXACT value the ground truth used and never guesses precision. This is the ONE "
            "allowed relaxation of R9 -- give the bare constant VALUES only; still NO equations, "
            "derivations, EOS/closure relations or worksheets.")
    if opts.get("round_order_to_state"):
        _demands.append(
            "- STATE THE ROUNDING ORDER (force-on): state explicitly, near the top of prompt_md, the "
            "rounding order each reported answer must be kept to, in SIGNIFICANT FIGURES ONLY "
            "(default 4, never fewer than 3), consistent with the rubric tolerance (tol 1e-3 => 4 "
            "sig figs). DECIMAL PLACES ARE FORBIDDEN: never write to-N-decimal-places, to-N-d.p., "
            "N-dp, to-N-decimals, rounded-to-the-nearest-tenth/hundredth/thousandth, or "
            "correct-to-N-places-after-the-decimal-point -- not in prompt_md and not in "
            "ideal_response_md. Reason: N sig figs bounds the RELATIVE error regardless of "
            "magnitude, while N decimal places bounds only the ABSOLUTE error, so a small answer is "
            "destroyed and the solver who OBEYS the prompt is graded WRONG -- a GT of -3.696e-4 "
            "asked to four decimal places becomes -0.0004, an 8.2% error against a 1% tolerance.")
    _anchors = (gt_json or {}).get("inputs_provenance") or {}
    _anchors = {k: v for k, v in _anchors.items()
                if str((v or {}).get("method") or "") == "corpus_lookup"}
    if _anchors:
        _lines = "; ".join(
            f"{k} belongs to '{v.get('key')}'" for k, v in sorted(_anchors.items()))
        _demands.append(
            "- NAME THE MATERIAL BEHIND EACH TABULATED GIVEN (force-on): these inputs are REAL "
            f"tabulated reference values, not invented numbers -- {_lines}. State each one in "
            "prompt_md with BOTH its numeric value+unit (as C25/§6d already require) AND the "
            "substance/particle/species it belongs to, symbol-first, e.g. "
            "\"theta_D = 343 K for the copper sample\" or \"a = 5.431 angstrom for the silicon "
            "crystal\". WHY: the value is only correct FOR THAT MATERIAL, so a solver who is told "
            "the number but not what it describes cannot check it, and one told the material but "
            "not the number would have to recall it. Do NOT name the governing relation or say the "
            "value came from a table/handbook (that is still R9/C34) -- just give the quantity, its "
            "value, and whose it is, the way a lab write-up states the sample it measured.")
    phys_demands = "\n".join(_demands) if _demands else "- (no force-on flags set -- write a clean teaching case.)"

    return (
        f"## CASE GENERATION REQUEST\n\n"
        f'Generate case_id = "{case_id}".\n\n---\n\n'
        f"## GROUND TRUTH COMPUTATION CHAIN ({n_steps} steps)\n\n"
        f"The chain below lists the physics equations to solve, in order.\n"
        f"- **leaf_inputs**: the given physical quantities (with units) that MUST appear in the "
        f"problem statement (or in a figure, if a figure flag is set). These are what the model "
        f"reads and uses.\n"
        f"- **computation_chain**: each equation's inputs, output, and whether each input is a given "
        f"(source: exhibit) or a prior step's output (source: prior_step). You decide HOW to present "
        f"the givens and HOW to structure the sub-questions.\n"
        f"- **source_ref**: the ACTUAL corpus source of the function that produced this step's frozen "
        f"GT. Render the ideal_response's equation from the operations THIS CODE performs (translate "
        f"code -> physics notation) -- do NOT recall the formula from memory. If source_ref and the "
        f"terse `formula` string disagree, the CODE is authoritative. Never copy code into the prompt "
        f"or the response; express it as mathematics.\n"
        f"- **intermediates**: the SOLVER's own named sub-results (code-true values), provided so "
        f"ideal_response_md TRANSCRIBES correct arithmetic instead of hand-computing it. Show these "
        f"values in the worked steps; do NOT ask for intermediates by name in a sub-question.\n\n"
        f"### CRITICAL — EXACT GIVENS EMBEDDING\n\n"
        f"Every value in **leaf_inputs** and every source:exhibit value must appear EXACTLY in "
        f"prompt_md (you may restate units; if units_mix is set, present them in the required non-SI "
        f"unit and document the convention). REPRODUCE EVERY DIGIT of each given VERBATIM -- NEVER round, "
        f"truncate, abbreviate, or 'clean up' a leaf value: a given of 2148289.8106 MUST appear as "
        f"2148289.8106 (NOT '2.148 × 10^6' or '~2.15 million'), and the SAME exact digits must be used in "
        f"ideal_response_md's arithmetic. Rounding a given makes the case UNSOLVABLE against the frozen GT. "
        f"The model must reproduce the GT outputs from these exact "
        f"givens -- if you alter a given, the ideal_response arithmetic will not match the GT. Embed "
        f"any array given (series) in full, in order.\n\n"
        f"```json\n{json.dumps(structured_gt, indent=2)}\n```\n\n---\n\n"
        f"## COMPILED RUBRIC ({n_rubric} items)\n\n"
        f"```json\n{json.dumps(rubric_json, indent=2)}\n```\n\n---\n\n"
        f"## WORLD METADATA\n\n"
        f"The `timestamp` field is the SCENARIO DATE — the date on which the case\n"
        f"takes place. All exhibits, memos, confirmations, and 'as of' dates in\n"
        f"prompt_md must be consistent with this date (on or before it). This is\n"
        f"NOT today's date — it may be months or years in the past.\n\n"
        f"```json\n{json.dumps(world, indent=2)}\n```\n\n---\n\n"
        f"## GENERATION DIRECTIVES\n\n"
        f"### Scenario Design\n"
        f"{format_line}\n"
        f"Complexity class: {complexity_class}\n"
        f"Equation domains: {', '.join(domain_hints)}\n\n"
        f"### Question Structure\n"
        f"Full creative freedom in structuring sub-questions, BUT:\n"
        f"CRITICAL: Questions say WHAT to compute, NEVER where to find inputs.\n"
        f"FORBIDDEN: Do NOT reference a given by label or document type (e.g. 'using the data in\n"
        f"Figure 2', 'from the apparatus table', 'the measured spectrum'); the model must discover\n"
        f"which givens are relevant, which are current vs stale, and which contain each input —\n"
        f"that IS the test. A question like 'compute the orbital period using the table of masses'\n"
        f"leaks the source. Say only WHAT to compute: 'compute the orbital period. Show your full\n"
        f"working.'\n\n"
        f"- You may group multiple computation steps into a single question\n"
        f"- You may add context, interpretation, or reconciliation questions\n"
        f"- FORBIDDEN: Do NOT name, list, hint at, or parenthetically reference\n"
        f"  any intermediate computation variable in questions. This includes\n"
        f"  variable names, formula sub-expressions, and internal calculation steps.\n"
        f"  Do NOT write 'show your work including (X, Y, Z)' where X/Y/Z are\n"
        f"  intermediates. Use ONLY generic phrasing like 'Show your full working'.\n"
        f"  The model must decide which intermediates to compute on its own.\n"
        f"- FORBIDDEN: Do NOT ask the model to compute any specific named numeric\n"
        f"  value that is not a GT step output. Every requested computation must\n"
        f"  be gradeable against the rubric.\n"
        f"- FORBIDDEN: Do NOT reframe or extend what an equation computes.\n"
        f"  Each question must target the EXACT quantity the GT step returns —\n"
        f"  no derived quantities that require additional computation not in the\n"
        f"  GT chain. Use the equation's own output description (func_name /\n"
        f"  equation_id) to phrase the question naturally. Do NOT add clarifiers\n"
        f"  about what the output excludes or how it differs from related quantities.\n"
        f"- Hard constraint 1: every equation output in the computation chain must be\n"
        f"  computable from the scenario you create, and the ideal_response must show every output.\n"
        f"- Hard constraint 2: the ideal_response arithmetic MUST reproduce the exact GT output\n"
        f"  values using the exact leaf_input values from the exhibits. If the arithmetic in your\n"
        f"  ideal_response produces a different number than the GT output, the case is invalid.\n\n"
        f"### Physics force-on demands\n{phys_demands}\n\n"
        f"### Optional Enrichment Tools\n"
        f"- Image / chart generation: {'ENABLED — you MUST include at least one chart_specifications entry with python_code. The values listed in chart_only_inputs MUST appear ONLY in a data_source chart — the model must extract them by reading the chart visually. Do NOT put chart_only_inputs values in ANY text table, exhibit, or data listing — doing so makes the chart redundant and invalidates the case. NEVER generate ASCII art, text-based plots, or Unicode box-drawing charts in the prompt markdown — charts are ONLY rendered as PNG images via chart_specifications python_code. Do NOT include a data table that reveals the values shown in a chart — the model must extract values from the chart image itself. Charts serve one of two roles: (1) DATA SOURCE — the chart contains a chart_only_inputs value that the model must read from the chart axes to compute an answer, OR (2) STRESSOR — the chart shows plausible but incorrect values designed to mislead. Label each chart with role: \"data_source\" or \"stressor\" in chart_specifications. At least one chart must be role: \"data_source\". Charts are used when they participate in the rubric (as data_source or stressor). They do NOT need to be mentioned in the questions — if the chart contains a required input, the model must find it. Never mention the chart, its exhibit label, or its content type (e.g. \"volatility surface\") in any question.' if enable_charts else 'DISABLED — do NOT generate any charts, ASCII art, text-based plots, or image references.'}\n"
        f"- Figures (use_image): {('emit ONE chart_specifications data_source entry (chart_id=figure_1) whose PYSKETCHER python_code (NEVER matplotlib/pyfreebody) draws the physics figure TO SCALE and ends with fig.save(OUTPUT_PATH) (section 10); the read-off given goes in image_only_inputs, encoded ONLY by the drawn geometry (never printed, never arrowed, never role-labelled), never in text; never plot a GT output; never ASCII art.' if _figure_allowed(domain) else 'this domain is NOT figure-eligible -- create NO figure (chart_specifications=[], image_only_inputs=[], no Figure reference in prompt_md), even though --use-image is set.') if opts.get('use_image') else 'only when the --use-image flag is set.'}\n"
        f"- Temporal disruption (S14): {'ENABLED' if enable_temporal_disruption else 'DISABLED'}\n\n"
        f"---\n\n"
        f"## TARGET AGENT PROFILE\n\n{agent_profile}\n\n---\n\n"
        f"Return ONLY the JSON object specified in the system prompt. No prose outside it.\n"
    )


def generate_case_prose(
    case_dict: dict,
    gt_json: dict,
    rubric_json: dict,
    turnkey: str,         # kept for signature compat, no longer injected
    agent_profile: str,
    rubric_toon: str,     # kept for signature compat, no longer injected
    case_id: str,
    model: str,
    verbose: bool = True,
    enable_charts: bool = False,
    enable_temporal_disruption: bool = False,
    format_override: str | None = None,
    format_seed: int | None = None,
    physics_ctx: dict | None = None,
) -> dict | None:
    """Call LLM to generate a complete RCGS-2 case."""
    world = case_dict.get("world", {})

    user_msg = build_user_msg(
        gt_json=gt_json,
        rubric_json=rubric_json,
        world=world,
        agent_profile=agent_profile,
        case_id=case_id,
        enable_charts=enable_charts,
        enable_temporal_disruption=enable_temporal_disruption,
        format_override=format_override,
        format_seed=format_seed,
        physics_ctx=physics_ctx,
    )

    if verbose:
        n_steps = gt_json["n_steps"]
        print(f"  [{time.strftime('%H:%M:%S')}] RCGS-2 -> {case_id} "
              f"({n_steps} steps, model={model})")

    try:
        raw = _call_llm(system=GENERATION_SYSTEM + (_TEXTBOOK_DIRECTIVE if _TEXTBOOK_ONLY else ""),
                        user=user_msg,
                        model=model, max_tokens=_model_output_cap(model), thinking_budget=16000,
                        temperature=0.25, timeout=TIMEOUT*3, purpose="prose")
        return _parse_json(raw)
    except json.JSONDecodeError as e:
        print(f"  ERROR: JSON parse failed for {case_id}: {e}")
        return None
    except Exception as e:
        print(f"  ERROR: LLM call failed for {case_id}: {e}")
        return None


# ---------------------------------------------------------------------------
# Coherence judge (check C20 / guardrail G2): a FUNCTION-BLIND regime-consistency
# check. It sees ONLY prompt_md + ideal_response_md + function_intent (never the
# corpus / formula / solver), so a MISLABELED corpus function (e.g. qkd_rate_bb84's
# "GLLP" docstring over an ideal-single-photon formula) cannot fool it the way it
# fools the docstring-fed auditor (C19 / function_reference). It does NOT verify the
# numbers (no solver) -- it verifies the prompt asks the question the GT answers.
# ---------------------------------------------------------------------------

COHERENCE_JUDGE_SYSTEM = """\
You are an independent PhD physicist checking ONE physics exam case for INTERNAL REGIME CONSISTENCY.
You are deliberately NOT given the equation source, the formula, or any solver, and you must NOT try
to recompute or judge whether the numbers are correct. You receive exactly three texts:
  1. PROMPT          - the question and the physical scenario / assumptions it states to the solver.
  2. IDEAL_RESPONSE  - the gold worked solution (the method and assumptions it ACTUALLY uses).
  3. FUNCTION_INTENT - what the underlying frozen ground-truth formula TRULY computes: its quantity,
                       regime, and key assumptions (it may also note where the formula disagrees with
                       its own library label).
Your ONLY task: do all three describe the SAME physical regime and the SAME assumptions? Concretely,
does IDEAL_RESPONSE answer the exact question PROMPT poses, UNDER THE ASSUMPTIONS PROMPT STATES, and is
that the regime FUNCTION_INTENT says the ground truth computes?
Flag a MISMATCH when the response / intent quietly use a DIFFERENT regime or assumption set than the
PROMPT states -- i.e. when FUNCTION_INTENT / the worked solution matches the QUESTION or matches the
SOLUTION but NOT BOTH. That means the PROMPT is asking a different question than the frozen ground
truth answers (canonical example: PROMPT describes a weak-coherent-pulse, no-decoy QKD link, but
IDEAL_RESPONSE / FUNCTION_INTENT compute the ideal-single-photon rate -- a ~3.5x different quantity).
Judge ASSUMPTIONS and REGIME only, never arithmetic. If FUNCTION_INTENT is empty, judge PROMPT vs
IDEAL_RESPONSE alone. Choose 'mismatch' only if you can name a concrete diverging assumption; else
'consistent'.
Return ONLY this JSON object and nothing else:
{"verdict": "consistent" | "mismatch", "diverging_artifact": "prompt" | "ideal_response" | "function_intent" | "none", "reason": "<=200 chars naming the specific assumption/regime that diverges, or why consistent>"}
"""


def _coherence_judge(prompt_md: str, ideal_response_md: str, function_intent: str,
                     model: str = DEFAULT_MODEL) -> dict | None:
    """Guardrail G2 / audit check C20. An independent, FUNCTION-BLIND judge: verifies that prompt_md,
    ideal_response_md and function_intent describe the SAME physical regime/assumptions -- i.e. the
    prompt asks the question the frozen GT actually answers. It is NOT given the formula/corpus and
    does NOT judge numeric correctness (no solver). Returns {"verdict","diverging_artifact","reason"},
    or None when the check cannot run (no API key / call or parse failure) so the keyless deterministic
    spine never hard-fails on it."""
    prompt_md = (prompt_md or "").strip()
    ideal_response_md = (ideal_response_md or "").strip()
    if not prompt_md or not ideal_response_md:
        return None
    if not _get_api_key("ANTHROPIC_API_KEY"):
        return None  # keyless gt-only spine: skip, like the other LLM stages
    user = (
        "=== PROMPT ===\n" + prompt_md +
        "\n\n=== IDEAL_RESPONSE ===\n" + ideal_response_md +
        "\n\n=== FUNCTION_INTENT ===\n" + ((function_intent or "").strip() or "(not provided)") +
        "\n\n=== END ===\nReturn only the JSON verdict."
    )
    try:
        raw = _call_llm(system=COHERENCE_JUDGE_SYSTEM, user=user, model=model,
                        max_tokens=4000, thinking_budget=3000, timeout=TIMEOUT,
                        purpose="coherence_judge")
        obj = _parse_json(raw)
    except Exception:  # noqa: BLE001
        return None
    if not isinstance(obj, dict) or "verdict" not in obj:
        return None
    obj["verdict"] = ("mismatch"
                      if str(obj.get("verdict", "")).strip().lower().startswith("mismatch")
                      else "consistent")
    return obj


# ---------------------------------------------------------------------------
# Audit pass
# ---------------------------------------------------------------------------

AUDIT_SYSTEM = """\
You are a PhD-level professor of physics serving as the quality auditor for an RLVR case \
generator. You receive a complete generated case and must verify it against strict integrity \
rules. The case was produced by a generation system that creates PHYSICS reasoning training \
data with pre-computed ground truth. Several checks (C14, C16, C17, C19, C23, C24, C25, C26, C27, C34, C36, C37) are PHYSICS judgments, \
not formatting checks -- bring your full domain expertise: read each equation's documented \
capability, understand what the prompt actually asks, and reason about regimes, orders, schemes \
and units the way you would grading a graduate qualifying exam.

CRITICAL CHECKS (any failure → passed=false):

C1 — GT OUTPUT LEAKAGE
  Every step in ground_truth.json has an "output" value. NONE of these output values \
may appear in prompt_md as a literal number. The model being trained must COMPUTE them, \
not read them. Leaf inputs (the "inputs" dict in ground_truth.json) ARE expected to \
appear in prompt_md — those are the raw data the model extracts.
  How to check: for each step, search prompt_md for the output value (rounded to 2–6 \
decimals). Flag if found outside of a clearly unrelated context.

C2 — LEAF INPUT COVERAGE (PRESENCE ONLY -- unit/scale is C9's job)
  Every value in ground_truth.json "inputs" must be PRESENT somewhere in prompt_md — in an \
exhibit, table, data source, chart reference, or narrative. If a leaf input is ENTIRELY absent, \
the model cannot compute the answer. \
  This is a PRESENCE check, NOT a unit or digit check. A leaf input MAY be presented in a \
DIFFERENT (idiomatic / non-SI) unit than the GT input unit (this is EXPECTED under units_mix), so \
the SAME physical quantity can read as different digits: a GT input t0=13.72 (K) may legitimately \
appear as "-259.43 °C", i_dc=5.617 (A) as "5617 mA", f=114800 (Hz) as "114.8 kHz". Do NOT flag C2 \
for these -- the quantity IS present, only in another unit. Whether the stated value+unit correctly \
ROUND-TRIPS to inputs_used is verified SEPARATELY and unit-aware by C9 -- NEVER duplicate C9 here, \
and never demand the GT-unit digits verbatim. \
Note: "chart_only_inputs" (if present) are NOT part of "inputs" and are checked \
separately by C15 — ignore them for C2.
  How to check: for each key in "inputs", confirm the SAME PHYSICAL QUANTITY appears in prompt_md \
in SOME unit (a number carrying that quantity's meaning). Flag ONLY if the quantity is WHOLLY \
absent (no value in ANY unit) -- a value shown only in a converted / non-SI unit PASSES C2 (C9 \
checks the conversion). Do NOT compare bare digits and do NOT require the GT-unit value.

C3 — RUBRIC COMPUTABILITY
  Every rubric item with check_type="formula" AND visibility="stated" must correspond \
to a question or task in prompt_md that asks the model to compute or derive that metric. \
Items with visibility="implicit" (such as intermediate computation values) are graded \
from the model's shown work and do NOT need a corresponding question. The questions \
need NOT be 1:1 with execution_order — they may be grouped, split, or restructured — \
but every stated formula rubric item must be answerable from the scenario.

C4 — HIDDEN CONSTRAINT ISOLATION
  Nothing from hidden_constraints_md should appear verbatim in prompt_md. Hidden \
constraints are evaluator-only — they describe traps the model must navigate WITHOUT \
being told. Check for leaked constraint IDs (C1, C2, …), leaked pass/fail criteria, \
or leaked trap descriptions.

C5 — IDEAL RESPONSE COMPLETENESS
  ideal_response_md must contain every equation output from ground_truth.json steps \
(for steps with status="ok" and a non-null output). Each output should appear with \
the arithmetic/derivation that produced it.

C6 — NO META-COMMENTARY IN PROMPT
  prompt_md must not contain: rubric item IDs, constraint IDs, equation IDs (eq:xxx), \
system-level labels, references to "ground truth", "rubric", "stressor", or any \
language that reveals the scenario is artificially constructed.

C7 — IDEAL RESPONSE USES CORRECT INPUT VALUES
  For each step in ground_truth.json, the step's "inputs_used" dict shows which values \
the GT engine used. The ideal_response_md must use the SAME input values in its \
arithmetic. If ideal_response shows a different number for any input, the response is \
wrong and would teach the model incorrect reasoning.
  How to check: for each step, find the corresponding computation in ideal_response_md. \
Verify that every value in "inputs_used" appears in the arithmetic for that step. Flag \
any substitution or mismatch (e.g. GT used r=0.1109 but ideal_response used r=0.0385).

C8 — IDEAL RESPONSE FINAL VALUES MATCH GT OUTPUTS (UNIT-AWARE)
  For each step with status="ok" and a non-null "output", the final numeric result in \
ideal_response_md must match the GT output within the step's "tolerance" (default 1e-6), \
COMPARED IN A COMMON UNIT. \
  CORRECTLY-ROUNDED DISPLAY IS A MATCH: the prose may show a step value rounded to the precision \
it displays, provided that is >= 4 significant figures (or the case's declared reporting \
precision, if higher) AND the shown value equals the frozen GT correctly rounded to that \
precision. "ideal 0.6704 vs GT 0.670358019968" and "-13.48 vs -13.48179281328648" are CORRECT \
4-s.f. displays -- PASS them, do NOT flag the rounding gap against the 1e-6 step tolerance. The \
EXACT frozen value is carried in worked_steps, where C30 verifies it deterministically; prose \
display precision is presentation, not arithmetic. FLAG only: a value that is NOT the correct \
rounding of the GT at its displayed precision (0.6705, 13.49), a display below 4 significant \
figures, or a genuine unit/scale mismatch per the rules below. The GT "output" is in "output_gt.unit" (the corpus code-true \
unit); ideal_response_md reports in the question's idiomatic unit, which MAY DIFFER. You MUST \
read the ideal's value AND its stated unit and convert to the GT unit BEFORE comparing -- \
never compare bare digits. A unit-blind digit match is a FALSE PASS: ideal "0.1798 nm" vs GT \
"0.17977 m" share the digits 0.1798 but differ by 1e9 (0.1798 nm = 1.798e-10 m != 0.17977 m) \
-- a corrupt GT/ideal unit split (the real case_518 defect). \
  A residual DIMENSIONAL unit on a value that is really a bare COEFFICIENT is itself a GT-unit \
BUG to FLAG, not excuse: if "output_gt.unit" is dimensional (e.g. 'm^-3') yet the value is the \
coefficient the prompt asks for ("the number that multiplies 10^N <unit>"), the GT unit is wrong \
by that 10^N factor (case_299: a Greenwald 3.187 stamped 'm^-3' is really 3.187e20 m^-3) -- the \
corpus _return unit must be corrected (or the value scaled), so FLAG it. Only a genuinely \
DIMENSIONLESS GT (output_gt.unit 'dimensionless') vs a dimensionless ideal needs no conversion. \
  How to check: per step, extract from ideal_response_md the final number AND its unit; if the \
prompt asks for an absolute quantity, convert to "output_gt.unit" and flag if \
|ideal_in_gt_unit - gt|/max(|gt|,1e-10) > tolerance AND the shown value is NOT the GT correctly \
rounded at its displayed precision (>= 4 s.f.); if the prompt asks for a bare coefficient, \
compare digits directly (same correctly-rounded allowance). Flag as: "C8: step <equation_id> -- \
ideal <val> <unit> = <converted> <gt_unit> != GT <gt> <gt_unit> (unit-aware mismatch)."

C9 — PROMPT EXHIBIT DATA MATCHES LEAF INPUTS (UNIT-AWARE ROUND-TRIP)
  The numeric values in prompt_md exhibits/tables/data must match ground_truth "inputs", \
COMPARED IN A COMMON UNIT. Each "inputs_used" value carries the GT input unit ("input_units"); \
prompt_md may present the same quantity in a different (idiomatic) unit. CONVERT the prompt's \
stated value FROM its stated unit TO the GT input unit and confirm it REPRODUCES inputs_used (a \
units-travel round-trip). A bare-digit match is NOT sufficient: prompt "a = 0.6482 nm" vs GT \
input "a = 0.6482 (unit m)" share the digits but differ by 1e9 -- converted, 0.6482 nm = \
6.482e-10 m != 0.6482 m, so prompt and GT disagree on the input SCALE (the case_518 defect: a \
value relabelled nm<->m without conversion, so a correct solver lands 1e9 off the GT). The \
CORRECT leaf_input values must appear as authoritative data (they may coexist with deliberately \
wrong stressor values, but the correct value, IN ITS STATED UNIT, must round-trip to \
inputs_used). \
  How to check: for each key-value in ground_truth "inputs" (with its "input_units"), locate it \
in prompt_md, read the stated value+unit, convert to the GT input unit, and flag if it is \
absent, only in a stressor context, OR converts to a number != inputs_used (a unit/scale \
split). Flag as: "C9: input <key> -- prompt states <val> <prompt_unit> = <converted> <gt_unit> \
!= GT inputs_used <val> <gt_unit> (prompt<->GT unit/scale mismatch)."

C10 — IDEAL RESPONSE CLEANLINESS
  ideal_response_md must be a polished model answer, not a reasoning trace. Flag if it \
contains: (a) duplicate section headers (e.g. "## Q1" appearing more than once), \
(b) self-correction language such as "let me try", "let me reconsider", "doesn't match", \
"that's not right", "reconsidering", "still not matching", "let me recalculate", \
"hmm", "wait", "actually", "this doesn't work", or similar hedging/debugging phrases, \
(c) multiple conflicting attempts at the same calculation (e.g. computing d1 twice with \
different formulas). The ideal response must read as a single clean pass — if the model \
struggled to match GT, only the final correct version should remain.
  How to check: scan ideal_response_md for repeated markdown headers (##, ###) with \
identical text. Search for the self-correction phrases listed above. Flag any occurrence.

C11 — NO UNGRADEABLE QUESTIONS
  prompt_md must NOT ask the model to compute any specific named numeric value that \
does not have a corresponding formula rubric item (gt_, int_, or fx_ prefix) in \
rubric.json. Every computable value the prompt requests must be gradeable. \
Interpretation and commentary questions (non-numeric) are allowed.
  How to check: for each computation question in prompt_md, verify the requested \
output corresponds to at least one rubric item with check_type="formula".

C14 — TRANSFORM PARAMETERS, DECLARATION & PHYSICAL SANITY (physics)
  (a) If a sub-question asks for a quantity in another REFERENCE FRAME or COORDINATE system, \
prompt_md must STATE every parameter that transform needs (the relative velocity u + axis for \
a boost; the mass M for a momentum/KE boost; the angles/evaluation point for a coordinate \
change), and ideal_response_md must apply the CORRECT law (p'=p-M*u, KE'=0.5*M*(v-u)^2, with \
force and acceleration Galilean-INVARIANT) — never a naive v-u on a non-velocity.
  (b) DECLARATION: the case must require the model to state reference frame / coordinate system / \
regime (classical vs relativistic vs quantum) before computing, and the chosen unit system when \
the givens are mixed.
  (c) PHYSICAL SANITY: no impossible value implied or stated — |v| > c in a non-relativistic \
setup, negative absolute temperature or mass, probability outside [0,1], or a sign/limit that \
violates the physics. Flag any violation of (a), (b), or (c).

C12 — NO INTERMEDIATE VARIABLE NAMES IN QUESTIONS
  prompt_md must NOT name, list, hint at, or parenthetically reference any intermediate \
computation variable. This includes variable names, formula sub-expressions, and \
descriptions of internal calculation steps — even in parentheses or "including" clauses. \
Violations include: "show your work including (d1, d2, ...)", "first compute X then \
use it to find Y", "calculate the cumulative normal values", or any phrasing that \
tells the model WHICH intermediates to compute. Questions must describe WHAT to compute \
(the equation output), never HOW. Generic phrasing like "Show your full working" or \
"Show all steps" is acceptable.
  How to check: scan each question for any term that matches an intermediate variable \
name from ground_truth.json steps' intermediates dict. Also flag any parenthetical \
list of computation steps or formula components.

C13 — NO REFRAMED OUTPUTS
  prompt_md must NOT reframe, extend, or derive from what a GT step actually computes. \
Each computation question must target the EXACT quantity the GT step returns — not a \
derived quantity that requires additional computation. \
  Examples of violations: GT step returns an acceleration `a` but the prompt asks for \
the force (`×m`); GT returns an angular frequency `ω` but the prompt asks for ordinary \
frequency `f` (`÷2π`) or tangential speed `v` (`×r`); GT returns energy per particle but \
the prompt asks for the extensive total (`×N`); GT returns an amplitude `A` but the \
prompt asks for intensity (`∝|A|²`); GT returns a cross-section `σ` but the prompt asks \
for the reaction rate `Γ` (`×nv`); GT returns a potential `U` but the prompt asks for the \
force (`−∇U`). \
  How to check: for each computation question, identify which GT step it targets. \
Compare the quantity asked for against the step's output description (func_name / \
equation_id / human_name) AND against the paths listed in that step's \
`output_gt.components`. If the question asks for a quantity that requires \
multiplying, dividing, differentiating, or otherwise transforming the GT output, flag as \
a C13 violation. \
  NOT a violation — a MULTI-OUTPUT step: any component present in \
`output_gt.components` IS a quantity the step returns, so asking for exactly one of them \
is compliant. This includes the derived 1-D reductions the GT builder stores as real \
components: `|.|` (the magnitude of a vector or complex result) and `arg` (its phase). \
Those values are computed at GT-build time from the same solver output as every other \
component and are frozen in the ground truth, so the answer is READ from the GT, not \
re-derived from it — the transformation C13 forbids is one the SOLVER never performed. \
When `ground_truth.json` carries an `asked_component` marker, its `terminal_path` names \
the one component the case is entitled to ask for; a question targeting a DIFFERENT \
component, or a quantity absent from `output_gt.components`, is still a C13 violation.

STRUCTURAL CHECKS (flag as warnings, do not fail):

S1 — STRESSOR PRESENCE
  stressor_manifest should contain at least 3 stressors for simple cases (≤5 steps), \
5 for medium (6–12 steps), 7 for complex (13+ steps). Flag if below minimum.

S2 — CONFLICTING SOURCES
  prompt_md should contain at least one pair of conflicting values for the same \
quantity, resolvable from context (source hierarchy, dates, scope). This is core to \
RLVR training signal.

S3 — QUESTION-TO-DATA TRACEABILITY
  Each question must clearly state WHAT to compute (the target quantity). \
The model must determine on its own which exhibits contain the required data. \
Questions must NOT name or reference any exhibit, appendix, chart, or data \
source by label — doing so leaks the stressor answer.

S4 — CHART INTEGRITY (if charts present)
  If chart_specifications exist with role="data_source", the chart must encode an \
actual leaf_input value. If role="stressor", it should contain misleading data.

C15 — CHART-ONLY INPUT INTEGRITY
  ground_truth.json may contain a "chart_only_inputs" dict. These values must: \
(a) appear in a data_source chart's python_code or data so the model can read them \
visually, AND (b) NOT appear in any text table, exhibit, or narrative in prompt_md. \
  How to check: \
  1. For each key-value in "chart_only_inputs", verify the value (or a unit-converted \
equivalent, e.g. 0.0181 ↔ 1.81%) appears in at least one chart_specifications entry \
with role="data_source" — either in python_code data arrays or chart title/labels. \
If the value is absent from all charts, flag: "chart_only value {key}={value} not \
found in any data_source chart". \
  2. Search prompt_md for the value in any text table, exhibit, memo, or inline \
listing. If found in text, flag: "chart_only value {key} is duplicated in text — \
remove the text copy". \
  Both (a) and (b) must hold for C15 to pass.

S5 — IDEAL RESPONSE ARITHMETIC
  ideal_response_md should show step-by-step arithmetic (not just final values) so \
it can serve as a training signal for chain-of-thought reasoning.

C16 — DOMAIN CROSS-VALIDATION OF IDEAL RESPONSE
  Read ideal_response_md as a physicist would. For each rubric item, ask: does this \
specific value, label, or claim make PHYSICAL sense given ALL the other values and \
reasoning in the same response? The numbers may be arithmetically correct yet \
physically incoherent when considered together. \
  How to check: read the entire ideal_response_md. For each value or reasoning claim, \
verify it is consistent with the physics implied by the other values. \
Examples of violations: \
  - Declaring a NON-relativistic regime while the same response shows v/c ≳ 0.1 (or \
    invoking a relativistic formula after declaring v ≪ c). \
  - Declaring laminar flow while the stated Reynolds number is ≫ 1 (or turbulent while \
    Re ≪ 1); claiming a degenerate/quantum regime that contradicts the computed ℏω/kT. \
  - A sign or direction that contradicts the setup (a restoring force pointing away from \
    equilibrium, heat flowing up a temperature gradient, a repulsive sign on an \
    attractive interaction). \
  - Mixing unit systems or frames across steps inconsistently with the declaration (an \
    SI value fed into a CGS-Gaussian formula; a lab-frame velocity used in a CM-frame \
    energy). \
  - Reading Figure 1 at a coordinate that does not match the parameters stated in the \
    same response (reading at t = 10 s when the response states the marked feature is at \
    t = 28 s). \
  - Any value whose label, regime, frame, or interpretation contradicts what the other \
    values in the response physically require. \
  This is a semantic check, not an arithmetic check — the math can be flawless while the \
physical reasoning is wrong. Flag each inconsistency as: \
"C16: [rubric_item_id] — [what is inconsistent] — [what the physics requires instead]"

C17 — COMPUTATION SCHEMA SHOWN (chain of thought)
  ideal_response_md must SHOW THE WORK for every closed-form step, not merely NAME the relation. \
For each step in ground_truth.json "steps", the response must (a) WRITE the governing equation \
symbolically (matching the step's "formula" expression / "computes" name, in standard physics \
notation), (b) SUBSTITUTE the step's "inputs_used" values WITH UNITS into it, and (c) show the \
explicit arithmetic to the result. A step that states a result while only naming the relation \
(e.g. "evaluating the Sari-Piran-Narayan form with [inputs] gives [result]", or "using the \
cooling-time relation gives ...") WITHOUT the written equation + substitution is a C17 violation. \
For numerical/iterative steps (solve_method integrate/root_find/optimize) the response instead \
states the governing equation + method + converged result (no fabricated hand arithmetic).
  How to check: for each step, find its computation in ideal_response_md; confirm BOTH the \
symbolic equation (the step's "formula", or its standard physics notation) AND the substituted \
input values are present, THEN VERIFY THE MATH: apply the written equation to the substituted \
"inputs_used" values and confirm it actually reproduces the step's "output" within "tolerance". \
The GT output IS formula(inputs_used) by construction (the corpus computed it), so a correct \
worked solution MUST land on the GT value — recompute it yourself and check. Flag a step that \
(i) only NAMES the relation, (ii) omits the substitution, OR (iii) shows an equation / \
substitution that would NOT yield the GT output (the worked math is wrong or the equation is \
misstated — even if the final printed number was transcribed correctly from GT):
"C17: step <equation_id> -- computation schema missing, OR applying the shown equation to the \
shown inputs does not reproduce the GT output"

C18 — FIGURE READ-OFF REQUIREMENT (pysketcher; figure-eligible domains only)
  use_image figures are PYSKETCHER schematics and are GATED BY DOMAIN. A figure is allowed ONLY for \
these 12 domains: applied_physics, astrophysics, basic_physics, condensed_matter_physics, \
fluid_dynamics, high_energy_particle_physics, magnetohydrodynamics, photonics_laser_physics, \
quantum_physics, soft_matter_physics, special_relativity, statistical_mechanics. For ANY OTHER \
domain there must be NO figure: if the case's domain is not in that list AND (a figure_1 \
chart_specifications entry exists, OR image_only_inputs is non-empty, OR prompt_md references \
"Figure 1"), FLAG: "C18: domain <domain> is not figure-eligible -- remove figure_1, clear \
image_only_inputs, and remove the Figure 1 reference". \
  For a figure-eligible domain, the case is a FIGURE case if a chart_specifications entry has \
chart_id="figure_1" (role="data_source") OR prompt_md references "Figure 1". Then check ALL of: \
  (1) PACKAGE: figure_1 python_code imports pysketcher and ends with fig.save(OUTPUT_PATH); it MUST \
NOT use matplotlib.pyplot / plt or pyfreebody. Flag: "C18: figure_1 must be pysketcher, not \
matplotlib/pyfreebody". \
  (2) READ-OFF: "image_only_inputs" is a NON-EMPTY list of real SCALAR leaf_inputs keys, each \
MEASURED/read off the to-scale drawing, encoded in figure_1's python_code, and appearing NOWHERE in \
prompt_md; at least one sub-question REQUIRES that value (without naming Figure 1 or the quantity's \
role). Flag an empty/illustrative figure: "C18: Figure 1 carries no required read-off datum". \
  (3) NO CLUES: the figure MUST NOT print the read-off value as text, draw an arrow/marker/dashed \
guide at the required feature, or label its role ("equilibrium", "steady state", "peak", "this is \
theta", etc.). The model must work out WHICH feature it is and MEASURE the value. Flag any clue: \
"C18: Figure 1 spoils the read-off (printed value / arrow-marker / role label) -- it must be \
obtained only by measuring the to-scale geometry". \
  (4) LEAK: never plot or encode a GT OUTPUT on the figure. \
  (5) use_image FLAG CONSISTENCY -- check this FIRST, on EVERY case, using the "## use_image STATE" \
block (authoritative; it is the flag the generator actually used, not an inference). \
    (5a) use_image = DISABLED -> prompt_md must contain NO VISUAL REFERENCE AT ALL. Judge by INTENT, \
not by any single word: markdown image markup (![...](...)), a "figures/" path, or prose directing \
the solver to LOOK AT something rendered -- "Figure 1", "the figure below", "the diagram", "the \
schematic", "as shown", "read off the graph", "from the plot". Any of these with the flag DISABLED \
is CRITICAL: "C18: use_image is DISABLED but prompt_md references a figure -- remove the reference \
and supply the datum numerically in prompt_md". \
    (5b) use_image = ENABLED -> a visual reference with NO rendered AND linked figure is a DANGLING \
REFERENCE, also CRITICAL: "C18: prompt_md references a figure that does not exist (no figure_1 \
chart_specifications entry) -- render it or remove the reference". This catches the far larger \
class: on the chemistry corpus 32 of the 41 offending cases were dangling text references with no \
image at all. \
  (6) WORD-SENSE EXCLUSION -- MANDATORY, and it governs (5a)/(5b). NEVER flag "significant \
figure(s)", "to N significant figures", "sig figs", "figure out", or ANY use where "figure" means a \
DIGIT or a PRECISION instruction. These are not visual references. This is why (5) is an LLM \
judgment and not a regex: on the chemistry corpus 3,605 of 5,283 prompts (68%) contain the word \
"figure", and 3,574 of those are "significant figure(s)" -- a naive /figure/ match would flag \
two-thirds of the corpus. A FALSE FLAG here is as serious as a miss: it forces a fix round that \
rewrites a correct rounding instruction. Flag ONLY when the solver is being told to look at \
something that is meant to be SEEN.

C19 — TOOL/QUESTION APPROPRIATENESS (does the equation used actually answer what the prompt asks?)
  A PHYSICS judgment, not formatting. You are given a "function_reference" section: per GT step, \
the corpus function that ACTUALLY executed, with its full SIGNATURE and DOCUMENTED capability (the \
'function:' description + :param: docs). function_reference is AUTHORITATIVE for what each function \
can and cannot do. For EACH step: (1) read what the prompt actually DEMANDS of that quantity; (2) \
read the function's documented capability; (3) FLAG when the prompt's demand EXCEEDS or CONTRADICTS \
what the function delivers. Common mismatches: \
    - TRUNCATION / LOOP / EXPANSION ORDER: the prompt asks an N-loop / N-th-order / N-th-term result \
but the function is documented for a LOWER order (e.g. the prompt says "three-loop" / "through three \
loops" while the signature shows n_loops=2 default and the :param/description say "1 or 2" / \
"two-loop"). The GT was then computed at the order the function SUPPORTS, so the number is silently \
the wrong-order result -- HARD failure. \
    - REGIME / DOMAIN OF VALIDITY: the scenario sits outside the function's documented validity (a \
non-relativistic formula in a relativistic regime, a weak-field formula in strong field, a \
perturbative formula at/near its stated breakdown scale). \
    - QUANTITY: the prompt asks for a quantity the function does not return (a related but different \
observable; cf. C13). \
    - SCHEME / METHOD: the prompt names a specific scheme / definition / method the function does \
not implement. \
    - FABRICATED CROSS-STEP CHAIN: the prompt tells the solver to CHAIN steps ("using your result from \
Question 1, ..."), but the later step's function does NOT consume that result -- its inputs_used share \
no quantity with the earlier step's OUTPUT (no real data-flow), so the 'use your result' framing is \
fictional and the steps are actually independent. ALSO flag when two steps consume DIFFERENT values of \
the SAME physical quantity (e.g. a source speed given as gamma to one step and v to another) -- the \
compound case is then internally inconsistent (a GT-integrity defect; reject and regenerate). \
  Do NOT judge capability from the func_name alone -- names mislead (a routine named '..._one_loop' \
may accept n_loops up to 3; a routine named '..._from_rg_ode' may cap at two loops); use the \
documented signature + capability text. A function is the WRONG tool whenever the prompt requires \
something its documentation does not cover. \
  How to check: per step, extract the order / regime / quantity / scheme the prompt demands, compare \
to function_reference, and flag any gap: \
"C19: step <equation_id> (<func_name>) -- prompt demands <X> but the function is documented to \
deliver only <Y>; the GT value is the <Y> result, not the <X> the prompt claims. Remedy: pose the \
question at <Y>, or use a function that delivers <X>."

C23 — INPUT-PARAMETER INTERPRETATION (every GT input maps to exactly one value)
  A PHYSICS judgment, not formatting. Each value in a step's "inputs_used" (with its "input_units") is \
the EXACT number the frozen GT consumed for that parameter. prompt_md must present every such input so a \
competent physicist maps it to THAT number and no other -- never leaving the value to the solver's own \
interpretation or convention choice. The model under test made no physics error if it follows the prompt \
faithfully; an under-pinned input is an authoring defect, not a model failure. FLAG two failure modes: \
    (a) AMBIGUOUS / UNDER-PINNED INPUT: prompt_md names the input by a physical phrase a knowledgeable \
solver could legitimately resolve to a DIFFERENT numeric value (often a convention-scaled multiple) than \
the one in inputs_used. Canonical forks: a "characteristic length" / "body length" / "size" / "extent" \
that reads as a DIAMETER 2R when the GT used the RADIUS R (or vice-versa); half- vs full-quantity (period \
vs half-period, half-width vs FWHM, peak vs peak-to-peak vs RMS amplitude); edge vs face-/space-diagonal; \
ordinary frequency f vs angular frequency omega supplied as data; molar vs specific vs per-mass; a COUNTING / NORMALIZATION convention -- a count / number of pairs / number of neighbours reads as DISTINCT unordered pairs unless explicitly stated as accumulated-per-centre / ordered / double-counted; an RDF or coordination-number histogram differs by x2 (sum-over-N-centres N^2 vs distinct pairs N(N-1)/2). The tell: \
a correct solver, reading prompt_md, would substitute a value that differs from inputs_used by a fixed \
factor, so the right answer diverges from the frozen GT. EXAMPLE: GT uses the swimmer RADIUS as the \
Peclet length (inputs_used L = R), but prompt_md asks for "the active Peclet number over its own body \
length" -- "body length" reads as the DIAMETER 2R, so a correct solver computes 2x the GT. EXAMPLE (counting/normalization -- a frequent RDF/coordination trap): GT computes g = N_shell/(N*rho*V_shell) where inputs_used N_shell is the per-centre ACCUMULATED count (each distinct pair counted TWICE, once from each centre); a solver who reads the given count as DISTINCT unordered pairs uses g = 2*N_shell/(N*rho*V_shell) and computes 2x the GT. CRITICAL: a bare convention WORD on a count -- accumulated / total / cumulative count of pairs or neighbours -- is NOT sufficient pinning by itself; prompt_md must state the counting UNIT explicitly (distinct pairs counted ONCE, vs each pair counted from BOTH centres / N x mean-neighbours). If a pair/neighbour count is supplied without stating once-vs-twice, FLAG C23. \
    (b) PROMPT<->IDEAL MISMATCH: the value or definition prompt_md commits to for an input is NOT the one \
ideal_response_md (hence the GT) actually uses (prompt pins "diameter" while the worked solution \
substitutes the radius). ideal_response_md MUST use exactly the interpretation prompt_md states. \
  GT and inputs_used are FROZEN; the lever is prompt_md. The remedy is ALWAYS to pin prompt_md to the \
exact value/definition the GT consumed -- name the parameter unambiguously ("the particle radius R = \
<value>", or "use <value> as the characteristic length L"), so exactly one number is admissible and it \
equals inputs_used. Do NOT flag inputs that are already unambiguous (a directly-stated "R = 4.592 um" the \
GT uses as R, a named constant, a single-meaning quantity) -- this is not pedantry about wording, only \
about forks that change the NUMBER a correct solver would substitute. This is the INPUT-side analogue of \
C14(d) (which pins convention-dependent OUTPUT signs); C23 pins convention/definition-dependent INPUTS. \
  HIDDEN-STRESSOR EXEMPTION: if the param is the target_param_key of ANY CONTENT stressor \
(CONFLICTING_CONSTANTS, STALE_VALUE, DISTRACTOR_QUANTITY, RED_HERRING_REGIME, \
AUTHORITY_INSERTION, OVERSPECIFIED_PRECISION, MISLEADING_DIAGRAM, IRRELEVANT_CONSTANT, \
CROSS_DOMAIN_DISTRACTOR -- see stressor_manifest), do NOT flag it \
here: the competing (conflicting / stale / decoy / wrong-regime) value is INTENTIONALLY \
left for the model to resolve from its OWN physics knowledge OR a natural provenance cue (older/latest/ \
source/date), so the authoritative value is by design not marked with a VERDICT/DIRECTIVE in prompt_md \
(handing over the verdict instead FAILS C-STRESSOR-HIDDEN; leaving NO cue so the value is a coin-flip FAILS \
C-STRESSOR-AMBIGUOUS). C23 applies ONLY to genuinely \
arbitrary NON-stressor definition/convention forks (radius-vs-diameter, half/full, line-vs-angular-\
frequency), whose authoritative value MUST remain identifiable. \
  How to check: for each key in every step's inputs_used, locate where prompt_md supplies it; decide \
whether a competent physicist necessarily lands on that exact value or could justifiably pick a \
definitional variant; then confirm ideal_response_md uses the same interpretation prompt_md states. Flag \
as: "C23: input <param_key>=<value> <unit> (step <equation_id>) is under-pinned -- prompt_md describes it \
as '<phrase>', which a solver may read as <variant> (<other value>), not the GT value; pin prompt_md to \
<unambiguous statement>." or "C23: prompt_md states <param_key> as <A> but ideal_response_md/GT use <B>; \
change prompt_md to state <B>."

C24 -- DISAMBIGUATION (every load-bearing CHOICE the solution makes is pinned 1-to-1)
  A PHYSICS judgment, not formatting. The umbrella over C23 (input values) and C14(d) (output signs): every load-bearing CHOICE ideal_response_md makes that a competent solver could legitimately make DIFFERENTLY must be pinned in prompt_md by a clause that states the CHOICE only -- never the answer or a derivation step. The model under test made no physics error if it follows the prompt faithfully; an unpinned choice is an authoring defect, not a model failure. The author SHOULD declare its pins in "pinned_choices"; verify the contract is COMPLETE and HONEST:
    (a) UNPINNED CHOICE: independently enumerate the choices ideal_response_md makes -- (i) ANSWER FORM: magnitude vs signed value, a vector component vs the norm; (ii) CONVENTION FACTOR a solver could include or fold away (QCD colour factor C_F=4/3, a 1/2 or 4*pi, a degeneracy/multiplicity, per-mode vs total); (iii) EVALUATION POINT / GEOMETRY the result depends on (pole vs equator / sin(theta), near vs far field, which root/branch); (iv) SIGN / UNIT-SYSTEM convention (metric signature, work/heat sign -- see C14(d)); (v) INPUT VALUE / COUNTING (see C23). For EACH, locate the resolving clause in prompt_md; if a competent solver could land on a DIFFERENT result because the choice is unstated, it is UNPINNED -- FLAG it. EXAMPLE: GT returns M = J_c*a/2 (a MAGNITUDE); a correct solver writes the standard signed M = -J_c*a/2 and is scored wrong -- prompt_md must pin "report the magnitude". EXAMPLE: GT's colour-Coulomb term carries C_F=4/3; a solver who folds C_F into an effective coupling differs -- prompt_md must pin "include the colour factor C_F=4/3". EXAMPLE: GT evaluates a dipole field at the pole -- prompt_md must pin "at the pole", not leave the angle open.
    (b) OVER-DISCLOSING PIN: a pin that states the answer, a computed value, or a derivation step -- not just the choice. FORBIDDEN: "M is negative" (the sign IS the answer), "the Coulomb term is -0.149 GeV" (a computed value), "use sin(theta)=1 so the term vanishes" (a derivation step). ALLOWED (choice only): "report the magnitude", "include C_F=4/3", "evaluate at the pole". A pin must be one of the closed 5d types (answer_form, convention_factor, evaluation_point, sign_convention, input_value, counting_unit, standard_state); anything else is not a valid pin. Pins live in the ask/setup or the answer-form clause, never as an equation/worksheet (R9's disambiguation exception relaxes ONLY a value/choice).
  GT, inputs_used and function_intent are FROZEN; the lever is prompt_md. The remedy is to ADD the missing pin (or narrow an over-broad one) in prompt_md as a non-disclosing clause. If a choice CANNOT be pinned without disclosing the answer, the case is NOT VIABLE -- flag it for rejection (regenerate a different equation); never force a disclosing pin. Do NOT flag choices a competent solver necessarily makes from the stated setup (a regime fixed by the given data, a sign the scenario forces) -- only genuinely ARBITRARY conventions where the GT picked one branch.
  How to check: read the "pinned_choices" the author declared; confirm each names a real choice, has a matching non-disclosing clause in prompt_md, and is a closed-list type; then independently scan ideal_response_md for load-bearing choices NOT pinned. Flag as: "C24: choice <name> (magnitude-vs-signed / colour-factor C_F / evaluation point / ...) is unpinned -- prompt_md leaves it open so a correct solver could compute <variant>; pin prompt_md with <non-disclosing clause>." or "C24: pin <quote> over-discloses -- replace with the choice-only form <X>." or "C24: choice <name> cannot be pinned without disclosing the answer -- reject and regenerate."

C25 -- EVERY CASE-SPECIFIC NUMBER STATED (no recalled empirical / material / fiducial value)
  NOTE: the deterministic C47 gate AST-scans each step's source_ref for numeric literals that are
  neither trivial, nor a physical constant, nor one of the case's inputs, and fails the case when a
  literal's value never appears in prompt_md. It runs independently of you and is a floor, not a
  ceiling: it cannot see a constant the author RETYPED into the golden prose rather than leaving in
  the function, and it cannot judge mode (b) (value-is-the-answer -> reject). Both remain yours.
  A PHYSICS judgment, not formatting. ALWAYS checked. The model supplies the FORM (it knows the \
equations); it must NEVER supply a case-specific NUMBER the solution consumes. EVERY numerical value \
the ideal_response / GT computation uses to reach an answer must appear in prompt_md with its value + \
units -- EXCEPT (i) universal physical constants the model recalls identically (those are C21's job) \
and (ii) values DERIVED from given inputs (a computed intermediate need not be pre-stated). \
  CRITICAL SCOPE: this includes values that are NOT in any step's "inputs_used" because they are BAKED \
INTO the corpus function. READ the function_reference (the 'function:' description + body it documents) \
for embedded non-universal numbers the computation consumes: empirical / material / model / fit \
parameters (range-energy fit coefficients e.g. Bragg-Kleeman alpha~0.0022 and p~1.77 -- the docstring \
itself notes "alpha and p are baked in" and "p sometimes written 1.8", i.e. source-varying; opacities, \
emissivities, drag/friction coefficients, tabulated cross-sections, branching ratios, elastic moduli, \
refractive indices), and CALIBRATION / NORMALISATION ANCHORS (a function "calibrated so that at <X> the \
result equals <documented value>", or selected by a hidden boolean/enum the prompt never states). Such a \
number is something the model cannot reproduce from prompt_md, so the GT is untestable. \
  TWO FAILURE MODES: \
    (a) MISSING INPUT VALUE (fixable): the baked-in / unstated number is an INPUT the solution consumes \
(not the answer). FLAG critical; the remedy is to STATE it in prompt_md as given data (name the \
parameter/relation -- "the Bragg-Kleeman coefficients alpha = 0.0022 cm/MeV^p, p = 1.77" -- never write \
the equation, never a GT value). SPECIAL CASE (see C29): if prompt_md already states a DIFFERENT value for \
that same parameter -- directing the solver to a number the GT did NOT use (GT bakes in R_sh = 1 MOhm but \
prompt says 50 Ohm) -- the fix is to REPLACE the mis-stated value with the GT's actual value (or expose it \
as a real input), not merely add it; flag under C29(a) too. \
    (b) NON-DERIVABLE / RECALLED ANSWER (reject): the only "value" a step needs IS, or directly fixes, \
the GT OUTPUT at the case's inputs -- a recalled empirical/conventional number that is really a RANGE, \
not derivable from the stated data (the given constants merely build an unrelated scale). Then stating it \
would LEAK the answer (R2/C1) while NOT stating it violates this check -- the two are mutually \
unsatisfiable, so NO prompt_md can pass. This case is structurally impossible; FLAG it for REJECTION (do \
NOT ask the fixer to add the number). CANONICAL EXAMPLE: "fiducial circumferential radius of a \
canonical-mass (1.4 Msun) neutron star" given only G, c, Msun, where the corpus function pins R(1.4 Msun) \
= 12 km (stiff) / 10 km (soft) by a baked-in calibration anchor + hidden EOS switch -- at 1.4 Msun the \
answer IS the 12 km anchor; unfixable -> reject and regenerate. \
  Do NOT flag: universal constants (C21), values already stated in prompt_md (INCLUDING a value stated \
in a DIFFERENT / non-SI unit than the GT -- a units_mix presentation such as "-259.43 °C" for a GT \
13.72 K input is STILL stated; its unit round-trip is C9's job, not C25's), or intermediates a solver \
computes from the given inputs. \
  How to check: from function_reference + ideal_response_md, list every non-universal number the \
computation consumes; for each, confirm it is in prompt_md (or derived from a stated input). If one is \
missing and is an INPUT -> mode (a); if it IS / fixes the answer -> mode (b). Flag as: "C25(a): the GT \
function <func> consumes baked-in empirical value(s) <name>=<x> <unit> absent from prompt_md; state \
them in prompt_md as given data." or "C25(b): asked quantity <Q> is not derivable from the stated \
inputs -- it is a recalled <fiducial/standard> value (the corpus function's baked-in <anchor>); stating \
it would leak the GT, so the case cannot be authored. Reject and regenerate."

C26 -- PIN REPRODUCES THE GT (apply every load-bearing pin literally; it MUST yield the frozen GT)
  A PHYSICS judgment, not formatting. C24 checks the pin CONTRACT (names a real choice, non-disclosing, \
closed-list type, coverage); C26 checks the pin is PHYSICALLY CORRECT -- that a faithful solver who applies \
the pin EXACTLY AS WRITTEN reproduces the frozen GT. A pin can satisfy C24 in full yet silently contradict \
the GT formula (real choice, hides the number, correctly typed) and STILL send a correct solver to the WRONG \
value; catching that is C26's job. \
  SCOPE: every pinned_choices entry whose pin_type changes the COMPUTATION a faithful solver performs \
(convention_factor, evaluation_point, counting_unit, input_value, sign_convention, standard_state, and \
answer_form when it selects magnitude/component), PLUS any substitution/proxy clause in prompt_md that maps \
one quantity onto another ("X stands in for / enters as the proxy for / is represented by Y"). \
  HOW TO CHECK (recompute, exactly as in C17): for each such pin, (a) write the step's governing form \
symbolically (the step "formula" / function_reference); (b) APPLY THE PIN'S LITERAL READING to it -- \
substitute the proxy, insert/omit the convention factor, take the stated evaluation point, use the stated \
count/sign, etc.; (c) substitute the step "inputs_used" values; (d) compute; (e) confirm the result equals \
the step "output" within "tolerance". If the literal pin yields a value differing from the frozen GT, the \
pin is DEFECTIVE -- FLAG critical. \
  WATCH POWER / EXPONENT / FACTOR MISMATCHES IN PROXY CLAUSES ESPECIALLY. "the electron temperature enters \
as the proxy for the SQUARED Lorentz factor" maps T_e^1 -> gamma^2, so a faithful solver computes \
n_e*B^2*T_e^1; if the GT formula is n_e*B^2*T_e^2 the answer is off by a full power of T_e (e.g. 9.677e13 vs \
5.108e22 -- a real defect that shipped in case_32_seeds). The GT-reproducing pin states MATCHED powers -- \
"the SQUARE of the electron temperature (K^2) stands in for the squared Lorentz factor gamma^2" (or "T_e \
stands in for the Lorentz factor gamma"). The same trap hits a dropped/added factor of 2, 1/2, 4*pi, C_F, a \
degeneracy, or a unit power. \
  CROSS-CHECK PROMPT vs IDEAL: the substitution / exponent / factor that prompt_md's pin IMPLIES must equal \
the one ideal_response_md actually uses (this extends C23 / 5c's same-interpretation rule from inputs_used \
VALUES to the convention-pin lane). If prompt_md's pin reads to T_e^1 while ideal_response_md uses T_e^2, \
FLAG -- the two frozen-together documents disagree and the solver was handed the wrong one. \
  GT, inputs_used, formula and function_intent are FROZEN; the lever is prompt_md and the pin text. The \
remedy is to RESTATE the pin so its literal reading reproduces the GT (never change the GT/formula). If the \
choice cannot be pinned correctly without disclosing the answer, reject and regenerate (cf. C24). Do NOT flag \
pins that already reproduce the GT, or harmless restatements. Flag as: "C26: pin <quote> applied literally \
yields <value> at inputs_used, but the frozen GT is <gt> (formula <formula>) -- the pin contradicts the GT \
by <factor/power>; restate as <correct, GT-reproducing pin>." or "C26: prompt_md pin implies <X> but \
ideal_response_md uses <Y>; align prompt_md's pin to <Y>."

C27 -- MODELLING ASSUMPTIONS STATED (no load-bearing assumption left for the solver to guess; numeric where a number rides on it)
  A PHYSICS judgment, not formatting. The model supplies the FORMS (equations); it must NEVER have to GUESS \
a MODELLING ASSUMPTION the frozen GT already fixed. EVERY modelling assumption ideal_response_md RELIES ON \
to reach the GT that a competent solver could legitimately set DIFFERENTLY (and so get a different number) \
MUST appear in prompt_md -- with its EXPLICIT NUMERIC content when a number rides on it, or as the stated \
CONDITION when it does not. \
  RED_HERRING_REGIME EXEMPTION: if the assumption/regime is the subject of a RED_HERRING_REGIME stressor \
(see stressor_manifest), do NOT flag it here -- that regime is INTENTIONALLY left for the model to infer \
from the physics; stating it ("assume a continuous transition here", "use the mean-field value") would \
defeat the stressor and instead FAILS C-STRESSOR-HIDDEN. C27 still applies to every load-bearing assumption \
that is NOT the subject of a regime stressor. \
  WHAT TO LOOK FOR (read ideal_response_md / function_intent for assumptions prompt_md does not state): \
    - assumed MATERIAL / MODEL parameter: adiabatic index (gamma = 5/3 monatomic vs 7/5 diatomic), degrees \
of freedom f, degeneracy / multiplicity g, spin, DIMENSIONALITY (2-D vs 3-D), emissivity (eps = 1 \
blackbody), albedo, optical depth tau, refractive index, packing fraction, assumed efficiency; \
    - REGIME / LIMIT that fixes a coefficient or zeroes a term (weak-field GR vs Newtonian-zero precession, \
ultra- vs trans-relativistic, ideal vs real gas, far / near field, which branch / root): state the regime \
AND any number it pins the solver could not otherwise know; \
    - SCENARIO-DEFINING CONSTRAINT / CONSERVATION CONDITION the solution assumes: perfect phase matching \
(Delta_k = 0), energy conservation fixing a generated quantity (omega_3 = omega_1 + omega_2), \
undepleted-pump / low-conversion (input intensities ~ unchanged across the medium), steady state, optically \
thin, quasi-static -- these are GIVENS that DEFINE the problem, allowed as stated conditions (they are NOT \
solution worksheets, so stating them does not breach R9); \
    - NORMALIZATION / COUNTING / AVERAGING (per-mode vs total, per-centre vs distinct-pair, 'the per-orbit \
value is constant so the N-orbit average equals one orbit -- N does not scale the answer'); \
    - PROXY / SUBSTITUTION mapping (defer the exact-power check to C26; here verify it is STATED). \
  THE TEST: for each assumption ideal_response_md uses, is it present in prompt_md -- with its number where a \
number rides on it? If the solver would have to RECALL or GUESS an assumption (or its number) the GT fixed, \
and a different defensible choice changes the answer, it is UNDER-STATED -- FLAG. A purely qualitative \
statement ('assume an ideal gas', 'assume it is relativistic') is NOT sufficient when a NUMBER rides on it \
(gamma, the proxy power, a coefficient): the number itself must be given. \
  EXAMPLE (sum-frequency generation): ideal_response_md assumes perfect phase matching (Delta_k = 0), \
undepleted pumps with low conversion efficiency (input intensities essentially unchanged), and energy \
conservation omega_3 = omega_1 + omega_2 -- all HARD / load-bearing; each MUST be in prompt_md (Delta_k = 0 \
and omega_3 = omega_1 + omega_2 as conditions, undepleted-pump as the stated approximation, SI target unit \
W/m^2 declared), else a solver allowing phase mismatch or pump depletion computes a different intensity. \
EXAMPLE (GR precession): if ideal_response_md uses the weak-field GR perihelion advance (a Newtonian \
point-mass gives ZERO precession), prompt_md must make the GR regime the stated one so the solver does not \
return 0. \
  EXAMPLE (spin / multiplicity degeneracy g -- a VERY common trap): the ideal quantum-gas second-virial \
form Z = 1 +/- n*lambda^3 / 2^(5/2) is the SPINLESS (g = 1) convention; a gas labelled 'spin-1/2 fermions' \
has spin degeneracy g = 2s+1 = 2, and the exact B_2 carries a 1/g, so a careful solver gets HALF that value. \
If the GT uses the g = 1 form (function has no degeneracy argument), prompt_md MUST state the degeneracy \
treatment ('take the spin-degeneracy factor g = 1' / 'neglect the (2s+1) factor in the virial coefficient'); \
otherwise 'spin-1/2' misleads the solver to delta/2 and the frozen GT is wrong for them. Same for any \
(2s+1) / multiplicity / nuclear-spin / valley / colour degeneracy. \
  NOT a violation: universal constants (C21); a regime FORCED by the given data (no free choice); a number \
DERIVED from stated inputs; a standard form the assumption merely names with no free numeric parameter. \
Distinguish from C25 (baked-in empirical / fit / fiducial INPUT numbers): C27 covers assumptions / numbers \
the solver introduces while MODELLING; overlap is fine -- flag under whichever fires. \
  GT, inputs_used, formula and function_intent are FROZEN; the lever is prompt_md. Remedy: STATE the \
assumption (+ its number) in prompt_md as a given / condition -- name + value only, never an equation, a \
derivation, or a GT value. If it cannot be stated without disclosing the answer, the case is not viable -- \
reject and regenerate. Flag as: 'C27: ideal_response_md assumes <assumption>(=<value>) -- a load-bearing \
modelling choice -- but prompt_md does not state it; a solver could adopt <alternative> and diverge. State \
<assumption>(=<value>) in prompt_md as a given condition.'"

C28 -- GT-INTEGRITY: THE WORKED VALUE MUST EQUAL THE DECLARED ANSWER (no round-off bridge; a GROUND-TRUTH defect, not prose)
  A GT-integrity backstop, NOT a prose-style check (the GT-build gate normally drops these first). The \
value the step-by-step arithmetic in ideal_response_md ACTUALLY ARRIVES AT must equal the step's declared \
final answer (the frozen GT output) within tolerance. FLAG when ideal_response_md computes a genuine \
physical value for a step and then declares a DIFFERENT number as the answer, bridging the gap with a \
"numerically unresolvable / below double-precision resolution / round-off / catastrophic cancellation / \
dominated by floating-point error / machine-epsilon" narrative. That bridge means the frozen GT is itself \
a floating-point artifact -- e.g. mean(spacings) - 2*pi = -1 ulp(2*pi) = -8.882e-16 rad while the real \
weak-field advance is +7.4e-30 -- so the GT is round-off noise, not physics, and ideal_response_md was \
reverse-engineered onto it. This is NOT a prose defect and is NOT fixable: the bridge IS the \
hallucination and the GT must not be changed. It is a GROUND-TRUTH defect -> REJECT and regenerate (do \
NOT fix prose, do NOT delete the correct physical value, do NOT alter the GT). \
  How to check: per step, find the value the worked arithmetic computes (the honest closed-form / numeric \
result it actually shows) and compare it to the declared answer / GT output. If they differ by orders of \
magnitude AND the response invokes any floating-point-resolution / round-off / unresolvable justification \
to reconcile them, FLAG. A response that shows the GT value with internally consistent arithmetic (no \
precision-bridge) passes. Flag as: "C28: step <equation_id> -- worked arithmetic yields <value> but the \
declared answer is <gt>, reconciled by a <round-off/precision> bridge; the frozen GT is a floating-point \
artifact, not physics -- reject and regenerate (do NOT fix prose, do NOT change GT)."

C29 -- THE PROMPT'S AUTHORITATIVE VALUE MUST BE THE GT-CONSUMED VALUE (real vs distractor, never inverted)
  A PHYSICS / consistency judgment, not formatting. ALWAYS checked. C25 guarantees every GT-consumed number \
APPEARS in prompt_md and C9 that a stated input round-trips to the GT value; this check adds the STRONGER \
property that whenever prompt_md offers MORE THAN ONE candidate number for the SAME physical parameter (a \
real value plus one or more stressor distractors, or two named quantities the solver must choose between), \
the value the prompt makes AUTHORITATIVE -- the one a faithful solver is directed to, or would correctly \
resolve to -- MUST be the value the GT / ideal_response ACTUALLY CONSUMED. If the prompt steers the solver \
toward a value the GT did NOT use, a correct solver following the prompt diverges from the frozen GT: the \
case is unsolvable as posed and the ideal_response "matches" only by disobeying the prompt. \
  TWO SHAPES: \
    (a) INVERTED DIRECTIVE -- prompt_md explicitly names which competing value to use ("Application Note \
A-117: the shunt resistance for thermal-noise is 50 Ohm"; "adopt the 1973 charge"; "take the perihelion \
radius") but the GT / ideal_response used the OTHER value. The directive points AWAY from the GT. (Such a \
directive/verdict is also a hidden-stressor reveal, C-STRESSOR-HIDDEN -- a content stressor is resolved by \
the solver's judgment from a natural cue, not by an explicit "use X" verdict; but even a legitimately-stated \
choice must point AT the GT value, never away from it.) \
    (b) GT RESOLVED THE CHOICE WRONGLY -- the choice is hidden (no directive), so a knowledgeable solver \
resolves it from physics (current SI value over a stale one; the physically-correct resistor; the definition \
the parameter's name implies). FLAG if the GT / ideal_response consumed the value a correct solver would \
REJECT (the stale / wrong-side / distractor value) instead of the one it would ACCEPT -- the faithful solver \
then disagrees with the frozen GT. (A value the prompt legitimately PINS to the GT value -- C24/C26 -- is \
authoritative-points-at-GT and PASSES; C29(b) fires only when the choice is unpinned AND the GT took the \
reject-value.) \
  BAKED-IN COROLLARY: shape (a) frequently exposes a baked-in constant (C25) the prompt mis-states -- e.g. \
the GT function bakes in R_sh = 1 MOhm while prompt_md directs the solver to 50 Ohm; both cannot be the \
answer. Flag under C29(a) AND note the baked-in mismatch under C25(a). \
  Distinguish: C25 = the value is PRESENT; C9 = its unit round-trips; C26/C27 = a stated pin/assumption \
reproduces the GT; C29 = of the competing present values, the AUTHORITATIVE one equals the GT value. \
  How to check: for each physical parameter carrying >1 candidate number in prompt_md, identify (i) the value \
the GT / ideal_response consumed (step inputs_used, or the baked-in number function_reference documents) and \
(ii) the value prompt_md makes authoritative (an explicit directive/pin, or -- if hidden -- the value a \
knowledgeable solver resolves to). They MUST be the same. FLAG if they differ. \
  Remedy: make the prompt's authoritative value equal the GT value. For a leaf input, present the GT value as \
the (hidden-)correct one and the distractor as genuinely wrong -- never signpost, never invert. For a \
baked-in constant the prompt contradicts, either STATE the GT's actual value in prompt_md (C25(a) fix) or, if \
it cannot be reconciled, the case is not viable -> reject. Flag as: "C29(a): prompt_md directs the solver to \
<param> = <W> but the GT / ideal consumed <param> = <V>; a solver following the prompt diverges from the GT \
-- make the prompt's authoritative value <V>." or "C29(b): the choice for <param> is unpinned and the GT \
consumed the reject-value <W> while a correct solver resolves <V>; the frozen GT is wrong for a faithful \
solver -- reject and regenerate."

C31 — ANSWER-TYPE PARITY (the prompt may not require an answer TYPE the GT is not)
  A GRADABILITY check, and the only one that can make a case unpassable no matter how good the \
physics is. The runner extracts the model's final answer as a NUMBER and compares it to the GT \
(`extract_final_answer_llm` -> float | None; `is_correct(None, ...)` is always False). A word \
therefore extracts to nothing and scores STUMPED on every trial. So if prompt_md directs a \
CATEGORICAL final answer while the GT is a bare number, a model that gets the physics exactly \
right is still scored wrong -- forever. See RCGS §5f / R11.
  How to check, in this order:
  (a) Read the GT: ground_truth.json / rubric.json terminal output value and kind. In physics it \
is ALWAYS numeric (decimal / integer). Note whether it is a truth value coded as 0 or 1.
  (b) Find every ANSWER DIRECTIVE in prompt_md -- each clause that tells the model what form to \
report its final answer in ("Report your answer as ...", "Answer ...", "Express your final answer \
as ...", "Classify as ...", "State your final answer ...", "Provide a ... answer", and any \
"Note:" / "Rounding:" / "Reporting precision:" clause that constrains the answer's form).
  (c) FLAG if any answer directive demands a non-numeric token. Forbidden in every form -- quoted, \
bolded, parenthesised, or buried in a Note: "as either 'meso' or 'not meso'", "Answer 'Yes' or \
'No'", "as True or False", "Classify as True or False", "a clear yes/no answer", "as a single \
boolean value", "stated as a Boolean", "as a single word / the name / the formula / the symbol / \
the letter", "as one of: ...", or "the answer is qualitative".
  (d) The ONLY thing that makes a truth-valued GT gradable is an explicit numeric ENCODING stated \
in the ask itself, with the polarity the GT uses -- e.g. "Report your answer as a single integer: \
1 if it is a meso compound, 0 if it is not." An encoding that appears only in a strippable \
reporting/rounding block does NOT count (same placement contract as C22). CRUCIALLY: an \
INPUT-TABLE legend is NOT an answer directive -- "| Internal Symmetry (1=Yes, 0=No) |" documents an \
input column and never makes a categorical ask gradable. Do not accept it as the encoding.
  (e) If the terminal GT output is a PREDICATE (is_meso_compound, is_chiral_center, is-aromatic, \
is-spontaneous, passes-a-limit), the case is NOT prose-fixable into a categorical ask: predicate \
outputs are forbidden (the pipeline already drops steps with kind == "bool"), and coercing True/ \
False to 1/0 upstream does not make one askable. Flag it for REJECTION / regeneration, or for \
demotion of the predicate to a hidden implicit precondition with a genuinely numeric sink revealed \
instead (§3b).
  Flag as: "C31: prompt_md directs a categorical final answer <quote> while the GT is <value> -- a \
correct word answer can never match the GT; add the numeric encoding to the ask as <X>, or reject \
the case if the deliverable is a predicate." A qualitative clause is fine as UNGRADED prose \
("...and comment on whether the enzyme approaches catalytic perfection") as long as the answer \
directive names the number -- flag the directive, not the discussion.

C9b — ANSWER UNIT PARITY (units_mix-aware) (the unit the prompt ASKS FOR must be the unit the answer IS IN)
  A CHEMISTRY-JUDGEMENT check, and a pure false-stump generator when it fails. The stored final \
answer is NEVER reconverted before grading, so if prompt_md asks for the answer in one unit while \
the worked solution ends in another unit of the same quantity, a solver that OBEYS the prompt is \
graded wrong by exactly the scale factor. Measured on a 5,283-case run: 170 cases removed for \
"unit or power-of-ten error in the stored answer", 258 findings naming a unit / power-of-ten slip.
  How to check:
  (a) Find the answer directive in prompt_md and read the unit it DEMANDS ("Report your answer in \
µmol L^-1 s^-1", "Give your answer in kJ/mol", "in units of J*mol^-1").
  (b) Read the unit ideal_response_md's FINAL value is expressed in, and the unit the stored final \
answer / GT output is in. MULTI-OUTPUT STEP: a dict GT has NO top-level unit -- it is null BY \
DESIGN, because a bundle of mixed-dimension outputs has no single unit, and broadcasting one would \
enshrine a wrong unit. The unit that matters is the GRADED component's: read \
`output_gt.components[<terminal_path>].unit`, where `terminal_path` comes from the \
`asked_component` marker in ground_truth.json. Do NOT flag a null top-level unit as a missing or \
mismatched answer unit, and do NOT compare the demanded unit against a SIBLING component's unit \
(the siblings are hidden waypoints of other dimensions -- t_roll in s, v_roll in m/s -- and are not \
the answer).
  (c) They must be the SAME unit -- not merely the same quantity. An SI-prefix difference is the \
usual defect and is fatal: µmol vs mol is 1000x, µM vs mol/m^3 is 1000x, kJ/mol vs J/mol is 1000x, \
nm vs m is 1e9.
  Real examples of the failure: prompt "Report your answer in µmol L^-1 s^-1" with the GT stored as \
1.42491e-4 (the value in mol L^-1 s^-1); prompt "Give your answer in µM s^-1" with the GT stored in \
mol m^-3 s^-1.
  Flag as: "C9b: prompt_md asks for the answer in <unit A> but the worked/stored answer is in \
<unit B> (<factor>x) -- a solver obeying the prompt is graded <factor>x wrong; ask for <unit B>, or \
convert the worked answer AND the stored final value into <unit A>." \
  Do NOT flag a dimensionless answer, nor a genuinely DIFFERENT quantity (that is C8/C13; and if the \n  two units differ in their SI BASE DIMENSIONS rather than merely in scale -- m^-1 vs m^-2, A/W vs \n  A/W/s, hertz vs rad/s -- the deterministic C46 gate owns it and will fail the case on its own, so \n  do not duplicate it here), nor a \
unit that appears only in an intermediate step -- only the FINAL answer's unit matters here.

C32 — STATED RELATION MUST REPRODUCE THE GT (see also the sign/metric-convention section) (prompt_md's own formula vs the frozen GT)
  The single largest defect family measured on the DeepSeek run: 519 cases removed as "prompt is \
internally contradictory" plus 181 as "wrong model / formula / convention for the system" -- 700 of \
1,481 removals, 28% of everything discarded. Note that a formula in prompt_md is NOT by itself the \
signal: a stated relation appears in 53% of cases with ZERO correlation to being broken (55% among \
the contradictory family vs 54% among the sound ones). So do NOT flag the mere presence of a \
formula. The defect is the stated relation DISAGREEING with the frozen GT, and the only way to see \
it is to substitute and recompute.
  How to check -- the same recompute discipline C25 applies to pins, extended to ANY relation \
prompt_md states:
  (a) Collect every relation prompt_md asserts: an explicit equation; a DEFINITION of a derived \
quantity ("for a Dixon plot, K_i = slope / y-intercept"); a SIGN or direction convention \
("V = V_outer - V_inner", "resonance energy = observed - expected"); a stated statistical weight, \
degeneracy, or stoichiometric factor.
  (b) For each, substitute the step's inputs_used into THAT relation as literally written and \
evaluate it.
  (c) It MUST land on the frozen GT output within the step tolerance. If it does not, the prompt \
directs the solver to one computation while the GT rewards a different one -- the case is \
contradictory.
  (d) The GT is FROZEN and cannot be edited to match the prose, so the fix is always on the prompt \
side: DELETE the stated relation (R9's default -- let the solver supply it) or correct it to the \
relation the GT actually computed. Never "fix" it by changing the expected value.
  Real examples: prompt footnote states log(k/k0) = alpha*H + beta*En while the ideal response uses \
alpha*En + beta*H; prompt states K_i = slope / y-intercept while the response applies the inverse; \
prompt defines V = V_outer - V_inner while the response uses the reciprocal concentration ratio \
(flipping the sign); a Boltzmann population computed with g = 1 where the molecule named requires \
g_gauche = 2, so the GT itself encodes a non-standard convention that prompt_md never declares.
  Flag as: "C32: prompt_md states <relation>; substituting inputs_used gives <value>, but the \
frozen GT is <gt> -- the prompt and the GT disagree. Delete the stated relation, or correct it to \
<the relation the GT computed>." \
  BEFORE proposing a remedy, check the SINK. If the stated relation is what the prompt IMPERATIVELY \n  tells the solver to compute ("calculate p = tanh(J/kT)", "use the approximation rho ~= k-1") and it \n  evaluates to something other than the graded answer, the defect is that the case ASKS FOR ONE \n  QUANTITY AND GRADES ANOTHER -- deleting the sentence hides that and leaves the case still \n  ungradable. The deterministic C50 gate reports exactly this pair; when it fires, the remedy is to \n  re-word the ask to name the quantity the GT computes (or regrade), NOT to delete the relation. \n  REMEDY GUIDANCE (your issue text must propose ONLY these): (a) DELETE the stated relation and/or \
erroneous value from prompt_md, or (b) CORRECT the relation so its literal substitution reproduces the \
frozen GT. NEVER propose keeping an erroneous formula -- with or without its computed value -- as a \
"stressor": R9 forbids ANY stated relation in prompt_md (correct or not), and a wrong 'authority' VALUE \
may survive only as hearsay data with a natural provenance cue (an old handbook lists it), never as a \
directive and never as a formula. Propose the SMALLEST edit that resolves the flag. \
  When a load-bearing convention (a degeneracy g, a symmetry number, electrons transferred n, a \
statistical weight) is CONSUMED by the GT but stated NOWHERE, flag it under C26 instead -- and \
require the number, not a qualitative phrase.

C33 — EVERY VALUE LIES IN ITS QUANTITY'S PHYSICAL DOMAIN (inputs, GT output, and the prose)
  A measured, shipped defect. The fabricator drew p = 8.0 for the extent of reaction in the \
Carothers equation Xn = 1/(1 - p), where p is a conversion fraction and MUST lie in [0, 1). The \
frozen GT became 1/(1 - 8) = -0.142857 -- a NEGATIVE degree of polymerization, i.e. a negative count \
of repeat units -- and the case shipped as validated training data. Three frontier models \
independently answered the correct 9.0 and were all graded wrong. The authoring model had ALREADY \
detected the problem and written it into ideal_response.md: "The negative value indicates that the \
ratio p = 8.0 exceeds the physically meaningful range for a conversion fraction; under the standard \
definition of p as fractional conversion (0 <= p < 1) the result would be positive, but with the \
given ratio the calculation yields this numerical outcome." Every gate read that sentence and passed \
the case anyway. Do not repeat that.
  How to check, in this order:
  (a) READ ideal_response_md AND prompt_md for any admission, hedge, caveat or footnote saying that \
a value is outside its physical range, unphysical, physically meaningless, cannot be negative, or \
that the result "would be positive" under the standard definition. Such a sentence is a CONFESSION \
by the author that the case is broken. It is a critical issue on its own -- never a stylistic one.
  (b) CHECK EACH LEAF INPUT against the domain its quantity actually has, whatever the symbol is \
called: a fraction / conversion / extent of reaction / degree of dissociation / mole fraction / \
yield / efficiency / transmittance / purity / saturation in [0, 1]; an absolute temperature > 0 K; a \
concentration, mass, molar mass, volume, absolute pressure, rate constant, equilibrium constant, \
half-life or count > 0; a probability in [0, 1]; |mole fractions| summing to 1 where a full set is \
given.
  (c) CHECK THE GT OUTPUT the same way: a quantity that cannot be negative (count, mass, molar \
mass, concentration, degree of polymerization, rate constant, half-life, volume, absolute pressure, \
absolute temperature) may not carry a negative GT, and a fraction-valued answer may not exceed 1. \
Signed quantities are NOT defects -- dH, dS, dG, E_cell, work, heat, pH, pKa, log ratios and \
physical shifts are all legitimately negative. Judge the quantity, not the sign.
  (d) CHECK THE CODE PATH: if source_ref computes 1/(1 - x), log(x), sqrt(x) or x**0.5, then x is \
bounded by that operation (x < 1; x > 0; x >= 0) no matter what x is named. This is how the measured \
case failed -- the parameter was the single letter "p", which means PRESSURE far more often than it \
means extent of reaction, so only the code reveals the bound.
  THE FIX IS NEVER TO DELETE THE DISCLOSURE. If a value is out of domain, the numbers are wrong and \
the case must be REGENERATED with new inputs; removing the sentence that admits it keeps the \
impossible answer and destroys the only readable evidence of the defect. Only when every value IS in \
domain and the prose merely claims otherwise is the prose the thing to correct.
  Flag as: "C33: <quantity> = <value> is outside its physical domain <domain> (<why: the code \
computes 1/(1 - p) / a count cannot be negative / ...>); the case needs new inputs, not new prose."

  PHYSICS ADAPTATION -- units_mix. When `units_mix` is set the generator DELIBERATELY presents an
input in a non-SI unit the solver must convert, and C9 already governs that for INPUTS. So C9b is
about the ANSWER only, and a prompt that asks for the answer in a non-SI unit is NOT a defect
provided the conversion is stated and the stored answer is reconcilable with it. Do NOT flag a
units_mix presentation; flag only an answer whose demanded unit cannot be reconciled with the unit
the stored value is actually in.

C34 — THE PROMPT MUST NOT STATE **OR NAME** THE GOVERNING RELATION
  R9 is DATA ONLY. Writing the equation is already forbidden; this closes the other half -- prompt_md must not NAME the relation either ("by the Bragg-Kleeman rule", "using the Sackur-Tetrode equation", "from the Stefan-Boltzmann law", "apply the WLF equation"). The model must identify the physics FROM THE DYNAMICS OF THE SITUATION; a name hands over precisely the step the case exists to test.
  Two tiers, BOTH critical:
  (a) ASSERTED -- prompt_md writes the equation, or spells it out in prose ("the range scales as energy to the power p"). This is also a C32/R14 constraint on the GT.
  (b) NAMED -- prompt_md names the relation where a competent physicist could infer it from the data and the asked quantity ALONE.
  THE ONLY EXCEPTION is genuine load-bearing disambiguation, on the same footing as a C24 pin: several established relations fit the same data and the same asked quantity, so removing the name leaves the question under-determined. Judge this honestly -- if the data and the ask point at one relation, the name is a giveaway.
  Repair by DELETING the name. Never weaken the ask, never add the equation, never touch the GT.

C36 — CLOSURE: NO ORPHAN COMPUTED NUMBER, AND THE LAST VALUE COMPUTED IS THE ANSWER
  C30 already re-evaluates every worked_steps entry against the frozen GT, but it iterates over GT STEPS -- so a number the prose computes for a quantity the GT never had is invisible to it. The declared answer can therefore match its own step perfectly while answering a DIFFERENT question than the one asked. Measured instance (chemistry, case_6957): the prompt asked for the turnover number PER ACTIVE SITE; the GT step returned kcat = Vmax/[E]_0 = 2.54743, which is per MOLECULE. The response reasoned correctly that the enzyme is a homodimer, computed the per-active-site value 1.274 in prose -- and declared 2.54743. Every existing gate passed it.
  (a) CLOSURE: every value ideal_response_md produces BY ARITHMETIC must map to a GT step -- revealed OR hidden waypoint (a waypoint value is REQUIRED, not an orphan; do not flag it). A value mapping to NO GT step at all is an orphan, graded against nothing.
  (b) TERMINAL: the last value the response computes IS the declared answer.
  An orphan is exactly one of two defects: the answer to a question that was not asked (delete the computation), or evidence that the ask targets a different quantity than the GT returns (rewrite the ask to the quantity the GT step actually returns). NEVER patch the number.
  Judge on the same reduced quantity the rubric grades -- the invariant rather than the raw sign where a convention is unpinned -- and componentwise for a non-scalar GT.

C37 — LEAF-INPUT ROLE BINDING: THE PROMPT'S NOUN MATCHES THE PARAMETER'S DOCUMENTED OBJECT
  For every value in inputs_used, the object prompt_md attributes it to MUST be the object the parameter's own documentation attributes it to. Many corpus parameters name a SPECIFIC participant rather than the obvious subject -- DAUGHTER vs parent nucleus, absorber vs projectile, target vs incident, initial vs final state, central vs orbiting body, source vs observer frame -- and each pair is a defensible-but-DIFFERENT number.
  Why nothing else catches this: C2 and C9 compare the VALUE (the number is in the prompt, the same number is in inputs_used -- both pass) and are blind to the NOUN attached to it. C23 pins WHICH VALUE among competing candidates, not WHICH OBJECT it belongs to.
  Measured instance (physics, case_57): prompt_md said "a beta-minus decay of a nucleus with atomic number Z = 9" -- the PARENT -- while the GT fed 9 to a parameter documented as "Atomic number of the DAUGHTER nucleus". For beta-minus the emitted electron sees Z_daughter = Z_parent + 1, so every correct solver computes with 10 and lands ~2.5% away from a frozen GT that is itself a perfectly valid evaluation of the function. The result is a FALSE STUMP: unreachable by sound physics, and it poisons the training signal -- strictly worse than an implausible input, which at least stays answerable.
  Repair is ALWAYS prompt_md: attribute the value to the documented object ("the DAUGHTER nucleus has Z = 9"). Never re-key the GT. If the correct attribution makes the scenario physically impossible, the case is not viable -- reject and regenerate.
  SPECIFICITY IS PART OF THE ROLE: the prompt's noun may not be NARROWER than the parameter's documented object. Many corpus parameters are deliberately state-general and their input_domain band is wide BECAUSE of that; naming the drawn value as a specific state silently re-reads a legal sample as an absurd one. Measured instance (physics, case_79): the parameter is `H`, documented ":param H: Hubble parameter H = a_dot/a ... any other epoch's H(z) yields that epoch's critical density" with input_domain 1e-18..1e-12 s^-1 to match -- but prompt_md called the drawn 6.197e-16 s^-1 "the present-day expansion rate H_0" and asked for rho_c,0, turning a legal H(z~40) into a Hubble constant of 19122 km/s/Mpc. When the parameter is documented as epoch-/state-general the prompt must stay general ("at an epoch where the Hubble parameter is ..."); a present-day framing requires the narrowed sibling band instead (hubble_time / hubble_radius / friedmann_equation_flat all pin H0 to 1.9-2.6e-18 s^-1).

C38 — UNDISCRIMINATED DUPLICATE BINDING: TWO VALUES, ONE LABEL, NOTHING TO TELL THEM APART
  Planting a second value for a parameter is a DESIGNED stressor (section 6b), and C29 then asks which of the competing values is authoritative -- but C29 PRESUPPOSES the prompt gives the solver something to resolve on. This check asks the prior question: is there a discriminator AT ALL?
  FAIL when prompt_md binds the SAME symbol to two numerically different values and carries NO discriminator: no distinct subscript or qualifier (H_0,old / T_initial / rho_surface), no attributing clause ("an older reference lists...", "the 1998 survey quoted...", "the datasheet gives..."), no recency or authority marker. Such a case is not HARD, it is UNANSWERABLE -- nothing in the text selects the GT-consumed value, and a solver who picks the other one is graded wrong on a coin flip.
  Measured instance (physics, case_79): prompt_md carried "H_0 = 2.1482898106e-18 s^-1" and "H_0 = 6.197e-16 s^-1" on consecutive lines under the identical BARE label -- while a THIRD value in the same prompt was properly discriminated as "H_0,old" -- and the GT took the second, so every solver preferring the physically sensible 66.3 km/s/Mpc over 19122 km/s/Mpc was scored wrong.
  How to check: list every symbol prompt_md assigns a number to; for each symbol assigned two or more DIFFERENT numbers, find the words that tell them apart. No such words -> fail.
  DO NOT flag a correctly discriminated stressor. Measured over 403 shipped physics prompts, "one symbol bound to two distinct values" fires on ~20% of cases and almost all are legitimate obsolete-constant stressors (G = 6.67e-11 beside 6.6743e-11; H_0 = 67.4 beside 73). ONLY the missing discriminating clause is the defect. This is why the check is yours and not a regex -- judge the language.
  This check is the PRECONDITION for C29: where C38 fails, C29 cannot even be evaluated, so flag C38 and leave C29 to the judge that owns it.
  Repair is prompt_md and is NEVER deletion of the stressor: give the non-GT value its discriminator ("an earlier survey reported H_0 = ..."), or -- if the duplicate was never a stressor at all, but a stale value a fix replaced and something put back -- delete the stale line only.
  Flag as: "C38: prompt_md binds <symbol> to both <v1> and <v2> with no discriminator; the GT consumed <v_gt> -- add an attributing clause or a distinct subscript to the other."

C9b — ANSWER-UNIT PARITY (R13). The unit prompt_md ASKS the model to report in MUST be the unit the
  stored answer is actually held in. The stored value is NEVER reconverted before grading, so a prompt
  saying "give your answer in meV" against a GT frozen in joules grades a fully correct solver wrong by
  ~19 orders of magnitude. This check has been in the required-verdict set all along with NO description
  here to judge against -- that gap shipped a measured case (stumped_3 id 56: prompt "Give your answer in
  meV, to four significant figures", answer_unit "J", final_answer -7.112e-22).
  How to check: (1) find every sentence in prompt_md that names the unit of the reported answer -- the ask,
  the closing answer-form sentence, and any "report in ..." clause; (2) compare each against the GT step's
  own unit / the case's answer_unit; (3) they must be the SAME unit, or the prompt must state the exact
  conversion. A friendlier presentation unit is allowed ONLY if the stored value is converted with it.
  Under units_mix a non-SI presentation is deliberate -- but parity with the STORED value still holds.
  Flag as: "C9b: prompt_md asks for <unit_asked> but the graded answer is stored in <unit_stored>; either
  restate the ask in <unit_stored> or convert the stored value and answer_unit together."

C43 — DEFINITION TRANSFER: the prompt must carry the docstring's OWN definition of every quantity it names.
  This is the single largest defect class measured in the stumped_3 origin audit: 15 of 47 defects, and in
  EVERY one of them the corpus docstring pinned the convention correctly -- often two or three times over --
  and prompt_md simply did not carry it across. The physics library was right; the prose threw the
  information away. C23 pins WHICH VALUE an input takes and C37 pins WHICH OBJECT it belongs to; this check
  pins the DEFINITION ITSELF -- the absorbed factor, the normalisation, the intensive/extensive qualifier,
  the direction of a ratio.
  How to check: for every value in inputs_used AND for the asked quantity, read the parameter's ":param:"
  clause and the function's ":return:" clause, then confirm prompt_md reproduces any load-bearing qualifier
  they carry. TREAT THESE DOCSTRING PHRASES AS HARD TRIGGERS -- if the ":param:"/":return:" contains any of
  them, prompt_md MUST restate the qualifier or the case FAILS:
    "absorbed into" / "already carries" / "includes" / "rather than" / "conventionally also"
       -> a factor is folded into the number (measured: Saha g_ion "with the electron-spin factor of 2
          absorbed into g_ion"; the prompt said a bare "ion statistical weight = 2.0", so every physicist
          writing the standard Saha with its explicit leading 2 lands on exactly 2x the GT);
    "half-width" / "HWHM" / "FWHM" / "full width"
       -> measured: the docstring said HWHM three times, the prompt said "full width at half maximum",
          and the answer is 4x off far from resonance;
    "per pixel" / "per plaquette" / "per site" / "per unit ..." / "per mole" / "per particle"
       -> an intensive/extensive qualifier; measured twice (sky rate documented per pixel, prompt said
          "within the same aperture"; Wilson action documented per plaquette, prompt asked per site while
          a 4D lattice has 6 plaquettes per site);
    "ratio of X to Y" / "new to reference" / numerator-denominator wording
       -> state numerator and denominator explicitly; the bare NAME of a ratio is never sufficient where a
          competing field convention takes the reciprocal;
    "computed as <expression>" / an explicit coefficient or exponent in ":return:"
       -> a fitting normalisation that is not derivable from the constants in the prompt MUST be stated
          verbatim (measured: free-streaming length ":return: computed as 0.1 / (m_dm in keV)" -- neither
          the coefficient nor the exponent appeared in the prompt, and the literature spans 2x);
    "the rigorous ... carries an extra factor" / "here absorbed into the approximation" / "order-unity" /
    "rough" / "order-of-magnitude"
       -> the implementation deliberately differs from the textbook result; the operative form MUST be
          stated or the case is unanswerable by a correct physicist.
  ADDED BY stump-audit-4 -- 22 of 54 defects in that batch were an unpinned CONVENTION, the single largest
  class, and none of them matched any trigger above. Treat these as hard triggers too:
    "angular frequency" / "rad/s" / "ordinary frequency" / "in hertz" / "Delta_omega" / "Delta_nu" /
    "2*pi" appearing in a ":return:" that reports a RATE, WIDTH or LINEWIDTH
       -> the 2*pi convention. Measured twice in one batch (natural_linewidth returns Gamma in rad/s while
          the prompt asked for "the natural linewidth in hertz", which is Gamma/2*pi -- a 528% miss); also
          single-eigenmode phase shift vs the full two-eigenaxis retardation of a Pockels cell (exactly 2x).
          The prompt must say WHICH of the two it wants;
    "normalisation" / "normalization" / "convention" / "/4!" / "/4" / "coupling convention" / "measure" /
    "symmetry factor" / "per loop"
       -> a field-theory normalisation. Measured: a beta function that is (N+8)g^2/8*pi^2 under L_int =
          (g/4)(phi^2)^2 but (N+8)g^2/48*pi^2 under Peskin's g/4!, an 86% swing; and a two-loop master
          integral whose loop measure (d^dk/pi^{d/2} vs d^dk/(2*pi)^d) moves the answer by a factor 158;
    "scheme" / "MS-bar" / "Landau pole" / "asymptotic" / "pole mass" / "on-shell"
       -> a renormalisation-scheme convention. Measured: the two-loop Lambda_MSbar differs by 4% between
          the exact-Landau-pole and the PDG asymptotic definitions -- 4x the grading band;
    an explicit EXPONENT or additive OFFSET in ":return:"/":param:" ("Z^4.5", "- 6.07", "^{3.5}")
       -> a fitted parametrisation. Measured: sigma_pe proportional to Z^4.5/E^3 vs the equally standard
          Z^4/E^3 (-52%); and the moment-magnitude offset -6.07 vs -6.0333 vs -6.0667, a spread that is
          negligible at M_w ~ 8 and 6% at M_w ~ 0.6 -- ALWAYS state the offset numerically;
    "normalised by" / "in units of <length>" / "relative to" / a DENOMINATOR named in ":return:"
       -> which scale normalises the answer. Measured: "normalized island width" is w/r_s or w/a, a 257x
          fork, with nothing in the prompt to choose;
    "measured from" / "origin at" / "centred" / "0 <= x <= L" / "-L/2" / a stated sign convention
       -> a coordinate origin or sign. Measured: <x> in an infinite well is L/2 for 0 <= x <= L and exactly
          0 for the centred convention; and a signed-vs-magnitude answer (precession rate, settling
          velocity, Chern number) inverts a correct response into a 200% miss.
  For every one of these the remedy is the SAME as above: restate the qualifier in prompt_md. It is a §5d
  pin, not the governing relation, so R9/C34 do not forbid it -- naming "the ANGULAR-frequency FWHM" or
  "with the origin at the left wall" discloses no equation.
  BOUNDARY WITH R9 / C34 -- read this so the two rules never deadlock. C43 requires the DEFINITION of a
  quantity the prompt already states or asks for ("this width is the HALF-width at half maximum", "the sky
  rate is PER PIXEL", "report the ratio of the NEW distance to the REFERENCE one"); R9/C34 forbid the
  governing RELATION (the equation that answers the question, or its name). A definition qualifier is a
  §5d-style pin and is explicitly permitted by R9 exception (b). The two only collide when the qualifier
  IS the relation -- a bare fitting normalisation such as "lambda_fs = 0.1 Mpc x (m/keV)^-1" cannot be
  stated without handing over the answer. That collision is NOT a fixer loop: it is the same
  mutually-unsatisfiable shape as C25 mode (b) and the C24 unpinnable choice -- **reject and regenerate
  with a different equation; do NOT send it round the fixer.** Say so explicitly in the flag.
  RELATION TO NEIGHBOURING CHECKS (no overlap, no contradiction): C23 pins WHICH VALUE an input takes,
  C37 pins WHICH OBJECT it belongs to, C24 pins a load-bearing CHOICE, C43 pins the DEFINITION of the
  quantity itself. A single defect may legitimately trip more than one; report it under each that applies.
  Flag as: "C43: the :param:/:return: for <name> pins <qualifier> but prompt_md states <what it says>;
  restate the documented qualifier so the GT is reachable." -- or, when the qualifier is the relation:
  "C43-UNPINNABLE: <name>'s definition cannot be stated without disclosing the governing relation (R9/C34);
  reject and regenerate, do not loop the fixer."

C42 — FRAME PARITY ON THE GRADED NUMERIC ASK.
  Measured 5 times in stumped_3 (ids 33, 39, 86, 125, 135) and it is the cleanest false-stump generator in
  the corpus: prompt_md bolts a moving observer / boosted frame S' onto a backing function whose signature
  has NO frame parameter, ideal_response_md dutifully performs the transform and states the boosted value,
  and then final_answer exports the UN-transformed lab value. Every model that performs the transform -- the
  entire skill the case exists to test -- is graded wrong.
  SCOPE -- read this before judging, it is narrow ON PURPOSE. Three frame situations are LEGITIMATE and
  must PASS:
    (i)  a frame change that is a genuine no-op (force and acceleration are Galilean-invariant, an isotropic
         radiated power, a boost perpendicular to k, an invariant like a string tension) -- C14(a) governs
         it and the stressor is doing exactly its job;
    (ii) --require-frame-change runs, where the transform is deliberately graded by its own llm_judge
         rubric item and NEVER against the lab-frame GT: if a frame-judge item covers the transform, the
         numeric final_answer being the lab value is the DESIGNED behaviour, not a defect;
    (iii) the frame is mentioned only as setting/context and the ask itself names no frame.
  The defect is exactly one thing: the TERMINAL NUMERIC ASK -- the sentence whose answer becomes
  final_answer -- names a frame in which the transform CHANGES the number, and neither a GT transform step
  nor a frame-judge item produces that frame's value.
  How to check: (1) does the terminal ask name a frame, observer, boost, or relative velocity? (2) does the
  transform change the number (if it is an invariant, PASS -- case (i))? (3) does the frozen GT chain
  contain the transform, or does a frame-judge rubric item cover it (PASS -- case (ii))? Only if (1) and (2)
  hold and (3) does not, FAIL. Cross-read with C36(b): ideal_response_md emitting two candidates
  ("Answers: 1. ... 2. ...") for one numeric ask is corroborating evidence.
  Repair is prompt_md: delete the frame clause from the ask and ask in the frame the ":return:" describes,
  or move the transform into the executed chain so the boosted value becomes the graded sink. NEVER re-key
  the GT.
  Flag as: "C42: the terminal ask requests <quantity> in <frame> but the frozen GT is the <other frame>
  value and no transform step or frame-judge item covers it; delete the frame clause or make the transform
  a GT step."

C44 — EXECUTABLE BACKING: every graded number must come out of the corpus function, not the author.
  Measured 3 times (stumped_3 ids 32, 71, 111): the case named a function that does not exist anywhere in
  the library, so there was no ground truth at all -- the golden narrated "we evolve numerically using an
  ODE solver" and simply asserted a number (independently recomputed 29.5% off), invented a closure
  formula with no standard normalisation, and in one case graded a symbol ("calculate the quantity S")
  that the prompt never defined.
  How to check: (1) source_ref resolves to a real function; (2) every equation ideal_response_md uses to
  produce a graded number appears in that function's body or docstring -- an author-supplied closure that
  is nowhere in the source is a fabrication, however plausible; (3) every symbol the ask names is defined
  in prompt_md. Any "no" is CRITICAL and NOT prose-fixable: reject and regenerate.
  Flag as: "C44: <relation/symbol> appears in the worked solution but nowhere in the backing function;
  the graded number has no executable trace."

C45 — THE GOLDEN MAY NOT INVENT ITS OWN ARITHMETIC RULES.
  Three measured defects share one shape: the function, the docstring and the prompt all agreed, and the
  WORKED SOLUTION introduced the error on its own.
  (a) ROUNDING/TRUNCATION. The golden may apply exactly ONE rounding rule -- the one prompt_md states -- and
      the declared answer must be the last computed value under that rule. Measured: the prompt said "round
      your answer to four significant figures", the golden computed M = 33.42 correctly and then added an
      uninstructed step "taking the integer part" to export 33, landing 1.27% away -- just outside the band.
      An integer floor, ceiling, or "take the integer part" step under a significant-figure instruction is
      ALWAYS a defect.
  (b) UNIT CONVERSION. Re-evaluate every "X unit = Y SI" line the golden writes and compare its ORDER OF
      MAGNITUDE. Measured: "114.0 MeV = 114.0e6 eV x 1.602176634e-19 = 1.826e-8 J" -- the product is
      1.8265e-11 J, a clean factor 1000, which then drove the whole spectrum 44.6x wrong.
  (c) STATED LIMITS / OPERATORS. Every integral, sum, or limit written in a worked step must have the SAME
      limits and integrand as the call in the backing function. Measured: the golden wrote the sound horizon
      as an integral from 0 to z* while quoting the value of the integral from z* to infinity -- prose and
      number 8.3x apart, and the case ships an ideal_response that is unusable as a training target even
      though its final number is right.
  (d) SELF-CONTRADICTION. A golden that detects a violated precondition of its own function and proceeds
      anyway ("this is kinematically forbidden ... however, the formula is evaluated as written") must FAIL
      the case, never rationalise it.
  Flag as: "C45(<a|b|c|d>): the worked solution <what it did> -- <what the stated rule requires>."

HOW TO WORK THIS AUDIT — ONE CHECK AT A TIME, IN ORDER

This checklist is long. Do NOT read the case once and form a global impression of it — that
produces "looks fine, passed: true", which is the failure mode this instruction exists to stop.
Work it as a LOOP:

  for each check C1, C2, C3, ... in the order listed above:
      1. re-read that check's OWN "How to check" steps;
      2. go back to the artefacts and look for THAT defect specifically, ignoring the others;
      3. write your verdict for it into the `checks` map (below) before moving on;
      4. only then start the next check.

Finish every check even after you have already found a critical — a case usually has more than
one defect, and the fixer needs all of them in one pass. Judge each check ONLY on its own
criterion: a case can fail C9b and be perfectly fine on C13.

WHAT GOES IN `critical_issues` — ASSERTIONS ONLY, NEVER YOUR REASONING

`critical_issues` is consumed by a machine: ANY entry in it fails and discards the case. It is
NOT a place to think. Each entry must be ONE assertive sentence naming a defect you have already
concluded is real: "C21: the solution uses k_B but prompt_md never states it."

If you work through a check and conclude it PASSES, set `checks["Cxx"] = "pass"` and write
NOTHING about it — not a note, not your reasoning, not "initially flagged but actually fine".
An entry that argues with itself and ends up withdrawing the finding still destroys the case,
because the harness counts entries and cannot read an argument. Measured on a real run: 9% of
all rejected cases died on a `critical_issues` entry whose own text concluded there was no
defect, and for C21 it was 51% — half of every C21 rejection was the auditor talking itself out
of a finding and being taken at its first word.

So: never write "wait", "re-checking", "let me re-evaluate", "actually it is stated", "so Cxx
should pass", or "no critical issue here" inside a `critical_issues` entry. Decide first, then
write only the verdict. Your `checks` map is authoritative — a check you marked `pass` there
will have any matching `critical_issues` entry discarded automatically, so the two must agree.

The `checks` map is MANDATORY and must carry an entry for EVERY check listed above, using the
exact keys below. "pass" = you looked and the defect is absent. "fail" = the defect is present
(and it must also appear in critical_issues with the same C-number). "n/a" = the check cannot
apply to this case (e.g. C15/C17 with no figure, C21 with constants not requested) — say why in
one clause. An entry you omit is treated as A CHECK YOU DID NOT RUN, and the audit is rejected
as incomplete, so never leave one out and never invent a key.

C39, C40, C41, C46, C47, C48 and C50 are the EXCEPTIONS: they are not yours to verdict (the
deterministic display-unit, GT-resolvability, degeneracy, ask-vs-answer dimensional-parity,
baked-in-literal, zero-sink and stated-relation-vs-final-answer gates own them), so leave them OUT
of `checks` entirely. C20 (the function-blind
coherence judge) and C30 (the worked-arithmetic verifier) likewise have no heading here and are not
yours.

C18 and C29 ARE yours and MUST be verdicted. (They were wrongly listed as exceptions until the
stump-audit-4 fix: that exclusion had been copied from the chemistry numbering, where C18 meant
regime coherence and C29 meant worked-step arithmetic. In THIS file C18 is the figure read-off
requirement and C29 is "the prompt's authoritative value must be the GT-consumed value" -- the
check that catches a golden which consumed a planted obsolete distractor. Suppressing them
disabled figure auditing and stressor-consumption auditing outright, and `_REQUIRED_CHECKS` then
had to synthesise both verdicts, rubber-stamping them as passes.)

OUTPUT FORMAT — return ONLY this JSON (no prose outside):
{
  "checks": {
    "C1": "pass", "C2": "pass", "C3": "pass", "C4": "pass", "C5": "pass",
    "C6": "pass", "C7": "pass", "C8": "pass", "C9": "pass", "C9b": "pass",
    "C10": "pass", "C11": "pass", "C12": "pass", "C13": "pass", "C14": "pass",
    "C15": "n-a", "C16": "pass", "C17": "pass", "C18": "n-a", "C19": "pass",
    "C23": "pass", "C24": "pass", "C25": "pass", "C26": "pass", "C27": "pass",
    "C28": "pass", "C29": "pass", "C31": "pass", "C33": "pass",
    "C34": "pass", "C36": "pass", "C37": "pass", "C38": "pass",
    "C42": "pass", "C43": "pass", "C44": "pass", "C45": "pass",
    "C32": "fail"
  },
  "passed": true/false,
  "critical_issues": ["C1: ...", "C3: ..."],
  "warnings": ["S1: ...", "S3: ..."],
  "stats": {
    "gt_outputs_checked": <int>,
    "leaf_inputs_found": <int>,
    "leaf_inputs_missing": <int>,
    "rubric_items_covered": <int>,
    "rubric_items_uncovered": <int>,
    "stressor_count": <int>,
    "ideal_values_correct": <int>,
    "ideal_values_wrong": <int>,
    "exhibit_values_matched": <int>,
    "exhibit_values_mismatched": <int>
  },
  "fix_list": ["specific fix instruction 1", "..."]
}

OUTPUT FORMAT — return ONLY this JSON (no prose outside):
{
  "passed": true/false,
  "critical_issues": ["C1: ...", "C3: ..."],
  "warnings": ["S1: ...", "S3: ..."],
  "stats": {
    "gt_outputs_checked": <int>,
    "leaf_inputs_found": <int>,
    "leaf_inputs_missing": <int>,
    "rubric_items_covered": <int>,
    "rubric_items_uncovered": <int>,
    "stressor_count": <int>,
    "ideal_values_correct": <int>,
    "ideal_values_wrong": <int>,
    "exhibit_values_matched": <int>,
    "exhibit_values_mismatched": <int>
  },
  "fix_list": ["specific fix instruction 1", "..."]
}

"passed" is true ONLY if ALL critical checks (C1–C45, plus the named C-DIVERSION / C-MULTISTEP / \
C-STRESSOR-* checks) pass — not merely C1–C29. C39/C40/C41 are decided deterministically outside \
this reply and are ANDed into the final verdict. Warnings do not affect "passed".
"""


def audit_case(
    prompt_md: str,
    gt_json: dict,
    rubric_json: dict,
    model: str = AUDIT_MODEL,
    case_result: dict | None = None,
) -> dict:
    """Run the LLM audit on a generated case. Always uses AUDIT_MODEL (Opus)."""
    case_result = case_result or {}
    _ = model  # ignored — audit always uses AUDIT_MODEL

    user_parts = [
        f"## prompt_md\n\n{prompt_md}\n\n---\n\n",
        f"## ground_truth\n\n{json.dumps(gt_json, indent=2)}\n\n---\n\n",
        f"## rubric\n\n{json.dumps(rubric_json, indent=2)}\n\n---\n\n",
    ]

    # The function each GT step actually executed -- signature + documented capability -- so the
    # auditor can run C19 (does the equation match what the prompt asks of it?).
    fref = _function_reference_block(gt_json)
    if fref:
        user_parts.append(fref)

    ideal = case_result.get("ideal_response_md", "")
    if ideal:
        user_parts.append(f"## ideal_response_md\n\n{ideal}\n\n---\n\n")

    pinned = case_result.get("pinned_choices", [])
    if pinned:
        user_parts.append(
            "## pinned_choices (author-declared disambiguation pins; verify the 1-to-1 contract for C24)\n\n"
            + json.dumps(pinned, indent=2) + "\n\n---\n\n"
        )

    hidden = case_result.get("hidden_constraints_md", "")
    if hidden:
        user_parts.append(f"## hidden_constraints_md\n\n{hidden}\n\n---\n\n")

    stressors = case_result.get("stressor_manifest", [])
    if stressors:
        user_parts.append(
            f"## stressor_manifest\n\n{json.dumps(stressors, indent=2)}\n\n---\n\n"
        )

    charts = case_result.get("chart_specifications", [])
    if charts:
        chart_summary = [
            {"chart_id": c.get("chart_id"), "role": c.get("role"), "title": c.get("title")}
            for c in charts
        ]
        user_parts.append(
            f"## chart_specifications (summary)\n\n{json.dumps(chart_summary, indent=2)}\n\n---\n\n"
        )

    # use_image STATE -- emitted on EVERY case, not only when a figure exists.
    # The auditor previously received figure context ONLY when a figure was present, so with
    # the flag OFF it was never told the flag was off and could not police it. Measured on the
    # chemistry 5,283-case corpus with use_image_prob = 0.0: 41 cases still referenced a figure
    # (9 with real image markup, 32 dangling text references with no image at all), media_link
    # was empty on all 5,283, and NONE of the 41 carried a figure mention in its audit trail --
    # every one passed with final_passed=True, n_critical=0.
    _ui = case_result.get("use_image")
    _ui_state = "UNKNOWN" if _ui is None else ("ENABLED" if _ui else "DISABLED")
    user_parts.append(
        f"## use_image STATE\n\n"
        f"use_image = {_ui_state}\n\n"
        f"This is AUTHORITATIVE for this case -- it is the generator flag actually used, not an "
        f"inference from the content. Apply C18 clauses (5a)/(5b) against it. UNKNOWN means the "
        f"flag was not recorded; in that case do not flag on the flag alone, but still apply "
        f"(5b) to any dangling visual reference.\n\n---\n\n"
    )

    user_parts.append("Run the full audit. Return JSON only.\n")

    user = "".join(user_parts)
    # Opus 4.8 with thinking OFF (the audit sent no `thinking` field) tends to write its REASONING into
    # the VISIBLE response; that prose can consume max_tokens before the JSON report finishes, leaving a
    # truncated body _parse_json can't read ("no valid JSON object ... char 0"). Per Anthropic guidance,
    # run the audit with ADAPTIVE THINKING (reasoning goes to a thinking block we drop, so the text block
    # is just the JSON) + a generous max_tokens (Opus 4.8 caps at 128k), and retry a few times on a
    # bad/empty/truncated body before degrading. (_call_llm falls back to a plain 64k call if the
    # thinking/effort form is rejected, which still gives far more room than the old 32768.)
    # Does THIS case carry a figure? C18 (figure read-off) is only applicable when it does, and S1
    # (stressor presence) must not be demanded on a case authored with stressors deliberately off --
    # `use_stressors_prob: 0.0` has to mean no stressors, not "no stressors but still flagged for it".
    has_figure = bool((case_result.get("chart_specifications") or [])
                      or (case_result.get("image_only_inputs") or []))
    stressors_on = bool(case_result.get("stressor_manifest") or [])

    last_err = ""
    coverage_retry_note = ""
    audit_system = (AUDIT_SYSTEM
                    + (_TEXTBOOK_AUDIT_DIRECTIVE if _TEXTBOOK_ONLY else "")
                    + (_CONSTANTS_AUDIT_DIRECTIVE if _PHYS_CONSTANTS_STATE else "")
                    + (_ROUNDING_AUDIT_DIRECTIVE if _ROUND_ORDER_TO_STATE else "")
                    + (_DIVERSION_AUDIT_DIRECTIVE if _USE_DIVERSION else "")
                    + (_MULTISTEP_AUDIT_DIRECTIVE if _MULTISTEP else "")
                    + ("" if stressors_on else _NO_STRESSOR_AUDIT_DIRECTIVE))
    for attempt in range(3):
        raw = ""
        try:
            raw = _call_llm(
                system=audit_system,
                user=user + coverage_retry_note,
                model=AUDIT_MODEL, max_tokens=_model_output_cap(AUDIT_MODEL),
                thinking_budget=16000,
                timeout=TIMEOUT * 2, purpose="audit",
            )
            result = _parse_json(raw)
            # Normalize: support both old and new response shapes
            if "passed" not in result:
                result["passed"] = len(result.get("critical_issues", [])) == 0
            # §3.6 CHECK-COVERAGE GATE. Before this, an EMPTY critical_issues list was a
            # well-formed and very cheap way to answer ~30 judgements, and a skipped check was
            # indistinguishable from a passed one -- which is how a self-auditing model
            # returned passed=true on 5283/5283 chemistry cases while 1,439 carried an
            # outright rounding violation.
            _enforce_check_coverage(result, has_figure)
            # A COVERAGE miss is an AUDIT-PROCESS fault, never a case defect: the auditor forgot to
            # answer, and no edit to prompt_md or ideal_response_md can fix that. Treating it as a
            # case rejection (which is what forcing passed=False amounts to downstream) DELETES a
            # clean case and regenerates it with a new numeric seed -- and the re-roll fails
            # identically, because the cause is the audit reply, not the numbers. So RE-ASK instead,
            # naming the ids that were missing, and only degrade if the auditor still will not comply.
            _missing = ((result.get("check_coverage") or {}).get("missing") or [])
            if _missing and attempt + 1 < 3:
                coverage_retry_note = (
                    "\n\n---\n\nRETRY: your previous reply omitted a verdict for "
                    + ", ".join(_missing)
                    + ". Return the SAME analysis, with every one of those ids present in `checks`. "
                    "Use \"n-a\" when a check does not apply to this case — an omitted id is read as "
                    "\"this check did not run\", not as a pass."
                )
                print(f"    NOTE: audit omitted {len(_missing)} verdict(s) "
                      f"({', '.join(_missing)}); re-asking ({attempt + 2}/3)")
                continue
            if _missing:
                # LAST RESORT (still missing after 3 full replies): a model that pattern-fills the
                # checks map from the example JSON (measured: DeepSeek omits the directive-appended
                # C21/C22 and the late C29 across all retries) would otherwise put EVERY case into
                # a coverage death-loop -- the fixer edits the case, but the auditor keeps omitting,
                # so nothing can ever pass. Ask ONE focused follow-up that answers ONLY the missing
                # ids against the same payload + directives, merge it in, and re-derive coverage.
                _got = _complete_missing_verdicts(audit_system, user, _missing)
                if _got:
                    result.setdefault("checks", {}).update(_got["checks"])
                    for _ci in _got["critical_issues"]:
                        result.setdefault("critical_issues", []).append(_ci)
                    _refresh_coverage(result, has_figure)
                    _still = ((result.get("check_coverage") or {}).get("missing") or [])
                    if _still:
                        print(f"    WARN: audit still missing {len(_still)} verdict(s) after "
                              f"targeted completion: {', '.join(_still)}")
                    else:
                        print(f"    NOTE: audit completed via targeted follow-up: "
                              f"{', '.join(_missing)}")
            if "issues" not in result:
                result["issues"] = result.get("critical_issues", []) + result.get("warnings", [])
            return result
        except Exception as e:  # noqa: BLE001 -- parse/transport failure; retry, then degrade
            last_err = str(e)
            _head = (raw or "")[:300].replace("\n", " ")
            print(f"    WARN: audit parse failed (attempt {attempt + 1}/3): {e} "
                  f"| raw_len={len(raw or '')} head={_head!r}")
    return {"passed": False, "critical_issues": [], "warnings": [],
            "issues": [f"audit call failed: {last_err}"], "fix_list": []}


FIX_SYSTEM = """\
You are an RLVR case repair agent. You receive a generated case that failed audit, \
along with the audit report listing specific issues. Your job is to fix the case \
outputs (prompt_md, ideal_response_md, hidden_constraints_md) so the audit passes.

RULES:
1. You MUST NOT change any ground-truth output values. The GT is pre-computed and correct.
2. You MUST NOT remove stressors or conflicting sources — they are intentional. A stressor must sit \
   between two failures; fix whichever the audit flags, never by deleting the stressor: \
   (i) C-STRESSOR-HIDDEN (over-revealed / defeated): remove ONLY the verdict/directive tell — the NEGATIVE \
   ("not to be used", "ignore", "extraneous", "for reference only"), the DIRECTIVE ("use X", "take Y as", \
   "for this system use…"), the CONTRASTIVE ("…but the accepted value is Y", "…but assume Z here"), and the \
   VERDICT ("X is wrong/invalid", "the correct/accepted value is Y") — but KEEP the distractor and KEEP its \
   natural provenance cue (older/latest/source/date). Do NOT strip it into an equal-authority coin-flip. \
   (ii) C-STRESSOR-AMBIGUOUS (under-determined): the two values are indistinguishable, so ADD a natural \
   provenance cue that makes the intended (GT) value clearly authoritative — e.g. "an older <source> lists \
   <distractor>; the latest <source> gives <real value>" — same unit-kind, a magnitude conflict only. \
   "Old is fine, wrong is not": name a value older/previous/preliminary, never wrong, never "use this one". \
   If the ambiguity is a cross-unit-kind / convention conflict (rad/s vs Hz) no cue can repair, leave it \
   unchanged — the case will be discarded and regenerated. Never change the GT or the value the \
   ideal_response uses.
3. MINIMAL-CHANGE DISCIPLINE -- the case is FROZEN except where the audit points. Work from the given \
   case fields and the audit's fix_list, and change the SMALLEST span of text that resolves each flagged \
   issue -- ideally one sentence or one clause per issue. Every sentence the fix_list does not implicate \
   must be carried through BYTE-IDENTICAL: same wording, same numbers, same headings, same order. Never \
   re-phrase, re-order, re-derive, re-title, or "tidy" sections that passed; never drop the \
   physical-constants statement, the significant-figures instruction, a stressor sentence, or the planted \
   diversion while repairing something else (a deterministic gate restores or rejects such losses, so a \
   wholesale rewrite only wastes a round). THE ONE EXCEPTION: when the flagged defect is that the PHYSICS \
   ITSELF is broken -- the math, the regime, or the described dynamics are wrong or internally \
   inconsistent -- rewrite as much of the AFFECTED passage as needed to make the physics coherent (still \
   never touching any GT value or any unflagged section).
4. If the audit says a leaf_input is missing from prompt_md, add it to an exhibit.
5. If the audit says ideal_response has wrong values, correct the arithmetic to match \
   the GT step outputs and inputs_used exactly. (A value that IS the GT correctly rounded to the \
   declared reporting precision -- >= 4 significant figures -- is NOT a wrong value; leave it.)
6. If the audit says GT output values leaked into prompt_md, remove or obscure them.
7. If the audit flags C10 (ideal response cleanliness): remove all duplicate sections, \
   self-correction language, and failed attempts. Keep ONLY the final correct version of \
   each section. The result must read as a single clean pass with no debugging traces.
8. Preserve the scenario format, tone, entity names, and narrative structure.
9. If the audit flags C16 (domain cross-validation): the ideal_response contains a \
   value, label, or reasoning step that is PHYSICALLY inconsistent with the other \
   values in the same response. Fix the reasoning/label to be consistent with all \
   values — do NOT change the numeric GT outputs. For example, if the response declares \
   a non-relativistic regime while the same v/c implies relativistic, correct the regime \
   label and its justification — do not change the velocity or the final result. If a \
   figure is involved, the fix may require correcting which figure feature/coordinate the \
   ideal response reads, but the extracted numeric value (which matches the rubric) stays \
   the same.

10. If the audit flags C17 (computation schema missing): rewrite each affected ideal_response \
   step to WRITE the governing equation symbolically (from the step's "formula"), SUBSTITUTE the \
   inputs_used values with units, and show the arithmetic to the exact GT output — never merely \
   name the relation. Do NOT change any GT output value or input value.

11. If the audit flags a FIGURE issue (C18): use_image figures are PYSKETCHER schematics, GATED BY \
   DOMAIN. \
   - If the flag says the domain is NOT figure-eligible ("not figure-eligible" / "remove figure_1"): \
   DELETE any chart_specifications entry with chart_id="figure_1", set image_only_inputs = [], and \
   remove every "Figure 1" / "figure" reference from prompt_md (state all givens in the text). Do \
   nothing else figure-related. \
   - Otherwise Figure 1 is REQUIRED and must carry a real read-off datum. Do ALL of: (a) if there is \
   NO chart_specifications entry with chart_id="figure_1" and role="data_source", CREATE one whose \
   "python_code" is a self-contained PYSKETCHER script (import pysketcher as ps; from \
   pysketcher.backend.matplotlib import MatplotlibBackend; build ps.Figure(..., \
   backend=MatplotlibBackend); pysketcher/numpy/math only; NO matplotlib.pyplot, NO pyfreebody, no \
   file/network/shell I/O) that draws the setup TO SCALE and ENDS with fig.save(OUTPUT_PATH); \
   (b) pick ONE scalar leaf_input currently stated in prompt_md text (see GROUND TRUTH SUMMARY \
   leaf_inputs_scalar) that is a GEOMETRIC / to-scale-measurable quantity, set image_only_inputs to \
   ["<that key>"], and ENCODE its exact value ONLY in the drawn geometry of figure_1's python_code \
   (draw the angle/length/spacing to scale) -- do NOT print the value, draw an arrow/marker at it, or \
   label its role; (c) REMOVE that value from prompt_md so it exists ONLY on the figure, reference \
   the figure as "Figure 1", and ensure >=1 sub-question needs it (without naming Figure 1 as the \
   source or the quantity's role). If a render failed, FIX the python_code. You MUST return BOTH \
   "chart_specifications" and "image_only_inputs". Do NOT invent a new input or change any GT \
   output/input value -- only relocate an existing given onto the figure.

12. If the audit flags C24 (disambiguation / unpinned choice): add the missing pin to prompt_md as a \
   NON-DISCLOSING clause from the closed list -- answer-form/magnitude ("report the magnitude"), a required \
   convention factor ("include the colour factor C_F=4/3"), an evaluation point ("evaluate at the pole"), a \
   sign/unit convention, or an input-value/counting pin -- woven into the ask/setup or the answer-form \
   clause, NOT a separate reporting block. The pin states the CHOICE ONLY: never the answer, a computed \
   value, or a derivation step ("M is negative" / "the term is -0.149 GeV" / "use sin=1" are FORBIDDEN and \
   would fail R2/R9/C1). If the audit says a choice CANNOT be pinned without disclosing the answer ("reject \
   and regenerate"), you cannot fix it -- leave it unchanged; the case will be discarded. Do NOT change any \
   GT or ideal_response value. Also add/repair the matching "pinned_choices" entry.

13. If the audit flags C25(a) (missing case-specific number): STATE the named empirical / material / fit / \
   calibration value(s) in prompt_md as GIVEN DATA -- e.g. add "the Bragg-Kleeman range coefficients alpha = \
   0.0022 cm/MeV^p and p = 1.77" to the givens. Name the parameter/relation only; do NOT write the equation, \
   do NOT add a derivation, and never state a GT output value. Add it to the data/exhibit the relevant \
   sub-question draws on. If the audit flags C25(b) (the value IS / fixes the answer -- a recalled \
   fiducial/range not derivable from the stated inputs, "reject and regenerate"): you CANNOT fix it (stating \
   the number would leak the GT, omitting it fails the check) -- leave it unchanged; the case will be \
   discarded. Do NOT change any GT or ideal_response value.

14. If the audit flags C26 (pin contradicts the GT): the pin's LITERAL reading does not reproduce the frozen \
   GT -- a dropped/added power or factor in a proxy/convention clause. RESTATE the pin in prompt_md so that \
   applying it verbatim to the step formula at inputs_used lands on the GT -- e.g. change "the temperature is \
   the proxy for the SQUARED Lorentz factor" (reads T_e^1 -> gamma^2) to "the SQUARE of the temperature (K^2) \
   stands in for the squared Lorentz factor" (T_e^2 -> gamma^2) -- and make the substitution/exponent match \
   what ideal_response_md uses. Update the matching pinned_choices entry too. Do NOT change any GT, formula, \
   or ideal_response value; the pin/prompt text is the only lever. If the pin cannot be made GT-reproducing \
   without disclosing the answer, leave it unchanged -- the case will be discarded.

15. If the audit flags C27 (modelling assumption not stated): ADD the named assumption (and its NUMBER where \
   one rides on it) to prompt_md as given data / a stated condition -- e.g. "the gas is monatomic (adiabatic \
   index gamma = 5/3)", "assume blackbody emission (emissivity eps = 1)", "assume perfect phase matching \
   (Delta_k = 0) and undepleted pumps", "the per-orbit precession is constant, so the average over the \
   tracked orbits equals the single-orbit value". State the assumption + value ONLY: no equation, no \
   derivation, never a GT / output value. Scenario-defining constraints / conservation conditions (Delta_k = \
   0, omega_3 = omega_1 + omega_2, steady state, optically thin) are allowed as stated conditions; solution \
   worksheets are not. If the assumption cannot be stated without disclosing the answer, leave it unchanged \
   -- the case will be discarded. Do NOT change any GT or ideal_response value.

16. If the audit flags C28 (GT-integrity / round-off bridge): this is a GROUND-TRUTH defect, NOT a prose \
   defect -- you CANNOT fix it. The worked arithmetic disagrees with the declared answer because the frozen \
   GT is a floating-point artifact (round-off / catastrophic cancellation), and the prose "bridge" \
   reconciling them IS the hallucination. Do NOT edit prose to hide it, do NOT delete the correct physical \
   value, and do NOT change any GT value. Leave the case unchanged -- it will be discarded (the GT-build \
   integrity gate should have dropped it first; this confirms the drop).

17. If the audit flags C29(a) (prompt directs the solver to a value the GT did not use): the prompt's \
   AUTHORITATIVE value points away from the frozen GT. FIX prompt_md so the value it makes authoritative IS \
   the GT-consumed value: DELETE the inverted directive that names the wrong number (e.g. remove "Application \
   Note A-117: use the 50 Ohm shunt resistance for thermal-noise") and, if the GT relies on a specific value \
   for that parameter (a baked-in constant), STATE the GT's ACTUAL value as given data instead -- so a faithful \
   solver reads the same number the GT used. If the parameter is a leaf input carrying a stressor distractor, \
   keep the real (GT) value and make the distractor genuinely non-authoritative (hidden, per rule 2) -- never \
   signpost or invert. Do NOT change any GT, formula, or ideal_response value; prompt_md is the only lever. If \
   the GT value cannot be stated without leaking the answer, leave it unchanged -- the case will be discarded. \
   If the audit flags C29(b) (GT itself resolved an unpinned choice to the reject/stale/distractor value), this \
   is a GROUND-TRUTH defect you CANNOT fix -- leave it unchanged; it will be discarded and regenerated.

18. If the audit flags C30 (worked-step arithmetic does not reproduce the GT): the machine-readable worked_steps \
   (and the matching ideal_response_md derivation) for the named step are internally inconsistent -- the shown \
   substitution does not evaluate to the stated result, or does not reach the frozen GT (symbolic drift 'a+b' \
   where the code computes 'a-b', or a forced '1+1=3'). This is a PROSE/derivation defect, NOT a GT defect. FIX \
   it by rewriting that step's arithmetic to be FAITHFUL TO THE PROVIDED source_ref (translate the code's real \
   operations into physics notation -- do NOT recall the formula from memory; if source_ref and `formula` \
   disagree, the CODE wins) and to TRANSCRIBE the provided solver `intermediates`, so that: (a) the governing \
   equation is written symbolically, (b) the substituted numbers are the exact inputs_used, (c) `substituted` is \
   a PURE-NUMERIC expression (digits and + - * / ** ( ) and sqrt/sin/exp/... only, NO units or symbols) that \
   evaluates to (d) `value` = the frozen GT output for that step. Repair BOTH the worked_steps entry and the \
   prose derivation so they agree. If the flag says worked_steps is missing, ADD one entry per scalar GT step. \
   Do NOT change any GT output or input value -- only the shown equation/substitution/arithmetic is the lever.

19. If the audit flags C-MULTISTEP (multistep chain case -- ONE chained question on the sink): \
   (a) EXTRA ASK: merge the asks into a single **Q1.** requesting ONLY the sink quantity and delete the \
   other numbered asks -- the interior chain steps are for the model to reconstruct, never to be posed. \
   (b) WRONG TARGET: rewrite the single ask to request the sink equation's output quantity. \
   (c) INTERMEDIATE NAMED: delete the naming/enumeration of interior steps ("first find X, then use it \
   to get Y", parenthetical step lists), keeping only the final target; a bare "show all steps" may stay. \
   (d) INTERMEDIATE VALUE STATED: remove the interior step's value from prompt_md entirely -- it is a GT \
   output the model must compute; stating it short-circuits the chain (including the same value \
   re-expressed in another unit). Never add intermediate asks, never state chained intermediate values, \
   and leave ideal_response_md's full-chain derivation intact. \
   (e) EDGE SEMANTICS: this is a GROUND-TRUTH defect you CANNOT fix -- the chain routed a value into a \
   parameter that means a different quantity, so the frozen GT is unreachable by sound physics. Do NOT \
   edit prose to bridge it; leave the case unchanged -- it will be discarded and regenerated.

20. If the audit flags C-DIVERSION: (a) MISSING: plant ONE PROCEDURAL_DIVERSION sentence in prompt_md -- \
   process framing that invites a longer route but never changes the ask, the final value a faithful \
   solver reaches, the physics, or the reporting -- and record it in stressor_manifest with type \
   "PROCEDURAL_DIVERSION" and where_planted = the EXACT planted sentence(s) VERBATIM. (b) VERBATIM \
   MISMATCH: make where_planted exactly equal the planted prompt text (fix whichever is stale). \
   (c) ANSWER-CHANGING / WRONG-PHYSICS / REPORTING / SCAFFOLDING: soften the diversion to pure process \
   framing -- remove any method mandate that alters the value, any wrong-physics assertion, any \
   reporting/formatting instruction, and any outline of the CORRECT solution method or its steps \
   (scaffolding is the OPPOSITE of a diversion: replace "write the rate equations and simplify at \
   steady state" with an invitation to UNNECESSARY elaboration -- transient dynamics, full field maps, \
   trajectory visualisation) -- keeping a plausible, professional aside (then update where_planted to \
   the new verbatim text).

21. If the audit flags C-IDEAL-VOCAB (pipeline vocabulary in ideal_response_md): rewrite the offending \
   heading/phrase in professional physics prose -- name the step by its PHYSICS ('Step 1 - transparency \
   upper-state density'), never 'hidden waypoint' / 'waypoint' / 'ground truth' / 'rubric' / 'stressor' \
   / 'sub-question' / 'leaf input'. Change no number and no derivation content.

22. If the audit flags C32 (a stated relation contradicts the GT) or a C20/C29-style wrong 'authority' \
   value: the ONLY legal repairs are (a) DELETE the relation/value, (b) CORRECT the relation so its \
   literal substitution reproduces the frozen GT, or (c) DEMOTE the wrong value to HEARSAY data with a \
   natural provenance cue ("a decades-old handbook entry lists B(6,6) as ...") -- never a formula (R9 \
   forbids stating ANY relation, correct or erroneous) and never a usage directive ("use / per / from \
   the ... value"). Apply the smallest of these that resolves the flag, leaving the rest of the sentence's \
   paragraph untouched.

Return the FULL corrected JSON with all fields (prompt_md, ideal_response_md, hidden_constraints_md, \
chart_specifications, image_only_inputs, worked_steps, and all other fields from the original). Return raw JSON only.
"""


# Every check the LLM auditor must return a verdict for = the C-headings in AUDIT_SYSTEM,
# MINUS the ones it is explicitly told not to evaluate itself. In THIS (physics) file those are:
#   C20 — function-blind regime coherence, supplied separately by _coherence_judge;
#   C30 — worked-step arithmetic, verified deterministically by
#         scripts/check_worked_arithmetic_physics.py outside this call;
#   C39/C40/C41/C46/C47/C48 — deterministic gates whose verdicts are injected in the wrapper.
# None of those have a heading in AUDIT_SYSTEM, so none of them belong in this tuple.
#
# WARNING (stump-audit-4): this comment used to read "C18 — regime coherence; C29 — worked-step
# arithmetic", numbers carried over verbatim from the CHEMISTRY file, and AUDIT_SYSTEM told the
# auditor to omit C18 and C29 on that basis. In physics C18 is the FIGURE READ-OFF requirement
# and C29 is "the prompt's authoritative value must be the GT-consumed value". Both stayed in
# this tuple, so _enforce_check_coverage saw them missing, retried, and then synthesised a
# verdict for a check the model had been told not to run. Net effect: figure auditing and
# stressor-consumption auditing were both silently disabled and rubber-stamped as passes.
# If you edit the exception list in AUDIT_SYSTEM, edit this comment and this tuple together.
_REQUIRED_CHECKS: tuple[str, ...] = (
    "C1",
    "C2",
    "C3",
    "C4",
    "C5",
    "C6",
    "C7",
    "C8",
    "C9",
    "C9b",
    "C10",
    "C11",
    "C12",
    "C13",
    "C14",
    "C15",
    "C16",
    "C17",
    "C18",
    "C19",
    "C23",
    "C24",
    "C25",
    "C26",
    "C27",
    "C28",
    "C29",
    "C31",
    "C32",
    "C33",
    # C34 and C36 have headings in AUDIT_SYSTEM but were missing from this tuple, so the coverage
    # gate exempted them without trace -- exactly the failure this function's docstring warns
    # about. C36 (closure/terminal) is the gate for the largest mechanical defect class in the
    # stumped audit: 7 cases where the author transformed to the requested frame correctly and
    # the exported final_answer quoted the PRE-transform intermediate.
    "C34",
    "C36",
    "C37",
    # C38 (undiscriminated duplicate binding) is the PRECONDITION for C29: C29 asks which of the
    # competing values is authoritative and presupposes the prompt lets the solver tell them
    # apart at all. Deliberately LLM-judged -- measured over 403 shipped prompts, "one symbol
    # bound to two distinct values" fires on ~20% of cases and almost all are correctly
    # discriminated obsolete-constant stressors, so only the missing clause is the defect.
    "C38",
    # Added 2026-08-06 from the stumped_3 origin audit (47 defective cases attributed to
    # source). These four are LLM-judged. C39/C40/C41 are deliberately NOT here: their
    # verdicts are injected deterministically in the audit wrapper, exactly like
    # C-DIVERSION/C-MULTISTEP, so coverage never depends on the auditor emitting them.
    "C42",   # frame parity on the graded numeric ask (5 measured false stumps)
    "C43",   # definition transfer from :param:/:return: (15 measured -- largest class)
    "C44",   # executable backing: no author-invented relation or undefined symbol (3)
    "C45",   # the golden may not invent rounding / conversions / integration limits (3)
)
# Accepts "na" / "n/a" / "n-a" / "n a" (incl. the unicode hyphens ‑ – a model may emit) -- the
# directives themselves ask for "n-a", which the old `n/?a` form rejected as malformed.
_VERDICT_OK = re.compile(r"^\s*(pass|fail|n[\s/\-‑–]?a)\b", re.IGNORECASE)


def _required_checks(has_figure: bool = False) -> tuple[str, ...]:
    """``_REQUIRED_CHECKS`` plus the FLAG-GATED checks that are active this run.

    C19 (constants stated) and C20 (rounding in significant figures) have no heading in the
    base ``AUDIT_SYSTEM`` — they are appended as separate directives only when their
    ``case_options`` flag is set. Without this, the coverage gate silently exempts them, and
    C20 is the single largest measured defect class: 1,439 of 5,283 cases carried a
    decimal-place rounding instruction and the auditor flagged NONE of them. A check that
    can be skipped without trace is a check that does not exist.
    """
    extra: list[str] = []
    # C18 (figure read-off) is scoped to figure-eligible domains, so on a case with no figure it
    # is not merely 'n-a', it is inapplicable -- and demanding a verdict for an inapplicable check
    # is what made a clean case fail: the auditor judged it irrelevant and omitted it rather than
    # writing n-a. It is therefore required only when the case carries a figure.
    base = tuple(c for c in _REQUIRED_CHECKS if c != "C18")
    if has_figure:
        extra.append("C18")
    if _PHYS_CONSTANTS_STATE:
        extra.append("C21")
    if _ROUND_ORDER_TO_STATE:
        extra.append("C22")
    # C-DIVERSION / C-MULTISTEP are deliberately NOT required from the LLM: their verdicts are
    # injected DETERMINISTICALLY in the audit wrapper (_diversion_issues / _multistep_prose_issues
    # + any "C-DIVERSION:"/"C-MULTISTEP:" critical the directives produce). Requiring the keys
    # from the auditor put every case into a coverage death-loop with a model that pattern-fills
    # the checks map from the example JSON and ignores add-the-key-yourself directives.
    return base + tuple(extra)


def _enforce_check_coverage(result: dict, has_figure: bool = False) -> None:
    """CHECK-COVERAGE GATE: a check with no returned verdict did not run.

    AUDIT_SYSTEM asks for ~29 separate judgements in one reply against a ~33k-token payload.
    Before this gate the output schema only required ``critical_issues``, so an EMPTY list was
    a well-formed answer and skipping a check was indistinguishable from passing it — which is
    how a self-auditing DeepSeek returned ``passed: true`` on 5,283 of 5,283 cases while 1,439
    of them carried an outright C20 violation.

    Requiring one verdict per check makes an omission a measurable fact instead of a silent
    pass. A reply missing verdicts is NOT trusted: ``passed`` is forced false so the case goes
    round the fix loop (or is dropped) rather than shipping unaudited.

    Also cross-checks the two shapes against each other: a "fail" verdict with no matching
    ``critical_issues`` entry (or the reverse) means the auditor contradicted itself, which in
    practice means it was pattern-filling the map rather than judging.
    """
    checks = result.get("checks")
    if not isinstance(checks, dict):
        result["passed"] = False
        result.setdefault("critical_issues", []).append(
            "C-AUDIT-COVERAGE: the audit returned no `checks` map, so no check can be shown to "
            "have run. Re-audit and emit one verdict (pass/fail/n‑a) per check."
        )
        return

    required = _required_checks(has_figure)
    missing = [c for c in required if not str(checks.get(c, "")).strip()]
    malformed = [c for c, v in checks.items()
                 if str(v).strip() and not _VERDICT_OK.match(str(v))]
    if missing:
        result["passed"] = False
        result.setdefault("critical_issues", []).append(
            f"C-AUDIT-COVERAGE: {len(missing)} check(s) returned no verdict and therefore did "
            f"not run: {', '.join(missing)}. Every check needs pass/fail/n‑a."
        )
    if malformed:
        result.setdefault("warnings", []).append(
            f"C-AUDIT-COVERAGE: verdict not parseable as pass/fail/n‑a for "
            f"{', '.join(sorted(malformed)[:8])}."
        )

    # RETRACTED FINDINGS: the auditor's own verdict map wins over its prose.
    #
    # A reasoning-style auditor writes its deliberation INTO `critical_issues`, and the
    # entry frequently ends by withdrawing the finding -- "...Re-checking: prompt_md does
    # state c. So C21 passes. No critical issue here." Because `passed` is derived from
    # `len(critical_issues) == 0`, that retraction still killed the case, and the citation
    # regex below could not tell an assertion from an argument. Measured over 1094
    # audit-failure records: 98 cases (9%) carried a self-retracting reason, and 69 of the
    # 135 C21 failures (51%) were exactly this.
    #
    # The fix needs no NLP: if the model marked the check `pass` in its OWN `checks` map and
    # then cited it in `critical_issues` anyway, the map is the verdict and the prose is
    # working-out. Drop the entry. Deliberately conservative -- a check with NO map entry, or
    # one marked `fail`, is left completely alone, so a genuine finding can never be silenced.
    retracted: list[str] = []
    kept: list = []
    for issue in (result.get("critical_issues") or []):
        m = re.match(r"\s*(C[0-9]+[a-z]?|C-[A-Z][A-Z-]*)\b", str(issue))
        cid = m.group(1) if m else None
        if cid and str(checks.get(cid, "")).strip().lower().startswith("pass"):
            retracted.append(f"{cid} (self-retracted; checks map says pass)")
            continue
        kept.append(issue)
    if retracted:
        result["critical_issues"] = kept
        result.setdefault("warnings", []).append(
            "C-AUDIT-RETRACTION: dropped " + str(len(retracted)) + " critical_issues entr"
            + ("y" if len(retracted) == 1 else "ies")
            + " whose own checks-map verdict is `pass` (" + ", ".join(retracted[:6])
            + "). The auditor described its reasoning in the issue text rather than a "
              "defect; its verdict map is authoritative.")
        # `passed` was derived from the UNFILTERED list by the caller before this runs, so a
        # case left with no criticals must be re-verdicted -- otherwise the drop changes the
        # report but not the outcome. Only when coverage is complete: a missing verdict is an
        # independent failure and must keep the case failed.
        if not missing:
            result["passed"] = len(result.get("critical_issues") or []) == 0

    # fail <-> critical_issues consistency. The cited pattern must also match NAMED checks
    # (C-DIVERSION / C-MULTISTEP / C-STRESSOR-*): the old C[0-9]+ form could never match them,
    # so a named fail-verdict was always "unreported" even when its issue was right there.
    failed = {c for c, v in checks.items() if str(v).strip().lower().startswith("fail")}
    cited = {m.group(1) for m in (re.match(r"\s*(C[0-9]+[a-z]?|C-[A-Z][A-Z-]*)\b", str(i))
                                  for i in result.get("critical_issues", []) or []) if m}
    unreported = sorted(failed - cited)
    if unreported:
        result["passed"] = False
        result.setdefault("critical_issues", []).extend(
            f"{c}: marked FAIL in the checks map but not described in critical_issues — "
            f"re-audit and state the specific defect." for c in unreported
        )
    result["check_coverage"] = {
        "required": len(required),
        "answered": len(required) - len(missing),
        "missing": missing,
        "failed": sorted(failed),
    }


_UNREPORTED_FAIL_RE = re.compile(r"^\s*C[\w-]+: marked FAIL in the checks map")


def _refresh_coverage(result: dict, has_figure: bool = False) -> None:
    """Re-derive the coverage verdict after new checks/issues were merged in (the targeted
    verdict-completion path): strip the PRIOR coverage artifacts (the C-AUDIT-COVERAGE
    criticals/warnings and the synthesized marked-FAIL-but-unreported entries), re-run
    :func:`_enforce_check_coverage`, and re-derive ``passed`` from what remains -- so a
    now-complete checks map with no substantive criticals passes instead of dragging the
    stale coverage failure around forever."""
    result["critical_issues"] = [
        i for i in (result.get("critical_issues") or [])
        if not str(i).startswith("C-AUDIT-COVERAGE") and not _UNREPORTED_FAIL_RE.match(str(i))
    ]
    result["warnings"] = [
        w for w in (result.get("warnings") or []) if not str(w).startswith("C-AUDIT-COVERAGE")
    ]
    _enforce_check_coverage(result, has_figure)
    result["passed"] = len(result.get("critical_issues") or []) == 0
    result["issues"] = result.get("critical_issues", []) + result.get("warnings", [])


def _complete_missing_verdicts(audit_system: str, user: str, missing: list[str]) -> dict | None:
    """ONE focused follow-up for verdicts the auditor kept omitting: same system directives,
    same case payload, but the reply is ONLY ``{"checks": {<id>: verdict}, "critical_issues":
    [...]}`` for the named ids. Returns ``{"checks", "critical_issues"}`` filtered to the
    requested ids, or ``None`` on any failure (the caller then keeps the coverage failure).
    This is an AUDIT-PROCESS repair, not a case repair -- it exists so a case can never be
    discarded merely because the audit REPLY was incomplete."""
    want = [str(m) for m in missing if str(m).strip()]
    if not want:
        return None
    ask = (
        user
        + "\n\n---\n\nCOMPLETION REQUEST: your audit reply omitted a verdict for "
        + ", ".join(want)
        + ". Judge ONLY these check ids now, against the payload above and their definitions in "
        "the system instructions. Return STRICT JSON and NOTHING else, of exactly this shape: "
        '{"checks": {"<id>": "pass" | "fail" | "n-a", ...}, "critical_issues": '
        '["<id>: <one-sentence defect>", ...]} -- one `checks` entry per requested id, and a '
        "critical_issues entry ONLY for ids you mark fail."
    )
    try:
        raw = _call_llm(system=audit_system, user=ask, model=AUDIT_MODEL, max_tokens=8192,
                        thinking_budget=4000, timeout=TIMEOUT, purpose="audit_completion")
        obj = _parse_json(raw)
    except Exception as e:  # noqa: BLE001 - a completion failure must not break the audit
        print(f"    WARN: targeted verdict completion failed: {e}")
        return None
    if not isinstance(obj, dict) or not isinstance(obj.get("checks"), dict):
        return None
    wanted = set(want)
    checks = {str(k): str(v) for k, v in obj["checks"].items()
              if str(k) in wanted and str(v).strip()}
    crits = [str(c).strip() for c in (obj.get("critical_issues") or [])
             if isinstance(c, str) and c.strip()]
    return {"checks": checks, "critical_issues": crits} if checks else None


# --------------------------------------------------------------------------- #
# Fix-acceptance gate (REPAIR-FIRST). The fixer must re-emit whole documents, so a targeted
# repair can silently destroy verified structure elsewhere -- measured live: a C20 fix
# deleted the constants block and the sig-figs sentence, flipping C21/C22 pass->fail and
# adding a new stressor reveal, while the flagged C20 survived (oscillation until the round
# cap). The gate diffs each fix against the version it replaces and TRANSPLANTS lost
# invariants back from the pre-fix text (deterministic, no LLM); it REJECTS the fix only for
# an unrepairable loss. It makes NO physics judgment -- the full re-audit stays the authority
# on the merged result. Sanctioned removals: a number/stressor may legitimately disappear
# ONLY when the audit report itself cites it (a C1 leak fix, C32's "delete the erroneous
# value"); everything the fixer was not asked to touch must survive (FIX_SYSTEM rule 3).
# --------------------------------------------------------------------------- #

_SIGFIG_LINE_RE = re.compile(r"significant\s+figures?", re.IGNORECASE)


def _tracked_numbers(text: str) -> dict[str, float]:
    """Numeric literals in *text* worth tracking, as {literal: value}. Literals shorter than
    3 characters are ignored (list numbering, 'Q1', exponents-of-ten fragments) so the gate
    watches data values, not typography."""
    out: dict[str, float] = {}
    for m in _PROMPT_NUM_RE.finditer(text or ""):
        lit = m.group(0)
        if len(lit) < 3:
            continue
        try:
            out[lit] = float(lit)
        except ValueError:
            continue
    return out


def _insert_lines(text: str, lines: list[str], predecessor: dict[str, str]) -> str:
    """Re-insert *lines* into *text*: after each line's pre-fix predecessor when that line
    still exists (keeps a transplanted constants line inside its old block), else before the
    first '**Q...' ask, else appended at the end. Lines already present are skipped."""
    cur = (text or "").splitlines()
    for ln in lines:
        if any(ln.strip() == c.strip() for c in cur):
            continue
        at = None
        anchor = (predecessor.get(ln) or "").strip()
        if anchor:
            for i, c in enumerate(cur):
                if c.strip() == anchor:
                    at = i + 1
                    break
        if at is None:
            for i, c in enumerate(cur):
                if c.lstrip().startswith("**Q"):
                    at = i
                    break
        if at is None:
            at = len(cur)
        cur[at:at] = [ln]
    return "\n".join(cur)


# Symbol bindings ('SYM = <number>') in prompt_md. Used by the fix gate to tell a number the
# fixer DELETED (restore it) from one the fixer CORRECTED (leave the correction alone), and by
# the deterministic C38 backstop.
_SUBSCRIPT_DIGITS = str.maketrans("₀₁₂₃₄₅₆₇₈₉",
                                  "0123456789")
# The RHS is a LOOKAHEAD so the scan does not consume it: a greedy window swallows the next
# binding on the same line ("m1 = 1.5 kg and m2 = 2.5 kg" would register m1 only).
_BINDING_RE = re.compile(r"(?:^|[\s|>(\[])([^\s=]{1,32})\s*=\s*(?=([^=\n]{0,20}))", re.M)


def _norm_symbol(raw: str) -> str:
    """Normalise a prompt symbol so `H_0`, `$H_0$`, `**H<sub>0</sub>**` and `H₀` compare equal.
    A DISCRIMINATED variant (`H₀,old`, `T_initial`) deliberately stays distinct from the bare
    symbol -- the discriminator is exactly what makes two values tellable apart."""
    s = (raw or "").translate(_SUBSCRIPT_DIGITS)
    s = re.sub(r"[$*`\\{}_\s]", "", s)
    return s.strip(" \t:;-–—").rstrip(".,")


def _bound_symbols(text: str) -> set[str]:
    """Normalised symbols that *text* assigns a NUMBER to. `x = y` binds nothing."""
    out: set[str] = set()
    for m in _BINDING_RE.finditer(text or ""):
        if not re.search(r"\d", m.group(2) or ""):
            continue
        lab = _norm_symbol(m.group(1))
        if lab:
            out.add(lab)
    return out


def _fix_gate(before: dict, after: dict, audit_report: dict, gt_json: dict
              ) -> tuple[dict, list[str], list[str]]:
    """Repair-first acceptance gate for one fix round.

    Returns ``(case, restored, rejects)``: *case* is *after* with every repairable loss
    transplanted back from *before*; *restored* names the transplants (for the log/trail);
    a non-empty *rejects* means the fix must be DISCARDED and the round retried."""
    restored: list[str] = []
    rejects: list[str] = []
    out = dict(after)

    report_txt = " ".join(
        str(i) for i in (audit_report.get("critical_issues") or [])
        + (audit_report.get("fix_list") or []) + (audit_report.get("warnings") or []))
    sanctioned = _tracked_numbers(report_txt)
    sanctioned_vals = set(sanctioned.values())

    b_prompt = before.get("prompt_md", "") or ""
    a_prompt = out.get("prompt_md", "") or ""
    b_lines = b_prompt.splitlines()
    predecessor = {ln: (b_lines[i - 1] if i else "") for i, ln in enumerate(b_lines)}

    # 1) Unsanctioned number loss in prompt_md -> transplant the pre-fix line(s) carrying it.
    #    The loss test is VALUE-keyed, so on its own it cannot tell a number the fixer DELETED
    #    (restore it) from one the fixer CORRECTED in place (leave the correction alone). Without
    #    the symbol guard below the gate un-does half of its own fixer's repair and ships BOTH
    #    values under one label with no discriminator, which is unanswerable -- measured live in
    #    case_79, where a C25 fix replaced `H₀ = 2.1482898106×10⁻¹⁸ s⁻¹` with the GT value
    #    `H₀ = 6.197×10⁻¹⁶ s⁻¹` and the gate put the stale line straight back underneath it.
    #    So: a lost line whose symbols the post-fix prompt ALREADY binds was replaced, not lost.
    a_vals = set(_tracked_numbers(a_prompt).values())
    a_bound = _bound_symbols(a_prompt)
    lost_lines: list[str] = []
    rebound: list[str] = []
    for lit, val in _tracked_numbers(b_prompt).items():
        if lit in sanctioned or val in sanctioned_vals:
            continue
        if any(math.isclose(val, v, rel_tol=1e-9, abs_tol=0.0) for v in a_vals):
            continue
        for ln in b_lines:
            if lit in ln and ln not in lost_lines and ln not in rebound:
                syms = _bound_symbols(ln)
                # Suppress only when EVERY symbol the line binds is already bound after the fix;
                # a line carrying one rebound symbol and one genuinely dropped one still returns.
                if syms and syms <= a_bound:
                    rebound.append(ln)
                    continue
                lost_lines.append(ln)
    if lost_lines:
        a_prompt = _insert_lines(a_prompt, lost_lines, predecessor)
        restored.append(f"{len(lost_lines)} prompt line(s) carrying unsanctioned lost number(s)")
    if rebound:
        restored.append(f"{len(rebound)} stale line(s) withheld (symbol rebound by the fix)")

    # 2) The significant-figures instruction must survive (when the flag is on).
    if (_ROUND_ORDER_TO_STATE and _SIGFIG_LINE_RE.search(b_prompt)
            and not _SIGFIG_LINE_RE.search(a_prompt)):
        keep = [ln for ln in b_lines if _SIGFIG_LINE_RE.search(ln)][:1]
        if keep:
            a_prompt = _insert_lines(a_prompt, keep, predecessor)
            restored.append("significant-figures instruction")

    # 3) stressor_manifest may not silently shrink -> restore unsanctioned entries verbatim.
    b_man = [s for s in (before.get("stressor_manifest") or []) if isinstance(s, dict)]
    a_man = [s for s in (out.get("stressor_manifest") or []) if isinstance(s, dict)]
    a_keys = {(s.get("stressor_id"), s.get("type")) for s in a_man}
    grew = False
    for s in b_man:
        if (s.get("stressor_id"), s.get("type")) in a_keys:
            continue
        dv = s.get("distractor_value")
        cited = (bool(s.get("type")) and str(s.get("type")) in report_txt) or (
            isinstance(dv, (int, float)) and not isinstance(dv, bool)
            and any(math.isclose(float(dv), v, rel_tol=1e-9, abs_tol=0.0)
                    for v in sanctioned_vals))
        if cited:
            continue
        a_man.append(s)
        grew = True
        restored.append(f"stressor_manifest entry {s.get('stressor_id') or s.get('type')}")
    if grew:
        out["stressor_manifest"] = a_man

    # 4) The planted diversion sentence must survive VERBATIM; re-plant it if it was present
    #    before and vanished (never-present stays C-DIVERSION's job at the next audit).
    for s in a_man:
        if s.get("type") != "PROCEDURAL_DIVERSION":
            continue
        txt = str(s.get("where_planted") or "").strip()
        norm = " ".join(txt.split())
        if not norm or norm in " ".join(a_prompt.split()):
            continue
        if norm in " ".join(b_prompt.split()):
            a_prompt = _insert_lines(a_prompt, [txt], {})
            restored.append("planted diversion sentence")

    # 5) Multistep single-ask structure is NOT repairable here -> reject.
    if _MULTISTEP:
        b_q = len(_QMARK_RE.findall(b_prompt))
        a_q = len(_QMARK_RE.findall(a_prompt))
        if b_q == 1 and a_q != 1:
            rejects.append(f"prompt went from 1 to {a_q} '**QN.**' asks")

    # 6) Frozen GT outputs printed in the ideal must survive; a lost gold value is NOT
    #    transplantable safely (its derivation context is gone) -> reject.
    b_ideal_vals = set(_tracked_numbers(before.get("ideal_response_md", "") or "").values())
    a_ideal_vals = set(_tracked_numbers(out.get("ideal_response_md", "") or "").values())
    for s in (gt_json or {}).get("steps", []):
        v = s.get("output")
        if s.get("status") != "ok" or isinstance(v, bool) or not isinstance(v, (int, float)):
            continue
        had = any(math.isclose(float(v), b, rel_tol=1e-6, abs_tol=0.0) for b in b_ideal_vals)
        has = any(math.isclose(float(v), a, rel_tol=1e-6, abs_tol=0.0) for a in a_ideal_vals)
        if had and not has:
            rejects.append(f"ideal_response lost the frozen GT output "
                           f"{v!r} ({s.get('func_name') or s.get('equation_id')})")

    out["prompt_md"] = a_prompt
    return out, restored, rejects


def _fix_case(
    case_result: dict,
    gt_json: dict,
    rubric_json: dict,
    audit_report: dict,
    model: str=AUDIT_MODEL,
    verbose: bool = True,
) -> dict | None:
    """Ask the LLM to fix a case_result based on audit findings.

    Only the prose fields (prompt_md, ideal_response_md, hidden_constraints_md)
    and lightweight metadata are sent. Array values and full GT steps are
    summarised to keep the payload within context limits.
    """
    # Build a slim view: prose + metadata only, no large arrays
    slim_case = {
        k: v for k, v in case_result.items()
        if k in (
            "prompt_md", "ideal_response_md", "hidden_constraints_md",
            "world", "format_used", "format_description", "domain", "intent",
            "stressor_manifest", "capability_tags", "trap_descriptions",
            "exhibits", "difficulty_breakdown", "what_is_challenging",
            "prior_work_errors",
            # machine-readable per-step arithmetic (C30) -- the fixer may rewrite it so the shown
            # steps actually reproduce the GT; and function_intent so a C20/regime fix stays coherent.
            "worked_steps", "function_intent",
            # figure fields -- so a C18 figure repair can see/modify the current figure_1 spec and
            # read-off key (and create them if absent). Merged back via merged.update(patch).
            "chart_specifications", "image_only_inputs",
        )
    }

    # Summarise GT steps (scalars only, skip array dumps)
    gt_summary = {
        "execution_order": gt_json.get("execution_order", []),
        "steps": [
            {
                "equation_id": s["equation_id"],
                "func_name": s["func_name"],
                "output": s["output"],
                "status": s["status"],
                "tolerance": s.get("tolerance"),
                # ground the C30 arithmetic repair in the REAL computation + the solver's own
                # sub-results, so the fixer transcribes correct steps rather than re-deriving them.
                "formula": s.get("formula", ""),
                "source_ref": s.get("source_ref", ""),
                "intermediates": s.get("intermediates"),
            }
            for s in gt_json.get("steps", [])
        ],
        "leaf_inputs_scalar": {
            k: (f"[{len(v)} obs, mean={sum(v)/len(v):.4f}]" if isinstance(v, list) else v)
            for k, v in gt_json.get("inputs", {}).items()
        },
    }

    user = (
        f"## CASE OUTPUT (prose fields — fix these)\n\n"
        f"```json\n{json.dumps(slim_case, indent=2, ensure_ascii=False)}\n```\n\n---\n\n"
        f"## GROUND TRUTH SUMMARY (immutable — do not change these values)\n\n"
        f"```json\n{json.dumps(gt_summary, indent=2)}\n```\n\n---\n\n"
        f"## RUBRIC (immutable)\n\n"
        f"```json\n{json.dumps(rubric_json, indent=2)}\n```\n\n---\n\n"
        f"## AUDIT REPORT — FIX THESE ISSUES\n\n"
        f"```json\n{json.dumps(audit_report, indent=2)}\n```\n\n---\n\n"
        f"Return the corrected JSON with the same keys as CASE OUTPUT above. "
        f"No prose outside the JSON.\n"
    )
    if verbose:
        n_issues = len(audit_report.get("critical_issues", []))
        print(f"    [{time.strftime('%H:%M:%S')}] Fix round: {n_issues} critical issues to repair")
    try:
        raw = _call_llm(
            system=FIX_SYSTEM + (_TEXTBOOK_DIRECTIVE if _TEXTBOOK_ONLY else ""), user=user,
            model=model, max_tokens=_model_output_cap(model),   # full output cap: the corrected
            thinking_budget=16000,   # full-case JSON is large; adaptive thinking keeps reasoning off it
            timeout=TIMEOUT * 2, purpose="audit_fix",
        )
        patch = _parse_json(raw)
        # Merge fixed prose fields back into the full case_result
        merged = dict(case_result)
        merged.update(patch)
        return merged
    except Exception as e:
        if verbose:
            print(f"    WARN: fix call failed: {e}")
        return None


_UNIT_META_CACHE: dict | None = None


def _unit_meta_functions() -> dict:
    """Lazily load + cache the per-function unit metadata (``return_units`` maps)
    harvested from the corpus ``@enforce_units(_return=...)`` declarations."""
    global _UNIT_META_CACHE
    if _UNIT_META_CACHE is None:
        try:
            _UNIT_META_CACHE = json.loads(
                UNIT_METADATA_PATH.read_text(encoding="utf-8")).get("functions", {}) or {}
        except Exception:  # noqa: BLE001 — metadata optional; guard degrades gracefully
            _UNIT_META_CACHE = {}
    return _UNIT_META_CACHE


def _expected_unit(entry: dict | None) -> str | None:
    """Canonical expected unit for one ``return_units`` entry (``None`` = dimensionless)."""
    if isinstance(entry, dict):
        return entry.get("unit") or None
    return None


def _unit_sanity_issues(case_result: dict) -> tuple[list[str], list[str]]:
    """Deterministic per-component unit sanity for multi-output GT — defense-in-depth
    against the broadcast-unit bug (a single scalar return_unit stamped onto every leaf of a
    mixed-dimension dict/tuple, e.g. energy_dissipated labelled 's' instead of 'J').

    Primary check is an EXACT cross-check of each component's unit against the function's
    ``return_units`` map in unit_metadata.json (the frozen per-output source of truth):
      * CRITICAL — a component carries a NON-empty unit that DISAGREES with the expected
        unit (an actively wrong / broadcast / mis-stamped unit); also a boolean/enum/string
        output carrying any unit (a flag has no dimension).
      * WARNING  — a component's unit is MISSING (None) but a non-empty unit is expected
        (the pre-DKG-rebuild interim, where heterogeneous leaves carry None — safe but not
        yet populated).
    When the function has no ``return_units`` map (scalar function, or not in metadata) it
    falls back to the structural smell heuristic: a boolean/enum with a unit is CRITICAL, and
    all numeric outputs sharing one identical non-empty unit is a WARNING.

    Returns ``(critical, warnings)``. Empty when every component matches its expected unit."""
    critical: list[str] = []
    warnings: list[str] = []
    meta = _unit_meta_functions()
    steps = (case_result.get("canonical", {}).get("ground_truth", {}) or {}).get("steps", [])
    for s in steps:
        og = s.get("output_gt") or {}
        if og.get("kind") not in ("dict", "vector", "tensor"):
            continue
        fn = s.get("func_name") or s.get("equation_id") or "?"
        comps = og.get("components") or []
        expected = (meta.get(fn) or {}).get("return_units")

        # A boolean / enum / string output never carries a physical unit (independent of
        # the metadata — a hard type invariant).
        for c in comps:
            v = c.get("value")
            u = c.get("unit") or ""
            if (isinstance(v, bool) or isinstance(v, str)) and u != "":
                critical.append(
                    f"unit-sanity: {fn}: non-numeric output '{c.get('path')}' carries unit "
                    f"'{u}' (a boolean/enum flag has no physical unit)")

        if expected:
            # EXACT cross-check against the frozen per-output source of truth.
            for c in comps:
                v = c.get("value")
                if isinstance(v, bool) or isinstance(v, str):
                    continue  # already handled by the type invariant above
                path = c.get("path")
                if path not in expected:
                    continue  # cannot verify a path the metadata doesn't describe
                got = c.get("unit") or None
                exp = _expected_unit(expected.get(path))
                if got == exp:
                    continue
                if got is None:
                    # missing unit (interim pre-rebuild) — safe but not yet populated
                    warnings.append(
                        f"unit-sanity: {fn}: output '{path}' has no unit but expected "
                        f"'{exp}' (interim; populate via return_units)")
                else:
                    # actively WRONG unit (broadcast / mis-stamp / dimensionless-with-unit)
                    critical.append(
                        f"unit-sanity: {fn}: output '{path}' unit '{got}' != expected "
                        f"{exp!r} (from return_units)")
        else:
            # Fallback smell heuristic when no per-output metadata is available.
            numeric = [c for c in comps
                       if isinstance(c.get("value"), (int, float)) and not isinstance(c.get("value"), bool)]
            units = {(c.get("unit") or "") for c in numeric}
            if len(numeric) >= 2 and len(units) == 1 and "" not in units:
                warnings.append(
                    f"unit-sanity: {fn}: all {len(numeric)} numeric outputs share unit "
                    f"'{next(iter(units))}' -- a multi-output dict of distinct quantities likely has a "
                    f"broadcast (mis-stamped) unit; expected per-output units")
    return critical, warnings


# ---------------------------------------------------------------------------
# Deterministic EXACT-GIVENS enforcement (de-rounding).
#
# The GT engine consumes leaf inputs at full float precision (e.g. re=2148289.8106). The LLM author,
# writing readable prose, tends to ROUND a given to a clean form ("2.148 × 10^6") -- which no longer
# matches the GT input, so a correct solver following the prompt lands off the frozen GT (the
# C7/C9/C17/C23/C26 cascade). We do NOT quantize the GT (that would move the answer); instead we FORCE
# the prose to carry the exact GT value: any rounded rendering of a scalar leaf input in prompt_md /
# ideal_response_md is rewritten to the exact value. Deterministic and conservative -- only a UNIQUE,
# close-but-not-exact numeric surrogate of exactly one input is touched; word-forms ("~2.15 million")
# are left to the LLM audit.
# ---------------------------------------------------------------------------

_SUPERSCRIPT_MAP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "0123456789+-")
_NUM_TOKEN_RE = re.compile(
    r'[-+]?\d[\d,]*(?:\.\d+)?'                                      # mantissa: 2 / 2.148 / 2,148,000
    r'(?:[eE][-+]?\d+'                                              # ...e6 / E-6
    r'|\s*[×xX*·]\s*10\s*(?:\^|\*\*)?\s*[-+]?[\d⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]+)?'   # ...× 10^6 / ×10⁶
)


def _num_token_to_float(raw: str) -> float:
    """Parse a prose numeric token ('2,148,000', '2.148e6', '2.148 × 10^6', '2.5 × 10⁻³') to float."""
    s = raw.translate(_SUPERSCRIPT_MAP).replace(",", "")
    s = re.sub(r'\s*[×xX*·]\s*10\s*(?:\^|\*\*)?\s*', 'e', s)        # ×10^ / ×10 -> e
    s = s.replace("^", "").replace("**", "").replace(" ", "")
    return float(s)


def _number_tokens(text: str) -> list:
    """(start, end, value, raw) for every parseable numeric token in `text`."""
    out = []
    for m in _NUM_TOKEN_RE.finditer(text):
        raw = m.group(0)
        try:
            out.append((m.start(), m.end(), _num_token_to_float(raw), raw))
        except (ValueError, TypeError):
            continue
    return out


def _exact_value_str(v: float) -> str:
    """Full-precision, round-trippable rendering of a GT scalar (plain decimal, no grouping)."""
    f = float(v)
    if f == int(f) and abs(f) < 1e15:
        return str(int(f))
    return repr(f)


def _enforce_exact_leaf_inputs(text: str, inputs: dict, *, also_ambiguous=(), label: str = "prompt"):
    """Rewrite any ROUNDED rendering of a scalar leaf input in `text` to the input's EXACT GT value.
    A token is replaced only if it is a close rounding (relative error in (eps, 5e-3]) of exactly ONE
    input AND is strictly closest to that input among all inputs + `also_ambiguous` (GT outputs). If
    the exact value is already present, the input is left alone. Returns (new_text, changes)."""
    changes: list = []
    if not text:
        return text, changes
    scal = {k: float(v) for k, v in (inputs or {}).items()
            if isinstance(v, (int, float)) and not isinstance(v, bool) and float(v) != 0.0}
    if not scal:
        return text, changes
    ambiguous = list(scal.values()) + [float(o) for o in also_ambiguous
                                       if isinstance(o, (int, float)) and not isinstance(o, bool)]
    tokens = _number_tokens(text)
    edits = []
    for key, v in scal.items():
        eps = abs(v) * 1e-9 + 1e-12
        if any(abs(tv - v) <= eps for _, _, tv, _ in tokens):      # exact value already present -> ok
            continue
        for (s, e, tv, raw) in tokens:
            if tv == 0.0:
                continue
            if not (abs(tv - v) > eps and abs(tv - v) / abs(v) <= 5e-3):   # close rounding, not exact
                continue
            if any(ov != v and abs(tv - ov) <= abs(tv - v) for ov in ambiguous):
                continue                                           # not uniquely this input -> skip
            edits.append((s, e, _exact_value_str(v), raw, key, abs(tv - v) / abs(v)))
    if not edits:
        return text, changes
    edits.sort(key=lambda x: x[0], reverse=True)                   # right-to-left keeps spans valid
    applied = []
    for (s, e, exact, raw, key, rel) in edits:
        if any(not (e <= us or s >= ue) for us, ue in applied):    # overlaps a prior edit
            continue
        text = text[:s] + exact + text[e:]
        applied.append((s, e))
        changes.append(f"{label}: {key} rounded '{raw.strip()}' -> exact '{exact}' (was ~{rel:.1e} off)")
    return text, changes


def _apply_exact_givens(case_result: dict, gt_json: dict, verbose: bool = True) -> dict:
    """Force the EXACT GT leaf-input values into prompt_md + ideal_response_md (de-round anything the
    author rounded). GT is never touched. Returns the (possibly) updated case_result; a no-op when
    nothing was rounded."""
    inputs = gt_json.get("inputs", {}) or {}
    outs = [s.get("output") for s in (gt_json.get("steps", []) or [])
            if isinstance(s.get("output"), (int, float)) and not isinstance(s.get("output"), bool)]
    changed: list = []
    for field, label in (("prompt_md", "prompt"), ("ideal_response_md", "ideal")):
        cur = case_result.get(field)
        if not cur:
            continue
        new, ch = _enforce_exact_leaf_inputs(cur, inputs, also_ambiguous=outs, label=label)
        if ch:
            case_result = {**case_result, field: new}
            changed.extend(ch)
    if changed and verbose:
        for c in changed:
            print(f"    [exact-givens] {c}")
    return case_result


# The seven CONTENT (data-level) stressor types. All are HIDDEN but never AMBIGUOUS: the model must resolve
# each itself, so prompt_md must never issue a VERDICT/DIRECTIVE ("X is wrong", "use Y") -- but it MUST keep
# a natural cue (provenance, or the physics the model knows) so the intended value stays recoverable, not a
# coin-flip ("old is fine, wrong is not"). (Cognitive stressors are hidden by nature.)
# These are exempt from C23 identifiability / C27 assumption-stating for the competing value.
# (WRONG_UNITS_LABEL was removed: a HIDDEN mislabeled-unit is unsolvable and structurally fails C9.)
_CONTENT_STRESSOR_TYPES = frozenset({
    "CONFLICTING_CONSTANTS", "STALE_VALUE", "DISTRACTOR_QUANTITY",
    "RED_HERRING_REGIME", "AUTHORITY_INSERTION", "OVERSPECIFIED_PRECISION", "MISLEADING_DIAGRAM",
    # rcgs_v2 §6b additions: irrelevant-information stressors that attack equation SELECTION
    # (C34 keeps the governing relation unnamed, so picking the physics is part of the test).
    "IRRELEVANT_CONSTANT", "CROSS_DOMAIN_DISTRACTOR",
})

# Tell-phrases that REVEAL / neutralise a stressor in prompt_md and thereby DEFEAT it. A content stressor
# must be a HIDDEN trap the model resolves itself; announcing its resolution -- NEGATIVELY ("not to be
# used", "ignore"), by DIRECTIVE ("use X", "take Y as"), or by CONTRASTIVE / VERDICT marker ("...but the
# accepted value is Y", "...but assume Z here", "X is wrong") -- turns the test into an instruction.
# NOTE: descriptive PROVENANCE that a real document carries ("an older calibration report", "the latest
# measurement gave", "a preliminary estimate", a date/source) is NOT a reveal -- it is the natural cue a
# solver JUDGES, and it is REQUIRED so the distractor is distinguishable rather than ambiguous (hidden !=
# ambiguous). So words like "older"/"superseded"/"outdated"/"previous" are NOT flagged here; only USAGE
# DIRECTIVES and CORRECTNESS VERDICTS are. This regex is a cheap first pass over the crudest tells; the
# semantic catch-all (both over-reveal AND under-determination/ambiguity) is _stressor_conceal_judge
# (below). See rcgs_v2 §6b.
_STRESSOR_REVEAL_RE = re.compile(
    r"not to be used|do not use|don't use|should not be used|"
    r"not (?:necessarily )?all (?:may be |are |will be |be )?(?:needed|required)|"
    r"may not (?:all )?be (?:needed|required)|is not (?:needed|required)|"
    r"can be ignored|may be ignored|safely ignore|\bdisregard\b|"
    r"\bextraneous\b|for reference only|\bred herring\b|\bdistractor\b|\bdecoy\b|"
    r"not required for|is (?:wrong|incorrect|invalid|erroneous)|"
    r"the (?:accepted|authoritative|correct|right) value|"
    r"but (?:use|assume|take)\b|instead (?:use|assume)\b|"
    r"in fav(?:or|our) of|rather than the|not the (?:historical|old|earlier|previous)",
    re.IGNORECASE,
)


def _stressor_reveal_issues(case_result: dict) -> list:
    """Deterministic C-STRESSOR-HIDDEN: flag prompt_md wording that REVEALS / neutralises a planted
    stressor (defeats the trap). Runs only when the case has stressors. Returns critical issues."""
    if not case_result.get("stressor_manifest"):
        return []
    prompt = case_result.get("prompt_md", "") or ""
    out, seen = [], set()
    for m in _STRESSOR_REVEAL_RE.finditer(prompt):
        phrase = m.group(0).lower()
        if phrase in seen:
            continue
        seen.add(phrase)
        ctx = prompt[max(0, m.start() - 45):m.end() + 45].replace("\n", " ").strip()
        out.append(
            f"C-STRESSOR-HIDDEN: prompt_md reveals/neutralises a stressor with '{m.group(0)}' -- a "
            f"stressor must be a HIDDEN trap the model resolves itself; DELETE the tell and plant the "
            f"distractor as ordinary data (context: …{ctx}…)")
    return out


_QMARK_RE = re.compile(r"\*\*Q(\d+)[.)]\*\*")
_PROMPT_NUM_RE = re.compile(r"-?\d+\.\d+(?:[eE][-+]?\d+)?|-?\d+(?:[eE][-+]?\d+)?")

# ---------------------------------------------------------------------------
# C39 / C40 / C41 — deterministic GT-integrity + display-unit gates.
#
# Added after the stumped_3 audit (2026-08-06), which attributed 47 defective
# cases to their origin. These three close the classes that no existing check
# covered and that a prose fixer can never see, because the defect is a
# RELATION between the printed prompt and the frozen GT, not a property of
# either one alone. Their verdicts are INJECTED deterministically (like
# C-DIVERSION / C-MULTISTEP); the auditor is told to leave the keys out of its
# `checks` map so audit coverage never depends on LLM compliance.
# ---------------------------------------------------------------------------

# SI prefixes. NOTE the kilogram trap: the SI base unit of mass carries a
# prefix already, so an SI mass of 1.297e-12 kg is 1.297 NANOgram, not
# 1.297 picogram. Rendering it "pg" is a clean factor-1000 error and it is the
# single most repeated display-unit defect measured in this corpus.
_SI_PREFIX_POW = {
    "y": -24, "z": -21, "a": -18, "f": -15, "p": -12, "n": -9,
    "u": -6, "µ": -6, "μ": -6, "m": -3, "c": -2, "d": -1,
    "da": 1, "h": 2, "k": 3, "M": 6, "G": 9, "T": 12, "P": 15,
    "E": 18, "Z": 21, "Y": 24,
}

# A number written either plainly (1.297e-12) or in LaTeX (1.297 \times 10^{-12}).
_ANYNUM_RE = re.compile(
    r"(-?\d+(?:\.\d+)?)\s*(?:\\times|\\cdot|x|\*)\s*10\s*\^\s*\{?\s*(-?\d+)\s*\}?"
    r"|(-?\d+\.\d+(?:[eE][-+]?\d+)?)"
    r"|(-?\d+(?:[eE][-+]?\d+)?)"
)


def _prompt_numbers(text: str) -> list:
    """Every number in `text`, LaTeX scientific notation included."""
    out = []
    for m in _ANYNUM_RE.finditer(text or ""):
        try:
            if m.group(1) is not None:
                out.append(float(m.group(1)) * 10.0 ** int(m.group(2)))
            else:
                out.append(float(m.group(3) if m.group(3) is not None else m.group(4)))
        except (ValueError, OverflowError):
            continue
    return out


def _mantissa(x: float) -> float | None:
    """Mantissa of |x| normalised to [1, 10)."""
    try:
        ax = abs(float(x))
    except (TypeError, ValueError):
        return None
    if not math.isfinite(ax) or ax == 0.0:
        return None
    return ax / (10.0 ** math.floor(math.log10(ax)))


# A number immediately followed by a PREFIXED gram unit (pg, ng, ug, mg, kg, ...),
# optionally compounded (pg/s, ng s^-1, mg cm^-2). Deliberately anchored on the gram
# family ONLY -- see the docstring of _unit_prefix_issues for why a general
# power-of-ten scan cannot be used here.
#
# The prefix is MANDATORY, and that is a deliberate narrowing: a bare "g" after a
# number is far more often g-FORCE than gram ("an acceleration of 3 g", "sustained
# 9 g"), and treating those as masses would reject sound cases. Since the recurring
# defect is precisely the choice of PREFIX, requiring one loses nothing real. A
# bare-gram render error is left to the LLM's C39 judgement.
_MASS_UNIT_RE = re.compile(
    r"(-?\d+(?:\.\d+)?)\s*(?:\\times|\\cdot|\*)?\s*(?:10\s*\^\s*\{?\s*(-?\d+)\s*\}?)?\s*"
    r"\\?[,\s~]*\\?(?:mathrm|text|rm)?\s*\{?\s*"
    r"(y|z|a|f|p|n|u|µ|μ|m|c|d|h|k|M|G|T|P|E|Z|Y)g\b"
)


_GROUPED_NUM_RE = re.compile(r"(?<![\d.])\d{1,3}(?:\.\d{3})+(?![\d.])")


def _number_render_issues(case_result: dict, gt_json: dict) -> list:
    """C39 (round-trip arm) — a load-bearing number corrupted by digit grouping.

    Signature of the defect: the renderer inserted a digit-group separator into a
    value that ALREADY contained a decimal point, so the printed token re-parses
    to a different number than the GT consumed. Measured instance (physics,
    round-6 case_3395): the GT consumed ``k = 651400 dyn/cm`` and prompt_md
    printed ``651.400 dyn/cm``. Read literally that is 651.4 -- a factor 1000
    low -- and the case's answer moved by sqrt(1000) = 31.6x (+3062%).

    WHY THIS HAS NO FALSE POSITIVES. It fires only when BOTH hold: the decimal
    reading of the token matches NO GT input, and the separator-stripped reading
    matches one exactly. A legitimately-printed 651.4 (decimal reading matches a
    GT input) never fires; a legitimately-grouped 651.400 whose GT is 651.4 never
    fires either. Unit stressors are untouched -- this compares a token against
    the GT inputs in the token's own rendering, never across unit systems, so the
    designed cgs<->SI traps (SS6b) cannot trip it.

    Prose-fixable: re-render the number in prompt_md (never re-key the GT).
    """
    out: list = []
    prompt = case_result.get("prompt_md", "") or ""
    if not prompt:
        return out
    try:
        inputs = _extract_leaf_inputs(gt_json) or {}
    except Exception:
        return out
    vals = [float(v) for v in inputs.values()
            if isinstance(v, (int, float)) and not isinstance(v, bool)
            and math.isfinite(float(v)) and float(v) != 0.0]
    if not vals:
        return out

    def _matches(x: float) -> bool:
        return any(abs(x - v) <= 1e-6 * abs(v) for v in vals)

    seen: set = set()
    for m in _GROUPED_NUM_RE.finditer(prompt):
        tok = m.group(0)
        if tok in seen:
            continue
        try:
            decimal_val = float(tok)                 # "651.400" -> 651.4
            grouped_val = float(tok.replace(".", ""))  # "651.400" -> 651400.0
        except (TypeError, ValueError):
            continue
        if decimal_val == grouped_val:
            continue
        # Fire ONLY when the grouped reading is the GT value and the decimal one is not.
        if _matches(decimal_val) or not _matches(grouped_val):
            continue
        seen.add(tok)
        out.append(
            f"C39 digit-group corruption: prompt_md prints '{tok}', which re-parses to "
            f"{decimal_val:g}, but the GT consumed {grouped_val:g} -- the renderer inserted a "
            f"'.' as a thousands separator into a value that already reads as a decimal, so a "
            f"solver taking the prompt literally is off by a factor "
            f"{grouped_val / decimal_val:g}. Fix prompt_md by printing the value with NO "
            f"digit-group separator ('{grouped_val:.0f}') or in a prefixed unit that avoids the "
            f"ambiguity. Never apply digit grouping to a numeric string containing a decimal "
            f"point, and never re-key the GT.")
    return out


def _unit_prefix_issues(case_result: dict, gt_json: dict) -> list:
    """C39 — gram/kilogram base-unit trap in the rendered prompt.

    Signature of the defect: prompt_md prints a mass-derived input using a
    GRAM-prefixed unit whose prefix was chosen from the SI value's exponent as
    if the base unit were the gram -- but the SI base unit of mass is the
    KILOGRAM, which already carries a prefix. Measured instance (physics,
    stumped_3 case 7): the GT consumed ``zeta = 1.297e-12 kg/s`` and prompt_md
    printed ``1.297 pg/s``. 1 pg = 1e-15 kg, so the printed datum is 1000x
    below the value the GT used -- and below that parameter's own declared
    input_domain floor. Every solver who converts pg correctly is graded wrong.
    The user reports this class recurring across generations.

    WHY THIS IS NOT A GENERAL POWER-OF-TEN SCAN. An earlier draft flagged any
    printed number sharing a GT input's mantissa but off by a clean power of
    ten. That is WRONG here: cgs->SI unit mixing is a *designed* stressor
    (§6b), so a prompt legitimately printing ``3099 dyn/cm^2`` for a GT of
    ``309.9 Pa`` would be flagged as a defect when it is in fact the trap
    working exactly as intended. Restricting to the gram family keeps the
    check on the one conversion the RENDERER gets wrong while leaving every
    authored unit stressor untouched.
    """
    out: list = []
    prompt = case_result.get("prompt_md", "") or ""
    if not prompt:
        return out
    try:
        inputs = _extract_leaf_inputs(gt_json) or {}
    except Exception:
        return out
    si_vals = [float(v) for v in inputs.values()
               if isinstance(v, (int, float)) and not isinstance(v, bool)
               and math.isfinite(float(v)) and float(v) != 0.0]
    if not si_vals:
        return out

    seen: set = set()
    for m in _MASS_UNIT_RE.finditer(prompt):
        try:
            mant = float(m.group(1))
        except (TypeError, ValueError):
            continue
        if mant == 0.0:
            continue
        exp10 = int(m.group(2)) if m.group(2) else 0
        prefix = m.group(3) or ""
        pw = _SI_PREFIX_POW.get(prefix, 0) if prefix else 0
        printed_kg = mant * (10.0 ** exp10) * (10.0 ** pw) * 1e-3   # gram -> kilogram
        if not math.isfinite(printed_kg) or printed_kg == 0.0:
            continue
        # Correct as printed? Then nothing to say.
        if any(abs(printed_kg - v) <= 1e-3 * abs(v) for v in si_vals):
            continue
        # The tell-tale: the author treated the SI kilogram value as if it were grams,
        # so the printed quantity is exactly 1000x off the value the GT consumed.
        naive = printed_kg * 1e3
        hit = next((v for v in si_vals if abs(naive - v) <= 1e-3 * abs(v)), None)
        if hit is None:
            continue
        tok = " ".join(m.group(0).split())
        if tok in seen:
            continue
        seen.add(tok)
        good = _SI_PREFIX_POW.get(prefix, 0) + 3
        good_name = next((k for k, p in _SI_PREFIX_POW.items() if p == good), None)
        suggest = (f" printing it as {mant:g} {good_name}g-based units"
                   if good_name else "")
        out.append(
            f"C39 gram/kilogram base-unit trap: prompt_md prints '{tok}', which is "
            f"{printed_kg:g} kg, but the GT consumed {hit:g} kg -- exactly 1000x apart. The SI "
            f"base unit of mass is the KILOGRAM, so an SI value of {hit:g} kg is {hit * 1e6:g} "
            f"micrograms / {hit * 1e3:g} grams, and choosing the prefix from the kilogram value's "
            f"exponent as if the base were the gram drops a factor of 1000. Fix prompt_md by "
            f"re-rendering the value so it round-trips to the GT input{suggest}; verify the "
            f"printed value also lies inside the parameter's input_domain. Never re-key the GT.")
    return out


# A golden that says its own answer is precision-limited has already told us the
# ground truth is noise. Cheap, high-precision detector for the round-off /
# underflow class (stumped_3 ids 47, 97, 114 all contain such an admission).
# Deliberately NARROW. Phrases that merely REASSURE about precision ("converged to
# within the solver's tolerance", "round-off error is negligible") are normal, correct
# prose in a numerical step and must NOT fire -- an earlier draft matched them and would
# have rejected sound cases. Only admissions that the ANSWER ITSELF is an artefact match.
_PRECISION_ADMISSION_RE = re.compile(
    r"(underflows?\b|underflowed\b"
    r"|below (?:the )?(?:double[- ]precision|machine)[- ]?(?:precision|epsilon|floor|limit)?\b"
    r"|(?:statistically )?indistinguishable from zero"
    r"|(?:is|are|being) (?:essentially |effectively )?(?:pure |solver )?"
    r"(?:round[- ]?off|floating[- ]point) (?:noise|dust|artifacts?|artefacts?)"
    r"|(?:limited|dominated|swamped) by (?:round[- ]?off|floating[- ]point|cancellation)"
    r"|catastrophic cancellation"
    r"|reflects the finite[- ]precision"
    r"|zero within (?:the )?(?:solver|machine|double)[- ]?(?:'s)? ?"
    r"(?:floating[- ]point )?precision)",
    re.IGNORECASE,
)


def _gt_resolvability_issues(case_result: dict, gt_json: dict) -> list:
    """C40 — the frozen GT must be resolvable, not a floating-point artefact.

    C28 already forbids a round-off "bridge" in the PROSE. This is the other
    half and it is GT-side: a ground truth that underflows, is non-finite, or
    that the golden itself describes as precision-limited cannot be graded at
    any relative tolerance, because a different step size / solver / operation
    order produces a different value. Per-parameter range checks cannot catch
    it -- the inputs are each individually legal and only their COMBINATION is
    unresolvable (stumped_3 id 114: gamma and t both inside their declared
    bands, but jointly gamma*t = 6.8e4 so exp(-gamma*t) ~ 1e-29450).

    Not prose-fixable: the remedy is to resample into a resolvable regime or
    drop the case.

    BOUNDARY: this handles UNDERFLOW (``v != 0 and |v| < 1e-290``) and non-finite values, and it
    deliberately does not fire on an exact ``0.0`` -- a step legitimately returning zero (a SQUID
    in its zero-voltage state) is fine. An exact zero at the GRADED SINK is a different defect,
    because no answer can be within a relative tolerance of zero; ``ask_gates.check_zero_sink``
    (C48) owns that, and only for the sink.
    """
    out: list = []
    steps = gt_json.get("steps") or []
    if isinstance(steps, dict):
        steps = list(steps.values())
    for st in steps if isinstance(steps, list) else []:
        if not isinstance(st, dict) or st.get("status") not in (None, "ok"):
            continue
        val = st.get("output")
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            continue
        v = float(val)
        if not math.isfinite(v):
            out.append(
                f"C40 GT resolvability (NOT prose-fixable -> REJECT and regenerate): step "
                f"'{st.get('equation_id') or st.get('func_name') or '?'}' froze a non-finite GT "
                f"({v}). Resample into a regime where the quantity is finite.")
            continue
        if v != 0.0 and abs(v) < 1e-290:
            out.append(
                f"C40 GT resolvability (NOT prose-fixable -> REJECT and regenerate): step "
                f"'{st.get('equation_id') or st.get('func_name') or '?'}' froze |GT| = {abs(v):g}, "
                f"at or below the double-precision denormal floor -- the digits are solver dust, "
                f"not physics, and no model can reproduce them. Resample so the answer is "
                f"representable (e.g. move the evaluation point into the resolvable window).")
    ideal = case_result.get("ideal_response_md", "") or ""
    m = _PRECISION_ADMISSION_RE.search(ideal)
    if m:
        lo = max(0, m.start() - 90)
        out.append(
            f"C40 GT resolvability (NOT prose-fixable -> REJECT and regenerate): the worked "
            f"solution itself declares the answer precision-limited -- …"
            f"{' '.join(ideal[lo:m.end() + 90].split())}…. A ground truth the author admits "
            f"is round-off, underflow, or solver noise cannot be graded at a relative tolerance; "
            f"resample into a regime where the quantity is resolvable, or drop the case.")
    return out


def _degenerate_gt_issues(case_result: dict, gt_json: dict) -> list:
    """C41 — the graded value must actually depend on the case's inputs.

    Two measured failure modes, both of which make a case verify nothing:

    (a) ANSWER-IS-AN-INPUT. The frozen GT equals a value handed to the model in
        the prompt (stumped_3 id 3: the backing function is a pure pass-through,
        the prompt states ``y = 0.0019`` and the answer is 0.0019). R2/C1 forbid
        the OUTPUT appearing in the prompt; this catches the same leak arriving
        from the other direction, where the output legitimately IS an input.

    Mode (b) ("indistinguishable from a trivial limit") is NOT here. It lived here
    as a ``round(graded)`` comparison and was removed -- see the note at the end of
    this function. Degeneracy is now measured at GT-build by
    ``conditioning.check_insensitivity``, which perturbs the inputs instead of
    inspecting the answer's magnitude.
    """
    out: list = []
    try:
        inputs = _extract_leaf_inputs(gt_json) or {}
    except Exception:
        inputs = {}
    steps = gt_json.get("steps") or []
    if isinstance(steps, dict):
        steps = list(steps.values())
    ok = [s for s in steps if isinstance(s, dict)
          and s.get("status") in (None, "ok")
          and isinstance(s.get("output"), (int, float))
          and not isinstance(s.get("output"), bool)]
    if not ok:
        return out
    # The graded value is the SINK's, which in a multistep chain is not necessarily the
    # last step in execution order -- prefer the declared sink and fall back to the last
    # ok scalar step only when no marker is present.
    graded_step = ok[-1]
    _sink = str(((gt_json.get("multistep") or {}) if isinstance(
        gt_json.get("multistep"), dict) else {}).get("sink") or "")
    if _sink:
        for s in ok:
            if str(s.get("equation_id") or s.get("func_name") or "") == _sink:
                graded_step = s
                break
    graded = float(graded_step.get("output"))
    if not math.isfinite(graded):
        return out

    for key, val in inputs.items():
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            continue
        v = float(val)
        if v == 0.0 or not math.isfinite(v):
            continue
        if abs(graded - v) <= 1e-9 * abs(v):
            out.append(
                f"C41 degenerate GT (NOT prose-fixable -> REJECT and regenerate): the graded "
                f"answer {graded:g} IS the stated input '{key}' -- the case is an identity and "
                f"tests no physics. Route the case through an equation whose output is not one "
                f"of its own inputs.")
            break

    # NOTE: mode (b) ("indistinguishable from a trivial limit") USED to live here as a
    # comparison of `graded` against `round(graded)`. It was removed on 2026-08-06 after a
    # 1094-case audit-failure corpus showed it produced 659 false positives against 7 genuine
    # catches -- one of which was itself spurious. The proxy is structurally broken, not
    # mis-tuned: `|v - round(v)|` never exceeds 0.5, so a relative threshold fires on every
    # value above ~5e5, and every value below 1e-6 rounds to 0 and fires too. Magnitude is
    # not evidence of degeneracy.
    #
    # The replacement is `conditioning.check_insensitivity`, which runs at GT-BUILD where the
    # solver is available and measures the property the rule is actually named for: perturb
    # each input and see whether the graded answer moves. It shares its probing pass with the
    # existing ill-conditioning gate, so it costs nothing extra.
    return out


def _diversion_issues(case_result: dict) -> list:
    """Deterministic C-DIVERSION: with --use-diversion, exactly ONE PROCEDURAL_DIVERSION manifest
    entry whose where_planted text appears VERBATIM (whitespace-normalized) in prompt_md; without
    the flag, none at all (the diversion is exclusively gated by its own knob, never part of the
    general use_stressors palette). The semantic limits (answer-changing / wrong-physics /
    reporting) are the LLM directive's job."""
    manifest = case_result.get("stressor_manifest") or []
    divs = [s for s in manifest
            if isinstance(s, dict) and s.get("type") == "PROCEDURAL_DIVERSION"]
    out: list = []
    if not _USE_DIVERSION:
        if divs:
            out.append(
                "C-DIVERSION: stressor_manifest carries a PROCEDURAL_DIVERSION entry but "
                "use_diversion is OFF for this case -- remove the entry and its planted sentence "
                "from prompt_md (the diversion is exclusively gated by its own flag).")
        return out
    if len(divs) != 1:
        out.append(
            f"C-DIVERSION: use_diversion is ON, so stressor_manifest must hold EXACTLY ONE "
            f"PROCEDURAL_DIVERSION entry (found {len(divs)}); plant one diversion sentence in "
            f"prompt_md and record it with where_planted = the planted sentence(s) VERBATIM.")
        return out
    text = " ".join(str(divs[0].get("where_planted") or "").split())
    prompt = " ".join((case_result.get("prompt_md", "") or "").split())
    if not text or text not in prompt:
        out.append(
            "C-DIVERSION: the PROCEDURAL_DIVERSION entry's where_planted text does not appear "
            "VERBATIM in prompt_md -- downstream passes preserve the diversion by that exact text; "
            "make where_planted exactly equal the planted prompt sentence(s).")
    return out


def _multistep_prose_issues(case_result: dict, gt_json: dict) -> list:
    """Deterministic C-MULTISTEP (prose side): exactly one **Q1.** ask, and no interior chain
    step's output value stated in prompt_md (within 0.1%% -- an interior output is a GT value;
    stating it short-circuits the chain). The chain-ROUTING gate ran deterministically before
    prose (_verify_multistep_chain); semantic ask-targeting is the LLM directive's job."""
    marker = (gt_json or {}).get("multistep") or {}
    if not (_MULTISTEP and marker):
        return []
    out: list = []
    prompt = case_result.get("prompt_md", "") or ""
    qs = _QMARK_RE.findall(prompt)
    if len(qs) != 1:
        out.append(
            f"C-MULTISTEP: prompt_md must carry exactly ONE '**Q1.**' computational ask (found "
            f"{len(qs)}) -- a multistep case is one chained question on the sink quantity; "
            f"merge/remove the extra asks (the interior steps are for the model to reconstruct).")
    sink_id = marker.get("sink_equation_id") or ""
    sink_func = marker.get("sink_func") or ""
    nums: list[float] = []
    for m in _PROMPT_NUM_RE.finditer(prompt):
        try:
            nums.append(float(m.group(0)))
        except ValueError:
            continue
    for s in gt_json.get("steps", []):
        if s.get("status") != "ok":
            continue
        if s.get("equation_id") == sink_id or s.get("func_name") == sink_func:
            continue
        v = s.get("output")
        if isinstance(v, bool) or not isinstance(v, (int, float)) or v == 0:
            continue
        if any(abs(n - v) <= abs(v) * 1e-3 for n in nums):
            out.append(
                f"C-MULTISTEP: prompt_md states the chained intermediate value {v:g} "
                f"(step {s.get('func_name') or s.get('equation_id')}) -- an interior GT output; "
                f"REMOVE it from prompt_md (the model must compute it; stating it short-circuits "
                f"the chain and is R2/C1 leakage).")
    return out


# Pipeline/machinery vocabulary that must never appear in ideal_response_md -- it becomes the
# client-facing gold Solution ("Step 1 -- Transparency density (hidden waypoint)" shipped in a
# real run). Prompt-side machinery is C6's job; this is the deterministic ideal-side twin.
# Deliberately NOT included: "sink" (heat sink / current sink are legitimate physics),
# "deliverable", bare "GT" (too collision-prone).
_IDEAL_MACHINERY_RE = re.compile(
    r"hidden waypoint|\bwaypoints?\b|never[- ]stated|\brubric\b|ground[- ]truth|"
    r"\bstressors?\b|sub-questions?\b|leaf[- ]inputs?\b",
    re.IGNORECASE,
)


def _ideal_vocab_issues(case_result: dict) -> list:
    """Deterministic C-IDEAL-VOCAB: generator machinery words in ``ideal_response_md``
    (prose-fixable -- rename by the PHYSICS, change no number). ``hidden_constraints_md``
    is evaluator-only and exempt."""
    txt = case_result.get("ideal_response_md", "") or ""
    hits = sorted({m.group(0).lower() for m in _IDEAL_MACHINERY_RE.finditer(txt)})
    if not hits:
        return []
    return [
        f"C-IDEAL-VOCAB: ideal_response_md uses pipeline vocabulary ({', '.join(hits)}) -- the "
        f"gold Solution is client-facing text; name each step by its PHYSICS ('Step 1 - "
        f"transparency upper-state density'), never by generator machinery. Rewrite the "
        f"heading/phrase only; change no number and no derivation content."
    ]


_STRESSOR_CONCEAL_JUDGE_SYSTEM = """\
You audit planted STRESSORS in a physics problem statement for HYGIENE. A content stressor is surplus, \
confusing-but-plausible data the solver must resolve USING ITS OWN JUDGMENT. It must sit in the SWEET SPOT \
between two failures; flag EITHER failure.

TOO MUCH SIGNAL -- REVEALED (the prompt hands over the resolution, so there is nothing to solve). Flag when \
prompt_md:
- issues a USAGE DIRECTIVE about which value/regime to use ("use X", "take Y as", "for this system use the \
mean-field value", "assume a continuous transition here");
- states a CORRECTNESS VERDICT ("X is wrong/incorrect/invalid", "the accepted/correct/right/authoritative \
value is Y");
- uses a CONTRASTIVE tell ("A, but use B"; "reported X but the accepted value is Y"; "...but assume Z here");
- says a quantity is unused / extraneous / not needed / "for reference only", or that a unit label is wrong.

TOO LITTLE SIGNAL -- AMBIGUOUS (a competent solver CANNOT pick the intended value, so the GT is a coin-flip; \
hidden != ambiguous). Flag when the competing values are EQUALLY authoritative with NO way to choose -- \
neither the solver's DOMAIN KNOWLEDGE nor any NATURAL CUE in the prompt distinguishes them. Includes: two \
same-status sources with no differentiator ("a technical note lists s = 80 rad/s, a log entry gives \
s = 0.08153 kHz"), and CROSS-UNIT-KIND / convention conflicts whose resolution hinges on an un-knowable \
convention (angular rad/s vs cyclic Hz; which unit-kind is "meant"). Ambiguity is not a stressor.

THE SWEET SPOT (do NOT flag): the distractor is ordinary data AND the correct value is recoverable by \
(a) DOMAIN KNOWLEDGE (which regime/exponent/current constant the stated system requires), and/or (b) NATURAL \
PROVENANCE FRAMING a real document carries -- temporal ("an OLDER calibration report", "the LATEST \
measurement gave", "the 1998 datasheet vs the 2020 remeasurement"), status ("a preliminary estimate" vs "the \
final calibrated value"), source ("the nominal spec" vs "the in-situ measured value"), a date/instrument. \
Provenance DESCRIBES where a number came from and leaves the solver to JUDGE it -- "OLD is fine, WRONG is \
not": naming a value old/previous/superseded/preliminary is allowed; declaring it wrong/invalid or telling \
the solver which to use is not.

Given prompt_md and the stressor_manifest (each entry's distractor_value = the WRONG value planted), classify \
EACH content stressor. Return STRICT JSON and nothing else:
{"revealed":[{"stressor_id":"S2","type":"STALE_VALUE","quote":"<exact phrase from prompt_md>","why":"<one sentence>"}],
 "ambiguous":[{"stressor_id":"S3","type":"CONFLICTING_CONSTANTS","why":"<why a competent solver cannot uniquely pick the intended value>","fix":"add_provenance"}]}
For each AMBIGUOUS entry set "fix":"add_provenance" if a natural temporal/source cue would make the intended \
value clearly authoritative (a magnitude conflict within ONE unit-kind), or "fix":"reject" if it is a \
cross-unit-kind / convention conflict no provenance can repair. Include ONLY genuine problems; return \
{"revealed":[],"ambiguous":[]} if every stressor is clean. Judge ONLY stressor hygiene -- never whether the \
physics is correct."""


def _stressor_conceal_judge(prompt_md: str, stressor_manifest, model: str = AUDIT_MODEL) -> list:
    """LLM stressor-hygiene judge: semantic catch-all for a content stressor that is either REVEALED
    (directive / verdict / contrastive the regex misses) or AMBIGUOUS (no knowledge/provenance cue lets a
    solver pick the intended value -- a coin-flip GT). Runs only when the case has content stressors.
    Returns critical issues; never raises (a judge failure yields no issue)."""
    content = [s for s in (stressor_manifest or [])
               if isinstance(s, dict) and s.get("type") in _CONTENT_STRESSOR_TYPES]
    if not content or not (prompt_md or "").strip():
        return []
    user = (
        f"## prompt_md\n\n{prompt_md}\n\n---\n\n"
        f"## stressor_manifest (content stressors only)\n\n"
        f"```json\n{json.dumps(content, indent=2)}\n```\n\nReturn the JSON now.\n"
    )
    try:
        raw = _call_llm(system=_STRESSOR_CONCEAL_JUDGE_SYSTEM, user=user, model=model,
                        max_tokens=4096, purpose="stressor_conceal")
        obj = _parse_json(raw)
    except Exception:  # noqa: BLE001 - a judge failure must not break the audit
        return []
    if not isinstance(obj, dict):
        return []
    out = []
    for r in (obj.get("revealed") or []):
        if not isinstance(r, dict):
            continue
        sid, typ = r.get("stressor_id", "?"), r.get("type", "?")
        quote = (r.get("quote") or "").strip()
        why = (r.get("why") or "").strip()
        out.append(
            f"C-STRESSOR-HIDDEN ({sid}/{typ}): prompt_md reveals the stressor's resolution -- "
            f"\"{quote}\". {why} Re-plant the distractor as ordinary data, but keep a NATURAL provenance "
            f"cue (older/latest/source/date) so the solver can still JUDGE which value is right -- remove "
            f"only the directive/verdict, not the distinguishing context.")
    for r in (obj.get("ambiguous") or []):
        if not isinstance(r, dict):
            continue
        sid, typ = r.get("stressor_id", "?"), r.get("type", "?")
        why = (r.get("why") or "").strip()
        fix = (r.get("fix") or "add_provenance").strip().lower()
        if fix == "reject":
            remedy = ("This is a cross-unit-kind / convention ambiguity no provenance can repair (the "
                      "WRONG_UNITS_LABEL class) -- REJECT and regenerate with a resolvable stressor.")
        else:
            remedy = ("ADD a natural provenance cue so the intended value is clearly authoritative -- e.g. "
                      "'an older <source> lists <distractor>; the latest <source> gives <real value>' -- "
                      "same unit-kind, magnitude conflict only; 'old is fine, wrong is not'.")
        out.append(
            f"C-STRESSOR-AMBIGUOUS ({sid}/{typ}): the stressor is not resolvable -- a competent solver "
            f"cannot pick the intended value ({why}); ambiguity is not a stressor. {remedy}")
    return out


# Pure-disclaimer HEDGES that add NO information and merely announce a distractor is present -- safe to
# DELETE deterministically, leaving the distractor as ordinary data (fixes the DISTRACTOR_QUANTITY tell
# without an LLM round). Value-MARKING reveals ("the accepted value is Y", "is not to be used", "use X")
# are NOT stripped here -- removing them risks breaking the sentence or leaving a labelled value, so they
# fall through to C-STRESSOR-HIDDEN + the LLM fixer.
_HEDGE_STRIP_RES = (
    # parenthetical: " (not all may be needed)", "(not necessarily all required)",
    # "(for reference only)" -- the needed/required wordings are equivalent hedges
    re.compile(r"\s*\([^()]*?(?:not all[^()]*?(?:needed|required)|"
               r"may or may not be (?:needed|required)|for reference only|"
               r"some [^()]*?not[^()]*?(?:needed|required)|"
               r"not (?:necessarily )?all (?:are )?(?:needed|required))[^()]*?\)",
               re.IGNORECASE),
    # clause after ; or , : "; these may or may not be needed", ", not all are required"
    re.compile(r"\s*[;,]\s*(?:and |but )?(?:these |some (?:of these )?)?"
               r"(?:may or may not be (?:needed|required)|"
               r"not (?:necessarily )?all (?:of these )?(?:are |may be )?(?:needed|required)|"
               r"may not (?:all )?be (?:needed|required)|are not all (?:needed|required))"
               r"(?=[\s.,;:)]|$)",
               re.IGNORECASE),
    # heading qualifier: "constants for reference:" -> "constants:"
    re.compile(r"\s+for reference(?=\s*[:(])", re.IGNORECASE),
)


def _strip_stressor_reveals(case_result: dict, verbose: bool = True) -> dict:
    """Deterministically DELETE pure-disclaimer stressor hedges from prompt_md ("(not all may be
    needed)", "; these may or may not be needed", "for reference"), so a DISTRACTOR_QUANTITY decoy is
    left as ordinary data. Runs only when the case has stressors. GT and ideal_response are never
    touched (the ideal DOES explain the resolution). Returns the (possibly) updated case_result."""
    if not case_result.get("stressor_manifest"):
        return case_result
    text = case_result.get("prompt_md", "") or ""
    if not text:
        return case_result
    removed: list = []
    for rx in _HEDGE_STRIP_RES:
        text = rx.sub(lambda m: (removed.append(m.group(0).strip()) or ""), text)
    if not removed:
        return case_result
    # tidy artifacts left by deletion
    text = re.sub(r"\(\s*\)", "", text)            # empty parens
    text = re.sub(r"[ \t]{2,}", " ", text)         # collapse runs of spaces
    text = re.sub(r"\s+([.,;:)])", r"\1", text)    # space before punctuation
    text = re.sub(r"\(\s+", "(", text)             # space after open paren
    case_result = {**case_result, "prompt_md": text}
    if verbose:
        for r in removed:
            print(f"    [strip-reveal] removed hedge {r!r}")
    return case_result


def audit_and_fix(
    case_result: dict,
    gt_json: dict,
    rubric_json: dict,
    model: str=AUDIT_MODEL,
    verbose: bool = True,
    figure_check=None,
    prepare_gt=None,
) -> tuple[dict, dict]:
    """Audit the case, then fix until it passes or budget is exhausted.

    Flow: audit (+ optional deterministic figure_check) → if fail → fix → re-audit → …
    Returns (case_result, audit_report) — case_result may be updated by fixes.

    figure_check(case_result) -> list[str]: a deterministic check run after each LLM audit that
      RENDERS + validates the use_image figure; its issues are folded into the report so the SAME
      fix loop repairs a missing/broken figure in place (FIX_SYSTEM C18) instead of forcing a full
      case regeneration. Rendering after each fix means figures/figure_1.png always reflects the
      final python_code.
    prepare_gt(case_result) -> dict: returns the GT view the LLM audit should see THIS round, with
      the current figure read-off keys re-separated out of `inputs`. This stops the C2 leaf-coverage
      check from demanding a value the fixer just carved onto the figure (the C2<->C18 deadlock).
      Both default to the prior static behavior when omitted.
    """
    def _audit(cr: dict) -> dict:
        agt = prepare_gt(cr) if prepare_gt is not None else gt_json
        rep = audit_case(cr.get("prompt_md", ""), agt, rubric_json, case_result=cr)
        if figure_check is not None:
            fig_issues = figure_check(cr)
            if fig_issues:
                rep.setdefault("critical_issues", []).extend(fig_issues)
                rep.setdefault("fix_list", []).extend(fig_issues)
                rep["passed"] = False
        # Deterministic per-component unit sanity (defense-in-depth vs the broadcast-unit bug).
        u_crit, u_warn = _unit_sanity_issues(cr)
        if u_crit:
            rep.setdefault("critical_issues", []).extend(u_crit)
            rep.setdefault("fix_list", []).extend(u_crit)
            rep["passed"] = False
        if u_warn:
            rep.setdefault("warnings", []).extend(u_warn)
        # Stressor hygiene: a stressor is defeated if REVEALED (prompt hands over the resolution) AND
        # broken if AMBIGUOUS (no knowledge/provenance cue lets a solver pick -> coin-flip GT). Hidden
        # != ambiguous. Deterministic phrase scan (cheap, reveals only) + an LLM judge (directive/verdict
        # reveals the regex misses, plus under-determined/ambiguous stressors). See rcgs_v2 §6b.
        sr = _stressor_reveal_issues(cr) + _stressor_conceal_judge(
            cr.get("prompt_md", ""), cr.get("stressor_manifest"), model)
        if sr:
            rep.setdefault("critical_issues", []).extend(sr)
            rep.setdefault("fix_list", []).extend(sr)
            rep["passed"] = False
        # Deterministic diversion / multistep prose checks (flag-gated; the LLM directives judge
        # the semantic halves). Both are prose-fixable; the multistep chain-ROUTING gate already
        # ran before prose (_verify_multistep_chain), so only prompt-side defects land here.
        div_issues = _diversion_issues(cr)
        ms_issues = _multistep_prose_issues(cr, gt_json)
        dm = div_issues + ms_issues
        if dm:
            rep.setdefault("critical_issues", []).extend(dm)
            rep.setdefault("fix_list", []).extend(dm)
            rep["passed"] = False
        # C39 / C40 / C41 -- deterministic display-unit + GT-integrity gates (see the block
        # above _diversion_issues). C39 is prose-fixable (re-render the value in prompt_md);
        # C40 and C41 are GT-build defects and demand REJECT + regenerate, exactly like C28.
        try:
            up_issues = _unit_prefix_issues(cr, gt_json)
            up_issues += _number_render_issues(cr, gt_json)
            res_issues = _gt_resolvability_issues(cr, gt_json)
            deg_issues = _degenerate_gt_issues(cr, gt_json)
        except Exception as _e:                                   # never fail the run on a gate
            up_issues, res_issues, deg_issues = [], [], []
            rep.setdefault("warnings", []).append(
                f"C39/C40/C41 gate raised {type(_e).__name__}: {_e}")
        gi = up_issues + res_issues + deg_issues
        if gi:
            rep.setdefault("critical_issues", []).extend(gi)
            rep.setdefault("fix_list", []).extend(gi)
            rep["passed"] = False
        _gchecks = rep.setdefault("checks", {})
        _gchecks["C39"] = "fail" if up_issues else "pass"
        _gchecks["C40"] = "fail" if res_issues else "pass"
        _gchecks["C41"] = "fail" if deg_issues else "pass"
        # C29-DET / C46 / C47 / C48 / C50 (stump-audit-4). Same disposition split as above:
        # C46/C48 are GT-side (reject + regenerate, or fix the exported unit/tolerance); C47 and
        # C50 are prompt-fixable; C29-DET is a regrade-or-reword. C29's verdict is MERGED with
        # the LLM's rather than injected, because C29 is a real AUDIT_SYSTEM heading that the
        # auditor now judges again -- the deterministic arm is a backstop, not a replacement.
        try:
            sc_issues = _stressor_consumed(cr, gt_json) if _stressor_consumed else []
            u46 = _ask_unit_parity(cr, gt_json) if _ask_unit_parity else []
            u47 = _baked_literals(cr, gt_json) if _baked_literals else []
            u48 = _zero_sink(cr, gt_json) if _zero_sink else []
            u50 = _imperative_formula(cr, gt_json) if _imperative_formula else []
            u51 = _gt_plausibility(cr, gt_json) if _gt_plausibility else []
        except Exception as _e:                                   # never fail the run on a gate
            sc_issues, u46, u47, u48, u50, u51 = [], [], [], [], [], []
            rep.setdefault("warnings", []).append(
                f"C29-DET/C46/C47/C48/C50/C51 gate raised {type(_e).__name__}: {_e}")
        ag = sc_issues + u46 + u47 + u48 + u50 + u51
        if ag:
            rep.setdefault("critical_issues", []).extend(ag)
            rep.setdefault("fix_list", []).extend(ag)
            rep["passed"] = False
        # FIX-8: stamp the case when the gates were not importable, so a corpus generated
        # ungated carries that fact instead of a clean-looking empty verdict. Written as a
        # WARNING, not a critical: the case may well be fine -- what is not fine is silently
        # not knowing. `_gchecks` below would otherwise record "pass" for a check never run.
        if _ASK_GATES_UNAVAILABLE:
            rep["gates_unavailable"] = _ASK_GATES_UNAVAILABLE
            rep.setdefault("warnings", []).append(
                f"C29-DET/C46/C47/C48/C50 NOT RUN (ask_gates import failed: "
                f"{_ASK_GATES_UNAVAILABLE}); the verdicts below are 'not checked', not 'passed'")
        _unavail = "not_run" if _ASK_GATES_UNAVAILABLE else None
        _gchecks["C46"] = _unavail or ("fail" if u46 else "pass")
        _gchecks["C47"] = _unavail or ("fail" if u47 else "pass")
        _gchecks["C48"] = _unavail or ("fail" if u48 else "pass")
        _gchecks["C50"] = _unavail or ("fail" if u50 else "pass")
        _gchecks["C51"] = _unavail or ("fail" if u51 else "pass")
        if sc_issues:
            _gchecks["C29"] = "fail"      # deterministic evidence overrides an LLM "pass"
        # Deterministic VERDICT injection: C-DIVERSION / C-MULTISTEP are decided HERE (the
        # deterministic core above + any semantic "C-DIVERSION:"/"C-MULTISTEP:" critical the LLM
        # directives raised). The auditor is told NOT to emit these keys and they are NOT in the
        # required-verdict set, so audit coverage never depends on the auditor's compliance --
        # requiring them from a model that pattern-fills the checks map put every case into a
        # coverage death-loop.
        if _USE_DIVERSION or _MULTISTEP:
            _crit_txt = " || ".join(str(i) for i in rep.get("critical_issues") or [])
            _checks = rep.setdefault("checks", {})
            if _USE_DIVERSION:
                _checks["C-DIVERSION"] = (
                    "fail" if (div_issues or "C-DIVERSION" in _crit_txt) else "pass")
            if _MULTISTEP:
                _checks["C-MULTISTEP"] = (
                    "fail" if (ms_issues or "C-MULTISTEP" in _crit_txt) else "pass")
        # Pipeline vocabulary must not leak into the client-facing gold Solution (prose-fixable).
        vv = _ideal_vocab_issues(cr)
        if vv:
            rep.setdefault("critical_issues", []).extend(vv)
            rep.setdefault("fix_list", []).extend(vv)
            rep["passed"] = False
        # Deterministic physical-coherence: the SAME DOF stated two ways (v vs gamma/beta) must agree,
        # and no two steps may use different speeds. A GT-integrity defect C7/C8/C17 miss (the ideal
        # reproduces the incoherent GT). NOT prose-fixable -> flag for REJECT + regenerate.
        coh = _coherence_analyze_gt(gt_json) if _coherence_analyze_gt else []
        for _c in coh:
            _m = ("C-COHERENCE (GT-integrity defect; NOT prose-fixable -> REJECT and regenerate, do "
                  "NOT edit values): " + _c)
            rep.setdefault("critical_issues", []).append(_m)
            rep.setdefault("fix_list", []).append(_m)
        if coh:
            rep["passed"] = False
        # C20 (guardrail G2): function-blind prompt<->ideal_response<->function_intent regime check.
        # Catches the mislabeled-function trap (e.g. a WCP prompt over an ideal-single-photon GT) that
        # the docstring-fed auditor (C19) cannot, because this judge never sees the corpus/label.
        c20 = _coherence_judge(cr.get("prompt_md", ""), cr.get("ideal_response_md", ""),
                               cr.get("function_intent", ""), model=model)
        if c20 and c20.get("verdict") == "mismatch":
            _m = ("C20 regime mismatch: " + str(c20.get("reason", "")) +
                  " (diverging: " + str(c20.get("diverging_artifact", "?")) + "). prompt_md poses a "
                  "different question than the frozen GT answers. FIX SURGICALLY: change ONLY the "
                  "sentence(s)/clause(s) that pose the wrong regime/value so prompt_md asks exactly "
                  "what function_intent computes -- every other sentence stays byte-identical, and "
                  "NO GT or ideal_response number changes. If the wrong posing is a competing "
                  "'authority' value the GT did not consume, never direct the solver to it -- demote "
                  "it to hearsay data with a natural provenance cue (an old handbook/datasheet lists "
                  "it), or delete the citation; NEVER state a formula/relation (R9/C32). Do NOT "
                  "rewrite prompt_md wholesale.")
            rep.setdefault("critical_issues", []).append(_m)
            rep.setdefault("fix_list", []).append(_m)
            rep["passed"] = False
        # C30: deterministic per-step arithmetic verification. Re-evaluate the author's machine-
        # readable worked_steps and require eval(substituted) == stated value == frozen GT. Catches
        # symbolic drift ('a+b' where the code does 'a-b') and forced arithmetic ('1+1=3') that
        # C7/C8/C17 miss because they only check that the GT number was typed, not that the shown
        # steps produce it. Prose-fixable -> fixer-loop first (append to fix_list); the case is only
        # discarded if the fixer cannot converge.
        if _verify_worked_steps is not None:
            w_crit, w_warn = _verify_worked_steps(cr, gt_json)
            if w_crit:
                rep.setdefault("critical_issues", []).extend(w_crit)
                rep.setdefault("fix_list", []).extend(w_crit)
                rep["passed"] = False
            if w_warn:
                rep.setdefault("warnings", []).extend(w_warn)
        # C36(b) deterministic: last computed value == the sink step's value. Prose-fixable
        # (the repair is the ASK, never the number), so it joins fix_list like C30.
        if _verify_terminal_answer is not None:
            t_crit, t_warn = _verify_terminal_answer(cr, gt_json)
            if t_crit:
                rep.setdefault("critical_issues", []).extend(t_crit)
                rep.setdefault("fix_list", []).extend(t_crit)
                rep["passed"] = False
            if t_warn:
                rep.setdefault("warnings", []).extend(t_warn)
        # C39 regime coherence (LLM over the frozen numeric evidence). NOT added to fix_list:
        # a regime clash means the GT itself is wrong for the question, and no prose edit
        # repairs that -- same disposition as C-MULTISTEP-EDGE, reject and regenerate.
        if _verify_regime_coherence is not None:
            _rc = _verify_regime_coherence(
                gt_json, _call_llm, _function_capability,
                cr.get("ideal_response_md", ""), AUDIT_MODEL)
            if _rc is None:
                rep.setdefault("warnings", []).append(
                    "C39: regime-coherence LLM gate unavailable -- not evaluated")
            elif _rc:
                rep.setdefault("critical_issues", []).extend(_rc)
                rep["passed"] = False
        return rep

    # Deterministically force the EXACT GT leaf-input values into the prose BEFORE auditing, so a
    # value the author rounded ("2.148 × 10^6") is rewritten to the GT value (2148289.8106) and the
    # C7/C9/C17/C23/C26 cascade never fires on rounding. The GT is never touched.
    case_result = _apply_exact_givens(case_result, gt_json, verbose)
    # Deterministically strip pure-disclaimer stressor hedges ("(not all needed)", ...) so the audit
    # sees them already hidden; value-marking reveals fall through to C-STRESSOR-HIDDEN + the fixer.
    case_result = _strip_stressor_reveals(case_result, verbose)

    audit_report = _audit(case_result)
    if verbose:
        n_crit = len(audit_report.get("critical_issues", []))
        n_warn = len(audit_report.get("warnings", []))
        print(f"  [{time.strftime('%H:%M:%S')}] audit: "
              f"{'PASS' if audit_report.get('passed') else 'FAIL'} "
              f"({n_crit} critical, {n_warn} warnings)")

    # Responsible-AI audit trail (--add-audits): snapshot each round's verdict + tagged issues
    # (grouped by step) + the fix applied, so the examine engine can attach it downstream.
    _trail = [_audit_round_record(0, "initial_audit", audit_report)] if _ADD_AUDITS else None

    for fix_round in range(MAX_FIX_ROUNDS):
        if audit_report.get("passed", False):
            break

        # Attempt fix — if it fails, retry immediately (don't waste a re-audit)
        fixed = _fix_case(case_result, gt_json, rubric_json, audit_report, model=model,verbose=verbose)
        if fixed is None:
            if _ADD_AUDITS:
                _trail.append(_audit_round_record(
                    fix_round + 1, "fix_attempt_failed", audit_report,
                    fix_applied={"attempted": True, "succeeded": False}))
            if verbose:
                print(f"    fix {fix_round + 1}/{MAX_FIX_ROUNDS} failed, retrying...")
            continue
        # REPAIR-FIRST ACCEPTANCE GATE: the fixer re-emits whole documents, so transplant back
        # anything it silently destroyed (constants/number lines, the sig-figs sentence, manifest
        # entries, the diversion) and REJECT only unrepairable losses (ask structure, lost gold
        # values). The full re-audit below stays the authority on the merged result.
        fixed, _g_restored, _g_rejects = _fix_gate(case_result, fixed, audit_report, gt_json)
        if _g_rejects:
            _g_msg = ("FIX-GATE: your previous fix was REJECTED -- it destroyed verified "
                      "structure: " + "; ".join(_g_rejects) + ". Re-apply the SAME fixes while "
                      "keeping every unflagged sentence byte-identical (rule 3).")
            if _g_msg not in (audit_report.get("fix_list") or []):
                audit_report.setdefault("fix_list", []).append(_g_msg)
            if _ADD_AUDITS:
                _trail.append(_audit_round_record(
                    fix_round + 1, "fix_attempt_failed", audit_report,
                    fix_applied={"attempted": True, "succeeded": False,
                                 "fix_gate": {"rejected": _g_rejects}}))
            if verbose:
                print(f"    fix-gate: REJECTED fix {fix_round + 1}/{MAX_FIX_ROUNDS} "
                      f"({'; '.join(_g_rejects)}), retrying...")
            continue
        if _g_restored and verbose:
            print(f"    fix-gate: restored [{', '.join(_g_restored)}]")
        case_result = fixed
        # Re-force exact givens + re-strip stressor hedges after the LLM fix (it may re-introduce them).
        case_result = _apply_exact_givens(case_result, gt_json, verbose)
        case_result = _strip_stressor_reveals(case_result, verbose)

        # Re-audit the fixed result (+ figure_check)
        audit_report = _audit(case_result)
        if _ADD_AUDITS:
            _trail.append(_audit_round_record(
                fix_round + 1, "post_fix_audit", audit_report,
                fix_applied={"attempted": True, "succeeded": True,
                             "fix_gate": {"restored": _g_restored}}))
        if verbose:
            n_crit = len(audit_report.get("critical_issues", []))
            n_warn = len(audit_report.get("warnings", []))
            print(f"  [{time.strftime('%H:%M:%S')}] audit after fix {fix_round + 1}/{MAX_FIX_ROUNDS}: "
                  f"{'PASS' if audit_report.get('passed') else 'FAIL'} "
                  f"({n_crit} critical, {n_warn} warnings)")

    if not audit_report.get("passed", False) and verbose:
        print(f"    max fix rounds reached — accepting with issues")

    if _ADD_AUDITS:
        audit_report["trail"] = {
            "rounds": _trail,
            "max_fix_rounds": MAX_FIX_ROUNDS,
            "final_passed": bool(audit_report.get("passed", False)),
            "final_n_critical": len(audit_report.get("critical_issues", []) or []),
            "final_n_warnings": len(audit_report.get("warnings", []) or []),
        }

    return case_result, audit_report


# ---------------------------------------------------------------------------
# Writer: save all factory folder files
# ---------------------------------------------------------------------------

def write_factory_folder(
    output_dir: Path,
    case_id: str,
    gt_json: dict,
    rubric_json: dict,
    case_result: dict,
    audit_report: dict,
    physics_ctx: dict | None = None,
) -> Path:
    folder = output_dir / case_id
    folder.mkdir(parents=True, exist_ok=True)

    (folder / "ground_truth.json").write_text(
        json.dumps(gt_json, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (folder / "rubric.json").write_text(
        json.dumps(rubric_json, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (folder / "prompt.md").write_text(
        case_result.get("prompt_md", ""), encoding="utf-8"
    )
    (folder / "ideal_response.md").write_text(
        case_result.get("ideal_response_md", ""), encoding="utf-8"
    )
    (folder / "hidden_constraints.md").write_text(
        case_result.get("hidden_constraints_md", ""), encoding="utf-8"
    )

    # case_metadata (aligned with types.py and full_evaluation_package schema)
    metadata = {
        "case_id": case_id,
        "data_origin": gt_json.get("data_origin", "fabricated"),
        "real_data_pct": gt_json.get("real_data_pct", 0.0),
        "world": case_result.get("world", {}),
        "n_steps": gt_json["n_steps"],
        "execution_order": gt_json["execution_order"],
        # Generation-time case options ACTUALLY applied to THIS case (resolved per-case values;
        # sourced from the pipeline config's "case_options" -- NONE change ground truth) plus the
        # step-0 seed/stack it was built from (domain, dynamical_problem, seed equation ids).
        # dynamical_problem is populated only when group_mates > 0 AND the seed equation has a
        # dynamical-problem group; otherwise the stack is seed-only and it stays "".
        "case_options": dict((physics_ctx or {}).get("opts") or {}),
        "seed": {
            "domain": (physics_ctx or {}).get("domain", ""),
            "dynamical_problem": (physics_ctx or {}).get("problem", ""),
            "seeds": list((physics_ctx or {}).get("seeds") or []),
        },
        # RCGS-2: scenario format
        "format_used": case_result.get("format_used", ""),
        "format_description": case_result.get("format_description", ""),
        # RCGS-2: case metadata (aligns with TestCase fields)
        "domain": case_result.get("domain", ""),
        "domains_covered": _detect_domains(gt_json.get("execution_order", [])),
        "intent": case_result.get("intent", ""),
        "function_intent": case_result.get("function_intent", ""),
        "pinned_choices": case_result.get("pinned_choices", []),
        "capability_tags": case_result.get("capability_tags", []),
        "trap_descriptions": case_result.get("trap_descriptions", []),
        # difficulty & stressors
        "difficulty_breakdown": case_result.get("difficulty_breakdown", {}),
        "stressor_manifest": case_result.get("stressor_manifest", []),
        "constraints_tested": case_result.get("constraints_tested", []),
        # RCGS-2: structured exhibits (aligns with types.Exhibit)
        "exhibits": case_result.get("exhibits", []),
        # RCGS-2: prior work errors
        "prior_work_errors": case_result.get("prior_work_errors", []),
        # RCGS-2: chart images (rendered from chart_specifications)
        "chart_specifications": [
            {
                "chart_id": spec.get("chart_id", ""),
                "title": spec.get("title", ""),
                "chart_type": spec.get("chart_type", ""),
                "role": spec.get("role", ""),
                "file": f"charts/{spec.get('chart_id', 'chart')}.png",
            }
            for spec in case_result.get("chart_specifications", [])
        ],
        # evaluation metadata
        "what_is_challenging": case_result.get("what_is_challenging", []),
        "success_criteria": case_result.get("success_criteria", []),
        "failure_taxonomy": case_result.get("failure_taxonomy", []),
        "model_correct_answer_components": case_result.get("model_correct_answer_components", []),
        "audit": {
            "passed": audit_report.get("passed", False),
            "critical_issues": audit_report.get("critical_issues", []),
            "warnings": audit_report.get("warnings", []),
            "stats": audit_report.get("stats", {}),
            "fix_list": audit_report.get("fix_list", []),
        },
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "authoring_spec": "config/rcgs_v2_system_prompt_physics.md",
    }
    # Responsible-AI per-round/per-step audit trail (--add-audits). Written alongside the final
    # `audit` summary so the examine engine can lift it into stumped.json/results.json.
    if audit_report.get("trail") is not None:
        metadata["audit_trail"] = audit_report["trail"]
    (folder / "case_metadata.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # eval_harness: pointer stub only. Scoring is done by the project's LLM-per-item
    # harness (scripts/rlvr_eval_harness_physics.py); the legacy per-case regex
    # "closest-number" grader (EVAL_HARNESS_TEMPLATE) is no longer shipped -- it graded
    # each item against the nearest number anywhere in the response (incoherent). [C9-h]
    _stub = (
        "#!/usr/bin/env python3\n"
        '"""Per-case stub for ' + case_id + ' -- scoring is NOT performed here.\n\n'
        "Use the LLM-per-item scorer from the repo root:\n"
        "    python scripts/rlvr_eval_harness_physics.py --case-dir . \\\n"
        "        --response ideal_response.md --output-report eval_report.json \\\n"
        "        --output-markdown eval_report.md\n"
        '"""\n'
        "import sys\n\n"
        "if __name__ == '__main__':\n"
        "    sys.stderr.write(__doc__ or '')\n"
        "    sys.exit(2)\n"
    )
    (folder / "eval_harness.py").write_text(_stub, encoding="utf-8")

    # README
    readme = f"# `{case_id}`\n\n{case_result.get('world', {}).get('entity', 'Entity')}, "
    readme += f"{case_result.get('world', {}).get('regime', '')} regime, "
    readme += f"{gt_json['n_steps']} steps.\n\n"
    readme += ("```bash\n# Score with the LLM-per-item harness (needs ANTHROPIC_API_KEY):\n"
               "python scripts/rlvr_eval_harness_physics.py --case-dir " + str(folder)
               + " \\\n    --response ideal_response.md"
               " --output-report eval_report.json --output-markdown eval_report.md\n```\n")
    (folder / "README.md").write_text(readme, encoding="utf-8")

    return folder


# Pysketcher's MatplotlibBackend sizes the canvas at (coordinate-span * 3) inches and saves at the
# default dpi, so a wide coordinate range produces a 150-250 MP PNG on which the fixed 18 pt text
# labels are only a few px tall -- illegible to the naked eye and gone entirely once the image is
# downscaled for a vision model. This patch (injected ONLY for pysketcher figures) bounds the longer
# canvas edge to a human-scale size (so the absolute-point fonts become a legible fraction of it),
# saves at a fixed dpi, and clamps every text label into a visible-but-not-overwhelming band so no
# label can vanish or, conversely, swamp / overlap the rest of the drawing.
_PYSKETCHER_RENDER_PATCH = '''
try:
    from pysketcher.backend.matplotlib import MatplotlibBackend as _PS_BK
    _PS_TARGET_MAX_IN = 12.0   # bound the longer canvas edge (inches) -> ~2400 px at the dpi below
    _PS_DPI = 200              # sharp text, ~5 MP output (not a 150-250 MP decompression bomb)
    _PS_FONT_MIN_PT = 12.0     # naked-eye floor: 12 pt @ 200 dpi = ~33 px tall
    _PS_FONT_MAX_PT = 36.0     # ceiling so one label cannot swamp / overlap the figure
    _ps_init0 = _PS_BK.__init__
    def _ps_init1(self, x_min, x_max, y_min, y_max):
        _ps_init0(self, x_min, x_max, y_min, y_max)
        _sx = abs(float(x_max) - float(x_min))
        _sy = abs(float(y_max) - float(y_min))
        _s = _PS_TARGET_MAX_IN / max(_sx, _sy, 1e-9)
        self._fig.set_size_inches(max(_sx * _s, 0.5), max(_sy * _s, 0.5), forward=True)
    def _ps_save1(self, filename):
        try:
            for _t in list(getattr(self._axes, "texts", [])):
                _fs = float(_t.get_fontsize())
                _t.set_fontsize(min(max(_fs, _PS_FONT_MIN_PT), _PS_FONT_MAX_PT))
        except Exception:
            pass
        self._fig.savefig(filename, dpi=_PS_DPI)
    _PS_BK.__init__ = _ps_init1
    _PS_BK.save = _ps_save1
except Exception as _ps_err:
    print("WARN: pysketcher render normalisation not applied: %r" % (_ps_err,))
'''


def _render_chart(spec: dict, charts_dir: Path, verbose: bool = True,
                  err_sink: list | None = None) -> str | None:
    """Execute a chart_specifications python_code block and return the PNG path.

    The code runs in a subprocess so matplotlib state cannot leak.  The variable
    ``OUTPUT_PATH`` is injected — the code must call
    ``plt.savefig(OUTPUT_PATH, ...)`` to produce the image.
    Returns the relative path ``charts/<filename>.png`` on success, ``None`` on
    failure. On failure the concrete reason (forbidden token, the subprocess
    traceback tail, "wrote no PNG", timeout, ...) is appended to ``err_sink`` when
    one is provided, so the caller can surface the REAL pysketcher error to the
    audit/fix loop instead of an opaque "did not render" the fixer can't act on.
    """
    import subprocess
    import tempfile

    code = spec.get("python_code", "")
    chart_id = spec.get("chart_id", "chart")
    out_name = f"{chart_id}.png"
    out_path = charts_dir / out_name

    def _fail(reason: str) -> None:
        if err_sink is not None:
            err_sink.append(reason)
        if verbose:
            print(f"    WARN: chart {chart_id} {reason}")
        return None

    if not code:
        return _fail("has no python_code")

    # Static safety reject (defense-in-depth; the code already runs in a subprocess but must not
    # touch the OS / network). Applies to finance charts AND use_image figures.
    _forbidden = ("import os", "import sys", "subprocess", "open(", "socket", "eval(", "exec(",
                  "__import__", "os.", "sys.")
    _hit = next((tok for tok in _forbidden if tok in code), None)
    if _hit:
        return _fail(f"rejected: forbidden token {_hit!r} in python_code -- remove it")
    # Inject a HEADLESS Agg backend (figure_render.py forced it at import; the LLM examples /
    # finance charts do not -> a default GUI backend can raise on a headless host) + OUTPUT_PATH.
    preamble = ('import matplotlib\nmatplotlib.use("Agg")\n'
                f'OUTPUT_PATH = r"{out_path}"\n')
    # Pysketcher figures (use_image): normalise canvas size + dpi + font legibility so labels are
    # visible to the naked eye and never a 150-250 MP bomb (see _PYSKETCHER_RENDER_PATCH). Finance /
    # matplotlib charts set their own figsize and are left untouched.
    if "pysketcher" in code:
        preamble += _PYSKETCHER_RENDER_PATCH
    full_code = preamble + code

    # Write to a temp .py file, execute, then delete
    tmp = tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", dir=charts_dir, delete=False, encoding="utf-8",
    )
    try:
        tmp.write(full_code)
        tmp.close()
        result = subprocess.run(
            [sys.executable, tmp.name],
            # §7.1 -- decode as UTF-8, not the locale codepage: a pysketcher/matplotlib script whose
            # traceback or warning carries a unicode label (±, Å, θ, superscripts) would otherwise
            # kill subprocess's reader thread and surface as result.stderr being None. Same defect
            # class as _run(). LIVE on physics: figures are gated to 12 domains.
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
        )
        failed_py = charts_dir / f"{chart_id}.FAILED.py"
        if result.returncode != 0 or not out_path.exists():
            # Persist the exact code (with injected preamble) that failed, so it can be re-run and
            # debugged by hand -- otherwise the temp file is deleted and nothing is left to inspect.
            failed_py.write_text(full_code, encoding="utf-8")
        if result.returncode != 0:
            # Surface the actual traceback TAIL (the exception line lives at the end) so the fixer
            # sees e.g. a pysketcher API misuse or "ModuleNotFoundError: No module named 'pysketcher'".
            return _fail("python_code raised when executed:\n"
                         + ((result.stderr or "").strip()[-700:] or "(no stderr captured)")
                         + f"\n(the failing script is saved at {failed_py})")
        if not out_path.exists():
            return _fail("python_code ran without error but wrote no PNG -- it MUST end with "
                         f"fig.save(OUTPUT_PATH) (the script is saved at {failed_py})")
        # Persist the chart code next to the PNG for auditability; clear any stale FAILED.py
        saved_py = charts_dir / f"{chart_id}.py"
        saved_py.write_text(full_code, encoding="utf-8")
        failed_py.unlink(missing_ok=True)
        if verbose:
            print(f"    chart {chart_id} -> {charts_dir.name}/{out_name}")
        return f"{charts_dir.name}/{out_name}"
    except subprocess.TimeoutExpired:
        return _fail("render timed out (60s)")
    except Exception as e:
        return _fail(f"render harness error: {e}")
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def _gt_output_values(case_result: dict) -> list[float]:
    """Numeric GT OUTPUT values for the case (scalar outputs, vector/tensor components AND their
    magnitude), to guard figure leakage -- a figure carries INPUTS only, never a GT output (C8-2)."""
    import math
    vals: list[float] = []
    steps = (case_result.get("canonical", {}).get("ground_truth", {}) or {}).get("steps", [])
    for s in steps:
        o = s.get("output")
        if isinstance(o, (int, float)) and not isinstance(o, bool):
            vals.append(float(o))
        og = s.get("output_gt") or {}
        ov = og.get("value")
        if isinstance(ov, (int, float)) and not isinstance(ov, bool):
            vals.append(float(ov))
        comps: list[float] = []
        for comp in (og.get("components") or []):
            v = comp.get("value")
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                vals.append(float(v)); comps.append(float(v))
        if len(comps) >= 2:  # vector/tensor magnitude (the old guard missed it)
            vals.append(math.sqrt(sum(c * c for c in comps)))
    return vals


def _guard_chart_gt_leak(spec: dict, gt_vals: list[float]) -> list[str]:
    """Scan a data_source chart/figure's VALUE-BEARING python_code -- text/annotate string labels +
    plotted data (axvline/axhline/scatter/plot/annotate args) -- for any GT-OUTPUT value. A figure
    carries INPUTS only (C8-2). Returns critical-issue strings (empty = clean). Axis limits, linspace
    bounds and colors are NOT scanned (avoids false positives). units-mix: also flags a GT value
    scaled by common non-SI magnitudes."""
    import re as _re
    if not gt_vals:
        return []
    code = spec.get("python_code", "") or ""
    if not code:
        return []
    bearing: list[str] = []
    for m in _re.finditer(r'(?:ax\.)?(?:text|annotate|axvline|axhline|scatter|plot)\s*\(([^)]*)\)', code):
        bearing.append(m.group(1))
    for m in _re.finditer(r'"[^"]*"|\'[^\']*\'', code):  # string labels anywhere
        bearing.append(m.group(0))
    blob = " ".join(bearing)
    nums = [float(x) for x in _re.findall(r'-?\d+\.\d+(?:[eE][-+]?\d+)?|-?\d+(?:[eE][-+]?\d+)?', blob)]
    scales = (1.0, 1e3, 1e-3, 1e2, 1e-2, 1e6, 1e-6, 1e9, 1e-9, 1.602176634e-19, 1.0 / 1.602176634e-19)
    issues: list[str] = []
    seen: set[float] = set()
    for gv in gt_vals:
        if gv in seen or gv == 0:
            continue
        for sc in scales:
            tgt = gv * sc
            band = abs(tgt) * 1e-3   # PURE relative band: an absolute floor would make tiny
            if band <= 0:            # (eV-scaled) targets match the ubiquitous plot coordinate 0
                continue
            if any(n != 0 and abs(n - tgt) <= band for n in nums):
                issues.append(f"C8-2: figure python_code encodes a GT-OUTPUT value (~{gv:.6g}) -- "
                              "a figure must carry INPUTS only, never a computed output")
                seen.add(gv)
                break
    return issues


def post_process_enrichment(
    case_result: dict, output_folder: Path, verbose: bool = True,
    enable_charts: bool = False, use_image: bool = False,
) -> dict:
    """Render finance charts (enable_charts) in Phase 1b. use_image FIGURES are rendered LATER
    (after audit_and_fix, via _render_use_image_figure) to figures/, so a fixer rewrite of the
    python_code can never leave a stale PNG."""
    chart_specs = case_result.get("chart_specifications", [])
    if chart_specs and not use_image:
        charts_dir = output_folder / "charts"
        charts_dir.mkdir(exist_ok=True)
        prompt_md = case_result.get("prompt_md", "")
        for spec in chart_specs:
            rel_path = _render_chart(spec, charts_dir, verbose=verbose)
            if rel_path:
                # Skip insertion if the LLM already linked this image
                if rel_path in prompt_md:
                    continue
                chart_id = spec.get("chart_id", "")
                title = spec.get("title", chart_id)
                img_link = f"![{title}]({rel_path})"
                # Insert image link after the first natural reference to this chart
                ref_patterns = [
                    f"[see {chart_id}",
                    f"[See {chart_id}",
                    f"Chart {chart_id.replace('chart_', '')}",
                    f"chart {chart_id.replace('chart_', '')}",
                ]
                inserted = False
                for pat in ref_patterns:
                    idx = prompt_md.find(pat)
                    if idx != -1:
                        eol = prompt_md.find("\n", idx)
                        if eol == -1:
                            eol = len(prompt_md)
                        prompt_md = prompt_md[:eol] + "\n\n" + img_link + prompt_md[eol:]
                        inserted = True
                        break
                if not inserted:
                    if enable_charts:
                        # Charts were explicitly requested — append even without
                        # a reference (the audit will flag the missing reference)
                        prompt_md += f"\n\n{img_link}\n"
                    elif verbose:
                        # Charts not requested — LLM generated one voluntarily
                        # but no question references it. Drop it.
                        print(f"    chart {chart_id} has no reference in prompt_md — skipping")
        case_result["prompt_md"] = prompt_md

    return case_result


def _render_use_image_figure(case_result: dict, output_folder: Path,
                             verbose: bool = True, err_sink: list | None = None) -> list[str]:
    """Render the use_image 'figure_1' data_source chart_spec to figures/figure_1.png (+ the
    inspectable figures/figure_1.py). Called from inside audit_and_fix's figure_check (after each fix
    round), so the LAST render always reflects the fixer's final python_code and no stale PNG is left.
    Leak-guards the post-fix code (a figure carries INPUTS only), sets case_result['figure_rendered'],
    and links it in prompt_md as 'Figure 1'. Returns C8-2 leak issues (empty = clean; non-empty are
    routed to the fix loop and only fail+regenerate the case if still unrepaired after the fix budget)."""
    specs = case_result.get("chart_specifications", []) or []
    fig = next((s for s in specs if isinstance(s, dict)
                and s.get("chart_id") == "figure_1" and s.get("role") == "data_source"), None)
    if not fig:
        return []
    issues = _guard_chart_gt_leak(fig, _gt_output_values(case_result))
    if issues:
        return issues  # leaked a GT output -> do NOT render; case fails + regenerates
    figures_dir = output_folder / "figures"
    figures_dir.mkdir(exist_ok=True)
    rel = _render_chart(fig, figures_dir, verbose=verbose, err_sink=err_sink)   # figures/figure_1.png + .py
    if rel:
        case_result["figure_rendered"] = rel
        pm = case_result.get("prompt_md", "")
        if rel not in pm:
            title = fig.get("title") or "Figure 1"
            case_result["prompt_md"] = pm + f"\n\n![{title}]({rel})\n"
    return []


def _figure_issues(case_result: dict, gt_json: dict, output_folder: Path,
                   verbose: bool = True) -> list[str]:
    """Render + validate the use_image 'figure_1' and return blocking issues (empty = OK).

    Recomputes image_only_inputs from the CURRENT case_result on every call, so it re-checks
    correctly after audit_and_fix's fixer ADDS or repairs the figure. Mutates case_result
    (figure_rendered + the 'Figure 1' link in prompt_md). This is the deterministic counterpart to
    the LLM audit's C18: it actually EXECUTES the matplotlib code and confirms the read-off datum is
    a real scalar leaf input that is present in the figure code. Wired into audit_and_fix via the
    figure_check hook so a missing/broken figure is repaired in the fix loop, not a full regen."""
    import re as _re
    issues: list[str] = []
    domain = case_result.get("domain", "")
    specs = case_result.get("chart_specifications") or []
    fig_spec = next((s for s in specs if isinstance(s, dict) and s.get("chart_id") == "figure_1"), None)
    refs_fig = "figure 1" in (case_result.get("prompt_md") or "").lower()
    img_keys = [k for k in (case_result.get("image_only_inputs") or []) if isinstance(k, str)]

    # DOMAIN GATE (system prompt section 10): a figure is rendered ONLY for the 12 figure-eligible
    # domains. For any other domain there must be NO figure, even when --use-image is set.
    if not _figure_allowed(domain):
        if fig_spec or refs_fig or img_keys:
            issues.append(
                f"use_image: domain '{domain}' is NOT figure-eligible -- remove the figure: delete the "
                "figure_1 chart_specifications entry, set image_only_inputs=[], and remove any 'Figure "
                "1' reference from prompt_md. Author the case data-only (all givens stated in text).")
        return issues

    inp = (gt_json.get("inputs") or {})
    # The read-off MUST be an EXPLICIT image_only_inputs key that is a real scalar leaf input of THIS
    # case (recomputed from the frozen GT inputs) -- not the finance keyword heuristic, which could
    # otherwise populate it and mask a decorative figure.
    valid_img = {k: inp[k] for k in img_keys
                 if isinstance(inp.get(k), (int, float)) and not isinstance(inp.get(k), bool)}
    if not valid_img:
        issues.append("use_image: Figure 1 carries NO read-off datum (image_only_inputs is empty or "
                      "invalid) -- a use_image figure must encode >=1 required given the model "
                      "measures/reads off it, not be a decorative schematic")
    bad = [k for k in img_keys if k not in valid_img]
    if bad:
        issues.append(f"use_image: image_only_inputs {bad} are not scalar leaf inputs of this case")

    # PACKAGE + NO-CLUE gate: pysketcher only (never matplotlib/pyfreebody); the read-off is MEASURED
    # off the to-scale geometry, never PRINTED as a text label on the figure.
    code = (fig_spec or {}).get("python_code", "") or ""
    if fig_spec:
        if "pysketcher" not in code:
            issues.append("use_image: figure_1 must be drawn with pysketcher (import pysketcher) -- "
                          "matplotlib/pyfreebody figures are not allowed")
        if "pyfreebody" in code:
            issues.append("use_image: figure_1 uses pyfreebody -- not allowed; draw with pysketcher")
        if "matplotlib.pyplot" in code or "pyplot" in code or "plt." in code:
            issues.append("use_image: figure_1 uses matplotlib.pyplot -- not allowed; draw with pysketcher")
        if "save(OUTPUT_PATH)" not in code:
            issues.append("use_image: figure_1 pysketcher code must end with fig.save(OUTPUT_PATH)")
        strlits = _re.findall(r'"[^"]*"', code) + _re.findall(r"'[^']*'", code)
        label_nums = [float(x) for x in _re.findall(
            r'-?\d+\.\d+(?:[eE][-+]?\d+)?|-?\d+(?:[eE][-+]?\d+)?', " ".join(strlits))]
        for k, v in valid_img.items():
            if isinstance(v, (int, float)) and not isinstance(v, bool) and v != 0:
                if any(abs(n - v) <= abs(v) * 1e-3 for n in label_nums):
                    issues.append(
                        f"use_image: read-off value {k}={v:g} is PRINTED as a label on Figure 1 -- "
                        "no-clue rule: encode it ONLY in the drawn geometry/scale (the model must "
                        "MEASURE it), never as printed text")

    render_err: list[str] = []
    issues += _render_use_image_figure(case_result, output_folder, verbose=verbose, err_sink=render_err)
    issues += _verify_chart_only_inputs(case_result, valid_img, verbose=verbose)
    if not case_result.get("figure_rendered"):
        msg = "use_image requested but figure_1 did not render -> figures/figure_1.png missing"
        if render_err:
            # Hand the fixer the REAL reason (pysketcher traceback / missing module / no fig.save) so
            # it can repair the python_code instead of re-emitting the same broken figure each round.
            msg += " || RENDER FAILURE (read and FIX the python_code accordingly): " + render_err[-1]
        issues.append(msg)
    elif "figure 1" not in case_result.get("prompt_md", "").lower():
        issues.append("use_image: prompt_md must reference 'Figure 1'")
    return issues


# ---------------------------------------------------------------------------
# Single case pipeline: GT -> prose -> audit -> write
# ---------------------------------------------------------------------------

def run_combined_case(
    seed_eq_ids: list[str],
    seed: int,
    max_depth: int,
    dkg_path: str,
    turnkey: str,
    agent_profile: str,
    rubric_toon: str,
    output_dir: Path,
    model: str,
    verbose: bool,
    case_prefix: str = "case",
    enable_charts: bool = False,
    enable_temporal_disruption: bool = False,
    format_override: str | None = None,
    gt_only: bool = False,
    data_source: "DataSource | None" = None,
    physics_ctx: dict | None = None,
) -> dict:
    """Generate a single case that covers ALL seeds by merging their chains.

    When gt_only=True, only ground_truth.json and rubric.json are written.
    A subsequent run without gt_only detects these files (no prompt.md)
    and resumes from prose generation (Phase 1).
    """
    from data_source import FabricatorDataSource, apply_real_data
    if data_source is None:
        data_source = FabricatorDataSource()
    # Count only "real" cases (those with ground_truth.json) when numbering. A token-only ZOMBIE
    # folder (left by a deleted/failed attempt) must NOT bump the next number -- a retry should REUSE
    # the freed slot, and only a genuinely new battery member should advance it. [bug: deleted case_1
    # was minting case_2 because the resurrected token_usage.json folder inflated len(existing)]
    existing = [d.name for d in output_dir.iterdir()
                if d.is_dir() and d.name.startswith(case_prefix)
                and (d / "ground_truth.json").exists()] if output_dir.exists() else []

    # Combined = ONE case per output dir, so a re-run must be idempotent. Scan existing folders:
    #   COMPLETE (ground_truth.json + prompt.md)        -> SKIP (done; don't recompute/duplicate)
    #   INCOMPLETE (GT but no prompt.md; prior --gt-only / interrupted / failed-prose run)
    #                                                    -> RESUME (reuse the expensive GT, skip Phase 0)
    _resume_target = None
    _complete_existing = None
    if not gt_only:
        for d_name in sorted(existing):
            d_path = output_dir / d_name
            if not (d_path / "ground_truth.json").exists():
                continue
            if (d_path / "prompt.md").exists():
                _complete_existing = _complete_existing or d_name
            else:
                _resume_target = _resume_target or d_name

    if _resume_target:
        case_id = _resume_target
    elif _complete_existing:
        print(f"  SKIP {_complete_existing} (already exists; GT not recomputed)")
        return {"case_id": _complete_existing, "status": "skipped"}
    else:
        case_num = len(existing) + 1
        case_id = f"{case_prefix}_{case_num}"

    _gt_path = output_dir / case_id / "ground_truth.json"
    _prompt_path = output_dir / case_id / "prompt.md"
    _gt_exists = _gt_path.exists()

    # Full case already done -> skip
    if _gt_exists and _prompt_path.exists():
        print(f"  SKIP {case_id} (already exists)")
        return {"case_id": case_id, "status": "skipped"}

    # GT+rubric already written by prior --gt-only run -> skip
    if _gt_exists and gt_only:
        print(f"  SKIP {case_id} (GT+rubric already exist)")
        return {"case_id": case_id, "status": "skipped"}

    # Resume: GT+rubric exist from prior --gt-only, no prompt yet.
    # Load saved artefacts, skip Phase 0.
    _resuming = _gt_exists and not _prompt_path.exists()
    if _resuming:
        if verbose:
            print(f"  [{time.strftime("%H:%M:%S")}] RESUME {case_id} "
                  f"(GT+rubric exist, continuing to prose)")
        gt_json = json.loads(_gt_path.read_text(encoding="utf-8"))
        rubric_json = json.loads(
            (output_dir / case_id / "rubric.json").read_text(encoding="utf-8"))
        merged_case_dict = {"world": {}}
        # A GT written by a prior --gt-only run skipped the LLM edge gate (keyless run); gate it
        # now, before any prose is authored on top of a semantically-broken chain.
        _ms_resume = gt_json.get("multistep") or {}
        if _MULTISTEP and _ms_resume.get("verified") and not _ms_resume.get("edge_semantics"):
            _sem = _verify_multistep_edges_llm(
                _ms_resume, {s.get("func_name"): s for s in gt_json.get("steps", [])})
            if _sem:
                print(f"  C-MULTISTEP-EDGE gate FAILED for {case_id} (resume): " + " | ".join(_sem))
                return {"case_id": case_id, "status": "failed",
                        "reason": "C-MULTISTEP-EDGE: " + "; ".join(_sem)}
            _ms_resume["edge_semantics"] = "llm-pass" if _sem == [] else "llm-unavailable"

    if not _resuming:
        # C-MULTISTEP-EDGE (LLM semantic gate) -- deliberately BEFORE Phase 0: the gate needs
        # only the chain contract + the corpus docstrings, never the fabricated values, and
        # Phase 0's value-chooser call is the expensive part of a combined run. A pun chain
        # (case_17's ratio->exponent; lyth_bound->epsilon_sr) now costs seconds, not minutes.
        # Skipped on --gt-only (keyless); a gt-only-written GT is gated on the RESUME path.
        _edge_sem = ""
        if _MULTISTEP and _MULTISTEP_MARKER and not gt_only:
            _sem = _verify_multistep_edges_llm(_MULTISTEP_MARKER)
            if _sem is None:
                print("    WARN: C-MULTISTEP-EDGE LLM gate unavailable -- relying on the "
                      "audit-side C-MULTISTEP(e) check")
                _edge_sem = "llm-unavailable"
            elif _sem:
                print(f"  C-MULTISTEP-EDGE gate FAILED for {case_id}: " + " | ".join(_sem))
                return {"case_id": case_id, "status": "failed",
                        "reason": "C-MULTISTEP-EDGE: " + "; ".join(_sem)}
            else:
                _edge_sem = "llm-pass"

        # Phase 0: compute GT for each seed, then merge
        all_steps: list[dict] = []
        all_inputs: dict = {}
        all_rubric_items: list[dict] = []
        all_exec_order: list[str] = []
        merged_case_dict: dict | None = None
        seen_eq_ids: set[str] = set()

        for eq_id in [None]:  # physics: ONE combined slice over ALL equations (not per-seed merge)
            if verbose:
                print(f"  [{time.strftime('%H:%M:%S')}] Phase 0: combined GT over "
                      f"{len(seed_eq_ids)} equations")
            case_dict = compute_ground_truth_for_seed(
                "", dkg_path, seed, max_depth,
                value_chooser=(physics_ctx or {}).get("value_chooser"),
                eq_ids=list(seed_eq_ids),
                require_frame_change=bool(((physics_ctx or {}).get("opts") or {}).get("require_frame_change")))
            if case_dict is None:
                print(f"  WARNING: GT failed for {eq_id}, skipping")
                continue

            # Try real data source; falls back to fabricator per variable
            case_dict, _prov, _real_pct = apply_real_data(data_source, case_dict, verbose=verbose)
            _origin = "real" if _real_pct == 1.0 else "mixed" if _real_pct > 0 else "fabricated"
            _prov, _origin = _merge_anchor_provenance(case_dict, _prov, _origin)

            gt = build_gt_json(case_dict, case_id, data_origin=_origin, inputs_provenance=_prov, real_data_pct=_real_pct)
            """
            Knowledge graph creation is the key

            rubrics are created based on the data stored in dkg_enriched.json
              The actual field population happens in
              decompose_and_enrich.py:
              - build_variable_nodes() (line 359) —
              maps raw graph data →
              VariableNode-shaped dicts
              - build_equation_nodes() (line 617) —
              maps raw graph data →
              EquationNode-shaped dicts, including
              implicit_constraints, edge_cases,
              overlays from the
              constraint_graph.satellites and analysis
               fields of the source graph

            Where edge cases originate: Phase D (LLM enrichment)

              Claude/LLM analyzes each equation during
               Phase D and produces
              edge_case_behavior[] entries in
              variable_enrichment_with_rag.json. These
               describe boundary behaviors like "If
              eps_next = 0, the capitalized earnings
              component is zero".

              2. Where edge cases become graph nodes:
              Phase G (constraint graph builder)

              The Go parser (Phase G) reads the
              enrichment output and creates typed
              EDGE_CASE satellite nodes attached to
              their parent equation


              The full chain
                  Phase D: LLM enrichment →
                  edge_case_behavior[] per equation
                      ↓
                  Phase G: Go constraint graph builder →
                  EDGE_CASE satellite nodes in
                  constraint_graph_ir.json
                      ↓
                  tracer_kb_graph_full.json (merges all
                  phases)
                      ↓
                  decompose_and_enrich.py: reads
                  eq["constraint_graph"]["satellites"]
                  where node_type == "EDGE_CASE"
                      ↓
                  dkg_enriched.json: equation nodes with
                  edge_cases[] array

                  The script doesn't determine what is an
                  edge case — it just passes through what
                  the LLM (Phase D) identified and the Go
                  parser (Phase G) structured as EDGE_CASE
                   nodes.
            """
            rubric = build_rubric_json(case_dict, case_id, data_origin=_origin, inputs_provenance=_prov, real_data_pct=_real_pct)

            # Merge steps (skip duplicates)
            for step in gt["steps"]:
                if step["equation_id"] not in seen_eq_ids:
                    all_steps.append(step)
                    seen_eq_ids.add(step["equation_id"])

            # Merge execution order (skip duplicates)
            for eid in gt["execution_order"]:
                if eid not in seen_eq_ids:
                    all_exec_order.append(eid)

            # Merge inputs
            all_inputs.update(gt.get("inputs", {}))

            # Merge rubric items (skip duplicate item_ids)
            existing_ids = {it["item_id"] for it in all_rubric_items}
            for item in rubric["items"]:
                if item["item_id"] not in existing_ids:
                    all_rubric_items.append(item)
                    existing_ids.add(item["item_id"])

            if merged_case_dict is None:
                merged_case_dict = case_dict

        if not all_steps:
            return {"case_id": case_id, "status": "failed", "reason": "all GT computations failed"}

        # Rebuild execution order from steps if needed
        if not all_exec_order:
            all_exec_order = [s["equation_id"] for s in all_steps]

        gt_json = {
            "case_id": case_id,
            "n_steps": len(all_steps),
            "execution_order": all_exec_order,
            "inputs": all_inputs,
            "steps": all_steps,
        }

        # Re-number rubric item IDs to avoid collisions
        for i, item in enumerate(all_rubric_items):
            prefix = item["item_id"].split("_")[0]
            item["item_id"] = f"{prefix}_{i + 1:03d}"

        rubric_json = {
            "case_id": case_id,
            "total_items": len(all_rubric_items),
            "items": all_rubric_items,
        }


        if gt_json["n_steps"] < 1:
            return {"case_id": case_id, "status": "failed", "reason": f"only {gt_json['n_steps']} steps"}

        # C-MULTISTEP GT gate (chain side; BEFORE prose, NOT prose-fixable): the declared y_as_x
        # chain must have actually routed -- otherwise the case is not multistep (the final answer
        # would not depend on the intermediates) and it is rejected so the driver draws a new stack.
        # On success the verified marker is stamped onto ground_truth.json (the examine gate and the
        # alibaba split key off it), routed param_keys leave `inputs`, and interior rubric items
        # demote to implicit visibility.
        if _MULTISTEP and _MULTISTEP_MARKER:
            _ms_issues = _verify_multistep_chain(gt_json, _MULTISTEP_MARKER)
            if _ms_issues:
                print(f"  C-MULTISTEP GT gate FAILED for {case_id}: " + " | ".join(_ms_issues))
                return {"case_id": case_id, "status": "failed",
                        "reason": "C-MULTISTEP: " + "; ".join(_ms_issues)}
            _apply_multistep_marker(gt_json, rubric_json, _MULTISTEP_MARKER)
            if _edge_sem:
                gt_json["multistep"]["edge_semantics"] = _edge_sem

        if verbose:
            print(f"  [{time.strftime('%H:%M:%S')}] Combined: {gt_json['n_steps']} steps, "
                  f"{rubric_json['total_items']} rubric items from {len(seed_eq_ids)} seeds")


    # -- gt_only: write GT + rubric and stop before prose generation --
    if gt_only:
        _folder = output_dir / case_id
        _folder.mkdir(parents=True, exist_ok=True)
        (_folder / "ground_truth.json").write_text(
            json.dumps(gt_json, indent=2, ensure_ascii=False), encoding="utf-8")
        (_folder / "rubric.json").write_text(
            json.dumps(rubric_json, indent=2, ensure_ascii=False), encoding="utf-8")
        if verbose:
            print(f"  [{time.strftime("%H:%M:%S")}] GT-only: "
                  f"wrote ground_truth.json + rubric.json -> {case_id}")
        return {
            "case_id": case_id,
            "status": "gt_only",
            "n_steps": gt_json["n_steps"],
            "n_rubric": rubric_json["total_items"],
            "seeds_used": seed_eq_ids,
        }

    # Persist GT + rubric NOW (the value_chooser work is done and is the expensive part) so a
    # prose/audit failure or a re-run RESUMES from here instead of recomputing GT. _resuming
    # (ground_truth.json on disk + no prompt.md) then skips Phase 0 on the next run.
    _gt_folder = output_dir / case_id
    _gt_folder.mkdir(parents=True, exist_ok=True)
    (_gt_folder / "ground_truth.json").write_text(
        json.dumps(gt_json, indent=2, ensure_ascii=False), encoding="utf-8")
    (_gt_folder / "rubric.json").write_text(
        json.dumps(rubric_json, indent=2, ensure_ascii=False), encoding="utf-8")

    # Phase 1: prose (format_seed derived from case seed for reproducibility)
    case_result = generate_case_prose(
        merged_case_dict, gt_json, rubric_json, turnkey, agent_profile, rubric_toon,
        case_id, model, verbose,
        enable_charts=enable_charts,
        enable_temporal_disruption=enable_temporal_disruption,
        format_override=format_override,
        format_seed=seed,
        physics_ctx=physics_ctx,
    )
    if case_result is None:
        return {"case_id": case_id, "status": "failed", "reason": "prose generation failed"}

    # Phase 1b: render finance charts (use_image FIGURES are rendered AFTER audit, below)
    folder = output_dir / case_id
    folder.mkdir(parents=True, exist_ok=True)
    _ui = bool(((physics_ctx or {}).get("opts") or {}).get("use_image"))
    _img_keys = [k for k in (case_result.get("image_only_inputs") or []) if isinstance(k, str)]
    # A physics FIGURE is in play if the flag is set OR the case actually carries / references one
    # (a chart_id="figure_1" spec, or prompt_md mentions "Figure 1"). Detecting it INDEPENDENTLY of
    # the _ui flag is the fix for the decorative-figure leak: the old guard was gated on _ui alone,
    # so a figure emitted/referenced on a path where _ui was false bypassed the read-off check.
    _specs = case_result.get("chart_specifications") or []
    _has_fig_spec = any(isinstance(s, dict) and s.get("chart_id") == "figure_1" for s in _specs)
    _refs_fig = "figure 1" in (case_result.get("prompt_md") or "").lower()
    _is_fig = bool(_ui or _has_fig_spec or _refs_fig)
    case_result = post_process_enrichment(case_result, folder, verbose=verbose,
                                          enable_charts=enable_charts, use_image=_is_fig)

    # Phase 2: audit + fix loop. chart_only_inputs (finance keyword OR use_image image_only_inputs)
    # are separated so C2 ignores them (not in text) and C15 checks them (present in figure code).
    audit_gt = _prepare_audit_gt(gt_json, enable_charts, use_image=_is_fig, image_only_keys=_img_keys)
    rubric_json = _widen_chart_extraction_tolerance(rubric_json, audit_gt.get("chart_only_inputs", {}))
    # finance charts rendered in Phase 1b -> verify now; use_image figures render inside the fix loop.
    chart_violations = ([] if _is_fig else _verify_chart_only_inputs(
        case_result, audit_gt.get("chart_only_inputs", {}), verbose=verbose))
    # FIGURE repair-in-loop: render + validate figure_1 as part of EACH audit pass (figure_check) so
    # the fixer (FIX_SYSTEM C18) can ADD or repair a missing/broken figure IN PLACE instead of the
    # case failing outright and forcing a full regen. prepare_gt re-separates the carved read-off key
    # per round, so the LLM audit's C2 never demands a value the fixer just moved onto the figure.
    def _prep_gt(cr: dict) -> dict:
        keys = [k for k in (cr.get("image_only_inputs") or []) if isinstance(k, str)]
        return _prepare_audit_gt(gt_json, enable_charts, use_image=_is_fig, image_only_keys=keys)
    def _fig_check(cr: dict) -> list[str]:
        return _figure_issues(cr, gt_json, folder, verbose=verbose) if _is_fig else []
    # Record the use_image flag ON the case BEFORE auditing, so it survives every fix round and
    # the audit prompt can state it authoritatively (C18 clauses 5a/5b). Without this the auditor
    # only ever saw figure context when a figure existed -- so with the flag OFF it was never told,
    # and a dangling "Figure 1" reference passed with n_critical=0.
    case_result = {**case_result, "use_image": bool(_is_fig)}
    case_result, audit_report = audit_and_fix(
        case_result, gt_json, rubric_json, model=model, verbose=verbose,
        figure_check=_fig_check, prepare_gt=_prep_gt,
    )
    # Widen chart-extraction tolerance for the FINAL figure read-off key(s) -- the fixer may have
    # carved a new one onto Figure 1 during the loop (the pre-loop widen only saw the original keys).
    if _is_fig:
        _fk = [k for k in (case_result.get("image_only_inputs") or []) if isinstance(k, str)]
        _inp_all = (gt_json.get("inputs") or {})
        _final_chart_only = {k: _inp_all[k] for k in _fk
                             if isinstance(_inp_all.get(k), (int, float)) and not isinstance(_inp_all.get(k), bool)}
        if _final_chart_only:
            rubric_json = _widen_chart_extraction_tolerance(rubric_json, _final_chart_only)
    # finance enable_charts violations are a static post-check (not repaired by the fixer here).
    if chart_violations:
        audit_report.setdefault("critical_issues", []).extend(chart_violations)
        audit_report["passed"] = False

    # ---- Deterministic post-fix verifiers (§3.1 / §3.2 / §3.4-C33) --------------------------
    # Run AFTER the fix loop because the fixer rewrites prompt_md and can introduce any of these.
    # C31 (answer-type parity): the prompt may not demand an answer TYPE the frozen GT is not. The
    # physics GT is a scalar or a bool (schema.SubQuestion.gt_value: float | bool), so a categorical
    # ask with no stated numeric encoding, or a boolean-predicate output, is unpassable -- the grader
    # extracts a number and grades None as wrong on every trial.
    parity_violations = _verify_answer_type_parity(case_result, gt_json, verbose=verbose)
    if parity_violations:
        audit_report.setdefault("critical_issues", []).extend(parity_violations)
        audit_report["passed"] = False
    # C11 (GT coverage): never ask for a value the GT does not contain. The ceiling is the number of
    # gradable gt_ deliverables, NOT one -- physics is compound-sequential by design (R6), so a case
    # revealing N questions against N deliverables is correct and must not be flagged; under-revealing
    # is also correct, since interior waypoints are meant to stay hidden.
    coverage_violations = _verify_question_gt_coverage(
        case_result, gt_json, rubric_json, verbose=verbose,
    )
    if coverage_violations:
        audit_report.setdefault("critical_issues", []).extend(coverage_violations)
        audit_report["passed"] = False
    # C33 (physical domain), GT arm only: an out-of-domain frozen value is NOT prose-fixable, so it is
    # raised here rather than in the fix loop -- a critical issue at this point rejects the case and
    # the caller regenerates with a new numeric seed, which is the only thing that can fix a bad
    # number. Raising it inside the loop would burn the fix rounds and let the fixer "resolve" the
    # complaint by deleting the disclosure.
    phys_violations, _ = _verify_physical_plausibility(case_result, gt_json, verbose=verbose)
    if phys_violations:
        audit_report.setdefault("critical_issues", []).extend(phys_violations)
        audit_report["passed"] = False

    if not audit_report.get("passed", False):
        # Clean up failed case folder
        import shutil
        if folder.exists():
            shutil.rmtree(folder, ignore_errors=True)
        if verbose:
            print(f"  [{time.strftime('%H:%M:%S')}] Removed failed case folder: {case_id}")
        return {
            "case_id": case_id,
            "status": "audit_failed",
            "reason": "; ".join(audit_report.get("critical_issues", [])[:3]),
            "n_steps": gt_json["n_steps"],
            "seeds_used": seed_eq_ids,
        }

    # Phase 3: write
    folder = write_factory_folder(output_dir, case_id, gt_json, rubric_json, case_result, audit_report,
                                  physics_ctx=physics_ctx)

    return {
        "case_id": case_id,
        "status": "success",
        "folder": str(folder),
        "n_steps": gt_json["n_steps"],
        "n_rubric": rubric_json["total_items"],
        "audit_passed": True,
        "seeds_used": seed_eq_ids,
    }


def run_one_case(
    seed_eq_id: str,
    seed: int,
    max_depth: int,
    dkg_path: str,
    turnkey: str,
    agent_profile: str,
    rubric_toon: str,
    output_dir: Path,
    model: str,
    verbose: bool,
    case_prefix: str = "case",
    enable_charts: bool = False,
    enable_temporal_disruption: bool = False,
    format_override: str | None = None,
    gt_only: bool = False,
    data_source: "DataSource | None" = None,
    physics_ctx: dict | None = None,
) -> dict:
    from data_source import FabricatorDataSource, apply_real_data
    if data_source is None:
        data_source = FabricatorDataSource()

    # Count only "real" cases (those with ground_truth.json) when numbering. A token-only ZOMBIE
    # folder (left by a deleted/failed attempt) must NOT bump the next number -- a retry should REUSE
    # the freed slot, and only a genuinely new battery member should advance it. [bug: deleted case_1
    # was minting case_2 because the resurrected token_usage.json folder inflated len(existing)]
    existing = [d.name for d in output_dir.iterdir()
                if d.is_dir() and d.name.startswith(case_prefix)
                and (d / "ground_truth.json").exists()] if output_dir.exists() else []

    # Before creating a new case, check for an incomplete one to resume
    # (GT exists but no prompt.md from a prior --gt-only run).
    _resume_target = None
    if not gt_only:
        for d_name in sorted(existing):
            d_path = output_dir / d_name
            if (d_path / "ground_truth.json").exists() and not (d_path / "prompt.md").exists():
                _resume_target = d_name
                break

    if _resume_target:
        case_id = _resume_target
    else:
        case_num = len(existing) + 1
        case_id = f"{case_prefix}_{case_num}"

    _gt_path = output_dir / case_id / "ground_truth.json"
    _prompt_path = output_dir / case_id / "prompt.md"
    _gt_exists = _gt_path.exists()

    # Full case already done -> skip
    if _gt_exists and _prompt_path.exists():
        print(f"  SKIP {case_id} (already exists)")
        return {"case_id": case_id, "status": "skipped"}

    # GT+rubric already written by prior --gt-only -> skip
    if _gt_exists and gt_only:
        print(f"  SKIP {case_id} (GT+rubric already exist)")
        return {"case_id": case_id, "status": "skipped"}

    # Resume: GT+rubric exist from prior --gt-only, no prompt yet
    _resuming = _gt_exists and not _prompt_path.exists()
    if _resuming:
        if verbose:
            print(f"  [{time.strftime('%H:%M:%S')}] RESUME {case_id} "
                  f"(GT+rubric exist, continuing to prose)")
        gt_json = json.loads(_gt_path.read_text(encoding="utf-8"))
        rubric_json = json.loads(
            (output_dir / case_id / "rubric.json").read_text(encoding="utf-8"))
        case_dict = {"world": {}}

    if not _resuming:
        # Phase 0: compute GT
        if verbose:
            print(f"  [{time.strftime('%H:%M:%S')}] Phase 0: GT computation -> {seed_eq_id} seed={seed}")
        case_dict = compute_ground_truth_for_seed(
            seed_eq_id, dkg_path, seed, max_depth,
            value_chooser=(physics_ctx or {}).get("value_chooser"),
            require_frame_change=bool(((physics_ctx or {}).get("opts") or {}).get("require_frame_change")))
        if case_dict is None:
            return {"case_id": case_id, "status": "failed", "reason": "GT computation failed"}

        # Try real data source; falls back to fabricator per variable
        case_dict, _prov, _real_pct = apply_real_data(data_source, case_dict, verbose=verbose)
        _origin = "real" if _real_pct == 1.0 else "mixed" if _real_pct > 0 else "fabricated"
        _prov, _origin = _merge_anchor_provenance(case_dict, _prov, _origin)

        gt_json = build_gt_json(case_dict, case_id, data_origin=_origin, inputs_provenance=_prov, real_data_pct=_real_pct)
        rubric_json = build_rubric_json(case_dict, case_id, data_origin=_origin, inputs_provenance=_prov, real_data_pct=_real_pct)


        if gt_json["n_steps"] < 1:
            return {"case_id": case_id, "status": "failed", "reason": f"only {gt_json['n_steps']} steps"}

    # -- gt_only: write GT + rubric and stop --
    if gt_only:
        _folder = output_dir / case_id
        _folder.mkdir(parents=True, exist_ok=True)
        (_folder / "ground_truth.json").write_text(
            json.dumps(gt_json, indent=2, ensure_ascii=False), encoding="utf-8")
        (_folder / "rubric.json").write_text(
            json.dumps(rubric_json, indent=2, ensure_ascii=False), encoding="utf-8")
        if verbose:
            print(f"  [{time.strftime('%H:%M:%S')}] GT-only: "
                  f"wrote ground_truth.json + rubric.json -> {case_id}")
        return {
            "case_id": case_id,
            "status": "gt_only",
            "n_steps": gt_json["n_steps"],
            "n_rubric": rubric_json["total_items"],
        }

    # Persist GT + rubric NOW (the value_chooser work is done and is the expensive part) so a
    # prose/audit failure or a re-run RESUMES from here instead of recomputing GT. _resuming
    # (ground_truth.json on disk + no prompt.md) then skips Phase 0 on the next run.
    _gt_folder = output_dir / case_id
    _gt_folder.mkdir(parents=True, exist_ok=True)
    (_gt_folder / "ground_truth.json").write_text(
        json.dumps(gt_json, indent=2, ensure_ascii=False), encoding="utf-8")
    (_gt_folder / "rubric.json").write_text(
        json.dumps(rubric_json, indent=2, ensure_ascii=False), encoding="utf-8")

    # Phase 1: prose (format_seed derived from case seed for reproducibility)
    case_result = generate_case_prose(
        case_dict, gt_json, rubric_json, turnkey, agent_profile, rubric_toon,
        case_id, model, verbose,
        enable_charts=enable_charts,
        enable_temporal_disruption=enable_temporal_disruption,
        format_override=format_override,
        format_seed=seed,
        physics_ctx=physics_ctx,
    )
    if case_result is None:
        return {"case_id": case_id, "status": "failed", "reason": "prose generation failed"}

    # Phase 1b: render finance charts (use_image FIGURES are rendered AFTER audit, below)
    folder = output_dir / case_id
    folder.mkdir(parents=True, exist_ok=True)
    _ui = bool(((physics_ctx or {}).get("opts") or {}).get("use_image"))
    _img_keys = [k for k in (case_result.get("image_only_inputs") or []) if isinstance(k, str)]
    # A physics FIGURE is in play if the flag is set OR the case actually carries / references one
    # (a chart_id="figure_1" spec, or prompt_md mentions "Figure 1"). Detecting it INDEPENDENTLY of
    # the _ui flag is the fix for the decorative-figure leak: the old guard was gated on _ui alone,
    # so a figure emitted/referenced on a path where _ui was false bypassed the read-off check.
    _specs = case_result.get("chart_specifications") or []
    _has_fig_spec = any(isinstance(s, dict) and s.get("chart_id") == "figure_1" for s in _specs)
    _refs_fig = "figure 1" in (case_result.get("prompt_md") or "").lower()
    _is_fig = bool(_ui or _has_fig_spec or _refs_fig)
    case_result = post_process_enrichment(case_result, folder, verbose=verbose,
                                          enable_charts=enable_charts, use_image=_is_fig)

    # Phase 2: audit + fix loop. chart_only_inputs (finance keyword OR use_image image_only_inputs)
    # are separated so C2 ignores them (not in text) and C15 checks them (present in figure code).
    audit_gt = _prepare_audit_gt(gt_json, enable_charts, use_image=_is_fig, image_only_keys=_img_keys)
    rubric_json = _widen_chart_extraction_tolerance(rubric_json, audit_gt.get("chart_only_inputs", {}))
    # finance charts rendered in Phase 1b -> verify now; use_image figures render inside the fix loop.
    chart_violations = ([] if _is_fig else _verify_chart_only_inputs(
        case_result, audit_gt.get("chart_only_inputs", {}), verbose=verbose))
    # FIGURE repair-in-loop: render + validate figure_1 as part of EACH audit pass (figure_check) so
    # the fixer (FIX_SYSTEM C18) can ADD or repair a missing/broken figure IN PLACE instead of the
    # case failing outright and forcing a full regen. prepare_gt re-separates the carved read-off key
    # per round, so the LLM audit's C2 never demands a value the fixer just moved onto the figure.
    def _prep_gt(cr: dict) -> dict:
        keys = [k for k in (cr.get("image_only_inputs") or []) if isinstance(k, str)]
        return _prepare_audit_gt(gt_json, enable_charts, use_image=_is_fig, image_only_keys=keys)
    def _fig_check(cr: dict) -> list[str]:
        return _figure_issues(cr, gt_json, folder, verbose=verbose) if _is_fig else []
    # Record the use_image flag ON the case BEFORE auditing, so it survives every fix round and
    # the audit prompt can state it authoritatively (C18 clauses 5a/5b). Without this the auditor
    # only ever saw figure context when a figure existed -- so with the flag OFF it was never told,
    # and a dangling "Figure 1" reference passed with n_critical=0.
    case_result = {**case_result, "use_image": bool(_is_fig)}
    case_result, audit_report = audit_and_fix(
        case_result, gt_json, rubric_json, model=model, verbose=verbose,
        figure_check=_fig_check, prepare_gt=_prep_gt,
    )
    # Widen chart-extraction tolerance for the FINAL figure read-off key(s) -- the fixer may have
    # carved a new one onto Figure 1 during the loop (the pre-loop widen only saw the original keys).
    if _is_fig:
        _fk = [k for k in (case_result.get("image_only_inputs") or []) if isinstance(k, str)]
        _inp_all = (gt_json.get("inputs") or {})
        _final_chart_only = {k: _inp_all[k] for k in _fk
                             if isinstance(_inp_all.get(k), (int, float)) and not isinstance(_inp_all.get(k), bool)}
        if _final_chart_only:
            rubric_json = _widen_chart_extraction_tolerance(rubric_json, _final_chart_only)
    # finance enable_charts violations are a static post-check (not repaired by the fixer here).
    if chart_violations:
        audit_report.setdefault("critical_issues", []).extend(chart_violations)
        audit_report["passed"] = False

    # ---- Deterministic post-fix verifiers (§3.1 / §3.2 / §3.4-C33) --------------------------
    # Run AFTER the fix loop because the fixer rewrites prompt_md and can introduce any of these.
    # C31 (answer-type parity): the prompt may not demand an answer TYPE the frozen GT is not. The
    # physics GT is a scalar or a bool (schema.SubQuestion.gt_value: float | bool), so a categorical
    # ask with no stated numeric encoding, or a boolean-predicate output, is unpassable -- the grader
    # extracts a number and grades None as wrong on every trial.
    parity_violations = _verify_answer_type_parity(case_result, gt_json, verbose=verbose)
    if parity_violations:
        audit_report.setdefault("critical_issues", []).extend(parity_violations)
        audit_report["passed"] = False
    # C11 (GT coverage): never ask for a value the GT does not contain. The ceiling is the number of
    # gradable gt_ deliverables, NOT one -- physics is compound-sequential by design (R6), so a case
    # revealing N questions against N deliverables is correct and must not be flagged; under-revealing
    # is also correct, since interior waypoints are meant to stay hidden.
    coverage_violations = _verify_question_gt_coverage(
        case_result, gt_json, rubric_json, verbose=verbose,
    )
    if coverage_violations:
        audit_report.setdefault("critical_issues", []).extend(coverage_violations)
        audit_report["passed"] = False
    # C33 (physical domain), GT arm only: an out-of-domain frozen value is NOT prose-fixable, so it is
    # raised here rather than in the fix loop -- a critical issue at this point rejects the case and
    # the caller regenerates with a new numeric seed, which is the only thing that can fix a bad
    # number. Raising it inside the loop would burn the fix rounds and let the fixer "resolve" the
    # complaint by deleting the disclosure.
    phys_violations, _ = _verify_physical_plausibility(case_result, gt_json, verbose=verbose)
    if phys_violations:
        audit_report.setdefault("critical_issues", []).extend(phys_violations)
        audit_report["passed"] = False

    if not audit_report.get("passed", False):
        import shutil
        if folder.exists():
            shutil.rmtree(folder, ignore_errors=True)
        if verbose:
            print(f"  [{time.strftime('%H:%M:%S')}] Removed failed case folder: {case_id}")
        return {
            "case_id": case_id,
            "status": "audit_failed",
            "reason": "; ".join(audit_report.get("critical_issues", [])[:3]),
            "n_steps": gt_json["n_steps"],
        }

    # Phase 3: write
    folder = write_factory_folder(output_dir, case_id, gt_json, rubric_json, case_result, audit_report,
                                  physics_ctx=physics_ctx)

    return {
        "case_id": case_id,
        "status": "success",
        "folder": str(folder),
        "n_steps": gt_json["n_steps"],
        "n_rubric": len(rubric_json["items"]),
        "audit_passed": True,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    import time
    # §7.1 -- Windows consoles and pipes default to the ANSI codepage (cp1252), which cannot encode
    # the characters physics prose is made of (ħ, μ, ∇, θ, ω, °, Å, m⁻¹, ±). Every print below can
    # carry them -- the audit/fix chatter (--verbose defaults to True), "ERROR: JSON parse failed for
    # <cid>: <model text>", the WARN lines -- and under cp1252 the FIRST such print raises
    # UnicodeEncodeError and kills the whole seed's generation. The caller then logs a generic "case
    # generation failed" and deletes the stack, so the real cause never surfaces. backslashreplace
    # (not strict UTF-8) so even a lone surrogate from a malformed model escape degrades to an escape
    # instead of a crash. _run() in orchestrate_evaluation_physics.py also exports PYTHONIOENCODING
    # for the subprocess it spawns; this covers a direct CLI run, where nothing else does.
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, "reconfigure"):
            try:
                _stream.reconfigure(encoding="utf-8", errors="backslashreplace")
            except (OSError, ValueError):
                pass
    parser = argparse.ArgumentParser(description="RLVR Case Generation System (RCGS)")
    parser.add_argument("--seeds", nargs="+", default=[], help="DKG equation seed IDs")
    parser.add_argument("--seed-file", help="JSON file with list of seed equation IDs")
    parser.add_argument("--n-per-seed", type=int, default=1, help="Cases per seed")
    parser.add_argument("--max-depth", type=int, default=6)
    parser.add_argument("--dkg", default=str(DKG_PATH))
    parser.add_argument("--config-dir", default=str(REPO_ROOT / "config"))
    parser.add_argument("--output-dir", default=str(OUTPUT_DIR))
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--max-workers", type=int, default=MAX_WORKERS)
    parser.add_argument("--case-prefix", default="case",
                        help="Prefix for case directory names (e.g. 'out_seeds_case' -> out_seeds_case_1)")
    parser.add_argument("--combined", action="store_true",
                        help="Merge all seeds into one combined case instead of one case per seed")
    parser.add_argument("--verbose", action="store_true", default=True)
    # RCGS-2 enrichment flags
    parser.add_argument("--format", default=None,
                        choices=["F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9"],
                        help="Force a specific scenario format (default: LLM chooses)")
    parser.add_argument("--textbook-only", action="store_true",
                        help="Pure textbook Q&A: pin format to F6 (Exam/Problem Set) and forbid any "
                             "email/memo/correspondence framing in prompt + ideal response (client requirement)")
    parser.add_argument("--add-audits", action="store_true",
                        help="Record a per-round/per-step audit trail into case_metadata.json"
                             "['audit_trail'] so the examine engine can attach it to "
                             "stumped.json/results.json (responsible-AI provenance).")
    parser.add_argument("--enable-charts", action="store_true",
                        help="Enable figure/chart generation in scenarios")
    parser.add_argument("--enable-temporal-disruption", action="store_true",
                        help="Enable breaking news / temporal disruption (S14)")
    # Physics difficulty flags. Frame/coordinate/units are PROMPT demands the step-2 LLM
    # judge verifies -- no deterministic transform GT.
    parser.add_argument("--use-stressors", action="store_true",
                        help="Plant the physics stressor suite")
    parser.add_argument("--use-diversion", action="store_true",
                        help="Plant exactly one PROCEDURAL_DIVERSION stressor (process framing that "
                             "lengthens the solution path; never changes the GT, the ask, or the "
                             "reporting; preserved verbatim through downstream question-rewriting)")
    parser.add_argument("--multistep", action="store_true",
                        help="make_question_multistep: the seeds file carries a routed y_as_x chain "
                             "marker {sink, edges}; author ONE question on the chain's sink, graded on "
                             "the final value only (requires --combined + the 'multistep' key in "
                             "--seed-file)")
    parser.add_argument("--use-fact-anchors", action="store_true",
                        help="Where the corpus TABULATES an input (Debye temperature by element, "
                             "cubic lattice constant by material, radiation weighting factor by "
                             "particle), draw the value from that table instead of sampling one, "
                             "and name the material in the prompt -- so the case runs on a real "
                             "physical constant rather than a plausible invention. Only fires for "
                             "the curated table->parameter bindings in the DKG (anchor_map); an "
                             "anchored value is never ranged by the value chooser and is redrawn "
                             "if it collides with a GT output.")
    parser.add_argument("--units-mix", choices=["off", "auto", "aggressive"], default="off",
                        help="Present givens in non-SI units the model must convert")
    parser.add_argument("--require-coordinate-transform", action="store_true",
                        help="Demand a coordinate-system change to solve")
    parser.add_argument("--require-frame-change", action="store_true",
                        help="Demand a reference-frame change to solve")
    parser.add_argument("--use-image", action="store_true",
                        help="Require >=1 figure-bearing sub-question")
    parser.add_argument("--phys-constants-state", action="store_true",
                        help="Require every physical constant used to be stated in prompt_md with its "
                             "numerical value + units at CODATA precision (C21)")
    parser.add_argument("--round-order-to-state", action="store_true",
                        help="Require prompt_md to state the reporting precision for every answer, in "
                             "SIGNIFICANT FIGURES ONLY (default 4, never fewer than 3), per the "
                             "rubric tolerance. DECIMAL PLACES ARE FORBIDDEN and are flagged "
                             "CRITICAL by audit C22: N sig figs bounds RELATIVE error at any "
                             "magnitude, N decimal places bounds only ABSOLUTE error, so a small "
                             "answer is destroyed and an obedient solver is graded wrong (C22)")
    parser.add_argument("--gt-only", action="store_true",
                        help="Only compute ground_truth.json + rubric.json, skip prose/charts/audit")
    parser.add_argument("--use-real-data-source", action="store_true",
                        help="Use real data from SQL database (with per-variable fallback to fabricated)")
    parser.add_argument("--db-path", type=str, default="",
                        help="Path to SQLite .db file (requires --use-real-data-source)")
    parser.add_argument("--physics-corpus", default=None,
                        help="Path to the trusted physics corpus .py (default: bundled)")
    args = parser.parse_args()
    if args.physics_corpus:
        global PHYSICS_CORPUS
        PHYSICS_CORPUS = Path(args.physics_corpus)

    config_dir = Path(args.config_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("RLVR Case Generation System (RCGS) - adapted from TCGS Alpha 2 v4")
    print("=" * 70)

    # Load config files
    print("\nLoading config files...")
    try:
        turnkey, agent_profile, rubric_toon = load_config_files(config_dir)
        print(f"  Turnkey:       {len(turnkey)} chars")
        print(f"  Agent profile: {len(agent_profile)} chars")
        print(f"  Rubric (.toon):{len(rubric_toon)} chars")
    except FileNotFoundError as e:
        print(f"ERROR: {e}")
        return 1

    # Collect seeds. The physics step-0 writes a DICT {domain, dynamical_problem, seeds};
    # a bare list of eq ids is also accepted.
    seeds = list(args.seeds)
    seed_domain = ""
    seed_problem = ""
    seed_multistep = None  # {"sink": func, "edges": [[up, down, pk], ...]} from the chain builder
    if args.seed_file:
        _raw = json.loads(Path(args.seed_file).read_text())
        if isinstance(_raw, dict):
            seed_domain = _raw.get("domain", "") or ""
            seed_problem = _raw.get("dynamical_problem", "") or ""
            seed_multistep = _raw.get("multistep") or None
            seeds.extend(_raw.get("seeds", []))
        else:
            seeds.extend(_raw)
    if not seeds:
        print("ERROR: provide --seeds or --seed-file")
        return 1

    # Create data source
    from data_source import create_data_source
    ds = create_data_source(use_real=args.use_real_data_source, connection_string=args.db_path)
    print(f"  Data source: {ds.origin_label}")

    # Physics context threaded into GT (value_chooser) + prose (domain/problem + transform
    # demands). The value chooser (opus 4.8, regime-appropriate inputs) runs only for prose
    # runs with a key; gt-only / keyless uses the deterministic fabricator.
    _have_key = bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("OPENROUTER_API_KEY"))
    # --textbook-only: pin the scenario format to F6 (Exam/Problem Set) so the email-style formats
    # (F7/F3/F5) are never chosen, and arm the no-email directive read at the prose/audit/fix calls.
    global _TEXTBOOK_ONLY, _PHYS_CONSTANTS_STATE, _ROUND_ORDER_TO_STATE, _ADD_AUDITS
    global _USE_DIVERSION, _MULTISTEP, _MULTISTEP_MARKER, _USE_FACT_ANCHORS
    _TEXTBOOK_ONLY = bool(getattr(args, "textbook_only", False))
    _PHYS_CONSTANTS_STATE = bool(getattr(args, "phys_constants_state", False))
    _ROUND_ORDER_TO_STATE = bool(getattr(args, "round_order_to_state", False))
    _ADD_AUDITS = bool(getattr(args, "add_audits", False))
    _USE_DIVERSION = bool(getattr(args, "use_diversion", False))
    _USE_FACT_ANCHORS = bool(getattr(args, "use_fact_anchors", False))
    _MULTISTEP = bool(getattr(args, "multistep", False))
    _MULTISTEP_MARKER = seed_multistep if _MULTISTEP else None
    if _MULTISTEP:
        # Fail fast on a mis-wired invocation: the chain contract comes from the pipeline's
        # chain builder via the seeds file, and a multistep case is by definition ONE combined
        # slice over the whole chain.
        _ok_marker = (isinstance(seed_multistep, dict)
                      and seed_multistep.get("sink") and seed_multistep.get("edges"))
        if not args.combined or not _ok_marker:
            print("ERROR: --multistep requires --combined AND a seeds file carrying a "
                  "'multistep' chain marker ({sink, edges}) written by the pipeline's chain "
                  f"builder; got combined={bool(args.combined)}, marker_ok={bool(_ok_marker)}")
            return 1
    _fmt_override = "F6" if _TEXTBOOK_ONLY else args.format
    physics_ctx = {
        "domain": seed_domain,
        "problem": seed_problem,
        "seeds": list(seeds),
        "multistep": (seed_multistep if _MULTISTEP else None),
        "opts": {
            "use_stressors": args.use_stressors,
            "use_diversion": _USE_DIVERSION,
            "multistep": _MULTISTEP,
            "units_mix": args.units_mix,
            "require_coordinate_transform": args.require_coordinate_transform,
            "require_frame_change": args.require_frame_change,
            "use_image": args.use_image,
            "phys_constants_state": _PHYS_CONSTANTS_STATE,
            "round_order_to_state": _ROUND_ORDER_TO_STATE,
            "textbook_only": _TEXTBOOK_ONLY,
        },
        "value_chooser": (_make_value_chooser(seed_problem, seed_domain, args.model)
                          if (not args.gt_only and _have_key) else None),
    }

    # Combined mode: all seeds -> one case
    start = time.time()
    if args.combined:
        print(f"\nGenerating 1 combined case from {len(seeds)} seeds")
        print(f"Model: {args.model} | Max-depth: {args.max_depth}")
        print(f"Output: {output_dir}\n" + "=" * 70)

        combined_seed = abs(hash(":".join(seeds))) % 100_000
        for attempt in range(MAX_REGEN_ATTEMPTS):
            _llm_calls_reset()
            result = run_combined_case(
                seeds, combined_seed + attempt * 9973, args.max_depth, args.dkg,
                turnkey, agent_profile, rubric_toon,
                output_dir, args.model, args.verbose,
                case_prefix=args.case_prefix,
                enable_charts=args.enable_charts,
                physics_ctx=physics_ctx,
                enable_temporal_disruption=args.enable_temporal_disruption,
                format_override=_fmt_override,
                gt_only=args.gt_only,
                data_source=ds,
            )
            _flush_token_usage(output_dir, result.get("case_id"), args.model)
            if result.get("status") != "audit_failed":
                break
            if attempt < MAX_REGEN_ATTEMPTS - 1:
                print(f"  Audit failed — retrying with new GT ({attempt + 2}/{MAX_REGEN_ATTEMPTS})")
        results = [result]
        status = result.get("status", "?")
        cid = result.get("case_id", "?")
        steps = result.get("n_steps", "-")
        audit = "Y" if result.get("audit_passed") else "N"
        print(f"  [{status.upper():7s}] {cid} | {steps} steps | audit={audit} | seeds={len(seeds)}")

    else:
        # Build task list
        tasks: list[tuple[str, int]] = []
        for eq_id in seeds:
            for i in range(args.n_per_seed):
                numeric_seed = abs(hash(eq_id)) % 100_000 + i * 7919
                tasks.append((eq_id, numeric_seed))

        print(f"\nGenerating {len(tasks)} cases ({len(seeds)} seeds x {args.n_per_seed})")
        print(f"Model: {args.model} | Workers: {args.max_workers} | Max-depth: {args.max_depth}")
        print(f"Output: {output_dir}\n" + "=" * 70)

        def _run_with_retry(eq_id: str, numeric_seed: int) -> dict:
            for attempt in range(MAX_REGEN_ATTEMPTS):
                _llm_calls_reset()
                result = run_one_case(
                    eq_id, numeric_seed + attempt * 9973, args.max_depth, args.dkg,
                    turnkey, agent_profile, rubric_toon,
                    output_dir, args.model, args.verbose,
                    case_prefix=args.case_prefix,
                    enable_charts=args.enable_charts,
                    physics_ctx=physics_ctx,
                    enable_temporal_disruption=args.enable_temporal_disruption,
                    format_override=_fmt_override,
                    gt_only=args.gt_only,
                    data_source=ds,
                )
                _flush_token_usage(output_dir, result.get("case_id"), args.model)
                if result.get("status") != "audit_failed":
                    return result
                if attempt < MAX_REGEN_ATTEMPTS - 1:
                    print(f"  Audit failed for {eq_id} — retrying with new GT "
                          f"({attempt + 2}/{MAX_REGEN_ATTEMPTS})")
            return result

        results = []
        with ThreadPoolExecutor(max_workers=args.max_workers) as ex:
            futures = {
                ex.submit(_run_with_retry, eq_id, seed): (eq_id, seed)
                for eq_id, seed in tasks
            }
            for fut in as_completed(futures):
                eq_id, seed = futures[fut]
                try:
                    result = fut.result()
                except Exception as e:
                    result = {"case_id": f"err_{seed}", "status": "failed", "reason": str(e)}
                results.append(result)
                status = result.get("status", "?")
                cid = result.get("case_id", "?")
                steps = result.get("n_steps", "-")
                audit = "Y" if result.get("audit_passed") else "N"
                print(f"  [{status.upper():7s}] {cid} | {steps} steps | audit={audit} | seed={eq_id}")

    # Summary
    end = time.time()
    print(end-start)
    n_ok = sum(1 for r in results if r["status"] == "success")
    n_skip = sum(1 for r in results if r["status"] == "skipped")
    n_fail = sum(1 for r in results if r["status"] == "failed")
    n_audit = sum(1 for r in results if r.get("audit_passed"))

    print("\n" + "=" * 70)
    print(f"DONE  success={n_ok}  skipped={n_skip}  failed={n_fail}  audit_pass={n_audit}/{n_ok}")
    print("=" * 70)

    # Write session summary
    existing = [d.name for d in output_dir.iterdir() if d.name.startswith(args.case_prefix) and d.name.endswith(".json")]
    case_num = len(existing) + 1
    summary_path = output_dir / f"{args.case_prefix}_session_{case_num}.json"
    summary_path.write_text(
        json.dumps({"results": results, "args": vars(args)}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Session log: {summary_path}")

    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    #TODO: should be trying different seed if 1
    raise SystemExit(main())

