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
    "GTComponent",
    "GTValue",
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
    # physics-context fields (additive; full PhysicsWorldState cascade in M1a-cont, plan2 H7)
    reference_frame: str = "lab"
    coordinate_system: str = "cartesian"
    unit_system: str = "SI"
    # When set, an input the corpus TABULATES may be drawn from that table instead of
    # sampled from a range, so the prompt states a real material property ("the tabulated
    # Debye temperature of copper, 343 K") rather than a plausible invention. Default off:
    # the anchor consumes different rng draws, so leaving it off keeps every existing seed
    # fabricating byte-identically.
    use_fact_anchors: bool = False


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
    units: dict[str, str] = {}
    fabrication_mode: str
    source_ranges: dict[str, tuple[float, float] | list[str]]
    # Where a value came from when it was NOT sampled: param_key -> {source_function, key,
    # unit, method}. Set for fact-anchored inputs (a real tabulated material property) so
    # the prompt can name the material and the case can record that the number is genuine
    # rather than fabricated. Must be carried by every InputSet REBUILD, not just by
    # fabricate() -- a rebuild that drops it silently turns a real value into an
    # unattributed one.
    provenance: dict[str, dict[str, str]] = {}


class FeasibilityResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    feasible: bool
    violations: tuple[str, ...]
    repaired: bool


class GTComponent(BaseModel):
    """One scalar leaf of a (possibly non-scalar) ground-truth value, graded atomically."""

    model_config = ConfigDict(frozen=True)

    path: str  # leaf locator: "" scalar; "real"/"imag"; dict key; "[i]"/"[i][j]" index
    value: float | bool | str
    unit: str | None = None
    tol_rel: float = 1e-3
    tol_abs: float = 0.0


class GTValue(BaseModel):
    """Structured ground-truth value covering physics' non-scalar returns (plan2 RC1/H1).

    `value` is the coerce_physics_result() form (float/bool/str/list/dict, complex as
    {real, imag}). `components` flattens it to scalar leaves so grading stays atomic/binary
    (CLAUDE.md invariant 8). `finite` is False if any numeric leaf is NaN/Inf, so a
    degenerate/failed GT is never enshrined (plan2 PHYS-04 / physics-missed)."""

    model_config = ConfigDict(frozen=True)

    kind: Literal["scalar", "vector", "tensor", "complex", "dict", "bool", "enum"]
    value: Any
    unit: str | None = None
    components: tuple[GTComponent, ...] = ()
    compare_kind: Literal[
        "scalar_tol", "vector_componentwise", "vector_norm",
        "complex_magphase", "dict_keys", "bool_exact", "enum_membership",
    ] = "scalar_tol"
    finite: bool = True


class StepResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    equation_id: str
    func_name: str
    inputs_used: dict[str, float | list[float] | str]
    input_units: dict[str, str] = {}
    output: float | bool | str | list | dict | None
    output_gt: GTValue | None = None
    solve_method: str | None = None
    solve_frame: str | None = None
    report_frame: str | None = None
    # Which branch of a piecewise corpus function actually ran ({"index","guard","expr",
    # "n_branches"}), and the dimensionless regime numbers this step's own inputs determine.
    # Both are OBSERVATIONS, frozen with the GT for the C39 regime-coherence judge; neither
    # carries a verdict and neither is graded. `None`/`{}` means "nothing to observe".
    fired_branch: dict[str, Any] | None = None
    regime_evidence: dict[str, float] = {}
    intermediates: dict[str, Any] | None = None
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
    check_type: Literal["formula", "extraction", "chart_extraction", "figure_extraction", "llm_judge", "categorical"]
    description: str
    expected: float | bool | str | list | dict | GTValue | None
    compare_kind: Literal[
        "scalar_tol", "vector_componentwise", "vector_norm",
        "complex_magphase", "dict_keys", "bool_exact", "enum_membership",
    ] = "scalar_tol"
    unit: str | None = None
    tolerance: float
    tol_abs: float = 0.0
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
