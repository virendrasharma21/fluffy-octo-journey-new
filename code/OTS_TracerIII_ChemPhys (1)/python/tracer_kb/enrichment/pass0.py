"""Pass 0 — tier-A extract matcher.

Runs before all other enrichment passes. For every DKG node, finds source
extracts whose embedding and name match closely enough to promote directly
into the node's narrative fields as `status: verified` enrichments. No LLM
calls, no cost.

Interpretation B of the disambiguation rule (see dkg-pipeline.md §5a): a
variable is only fused with an extract when the extract is relevant within
the variable's `parent_equation_domain`. For variables in multiple domains,
we match within each domain independently; for equations we use the
equation's own primary domain.

This module's core responsibilities:
  1. Build a `dkg_nodes` view of the DKG (one row per variable and equation)
  2. Build an `extracts` view of source extracts (read from LanceDB, or a
     stub for fixture mode)
  3. Obtain 4096-dim embeddings for every row (from LanceDB columns if
     present, from OpenRouter otherwise, or deterministic fakes in fixture
     mode)
  4. Call `rust_bridge.bulk_match` for the heavy lifting
  5. Apply the disambiguation key to reject cross-domain matches
  6. Emit tier-A enrichments into the staging DKG (via `staging.write_staging`)
  7. Emit candidates for extracts that matched no DKG node

Cost: zero for fixture mode, one embedding-API pass (~$0.02 for the full DKG)
for real mode.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Sequence

from tracer_kb.enrichment.rust_bridge import (
    DkgNodeRow,
    ExtractRow,
    MatchRow,
    bulk_match as bulk_match_rust,
)
from tracer_kb.enrichment.similarity_faiss import bulk_match as bulk_match_faiss

EMBED_DIM = 4096

# Field mapping from source_extracts.type → DKG field that can be promoted.
# Conservative: pass 0 only fills `definitions[]` today. Other types are
# picked up in phase 4 passes after their promotion semantics are nailed down.
EXTRACT_TYPE_TO_FIELD: dict[str, str] = {
    "definition": "definitions",
}


SimilarityBackend = str  # "rust" | "faiss"


@dataclass
class Pass0Config:
    # Production defaults — calibrated for real qwen3-embedding-8b vectors.
    # Real embeddings of semantically related text produce cosines > 0.75;
    # unrelated pairs fall well below. For fixture tests using
    # `_deterministic_embedding` (effectively random unit vectors), use
    # `Pass0Config.fixture_preset()` instead to avoid the random-cosine
    # filter dropping valid name matches.
    min_cosine: float = 0.75
    min_name_score: float = 0.80
    cosine_weight: float = 0.6
    top_k_per_query: int = 5
    # Auto-promote thresholds — see dkg-pipeline.md §5e.
    auto_promote_cosine: float = 0.92
    auto_promote_name_score: float = 0.95
    # If true, reject matches where the extract's domain scope does not
    # overlap with the node's parent_equation_domain. Requires the extract
    # records to have a `parent_equation_domain` hint; if missing, the match
    # is allowed (and its provenance warning lists `domain_unverified`).
    enforce_domain_scope: bool = True
    # Which similarity engine to use under the hood. Both backends share the
    # disambiguation rule, the candidate emission, and the writeback. Default
    # is faiss because it's pure Python (no subprocess), faster on cold start,
    # and avoids the Arrow IPC marshaling round-trip. The rust backend stays
    # available for benchmarking and as the canonical implementation that
    # the HTTP `dkg_similarity_server` shares code with.
    backend: SimilarityBackend = "faiss"

    @classmethod
    def fixture_preset(cls, backend: SimilarityBackend = "faiss") -> "Pass0Config":
        """Thresholds suitable for `_deterministic_embedding` fake vectors.

        Disables the cosine gate entirely (fake embeddings are random so the
        cosine signal is noise), leans on name similarity, and keeps the
        disambiguation rule active so cross-domain matches still get
        rejected. Use this in pytest fixtures and only in pytest fixtures.
        """
        return cls(
            min_cosine=-1.0,
            min_name_score=0.95,
            cosine_weight=0.0,
            top_k_per_query=3,
            enforce_domain_scope=True,
            backend=backend,
        )


@dataclass
class Pass0Stats:
    dkg_nodes: int = 0
    extracts: int = 0
    raw_matches: int = 0
    tier_a_writes: int = 0
    auto_promoted_candidates: int = 0
    queued_candidates: int = 0
    rejected_cross_domain: int = 0
    unmatched_extracts: int = 0

    def to_dict(self) -> dict[str, int]:
        return {
            "dkg_nodes": self.dkg_nodes,
            "extracts": self.extracts,
            "raw_matches": self.raw_matches,
            "tier_a_writes": self.tier_a_writes,
            "auto_promoted_candidates": self.auto_promoted_candidates,
            "queued_candidates": self.queued_candidates,
            "rejected_cross_domain": self.rejected_cross_domain,
            "unmatched_extracts": self.unmatched_extracts,
        }


@dataclass
class Pass0Result:
    stats: Pass0Stats
    updated_dkg: dict[str, Any]
    candidates: list[dict[str, Any]] = field(default_factory=list)
    tier_a_log: list[dict[str, Any]] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Fixture mode embedding: deterministic fake vectors
# ---------------------------------------------------------------------------


def _deterministic_embedding(key: str, dim: int = EMBED_DIM) -> list[float]:
    """Produce a deterministic pseudo-random unit vector from a string key.

    Uses SHA256 as a PRNG seed; the resulting vector is stable across runs
    of the same key, non-trivially distinct for different keys, and unit-
    normalised so cosine similarity degenerates to a dot product.

    Used exclusively in fixture mode. Never call this on production data.
    """
    # Hash the key repeatedly to fill `dim` float32 values.
    out: list[float] = []
    i = 0
    while len(out) < dim:
        h = hashlib.sha256(f"{key}#{i}".encode()).digest()
        # Each sha256 output gives 32 bytes = 8 float32 pseudo-uniforms.
        for j in range(0, 32, 4):
            # Map 4 bytes to a float in [-1, 1]
            b = h[j : j + 4]
            v = int.from_bytes(b, byteorder="big", signed=False) / 2**31 - 1.0
            out.append(v)
            if len(out) >= dim:
                break
        i += 1
    # Normalize
    norm = math.sqrt(sum(x * x for x in out))
    if norm > 0:
        out = [x / norm for x in out]
    return out


# ---------------------------------------------------------------------------
# DKG → DkgNodeRow projection
# ---------------------------------------------------------------------------


def _alias_strings(aliases: Any) -> list[str]:
    """Normalize aliases which may be either plain strings or structured
    `AliasEntry` dicts with a `name` field."""
    if not aliases:
        return []
    out: list[str] = []
    for a in aliases:
        if isinstance(a, str):
            out.append(a)
        elif isinstance(a, dict):
            name = a.get("name")
            if isinstance(name, str) and name:
                out.append(name)
    return out


def _variable_embedding_key(var: dict[str, Any]) -> str:
    parts: list[str] = []
    cn = var.get("canonical_name") or var.get("node_id") or ""
    if cn:
        parts.append(cn)
    parts.extend(_alias_strings(var.get("aliases")))
    return " | ".join(parts)


def _equation_embedding_key(eq: dict[str, Any]) -> str:
    name = eq.get("human_name") or eq.get("func_name") or eq.get("node_id", "")
    desc = eq.get("description") or ""
    if isinstance(desc, dict):
        desc = desc.get("text", "") or ""
    return f"{name} | {desc[:200]}".strip(" |")


def _primary_domain(domains: Any) -> str | None:
    if not domains:
        return None
    if isinstance(domains, list):
        return str(domains[0]) if domains else None
    return str(domains)


def _equation_domain_for_variable(var: dict[str, Any], dkg: dict[str, Any]) -> str | None:
    """Infer parent_equation_domain for a variable by looking at its
    `appears_in[]` and returning the domain of the first referencing equation.
    Falls back to the variable's own `domain[0]` if no equation reference
    exists. Returns None if neither is available.
    """
    appears_in = var.get("appears_in") or []
    if appears_in:
        eq_id = (appears_in[0] or {}).get("equation_id")
        if eq_id:
            for eq in dkg.get("equations") or []:
                if eq.get("node_id") == eq_id:
                    return _primary_domain(eq.get("domain"))
    return _primary_domain(var.get("domain"))


def build_dkg_node_rows(
    dkg: dict[str, Any],
    *,
    embed_fn=_deterministic_embedding,
    node_id_filter: set[str] | None = None,
) -> list[DkgNodeRow]:
    """Project the DKG into the row shape the Rust matcher expects."""
    rows: list[DkgNodeRow] = []
    for var in dkg.get("variables") or []:
        node_id = var.get("node_id")
        if not node_id:
            continue
        if node_id_filter is not None and node_id not in node_id_filter:
            continue
        key = _variable_embedding_key(var)
        domain = _equation_domain_for_variable(var, dkg)
        rows.append(
            DkgNodeRow(
                node_id=node_id,
                canonical_name=var.get("canonical_name") or node_id,
                parent_equation_domain=domain,
                embedding=embed_fn(f"var|{node_id}|{key}"),
            )
        )
    for eq in dkg.get("equations") or []:
        node_id = eq.get("node_id")
        if not node_id:
            continue
        if node_id_filter is not None and node_id not in node_id_filter:
            continue
        key = _equation_embedding_key(eq)
        domain = _primary_domain(eq.get("domain"))
        rows.append(
            DkgNodeRow(
                node_id=node_id,
                canonical_name=eq.get("human_name") or eq.get("func_name") or node_id,
                parent_equation_domain=domain,
                embedding=embed_fn(f"eq|{node_id}|{key}"),
            )
        )
    return rows


# ---------------------------------------------------------------------------
# Extract rows from fixture or LanceDB
# ---------------------------------------------------------------------------


@dataclass
class SyntheticExtract:
    extract_id: str
    type_: str
    name: str
    text: str
    citation: dict[str, Any]
    parent_equation_domain: str | None = None


def synthetic_extracts_for_fixture() -> list[SyntheticExtract]:
    """A tiny synthetic source_extracts table matching tests/fixtures/dkg_tiny.json.

    Used in --fixture-mode to exercise pass 0 without needing the real
    LanceDB source_extracts table. Each extract has a plausible citation
    and is designed to match one DKG node in the tiny fixture.
    """
    return [
        SyntheticExtract(
            extract_id="extract:tiny:wacc-definition",
            type_="definition",
            name="Weighted Average Cost of Capital",
            text=(
                "The weighted average cost of capital (WACC) is the average "
                "rate of return a company is expected to pay to its security "
                "holders to finance its assets."
            ),
            citation={
                "author": "Brealey, Myers, Allen",
                "title": "Principles of Corporate Finance",
                "year": 2023,
                "publisher_or_journal": "McGraw-Hill",
                "page": "452",
                "section": "17.3",
                "passage_id": "extract:tiny:wacc-definition",
                "retrieval_status": "verified",
            },
            parent_equation_domain="dom:corporate-finance",
        ),
        SyntheticExtract(
            extract_id="extract:tiny:equity-value",
            type_="definition",
            name="equity market value",
            text=(
                "Equity market value (E) is computed as the share price "
                "multiplied by the number of shares outstanding."
            ),
            citation={
                "author": "Brealey, Myers, Allen",
                "title": "Principles of Corporate Finance",
                "year": 2023,
                "publisher_or_journal": "McGraw-Hill",
                "page": "450",
                "section": "17.3",
                "passage_id": "extract:tiny:equity-value",
                "retrieval_status": "verified",
            },
            parent_equation_domain="dom:corporate-finance",
        ),
        SyntheticExtract(
            extract_id="extract:tiny:capm",
            type_="definition",
            name="Capital Asset Pricing Model",
            text=(
                "The Capital Asset Pricing Model (CAPM) expresses the "
                "required return on an asset as the risk-free rate plus beta "
                "times the market risk premium."
            ),
            citation={
                "author": "Sharpe, W. F.",
                "title": "Capital Asset Prices: A Theory of Market Equilibrium",
                "year": 1964,
                "publisher_or_journal": "Journal of Finance",
                "page": "425-442",
                "section": "III",
                "passage_id": "extract:tiny:capm",
                "retrieval_status": "verified",
            },
            parent_equation_domain="dom:corporate-finance",
        ),
        SyntheticExtract(
            extract_id="extract:tiny:corporate-tax-rate",
            type_="definition",
            name="corporate tax rate",
            text=(
                "The corporate tax rate is the effective rate of tax paid by "
                "a corporation on its taxable profits."
            ),
            citation={
                "author": "IRS",
                "title": "Federal Tax Code",
                "year": 2024,
                "publisher_or_journal": "US Treasury",
                "page": None,
                "section": "26 U.S.C. 11",
                "passage_id": "extract:tiny:corporate-tax-rate",
                "retrieval_status": "verified",
            },
            parent_equation_domain="dom:corporate-finance",
        ),
        SyntheticExtract(
            extract_id="extract:tiny:unrelated",
            type_="definition",
            name="Value at Risk",
            text="VaR is a measure of downside market risk over a horizon.",
            citation={
                "author": "J.P. Morgan",
                "title": "RiskMetrics Technical Document",
                "year": 1994,
                "publisher_or_journal": "J.P. Morgan",
                "page": None,
                "section": None,
                "passage_id": "extract:tiny:unrelated",
                "retrieval_status": "verified",
            },
            parent_equation_domain="dom:market-risk",
        ),
    ]


def build_extract_rows(
    extracts: Sequence[SyntheticExtract],
    *,
    embed_fn=_deterministic_embedding,
) -> list[ExtractRow]:
    return [
        ExtractRow(
            extract_id=e.extract_id,
            name=e.name,
            type_=e.type_,
            embedding=embed_fn(f"extract|{e.extract_id}|{e.name}|{e.text[:200]}"),
        )
        for e in extracts
    ]


# ---------------------------------------------------------------------------
# Disambiguation (interpretation B)
# ---------------------------------------------------------------------------


def _is_cross_domain(
    node_domain: str | None, extract_domain: str | None
) -> bool:
    """True if the node and extract belong to different domains. Missing
    information on either side is treated as ambiguous (not cross-domain)
    so the match isn't rejected on a technicality.
    """
    if not node_domain or not extract_domain:
        return False
    return node_domain.strip().lower() != extract_domain.strip().lower()


# ---------------------------------------------------------------------------
# Tier-A writeback
# ---------------------------------------------------------------------------


def _iso_now() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _build_definition_entry(
    extract: SyntheticExtract,
    match: MatchRow,
) -> dict[str, Any]:
    now = _iso_now()
    provenance = {
        "status": "verified",
        "source": f"source_extracts:{extract.extract_id}",
        "citation": extract.citation,
        "generated_at": now,
        "generator": "rag_v1",
        "model_version": None,
        "prompt_hash": None,
        "rag_chunk_ids": [extract.extract_id],
        "warnings": [],
    }
    return {
        "text": extract.text,
        "citation": extract.citation,
        "provenance": provenance,
    }


def _apply_tier_a_match(
    dkg: dict[str, Any],
    node_id: str,
    field: str,
    entry: dict[str, Any],
) -> bool:
    """Insert `entry` into `dkg[<variables|equations>][i][field]` if not
    already present. Returns True if this was a new write.
    """
    buckets = ("variables", "equations")
    for bucket in buckets:
        nodes = dkg.get(bucket) or []
        for node in nodes:
            if node.get("node_id") != node_id:
                continue
            existing = node.get(field)
            if existing is None:
                node[field] = [entry]
                return True
            if not isinstance(existing, list):
                return False
            passage_id = (entry.get("citation") or {}).get("passage_id")
            for item in existing:
                if (
                    isinstance(item, dict)
                    and (item.get("citation") or {}).get("passage_id") == passage_id
                ):
                    return False
            existing.append(entry)
            return True
    return False


def _candidate_from_extract(
    extract: SyntheticExtract,
    *,
    verdict: str,
    top_similar: list[dict[str, Any]],
    discovered_by_pass: str = "pass_0",
) -> dict[str, Any]:
    return {
        "candidate_id": f"cand:{extract.extract_id}",
        "source": "extract",
        "source_ref": extract.extract_id,
        "proposed_node_type": "var",
        "proposed_canonical_name": extract.name,
        "proposed_aliases": [],
        "proposed_symbol": None,
        "proposed_definition": extract.text,
        "proposed_citation": extract.citation,
        "confidence": 0.0,
        "top_similar_existing": top_similar,
        "dedup_verdict": verdict,
        "reference_count": 1,
        "first_discovered_at": _iso_now(),
        "last_referenced_at": _iso_now(),
        "discovered_by_pass": discovered_by_pass,
        "review_status": "pending",
        "approved_node_id": None,
        "reviewer": None,
        "reviewed_at": None,
    }


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------


def run_pass0(
    dkg: dict[str, Any],
    extracts: Sequence[SyntheticExtract],
    *,
    config: Pass0Config | None = None,
    embed_fn=_deterministic_embedding,
    node_id_filter: set[str] | None = None,
    verbose: bool = False,
) -> Pass0Result:
    """Run pass 0 on an in-memory DKG dict and a sequence of extracts.

    Returns a Pass0Result containing the mutated DKG copy, candidate rows,
    and an audit log.
    """
    cfg = config or Pass0Config()
    stats = Pass0Stats()
    result = Pass0Result(stats=stats, updated_dkg=json.loads(json.dumps(dkg)))

    dkg_rows = build_dkg_node_rows(
        result.updated_dkg, embed_fn=embed_fn, node_id_filter=node_id_filter
    )
    extract_rows = build_extract_rows(extracts, embed_fn=embed_fn)
    stats.dkg_nodes = len(dkg_rows)
    stats.extracts = len(extract_rows)

    if not dkg_rows or not extract_rows:
        return result

    backend_fn = bulk_match_faiss if cfg.backend == "faiss" else bulk_match_rust
    if cfg.backend not in {"faiss", "rust"}:
        raise ValueError(
            f"unknown similarity backend: {cfg.backend!r} (expected 'faiss' or 'rust')"
        )
    matches = backend_fn(
        dkg_rows,
        extract_rows,
        dim=EMBED_DIM,
        min_cosine=cfg.min_cosine,
        min_name_score=cfg.min_name_score,
        cosine_weight=cfg.cosine_weight,
        top_k_per_query=cfg.top_k_per_query,
        verbose=verbose,
    )
    stats.raw_matches = len(matches)

    extract_by_id = {e.extract_id: e for e in extracts}
    dkg_domain_by_id = {r.node_id: r.parent_equation_domain for r in dkg_rows}
    matched_extract_ids: set[str] = set()

    for m in matches:
        extract = extract_by_id.get(m.extract_id)
        if extract is None:
            continue

        # Disambiguation: reject cross-domain matches if enforcement is on.
        if cfg.enforce_domain_scope:
            node_domain = dkg_domain_by_id.get(m.node_id)
            if _is_cross_domain(node_domain, extract.parent_equation_domain):
                stats.rejected_cross_domain += 1
                continue

        field = EXTRACT_TYPE_TO_FIELD.get(extract.type_)
        if field is None:
            continue

        entry = _build_definition_entry(extract, m)
        wrote = _apply_tier_a_match(result.updated_dkg, m.node_id, field, entry)
        if wrote:
            stats.tier_a_writes += 1
            matched_extract_ids.add(m.extract_id)
            result.tier_a_log.append(
                {
                    "node_id": m.node_id,
                    "field": field,
                    "extract_id": m.extract_id,
                    "cosine": m.cosine,
                    "name_score": m.name_score,
                    "combined": m.combined,
                }
            )

    # Candidates from extracts that didn't match any DKG node.
    for extract in extracts:
        if extract.extract_id in matched_extract_ids:
            continue
        # Find top-3 similar DKG nodes for dedup hint from the raw matches.
        similar = [
            {
                "node_id": m.node_id,
                "combined": m.combined,
                "cosine": m.cosine,
                "name_score": m.name_score,
            }
            for m in matches
            if m.extract_id == extract.extract_id
        ][:3]

        verdict = "new" if not similar else "uncertain"
        candidate = _candidate_from_extract(
            extract, verdict=verdict, top_similar=similar
        )
        result.candidates.append(candidate)
        stats.queued_candidates += 1
        stats.unmatched_extracts += 1

    return result
