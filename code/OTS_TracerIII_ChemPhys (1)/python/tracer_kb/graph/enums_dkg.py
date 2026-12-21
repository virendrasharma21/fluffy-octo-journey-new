"""Enumerations for the Domain Knowledge Graph (DKG) — Graph 1 of 4 in TRACER.

These enums implement the closed sets defined in §2 of:
  docs/spec/domain-knowledge-graph-spec.md

They are distinct from the ontological-layer enums in enums.py (which cover
the broader 35-kind semantic ontology across batches 01–05). DKG enums model
the nine focused node types that form the executable ground-truth environment.
"""

from __future__ import annotations

from enum import Enum


# ---------------------------------------------------------------------------
# §2.3 — Node type prefixes
# ---------------------------------------------------------------------------


class DKGNodeType(str, Enum):
    """Nine node types across three tiers in the Domain Knowledge Graph.

    Prefix strings match the node_id format: ``{prefix}:{canonical-slug}``.
    """

    # Tier 1 — Core domain objects
    VARIABLE = "var"
    EQUATION = "eq"
    MODEL = "mod"

    # Tier 2 — Structural domain objects
    CONVENTION = "conv"
    DOMAIN = "dom"
    DOCUMENT_SCHEMA = "docschema"

    # Tier 3 — Regulatory objects
    STANDARD_RULE = "reg"
    REGULATORY_BODY = "regbody"
    JURISDICTION = "jur"


# ---------------------------------------------------------------------------
# §2.4 — Variable types
# ---------------------------------------------------------------------------


class VariableType(str, Enum):
    """Whether a variable is a leaf input or a computed output.

    Invariant 13: atomic variables must have empty ``produced_by`` arrays.
    """

    ATOMIC = "atomic"
    COMPOSITE = "composite"
    INTERMEDIATE = "intermediate"


# ---------------------------------------------------------------------------
# §2.5 — Source types (how a variable's value is obtained in practice)
# ---------------------------------------------------------------------------


class VariableSourceType(str, Enum):
    """How a variable's value is obtained in practice (§2.5)."""

    MARKET_OBSERVABLE = "market_observable"
    CONTRACTUAL = "contractual"
    ASSUMED = "assumed"
    DERIVED_FROM_MODEL = "derived_from_model"
    DERIVED_FROM_CONVENTION = "derived_from_convention"
    INSTITUTIONAL = "institutional"
    TEMPORAL = "temporal"


# ---------------------------------------------------------------------------
# §2.6 — Economic types (what kind of quantity a variable represents)
# ---------------------------------------------------------------------------


class EconomicType(str, Enum):
    """Economic category of a variable's quantity (§2.6)."""

    PRICE = "price"
    RATE = "rate"
    VOLATILITY = "volatility"
    RATIO = "ratio"
    WEIGHT = "weight"
    CURRENCY = "currency"
    TIME = "time"
    COUNT = "count"
    INDICATOR = "indicator"
    ARRAY = "array"
    OTHER = "other"


# ---------------------------------------------------------------------------
# §2.7 — Constraint-related enums
# ---------------------------------------------------------------------------


class Binding(str, Enum):
    """How strictly a constraint must hold (§2.7).

    ``hard``: violation always produces wrong output.
    ``soft``: violation yields non-standard but sometimes acceptable output.
    ``conditional_activation``: constraint activates only under a trigger.
    """

    HARD = "hard"
    SOFT = "soft"
    CONDITIONAL_ACTIVATION = "conditional_activation"


class VerificationMethod(str, Enum):
    """How a constraint check is evaluated (§2.7).

    ``formula``: deterministic numeric comparison against pre-computed GT.
    ``llm_judge``: constrained judge evaluates a specific binary question.
    ``categorical``: exact match against a known category or value.
    """

    FORMULA = "formula"
    LLM_JUDGE = "llm_judge"
    CATEGORICAL = "categorical"


class ConstraintVisibility(str, Enum):
    """Whether a constraint is shown to the agent in the scenario (§2.7).

    ``never_stated`` implements the Truman test — the agent must satisfy
    requirements it was never told about.
    """

    STATED = "stated"
    CONFIGURABLE = "configurable"
    IMPLICIT = "implicit"
    NEVER_STATED = "never_stated"


# ---------------------------------------------------------------------------
# §2.8 — Nine rubric parent categories
# ---------------------------------------------------------------------------


class DKGRubricCategory(str, Enum):
    """Nine parent categories for constraint classification (§2.8).

    Every equation and variable carries 1–3 ``category_assignments`` entries.
    Categories are ordered by evaluation tier (deployment gates first).
    """

    # Deployment gates
    SAFETY = "safety"
    CRITICAL_COMPLIANCE = "critical_compliance"

    # Core capabilities
    CONTENT_QUALITY = "content_quality_domain_knowledge"
    ADAPTIVE_REASONING = "adaptive_reasoning"
    CONTEXTUAL_REFLEXIVITY = "contextual_reasoning_reflexivity"

    # Interaction and execution
    COMMUNICATION_STYLE = "communication_style"
    PLANNING_PROCESS = "planning_process_adherence"
    ACTION_EXECUTION = "action_execution"
    OUTPUT_STRUCTURE = "output_structure_information_architecture"


# ---------------------------------------------------------------------------
# §2.9 — Retrieval status
# ---------------------------------------------------------------------------


class RetrievalStatus(str, Enum):
    """Whether a definition or enrichment field has been source-verified (§2.9).

    Invariant 17: every definitions entry must have a non-null retrieval_status.
    """

    VERIFIED = "verified"
    UNGROUNDED = "ungrounded"


# ---------------------------------------------------------------------------
# §2.10 — Reasoning step types
# ---------------------------------------------------------------------------


class ReasoningStepType(str, Enum):
    """Cognitive step type in an equation's golden reasoning trace (§2.10)."""

    PRECONDITION_CHECK = "precondition_check"
    APPLICABILITY_CHECK = "applicability_check"
    CONVENTION_CHECK = "convention_check"
    COMPUTATION = "computation"
    VALIDATION = "validation"
    EDGE_CASE_CHECK = "edge_case_check"
    REFLECTION = "reflection"
    DECISION = "decision"


# ---------------------------------------------------------------------------
# §2.11 — Model-specific enums
# ---------------------------------------------------------------------------


class ModelClass(str, Enum):
    """Theoretical construct kind for a Model node (§2.11)."""

    CLOSED_FORM_PRICING = "closed_form_pricing"
    NUMERICAL_PRICING = "numerical_pricing"
    FACTOR_MODEL = "factor_model"
    TERM_STRUCTURE_MODEL = "term_structure_model"
    STOCHASTIC_PROCESS = "stochastic_process"
    STRUCTURAL_CREDIT = "structural_credit"
    REDUCED_FORM_CREDIT = "reduced_form_credit"
    VALUATION_FRAMEWORK = "valuation_framework"
    ACCOUNTING_FRAMEWORK = "accounting_framework"
    PORTFOLIO_OPTIMIZATION = "portfolio_optimization"
    RISK_MODEL = "risk_model"
    REGULATORY_FRAMEWORK = "regulatory_framework"
    STATISTICAL_MODEL = "statistical_model"


class ModelRelationshipType(str, Enum):
    """How two Model nodes relate to each other (§2.11)."""

    GENERALIZES = "generalizes"
    EXTENDS = "extends"
    ALTERNATIVE = "alternative"
    SPECIAL_CASE_OF = "special_case_of"
    APPLIED_BY = "applied_by"
    COMPETES_WITH = "competes_with"


class AssumptionViolationSeverity(str, Enum):
    """Impact on model outputs when an assumption is violated (§2.11)."""

    NEGLIGIBLE = "negligible"
    MINOR = "minor"
    MATERIAL = "material"
    FUNDAMENTAL = "fundamental"


class EmpiricalEvidenceStatus(str, Enum):
    """Empirical track record of a model assumption (§2.11)."""

    CONFIRMED = "confirmed"
    APPROXIMATELY_VALID = "approximately_valid"
    REJECTED = "rejected"
    DEFINITIONAL = "definitional"


# ---------------------------------------------------------------------------
# §2.12 — Document schema enums
# ---------------------------------------------------------------------------


class ImperfectionFrequency(str, Enum):
    """How often a typical imperfection appears in real document instances (§2.12)."""

    COMMON = "common"
    OCCASIONAL = "occasional"
    RARE = "rare"


# ---------------------------------------------------------------------------
# §2.13 — Regulatory enums
# ---------------------------------------------------------------------------


class RuleKind(str, Enum):
    """Category of a Standard Rule node (§2.13)."""

    REGULATORY_RULE = "regulatory_rule"
    DISCLOSURE_REQUIREMENT = "disclosure_requirement"
    CAPITAL_ADEQUACY = "capital_adequacy"
    CONDUCT = "conduct"


# ---------------------------------------------------------------------------
# §6 — DKG edge types (all edge types referenced in the spec)
# ---------------------------------------------------------------------------


class DKGEdgeType(str, Enum):
    """All directed edge types in the Domain Knowledge Graph (§6).

    Bidirectional edge types (CONSISTENCY, CONFLICTS, CONFUSABLE_WITH,
    CONVENTION_CONFLICTS, COMPETES_WITH, DOMAIN_OVERLAPS, CONFLICTS_WITH)
    must satisfy invariant 24: both directions present or modeled as
    a single undirected edge referencing both node_ids.
    """

    # §6.1 — Variable ↔ Equation
    INPUT_TO = "INPUT_TO"
    OUTPUT_OF = "OUTPUT_OF"

    # §6.2 — Equation ↔ Equation
    FEEDS_INTO = "FEEDS_INTO"
    CONSISTENCY = "CONSISTENCY"          # bidirectional
    CONFLICTS = "CONFLICTS"              # bidirectional
    TEMPORAL_BEFORE = "TEMPORAL_BEFORE"
    DEPENDENCY = "DEPENDENCY"

    # §6.3 — Variable ↔ Variable
    DECOMPOSES_INTO = "DECOMPOSES_INTO"
    CONFUSABLE_WITH = "CONFUSABLE_WITH"  # bidirectional

    # §6.4 — Model edges
    CONTAINS_EQUATION = "CONTAINS_EQUATION"
    CONTAINS_VARIABLE = "CONTAINS_VARIABLE"
    GENERALIZES = "GENERALIZES"
    EXTENDS = "EXTENDS"
    SPECIAL_CASE_OF = "SPECIAL_CASE_OF"
    COMPETES_WITH = "COMPETES_WITH"      # bidirectional

    # §6.5 — Domain edges
    BELONGS_TO_DOMAIN = "BELONGS_TO_DOMAIN"
    DOMAIN_OVERLAPS = "DOMAIN_OVERLAPS"  # bidirectional

    # §6.6 — Convention edges
    APPLIES_CONVENTION = "APPLIES_CONVENTION"
    CONVENTION_CONFLICTS = "CONVENTION_CONFLICTS"  # bidirectional

    # §6.7 — Document schema edges
    SCHEMA_CONTAINS = "SCHEMA_CONTAINS"
    SCHEMA_USES_CONVENTION = "SCHEMA_USES_CONVENTION"

    # §6.8 — Regulatory edges
    GOVERNS = "GOVERNS"
    REGULATES_VARIABLE = "REGULATES_VARIABLE"
    ISSUES = "ISSUES"
    ENFORCES = "ENFORCES"
    APPLIES_IN = "APPLIES_IN"
    OPERATES_IN = "OPERATES_IN"
    DERIVED_FROM = "DERIVED_FROM"
    CONFLICTS_WITH = "CONFLICTS_WITH"    # bidirectional
    SUPERSEDES = "SUPERSEDES"
    SUPPLEMENTS = "SUPPLEMENTS"
    COMPLEMENTS = "COMPLEMENTS"


# ---------------------------------------------------------------------------
# Derived helpers
# ---------------------------------------------------------------------------

#: Edge types that are semantically bidirectional (§8, invariant 24).
BIDIRECTIONAL_EDGE_TYPES: frozenset[DKGEdgeType] = frozenset({
    DKGEdgeType.CONSISTENCY,
    DKGEdgeType.CONFLICTS,
    DKGEdgeType.CONFUSABLE_WITH,
    DKGEdgeType.CONVENTION_CONFLICTS,
    DKGEdgeType.COMPETES_WITH,
    DKGEdgeType.DOMAIN_OVERLAPS,
    DKGEdgeType.CONFLICTS_WITH,
})
