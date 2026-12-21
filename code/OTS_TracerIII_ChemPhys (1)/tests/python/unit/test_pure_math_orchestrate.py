"""Unit tests: pure-math routing (no I/O)."""

from __future__ import annotations

import pytest

from tracer_iii.pure_math_stack.orchestrate import (
    OrchestrationResult,
    TracerMathWorkflow,
    default_tracer_roundtrip,
    orchestrate,
)
from tracer_iii.pure_math_stack.registry import Layer

pytestmark = pytest.mark.unit


def test_orchestrate_explore_algorithms_prefers_julia() -> None:
    result = orchestrate(TracerMathWorkflow.EXPLORE_ALGORITHMS)
    assert result.primary_layers[0] is Layer.JULIA
    assert any(t.layer is Layer.JULIA for t in result.tools)


def test_orchestrate_returns_structured_result() -> None:
    result = orchestrate(TracerMathWorkflow.FORMAL_PROOF)
    assert isinstance(result, OrchestrationResult)
    assert result.workflow is TracerMathWorkflow.FORMAL_PROOF
    assert Layer.LEAN in result.primary_layers


def test_default_tracer_roundtrip_sequence() -> None:
    seq = default_tracer_roundtrip()
    assert len(seq) == 4
    workflows = [s.workflow for s in seq]
    assert workflows[0] is TracerMathWorkflow.EXPLORE_ALGORITHMS
    assert workflows[-1] is TracerMathWorkflow.DOCS_AND_ONTOLOGY_MATH
