"""Thin bridge between Python and the Rust `dkg_match_extracts` binary.

The binary reads two Arrow IPC files (DKG nodes and source extracts) and
writes a third (matches). Python prepares the inputs via pyarrow, shells
out to the release binary, and reads the output back into a pyarrow table.

We keep this as a subprocess boundary rather than embedding Rust via PyO3
because (a) it matches the pattern already used by `build_lancedb`, (b) the
pass-0 runner is invoked once per enrichment session so subprocess overhead
is irrelevant, and (c) the Rust side stays easy to debug as a standalone CLI.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

import pyarrow as pa
import pyarrow.ipc as pa_ipc

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
DEFAULT_RELEASE_BIN = REPO_ROOT / "target" / "release" / "dkg_match_extracts"


@dataclass(frozen=True)
class DkgNodeRow:
    node_id: str
    canonical_name: str
    parent_equation_domain: str | None
    embedding: Sequence[float]


@dataclass(frozen=True)
class ExtractRow:
    extract_id: str
    name: str
    type_: str
    embedding: Sequence[float]


@dataclass(frozen=True)
class MatchRow:
    node_id: str
    extract_id: str
    extract_type: str
    extract_name: str
    cosine: float
    name_score: float
    combined: float


def _ensure_binary(override: str | None = None) -> Path:
    if override:
        p = Path(override).expanduser().resolve()
        if not p.exists():
            raise FileNotFoundError(f"dkg_match_extracts binary not found at {p}")
        return p
    env = os.environ.get("TRACER_DKG_MATCH_EXTRACTS_BIN", "").strip()
    if env:
        return Path(env).expanduser().resolve()
    if DEFAULT_RELEASE_BIN.exists():
        return DEFAULT_RELEASE_BIN
    # Fall back to cargo run for dev.
    if shutil.which("cargo") is None:
        raise RuntimeError(
            "dkg_match_extracts binary not built and cargo not on PATH — "
            "run `cargo build --release --bin dkg_match_extracts` first, "
            "or set TRACER_DKG_MATCH_EXTRACTS_BIN to a prebuilt path."
        )
    return Path("cargo")


def _embeddings_to_fixed_size_list(
    embeddings: Iterable[Sequence[float]], dim: int
) -> pa.Array:
    values: list[float] = []
    for emb in embeddings:
        row = list(emb)
        if len(row) != dim:
            raise ValueError(f"embedding row has length {len(row)}, expected {dim}")
        values.extend(float(x) for x in row)
    flat = pa.array(values, type=pa.float32())
    return pa.FixedSizeListArray.from_arrays(flat, dim)


def write_dkg_nodes_ipc(path: Path, rows: Sequence[DkgNodeRow], dim: int) -> None:
    if not rows:
        raise ValueError("write_dkg_nodes_ipc: rows is empty")
    schema = pa.schema(
        [
            pa.field("node_id", pa.string(), nullable=False),
            pa.field("canonical_name", pa.string(), nullable=False),
            pa.field("parent_equation_domain", pa.string(), nullable=True),
            pa.field("embedding", pa.list_(pa.float32(), dim), nullable=False),
        ]
    )
    table = pa.table(
        {
            "node_id": [r.node_id for r in rows],
            "canonical_name": [r.canonical_name for r in rows],
            "parent_equation_domain": [r.parent_equation_domain for r in rows],
            "embedding": _embeddings_to_fixed_size_list(
                (r.embedding for r in rows), dim
            ),
        },
        schema=schema,
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    with pa_ipc.new_file(path, schema) as w:
        w.write_table(table)


def write_extracts_ipc(path: Path, rows: Sequence[ExtractRow], dim: int) -> None:
    if not rows:
        raise ValueError("write_extracts_ipc: rows is empty")
    schema = pa.schema(
        [
            pa.field("extract_id", pa.string(), nullable=False),
            pa.field("name", pa.string(), nullable=False),
            pa.field("type", pa.string(), nullable=True),
            pa.field("embedding", pa.list_(pa.float32(), dim), nullable=False),
        ]
    )
    table = pa.table(
        {
            "extract_id": [r.extract_id for r in rows],
            "name": [r.name for r in rows],
            "type": [r.type_ for r in rows],
            "embedding": _embeddings_to_fixed_size_list(
                (r.embedding for r in rows), dim
            ),
        },
        schema=schema,
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    with pa_ipc.new_file(path, schema) as w:
        w.write_table(table)


def read_matches_ipc(path: Path) -> list[MatchRow]:
    with pa_ipc.open_file(path) as reader:
        table = reader.read_all()
    out: list[MatchRow] = []
    node_ids = table.column("node_id").to_pylist()
    extract_ids = table.column("extract_id").to_pylist()
    extract_types = table.column("extract_type").to_pylist()
    extract_names = table.column("extract_name").to_pylist()
    cosines = table.column("cosine").to_pylist()
    name_scores = table.column("name_score").to_pylist()
    combined = table.column("combined").to_pylist()
    for i in range(len(node_ids)):
        out.append(
            MatchRow(
                node_id=node_ids[i],
                extract_id=extract_ids[i],
                extract_type=extract_types[i] or "",
                extract_name=extract_names[i] or "",
                cosine=float(cosines[i]),
                name_score=float(name_scores[i]),
                combined=float(combined[i]),
            )
        )
    return out


def run_matcher(
    dkg_nodes_ipc: Path,
    extracts_ipc: Path,
    output_ipc: Path,
    *,
    min_cosine: float = 0.75,
    min_name_score: float = 0.8,
    cosine_weight: float = 0.6,
    top_k_per_query: int = 5,
    verbose: bool = False,
    binary_override: str | None = None,
) -> subprocess.CompletedProcess[str]:
    binary = _ensure_binary(binary_override)
    if binary.name == "cargo":
        cmd = [
            "cargo",
            "run",
            "--release",
            "--quiet",
            "--bin",
            "dkg_match_extracts",
            "--",
        ]
    else:
        cmd = [str(binary)]

    # Use `--flag=value` form for numeric args so clap doesn't mistake a
    # negative value (e.g. min-cosine=-1.0 in fixture mode) for a new flag.
    cmd.extend(
        [
            "--dkg-nodes",
            str(dkg_nodes_ipc),
            "--extracts",
            str(extracts_ipc),
            "--output",
            str(output_ipc),
            f"--min-cosine={min_cosine}",
            f"--min-name-score={min_name_score}",
            f"--cosine-weight={cosine_weight}",
            f"--top-k-per-query={top_k_per_query}",
        ]
    )
    if verbose:
        cmd.append("--verbose")

    if verbose:
        print(f"[rust_bridge] {' '.join(cmd)}", file=sys.stderr)

    result = subprocess.run(
        cmd,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"dkg_match_extracts failed (exit {result.returncode}):\n"
            f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
    return result


def bulk_match(
    dkg_rows: Sequence[DkgNodeRow],
    extract_rows: Sequence[ExtractRow],
    *,
    dim: int,
    min_cosine: float = 0.75,
    min_name_score: float = 0.8,
    cosine_weight: float = 0.6,
    top_k_per_query: int = 5,
    work_dir: Path | None = None,
    verbose: bool = False,
) -> list[MatchRow]:
    """High-level convenience wrapper: write IPCs, run matcher, read output."""
    if not dkg_rows or not extract_rows:
        return []
    work = work_dir or (REPO_ROOT / "tmp" / "dkg_match_work")
    work.mkdir(parents=True, exist_ok=True)
    dkg_path = work / "dkg_nodes.arrow"
    ext_path = work / "extracts.arrow"
    out_path = work / "matches.arrow"

    write_dkg_nodes_ipc(dkg_path, dkg_rows, dim)
    write_extracts_ipc(ext_path, extract_rows, dim)
    run_matcher(
        dkg_path,
        ext_path,
        out_path,
        min_cosine=min_cosine,
        min_name_score=min_name_score,
        cosine_weight=cosine_weight,
        top_k_per_query=top_k_per_query,
        verbose=verbose,
    )
    return read_matches_ipc(out_path)
