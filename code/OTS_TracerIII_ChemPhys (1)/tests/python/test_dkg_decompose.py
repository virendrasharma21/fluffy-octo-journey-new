from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from tracer_kb.pipeline.decompose import (
    MAX_DECOMPOSITION_DEPTH,
    build_equation_var_graph,
    decompose_all,
    decompose_variable,
)


@pytest.fixture()
def tiny_dkg(repo_root: Path) -> dict:
    fixture = repo_root / "tests" / "fixtures" / "dkg_tiny.json"
    with open(fixture, encoding="utf-8") as fh:
        return json.load(fh)


@pytest.fixture()
def augmented_dkg(tiny_dkg: dict) -> dict:
    """Tiny fixture with input_variables filled in on eq:capm and
    eq:wacc, plus ``var:cost-of-debt`` / ``var:risk-free-rate`` /
    ``var:equity-beta`` / ``var:market-risk-premium`` added as atomics,
    so decomposition yields depth=2 for WACC and depth=1 for cost of
    equity.
    """
    dkg = copy.deepcopy(tiny_dkg)

    atomic_template = {
        "node_type": "var",
        "canonical_name": "",
        "aliases": [],
        "symbol": None,
        "variable_type": "atomic",
        "source_type": "market_observable",
        "economic_type": "rate",
        "unit": "percent",
        "domain": ["dom:corporate-finance"],
        "sub_domain": None,
        "definitions": [],
        "precise_description": None,
        "definition_short": None,
        "formal_definition": None,
        "how_obtained": "market_observable",
        "conventions": [],
        "data_sources": [],
        "common_errors": [],
        "valid_range": None,
        "edge_range": None,
        "invalid_conditions": [],
        "boundary_behaviors": [],
        "is_not": [],
        "confusable_with": [],
        "inherited_confusions": [],
        "produced_by": [],
        "components": [],
        "decomposition_depth": 0,
        "fully_expanded_atomics": [],
        "cycles": [],
        "dimensional_chain": None,
        "appears_in": [],
        "model_memberships": [],
        "value_distribution": None,
        "typical_value": None,
        "representative_value": None,
        "observability_latency": None,
        "regime_dependence": [],
        "measurement_convention": None,
        "teaching_value": None,
        "presentation_guidance": None,
        "stressor_affinity": [],
        "category_assignments": [],
        "difficulty_tier": 1,
        "appears_in_count": 0,
        "consistency_degree": 0,
        "confusable_count": 0,
        "provenance": None,
    }

    for node_id, name in [
        ("var:risk-free-rate", "risk-free rate"),
        ("var:equity-beta", "equity beta"),
        ("var:market-risk-premium", "market risk premium"),
        ("var:cost-of-debt", "cost of debt"),
    ]:
        v = dict(atomic_template)
        v["node_id"] = node_id
        v["canonical_name"] = name
        dkg["variables"].append(v)

    for eq in dkg["equations"]:
        if eq["node_id"] == "eq:capm":
            eq["input_variables"] = [
                {"variable_id": "var:risk-free-rate", "param_name": "R_f", "role": "input"},
                {"variable_id": "var:equity-beta", "param_name": "beta", "role": "input"},
                {"variable_id": "var:market-risk-premium", "param_name": "MRP", "role": "input"},
            ]
        elif eq["node_id"] == "eq:wacc":
            eq["input_variables"].append(
                {"variable_id": "var:cost-of-debt", "param_name": "R_d", "role": "input"}
            )

    return dkg


def _get_var(dkg: dict, node_id: str) -> dict:
    for v in dkg["variables"]:
        if v["node_id"] == node_id:
            return v
    raise KeyError(node_id)


def test_build_equation_var_graph(augmented_dkg: dict) -> None:
    var_to_eqs, eq_to_inputs = build_equation_var_graph(augmented_dkg)
    assert var_to_eqs["var:wacc"] == ["eq:wacc"]
    assert var_to_eqs["var:cost-of-equity"] == ["eq:capm"]
    assert var_to_eqs["var:firm-value"] == ["eq:firm-value"]
    assert set(eq_to_inputs["eq:wacc"]) == {
        "var:equity-value",
        "var:debt-value",
        "var:tax-rate",
        "var:cost-of-equity",
        "var:cost-of-debt",
    }
    assert set(eq_to_inputs["eq:capm"]) == {
        "var:risk-free-rate",
        "var:equity-beta",
        "var:market-risk-premium",
    }


def test_wacc_decomposition_depth_two(augmented_dkg: dict) -> None:
    result = decompose_all(augmented_dkg)
    wacc = _get_var(result, "var:wacc")
    assert wacc["decomposition_depth"] == 2
    assert set(wacc["components"]) == {
        "var:equity-value",
        "var:debt-value",
        "var:tax-rate",
        "var:cost-of-equity",
        "var:cost-of-debt",
    }
    assert len(wacc["components"]) == 5
    # fully_expanded_atomics must include the CAPM leaves
    assert "var:risk-free-rate" in wacc["fully_expanded_atomics"]
    assert "var:equity-beta" in wacc["fully_expanded_atomics"]
    assert "var:market-risk-premium" in wacc["fully_expanded_atomics"]
    # direct atomics too
    assert "var:equity-value" in wacc["fully_expanded_atomics"]
    # var:cost-of-equity must NOT be a leaf (it is composite)
    assert "var:cost-of-equity" not in wacc["fully_expanded_atomics"]
    assert wacc["cycles"] == []
    assert wacc["produced_by"][0]["equation_id"] == "eq:wacc"


def test_cost_of_equity_depth_one(augmented_dkg: dict) -> None:
    result = decompose_all(augmented_dkg)
    coe = _get_var(result, "var:cost-of-equity")
    assert coe["decomposition_depth"] == 1
    assert set(coe["components"]) == {
        "var:risk-free-rate",
        "var:equity-beta",
        "var:market-risk-premium",
    }
    assert set(coe["fully_expanded_atomics"]) == set(coe["components"])


def test_atomic_variables_are_untouched(augmented_dkg: dict) -> None:
    result = decompose_all(augmented_dkg)
    for vid in ("var:equity-value", "var:debt-value", "var:tax-rate",
                "var:risk-free-rate", "var:cost-of-debt"):
        v = _get_var(result, vid)
        assert v["components"] == []
        assert v["decomposition_depth"] == 0
        assert v["fully_expanded_atomics"] == []
        assert v["cycles"] == []
        assert v["produced_by"] == []


def test_cycle_detection(augmented_dkg: dict) -> None:
    # Inject artificial cycle: add an equation that outputs var:equity-value
    # with var:wacc as an input. Traversing var:wacc → cost-of-equity + ...
    # → equity-value → wacc creates a cycle.
    dkg = copy.deepcopy(augmented_dkg)
    dkg["equations"].append(
        {
            "node_id": "eq:cyclic-equity",
            "node_type": "eq",
            "func_name": "cyclic_equity",
            "input_variables": [
                {"variable_id": "var:wacc", "param_name": "w", "role": "input"}
            ],
            "output_variable": {"variable_id": "var:equity-value", "description": None},
        }
    )
    result = decompose_all(dkg)
    # equity-value is now composite and wacc appears in its chain.
    wacc = _get_var(result, "var:wacc")
    assert wacc["cycles"], f"expected cycles, got {wacc['cycles']}"
    # cycle marker should contain the repeated node id
    joined = " ".join(wacc["cycles"])
    assert "var:wacc" in joined
    # depth must be bounded
    assert wacc["decomposition_depth"] <= MAX_DECOMPOSITION_DEPTH


def test_idempotency(augmented_dkg: dict) -> None:
    once = decompose_all(augmented_dkg)
    twice = decompose_all(once)
    # Serializing both and comparing byte-for-byte confirms stable order.
    s1 = json.dumps(once, sort_keys=True)
    s2 = json.dumps(twice, sort_keys=True)
    assert s1 == s2


def test_decompose_variable_atomic_returns_zero_depth(augmented_dkg: dict) -> None:
    var_to_eqs, eq_to_inputs = build_equation_var_graph(augmented_dkg)
    result = decompose_variable("var:tax-rate", var_to_eqs, eq_to_inputs)
    assert result == {
        "components": [],
        "decomposition_depth": 0,
        "fully_expanded_atomics": [],
        "cycles": [],
    }


def test_unrelated_fields_preserved(augmented_dkg: dict) -> None:
    result = decompose_all(augmented_dkg)
    wacc = _get_var(result, "var:wacc")
    # symbol, unit, domain, aliases are orthogonal to decomposition and must be unchanged
    original_wacc = _get_var(augmented_dkg, "var:wacc")
    assert wacc["symbol"] == original_wacc["symbol"]
    assert wacc["unit"] == original_wacc["unit"]
    assert wacc["domain"] == original_wacc["domain"]
    assert wacc["aliases"] == original_wacc["aliases"]
    assert wacc["dimensional_chain"] is None


def test_tiny_fixture_runs_without_error(tiny_dkg: dict) -> None:
    """The committed fixture should decompose cleanly even though some
    equations have minimal input_variables."""
    result = decompose_all(tiny_dkg)
    assert "variables" in result
    assert "equations" in result
