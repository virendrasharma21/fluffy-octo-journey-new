#!/usr/bin/env python3
"""
pipeline_gate.py — TRACER-KB Ghost Protocol pipeline orchestrator.

Reads pipeline_manifest.json, checks preconditions, enforces execution order,
and can run all passes in dependency order.

Usage:
    python3 scripts/pipeline_gate.py status           # show all passes + status
    python3 scripts/pipeline_gate.py check p1         # check if p1 can run
    python3 scripts/pipeline_gate.py run-all          # execute in dependency order
    python3 scripts/pipeline_gate.py run p0 p1 p2     # run specified passes
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = REPO_ROOT / "pipeline_manifest.json"
LANCEDB_DIR = REPO_ROOT / "lancedb"

ANSI_GREEN = "\033[92m"
ANSI_YELLOW = "\033[93m"
ANSI_RED = "\033[91m"
ANSI_RESET = "\033[0m"
ANSI_BOLD = "\033[1m"


def _green(s: str) -> str: return f"{ANSI_GREEN}{s}{ANSI_RESET}"
def _yellow(s: str) -> str: return f"{ANSI_YELLOW}{s}{ANSI_RESET}"
def _red(s: str) -> str: return f"{ANSI_RED}{s}{ANSI_RESET}"
def _bold(s: str) -> str: return f"{ANSI_BOLD}{s}{ANSI_RESET}"


def load_manifest() -> dict[str, Any]:
    if not MANIFEST_PATH.exists():
        print(_red(f"FATAL: {MANIFEST_PATH} not found"), file=sys.stderr)
        sys.exit(1)
    return json.loads(MANIFEST_PATH.read_text())


def _lance_table_count(table_name: str) -> int:
    """Return row count of a LanceDB table, or 0 if not accessible."""
    try:
        import lancedb  # noqa: PLC0415
        db = lancedb.connect(str(LANCEDB_DIR))
        tbl = db.open_table(table_name)
        return tbl.count_rows()
    except Exception:
        return 0


def _file_exists(rel_path: str) -> bool:
    return (REPO_ROOT / rel_path).exists()


def check_preconditions(pass_id: str, spec: dict[str, Any]) -> tuple[bool, list[str]]:
    """Returns (can_run, list_of_missing)."""
    missing: list[str] = []

    for f in spec.get("requires_files", []):
        if not _file_exists(f):
            missing.append(f"FILE missing: {f}")

    for t in spec.get("requires_tables", []):
        count = _lance_table_count(t)
        if count == 0:
            missing.append(f"TABLE empty/missing: {t}")

    return len(missing) == 0, missing


def check_postconditions(pass_id: str, spec: dict[str, Any]) -> tuple[bool, list[str]]:
    """Returns (passed, list_of_failures)."""
    failures: list[str] = []

    for f in spec.get("produces_files", []):
        if not _file_exists(f):
            failures.append(f"FILE not produced: {f}")

    for t, min_rows in spec.get("postcondition_table_min_rows", {}).items():
        count = _lance_table_count(t)
        if count < min_rows:
            failures.append(f"TABLE {t}: only {count} rows (need ≥{min_rows})")

    # Free-form postcondition string (file check).
    post = spec.get("postcondition", "")
    if post and "exists" in post:
        fname = post.replace(" exists", "").strip()
        if not _file_exists(fname):
            failures.append(f"POSTCONDITION failed: {post}")

    return len(failures) == 0, failures


def pass_status(pass_id: str, spec: dict[str, Any]) -> str:
    """Returns 'done' | 'ready' | 'blocked'."""
    post_ok, _ = check_postconditions(pass_id, spec)
    if post_ok:
        return "done"
    pre_ok, _ = check_preconditions(pass_id, spec)
    if pre_ok:
        return "ready"
    return "blocked"


def cmd_status(manifest: dict[str, Any]) -> None:
    passes = manifest["passes"]
    dep_order = manifest["dependency_order"]
    print(_bold(f"\n{'Pass':<6} {'Name':<28} {'Status':<10} Description"))
    print("─" * 90)
    for pid in dep_order:
        if pid not in passes:
            continue
        spec = passes[pid]
        st = pass_status(pid, spec)
        if st == "done":
            marker = _green("✓ done ")
        elif st == "ready":
            marker = _yellow("▷ ready")
        else:
            marker = _red("✗ block")
        desc = spec.get("description", "")[:55]
        print(f"{pid:<6} {spec['name']:<28} {marker}  {desc}")
    print()


def cmd_check(manifest: dict[str, Any], pass_id: str) -> None:
    passes = manifest["passes"]
    if pass_id not in passes:
        print(_red(f"Unknown pass: {pass_id}"), file=sys.stderr)
        sys.exit(1)
    spec = passes[pass_id]
    can_run, missing = check_preconditions(pass_id, spec)
    if can_run:
        print(_green(f"✓ {pass_id} ({spec['name']}) is READY to run"))
        print(f"  command: {spec.get('command', '(none)')}")
    else:
        print(_red(f"✗ {pass_id} ({spec['name']}) BLOCKED"))
        for m in missing:
            print(f"  • {m}")
        print()
        print("Hint: run the following passes first:")
        for pid, s in passes.items():
            for prod in s.get("produces_files", []) + [f"lancedb/{t}" for t in s.get("produces_tables", [])]:
                for m in missing:
                    if prod in m or any(t in m for t in s.get("produces_tables", [])):
                        print(f"  pipeline_gate.py run {pid}")


def cmd_run(manifest: dict[str, Any], pass_ids: list[str], dry_run: bool = False) -> None:
    passes = manifest["passes"]
    for pid in pass_ids:
        if pid not in passes:
            print(_red(f"Unknown pass: {pid}"), file=sys.stderr)
            sys.exit(1)

    for pid in pass_ids:
        spec = passes[pid]
        can_run, missing = check_preconditions(pid, spec)
        if not can_run:
            print(_red(f"\n✗ BLOCKED: {pid} ({spec['name']})"))
            for m in missing:
                print(f"  • {m}")
            sys.exit(1)

        cmd = spec.get("command", "")
        print(_bold(f"\n▷ Running {pid}: {spec['name']}"))
        print(f"  {cmd}")

        if dry_run:
            print("  [dry-run: skipping execution]")
            continue

        start = datetime.now(timezone.utc)
        result = subprocess.run(cmd, shell=True, cwd=str(REPO_ROOT))
        elapsed = (datetime.now(timezone.utc) - start).total_seconds()

        if result.returncode != 0:
            print(_red(f"\n✗ FAILED: {pid} (exit {result.returncode}) after {elapsed:.1f}s"))
            sys.exit(result.returncode)

        post_ok, failures = check_postconditions(pid, spec)
        if not post_ok:
            print(_red(f"\n✗ POSTCONDITION FAILED: {pid}"))
            for f in failures:
                print(f"  • {f}")
            sys.exit(1)

        print(_green(f"  ✓ {pid} completed in {elapsed:.1f}s"))
        _record_provenance(pid, spec, elapsed)


def cmd_run_all(manifest: dict[str, Any], dry_run: bool = False) -> None:
    dep_order = manifest["dependency_order"]
    passes = manifest["passes"]
    pending = [pid for pid in dep_order if pid in passes and pass_status(pid, passes[pid]) != "done"]
    if not pending:
        print(_green("All passes already done!"))
        return
    print(f"Passes to run: {', '.join(pending)}")
    cmd_run(manifest, pending, dry_run=dry_run)


def _record_provenance(pass_id: str, spec: dict[str, Any], elapsed: float) -> None:
    """Append a provenance entry to data/ghost_enrichment/provenance_log.jsonl"""
    prov_dir = REPO_ROOT / "data" / "ghost_enrichment"
    prov_dir.mkdir(parents=True, exist_ok=True)
    entry = {
        "pass_id": pass_id,
        "pass_name": spec.get("name"),
        "completed_at": datetime.now(timezone.utc).isoformat(),
        "elapsed_seconds": round(elapsed, 2),
        "produces_files": spec.get("produces_files", []),
        "produces_tables": spec.get("produces_tables", []),
    }
    prov_path = prov_dir / "provenance_log.jsonl"
    with open(prov_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="TRACER-KB pipeline gate and orchestrator.")
    ap.add_argument("command", choices=["status", "check", "run", "run-all"],
                    help="status | check PASS | run PASS... | run-all")
    ap.add_argument("args", nargs="*", help="Pass IDs for check/run")
    ap.add_argument("--dry-run", action="store_true", help="Print commands without executing")
    args = ap.parse_args()

    manifest = load_manifest()

    if args.command == "status":
        cmd_status(manifest)
    elif args.command == "check":
        if not args.args:
            print("Usage: pipeline_gate.py check PASS_ID", file=sys.stderr)
            sys.exit(1)
        cmd_check(manifest, args.args[0])
    elif args.command == "run":
        if not args.args:
            print("Usage: pipeline_gate.py run PASS_ID [PASS_ID ...]", file=sys.stderr)
            sys.exit(1)
        cmd_run(manifest, args.args, dry_run=args.dry_run)
    elif args.command == "run-all":
        cmd_run_all(manifest, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
