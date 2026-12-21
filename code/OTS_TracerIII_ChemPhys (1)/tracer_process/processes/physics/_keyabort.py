"""Fail-fast key/auth-error abort + auto-cleanup, shared by the alibaba physics pipelines.

If ANY worker's LLM call returns an auth / key-limit / quota / persistent-rate error -- from the
Qwen subject (OpenRouter) OR from Anthropic (generation / judge / rephrase) -- the run trips a
shared abort flag so NO new work is launched. After the worker pool drains, the driver deletes
every examples folder that did NOT finish cleanly (no/partial ``model_responses.md``, or >=3
key-error trials), then prunes + renumbers ``stumped_v3.json`` and re-syncs
``samples.jsonl`` / ``samples.json`` to the surviving folders. Genuine complete folders (full trial
set, no key errors) are kept untouched. Backups: ``*.pre_abort.bak``.

Used by ``pipeline_alibaba_physics.py`` -- both its generate+examine loop and its
examine-only ("continue") path (Qwen subject + Anthropic generation/judges/rephrase).
"""
from __future__ import annotations

import json
import re
import shutil
import threading
from pathlib import Path

# Markers from the OpenRouter (Qwen) and Anthropic error wrappers that mean the key/account is
# bad, exhausted, out of credit, or hard-rate-limited -- i.e. retrying will not help and every
# further call will fail the same way. Transient server errors (500/502/503/529 overloaded) are
# deliberately NOT here: those are retried by the client and should not abort the whole run.
KEY_ERROR_MARKERS = (
    "Key limit exceeded",            # OpenRouter 403 daily / key limit
    "Missing Authentication",        # 401 no auth header sent
    "User not found",                # 401 invalid / removed key
    "credit balance is too low",     # Anthropic out of credit
    "insufficient_quota",            # quota exhausted
    "exceeded your current quota",
    "authentication_error",          # Anthropic auth failure
    "invalid x-api-key",             # Anthropic bad key
    "permission_error",              # Anthropic permission / billing
    "InvalidApiKey", "invalid_api_key",   # Alibaba aiarena bad key
    "Arrearage",                     # Alibaba out of credit
    "Throttling",                    # Alibaba rate / quota limit
    "AccessDenied",                  # Alibaba permission
    "HTTP 401", "HTTP 403", "HTTP 429",
    "Incorrect API key",             # xAI bad key -> HTTP 400 "Incorrect API key provided"
    # OpenRouter OUT OF CREDIT -- found LIVE 2026-07-29 on ALIBABA_OR_API_KEY. HTTP 402 with body
    # {"error":{"message":"Insufficient credits. Add more using ...","code":402,
    #  "metadata":{"limit_source":"openrouter_credits", ...}}}. The account is empty, so it fails
    # identically at max_tokens=64 and at 65536 -- retrying cannot help. Same class as Anthropic's
    # "credit balance is too low" and Alibaba's "Arrearage" above, both already here.
    # NB "GET /api/v1/key" still answers HTTP 200 for such a key, reporting limit_remaining ~999 --
    # that is the KEY's weekly SPEND CAP, not money. Only a real completion reveals the 402.
    "HTTP 402", "Insufficient credits", "Payment Required",
)


# --------------------------------------------------------------------------- #
# Dead vs throttled -- the classifier every key pool shares
# --------------------------------------------------------------------------- #
# Two bugs motivated this, both observed in production:
#
# 1. A RATE LIMIT IS NOT A BAD KEY. ``HTTP 429`` / ``Throttling`` sit in
#    KEY_ERROR_MARKERS above alongside ``401``, so the first 429 permanently
#    benched a healthy key. At high concurrency 429s are certain, so a two-key
#    pool was exhausted by two unlucky 429s and the run died.
#
# 2. BARE DIGIT SUBSTRINGS FALSE-POSITIVE. A ``json.JSONDecodeError`` renders as
#    ``Expecting value: line 403 column 1 (char 2211)`` -- the line/column/char
#    digits routinely contain "401"/"403"/"429", so one malformed LLM body
#    benched a working key. Excluding the exception BY TYPE is not sufficient:
#    the pools classify on ``str(exc)``, by which point the type is gone. Hence
#    _strip_numeric_noise, which removes positional digits and decimals BEFORE
#    the status-code regexes run.
_THROTTLE_MARKERS = (
    "throttling", "rate_limit", "rate limit", "ratelimit",
    "too many requests", "current concurrency", "overloaded", "try again later",
    # Alibaba aiarena BURST-rate limiter -- found LIVE 2026-07-26 on qwen3.7-max-thinking.
    # HTTP 200 with body {"code":500,"message":"{\"error\":{\"message\":\"Request rate
    # increased too quickly ... scale requests more smoothly over time\",
    # \"type\":\"limit_burst_rate\"}}"}. It carries NO 429 and none of the markers above,
    # so it classified as "other": no backoff, no rotation -- two examiner attempts were
    # burned 10s apart and the case was abandoned. Pure capacity signal => THROTTLED.
    "limit_burst_rate", "rate increased too quickly", "scale requests more smoothly",
    "service unavailable", "temporarily unavailable", "server is busy", "system is busy",
    "slow down",
)
_POSITION_RE = re.compile(
    r"\b(?:line|lines|column|col|char|chars|offset|position|pos|index|idx|token|tokens)"
    r"\s*[:=]?\s*\d+", re.IGNORECASE)
_DECIMAL_RE = re.compile(r"\d+\.\d+")
# A bare status code is NOT evidence on its own -- it has to be introduced by something that makes
# it a status code. This is the same anchoring the "http 402" marker below already relies on,
# generalised. Measured on the physics tree 2026-08-02: the previous bare
# ``(?:^|[^\d.])(401|403)(?:[^\d.]|$)`` classified the COMMAND LINE
# ``python gen.py --seeds seeds_dir/case_401_seeds.json`` as a dead key, tripping the run-wide
# abort and benching a healthy key -- the same failure that SIGKILLed 996 chemistry subprocesses for
# zero stumps. _strip_numeric_noise could not save it: the digits are neither positional
# (``line 403``) nor decimal, they are part of a filename.
_STATUS_WORD = r"(?:https?|code|status(?:_?code)?|err(?:or)?(?:\s*code)?|resp(?:onse)?)"
_DEAD_STATUS_RE = re.compile(
    rf"{_STATUS_WORD}\s*[:=/]?\s*(?:401|403)(?:[^\d.]|$)"
    r"|(?:^|[^\d.])(?:401|403)\s*(?:unauthorized|forbidden)",
    re.IGNORECASE)
_THROTTLE_STATUS_RE = re.compile(
    rf"{_STATUS_WORD}\s*[:=/]?\s*429(?:[^\d.]|$)"
    r"|(?:^|[^\d.])429\s*(?:too\s*many|rate\s*limit)",
    re.IGNORECASE)
# Paths, filenames and CLI tokens carry case/equation numbers that look like status codes. Physics
# has MORE exposure than chemistry: seeds are per-case files and the driver echoes the full argv on
# every subprocess failure, so `case_401_seeds.json` reaches the classifier on any unrelated crash.
_COMMAND_NOISE_RE = re.compile(
    r"(?:[A-Za-z]:)?[\\/][^\s'\"]*"      # absolute or embedded paths
    r"|\S*case[_-]?\d+\S*"               # case_401_seeds.json, case-401
    r"|\S*eq[:_-]?\d+\S*"                # eq:402
    r"|--?[A-Za-z][\w-]*[= ]?\S*\.\w+",  # --seeds foo/bar.json
    re.IGNORECASE)
# CONTENT-MODERATION REFUSAL -- a statement about the PROMPT, never about the credential.
# xAI answers a moderated prompt with HTTP 403 {"code":"permission-denied","error":"Content
# violation ..."}. The status token alone is indistinguishable from a revoked key, so the 403
# matched _DEAD_STATUS_RE, the subject key was benched, and once every key was benched the client
# raised its own exhaustion error -- whose text synthesises "HTTP 403" straight back in, which the
# driver pattern-matches to HALT the run. Measured 2026-08-11: two GRAD aborts, 103 `pool
# exhausted` errors listing BOTH Grok keys dead from `permission-denied / Content violation`,
# while both keys answered HTTP 200 minutes later.
#
# Classify on the BODY, not the status. Checked BEFORE the dead markers and returning "other", so
# the caller's ordinary retry loop handles it: the trial fails, the examine records an excluded
# ERROR trial, no key is benched and the run continues. A moderated prompt fails forever on every
# key, so retrying cannot rescue it -- failing that ONE trial is the correct outcome.
#
# Deliberately CONTENT-specific. A bare "permission-denied" is not enough: a genuinely revoked
# credential can carry the same code, and reading that as a refusal would remove the protection
# against a dead key. Every marker here names the *content* as the reason.
_REFUSAL_MARKERS = (
    "content violation", "content_violation",
    "content policy", "content_policy", "content_policy_violation",
    "content filter", "content_filter",
    "moderation", "flagged by", "safety system", "safety filter",
    "blocked by the content", "prompt was blocked", "request was blocked",
)

_DEAD_MARKERS = (
    "key limit exceeded", "missing authentication", "user not found",
    "credit balance is too low", "insufficient_quota", "exceeded your current quota",
    "authentication_error", "invalid x-api-key", "permission_error",
    "invalidapikey", "invalid_api_key", "arrearage", "accessdenied",
    "incorrect api key", "unauthorized", "forbidden",
    # OpenRouter out of credit (HTTP 402) -- see the KEY_ERROR_MARKERS note above. FOUR markers
    # because the status text differs per client: the wrapped clients render "(HTTP 402): <body>"
    # while a raw httpx status error renders "Client error '402 Payment Required' for url ..." and
    # carries NO "HTTP 402" at all. "openrouter_credits" is the body's metadata.limit_source.
    #
    # ** DO NOT add 402 to _DEAD_STATUS_RE below. ** That was measured, not guessed: with
    # (401|402|403) the corpus 'M = 402 g/mol', 'T = 402 K exceeded table range' and 'GT error for
    # eq:402' ALL classify dead and bench a healthy key. This is bug 2 in the header comment --
    # _strip_numeric_noise removes only POSITIONAL digits and decimals, and physics/chemistry error
    # bodies are full of bare integers. "http 402" is anchored on "http ", so it cannot false-match.
    "insufficient credits", "payment required", "http 402", "openrouter_credits",
)


def _strip_numeric_noise(text: str) -> str:
    """Remove positional digits (``line 403``, ``char 2211``) and decimals
    (``403.2 g/mol``) so the status-code regexes cannot match them."""
    return _DECIMAL_RE.sub(" ", _POSITION_RE.sub(" ", text))


def _strip_command_noise(text: str) -> str:
    """Remove paths, filenames and CLI tokens before the status regexes run.

    Belt and braces with the anchored ``_DEAD_STATUS_RE``: that already requires a status word,
    so ``case_401_seeds.json`` cannot match it, but the driver also prints argv into the SAME
    string as a real error body, and this keeps a filename from colliding with a genuine status
    word nearby (``... error: ... --seeds case_401_seeds.json``).
    """
    return _COMMAND_NOISE_RE.sub(" ", text)


def classify_key_error(exc) -> str:
    """``"dead"`` | ``"throttled"`` | ``"other"``.

    ``dead``      -- the key/account is bad, exhausted, or forbidden. Retrying
                     will not help; the pool should bench it and fail over.
    ``throttled`` -- CAPACITY, not a bad key. Back off and retry on the SAME key;
                     never bench it.
    ``other``     -- anything else (including a malformed JSON body), handled by
                     the caller's ordinary retry loop.
    """
    if exc is None:
        return "other"
    if isinstance(exc, json.JSONDecodeError):
        return "other"
    t = str(exc)
    low = t.lower()
    clean = _strip_numeric_noise(_strip_command_noise(t))   # status codes only, after stripping
    if any(m in low for m in _THROTTLE_MARKERS) or _THROTTLE_STATUS_RE.search(clean):
        return "throttled"                   # checked FIRST: misreading a 429 is the costly error
    if any(m in low for m in _REFUSAL_MARKERS):
        # A per-PROMPT content refusal. Checked BEFORE the dead markers because it arrives AS a
        # 403 and would otherwise bench a healthy key (see _REFUSAL_MARKERS). "other" -> the
        # caller's ordinary retry loop -> one excluded ERROR trial, run continues.
        return "other"
    if any(m in low for m in _DEAD_MARKERS) or _DEAD_STATUS_RE.search(clean):
        return "dead"
    return "other"


def is_dead_key(exc) -> bool:
    """True iff the key should be benched (see :func:`classify_key_error`)."""
    return classify_key_error(exc) == "dead"


def is_throttled(exc) -> bool:
    """True iff this is capacity pressure -- back off, do NOT bench the key."""
    return classify_key_error(exc) == "throttled"


def is_key_error(text) -> bool:
    """True iff ``text`` looks like a DEAD key -- auth / key-limit / quota /
    permission. Safe on None / non-str.

    BEHAVIOUR CHANGE (intended): a **429 no longer trips the run-wide abort**. It
    is capacity, not a bad credential, so it is now classified ``throttled`` and
    handled with backoff by the pools. ``KEY_ERROR_MARKERS`` above is retained
    only for backwards compatibility -- callers that cannot import this module
    fall back to it.
    """
    return is_dead_key(text)


class KeyAbort:
    """A shared, thread-safe abort flag. Trips IMMEDIATELY on a definitive key/auth error
    (``trip()`` -- e.g. a raised 401/403/credit error), or once the case FAILURE RATE stays high
    over a meaningful sample (``record()`` -- a broken provider returning empties/errors for most
    cases). An isolated transient empty/timeout does NOT trip it, so one bad case never wipes an
    otherwise-working run. The driver and workers poll ``is_set()`` to stop launching new work."""

    def __init__(self, min_sample: int = 8, fail_rate: float = 0.5) -> None:
        self._ev = threading.Event()
        self._lock = threading.Lock()
        self._fails = 0
        self._total = 0
        self.min_sample = min_sample
        self.fail_rate = fail_rate
        self.reason: str | None = None

    def trip(self, reason: str) -> bool:
        """Trip immediately (a definitive dead/invalid key). Returns True iff this call tripped it."""
        first = False
        with self._lock:
            if not self._ev.is_set():
                self.reason = reason
                first = True
        self._ev.set()
        return first

    def record(self, failed: bool, reason: str = "") -> bool:
        """Record one completed case (failed or not). Trip the abort ONLY when the failure rate is
        high over a meaningful sample (>= ``min_sample`` cases and >= ``fail_rate`` failed) -- a
        broken provider -- never on isolated transient failures. Returns True iff this call tripped
        it (so the caller logs the banner once)."""
        with self._lock:
            self._total += 1
            if failed:
                self._fails += 1
            if (not self._ev.is_set() and self._total >= self.min_sample
                    and self._fails / self._total >= self.fail_rate):
                self.reason = (f"{self._fails}/{self._total} cases failed "
                               f"(broken provider); latest: {reason}")
                self._ev.set()
                return True
        return False

    def is_set(self) -> bool:
        return self._ev.is_set()


def folder_trials(folder: Path) -> tuple[bool, int, int]:
    """For one examples folder, return (has_model_responses, n_trial_lines, n_key_error_trials)."""
    mr = folder / "model_responses.md"
    if not mr.exists():
        return False, 0, 0
    lines = [ln for ln in mr.read_text(encoding="utf-8", errors="ignore").splitlines()
             if ln.startswith("#### Trial")]
    nk = sum(1 for ln in lines if is_key_error(ln))
    return True, len(lines), nk


def has_key_error(folder: Path) -> bool:
    """True if this examples folder has at least one trial that hit a key/auth error -- the
    earliest fail-fast signal a worker can raise."""
    _has, _n, nk = folder_trials(folder)
    return nk >= 1


def _trial_failures(text: str) -> tuple[int, int]:
    """(n_trial_lines, n_failed). A trial is FAILED if its ``#### Trial`` header carries an error
    (HTTP / RuntimeError / key/auth) OR its body is ``_(no response)_`` (the model returned empty
    output). A genuine wrong answer is NEITHER (its header carries an extracted value), so this
    cleanly separates a broken provider (key dead, empty/no-response) from real stumps."""
    lines = text.splitlines()
    idxs = [i for i, ln in enumerate(lines) if ln.startswith("#### Trial")]
    failed = 0
    for k, i in enumerate(idxs):
        header = lines[i]
        end = idxs[k + 1] if k + 1 < len(idxs) else len(lines)
        body = "\n".join(lines[i + 1:end])
        if ("error:" in header) or is_key_error(header) or ("_(no response)_" in body):
            failed += 1
    return len(idxs), failed


def case_failed(folder: Path, trials_expected: int, min_failed: int = 3) -> bool:
    """True if this examples folder is a FULLY-FAILED case: >= ``min_failed`` trials produced no
    usable answer (an API/auth error, or a ``_(no response)_`` empty body) -- i.e. the provider is
    broken (key dead, empty / no-response), not a genuine stump (where the model DID answer, just
    wrongly). The earliest signal a worker raises to abort the whole run."""
    mr = folder / "model_responses.md"
    if not mr.exists():
        return False
    _n, nfail = _trial_failures(mr.read_text(encoding="utf-8", errors="ignore"))
    return nfail >= min_failed


def cleanup_unfinished(out_root, stumped_path, trials_expected: int) -> dict:
    """Full-scan the examples dir and remove every case folder that did NOT finish cleanly:
    no/partial ``model_responses.md`` (interrupted), or >=3 FAILED trials -- a trial that hit an
    API/auth error OR returned ``_(no response)_`` (empty model output). Then prune + renumber
    ``stumped_v3.json`` to the survivors and re-sync ``samples.jsonl`` / ``samples.json`` to the
    folders still on disk. Genuine complete folders (full trial set, real answers) are kept.
    Returns a summary dict; backups end in ``.pre_abort.bak``."""
    EX = Path(out_root)
    remove = []
    for folder in EX.glob("case_*"):
        if not folder.is_dir():
            continue
        mr = folder / "model_responses.md"
        if not mr.exists():
            remove.append(folder.name)
            continue
        n, nfail = _trial_failures(mr.read_text(encoding="utf-8", errors="ignore"))
        if (n < trials_expected) or (nfail >= 3):
            remove.append(folder.name)
    removeset = set(remove)

    deleted = 0
    for name in remove:
        p = EX / name
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
            if not p.exists():
                deleted += 1

    # prune + renumber stumped_v3.json
    sv = Path(stumped_path)
    pruned, stumped_now = 0, 0
    if sv.exists():
        try:
            d = json.load(open(sv, encoding="utf-8"))
            shutil.copy2(sv, str(sv) + ".pre_abort.bak")
            before = len(d)
            d = [x for x in d if x.get("case_id") not in removeset]
            for i, x in enumerate(d, start=1):
                x["id"] = i
            json.dump(d, open(sv, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            pruned, stumped_now = before - len(d), len(d)
        except json.JSONDecodeError:
            stumped_now = -1  # corrupt -> leave for manual repair

    # re-sync samples.jsonl + samples.json to the surviving folders (dedup last-wins per case)
    jsonl = EX / "samples.jsonl"
    dropped, samples_now = 0, 0
    if jsonl.exists():
        rows = {}
        with open(jsonl, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if r.get("case_id"):
                    rows[r["case_id"]] = r
        kept = {c: r for c, r in rows.items() if (EX / c).is_dir()}
        dropped, samples_now = len(rows) - len(kept), len(kept)
        shutil.copy2(jsonl, str(jsonl) + ".pre_abort.bak")
        with open(jsonl, "w", encoding="utf-8") as f:
            for r in kept.values():
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        try:
            json.dump(list(kept.values()), open(EX / "samples.json", "w", encoding="utf-8"),
                      ensure_ascii=False, indent=2)
        except OSError:
            pass

    return {
        "removed_folders": deleted,
        "stumped_pruned": pruned,
        "stumped_now": stumped_now,
        "samples_dropped": dropped,
        "samples_now": samples_now,
    }
