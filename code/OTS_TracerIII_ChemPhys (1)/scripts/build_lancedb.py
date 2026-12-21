#!/usr/bin/env python3
"""
build_lancedb.py — orchestrator for the TRACER-KB LanceDB store.

The Rust binary `build_lancedb` (see rust/src/bin/build_lancedb.rs) parses
rag_index.json + finance_graph_ir.json, calls the embedding API, and writes
Arrow IPC files to `lancedb/build_cache/`. This script imports those IPC
files into LanceDB, then runs the async RAPTOR and propositions passes (still
Python) and prints a status report.

We do not depend on the Rust lancedb crate directly: its transitive `lance`
dependency does not compile on rustc 1.94 due to a type-layout recursion
limit in lance::index that can only be fixed inside the lance crate.

Override the Rust binary path with TRACER_BUILD_LANCEDB_BIN if you have a
pre-built release binary; otherwise this script falls back to
`cargo run --release --bin build_lancedb`.
"""
from __future__ import annotations

import argparse
import asyncio
import os
import shutil
import subprocess
import sys
from pathlib import Path

import lancedb
import pyarrow as pa
import pyarrow.ipc as pa_ipc
from python.tracer_kb.retrieval.raptor import Raptor
from python.tracer_kb.retrieval.propositions import PropositionExtractor

REPO_ROOT = Path(__file__).resolve().parent.parent
LANCEDB_DIR = REPO_ROOT / "lancedb"
BUILD_CACHE_DIR = LANCEDB_DIR / "build_cache"

IPC_TABLES: list[tuple[str, str]] = [
    ("chunks", "chunks.arrow"),
    ("functions", "functions.arrow"),
]


def _rust_build_command(args: argparse.Namespace) -> list[str]:
    override = os.environ.get("TRACER_BUILD_LANCEDB_BIN", "").strip()
    if override:
        cmd = [override]
    else:
        if shutil.which("cargo") is None:
            raise RuntimeError(
                "cargo not found on PATH and TRACER_BUILD_LANCEDB_BIN is not set — "
                "install Rust toolchain or provide a pre-built binary path."
            )
        cmd = ["cargo", "run", "--release", "--bin", "build_lancedb", "--"]
    if args.rebuild:
        cmd.append("--rebuild")
    if args.skip_embed:
        cmd.append("--skip-embed")
    return cmd


def _run_rust_build(args: argparse.Namespace) -> None:
    cmd = _rust_build_command(args)
    print(f"--- Running Rust build_lancedb: {' '.join(cmd)} ---", file=sys.stderr)
    result = subprocess.run(cmd, cwd=REPO_ROOT)
    if result.returncode != 0:
        raise SystemExit(
            f"rust build_lancedb failed with exit code {result.returncode}"
        )


def _import_ipc_tables(db: "lancedb.DBConnection") -> None:
    for table_name, file_name in IPC_TABLES:
        path = BUILD_CACHE_DIR / file_name
        if not path.exists():
            print(f"  [import] {path} not found, skipping {table_name}", file=sys.stderr)
            continue
        with pa_ipc.open_file(path) as reader:
            table: pa.Table = reader.read_all()
        try:
            db.drop_table(table_name)
        except Exception:
            pass
        db.create_table(table_name, data=table)
        print(f"  [import] {table_name} ← {path.name} ({table.num_rows} rows)")


async def main() -> None:
    ap = argparse.ArgumentParser(description="Build LanceDB store.")
    ap.add_argument("--rebuild", action="store_true")
    ap.add_argument("--skip-embed", action="store_true")
    args = ap.parse_args()

    LANCEDB_DIR.mkdir(parents=True, exist_ok=True)
    BUILD_CACHE_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Rust binary produces Arrow IPC files + BM25 corpus cache.
    _run_rust_build(args)

    # 2. Import IPC files into LanceDB.
    db = lancedb.connect(str(LANCEDB_DIR))
    print("\n--- Importing Arrow IPC into LanceDB ---")
    _import_ipc_tables(db)

    # 3. RAPTOR (Python, async).
    raptor = Raptor()
    await raptor.build_raptor_index(rebuild=args.rebuild)

    # 4. Propositions (Python, async).
    props = PropositionExtractor()
    await props.build_propositions_table(rebuild=args.rebuild)

    # 5. Status report.
    print("\n--- Status Report ---")
    for t in sorted(db.list_tables()):
        n = db.open_table(t).count_rows()
        print(f"  {t:<20} {n:>6} rows")


if __name__ == "__main__":
    asyncio.run(main())
