"""Candidate extraction pipeline — storage schema and writer.

Candidates are DKG nodes that the enrichment loop discovered and believes
might belong in the graph, but that haven't been reviewed yet. Three
sources:

  A — source_extracts that tier-A pass-0 matched to no existing DKG node
  B — dangling references from written fields (e.g., is_not[].related_variable
      pointing to a node_id that doesn't exist yet)
  C — LLM-proposed entities during enrichment (passes 2-7 mention a concept
      that the LLM couldn't resolve to an existing DKG node)

Storage lives in the `dkg_node_candidates` LanceDB table. The schema is
defined here explicitly — no lazy inference — and the writer creates the
table on first call if it doesn't exist.

Auto-promotion rules per dkg-pipeline.md §5e are "very limited" by
explicit decision of the human reviewer:
  - Source A: auto-promote only when cosine > 0.92 AND fuzzy name > 0.95
    AND the extract matches an exact alias of an existing node (or matches
    zero similar existing nodes at all). Expected ~5-10% auto-promote rate.
  - Sources B and C: never auto-promote.

Everything else lands in the review queue with review_status="pending" and
gets triaged via the viewer's Candidates panel.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterable, Sequence

import lancedb
import pyarrow as pa

from tracer_kb.enrichment.embed_client import EMBED_DIM

CANDIDATES_TABLE = "dkg_node_candidates"


def _iso_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


@dataclass
class Candidate:
    """Structured candidate row. Mirrors the LanceDB schema below."""

    candidate_id: str
    source: str  # "extract" | "dangling" | "llm_proposed"
    source_ref: str  # extract_id, or JSON-encoded list of referencing node_ids
    proposed_node_type: str  # "var" | "eq" | "mod" | "conv" | ...
    proposed_canonical_name: str
    proposed_aliases: list[str] = field(default_factory=list)
    proposed_symbol: str | None = None
    proposed_definition: str = ""
    proposed_citation: dict[str, Any] | None = None
    confidence: float = 0.0
    embedding: list[float] | None = None
    top_similar_existing: list[dict[str, Any]] = field(default_factory=list)
    dedup_verdict: str = "new"  # "new" | "merge:<node_id>" | "confusable:<node_id>" | "uncertain"
    reference_count: int = 1
    first_discovered_at: str = field(default_factory=_iso_now)
    last_referenced_at: str = field(default_factory=_iso_now)
    discovered_by_pass: str = "pass_0"
    review_status: str = "pending"  # "pending" | "approved" | "rejected" | "merged"
    approved_node_id: str | None = None
    reviewer: str | None = None
    reviewed_at: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "candidate_id": self.candidate_id,
            "source": self.source,
            "source_ref": self.source_ref,
            "proposed_node_type": self.proposed_node_type,
            "proposed_canonical_name": self.proposed_canonical_name,
            "proposed_aliases_json": json.dumps(self.proposed_aliases),
            "proposed_symbol": self.proposed_symbol,
            "proposed_definition": self.proposed_definition,
            "proposed_citation_json": json.dumps(self.proposed_citation or {}),
            "confidence": float(self.confidence),
            "embedding": self.embedding or [0.0] * EMBED_DIM,
            "top_similar_existing_json": json.dumps(self.top_similar_existing),
            "dedup_verdict": self.dedup_verdict,
            "reference_count": int(self.reference_count),
            "first_discovered_at": self.first_discovered_at,
            "last_referenced_at": self.last_referenced_at,
            "discovered_by_pass": self.discovered_by_pass,
            "review_status": self.review_status,
            "approved_node_id": self.approved_node_id,
            "reviewer": self.reviewer,
            "reviewed_at": self.reviewed_at,
        }


def candidates_schema() -> pa.Schema:
    """Canonical dkg_node_candidates schema. Change this and the viewer's
    Candidates panel has to change too."""
    return pa.schema(
        [
            pa.field("candidate_id", pa.string(), nullable=False),
            pa.field("source", pa.string(), nullable=False),
            pa.field("source_ref", pa.string(), nullable=False),
            pa.field("proposed_node_type", pa.string(), nullable=False),
            pa.field("proposed_canonical_name", pa.string(), nullable=False),
            pa.field("proposed_aliases_json", pa.string(), nullable=True),
            pa.field("proposed_symbol", pa.string(), nullable=True),
            pa.field("proposed_definition", pa.string(), nullable=True),
            pa.field("proposed_citation_json", pa.string(), nullable=True),
            pa.field("confidence", pa.float32(), nullable=False),
            pa.field(
                "embedding", pa.list_(pa.float32(), EMBED_DIM), nullable=False
            ),
            pa.field("top_similar_existing_json", pa.string(), nullable=True),
            pa.field("dedup_verdict", pa.string(), nullable=False),
            pa.field("reference_count", pa.int32(), nullable=False),
            pa.field("first_discovered_at", pa.string(), nullable=False),
            pa.field("last_referenced_at", pa.string(), nullable=False),
            pa.field("discovered_by_pass", pa.string(), nullable=False),
            pa.field("review_status", pa.string(), nullable=False),
            pa.field("approved_node_id", pa.string(), nullable=True),
            pa.field("reviewer", pa.string(), nullable=True),
            pa.field("reviewed_at", pa.string(), nullable=True),
        ]
    )


def open_candidates_table(db: lancedb.DBConnection) -> lancedb.table.Table:
    """Open the candidates table, creating it empty if it doesn't exist."""
    try:
        return db.open_table(CANDIDATES_TABLE)
    except Exception:
        schema = candidates_schema()
        empty = pa.Table.from_pylist([], schema=schema)
        return db.create_table(CANDIDATES_TABLE, data=empty, schema=schema)


def _embeddings_to_fixed_size_list(
    vectors: Iterable[Sequence[float]],
) -> pa.Array:
    values: list[float] = []
    for vec in vectors:
        row = list(vec)
        if len(row) != EMBED_DIM:
            raise ValueError(
                f"candidate embedding has length {len(row)}, expected {EMBED_DIM}"
            )
        values.extend(float(x) for x in row)
    flat = pa.array(values, type=pa.float32())
    return pa.FixedSizeListArray.from_arrays(flat, EMBED_DIM)


def write_candidates(
    table: lancedb.table.Table,
    candidates: Sequence[Candidate],
) -> int:
    """Append candidates to the LanceDB table. Returns the number written.

    Dedup by candidate_id within the incoming batch (idempotent re-runs are
    common). Candidates already in the table keyed on candidate_id are NOT
    updated here — use a separate update path for review workflow edits.
    """
    if not candidates:
        return 0

    # Dedup within the batch.
    seen: set[str] = set()
    unique: list[Candidate] = []
    for c in candidates:
        if c.candidate_id in seen:
            continue
        seen.add(c.candidate_id)
        unique.append(c)

    # Check what's already in the table to avoid dupes across runs.
    try:
        existing = set(table.to_pandas()["candidate_id"].tolist())
    except Exception:
        existing = set()

    to_write = [c for c in unique if c.candidate_id not in existing]
    if not to_write:
        return 0

    schema = candidates_schema()
    dicts = [c.to_dict() for c in to_write]
    # Build columns explicitly so the FixedSizeList has the right dim.
    cols = {k: [d[k] for d in dicts] for k in dicts[0] if k != "embedding"}
    cols["embedding"] = _embeddings_to_fixed_size_list(
        d["embedding"] for d in dicts
    )

    pa_table = pa.table(cols, schema=schema)
    table.add(pa_table)
    return len(to_write)


def candidate_from_pass0_dict(d: dict[str, Any], *, embedding: list[float] | None = None) -> Candidate:
    """Adapt the pass0.py candidate dict shape into a Candidate object.

    pass0.py emits candidates as plain dicts (see
    `python/tracer_kb/enrichment/pass0.py::_candidate_from_extract`). This
    function bridges that format to the LanceDB-bound Candidate dataclass.
    """
    citation = d.get("proposed_citation")
    if not isinstance(citation, dict):
        citation = {}
    return Candidate(
        candidate_id=d["candidate_id"],
        source=d.get("source", "extract"),
        source_ref=str(d.get("source_ref", "")),
        proposed_node_type=d.get("proposed_node_type", "var"),
        proposed_canonical_name=d.get("proposed_canonical_name", ""),
        proposed_aliases=list(d.get("proposed_aliases") or []),
        proposed_symbol=d.get("proposed_symbol"),
        proposed_definition=d.get("proposed_definition") or "",
        proposed_citation=citation,
        confidence=float(d.get("confidence", 0.0)),
        embedding=embedding or [0.0] * EMBED_DIM,
        top_similar_existing=list(d.get("top_similar_existing") or []),
        dedup_verdict=d.get("dedup_verdict", "new"),
        reference_count=int(d.get("reference_count", 1)),
        first_discovered_at=d.get("first_discovered_at") or _iso_now(),
        last_referenced_at=d.get("last_referenced_at") or _iso_now(),
        discovered_by_pass=d.get("discovered_by_pass", "pass_0"),
        review_status=d.get("review_status", "pending"),
        approved_node_id=d.get("approved_node_id"),
        reviewer=d.get("reviewer"),
        reviewed_at=d.get("reviewed_at"),
    )
