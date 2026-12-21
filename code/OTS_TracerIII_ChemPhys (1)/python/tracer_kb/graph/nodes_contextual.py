"""Contextual layer: 7 node kinds from Batch 04.

Entity, Jurisdiction, AssetClass, MarketRegime, CrisisEvent, UseCase, Observation
— anchoring who, where, when, why, and what actually happened.
"""

from __future__ import annotations

from datetime import date
from typing import Any, Literal

from pydantic import model_validator
from typing_extensions import Self

from tracer_kb.graph.common import NodeBase
from tracer_kb.graph.enums import (
    CrisisSeverityClass,
    NodeKind,
    RegimeClass,
    RestatementType,
)


class Entity(NodeBase):
    """Legal, organizational, or operational actor.

    Subject of metrics, bearer of constraints, reporter of facts.
    An agent is an Entity with ``is_agent=True``, jointly subject to
    agent rules and cited financial rules.
    """

    kind: Literal[NodeKind.ENTITY] = NodeKind.ENTITY

    legal_entity_type: str | None = None
    jurisdiction_of_incorporation: str | None = None
    reporting_standard: str | None = None
    regulatory_classification: str | None = None
    industry_sector: str | None = None
    sub_industry: str | None = None
    size_tier: str | None = None
    is_agent: bool = False


class Jurisdiction(NodeBase):
    """Legal or regulatory territory — fork for definitions, thresholds, disclosures.

    Not only countries: supranational bodies, federal vs state, offshore
    domiciles are all distinct Jurisdiction nodes.
    """

    kind: Literal[NodeKind.JURISDICTION] = NodeKind.JURISDICTION

    geographic_scope: str | None = None
    applicable_accounting_standard: str | None = None
    treaty_memberships: tuple[str, ...] = ()
    known_divergences: str | None = None
    tax_treaty_network_notes: str | None = None


class AssetClass(NodeBase):
    """Instrument category sharing risk, pricing, regulation, and conventions.

    Explicit scope for valid metrics and models.
    """

    kind: Literal[NodeKind.ASSET_CLASS] = NodeKind.ASSET_CLASS

    primary_risk_factors: tuple[str, ...] = ()
    typical_liquidity: str | None = None
    regulatory_capital_treatment: str | None = None
    valuation_convention: str | None = None
    earnings_cyclicality_class: str | None = None


class MarketRegime(NodeBase):
    """Historical instance of sustained market behavior.

    Not an abstract bull/bear type node — this is a specific regime with
    dates and characteristics.  Drives ``HOLDS_DURING`` links from
    ValidityCondition.
    """

    kind: Literal[NodeKind.MARKET_REGIME] = NodeKind.MARKET_REGIME

    regime_class: RegimeClass
    start_date: date
    end_date: date | None = None
    defining_characteristics: str | None = None
    triggering_event_ref: str | None = None


class CrisisEvent(NodeBase):
    """Discrete shock or discontinuity — acute, historically identifiable.

    Anchor for failure and reform.  Links to DomainAssumption via
    VIOLATED_DURING and to FailureMode via OBSERVED_DURING.
    """

    kind: Literal[NodeKind.CRISIS_EVENT] = NodeKind.CRISIS_EVENT

    start_date: date
    end_date: date | None = None
    asset_classes_affected: tuple[str, ...] = ()
    peak_stress_metrics: str | None = None
    primary_failure_mechanism: str | None = None
    severity_class: CrisisSeverityClass | None = None


class UseCase(NodeBase):
    """Purpose-specific deployment context.

    Routes which metrics, models, and checks apply for a given activity.
    """

    kind: Literal[NodeKind.USE_CASE] = NodeKind.USE_CASE

    primary_users: tuple[str, ...] = ()
    decision_stakes: str | None = None
    regulatory_oversight_level: str | None = None
    typical_time_horizon: str | None = None
    known_metric_preferences: tuple[str, ...] = ()
    known_metric_aversions: tuple[str, ...] = ()


class Observation(NodeBase):
    """Time-stamped, source-attributed value — the ground-truth layer.

    The only kind whose purpose is to carry empirical values tying concepts
    to reality.  ``TestVector.expected_outputs`` in other nodes will
    eventually resolve to Observation instances in the graph.
    """

    kind: Literal[NodeKind.OBSERVATION] = NodeKind.OBSERVATION

    value: Any
    unit: str | None = None
    currency: str | None = None
    as_of_date: date
    period_start: date | None = None
    period_end: date | None = None
    filing_version: str | None = None
    restatement: RestatementType = RestatementType.ORIGINAL
    confidence: float | None = None
    data_quality_flag: str | None = None

    @model_validator(mode="after")
    def _validate_confidence_range(self) -> Self:
        if self.confidence is not None and not (0.0 <= self.confidence <= 1.0):
            raise ValueError(f"confidence must be in [0, 1], got {self.confidence}")
        return self
