"""Unit tests for the three-stage ontology RAG bridge (no network calls)."""

from __future__ import annotations

import numpy as np
import pytest

from tracer_kb.graph.enums import AssetClassTag, CapabilityFamily, JurisdictionTag, UseCaseTag
from tracer_kb.ontology.rag_ontology_bridge import (
    EmbedCandidate,
    HarvestedTags,
    _l2_normalize_embedding_rows,
    build_equation_query_text,
    harvest_tags_from_enrichment,
    ir_layer_prototype_specs,
    ontology_prototype_specs,
)


class TestOntologyPrototypes:
    def test_covers_all_nodebase_enums(self) -> None:
        specs = ontology_prototype_specs()
        kinds = {s[0] for s in specs}
        assert kinds == {"capability_families", "asset_class_scope", "jurisdiction_scope", "use_case_scope"}
        names = {s[1] for s in specs}
        assert names >= {m.value for m in CapabilityFamily}
        assert names >= {m.value for m in AssetClassTag}
        assert names >= {m.value for m in JurisdictionTag}
        assert names >= {m.value for m in UseCaseTag}
        expected_count = len(CapabilityFamily) + len(AssetClassTag) + len(JurisdictionTag) + len(UseCaseTag)
        assert len(specs) == expected_count

    def test_ir_layer_prototypes_dedupe(self) -> None:
        layers = [
            {"domain": "A", "sub_domain": "B"},
            {"domain": "A", "sub_domain": "B"},
            {"domain": "C", "sub_domain": "D"},
        ]
        specs = ir_layer_prototype_specs(layers)
        assert len(specs) == 2
        ids = {s[1] for s in specs}
        assert ids == {"A|B", "C|D"}


class TestEquationQueryText:
    def test_includes_query_prefix(self) -> None:
        eq = {
            "human_name": "Test",
            "description": "Desc",
            "formula": "x=y",
            "return_description": "",
            "domain": "D",
            "sub_domain": "S",
        }
        t = build_equation_query_text(eq)
        assert t.startswith("Instruct:")

    def test_includes_enrichment(self) -> None:
        eq = {
            "human_name": "X",
            "description": "",
            "formula": "",
            "return_description": "",
            "domain": "",
            "sub_domain": "",
            "enrichment": {"formal_definition": "This is the formal def."},
        }
        t = build_equation_query_text(eq)
        assert "formal def" in t


class TestHarvest:
    def test_lending_from_domain(self) -> None:
        eq = {"domain": "Banking & consumer lending", "sub_domain": "Mortgage", "description": "", "formula": ""}
        h = harvest_tags_from_enrichment(eq, None)
        assert "lending" in h.capability_families

    def test_derivatives_from_description(self) -> None:
        eq = {"domain": "Derivatives", "sub_domain": "Options", "description": "Black-Scholes option pricing", "formula": ""}
        h = harvest_tags_from_enrichment(eq, None)
        assert "derivatives_pricing" in h.capability_families

    def test_asset_class_abs(self) -> None:
        eq = {"domain": "Structured finance & securitization", "sub_domain": "ABS", "description": "", "formula": ""}
        h = harvest_tags_from_enrichment(eq, None)
        assert "structured_products" in h.asset_class_scope

    def test_jurisdiction_from_constraint(self) -> None:
        eq = {"domain": "X", "sub_domain": "Y", "description": "", "formula": ""}
        enrich = {
            "function_context": "",
            "implicit_constraints": [
                {"type": "regime", "constraint": "Under US GAAP this requires...", "binding": "hard", "variables_bound": []},
            ],
            "params": {},
        }
        h = harvest_tags_from_enrichment(eq, enrich)
        assert "us" in h.jurisdiction_scope

    def test_regulatory_from_param_source_type(self) -> None:
        eq = {"domain": "X", "sub_domain": "Y", "description": "", "formula": ""}
        enrich = {
            "function_context": "",
            "implicit_constraints": [],
            "params": {"p1": {"economic_type": "ratio", "source_type": "regulatory"}},
        }
        h = harvest_tags_from_enrichment(eq, enrich)
        assert "regulatory_compliance" in h.capability_families
        assert "regulatory_capital" in h.use_case_scope

    def test_empty_enrichment(self) -> None:
        eq = {"domain": "", "sub_domain": "", "description": "", "formula": ""}
        h = harvest_tags_from_enrichment(eq, None)
        assert len(h.capability_families) == 0
        assert len(h.asset_class_scope) == 0


class TestL2NormalizeEmbeddingRows:
    def test_scales_to_unit_length(self) -> None:
        out = _l2_normalize_embedding_rows([[3.0, 4.0]])
        assert out.shape == (1, 2)
        assert np.allclose(out, [[0.6, 0.8]])
        assert float(np.linalg.norm(out)) == pytest.approx(1.0)

    def test_zero_row_stays_zero(self) -> None:
        out = _l2_normalize_embedding_rows([[0.0, 0.0]])
        assert np.allclose(out, [[0.0, 0.0]])

    def test_nan_inf_cleaned_then_normalized(self) -> None:
        out = _l2_normalize_embedding_rows([[float("nan"), 3.0], [float("inf"), 0.0]])
        assert np.allclose(out[0], [0.0, 1.0])
        assert np.allclose(out[1], [0.0, 0.0])

    def test_cosine_block_finite_after_errstate(self) -> None:
        """Pipeline uses errstate around GEMM; cosine block stays finite."""
        rng_a = np.random.default_rng(0)
        rng_b = np.random.default_rng(1)
        a = _l2_normalize_embedding_rows(rng_a.normal(size=(16, 64)))
        b = _l2_normalize_embedding_rows(rng_b.normal(size=(24, 64)))
        with np.errstate(divide="ignore", over="ignore", invalid="ignore"):
            raw = a @ b.T
        sim = np.nan_to_num(raw, nan=0.0, posinf=0.0, neginf=0.0)
        assert sim.shape == (16, 24)
        assert np.isfinite(sim).all()
        assert float(sim.max()) <= 1.0 + 1e-6
        assert float(sim.min()) >= -1.0 - 1e-6


@pytest.mark.parametrize(
    "module",
    ["tracer_kb.ontology", "tracer_kb.ontology.rag_ontology_bridge"],
)
def test_ontology_package_importable(module: str) -> None:
    __import__(module)
