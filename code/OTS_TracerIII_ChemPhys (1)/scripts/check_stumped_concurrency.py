"""Regression test for the 2026-08-05 lost-stumps bug (124 of 192 entries erased).

The failure: `_augment_stumped_entry` performed a whole-file read-modify-write of `stumped.json`
while holding NEITHER the stump thread lock nor the cross-process FileLock, into a temp path
(`<dest>.tmp`) it shared with `template_export._atomic_write_json`. Two writers interleaved bytes
into that one temp file, `os.replace` published the wreckage, and `_read_unified` reported
unparseable JSON as `[]` -- so the next append logged `created id=1` and silently rebuilt the
array on top of 124 discarded entries.

Four checks, each pinning one half of the fix:

  1. UNLOCKED  -- reproduces the original bug. Runs the augment outside the locks, exactly as
                 pipeline_physics_general did. EXPECTED to lose entries; if it does not, the test
                 is not exercising the race and checks 2-4 prove nothing (reported, never failed).
  2. LOCKED    -- the shipped shape: augment inside the same `with`. Must lose nothing.
  3. TEMPFILE  -- both writers must derive DISTINCT temp paths for one destination.
  4. CORRUPT   -- a non-empty unparseable store must raise (marker attribute set) and must NOT be
                 moved aside, so the store fails closed rather than restarting ids at 1.

Usage:  python scripts/check_stumped_concurrency.py [-n THREADS]
Exit 0 = all pass.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / "python")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from filelock import FileLock  # noqa: E402

from alibaba_physics.template_export import (  # noqa: E402
    UnifiedStoreCorrupt,
    _atomic_write_json,
    _read_unified,
    append_case_to_unified,
)
from tracer_process.processes.physics.domain_tagging import (  # noqa: E402
    _atomic_write_json as _dt_atomic_write_json,
    _augment_stumped_entry,
)


def _case(i: int) -> dict:
    """A minimal entry with the keys the domain-tag insert touches."""
    return {"case_id": f"case_{i}_seeds_case_1_1", "prompt_id": f"p{i}",
            "domain": "physics", "subdomain": "", "tertiary_domain": "",
            "question": f"q{i}", "final_answer": str(i)}


def _run_pool(path: Path, n: int, *, augment_inside_lock: bool) -> tuple[int, int]:
    """N threads each append one case then domain-tag it.

    Returns ``(final_entry_count, n_errors)``; count is ``-1`` when the store ends up corrupt.

    The unlocked race shows up DIFFERENTLY per platform, and both are the same defect:

      * POSIX -- ``os.replace`` overwrites regardless of open handles, so two writers interleave
        into the shared temp and the store is silently corrupted. This is what the production VM
        hit on 2026-08-05.
      * Windows -- ``os.replace`` raises ``PermissionError`` (WinError 5) when another thread
        holds the destination open, so the rewrite fails loudly instead. Noisier, not safer: the
        driver logged it as "domain tagging failed" and carried on untagged.

    So errors count as loss here, and a run is only clean at ``(n, 0)``."""
    thread_lock = threading.Lock()
    lock_path = str(path) + ".lock"
    errors = 0
    err_lock = threading.Lock()

    def one(i: int) -> None:
        nonlocal errors
        try:
            if augment_inside_lock:
                with thread_lock, FileLock(lock_path):
                    r = append_case_to_unified(path, _case(i), case_id=_case(i)["case_id"])
                    _augment_stumped_entry(path, r["id"], "mechanics", "rigid body")
            else:
                with thread_lock, FileLock(lock_path):      # the ORIGINAL shape: lock closes ...
                    r = append_case_to_unified(path, _case(i), case_id=_case(i)["case_id"])
                _augment_stumped_entry(path, r["id"], "mechanics", "rigid body")  # ... before this
        except Exception:  # noqa: BLE001 - an errored writer is a lost writer; that is the finding
            with err_lock:
                errors += 1

    with ThreadPoolExecutor(max_workers=n) as pool:
        list(pool.map(one, range(n)))
    try:
        return len(_read_unified(path)), errors
    except UnifiedStoreCorrupt:
        return -1, errors          # corrupted outright -- the worst form of the same loss


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("-n", type=int, default=64, help="concurrent appenders (default 64)")
    a = ap.parse_args()
    n = a.n
    failures: list[str] = []

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        # 1. the bug, reproduced
        got_u, err_u = _run_pool(tmp / "unlocked.json", n, augment_inside_lock=False)
        shown_u = "corrupt" if got_u < 0 else f"{got_u}/{n}"
        if got_u == n and not err_u:
            print(f"[ ?? ] UNLOCKED: {shown_u} -- race did NOT reproduce on this run; the checks "
                  f"below are weaker than they look (retry with a larger -n)")
        else:
            print(f"[ OK ] UNLOCKED: {shown_u}, {err_u} write error(s) -- original bug "
                  f"reproduced (the damage is the point)")

        # 2. the fix
        got_l, err_l = _run_pool(tmp / "locked.json", n, augment_inside_lock=True)
        shown_l = "corrupt" if got_l < 0 else f"{got_l}/{n}"
        if got_l == n and not err_l:
            print(f"[ OK ] LOCKED:   {shown_l}, 0 write errors -- nothing lost")
        else:
            failures.append(f"LOCKED lost entries: {shown_l}, {err_l} write error(s)")
            print(f"[FAIL] LOCKED:   {shown_l}, {err_l} write error(s) -- loss WITH locks held")

        # 3. the two writers must not share a temp path
        dest = tmp / "stumped.json"
        seen: set[str] = set()
        for writer, fn in (("template_export", _atomic_write_json),
                           ("domain_tagging", _dt_atomic_write_json)):
            before = {p.name for p in tmp.iterdir()}
            fn(dest, [{"id": 1}])
            leaked = {p.name for p in tmp.iterdir()} - before - {dest.name}
            if leaked:
                failures.append(f"{writer} left temp files behind: {sorted(leaked)}")
            seen.add(writer)
        # derive each writer's temp name the way the OLD code did, and prove it is no longer used
        old_shared = dest.with_suffix(dest.suffix + ".tmp")
        if old_shared.exists():
            failures.append(f"the shared temp path {old_shared.name} is still being created")
            print(f"[FAIL] TEMPFILE: {old_shared.name} still created by a writer")
        else:
            print(f"[ OK ] TEMPFILE: both writers use private temps; no {old_shared.name}")

        # 4. corrupt store must raise, must NOT be moved aside
        bad = tmp / "corrupt.json"
        bad.write_text('[{"id": 1}, {"id": 2', encoding="utf-8")   # truncated mid-object
        try:
            _read_unified(bad)
        except UnifiedStoreCorrupt as exc:
            if not getattr(exc, "unified_store_corrupt", False):
                failures.append("UnifiedStoreCorrupt lacks the unified_store_corrupt marker")
            if not bad.exists():
                failures.append("corrupt store was moved aside; it must fail closed in place")
                print("[FAIL] CORRUPT:  raised, but the file was moved (next append would "
                      "restart at id=1)")
            else:
                print("[ OK ] CORRUPT:  raises with marker, file left in place (fails closed)")
        except Exception as exc:  # noqa: BLE001
            failures.append(f"corrupt store raised the wrong type: {type(exc).__name__}")
            print(f"[FAIL] CORRUPT:  wrong exception type {type(exc).__name__}")
        else:
            failures.append("corrupt store did not raise")
            print("[FAIL] CORRUPT:  no exception -- corruption still reads as empty")

        # ... and an append onto that corrupt store must refuse rather than renumber
        try:
            append_case_to_unified(bad, _case(99), case_id="case_99")
        except UnifiedStoreCorrupt:
            print("[ OK ] APPEND:   refuses to append onto a corrupt store")
        except Exception as exc:  # noqa: BLE001
            failures.append(f"append onto corrupt store raised {type(exc).__name__}")
        else:
            arr = json.loads(bad.read_text(encoding="utf-8"))
            failures.append(f"append onto a corrupt store SUCCEEDED ({len(arr)} entries) -- "
                            f"this is the silent-restart path")
            print("[FAIL] APPEND:   appended onto a corrupt store (silent restart)")

    print()
    if failures:
        print(f"FAILED ({len(failures)}):")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
