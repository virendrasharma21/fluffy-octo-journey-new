"""Per-run LLM token accounting, shared across the physics RLVR factory.

All three stages that make LLM calls -- step 1 (generator `generate_rlvr_cases_physics.py`),
step 2 (harness `rlvr_eval_harness_physics.py`), and step 3 + step 1b (orchestrator
`orchestrate_evaluation_physics.py`) -- record each call here and flush to the SAME
``<case_folder>/token_usage.json``, APPENDING one run record per stage-run so the file
accumulates a complete token history per case across every run.

Each call is recorded into a ``threading.local`` list (parallel cases never mix). A stage
resets the list before a run, records each call, and flushes at the end with a ``stage`` label.
Using one module guarantees every stage writes the identical on-disk schema, so cross-stage /
cross-process appends to the same file stay consistent.

Schema written to ``<case>/token_usage.json``::

    {
      "runs": [
        {"timestamp", "stage", "model", "n_calls", "tokens_in", "tokens_out",
         "calls": [{"purpose", "model", "tokens_in", "tokens_out", ...}, ...]},
        ...                                   # one entry appended per stage-run
      ],
      "factory_totals_by_model": {"<model>": {"tokens_in", "tokens_out", "n_calls"}},
      "subject_totals_by_model": {"<model>": {"tokens_in", "tokens_out", "n_calls"}},
      "n_runs": N
    }

Aggregates are PER MODEL (different models bill differently, so they are never summed
together) and SPLIT into two buckets: ``factory_totals_by_model`` (authoring step 1, judging
step 2, assembling step 3 -- the cost to BUILD/grade the case) and ``subject_totals_by_model``
(the model-under-test, step 1b). The subject is a separate bucket so it is never folded into
the factory's same-model total -- it is the measured entity with its own cost attribution.
There is deliberately NO single cross-model grand total (it would be billing-meaningless).
"""
from __future__ import annotations

import json
import threading
import time
from pathlib import Path
from typing import Any

_local = threading.local()


def reset() -> None:
    """Start a fresh per-thread call list for the next stage-run."""
    _local.calls = []


def record(rec: dict) -> None:
    """Append one normalized per-call record (no-op if reset() was not called first)."""
    calls = getattr(_local, "calls", None)
    if calls is not None:
        calls.append(rec)


def record_anthropic(purpose: str, model: str, data: dict,
                     *, thinking: bool = False, web: bool = False) -> None:
    """Record token usage from a raw Anthropic /messages response dict."""
    u = (data or {}).get("usage", {}) or {}
    st = u.get("server_tool_use") if isinstance(u.get("server_tool_use"), dict) else {}
    record({
        "purpose": purpose or "anthropic", "model": model,
        "tokens_in": u.get("input_tokens", 0), "tokens_out": u.get("output_tokens", 0),
        "cache_read": u.get("cache_read_input_tokens", 0),
        "cache_write": u.get("cache_creation_input_tokens", 0),
        "web_searches": (st or {}).get("web_search_requests", 0),
        "thinking": bool(thinking), "web": bool(web),
        "ts": time.strftime("%H:%M:%S"),
    })


def record_openrouter(purpose: str, model: str, data: dict) -> None:
    """Record token usage from a raw OpenRouter chat-completions response dict."""
    u = (data or {}).get("usage", {}) or {}
    record({
        "purpose": purpose or "openrouter", "model": model,
        "tokens_in": u.get("prompt_tokens", 0), "tokens_out": u.get("completion_tokens", 0),
        "ts": time.strftime("%H:%M:%S"),
    })


def record_tokens(purpose: str, model: str, tokens_in: int, tokens_out: int, **extra: Any) -> None:
    """Record an already-extracted (tokens_in, tokens_out) pair (e.g. the orchestrator's
    multi-provider `_get_response_from_prompt`, which returns the counts directly)."""
    rec = {"purpose": purpose, "model": model,
           "tokens_in": int(tokens_in or 0), "tokens_out": int(tokens_out or 0),
           "ts": time.strftime("%H:%M:%S")}
    rec.update(extra)
    record(rec)


def flush(case_dir, model: str, *, stage: str = "") -> None:
    """Append the current per-thread calls as ONE run record to case_dir/token_usage.json.

    Reads the existing file (if any) and appends, so the file accumulates history across every
    run of every stage. No-op when no calls were recorded (e.g. a keyless gt-only run)."""
    calls = getattr(_local, "calls", None) or []
    if not calls or not case_dir:
        return
    folder = Path(case_dir)
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except Exception:  # noqa: BLE001
        return
    path = folder / "token_usage.json"
    doc: dict = {"runs": []}
    if path.exists():
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            doc = {"runs": []}
    if not isinstance(doc.get("runs"), list):
        doc["runs"] = []
    run_in = sum(int(c.get("tokens_in") or 0) for c in calls)
    run_out = sum(int(c.get("tokens_out") or 0) for c in calls)
    run_rec = {"timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"), "model": model,
               "n_calls": len(calls), "tokens_in": run_in, "tokens_out": run_out,
               "calls": list(calls)}
    if stage:
        run_rec["stage"] = stage
    doc["runs"].append(run_rec)
    # Recompute PER-MODEL aggregates from ALL runs, in two SEPARATE buckets: the model-under-test
    # (step 1b, stage 'step1b_subject') is the SUBJECT bucket; everything else (author/judge/
    # assemble) is the FACTORY bucket. Per model because different models bill differently; the
    # subject is never summed into the factory's same-model total. Recomputed each flush so the
    # buckets stay correct and self-heal across schema changes / partial writes.
    factory: dict = {}
    subject: dict = {}
    for run in doc["runs"]:
        bucket = subject if run.get("stage") == "step1b_subject" else factory
        for c in (run.get("calls") or []):
            m = c.get("model") or run.get("model") or "unknown"
            agg = bucket.setdefault(m, {"tokens_in": 0, "tokens_out": 0, "n_calls": 0})
            agg["tokens_in"] += int(c.get("tokens_in") or 0)
            agg["tokens_out"] += int(c.get("tokens_out") or 0)
            agg["n_calls"] += 1
    doc["factory_totals_by_model"] = factory
    doc["subject_totals_by_model"] = subject
    doc["n_runs"] = len(doc["runs"])
    doc.pop("grand_totals", None)  # removed: a single cross-model sum is billing-meaningless
    try:
        path.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
        bucket = subject if stage == "step1b_subject" else factory
        bname = "subject" if stage == "step1b_subject" else "factory"
        summ = "; ".join(f"{m} in={v['tokens_in']:,} out={v['tokens_out']:,}"
                         for m, v in bucket.items()) or "(none)"
        print(f"  [{stage or 'llm'}] token usage this run: in={run_in:,} out={run_out:,} "
              f"({len(calls)} calls) -> {folder.name}/token_usage.json [{bname} by model: {summ}]")
    except Exception as exc:  # noqa: BLE001
        print(f"  WARNING: could not write token_usage.json: {exc}")
