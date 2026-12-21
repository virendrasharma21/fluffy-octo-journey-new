"""Pytest for the pass-0 extract matcher.

Both similarity backends (rust and faiss) are exercised via parametrize so
the contract stays in lockstep. Adding a new backend means adding it to
the BACKENDS list at the top of the file.

These tests run end-to-end:
  1. Load tests/fixtures/dkg_tiny.json
  2. Build synthetic extracts (deterministic embeddings)
  3. Run the matcher (rust subprocess + Arrow IPC, or faiss in-process)
  4. Read matches back, apply disambiguation, write tier-A enrichments,
     emit candidates

The Rust binary must be built before the rust-backend tests run:

    cargo build --release --bin dkg_match_extracts

If the binary is missing, the test calls cargo run as a fallback (slow on
the first iteration but tolerable in CI).

These tests use deterministic fake embeddings via Pass0Config.fixture_preset()
so they are reproducible without OpenRouter API calls. The semantic
correctness of pass 0 against real embeddings is a separate test target
(slice 2) and is not in scope here.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from tracer_kb.enrichment.pass0 import (
    Pass0Config,
    SyntheticExtract,
    run_pass0,
    synthetic_extracts_for_fixture,
)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
FIXTURE_PATH = REPO_ROOT / "tests" / "fixtures" / "dkg_tiny.json"

# All similarity backends to exercise. Add a new entry here to make every
# test below run against the new backend automatically.
BACKENDS = ["faiss", "rust"]


@pytest.fixture
def tiny_dkg() -> dict:
    with open(FIXTURE_PATH) as f:
        return json.load(f)


@pytest.fixture
def synthetic_extracts() -> list[SyntheticExtract]:
    return synthetic_extracts_for_fixture()


def _node_ids_with_field(dkg: dict, bucket: str, field: str) -> set[str]:
    out: set[str] = set()
    for node in dkg.get(bucket) or []:
        if node.get(field):
            out.add(node["node_id"])
    return out


@pytest.mark.parametrize("backend", BACKENDS)
def test_fixture_preset_runs_clean(tiny_dkg, synthetic_extracts, backend):
    """Pass 0 runs end-to-end on the tiny fixture without errors."""
    cfg = Pass0Config.fixture_preset(backend=backend)
    result = run_pass0(tiny_dkg, synthetic_extracts, config=cfg)
    assert result.stats.dkg_nodes == 8
    assert result.stats.extracts == 5
    assert result.stats.tier_a_writes >= 1
    assert result.stats.queued_candidates >= 1


@pytest.mark.parametrize("backend", BACKENDS)
def test_tier_a_writes_expected_nodes(tiny_dkg, synthetic_extracts, backend):
    """The synthetic extracts should match specific named DKG nodes."""
    cfg = Pass0Config.fixture_preset(backend=backend)
    result = run_pass0(tiny_dkg, synthetic_extracts, config=cfg)

    matched_nodes = {entry["node_id"] for entry in result.tier_a_log}

    # These three should always match: their canonical names exactly equal
    # the corresponding extract names after normalization.
    assert "var:equity-value" in matched_nodes
    assert "var:tax-rate" in matched_nodes
    assert "eq:capm" in matched_nodes


@pytest.mark.parametrize("backend", BACKENDS)
def test_unmatched_extracts_become_candidates(tiny_dkg, synthetic_extracts, backend):
    """Extracts that don't cleanly match anything land in the candidate queue."""
    cfg = Pass0Config.fixture_preset(backend=backend)
    result = run_pass0(tiny_dkg, synthetic_extracts, config=cfg)

    candidate_extract_ids = {c["source_ref"] for c in result.candidates}

    # The "Value at Risk" extract has no matching node in the tiny fixture,
    # so it must show up as a candidate.
    assert "extract:tiny:unrelated" in candidate_extract_ids

    # Sanity: every candidate row carries the required fields.
    for cand in result.candidates:
        assert cand["candidate_id"]
        assert cand["source"] == "extract"
        assert cand["proposed_canonical_name"]
        assert cand["dedup_verdict"] in {"new", "merge", "confusable", "uncertain"}
        assert cand["review_status"] == "pending"
        assert cand["approved_node_id"] is None


@pytest.mark.parametrize("backend", BACKENDS)
def test_cross_domain_rejection(tiny_dkg, backend):
    """Disambiguation rule rejects extracts whose domain doesn't match the node."""
    extracts = synthetic_extracts_for_fixture()

    # Force every extract to a different domain than the DKG nodes.
    other_domain = [
        SyntheticExtract(
            extract_id=e.extract_id,
            type_=e.type_,
            name=e.name,
            text=e.text,
            citation=e.citation,
            parent_equation_domain="dom:market-risk",  # NOT the DKG domain
        )
        for e in extracts
    ]

    cfg = Pass0Config.fixture_preset(backend=backend)
    cfg.enforce_domain_scope = True
    result = run_pass0(tiny_dkg, other_domain, config=cfg)

    assert result.stats.tier_a_writes == 0, (
        "no writes expected when every extract is cross-domain"
    )
    assert result.stats.rejected_cross_domain >= 1


@pytest.mark.parametrize("backend", BACKENDS)
def test_disabling_domain_check_allows_cross_domain(tiny_dkg, backend):
    """When enforce_domain_scope=False, cross-domain matches are allowed."""
    extracts = synthetic_extracts_for_fixture()

    other_domain = [
        SyntheticExtract(
            extract_id=e.extract_id,
            type_=e.type_,
            name=e.name,
            text=e.text,
            citation=e.citation,
            parent_equation_domain="dom:market-risk",
        )
        for e in extracts
    ]

    cfg = Pass0Config.fixture_preset(backend=backend)
    cfg.enforce_domain_scope = False
    result = run_pass0(tiny_dkg, other_domain, config=cfg)

    assert result.stats.tier_a_writes >= 1
    assert result.stats.rejected_cross_domain == 0


@pytest.mark.parametrize("backend", BACKENDS)
def test_idempotency(tiny_dkg, synthetic_extracts, backend):
    """Running pass 0 twice on the same input produces structurally
    identical tier-A writes."""
    cfg = Pass0Config.fixture_preset(backend=backend)
    r1 = run_pass0(tiny_dkg, synthetic_extracts, config=cfg)
    r2 = run_pass0(tiny_dkg, synthetic_extracts, config=cfg)

    assert r1.stats.tier_a_writes == r2.stats.tier_a_writes
    assert r1.stats.queued_candidates == r2.stats.queued_candidates

    log1 = sorted((e["node_id"], e["extract_id"]) for e in r1.tier_a_log)
    log2 = sorted((e["node_id"], e["extract_id"]) for e in r2.tier_a_log)
    assert log1 == log2


@pytest.mark.parametrize("backend", BACKENDS)
def test_provenance_attached_to_writes(tiny_dkg, synthetic_extracts, backend):
    """Every tier-A write must carry FieldProvenance with status=verified."""
    cfg = Pass0Config.fixture_preset(backend=backend)
    result = run_pass0(tiny_dkg, synthetic_extracts, config=cfg)

    matched_node_ids = {entry["node_id"] for entry in result.tier_a_log}

    found_provenance = 0
    for bucket in ("variables", "equations"):
        for node in result.updated_dkg.get(bucket) or []:
            if node["node_id"] not in matched_node_ids:
                continue
            defs = node.get("definitions") or []
            for d in defs:
                prov = d.get("provenance")
                if not isinstance(prov, dict):
                    continue
                if (
                    prov.get("status") == "verified"
                    and prov.get("generator") == "rag_v1"
                    and prov.get("citation") is not None
                ):
                    found_provenance += 1

    assert found_provenance >= 1, (
        "expected at least one verified provenance entry on a written field"
    )


@pytest.mark.parametrize("backend", BACKENDS)
def test_writes_do_not_touch_unmatched_nodes(tiny_dkg, synthetic_extracts, backend):
    """Pass 0 must not modify nodes that didn't get a match."""
    cfg = Pass0Config.fixture_preset(backend=backend)
    original = copy.deepcopy(tiny_dkg)
    result = run_pass0(tiny_dkg, synthetic_extracts, config=cfg)
    matched_nodes = {entry["node_id"] for entry in result.tier_a_log}

    for bucket in ("variables", "equations"):
        for orig_node in original.get(bucket) or []:
            if orig_node["node_id"] in matched_nodes:
                continue
            new_node = next(
                (
                    n
                    for n in result.updated_dkg.get(bucket) or []
                    if n["node_id"] == orig_node["node_id"]
                ),
                None,
            )
            assert new_node is not None
            assert new_node.get("definitions") == orig_node.get("definitions"), (
                f"unmatched node {orig_node['node_id']} was modified"
            )


def test_backends_produce_equivalent_match_sets(tiny_dkg, synthetic_extracts):
    """The two backends should produce the same set of (node_id, extract_id)
    matches on the same input. Tolerance: identical sets."""
    cfg_faiss = Pass0Config.fixture_preset(backend="faiss")
    cfg_rust = Pass0Config.fixture_preset(backend="rust")

    r_faiss = run_pass0(tiny_dkg, synthetic_extracts, config=cfg_faiss)
    r_rust = run_pass0(tiny_dkg, synthetic_extracts, config=cfg_rust)

    pairs_faiss = sorted((e["node_id"], e["extract_id"]) for e in r_faiss.tier_a_log)
    pairs_rust = sorted((e["node_id"], e["extract_id"]) for e in r_rust.tier_a_log)
    assert pairs_faiss == pairs_rust, (
        f"backend disagreement:\n"
        f"  faiss-only: {set(pairs_faiss) - set(pairs_rust)}\n"
        f"  rust-only:  {set(pairs_rust) - set(pairs_faiss)}"
    )
