"""Epistemic layer: 3 node kinds from Batch 03.

DomainAssumption, ValidityCondition, FailureMode — the triad that answers
"Should I trust this output?"
"""

from __future__ import annotations

from typing import Literal

from tracer_kb.graph.common import NodeBase, TestVector
from tracer_kb.graph.enums import (
    AssumptionClass,
    EpistemicStatus,
    FailureSeverityClass,
    NodeKind,
    Testability,
    ValidityState,
)


class DomainAssumption(NodeBase):
    """Foundational commitment a Model, Equation, or Algorithm makes about the world.

    Often not visible in the formula.  Violating it yields uninterpretable
    outputs — "looks fine, means nothing."  High fan-in: one assumption feeds
    many computations.
    """

    kind: Literal[NodeKind.DOMAIN_ASSUMPTION] = NodeKind.DOMAIN_ASSUMPTION

    formal_statement: str
    assumption_class: AssumptionClass
    testability: Testability
    empirical_violation_frequency: str | None = None
    epistemic_status: EpistemicStatus = EpistemicStatus.ACTIVE


class ValidityCondition(NodeBase):
    """Contingent, measurable state required for acceptable computation error.

    Operationalizes domain assumptions into checks.  Binary: holding / violated.

    ``state`` is conceptually the only mutable field across all node kinds.
    Use ``model_copy(update={"state": ValidityState.VIOLATED})`` to produce
    a new instance with updated state — the model itself remains frozen.
    """

    kind: Literal[NodeKind.VALIDITY_CONDITION] = NodeKind.VALIDITY_CONDITION

    threshold_definition: str | None = None
    monitoring_method: str | None = None
    state: ValidityState = ValidityState.HOLDING
    historical_violation_frequency: str | None = None
    degradation_severity_when_violated: str | None = None
    proxy_variable_or_metric_refs: tuple[str, ...] = ()


class FailureMode(NodeBase):
    """Named pattern of breakdown — how something fails, detection, remediation.

    One DomainAssumption may MANIFEST_AS many FailureModes (e.g. log-normal
    failure produces smile, fat tails, skew).  ``historical_exemplars`` are
    TestVectors capturing crisis episodes with regime and source context.
    """

    kind: Literal[NodeKind.FAILURE_MODE] = NodeKind.FAILURE_MODE

    failure_pattern: str
    detection_signal: str | None = None
    typical_error_magnitude: str | None = None
    historical_exemplars: tuple[TestVector, ...] = ()
    remediation_options: tuple[str, ...] = ()
    severity_class: FailureSeverityClass | None = None
