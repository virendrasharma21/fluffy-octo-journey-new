"""
scripts/provenance.py — shared provenance tracking for all TRACER-KB pipeline passes.

Every script imports and uses Provenance to record:
- What pass produced a write
- What inputs (with SHA256 hashes) were consumed
- Before/after scores for verification tracking

Usage:
    from scripts.provenance import Provenance, init_provenance

    prov = Provenance(pass_id="p1", pass_name="citation_grounding")
    prov.record_input("variable_enrichment_with_rag.json")
    prov.record_input("rag_index.json")
    # ... do work ...
    prov.record_output("citations", rows_written=4231)
    prov.commit()

CLI:
    python3 scripts/provenance.py --init      # creates provenance table
    python3 scripts/provenance.py --history   # shows recent entries
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
PROV_LOG = REPO_ROOT / "data" / "ghost_enrichment" / "provenance_log.jsonl"
LANCEDB_DIR = REPO_ROOT / "lancedb"


def _sha256(path: str | Path) -> str:
    """Return the SHA256 hex digest of a file (first 64 chars)."""
    try:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()[:16]
    except Exception:
        return "unavailable"


class Provenance:
    """Tracks one pass's inputs, outputs, before/after scores, and timing."""

    def __init__(self, pass_id: str, pass_name: str, model: str = "", config: dict[str, Any] | None = None) -> None:
        self.pass_id = pass_id
        self.pass_name = pass_name
        self.model = model
        self.config = config or {}
        self.started_at = datetime.now(timezone.utc).isoformat()
        self.inputs: list[dict[str, str]] = []
        self.outputs: list[dict[str, Any]] = []
        self._before_scores: dict[str, float] = {}

    def record_input(self, path: str | Path) -> None:
        """Record a file input with its SHA256 hash."""
        p = Path(path)
        if not p.is_absolute():
            p = REPO_ROOT / p
        self.inputs.append({
            "path": str(path),
            "sha256": _sha256(p) if p.exists() else "missing",
        })

    def record_before_score(self, key: str, score: float) -> None:
        """Record grounding score BEFORE this pass (for regression detection)."""
        self._before_scores[key] = score

    def record_output(self, artifact: str, rows_written: int = 0, path: str = "") -> None:
        self.outputs.append({
            "artifact": artifact,
            "rows_written": rows_written,
            "path": path,
        })

    def commit(self, stats: dict[str, Any] | None = None) -> None:
        """Flush this provenance record to the JSONL log and LanceDB."""
        entry = {
            "pass_id": self.pass_id,
            "pass_name": self.pass_name,
            "model": self.model,
            "config": self.config,
            "started_at": self.started_at,
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "inputs": self.inputs,
            "outputs": self.outputs,
            "stats": stats or {},
        }
        # Always write to JSONL log (no external dependency).
        PROV_LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(PROV_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

        # Also write to LanceDB if available.
        _try_write_lancedb(entry)

        print(
            f"[provenance] {self.pass_id}/{self.pass_name} committed: "
            f"{len(self.inputs)} inputs, {len(self.outputs)} outputs",
            file=sys.stderr,
        )


def _try_write_lancedb(entry: dict[str, Any]) -> None:
    try:
        import lancedb  # noqa: PLC0415
        import pyarrow as pa  # noqa: PLC0415

        db = lancedb.connect(str(LANCEDB_DIR))
        row = {
            "pass_id": entry["pass_id"],
            "pass_name": entry["pass_name"],
            "model": entry["model"],
            "started_at": entry["started_at"],
            "completed_at": entry["completed_at"],
            "inputs_json": json.dumps(entry["inputs"]),
            "outputs_json": json.dumps(entry["outputs"]),
            "stats_json": json.dumps(entry["stats"]),
        }
        schema = pa.schema([
            ("pass_id", pa.string()),
            ("pass_name", pa.string()),
            ("model", pa.string()),
            ("started_at", pa.string()),
            ("completed_at", pa.string()),
            ("inputs_json", pa.string()),
            ("outputs_json", pa.string()),
            ("stats_json", pa.string()),
        ])
        tbl_data = pa.table(
            {k: [v] for k, v in row.items()},
            schema=schema,
        )
        table_names = db.list_tables()
        tables_list = table_names.tables if hasattr(table_names, "tables") else list(table_names)
        if "provenance" in tables_list:
            db.open_table("provenance").add(tbl_data)
        else:
            db.create_table("provenance", data=tbl_data)
    except Exception:
        pass  # LanceDB not yet initialised — JSONL log is always the fallback


def init_provenance() -> None:
    """Create the LanceDB provenance table if it doesn't exist."""
    try:
        import lancedb  # noqa: PLC0415
        import pyarrow as pa  # noqa: PLC0415

        LANCEDB_DIR.mkdir(parents=True, exist_ok=True)
        db = lancedb.connect(str(LANCEDB_DIR))
        all_tables = db.list_tables()
        all_list = all_tables.tables if hasattr(all_tables, "tables") else list(all_tables)
        if "provenance" not in all_list:
            schema = pa.schema([
                ("pass_id", pa.string()),
                ("pass_name", pa.string()),
                ("model", pa.string()),
                ("started_at", pa.string()),
                ("completed_at", pa.string()),
                ("inputs_json", pa.string()),
                ("outputs_json", pa.string()),
                ("stats_json", pa.string()),
            ])
            empty = pa.table(
                {f.name: pa.array([], type=f.type) for f in schema},
                schema=schema,
            )
            db.create_table("provenance", data=empty)
            print("[provenance] provenance table created in LanceDB", file=sys.stderr)
        else:
            print("[provenance] provenance table already exists", file=sys.stderr)
    except ImportError:
        print("[provenance] lancedb not installed — provenance will use JSONL only", file=sys.stderr)


def show_history(n: int = 20) -> None:
    if not PROV_LOG.exists():
        print("No provenance log yet.")
        return
    lines = PROV_LOG.read_text().splitlines()
    recent = lines[-n:]
    print(f"Last {len(recent)} provenance entries:\n")
    for line in recent:
        entry = json.loads(line)
        print(f"  [{entry['completed_at'][:19]}] {entry['pass_id']}/{entry['pass_name']}")
        for out in entry.get("outputs", []):
            print(f"    ↳ {out['artifact']} (rows={out.get('rows_written', '?')})")


def main() -> None:
    ap = argparse.ArgumentParser(description="TRACER-KB provenance tracker.")
    ap.add_argument("--init", action="store_true", help="Initialise provenance table")
    ap.add_argument("--history", action="store_true", help="Show recent entries")
    ap.add_argument("--n", type=int, default=20, help="Number of entries to show")
    args = ap.parse_args()
    if args.init:
        init_provenance()
    elif args.history:
        show_history(args.n)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
