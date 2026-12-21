"""OpenRouter chat client (raw HTTP, mirroring the repo's step-1b path) plus an
offline MockClient.

Both expose the same surface::

    client.complete(role, messages, *, temperature=None, max_tokens=None,
                    seed=None) -> CompletionResult

so the examiner / author can be exercised live or fully offline.

The live :class:`OpenRouterClient` makes a raw ``httpx`` POST to
``{base_url}/chat/completions`` with ``Authorization: Bearer $OPENROUTER_API_KEY``
— deliberately mirroring ``orchestrate_evaluation_physics.py``'s
``_get_response_from_prompt`` (step 1b "Generate Model Response") so the network
path is identical to the proven one: same endpoint, same ``{model, messages,
temperature, max_tokens}`` body, same ``choices[0].message.content`` parse, same
429 retry-with-backoff, plus a ``finish_reason == "length"`` continuation loop.

Per-role extended-thinking is sent via OpenRouter's unified ``reasoning`` field
(``{"effort": "high", "enabled": true}``), confirmed against the OpenRouter docs.
ALL examiner roles are routed through the single OpenRouter endpoint (the
guideline requirement "all models via OpenRouter"), regardless of provider prefix.
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Callable

from tenacity import (
    retry,
    retry_if_exception,
    stop_after_attempt,
    wait_exponential,
)

from .config import AppConfig, RoleConfig, load_config

_USER_AGENT = "alibaba_physics/1.0 (+https://github.com/tracer-iii/alibaba_physics)"

# Max times to continue a generation that stopped on finish_reason == "length"
# (mirrors the repo's ``max_finish_attempts``).
_MAX_CONTINUATIONS = 3


# --------------------------------------------------------------------------- #
# SUBJECT KEY POOL (RCGS_SUBJECT_POOL) -- the examine analogue of the generation
# key pool (RCGS_GEN_POOL in generate_rlvr_cases_physics.py). When set, the SUBJECT
# role's trials split round-robin across a list of {model, key_env} entries with
# per-key failover, so the examined model can run on 2+ keys (double throughput,
# half the 429 pressure per key). The examine runs IN-PROCESS, so the rotation +
# dead-key set live on the client instance (below), guarded by a lock for the trial
# thread pool -- no cross-process dead file (unlike RCGS_GEN_POOL). A dead-key error
# drops that key and retries the trial on the next live key; when none remain the
# error PROPAGATES (examine._is_key_error trips -> the run STOPS). Transient errors
# are NOT here -> normal excluded ERROR trial. Markers kept LOCAL (mirror
# alibaba_physics.examine._KEY_ERROR_MARKERS) so this module stays decoupled.
# --------------------------------------------------------------------------- #
_POOL_KEY_ERROR_MARKERS = (
    "Key limit exceeded", "Missing Authentication", "User not found",
    "credit balance is too low", "insufficient_quota", "exceeded your current quota",
    "authentication_error", "invalid x-api-key", "permission_error",
    "InvalidApiKey", "invalid_api_key", "Arrearage", "Throttling", "AccessDenied",
    "HTTP 401", "HTTP 403", "HTTP 429",
    "Incorrect API key",   # xAI signals a bad key as HTTP 400 "Incorrect API key provided" (not 401)
    # OpenRouter out of credit (HTTP 402, live 2026-07-29) -- this client's own raise is
    # f"OpenRouter call failed (HTTP {status}): {body}", so "HTTP 402" matches; the other two cover
    # the body text and the raw httpx status phrase. Never a bare "402" (collides with real numbers).
    "HTTP 402", "Insufficient credits", "Payment Required",
)

# Per-PROMPT content refusals. Mirrors `_keyabort._REFUSAL_MARKERS` -- kept local for the same
# reason the markers above are. These arrive AS an HTTP 403 (xAI:
# {"code":"permission-denied","error":"Content violation ..."}), so without this carve-out the
# status token alone benches a healthy subject key; 103 of them halted two GRAD runs on
# 2026-08-11 while both keys answered HTTP 200 minutes later. Matched lower-cased.
_POOL_REFUSAL_MARKERS = (
    "content violation", "content_violation",
    "content policy", "content_policy", "content_policy_violation",
    "content filter", "content_filter",
    "moderation", "flagged by", "safety system", "safety filter",
    "blocked by the content", "prompt was blocked", "request was blocked",
)


_POOL_THROTTLE_ATTEMPTS = 4
# Consecutive `dead` verdicts on ONE subject/judge key before it is benched. The generation pool
# got this in VM change 3; this pool had the same defect -- one blip benched a key for the run.
# NOTE: deliberately strikes-before-benching rather than the VM's never-bench-by-lane. Never-bench
# removes the ONLY run-level stop, and generation spends metered credit while the subject lane is
# free, so a subject lane that stops answering for any reason OTHER than moderation (revoked key,
# outage, deprecated slug, region block) would drain credit forever producing cases that can never
# be validated. Strikes survive the blip AND still bench a genuinely dead key.
_POOL_DEAD_STRIKES = max(1, int(os.environ.get("RCGS_POOL_DEAD_STRIKES", "3") or 3))


def _pool_classify(exc: object) -> str:
    """``"dead"`` | ``"throttled"`` | ``"other"``, via the SHARED classifier.

    Same contract as the generation pool, so a 429 can never be read as a dead
    key by one pool and capacity by another. The local fallback keeps this module
    decoupled if the package is not importable.
    """
    try:
        from tracer_process.processes.physics._keyabort import classify_key_error  # type: ignore

        return classify_key_error(exc)
    except Exception:  # noqa: BLE001 - decoupled fallback
        if isinstance(exc, json.JSONDecodeError):
            return "other"
        t, low = str(exc), str(exc).lower()
        if any(m in low for m in ("throttl", "rate limit", "rate_limit", "too many requests",
                                  "limit_burst_rate", "overloaded", "current concurrency",
                                  "service unavailable", "server is busy")):
            return "throttled"
        if any(m in low for m in _POOL_REFUSAL_MARKERS):
            return "other"      # per-prompt content refusal, not a dead key (mirrors _keyabort)
        return "dead" if any(m in t for m in _POOL_KEY_ERROR_MARKERS) else "other"


def _is_pool_key_error(exc: object) -> bool:
    """True iff *exc* means the KEY is dead and must be dropped from the pool. A 429 is
    capacity, not a dead key -- see ``_pool_classify``."""
    return _pool_classify(exc) == "dead"


def _parse_subject_pool(raw: str | None) -> list[dict[str, str]]:
    """Parse ``RCGS_SUBJECT_POOL`` (a JSON list of ``{model, key_env}``) into the validated
    entries the rotation uses; ``[]`` when unset / empty / malformed / missing fields."""
    raw = (raw or "").strip()
    if not raw:
        return []
    try:
        parsed = json.loads(raw)
    except (ValueError, TypeError):
        return []
    if not isinstance(parsed, list):
        return []
    return [
        {"model": str(d["model"]), "key_env": str(d["key_env"])}
        for d in parsed
        if isinstance(d, dict) and d.get("model") and d.get("key_env")
    ]


@dataclass(slots=True)
class CompletionResult:
    """Normalized result of one chat completion."""

    text: str
    role: str = ""
    slug: str = ""
    finish_reason: str = "stop"
    tokens_in: int = 0
    tokens_out: int = 0
    wall_ms: float = 0.0
    reasoning: str = ""
    raw: dict[str, Any] = field(default_factory=dict)


# --------------------------------------------------------------------------- #
# Payload construction (module-level so it is unit-testable WITHOUT a network
# call or an API key).
# --------------------------------------------------------------------------- #


def build_reasoning(rcfg: RoleConfig) -> dict[str, Any] | None:
    """Build the OpenRouter unified ``reasoning`` object for a role, or ``None``.

    Emits ``{"effort": <low|medium|high>, "enabled": true}`` for roles with
    extended thinking; ``effort`` alone when ``thinking`` is off but an effort is
    set; ``None`` when neither applies.
    """
    effort = getattr(rcfg, "reasoning_effort", None)
    thinking = bool(getattr(rcfg, "thinking", False))
    if not effort and not thinking:
        return None
    reasoning: dict[str, Any] = {}
    if effort:
        reasoning["effort"] = effort
    if thinking:
        reasoning["enabled"] = True
    return reasoning


def build_payload(
    cfg: AppConfig,
    role: str,
    messages: list[dict[str, Any]],
    *,
    temperature: float | None = None,
    max_tokens: int | None = None,
    seed: int | None = None,
) -> dict[str, Any]:
    """Construct the OpenRouter ``chat/completions`` request body for a role.

    Mirrors the step-1b body ``{model, messages, temperature, max_tokens}`` and
    adds ``seed`` (independent-but-reproducible trials) and the unified
    ``reasoning`` field when the role enables thinking.
    """
    rcfg = cfg.role(role)
    payload: dict[str, Any] = {
        "model": rcfg.slug,
        "messages": messages,
        "temperature": rcfg.temperature if temperature is None else temperature,
        "max_tokens": rcfg.max_tokens if max_tokens is None else max_tokens,
    }
    if seed is not None:
        payload["seed"] = seed
    reasoning = build_reasoning(rcfg)
    if reasoning is not None:
        payload["reasoning"] = reasoning
    return payload


# --------------------------------------------------------------------------- #
# Live client
# --------------------------------------------------------------------------- #


class _RetryableHTTP(Exception):
    """A 429 / 5xx response that should be retried with backoff."""

    def __init__(self, status: int, body: str) -> None:
        super().__init__(f"HTTP {status}: {body[:300]}")
        self.status = status
        self.body = body


def _is_retryable(exc: BaseException) -> bool:
    if isinstance(exc, _RetryableHTTP):
        return True
    # httpx transport/timeout errors are retryable.
    name = type(exc).__name__.lower()
    return any(k in name for k in ("timeout", "connecterror", "readerror", "transport", "remoteprotocol"))


class OpenRouterClient:
    """Live OpenRouter client using a raw ``httpx`` POST (mirrors step 1b)."""

    def __init__(self, cfg: AppConfig | None = None) -> None:
        self.cfg = cfg or load_config()
        if not self.cfg.has_api_key():
            raise RuntimeError(
                "OPENROUTER_API_KEY is not set; cannot create a live OpenRouterClient. "
                "Use MockClient or get_client(mock=True) for offline runs."
            )
        import httpx

        self._endpoint = self.cfg.base_url.rstrip("/") + "/chat/completions"
        self._http = httpx.Client(timeout=httpx.Timeout(600.0, connect=30.0))

    # -- request plumbing ----------------------------------------------------
    def _headers(self) -> dict[str, str]:
        h = {
            "Authorization": f"Bearer {self.cfg.api_key}",
            "Content-Type": "application/json",
            "User-Agent": _USER_AGENT,
        }
        if self.cfg.http_referer:
            h["HTTP-Referer"] = self.cfg.http_referer
        if self.cfg.app_title:
            h["X-Title"] = self.cfg.app_title
        return h

    def _request(self, payload: dict[str, Any]) -> tuple[dict[str, Any], float]:
        """POST once (with 429/5xx + transport retries). Returns (json, wall_ms)."""

        @retry(
            retry=retry_if_exception(_is_retryable),
            wait=wait_exponential(multiplier=2, min=2, max=30),
            stop=stop_after_attempt(4),
            reraise=True,
        )
        def _do() -> tuple[dict[str, Any], float]:
            t0 = time.perf_counter()
            resp = self._http.post(self._endpoint, headers=self._headers(), json=payload)
            wall = (time.perf_counter() - t0) * 1000.0
            if resp.status_code >= 400:
                body = resp.text or ""
                if resp.status_code == 429 or 500 <= resp.status_code < 600:
                    raise _RetryableHTTP(resp.status_code, body)
                raise RuntimeError(
                    f"OpenRouter call failed (HTTP {resp.status_code}): {body[:500]}"
                )
            return resp.json(), wall

        return _do()

    def complete(
        self,
        role: str,
        messages: list[dict[str, Any]],
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
        seed: int | None = None,
    ) -> CompletionResult:
        payload = build_payload(
            self.cfg, role, messages,
            temperature=temperature, max_tokens=max_tokens, seed=seed,
        )
        slug = payload["model"]

        full_text = ""
        reasoning_text = ""
        wall_total = 0.0
        tin = 0
        tout = 0
        finish = "stop"
        cur_messages = list(messages)

        # finish_reason == "length" continuation loop (mirror step 1b).
        for _ in range(_MAX_CONTINUATIONS):
            data, wall = self._request(payload)
            wall_total += wall
            choices = data.get("choices") or []
            choice = choices[0] if choices else {}
            message = choice.get("message") or {}
            text = message.get("content") or ""
            reasoning_text += message.get("reasoning") or ""
            finish = choice.get("finish_reason") or "stop"
            usage = data.get("usage") or {}
            tin += int(usage.get("prompt_tokens", 0) or 0)
            tout += int(usage.get("completion_tokens", 0) or 0)
            full_text += text
            if finish != "length":
                break
            # Truncated: ask the model to continue from where it stopped.
            cur_messages = cur_messages + [
                {"role": "assistant", "content": text},
                {"role": "user", "content": "Continue from where you stopped."},
            ]
            payload = {**payload, "messages": cur_messages}

        return CompletionResult(
            text=full_text,
            role=role,
            slug=slug,
            finish_reason=finish or "stop",
            tokens_in=tin,
            tokens_out=tout,
            wall_ms=wall_total,
            reasoning=reasoning_text,
            raw={},
        )


# --------------------------------------------------------------------------- #
# Step-1b routine client: call the model through the eval pipeline's OWN routine
# --------------------------------------------------------------------------- #


class Step1bRoutineClient:
    """Examiner client that calls each model through the SAME routine the physics
    evaluation pipeline uses for the model-under-test in step 1b — i.e.
    ``orchestrate_evaluation_physics._get_response_from_prompt`` — instead of
    re-implementing the HTTP path (as :class:`OpenRouterClient` does).

    Why: it keeps the model-stumping battery FAITHFUL to the real eval. The subject
    (and any judge) is invoked with the identical provider routing (by model string
    -> Anthropic / Gemini / OpenRouter via the eval's own dispatch), request body,
    429 retry + non-stop-finish continuation, response parsing, and token plumbing
    that step 1b uses. A parallel re-implementation can silently drift from the eval;
    calling the eval's own function cannot.

    The only intentional differences from step 1b's single call are confined to call
    ARGUMENTS (not the routine), and are the ones the stumping methodology requires:
    the per-role ``temperature`` is kept > 0 so the N trials are independent samples
    (step 1b uses 0.0 for one canonical answer), plus a per-trial ``purpose`` label.
    ``seed`` is accepted for surface-compatibility with :class:`OpenRouterClient` but
    NOT sent (step 1b sends none; independence comes from ``temperature`` > 0), and
    the OpenRouter ``reasoning`` field is likewise not sent — so the wire call matches
    the eval path.

    Thread-safety: ``_get_response_from_prompt`` records tokens into a
    ``threading.local`` list that is only populated after ``token_usage.reset()``,
    which this path never calls — so concurrent trials on the examine thread pool
    never touch shared state (the accounting simply no-ops here).

    Exposes the same ``complete(role, messages, *, temperature, max_tokens, seed)``
    surface (and a ``.cfg``) as :class:`OpenRouterClient`, so
    :mod:`alibaba_physics.examine` is used unchanged.
    """

    def __init__(self, cfg: AppConfig | None = None) -> None:
        self.cfg = cfg or load_config()
        # Bind the eval routine. Imported lazily so alibaba_physics stays importable
        # (for offline / mock use) without tracer_process on the path.
        from tracer_process.evaluation_cases_creation.orchestrate_evaluation_physics import (
            _get_response_from_prompt,
        )

        self._respond = _get_response_from_prompt

        # SUBJECT KEY POOL: when RCGS_SUBJECT_POOL names >= 1 {model, key_env} entry, the
        # SUBJECT role's calls rotate round-robin across those keys with per-key failover
        # (see the module header). Absent / empty -> single-key behaviour (no change). The
        # rotation index + dead-key set are guarded by a lock so the examine trial thread
        # pool is safe. The subject role name is "qwen" by the engine's convention
        # (examine._run_role_trials(..., "qwen", ...)); RCGS_SUBJECT_POOL_ROLE can override it.
        self._subject_role = (os.environ.get("RCGS_SUBJECT_POOL_ROLE") or "qwen").strip() or "qwen"
        self._subject_pool = _parse_subject_pool(os.environ.get("RCGS_SUBJECT_POOL"))
        # JUDGE KEY POOL (RCGS_JUDGE_POOL), same shape, applying to every NON-subject role.
        # `judge_models` is a ladder over MODELS -- each tried until one SOLVES the case -- and is
        # NOT key failover, so a single judge with a dead key used to raise and abort the run with
        # nothing to route around it.
        self._judge_pool = _parse_subject_pool(os.environ.get("RCGS_JUDGE_POOL"))
        self._pool_lock = threading.Lock()
        self._pool_rr = 0                       # round-robin cursor over the LIVE entries
        # ONE shared dead set across both pools: a key that is dead for the subject is dead
        # for a judge too, so discovering it once is enough.
        self._pool_dead: set[str] = set()       # key_envs found dead (auth/quota/permission)

    def complete(
        self,
        role: str,
        messages: list[dict[str, Any]],
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
        seed: int | None = None,  # accepted for surface-compat; not sent (see class doc)
    ) -> CompletionResult:
        rcfg = self.cfg.roles.get(role)
        slug = rcfg.slug if rcfg is not None else role
        temp = (rcfg.temperature if rcfg is not None else 0.7) if temperature is None else temperature
        mtok = (rcfg.max_tokens if rcfg is not None else 64000) if max_tokens is None else max_tokens

        # step 1b passes the system prompt separately, so split a leading system
        # message out of the examine message list.
        system_prompt = ""
        wire: list[dict[str, Any]] = []
        for m in messages:
            if not system_prompt and m.get("role") == "system" and isinstance(m.get("content"), str):
                system_prompt = m["content"]
            else:
                wire.append(m)

        # SUBJECT KEY POOL: rotate the subject role across the configured keys (round-robin +
        # failover). Any other role (judges / authoring) uses its single configured key unchanged.
        if role == self._subject_role and self._subject_pool:
            return self._complete_pooled(role, wire, system_prompt, temp, mtok, slug)

        # JUDGE KEY POOL: every non-subject role (solvability judges, authoring) rotates over
        # RCGS_JUDGE_POOL when it is configured. Absent -> single-key behaviour, unchanged.
        if role != self._subject_role and self._judge_pool:
            return self._complete_pooled(role, wire, system_prompt, temp, mtok, slug,
                                         pool=self._judge_pool, pool_name="judge")

        result = self._respond(
            slug,
            wire,
            system_prompt=system_prompt,
            max_tokens=mtok,
            temperature=temp,
            purpose=f"stumping_trial:{role}",
        )
        return self._result(result, role, slug)

    def _result(self, result: dict[str, Any], role: str, slug: str) -> CompletionResult:
        """Normalize a ``_get_response_from_prompt`` dict into a :class:`CompletionResult`."""
        return CompletionResult(
            text=result.get("text", "") or "",
            role=role,
            slug=slug,
            finish_reason=result.get("finish_reason", "stop") or "stop",
            tokens_in=int(result.get("input_tokens", 0) or 0),
            tokens_out=int(result.get("output_tokens", 0) or 0),
            wall_ms=float(result.get("wall_ms", 0.0) or 0.0),
            raw={},
        )

    def _pool_live_indices(self, pool: list[dict[str, str]] | None = None) -> list[int]:
        """Indices of *pool* entries whose key is present in the env AND not marked dead.
        Defaults to the subject pool. Caller MUST hold ``self._pool_lock``."""
        entries = self._subject_pool if pool is None else pool
        return [
            i for i, e in enumerate(entries)
            if e["key_env"] not in self._pool_dead and os.environ.get(e["key_env"])
        ]

    def _complete_pooled(
        self,
        role: str,
        wire: list[dict[str, Any]],
        system_prompt: str,
        temp: float,
        mtok: int,
        fallback_slug: str,
        pool: list[dict[str, str]] | None = None,
        pool_name: str = "subject",
    ) -> CompletionResult:
        """Run ONE trial through a key pool: pick the next live key (round-robin), call with it,
        and on a DEAD-key error drop that key and retry on the next live one. When no live key
        remains the key error PROPAGATES (examine._is_key_error trips -> the run STOPS). A
        transient (non-key) failure is re-raised so examine records it as an excluded ERROR trial
        (never a false stump), exactly like the single-key path.

        A THROTTLE is capacity, not a bad key: the key is kept, the call backs off and retries.
        Only after ``_POOL_THROTTLE_ATTEMPTS`` does it give up, and even then it raises a
        transient error so every key survives.

        *pool* defaults to the subject pool; pass the judge pool (with ``pool_name="judge"``) to
        route non-subject roles. Both share ``self._pool_dead``."""
        entries = self._subject_pool if pool is None else pool
        throttled = 0
        # Per-key consecutive `dead` verdicts, reset on any success (see _POOL_DEAD_STRIKES).
        strikes: dict[str, int] = {}
        while True:
            with self._pool_lock:
                live = self._pool_live_indices(entries)
                if not live:
                    raise RuntimeError(
                        f"LLM call failed (HTTP 403): {pool_name} key pool exhausted -- no live "
                        f"keys (dead: {sorted(self._pool_dead) or 'none'}; check the "
                        f"{pool_name} pool keys)."
                    )
                idx = live[self._pool_rr % len(live)]
                self._pool_rr += 1
            entry = entries[idx]
            slug = entry["model"] or fallback_slug
            key_env = entry["key_env"]
            api_key = os.environ.get(key_env, "")
            try:
                result = self._respond(
                    slug,
                    wire,
                    system_prompt=system_prompt,
                    max_tokens=mtok,
                    temperature=temp,
                    api_key=api_key,
                    purpose=f"stumping_trial:{role}",
                )
                strikes.pop(key_env, None)      # success clears this key's history
                return self._result(result, role, slug)
            except Exception as exc:  # noqa: BLE001 - dead -> failover; throttled -> backoff; else raise
                kind = _pool_classify(exc)

                if kind == "throttled":
                    throttled += 1              # CAPACITY, not a bad key: never bench it
                    if throttled > _POOL_THROTTLE_ATTEMPTS:
                        raise                   # excluded ERROR trial, keys all kept
                    time.sleep(min(2 ** throttled, 30))
                    continue

                if kind != "dead":
                    raise  # transient / non-key failure -> examine records an excluded ERROR trial

                # STRIKES BEFORE BENCHING: one `dead` verdict is an observation, not a verdict on
                # the credential. The `continue` re-enters the round-robin, which has already
                # advanced, so with a live sibling the retry lands on the OTHER key.
                strikes[key_env] = strikes.get(key_env, 0) + 1
                if strikes[key_env] < _POOL_DEAD_STRIKES:
                    wait = min(2 ** strikes[key_env], 30)
                    print(f"  {pool_name.upper()} POOL: key {key_env!r} ({slug}) looked dead "
                          f"(strike {strikes[key_env]}/{_POOL_DEAD_STRIKES}: {str(exc)[:160]}); "
                          f"retrying in {wait}s before benching")
                    time.sleep(wait)
                    continue

                with self._pool_lock:
                    self._pool_dead.add(key_env)
                    remaining = len(self._pool_live_indices(entries))
                print(
                    f"  {pool_name.upper()} POOL: key {key_env!r} ({slug}) DEAD ({exc}); "
                    f"removed -> {remaining} live key(s) remain"
                )
                if remaining == 0:
                    raise  # last key died -> key error propagates -> run STOPS
                # A live key remains: retry THIS trial on the next live key.
                continue


# --------------------------------------------------------------------------- #
# Offline mock client
# --------------------------------------------------------------------------- #


def _signature(messages: list[dict[str, Any]]) -> str:
    """A short stable signature for a request's message contents."""
    joined = "\n".join(str(m.get("content", "")) for m in messages)
    return hashlib.sha1(joined.encode("utf-8")).hexdigest()[:12]


class MockClient:
    """Offline client returning canned responses; no network.

    Resolution order for each ``complete`` call:
      1. a per-``(role, signature)`` FIFO queue (``queue_keyed_responses``) —
         used by the GT-aware demo so each authored question gets its own
         N-trial pattern;
      2. a per-``role`` FIFO queue (``queue_role_responses``);
      3. an exact ``(role, signature)`` canned response (``set_response``);
      4. a ``responder`` callable ``(role, messages) -> str``;
      5. ``default_text``.

    Queue access is guarded by a lock so concurrent (thread-pool) trials are safe.
    """

    def __init__(
        self,
        cfg: AppConfig | None = None,
        *,
        responder: Callable[[str, list[dict[str, Any]]], str] | None = None,
        default_text: str = "Final Answer: $0$",
    ) -> None:
        self.cfg = cfg or load_config()
        self._responses: dict[tuple[str, str], str] = {}
        self._role_queues: dict[str, list[str]] = {}
        self._keyed_queues: dict[tuple[str, str], list[str]] = {}
        self._responder = responder
        self._default_text = default_text
        self._lock = threading.Lock()
        self.calls: list[dict[str, Any]] = []

    # -- registration helpers ------------------------------------------------
    def set_response(self, role: str, messages_or_sig: Any, text: str) -> None:
        sig = (
            messages_or_sig
            if isinstance(messages_or_sig, str)
            else _signature(messages_or_sig)
        )
        self._responses[(role, sig)] = text

    def queue_role_responses(self, role: str, texts: list[str]) -> None:
        """Queue a FIFO list of responses for successive ``role`` calls."""
        with self._lock:
            self._role_queues.setdefault(role, []).extend(texts)

    def queue_keyed_responses(
        self, role: str, messages_or_sig: Any, texts: list[str]
    ) -> None:
        """Queue FIFO responses for a specific ``(role, message-signature)``.

        This lets each authored question (which yields a fixed exam prompt, hence
        a fixed signature) receive its own per-trial right/wrong pattern.
        """
        sig = (
            messages_or_sig
            if isinstance(messages_or_sig, str)
            else _signature(messages_or_sig)
        )
        with self._lock:
            self._keyed_queues.setdefault((role, sig), []).extend(texts)

    # -- client surface ------------------------------------------------------
    def complete(
        self,
        role: str,
        messages: list[dict[str, Any]],
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
        seed: int | None = None,
    ) -> CompletionResult:
        sig = _signature(messages)
        text: str | None = None
        with self._lock:
            kq = self._keyed_queues.get((role, sig))
            if kq:
                text = kq.pop(0)
            else:
                rq = self._role_queues.get(role)
                if rq:
                    text = rq.pop(0)
        if text is None:
            if (role, sig) in self._responses:
                text = self._responses[(role, sig)]
            elif self._responder is not None:
                text = self._responder(role, messages)
            else:
                text = self._default_text

        self.calls.append({"role": role, "sig": sig, "seed": seed, "text": text})
        slug = self.cfg.roles[role].slug if role in self.cfg.roles else f"mock/{role}"
        approx_in = max(1, sum(len(str(m.get("content", ""))) for m in messages) // 4)
        approx_out = max(1, len(text) // 4)
        return CompletionResult(
            text=text,
            role=role,
            slug=slug,
            finish_reason="stop",
            tokens_in=approx_in,
            tokens_out=approx_out,
            wall_ms=0.0,
            raw={},
        )


def get_client(
    mock: bool = False,
    cfg: AppConfig | None = None,
    **mock_kwargs: Any,
) -> "OpenRouterClient | MockClient":
    """Factory: a live :class:`OpenRouterClient` or an offline :class:`MockClient`.

    ``mock=False`` with no ``OPENROUTER_API_KEY`` raises (the caller should decide
    whether to fall back), so a missing key never silently produces fake answers.
    """
    config = cfg or load_config()
    if mock:
        return MockClient(config, **mock_kwargs)
    return OpenRouterClient(config)
