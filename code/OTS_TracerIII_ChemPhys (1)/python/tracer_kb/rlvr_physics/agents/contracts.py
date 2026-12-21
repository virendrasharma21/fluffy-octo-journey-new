"""Typed payloads exchanged between RLVR case-factory agents."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from tracer_kb.rlvr_physics.types import (
    ExhibitSet,
    GroundTruth,
    InputSet,
    RenderedCase,
    Rubric,
    SliceBundle,
    TestCase,
    WorldState,
)

__all__ = [
    "ArchitectOutput",
    "AuditorVerdict",
    "CaseFactoryResult",
    "DocumentarianOutput",
    "ExaminerOutput",
    "ExecutorOutput",
    "GateResult",
    "WriterOutput",
]


class ArchitectOutput(BaseModel):
    model_config = ConfigDict(frozen=True)

    slice_bundle: SliceBundle
    world_state: WorldState
    intent: str
    variable_manifest: dict[str, str]


class ExecutorOutput(BaseModel):
    model_config = ConfigDict(frozen=True)

    input_set: InputSet
    ground_truth: GroundTruth
    cross_validation_passed: bool
    sanity_warnings: tuple[str, ...] = ()
    test_vectors: dict[str, list[dict[str, Any]]] = Field(default_factory=dict)


class DocumentarianOutput(BaseModel):
    model_config = ConfigDict(frozen=True)

    exhibit_set: ExhibitSet
    value_location_map: dict[str, str]
    noise_manifest: tuple[str, ...]


class ExaminerOutput(BaseModel):
    model_config = ConfigDict(frozen=True)

    rubric: Rubric
    hidden_constraints: tuple[str, ...]
    trap_descriptions: tuple[str, ...] = ()
    binary_closure_verified: bool = False


class WriterOutput(BaseModel):
    model_config = ConfigDict(frozen=True)

    rendered_case: RenderedCase
    ideal_response: str
    leakage_scan_passed: bool


class AuditorVerdict(BaseModel):
    model_config = ConfigDict(frozen=True)

    verdict: Literal["pass", "fail"]
    issues: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    fix_agent: str | None = None


class GateResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    gate_name: str
    passed: bool
    issues: tuple[str, ...] = ()


class CaseFactoryResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    success: bool
    test_case: dict[str, Any] | None = None
    rejection_reason: str | None = None
    audit_log: tuple[str, ...] = ()
    total_cost_usd: float = 0.0
    total_llm_calls: int = 0

    def parsed_test_case(self) -> TestCase:
        """Parse ``test_case`` after a successful factory run."""
        if self.test_case is None:
            msg = "test_case is unset"
            raise ValueError(msg)
        return TestCase.model_validate(self.test_case)
