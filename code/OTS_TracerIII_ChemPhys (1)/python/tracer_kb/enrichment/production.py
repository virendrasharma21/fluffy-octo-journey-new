"""Production-mode adapter for pass 0.

Bridges the pass-0 orchestrator to the real LanceDB data:

  - Reads the DKG from data/graph/dkg_enriched.json
  - Builds DKG node embeddings via EmbedClient + dkg_embedding_cache
  - Loads source_extracts rows from LanceDB, projects them into
    SyntheticExtract-compatible objects with real qwen3 embeddings
  - Runs pass0.run_pass0() with production thresholds
  - Writes:
      * staging DKG (atomic rename via staging.write_staging)
      * citations rows for every tier-A write (existing `citations` table)
      * provenance row for the pass (existing `provenance` table)
      * candidate rows to the new `dkg_node_candidates` table

This module is the glue layer; the heavy lifting lives in pass0.py,
dkg_embedding_cache.py, candidates.py, and embed_client.py.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import lancedb
import pyarrow as pa

from tracer_kb.enrichment.candidates import (
    CANDIDATES_TABLE,
    Candidate,
    candidate_from_pass0_dict,
    candidates_schema,
    open_candidates_table,
    write_candidates,
)
from tracer_kb.enrichment.dkg_embedding_cache import (
    build_dkg_node_rows_with_real_embeddings,
)
from tracer_kb.enrichment.embed_client import EmbedClient, FUNC_PREFIX
from tracer_kb.enrichment.pass0 import (
    EMBED_DIM,
    Pass0Config,
    Pass0Result,
    SyntheticExtract,
    build_extract_rows,
    run_pass0,
)
from tracer_kb.enrichment.rust_bridge import (
    DkgNodeRow,
    ExtractRow,
    MatchRow,
    bulk_match as bulk_match_rust,
)
from tracer_kb.enrichment.similarity_faiss import bulk_match as bulk_match_faiss
from tracer_kb.pipeline.staging import write_staging


def _iso_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


# ---------------------------------------------------------------------------
# Load source_extracts from LanceDB
# ---------------------------------------------------------------------------


def load_source_extracts_from_lancedb(
    db: lancedb.DBConnection,
    *,
    type_filter: str | None = "definition",
    limit: int | None = None,
    verbose: bool = False,
) -> tuple[list[SyntheticExtract], list[ExtractRow]]:
    """Read source_extracts rows from LanceDB and project them into the
    pass-0 expected shape.

    Returns (synthetic_records, extract_rows) where:
      - synthetic_records: SyntheticExtract objects (used for tier-A writeback
        since pass0 keys on extract_id/text/citation)
      - extract_rows: ExtractRow objects with the real qwen3 embedding
    """
    table = db.open_table("source_extracts")
    df = table.to_pandas()
    if type_filter:
        df = df[df["type"] == type_filter]
    if limit is not None:
        df = df.head(limit)

    if verbose:
        print(
            f"[production] loaded {len(df)} source_extracts "
            f"(type_filter={type_filter!r}, limit={limit})",
            flush=True,
        )

    syn_records: list[SyntheticExtract] = []
    ext_rows: list[ExtractRow] = []

    for _, row in df.iterrows():
        extract_id = str(row["extract_id"])
        name = str(row["name"]) if row["name"] is not None else ""
        text = str(row.get("text_for_embedding", "") or "")
        source = str(row.get("source", "") or "")
        page = row.get("page")
        section = str(row.get("textbook_section", "") or "")

        # Build a Citation dict from what's in the table.
        citation = {
            "author": "",
            "title": source or "unknown source",
            "year": None,
            "publisher_or_journal": None,
            "page": str(page) if page is not None else None,
            "section": section or None,
            "passage_id": extract_id,
            "isbn_or_doi": None,
            "retrieval_status": "verified",
        }

        # content_json may hold a more structured definition; fall back to text_for_embedding.
        content_json = row.get("content_json")
        content_text = text
        if isinstance(content_json, str) and content_json.strip().startswith("{"):
            try:
                parsed = json.loads(content_json)
                if isinstance(parsed, dict):
                    content_text = parsed.get("definition") or text
            except Exception:
                pass

        syn = SyntheticExtract(
            extract_id=extract_id,
            type_=str(row.get("type", "definition")),
            name=name,
            text=content_text,
            citation=citation,
            parent_equation_domain=None,  # unknown; disambiguation is permissive when null
        )
        syn_records.append(syn)

        # Embedding: LanceDB gives us an ndarray; convert to a plain list of floats.
        raw_emb = row["embedding"]
        emb_list = [float(x) for x in list(raw_emb)]
        if len(emb_list) != EMBED_DIM:
            raise ValueError(
                f"source_extracts embedding has length {len(emb_list)}, expected {EMBED_DIM}"
            )
        ext_rows.append(
            ExtractRow(
                extract_id=extract_id,
                name=name,
                type_=str(row.get("type", "definition")),
                embedding=emb_list,
            )
        )

    return syn_records, ext_rows


# ---------------------------------------------------------------------------
# Writeback to citations + provenance tables
# ---------------------------------------------------------------------------


def _citations_schema() -> pa.Schema:
    """Minimum schema for appending to the existing `citations` table.

    We add columns matching what the existing schema has. LanceDB will
    auto-coerce if we miss a column.
    """
    return pa.schema(
        [
            pa.field("func_name", pa.string(), nullable=True),
            pa.field("param_name", pa.string(), nullable=True),
            pa.field("field", pa.string(), nullable=True),
            pa.field("source", pa.string(), nullable=True),
            pa.field("pages_json", pa.string(), nullable=True),
            pa.field("quote", pa.string(), nullable=True),
            pa.field("similarity", pa.float32(), nullable=True),
            pa.field("chunk_id", pa.string(), nullable=True),
            pa.field("created_by_pass", pa.string(), nullable=True),
            pa.field("created_at", pa.string(), nullable=True),
        ]
    )


def write_citations_from_tier_a_log(
    db: lancedb.DBConnection,
    tier_a_log: list[dict[str, Any]],
    extract_index: dict[str, SyntheticExtract],
    *,
    pass_name: str = "pass_0",
    verbose: bool = False,
) -> int:
    """Append one row to the `citations` table per tier-A write."""
    if not tier_a_log:
        return 0
    try:
        table = db.open_table("citations")
    except Exception as exc:
        if verbose:
            print(f"[production] citations table not found ({exc}); skipping writeback")
        return 0

    now = _iso_now()
    rows: list[dict[str, Any]] = []
    for entry in tier_a_log:
        extract_id = entry.get("extract_id", "")
        extract = extract_index.get(extract_id)
        if not extract:
            continue
        cit = extract.citation or {}
        rows.append(
            {
                "func_name": entry.get("node_id", ""),
                "param_name": entry.get("field", ""),
                "field": entry.get("field", ""),
                "source": cit.get("title", "") or "",
                "pages_json": json.dumps([cit.get("page")]) if cit.get("page") else "[]",
                "quote": (extract.text or "")[:1000],
                "similarity": float(entry.get("cosine", 0.0)),
                "chunk_id": extract_id,
                "created_by_pass": pass_name,
                "created_at": now,
            }
        )
    if not rows:
        return 0

    try:
        pa_table = pa.Table.from_pylist(rows)
        table.add(pa_table)
        return len(rows)
    except Exception as exc:
        if verbose:
            print(f"[production] citations.add failed: {exc}")
        return 0


def write_provenance_row(
    db: lancedb.DBConnection,
    *,
    pass_name: str,
    model: str,
    started_at: str,
    completed_at: str,
    stats: dict[str, Any],
    verbose: bool = False,
) -> bool:
    """Append a provenance row for this pass. Uses the existing table schema;
    missing columns are left out and handled by LanceDB."""
    try:
        table = db.open_table("provenance")
    except Exception as exc:
        if verbose:
            print(f"[production] provenance table not found ({exc}); skipping")
        return False

    row = {
        "pass_id": f"{pass_name}_{started_at}",
        "pass_name": pass_name,
        "model": model,
        "started_at": started_at,
        "completed_at": completed_at,
        "inputs_json": json.dumps({}),
        "outputs_json": json.dumps(stats),
        "stats_json": json.dumps(stats),
    }
    try:
        table.add(pa.Table.from_pylist([row]))
        return True
    except Exception as exc:
        if verbose:
            print(f"[production] provenance.add failed: {exc}")
        return False


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------


@dataclass
class Pass0ProductionResult:
    pass0_result: Pass0Result
    dkg_node_count: int
    extract_count: int
    citations_written: int
    provenance_written: bool
    candidates_written: int
    embed_stats: dict[str, Any]
    staging_path: Path


async def run_pass0_production(
    dkg_path: Path,
    db_path: Path,
    *,
    staging_output: Path | None = None,
    candidates_out: Path | None = None,
    extract_type_filter: str | None = "definition",
    extract_limit: int | None = None,
    backend: str = "faiss",
    verbose: bool = False,
) -> Pass0ProductionResult:
    """Run pass 0 against real data.

    Args:
        dkg_path: path to data/graph/dkg_enriched.json
        db_path: path to the LanceDB root directory
        staging_output: where to write the staging DKG (defaults to
            data/graph/dkg_enriched.staging.json)
        candidates_out: optional JSON dump path for the candidates list
            (LanceDB writeback always happens regardless)
        extract_type_filter: filter source_extracts by type. Default
            "definition" — pass 0 only writes to definitions[] anyway.
        extract_limit: optional cap on the number of extracts loaded (for
            smoke tests; None = all rows)
        backend: "faiss" or "rust" — picks the bulk_match backend
    """
    started_at = _iso_now()

    if verbose:
        print(f"[production] reading DKG from {dkg_path}", flush=True)
    with open(dkg_path) as f:
        dkg = json.load(f)
    if verbose:
        print(
            f"[production] {len(dkg.get('variables', []))} variables + "
            f"{len(dkg.get('equations', []))} equations loaded",
            flush=True,
        )

    db = lancedb.connect(str(db_path))

    # Build DKG node rows with real embeddings (lazy cache).
    client = EmbedClient()
    dkg_rows = await build_dkg_node_rows_with_real_embeddings(
        dkg, db, client, verbose=verbose
    )
    if verbose:
        print(
            f"[production] prepared {len(dkg_rows)} DKG node rows with real embeddings",
            flush=True,
        )

    # Load source_extracts.
    syn_records, ext_rows = load_source_extracts_from_lancedb(
        db,
        type_filter=extract_type_filter,
        limit=extract_limit,
        verbose=verbose,
    )
    if not syn_records:
        raise RuntimeError("no source_extracts rows loaded; cannot run pass 0")

    extract_index = {e.extract_id: e for e in syn_records}

    # Reuse run_pass0's matching + disambiguation + writeback + candidates
    # pipeline with an embed_fn that returns our precomputed real embeddings.
    # run_pass0 re-builds DkgNodeRow and ExtractRow objects internally via
    # build_dkg_node_rows + build_extract_rows, so we expose the cached
    # embeddings via a key-lookup function keyed on the string patterns
    # those builders construct.
    cfg = Pass0Config(backend=backend)

    emb_by_node = {r.node_id: r.embedding for r in dkg_rows}
    emb_by_extract = {r.extract_id: r.embedding for r in ext_rows}

    def _preembedded(key: str, dim: int = EMBED_DIM) -> list[float]:
        # build_dkg_node_rows constructs keys like "var|<node_id>|..." and
        # "eq|<node_id>|...". build_extract_rows constructs "extract|<id>|...".
        parts = key.split("|", 2)
        kind = parts[0] if parts else ""
        entity_id = parts[1] if len(parts) > 1 else ""
        if kind in ("var", "eq"):
            v = emb_by_node.get(entity_id)
            if v is not None:
                return v
        elif kind == "extract":
            v = emb_by_extract.get(entity_id)
            if v is not None:
                return v
        return [0.0] * dim

    result = run_pass0(
        dkg,
        syn_records,
        config=cfg,
        embed_fn=_preembedded,
        verbose=verbose,
    )

    # Writebacks.
    staging_path = staging_output or (
        Path("data/graph/dkg_enriched.staging.json")
    )
    staging_path.parent.mkdir(parents=True, exist_ok=True)
    write_staging(result.updated_dkg, staging_path)
    if verbose:
        print(f"[production] wrote staging DKG to {staging_path}", flush=True)

    citations_written = write_citations_from_tier_a_log(
        db,
        result.tier_a_log,
        extract_index,
        pass_name="pass_0",
        verbose=verbose,
    )

    completed_at = _iso_now()
    provenance_written = write_provenance_row(
        db,
        pass_name="pass_0",
        model="qwen/qwen3-embedding-8b",
        started_at=started_at,
        completed_at=completed_at,
        stats=result.stats.to_dict(),
        verbose=verbose,
    )

    # Candidates.
    candidates_table = open_candidates_table(db)
    candidate_objects: list[Candidate] = []
    for cand_dict in result.candidates:
        extract_id = cand_dict.get("source_ref")
        emb = emb_by_extract.get(extract_id)
        candidate_objects.append(
            candidate_from_pass0_dict(cand_dict, embedding=emb)
        )
    candidates_written = write_candidates(candidates_table, candidate_objects)
    if verbose:
        print(
            f"[production] wrote {candidates_written} candidates to {CANDIDATES_TABLE}",
            flush=True,
        )

    if candidates_out is not None:
        candidates_out.parent.mkdir(parents=True, exist_ok=True)
        with open(candidates_out, "w") as f:
            json.dump(
                {
                    "stats": result.stats.to_dict(),
                    "candidates": result.candidates,
                    "tier_a_log": result.tier_a_log,
                },
                f,
                indent=2,
                default=str,
            )

    return Pass0ProductionResult(
        pass0_result=result,
        dkg_node_count=len(dkg_rows),
        extract_count=len(syn_records),
        citations_written=citations_written,
        provenance_written=provenance_written,
        candidates_written=candidates_written,
        embed_stats=client.stats.to_dict(),
        staging_path=staging_path,
    )
