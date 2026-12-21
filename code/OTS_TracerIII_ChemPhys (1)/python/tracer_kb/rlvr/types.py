"""Core types for the RLVR test-case generation pipeline."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict


def fmt_value(v: float | list[float]) -> str:
    """Format a scalar or array value for display in exhibits / responses."""
    if isinstance(v, list):
        n = len(v)
        mean = sum(v) / n if n else 0
        return f"[{n} observations, mean={mean:.4f}]"
    return f"{v}"


__all__ = [
    "fmt_value",
    "WorldState",
    "GenerationRequest",
    "SliceBundle",
    "InputSet",
    "FeasibilityResult",
    "StepResult",
    "GroundTruth",
    "ExhibitSlot",
    "ExhibitIR",
    "Exhibit",
    "ExhibitSet",
    "RubricItem",
    "Rubric",
    "RenderedCase",
    "CanonicalTruthBundle",
    "TestCase",
    "ScoredResponse",
    "TrainingRecord",
]


class WorldState(BaseModel):
    model_config = ConfigDict(frozen=True)

    seed: int
    regime: str
    jurisdiction: str
    entity_type: str
    accounting_basis: str
    currency: str
    fx_source_currency: str
    time_horizon: str
    notation_convention: str
    visibility_regime: str
    stressor_budget: float
    timestamp: str
    chain_disclosure: str = "explicit"


class GenerationRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    target_difficulty: tuple[float, float]
    target_capabilities: tuple[str, ...]
    target_topology: str | None
    target_doc_types: tuple[str, ...] | None
    split: str


class SliceBundle(BaseModel):
    model_config = ConfigDict(frozen=True)

    eq_ids: tuple[str, ...]
    var_ids: tuple[str, ...]
    topology_class: str
    d_c_estimate: float
    capability_tags: tuple[str, ...]
    rationale: str


class InputSet(BaseModel):
    model_config = ConfigDict(frozen=True)

    values: dict[str, float | list[float] | str]
    fabrication_mode: str
    source_ranges: dict[str, tuple[float, float] | list[str]]


class FeasibilityResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    feasible: bool
    violations: tuple[str, ...]
    repaired: bool


class StepResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    equation_id: str
    func_name: str
    inputs_used: dict[str, float | list[float] | str]
    output: float | None
    intermediates: dict[str, float] | None = None
    status: Literal["ok", "failed", "skipped"]
    error: str | None
    tolerance: float


class GroundTruth(BaseModel):
    model_config = ConfigDict(frozen=True)

    steps: tuple[StepResult, ...]
    execution_order: tuple[str, ...]


class ExhibitSlot(BaseModel):
    model_config = ConfigDict(frozen=True)

    var_id: str
    param_key: str
    value: float
    display_format: str
    is_distractor: bool


class ExhibitIR(BaseModel):
    model_config = ConfigDict(frozen=True)

    exhibit_id: str
    document_type: str
    title: str
    entity_name: str
    date_label: str
    sections: tuple[str, ...]
    value_slots: tuple[ExhibitSlot, ...]
    formatting_notes: str | None


class Exhibit(BaseModel):
    model_config = ConfigDict(frozen=True)

    exhibit_id: str
    document_type: str
    title: str
    content: str
    embedded_values: dict[str, float | str]
    noise_values: dict[str, float | str]
    formatting_notes: str | None


class ExhibitSet(BaseModel):
    model_config = ConfigDict(frozen=True)

    exhibits: tuple[Exhibit, ...]
    value_locations: dict[str, str]
    noise_budget: float
    extraction_difficulty: float


class RubricItem(BaseModel):
    model_config = ConfigDict(frozen=True)

    item_id: str
    equation_id: str | None
    check_type: Literal["formula", "extraction", "chart_extraction", "llm_judge", "categorical"]
    description: str
    expected: float | bool | str | None
    tolerance: float
    visibility: Literal["stated", "implicit", "never_stated"]
    d_c_weight: float
    categories: tuple[str, ...]
    source_constraint_id: str | None
    capability_ids: tuple[str, ...] = ()


class Rubric(BaseModel):
    model_config = ConfigDict(frozen=True)

    items: tuple[RubricItem, ...]
    total_d_c: float


class RenderedCase(BaseModel):
    model_config = ConfigDict(frozen=True)

    prompt: str
    context_sections: dict[str, str]
    exhibits: tuple[Exhibit, ...]
    sub_questions: tuple[str, ...]
    stated_constraints: tuple[str, ...]
    stressors_applied: tuple[str, ...]


class CanonicalTruthBundle(BaseModel):
    model_config = ConfigDict(frozen=True)

    ground_truth: GroundTruth
    rubric: Rubric
    value_locations: dict[str, str]
    hidden_constraints: tuple[str, ...]


class TestCase(BaseModel):
    model_config = ConfigDict(frozen=True)

    case_id: str
    world: WorldState
    slice_bundle: SliceBundle
    inputs: InputSet
    canonical: CanonicalTruthBundle
    observed: RenderedCase
    difficulty: float
    capability_tags: tuple[str, ...]
    domain: str


class ScoredResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    response_text: str
    item_scores: dict[str, bool | float | None]
    reward_vector: tuple[float, ...]
    aggregate_reward: float


class TrainingRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    format: Literal["sft", "dpo", "grpo"]
    case_id: str
    payload: dict[str, Any]
