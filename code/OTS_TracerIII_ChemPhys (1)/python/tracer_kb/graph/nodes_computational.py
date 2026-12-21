"""Computational layer: 7 node kinds from Batch 01.

Variable, Equation, Algorithm, Metric, Model, FinancialInstrument, Index.
"""

from __future__ import annotations

from typing import Literal

from pydantic import model_validator
from typing_extensions import Self

from tracer_kb.graph.common import NodeBase
from tracer_kb.graph.enums import (
    AlgebraicForm,
    CausalRole,
    DataKind,
    DerivationMethod,
    GaapClassification,
    MaturityProfile,
    NodeKind,
    SettlementType,
    StockOrFlow,
    WeightingScheme,
)


class Variable(NodeBase):
    """Atomic data layer — primitive, observable, or measurable quantity.

    Leaf node within the computational graph.  When ``is_parameter`` is True,
    the variable is calibrated rather than directly observed, and the
    parameter-only fields become relevant.
    """

    kind: Literal[NodeKind.VARIABLE] = NodeKind.VARIABLE

    symbol: str
    data_kind: DataKind
    unit: str | None = None
    typical_source: str | None = None
    causal_role: CausalRole | None = None

    is_parameter: bool = False
    calibration_method: str | None = None
    recalibration_frequency: str | None = None
    typical_range: tuple[float, float] | None = None

    @model_validator(mode="after")
    def _parameter_fields_require_flag(self) -> Self:
        if not self.is_parameter and self.calibration_method is not None:
            raise ValueError("calibration_method requires is_parameter=True")
        return self


class Equation(NodeBase):
    """Single declarative mathematical expression — no iteration or branching.

    ``formula`` is validated against the AST whitelist on construction.
    The same metric may be produced by multiple equations (competing assumptions).
    """

    kind: Literal[NodeKind.EQUATION] = NodeKind.EQUATION

    formula: str
    input_variable_refs: tuple[str, ...] = ()
    output_ref: str | None = None
    algebraic_form: AlgebraicForm | None = None
    derivation_method: DerivationMethod | None = None

    @model_validator(mode="after")
    def _validate_formula(self) -> Self:
        from tracer_kb.validation.formula_safety import validate_formula_safety

        validate_formula_safety(self.formula)
        return self


class Algorithm(NodeBase):
    """Procedural computation: ordered steps, branching, loops, termination.

    Often invokes equations as sub-steps.  Bridges declarative math to
    runnable code.
    """

    kind: Literal[NodeKind.ALGORITHM] = NodeKind.ALGORITHM

    steps_ref: str | None = None
    complexity_class: str | None = None
    convergence_criteria: str | None = None
    is_stochastic: bool = False
    numerical_stability_notes: str | None = None
    discretization_parameters: dict[str, str] | None = None


class Metric(NodeBase):
    """Named quantitative output describing state or performance.

    Subtypes:
      - **Ratio** (``is_ratio=True``): requires ``numerator_ref`` and
        ``denominator_ref``.
      - **Sensitivity** (``is_sensitivity=True``): requires
        ``source_metric_ref`` and ``input_variable_ref``.

    Subtype invariants are enforced by validators at construction time.
    """

    kind: Literal[NodeKind.METRIC] = NodeKind.METRIC

    unit: str | None = None
    gaap_classification: GaapClassification | None = None
    reporting_frequency: str | None = None
    stock_or_flow: StockOrFlow | None = None
    statement_container: str | None = None
    benchmark_range: tuple[float, float] | None = None
    benchmark_source: str | None = None

    is_ratio: bool = False
    numerator_ref: str | None = None
    denominator_ref: str | None = None
    denominator_zero_convention: str | None = None
    industry_benchmark_range: tuple[float, float] | None = None

    is_sensitivity: bool = False
    source_metric_ref: str | None = None
    input_variable_ref: str | None = None
    derivative_order: int | None = None
    nonlinearity_flag: bool = False

    @model_validator(mode="after")
    def _ratio_requires_refs(self) -> Self:
        if self.is_ratio and (
            self.numerator_ref is None or self.denominator_ref is None
        ):
            raise ValueError(
                "Ratio metric requires both numerator_ref and denominator_ref"
            )
        return self

    @model_validator(mode="after")
    def _sensitivity_requires_refs(self) -> Self:
        if self.is_sensitivity and (
            self.source_metric_ref is None or self.input_variable_ref is None
        ):
            raise ValueError(
                "Sensitivity metric requires source_metric_ref and input_variable_ref"
            )
        return self

    @model_validator(mode="after")
    def _mutually_exclusive_subtypes(self) -> Self:
        if self.is_ratio and self.is_sensitivity:
            raise ValueError("Metric cannot be both ratio and sensitivity")
        return self


class Model(NodeBase):
    """Self-contained theoretical or empirical framework.

    Not a single formula — a system with history, scope, and known
    limitations.  May be implemented multiple ways via different algorithms.
    """

    kind: Literal[NodeKind.MODEL] = NodeKind.MODEL

    authors: tuple[str, ...] = ()
    year: int | None = None
    primary_use_case: str | None = None
    computational_requirements: str | None = None
    regulatory_acceptance: str | None = None


class FinancialInstrument(NodeBase):
    """Contract or security defining claims and payoff.

    Equations and models act *on* instruments; the same model behaves
    differently per instrument.
    """

    kind: Literal[NodeKind.FINANCIAL_INSTRUMENT] = NodeKind.FINANCIAL_INSTRUMENT

    instrument_class: str | None = None
    payoff_structure: str | None = None
    settlement: SettlementType | None = None
    maturity_profile: MaturityProfile | None = None
    embedded_optionality: bool = False
    optionality_detail: str | None = None


class Index(NodeBase):
    """Constructed benchmark aggregating instruments or metrics.

    Not reducible to a single trivial sum without its divisor / convention
    story.  Has methodology, governance, and rules.
    """

    kind: Literal[NodeKind.INDEX] = NodeKind.INDEX

    construction_methodology: str | None = None
    rebalancing_frequency: str | None = None
    weighting_scheme: WeightingScheme | None = None
    governance_body: str | None = None
    base_date: str | None = None
    base_value: float | None = None
