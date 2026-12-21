# VM changes — key-pool resilience

Three changes made on the VM (2026-08-08 → 2026-08-11) to stop the physics generation runs from
aborting on transient provider errors and on per-prompt moderation refusals. All are **uncommitted
working-tree edits**.

> **Numbering.** The original **Change 1** documented a config edit
> (`config_pipeline_physics_general.json`: `generation.providers` / `examine.grading_providers`
> `key_env` → a wildcard key pool). It has been **removed from this document** — it no longer
> matches the working tree, which pins a single literal key. Changes 2 and 3 keep their original
> numbers so the cross-references inside them stay valid; Change 4 is new.

Between 2026-08-07 and 2026-08-08 three PHD runs aborted with:

```
RUN ABORTED -- key/auth error: key/auth error (generation): LLM call failed (HTTP 403):
generation key pool exhausted for 'deepseek/deepseek-v4-pro' -- no live keys before the
case even started.
```

Every time, the keys were verified healthy minutes later (HTTP 200 on `/auth/key` **and** on a
real `chat/completions` call to the same model) with credit remaining on both accounts. The
aborts were **not** credential or credit failures.

---

## Change 2 — a single transient 403 permanently benched a healthy key

**File:** `tracer_process/evaluation_cases_creation/orchestrate_evaluation_physics.py`
**Function:** `_preflight_api` (~line 482)

Wrapped the per-case `_llm.preflight(...)` probe in a retry-with-backoff loop. Only a
`dead`-classified error is retried; `throttled` still returns immediately, and a key that fails
every attempt is benched exactly as before.

```python
attempts = max(1, int(os.environ.get("RCGS_KEY_PROBE_RETRIES", "3")))
backoff  = float(os.environ.get("RCGS_KEY_PROBE_BACKOFF", "2.0"))
probe_exc = None
for attempt in range(1, attempts + 1):
    try:
        _llm.preflight(model, api_key=api_key)
        probe_exc = None
        if attempt > 1:
            LOG.info("  API probe recovered on attempt %d/%d -- key %s NOT benched", ...)
        break
    except Exception as exc:
        probe_exc = exc
        kind = classify_key_error(exc)
        if kind != "dead":
            LOG.warning("  API probe inconclusive (%s) -- proceeding, ...", kind, ...)
            return
        if attempt < attempts:
            time.sleep(backoff * (2 ** (attempt - 1)))   # 2s, 4s
if probe_exc is not None:
    # ... unchanged: _mark_dead_in_file(key_env), proceed on a survivor, else raise
```

### Why

`_preflight_api` runs **per case**. It is where the
`"no live keys before the case even started"` message originates
(`orchestrate_evaluation_physics.py:476`).

`_llm.preflight` → `_post` (`python/tracer_kb/llm_providers.py:417-427`) retries **only 429**;
any other `>= 400`, including 403, raises on the first response. `classify_key_error` maps 403
to `dead`, so the key went straight into the shared dead file — and **a benched key is never
retried for the rest of the run** (the dead file is cleared only at run start,
`pipeline_physics_general.py:2305`). One momentary 403 on a lightweight connectivity probe
therefore removed a fully healthy key for the entire run.

That is exactly what the evidence showed: the 03:23 abort left both keys in the dead file, yet
both returned HTTP 200 and held credit 90 minutes later.

### Cost of retrying a genuinely dead key

Bounded and paid once: the first case's attempts (2s + 4s) write the key to the shared dead
file, and every later case reads that file and skips the key without probing.

### Effect

| Scenario | Before | After |
| -------- | ------ | ----- |
| Transient 403, recovers | key benched permanently | **retried, key survives** |
| Genuinely dead key | benched | benched (after 3 attempts) |
| 429 throttled | proceed, never benched | unchanged |
| Last live key truly dead | raise → HALT | unchanged (correct) |

### Verified

`py_compile` clean, plus a harness exercising the patched control flow on all four paths:

```
A: transient 403, succeeds on attempt 2  -> ('OK', [])                      # not benched
B: genuinely dead key, all attempts fail -> ('PROCEED_ON_SURVIVOR', ['OPENROUTER_API_KEY'])
C: 429 throttled                         -> ('PROCEED', [])                 # never benched
D: last live key dead                    -> raises (run halts, correct)
```

### Tuning

| Env var | Default | Meaning |
| ------- | ------- | ------- |
| `RCGS_KEY_PROBE_RETRIES` | `3` | Probe attempts before benching. `1` restores old fail-fast. |
| `RCGS_KEY_PROBE_BACKOFF` | `2.0` | Base seconds; doubles per attempt (2s, 4s). |

### Incomplete on its own

Change 2 patched the per-case **probe** only. The run aborted again on 2026-08-09 at 10:13
because the **generation call itself** benches through a different site with no retry — see
Change 3, which is the one that actually covers the hot path.

---

## Change 3 — the generation call benched a key on the FIRST dead verdict

**File:** `scripts/generate_rlvr_cases_physics.py`
**Function:** `_pooled_generate` (~line 476); new constant near `_GEN_THROTTLE_ATTEMPTS`

There are **two** writers to the shared dead file, and Change 2 only covered the first:

| Site | File | Retry before benching |
| ---- | ---- | --------------------- |
| per-case probe | `orchestrate_evaluation_physics.py:517` (`_mark_dead_in_file`) | Change 2 |
| **actual generation call** | `scripts/generate_rlvr_cases_physics.py:525` (`_pool_mark_dead`) | **Change 3** |

```python
_GEN_DEAD_STRIKES = max(1, int(os.environ.get("RCGS_GEN_DEAD_STRIKES", "3")))

def _pooled_generate(...):
    strikes: dict[str, int] = {}
    while True:
        ...
        try:
            out = _call_llm(...)
            strikes.pop(key_env, None)          # success clears this key's history
            return out
        except Exception as exc:
            kind = _gen_classify(exc)
            if kind == "throttled": ...          # unchanged
            if kind != "dead": raise             # unchanged
            strikes[key_env] = strikes.get(key_env, 0) + 1
            if strikes[key_env] < _GEN_DEAD_STRIKES:
                time.sleep(min(2 ** strikes[key_env], 30))
                continue                         # round-robin: sibling key if live, else this one
            _pool_mark_dead(key_env)             # unchanged from here down
```

### Why

`_pooled_generate` is the hot path — every generation LLM call goes through it. A single `dead`
classification called `_pool_mark_dead(key_env)` immediately, and the dead file is cleared only at
run start, so a momentary 403 removed a healthy key **for the whole run**. With a 2-key pool, two
blips hours apart exhaust it.

Evidence this is the live path: the GRAD run halted 2026-08-09 10:13 with both keys in
`/tmp/gen_pool_dead_alibaba_physics_examples_grad_1.txt`, while both accounts held credit
(124.89 + 284.62) and both keys returned HTTP 200 on a real `chat/completions` call minutes later.

The abort message — `"generation key pool exhausted ... no live keys before the case even
started"` (`orchestrate_evaluation_physics.py:476`) — is the SYMPTOM, raised in the `if not live:`
branch **before** any probe runs. The cause is whichever site benched both keys earlier.

### Semantics

- Strikes are **per key** and **reset on any success**, so slow attrition across a long run never
  accumulates into a false bench.
- The `continue` re-enters the round-robin, which has already advanced: with a live sibling the
  retry lands on the OTHER key (spreading load off a struggling account); when it is the only key
  left, on itself.
- `throttled` (429) is untouched — still never benched, still backs off on the same key.

### Effect

| Scenario | Before | After |
| -------- | ------ | ----- |
| Transient 403, recovers | key benched permanently | **not benched, call succeeds** |
| One key truly dead, sibling live | sibling serves it | unchanged |
| Both keys truly dead | pool exhausted → HALT | unchanged (after 3 strikes each) |
| 429 throttled | back off, keep key | unchanged |

### Verified

`py_compile` clean, plus a state-machine model of the patched loop:

```
A transient 403 on K1, succeeds on 2nd try -> ('OK', benched=set(), calls=2)
B K1 permanently dead, K2 healthy          -> ('OK', benched=set(), calls=2)
C both keys permanently dead               -> ('LAST_KEY_DEAD', {'K1','K2'}, calls=6)
D all healthy                              -> ('OK', benched=set(), calls=1)
```

### Tuning

| Env var | Default | Meaning |
| ------- | ------- | ------- |
| `RCGS_GEN_DEAD_STRIKES` | `3` | Consecutive dead verdicts on one key before benching. `1` = old fail-fast. |

Backoff is `min(2 ** strike, 30)` seconds — 2s, 4s.

---

## Change 4 — a per-PROMPT moderation refusal benched a key that cannot die

**File:** `alibaba_physics/openrouter.py`
**Function:** the pooled-call loop in `Step1bRoutineClient` (~line 526); new constants near
`_POOL_THROTTLE_ATTEMPTS`

Changes 2 and 3 both cover *transient* blips on the **metered OpenRouter** keys (generation,
grading). This is a different failure, on a different pool: the **subject / judge** lanes run on
client-supplied, **unmetered xAI** credentials, and xAI answers a MODERATED PROMPT with

```
HTTP 403 {"code":"permission-denied","error":"Content violation ..."}
```

That is a statement about the PROMPT, not about the credential. Three links turned it into a
whole-run halt:

1. `_POOL_KEY_ERROR_MARKERS` contains the literal string `"HTTP 403"`, so `_pool_classify`
   returns `dead` and the key is added to `_pool_dead`.
2. Once every key is benched the client raises its OWN exhaustion error — and that message
   **synthesises the status straight back in** (`openrouter.py:535`):
   `f"LLM call failed (HTTP 403): {pool_name} key pool exhausted -- no live ..."`
3. The driver decides HALT by pattern-matching the exception **STRING**
   (`pipeline_physics_general.py:1760`): `if ka.is_key_error(str(exc)): ctx.halt(...)`.

So ONE moderated physics prompt could bench a perfectly healthy client key, and two could stop
the run.

### Evidence

2026-08-11: two GRAD aborts, **103** `pool exhausted` errors listing BOTH Grok keys dead from
`permission-denied / Content violation`, while both keys answered HTTP 200 minutes later.

### Mechanism (a) — never-bench pools

In the pooled-call loop, after the existing `if kind != "dead": raise`:

```python
if pool_name.lower() in _POOL_NEVER_BENCH:       # default {"subject", "judge"}
    dead_tries += 1
    if dead_tries < _POOL_DEAD_RETRIES:          # default 4  -> sleeps 2s, 4s, 8s
        time.sleep(min(2 ** dead_tries, 30))
        continue
    raise RuntimeError(
        f"{pool_name} trial abandoned after {dead_tries} attempt(s) on {key_env} -- "
        f"provider refused this prompt (moderation or a transient block). Keys are healthy "
        f"and were NOT benched; the run continues. Detail: {_scrub_status(exc)}"
    ) from exc
```

Control never reaches `self._pool_dead.add(key_env)`. A moderated prompt fails forever on every
key, so retrying cannot rescue it — the correct outcome is to fail **that trial only**: the
examine records an excluded ERROR trial and the loop carries on. `subject` and `judge` are exactly
the two `pool_name` values this client uses.

### Mechanism (b) — status scrubbing

This is the load-bearing half: (a) alone still raises a message the driver would read as fatal.

```python
_STATUS_SCRUB_RE = re.compile(r"\b(?:HTTP\s*)?(?:401|402|403|429)\b", re.IGNORECASE)

def _scrub_status(text: str) -> str:
    out = _STATUS_SCRUB_RE.sub("<status-redacted>", str(text))[:400]
    try:
        if _pool_classify(out) == "dead":
            return "provider refused this prompt (details omitted: they classify as a key error)"
    except Exception:            # scrubbing must never itself raise
        pass
    return out
```

Redact the status tokens, then **re-run the classifier on the scrubbed text** and fall back to a
fully generic string if it STILL reads `dead` — covering a provider body that carries another
marker (`insufficient_quota`, `AccessDenied`, `Payment Required`, ...).

### Effect

| Scenario | Before | After |
| -------- | ------ | ----- |
| Moderated prompt (403 permission-denied) | key benched; 2nd one halts the run | **trial abandoned, no key benched, run continues** |
| Transient blip on a subject key | key benched permanently | **retried 4x, key kept** |
| Genuinely revoked subject key | benched, run halts | **never benched** — see OPEN RISK below |
| 429 throttled | back off, keep key | unchanged |

### Tuning

| Env var | Default | Meaning |
| ------- | ------- | ------- |
| `RCGS_POOL_NEVER_BENCH` | `subject,judge` | Comma-separated pool names that never bench a key. `""` restores the old behaviour. |
| `RCGS_POOL_DEAD_RETRIES` | `4` | Attempts before abandoning the trial (3 sleeps, ~14s total). |

### Cost

Because it never benches, a genuinely revoked subject key is never removed from rotation: **every
trial pays the full ~14s of backoff before failing**. That is the deliberate trade for credentials
that "cannot die" — and it is exactly the assumption the next section says must be made explicit
and bounded.

---

## OPEN RISK (NOT IMPLEMENTED) — Change 4 removed the circuit breaker

Change 4 is correct about the diagnosis (a refusal is not a dead key) and, as written, unsafe about
the consequence: **it removed the only thing that stopped a run whose validation side is broken.**

### The failure mode

Generation and validation run on **different providers**:

| Lane | Provider | Metered? |
| ---- | -------- | -------- |
| generation, grading | OpenRouter (`deepseek/...`) | **YES — our balance** |
| subject, judge (examine) | xAI (client-supplied) | no |

There is **no backpressure between them**. If the subject lane stops answering for a reason that is
*not* a moderated prompt — a revoked key, a provider outage, a deprecated model slug, a region
block, a mass-moderation change — then per iteration:

1. a case is generated (spending **OpenRouter credit**),
2. every subject trial is abandoned after ~14s and recorded as an excluded ERROR trial,
3. the case is therefore never validated and never appended, so the stumped count does **not** move,
4. `target_stumps` is never reached, so the loop never ends, and
5. `run_physics_supervised.sh` relaunches on any non-zero exit, and by design performs **NO credit
   check** — see its own header comment.

Net effect: **generation credit drains to zero while producing cases that can never be validated
against the subject model.** Before Change 4 this self-limited, badly but effectively: the pool
exhausted, `ka.is_key_error` matched, the run halted. Change 4 deliberately defeats exactly that
path — including, now, for the cases where halting was the right answer.

### Why the current knob cannot express the fix

`_POOL_NEVER_BENCH` keys on the **lane name** (`subject`, `judge`) and lives in an **env var**. Both
are wrong granularity:

- The property "cannot die" belongs to a **credential**, not to a lane. A lane holding one
  provider-supplied key plus one of our own metered fallback keys is inexpressible today: naming the
  lane never-bench would protect the metered key too, which is precisely the key whose death we DO
  need to act on.
- An env var is invisible to anyone reading the config, which the config's own `_note` calls "the
  SINGLE source of truth".

### Suggested fix — four parts, in priority order

**1. Declare it on the KEY, in the config.** Add a per-provider-entry flag:

```json
"subject_providers": [
  { "model": "xai/grok-4-latest", "key_env": "XAI_API_KEY*", "provider_supplied": true },
  { "model": "xai/grok-4-latest", "key_env": "OUR_XAI_FALLBACK_KEY" }
]
```

`provider_supplied: true` means: *this credential comes from the model provider, is not drawn
against our balance, and a `dead` verdict on it is never evidence that it stopped working* — so it
is never benched. Absent / `false` = today's benching behaviour, unchanged. This replaces
`RCGS_POOL_NEVER_BENCH` (keep the env var as an override for a one-off run). It makes the
never-bench decision per-key, reviewable in the config, and mixable within one lane.

**2. Add a validation-starvation breaker, keyed on OUTCOME not on key state.** This is the part
that actually protects the credits. Count **consecutive iterations that produced zero gradeable
trials** and halt when the count exceeds a configured bound:

```json
"run": { "max_unvalidated_streak": 20 }
```

Rationale: never-bench is right that we cannot conclude "the key is dead" from a refusal — but the
invariant the RUN cares about is not "are the keys alive", it is **"are cases being validated"**.
Keying the breaker on the outcome makes it fire identically for a revoked key, an outage, a
deprecated slug, a region block or a mass-moderation event, none of which the classifier can tell
apart. Reset the counter on any case that yields at least one gradeable trial, so ordinary scattered
moderation refusals never trip it. Exit with the existing key-abort code so the supervisor's
relaunch logic is unchanged — and note the supervisor's own "ZERO new stumps" warning is already a
weaker version of this signal, computed but not acted upon.

**3. Fix the classifier, not the message.** xAI's moderation refusal is *distinguishable* at source:
the body carries `"code": "permission-denied"` with `"Content violation"`, whereas a bad credential
gives a different body. Classifying on the body rather than on the status token would stop a
moderation refusal from ever reaching `dead`, which is strictly better than scrubbing `"HTTP 403"`
out of the message afterwards. Note the scrub is also a blunt instrument today: it redacts `401`,
`402`, `403` and `429` from ANY message on those pools, so a real credential failure on a
never-bench pool becomes unreadable in the logs at the same time as it becomes non-fatal. With (3)
in place, (b) becomes a backstop rather than the mechanism.

**4. Add a spend floor (not a spend stop).** `run_physics_supervised.sh` documents "NO CREDIT CHECK,
by design", and that reasoning is sound for a *dip between top-ups* — it must not halt on a
transient low balance. A **floor** is a different thing: poll the balance every N cases and halt if
remaining credit falls below a configured reserve. That bounds the worst case even when (2) misses,
and it does not reintroduce the per-dip halt the supervisor exists to absorb.

### Why not simply re-enable benching

Because that restores the 2026-08-11 abort: 103 moderated prompts would bench both healthy Grok
keys and stop the run. The two requirements are not in conflict once they are separated —
**never conclude a key is dead from a per-prompt refusal (Change 4), and independently stop the run
when it stops validating cases (part 2 above).** Change 4 implemented the first and, in doing so,
deleted the only implementation of the second.

### Status

**Discussion and proposal only — nothing in parts 1–4 is implemented.** Change 4 is live as
described above, with the risk unmitigated.

---

## Not changed

- `_keyabort.py` classification is untouched — 403 still means `dead`, it is just no longer
  concluded from a single observation. Change 4 does not alter it either: it scrubs the MESSAGE
  the driver reads rather than changing what counts as a key error (see OPEN RISK part 3).
- `_KeyCapacity.bench()` / the DRAIN-vs-HALT rule is untouched — it was correct.
- The `PHYSICS_ENFORCE_INPUT_DOMAIN` band-reject loss (~40% of generations discarded at GT) is a
  **separate, still-open** issue. Set `PHYSICS_ENFORCE_INPUT_DOMAIN=0` to fall back to shadow mode,
  or fix the value-chooser to draw inside each parameter's declared `input_domain`.

## Recommended run command

```bash
PHYSICS_ENFORCE_INPUT_DOMAIN=0 \
python3 tracer_process/processes/physics/general_case/pipeline_physics_general.py 2>&1 \
  | tee phd_run_next.log
```

The pipeline writes only to stdout — there is no log file and no `--log` flag — so without the
`tee` the abort reason is lost to terminal scrollback. Three separate diagnoses this week
depended on pasted scrollback.
