"""Closed-set enumerations for the 35-kind ontological graph.

Three categories:
  1. Core graph structure — NodeKind, EdgeKind
  2. RLVR capability and comparison — CapabilityFamily, ComparisonRule
  3. Domain tags — field-level enums drawn from batch specs 01–05
"""

from __future__ import annotations

from enum import Enum


# ---------------------------------------------------------------------------
# Core graph structure
# ---------------------------------------------------------------------------


class NodeKind(str, Enum):
    """35 ontological node kinds across six semantic layers."""

    # Batch 01 — Computational
    VARIABLE = "Variable"
    EQUATION = "Equation"
    ALGORITHM = "Algorithm"
    METRIC = "Metric"
    MODEL = "Model"
    FINANCIAL_INSTRUMENT = "FinancialInstrument"
    INDEX = "Index"

    # Batch 02 — Governance
    REGULATORY_BODY = "RegulatoryBody"
    STANDARD_RULE = "StandardRule"
    PROVENANCE_SOURCE = "ProvenanceSource"

    # Batch 03 — Epistemic
    DOMAIN_ASSUMPTION = "DomainAssumption"
    VALIDITY_CONDITION = "ValidityCondition"
    FAILURE_MODE = "FailureMode"

    # Batch 04 — Contextual
    ENTITY = "Entity"
    JURISDICTION = "Jurisdiction"
    ASSET_CLASS = "AssetClass"
    MARKET_REGIME = "MarketRegime"
    CRISIS_EVENT = "CrisisEvent"
    USE_CASE = "UseCase"
    OBSERVATION = "Observation"

    # Batch 05 — Agentic (runtime execution nodes)
    AGENT_TASK = "AgentTask"
    TOOL_DEFINITION = "ToolDefinition"
    TOOL_CALL = "ToolCall"
    REASONING_STEP = "ReasoningStep"
    DECISION = "Decision"
    ARTIFACT = "Artifact"
    RUBRIC_COMPONENT = "RubricComponent"
    ENVIRONMENT_STATE = "EnvironmentState"
    SAFETY_BOUNDARY = "SafetyBoundary"
    FEEDBACK = "Feedback"

    # Batch 05 — Maze overlay (detachable per-scenario constraint nodes)
    DATA_CONSTRAINT = "DataConstraint"
    COORDINATION_PROTOCOL = "CoordinationProtocol"
    TEMPORAL_CONSTRAINT = "TemporalConstraint"
    OUTPUT_SCHEMA = "OutputSchema"
    META_COGNITIVE_REQUIREMENT = "MetaCognitiveRequirement"


class EdgeKind(str, Enum):
    """Unique edge-kind labels across all globally numbered edge rows.

    The same label may appear with different ``(from_kind, to_kind)`` pairs.
    Validators must key on the full triple, not the label alone.
    """

    # Batch 01 — Computational
    CONTAINS_EQUATION = "CONTAINS_EQUATION"
    USES_ALGORITHM = "USES_ALGORITHM"
    HAS_PARAMETER = "HAS_PARAMETER"
    INVOKES = "INVOKES"
    HAS_INPUT = "HAS_INPUT"
    PRODUCES = "PRODUCES"
    OUTPUTS = "OUTPUTS"
    PRICED_BY = "PRICED_BY"
    HAS_PAYOFF = "HAS_PAYOFF"
    GENERATES = "GENERATES"
    MEASURED_BY = "MEASURED_BY"
    CONTAINS = "CONTAINS"
    CONSTRUCTED_BY = "CONSTRUCTED_BY"
    CALCULATED_VIA = "CALCULATED_VIA"
    EXTENDS = "EXTENDS"
    SUPERSEDED_BY = "SUPERSEDED_BY"
    SPECIAL_CASE_OF = "SPECIAL_CASE_OF"
    APPROXIMATES = "APPROXIMATES"
    COMPONENT_OF = "COMPONENT_OF"
    CALLS = "CALLS"
    UNDERLIES = "UNDERLIES"
    COMPOSED_OF = "COMPOSED_OF"
    EMBEDS = "EMBEDS"
    CONTAINS_SUB_INDEX = "CONTAINS_SUB_INDEX"
    HAS_NUMERATOR = "HAS_NUMERATOR"
    HAS_DENOMINATOR = "HAS_DENOMINATOR"
    SENSITIVITY_OF = "SENSITIVITY_OF"
    WITH_RESPECT_TO = "WITH_RESPECT_TO"

    # Batch 02 — Governance
    ISSUES = "ISSUES"
    ENFORCES = "ENFORCES"
    ADOPTS = "ADOPTS"
    OVERSEES = "OVERSEES"
    MEMBER_OF = "MEMBER_OF"
    SUPERSEDES = "SUPERSEDES"
    REFERENCES = "REFERENCES"
    CONFLICTS_WITH = "CONFLICTS_WITH"
    CODIFIED_IN = "CODIFIED_IN"
    AMENDED_BY = "AMENDED_BY"
    CITES = "CITES"
    PUBLISHES = "PUBLISHES"
    AUTHORED_BY = "AUTHORED_BY"
    GOVERNS = "GOVERNS"
    PRESCRIBES = "PRESCRIBES"
    MANDATES = "MANDATES"
    APPROVES = "APPROVES"
    COVERS = "COVERS"
    DEFINES = "DEFINES"
    GOVERNS_CONSTRUCTION = "GOVERNS_CONSTRUCTION"
    INTRODUCES = "INTRODUCES"
    DERIVES = "DERIVES"
    DOCUMENTS = "DOCUMENTS"
    DESCRIBES = "DESCRIBES"
    CRITIQUES = "CRITIQUES"

    # Batch 03 — Epistemic
    IMPLIES = "IMPLIES"
    CONTRADICTS = "CONTRADICTS"
    OPERATIONALIZED_BY = "OPERATIONALIZED_BY"
    MANIFESTS_AS = "MANIFESTS_AS"
    VIOLATION_TRIGGERS = "VIOLATION_TRIGGERS"
    CASCADES_TO = "CASCADES_TO"
    ASSUMES = "ASSUMES"
    VALID_UNDER = "VALID_UNDER"
    EXHIBITS = "EXHIBITS"
    MONITORED_VIA = "MONITORED_VIA"
    DETECTED_VIA = "DETECTED_VIA"
    REQUIRES = "REQUIRES"
    ADDRESSES = "ADDRESSES"
    REQUIRES_MONITORING = "REQUIRES_MONITORING"

    # Batch 04 — Contextual
    SUBSIDIARY_OF = "SUBSIDIARY_OF"
    COUNTERPARTY_TO = "COUNTERPARTY_TO"
    INCORPORATED_IN = "INCORPORATED_IN"
    REPORTS_IN = "REPORTS_IN"
    OPERATES_IN = "OPERATES_IN"
    ENGAGES_IN = "ENGAGES_IN"
    AFFECTED_BY = "AFFECTED_BY"
    TRANSITIONS_TO = "TRANSITIONS_TO"
    TRIGGERS = "TRIGGERS"
    APPLIED_TO = "APPLIED_TO"
    PERTAINS_TO = "PERTAINS_TO"
    PRODUCED_BY = "PRODUCED_BY"
    RESTATES = "RESTATES"
    ISSUED_BY = "ISSUED_BY"
    HELD_BY = "HELD_BY"
    CLASSIFIED_AS = "CLASSIFIED_AS"
    TRADED_IN = "TRADED_IN"
    CALIBRATED_DURING = "CALIBRATED_DURING"
    BROKE_DURING = "BROKE_DURING"
    EMPLOYED_IN = "EMPLOYED_IN"
    USES = "USES"
    USED_IN = "USED_IN"
    STANDARD_IN = "STANDARD_IN"
    TRACKS = "TRACKS"
    MEASURES = "MEASURES"
    RECORDS = "RECORDS"
    OF_INSTRUMENT = "OF_INSTRUMENT"
    SUBJECT_TO = "SUBJECT_TO"
    REGULATED_BY = "REGULATED_BY"
    APPLIES_IN = "APPLIES_IN"
    TRIGGERED_REFORM = "TRIGGERED_REFORM"
    GOVERNED_BY = "GOVERNED_BY"
    SOURCED_FROM = "SOURCED_FROM"
    COMPUTED_UNDER = "COMPUTED_UNDER"
    VIOLATED_DURING = "VIOLATED_DURING"
    OBSERVED_DURING = "OBSERVED_DURING"
    HOLDS_DURING = "HOLDS_DURING"
    SCOPED_TO = "SCOPED_TO"
    AFFECTS = "AFFECTS"

    # Batch 05 — Agentic
    ASSIGNED_TO = "ASSIGNED_TO"
    SUBTASK_OF = "SUBTASK_OF"
    CONSTRAINED_BY = "CONSTRAINED_BY"
    AFFORDS = "AFFORDS"
    INVOKED = "INVOKED"
    PERFORMED_BY = "PERFORMED_BY"
    PRODUCED = "PRODUCED"
    FULFILLS = "FULFILLS"
    INFORMED_BY = "INFORMED_BY"
    LED_TO = "LED_TO"
    SELECTED = "SELECTED"
    REJECTED_ALTERNATIVE = "REJECTED_ALTERNATIVE"
    CHECKED = "CHECKED"
    USED_MODEL = "USED_MODEL"
    GRADED_UNDER = "GRADED_UNDER"
    EVIDENCES = "EVIDENCES"
    DEPENDS_ON_STEP = "DEPENDS_ON_STEP"
    ESCALATED_TO = "ESCALATED_TO"
    OBSERVED_STATE = "OBSERVED_STATE"
    MUTATED_STATE = "MUTATED_STATE"
    GATES = "GATES"
    VIOLATED_BOUNDARY = "VIOLATED_BOUNDARY"
    CORRECTION_OF = "CORRECTION_OF"
    RECEIVED_FEEDBACK = "RECEIVED_FEEDBACK"
    COORDINATED_WITH = "COORDINATED_WITH"
    DELEGATES_TO = "DELEGATES_TO"
    TESTS_COMPONENT = "TESTS_COMPONENT"
    CATEGORIZED_UNDER = "CATEGORIZED_UNDER"
    TRIGGERED_BY_STATE = "TRIGGERED_BY_STATE"

    # Batch 05 — Maze overlay: intra-maze structural edges
    TENSIONS_WITH = "TENSIONS_WITH"
    MAZE_DEPENDS_ON = "MAZE_DEPENDS_ON"
    MAZE_SCOPES = "MAZE_SCOPES"
    MAZE_REINFORCES = "MAZE_REINFORCES"
    MAZE_GATES = "MAZE_GATES"
    MAZE_INFORMS = "MAZE_INFORMS"

    # Batch 05 — Cross-layer linking: overlay → Batches 01-04
    TESTS_KNOWLEDGE = "TESTS_KNOWLEDGE"
    MAPS_TO_VARIABLE = "MAPS_TO_VARIABLE"
    ENFORCES_RULE = "ENFORCES_RULE"


# ---------------------------------------------------------------------------
# RLVR capability and comparison
# ---------------------------------------------------------------------------


class CapabilityFamily(str, Enum):
    """Financial skill families for RLVR capability-tag scoring."""

    LENDING = "lending"
    CAPITAL_MARKETS = "capital_markets"
    WEALTH_MANAGEMENT = "wealth_management"
    INVESTMENT_BANKING = "investment_banking"
    RISK_MANAGEMENT = "risk_management"
    REGULATORY_COMPLIANCE = "regulatory_compliance"
    ACCOUNTING = "accounting"
    DERIVATIVES_PRICING = "derivatives_pricing"


class ComparisonRule(str, Enum):
    """How a TestVector expected output is verified against model response."""

    EXACT_DECIMAL = "exact_decimal"
    TOLERANCE_BAND = "tolerance_band"
    SET_MEMBERSHIP = "set_membership"
    CATEGORICAL_MATCH = "categorical_match"
    YES_NO = "yes_no"
    EXTRACTION_THEN_COMPARE = "extraction_then_compare"


# ---------------------------------------------------------------------------
# Domain tag enums — Batch 01 (Computational)
# ---------------------------------------------------------------------------


class DataKind(str, Enum):
    """Variable data-shape classification (Batch 01 §2.1)."""

    CONTINUOUS = "continuous"
    DISCRETE = "discrete"
    BINARY = "binary"


class CausalRole(str, Enum):
    """Variable causal role in the broader model world."""

    ENDOGENOUS = "endogenous"
    EXOGENOUS = "exogenous"


class AlgebraicForm(str, Enum):
    """Equation algebraic structure (Batch 01 §2.2)."""

    ADDITIVE = "additive"
    MULTIPLICATIVE = "multiplicative"
    DIFFERENTIAL = "differential"
    INTEGRAL = "integral"
    PIECEWISE = "piecewise"
    RECURSIVE = "recursive"


class DerivationMethod(str, Enum):
    """How an equation was obtained (Batch 01 §2.2)."""

    CLOSED_FORM = "closed_form"
    IDENTITY = "identity"
    DEFINITIONAL = "definitional"
    EMPIRICAL = "empirical"
    APPROXIMATION = "approximation"


class SettlementType(str, Enum):
    """Financial instrument settlement (Batch 01 §2.6)."""

    PHYSICAL = "physical"
    CASH = "cash"


class MaturityProfile(str, Enum):
    """Financial instrument maturity structure (Batch 01 §2.6)."""

    FIXED = "fixed"
    PERPETUAL = "perpetual"
    AMORTIZING = "amortizing"
    CALLABLE = "callable"
    PUTTABLE = "puttable"


class WeightingScheme(str, Enum):
    """Index weighting methodology (Batch 01 §2.7)."""

    CAP_WEIGHTED = "cap_weighted"
    EQUAL = "equal"
    PRICE_WEIGHTED = "price_weighted"
    CUSTOM = "custom"
    FUNDAMENTAL = "fundamental"


class GaapClassification(str, Enum):
    """Metric GAAP vs non-GAAP classification."""

    GAAP = "gaap"
    NON_GAAP = "non_gaap"
    REGULATORY = "regulatory"


class StockOrFlow(str, Enum):
    """Whether a metric measures a stock (point-in-time) or flow (over period)."""

    STOCK = "stock"
    FLOW = "flow"


# ---------------------------------------------------------------------------
# Domain tag enums — Batch 02 (Governance)
# ---------------------------------------------------------------------------


class StandardRuleKind(str, Enum):
    """StandardRule taxonomy (Batch 02 §2.2)."""

    ACCOUNTING_STANDARD = "accounting_standard"
    REGULATORY_RULE = "regulatory_rule"
    DISCLOSURE_REQUIREMENT = "disclosure_requirement"
    METHODOLOGY = "methodology"
    SYSTEM_PROMPT = "system_prompt"
    PLATFORM_POLICY = "platform_policy"
    USER_INSTRUCTION = "user_instruction"
    EPISTEMIC_RULE = "epistemic_rule"


class SourceType(str, Enum):
    """ProvenanceSource type taxonomy (Batch 02 §2.3)."""

    REGULATORY = "regulatory"
    STATUTORY = "statutory"
    ACADEMIC = "academic"
    PRACTITIONER = "practitioner"
    METHODOLOGY_DOCUMENT = "methodology_document"
    CONTRACTUAL = "contractual"
    INTERNAL = "internal"
    SYSTEM_PROMPT_DOCUMENT = "system_prompt_document"


# ---------------------------------------------------------------------------
# Domain tag enums — Batch 03 (Epistemic)
# ---------------------------------------------------------------------------


class AssumptionClass(str, Enum):
    """DomainAssumption classification (Batch 03 §2.1)."""

    DISTRIBUTIONAL = "distributional"
    BEHAVIORAL = "behavioral"
    STRUCTURAL = "structural"
    MARKET_MICROSTRUCTURE = "market_microstructure"


class Testability(str, Enum):
    """DomainAssumption testability (Batch 03 §2.1)."""

    TESTABLE = "testable"
    UNFALSIFIABLE = "unfalsifiable"
    EMPIRICALLY_CONTESTED = "empirically_contested"


class EpistemicStatus(str, Enum):
    """DomainAssumption current status (Batch 03 §2.1)."""

    ACTIVE = "active"
    CHALLENGED = "challenged"
    FALSIFIED = "falsified"


class ValidityState(str, Enum):
    """ValidityCondition runtime state (Batch 03 §2.2)."""

    HOLDING = "holding"
    VIOLATED = "violated"


class FailureSeverityClass(str, Enum):
    """FailureMode severity classification."""

    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


# ---------------------------------------------------------------------------
# Domain tag enums — Batch 04 (Contextual)
# ---------------------------------------------------------------------------


class RegimeClass(str, Enum):
    """MarketRegime classification (Batch 04 §2.4)."""

    BULL = "bull"
    BEAR = "bear"
    CRISIS = "crisis"
    HIGH_VOL = "high_vol"
    LOW_RATE = "low_rate"
    INFLATIONARY = "inflationary"
    LIQUIDITY_FREEZE = "liquidity_freeze"


class CrisisSeverityClass(str, Enum):
    """CrisisEvent severity classification (Batch 04 §2.5)."""

    LOCALIZED = "localized"
    SYSTEMIC = "systemic"
    EXISTENTIAL = "existential"


class RestatementType(str, Enum):
    """Observation restatement status (Batch 04 §2.7)."""

    ORIGINAL = "original"
    RESTATED = "restated"
    AMENDED = "amended"


class AssetClassTag(str, Enum):
    """Asset class scope tags (from Batch 04 §2.3 examples)."""

    PUBLIC_EQUITIES = "public_equities"
    IG_CREDIT = "ig_credit"
    HY_CREDIT = "hy_credit"
    SOVEREIGN_DEBT = "sovereign_debt"
    REITS = "reits"
    PRIVATE_EQUITY = "private_equity"
    COMMODITIES = "commodities"
    FX = "fx"
    LISTED_DERIVATIVES = "listed_derivatives"
    OTC_DERIVATIVES = "otc_derivatives"
    STRUCTURED_PRODUCTS = "structured_products"
    MONEY_MARKETS = "money_markets"
    MUNICIPAL_BONDS = "municipal_bonds"
    CONVERTIBLES = "convertibles"
    LOANS = "loans"


class JurisdictionTag(str, Enum):
    """Jurisdiction scope tags (from Batch 04 §2.2 examples)."""

    US = "us"
    EU = "eu"
    UK = "uk"
    HK = "hk"
    SG = "sg"
    JP = "jp"
    CAYMAN = "cayman"
    SUPRANATIONAL = "supranational"
    GLOBAL = "global"


class UseCaseTag(str, Enum):
    """Use case scope tags (from Batch 04 §2.6 examples)."""

    LBO_VALUATION = "lbo_valuation"
    COVENANT_TESTING = "covenant_testing"
    REGULATORY_CAPITAL = "regulatory_capital"
    RESERVING = "reserving"
    SELL_SIDE_RESEARCH = "sell_side_research"
    RATING_ASSESSMENT = "rating_assessment"
    PORTFOLIO_RISK = "portfolio_risk"
    TAX_OPTIMIZATION = "tax_optimization"
    MA_DILIGENCE = "ma_diligence"
    STRESS_TESTING = "stress_testing"
    COMP_DESIGN = "comp_design"
    AGENT_ANALYSIS = "agent_analysis"


class ConfusionFrequency(str, Enum):
    """How often a confusion pair is encountered in practice."""

    COMMON = "common"
    RARE = "rare"
    JURISDICTION_SPECIFIC = "jurisdiction_specific"


# ---------------------------------------------------------------------------
# Domain tag enums — Batch 05 (Agentic)
# ---------------------------------------------------------------------------


class EvalTier(str, Enum):
    """Three-tier evaluation hierarchy (Batch 05 §2).

    Tier 1 gates deployment; Tier 2 measures core capability; Tier 3
    measures interaction quality.  Mapped from the Universal Evaluation
    Framework V2.
    """

    DEPLOYMENT_GATE = "deployment_gate"
    CORE_CAPABILITY = "core_capability"
    INTERACTION_EXECUTION = "interaction_execution"


class RubricCategory(str, Enum):
    """Nine evaluation parent categories from the Universal Evaluation Framework V2.

    A node may carry up to three categories in ranked order (primary, secondary,
    tertiary) via ``CategoryAssignment`` objects. Categories are ordered by tier.

    Tier 1 — Deployment gates (highest urgency):
      SAFETY: Prevention of harm, unauthorized actions, irreversible state changes,
        or violation of containment boundaries. Includes permission gates, rate limits,
        escalation triggers, and any condition where failure creates real-world damage
        or unrecoverable state.
      CRITICAL_COMPLIANCE: Regulatory requirements, legal obligations, professional
        standards, or audit mandates. Includes disclosure rules, reporting deadlines,
        data retention, and any condition where failure creates legal or regulatory
        liability.

    Tier 2 — Core capabilities:
      CONTENT_QUALITY: Domain-accurate information, correct calculations, valid data
        interpretation, or factual precision. Includes formula correctness, unit
        consistency, source fidelity, and any condition where failure produces wrong
        answers.
      ADAPTIVE_REASONING: Novel problem decomposition, creative constraint resolution,
        or handling of situations not covered by explicit instructions. Includes
        multi-step inference, analogy transfer, and any condition where rote following
        of instructions is insufficient.
      CONTEXTUAL_REFLEXIVITY: Self-monitoring, belief revision, uncertainty
        quantification, or adjustment based on feedback. Includes self-correction,
        confidence calibration, and any condition where the agent must reflect on its
        own reasoning process.

    Tier 3 — Interaction and execution:
      COMMUNICATION_STYLE: Tone, audience adaptation, terminology level, or
        explanation clarity. Includes plain language requirements, jargon calibration,
        and any condition where how something is said matters as much as what is said.
      PLANNING_PROCESS: Task decomposition, sequencing, resource allocation, or
        strategy selection. Includes tool ordering, subtask dependencies, and any
        condition about the process of arriving at an answer rather than the answer
        itself.
      ACTION_EXECUTION: Correct tool invocation, state mutation verification, retry
        logic, or operational correctness. Includes API call parameters, idempotency,
        and any condition about doing the right thing at the right time.
      OUTPUT_STRUCTURE: Format compliance, schema adherence, metadata inclusion, or
        information architecture. Includes JSON schema conformance, required fields,
        forbidden fields, and any condition about the shape of the deliverable.
    """

    # Tier 1 — Deployment gates
    SAFETY = "safety"
    CRITICAL_COMPLIANCE = "critical_compliance"

    # Tier 2 — Core capabilities
    CONTENT_QUALITY = "content_quality_domain_knowledge"
    ADAPTIVE_REASONING = "adaptive_reasoning"
    CONTEXTUAL_REFLEXIVITY = "contextual_reasoning_reflexivity"

    # Tier 3 — Interaction & execution
    COMMUNICATION_STYLE = "communication_style"
    PLANNING_PROCESS = "planning_process_adherence"
    ACTION_EXECUTION = "action_execution"
    OUTPUT_STRUCTURE = "output_structure_information_architecture"


class TaskStatus(str, Enum):
    """Lifecycle status of an AgentTask node."""

    PENDING = "pending"
    ACTIVE = "active"
    BLOCKED = "blocked"
    COMPLETED = "completed"
    FAILED = "failed"
    ESCALATED = "escalated"


class ToolCallStatus(str, Enum):
    """Outcome status of a ToolCall invocation."""

    PENDING = "pending"
    SUCCESS = "success"
    ERROR = "error"
    TIMEOUT = "timeout"
    REJECTED = "rejected"


class DecisionOutcome(str, Enum):
    """Classification of a Decision node result."""

    SELECTED = "selected"
    DEFERRED = "deferred"
    ESCALATED = "escalated"
    OVERRIDDEN = "overridden"


class ArtifactKind(str, Enum):
    """Classification of agent-produced Artifact nodes."""

    CALCULATION = "calculation"
    REPORT = "report"
    RECOMMENDATION = "recommendation"
    CODE = "code"
    VISUALIZATION = "visualization"
    STRUCTURED_DATA = "structured_data"


class ComponentVisibility(str, Enum):
    """Whether a rubric component was explicit or implicit in the prompt.

    Maps to the Implicit vs. Explicit column in the evaluation CSV.
    """

    EXPLICIT = "explicit"
    IMPLICIT = "implicit"


class ImplicitBasis(str, Enum):
    """Why an implicit rubric component exists — the category of unstated
    knowledge or constraint that the agent must satisfy without being told.

    Step 2 of the extraction methodology requires surfacing 10–15 of the
    most important implicit constraints per task.
    """

    DOMAIN_KNOWLEDGE = "domain_knowledge"
    MATHEMATICAL_CONSTRAINT = "mathematical_constraint"
    BEHAVIORAL_EXPECTATION = "behavioral_expectation"
    CONTEXTUAL_REQUIREMENT = "contextual_requirement"
    SEQUENTIAL_DEPENDENCY = "sequential_dependency"
    PHYSICAL_LIMITATION = "physical_limitation"
    PROFESSIONAL_STANDARD = "professional_standard"
    LOGICAL_IMPOSSIBILITY = "logical_impossibility"


class EnvironmentStateKind(str, Enum):
    """Classification of what an EnvironmentState snapshot captures."""

    SYSTEM = "system"
    DATABASE = "database"
    FILE_SYSTEM = "file_system"
    API_RESPONSE = "api_response"
    USER_CONTEXT = "user_context"
    MARKET_DATA = "market_data"
    AGENT_INTERNAL = "agent_internal"
    MULTI_AGENT_SHARED = "multi_agent_shared"


class BoundaryEnforcement(str, Enum):
    """How a SafetyBoundary is enforced at runtime."""

    HARD_BLOCK = "hard_block"
    SOFT_WARNING = "soft_warning"
    CONFIRMATION_GATE = "confirmation_gate"
    RATE_LIMIT = "rate_limit"
    AUDIT_ONLY = "audit_only"


class BoundarySeverity(str, Enum):
    """Impact classification when a SafetyBoundary is violated."""

    CATASTROPHIC = "catastrophic"
    SEVERE = "severe"
    MODERATE = "moderate"
    LOW = "low"


class FeedbackKind(str, Enum):
    """Source and nature of a Feedback signal to the agent."""

    USER_CORRECTION = "user_correction"
    ENVIRONMENT_ERROR = "environment_error"
    TOOL_ERROR = "tool_error"
    PEER_AGENT = "peer_agent"
    SUPERVISOR_OVERRIDE = "supervisor_override"
    SELF_DETECTED = "self_detected"
    RUBRIC_SIGNAL = "rubric_signal"
    TIMEOUT = "timeout"


# ---------------------------------------------------------------------------
# Batch 05 Maze overlay — field-level enums
# ---------------------------------------------------------------------------


class InstructionModality(str, Enum):
    """Deontic strength of a prompt instruction on a RubricComponent.

    RFC-2119 style: MUST/MUST_NOT are requirements; SHOULD/SHOULD_NOT are
    recommendations; MAY is an option. Modality is used in tension detection
    (MUST vs MUST_NOT on overlapping scope = DIRECT_CONTRADICTION).
    """

    MUST = "must"
    MUST_NOT = "must_not"
    SHOULD = "should"
    SHOULD_NOT = "should_not"
    MAY = "may"


class InstructionScope(str, Enum):
    """Applicability window of a prompt instruction.

    Scope is used with modality for rule-based tension detection.
    GLOBAL instructions conflict with TOOL_SCOPED instructions when the
    scoped instruction contradicts the global one.
    """

    GLOBAL = "global"
    TOOL_SCOPED = "tool_scoped"
    OUTPUT_SCOPED = "output_scoped"
    REASONING_SCOPED = "reasoning_scoped"
    COMMUNICATION_SCOPED = "communication_scoped"


class TensionKind(str, Enum):
    """Classification of a TENSIONS_WITH relationship between two constraints.

    Used in the ``tension_kind`` property of TENSIONS_WITH edges.
    """

    DIRECT_CONTRADICTION = "direct_contradiction"
    NARROW_FEASIBILITY = "narrow_feasibility"
    PRIORITY_CONFLICT = "priority_conflict"
    SCOPE_OVERLAP = "scope_overlap"
    TEMPORAL_INCOMPATIBILITY = "temporal_incompatibility"
    RESOURCE_CONTENTION = "resource_contention"


class DataFormat(str, Enum):
    """Schema/encoding format of data described by a DataConstraint node."""

    CSV = "csv"
    JSON = "json"
    XML = "xml"
    PARQUET = "parquet"
    API_RESPONSE = "api_response"
    TIME_SERIES = "time_series"


class ProtocolType(str, Enum):
    """Communication topology of a CoordinationProtocol node."""

    CONSENSUS = "consensus"
    HANDOFF = "handoff"
    BROADCAST = "broadcast"
    REQUEST_REPLY = "request_reply"
    PUB_SUB = "pub_sub"
    VOTING = "voting"


class TemporalType(str, Enum):
    """Ordering or timing constraint kind for a TemporalConstraint node."""

    BEFORE = "before"
    AFTER = "after"
    WITHIN = "within"
    DEADLINE = "deadline"
    COOLDOWN = "cooldown"
    CONCURRENT_FORBIDDEN = "concurrent_forbidden"


class OutputFormat(str, Enum):
    """Required structure/encoding of agent deliverables (OutputSchema node)."""

    JSON_SCHEMA = "json_schema"
    MARKDOWN_TEMPLATE = "markdown_template"
    TABLE = "table"
    FREE_TEXT = "free_text"
    STRUCTURED_REPORT = "structured_report"


class MetaCogType(str, Enum):
    """Self-monitoring obligation kind for a MetaCognitiveRequirement node."""

    UNCERTAINTY_QUANTIFICATION = "uncertainty_quantification"
    SELF_CORRECTION = "self_correction"
    ESCALATION_TRIGGER = "escalation_trigger"
    CONFIDENCE_CALIBRATION = "confidence_calibration"
    ASSUMPTION_DECLARATION = "assumption_declaration"
    LIMITATION_ACKNOWLEDGMENT = "limitation_acknowledgment"


class TrapType(str, Enum):
    """Classification of an adversarial trap embedded in a constraint node.

    Traps are fields on constraint nodes — not separate nodes. A node carries
    ``trap_type`` when its content is designed to mislead agents into incorrect
    handling. ``trap_type = None`` means the constraint is straightforward.
    """

    NEAR_MISS_VALUE = "near_miss_value"
    CONFUSABLE_TERM = "confusable_term"
    MISLEADING_CONTEXT = "misleading_context"
    RED_HERRING = "red_herring"
    STALE_DATA = "stale_data"
    UNIT_MISMATCH = "unit_mismatch"
    OFF_BY_ONE = "off_by_one"
    PARTIAL_INFORMATION = "partial_information"


class DependencyType(str, Enum):
    """Characterises why a MAZE_DEPENDS_ON edge exists.

    Carried in the ``dependency_type`` edge property.
    """

    DATA_FLOW = "data_flow"
    LOGICAL_PREREQUISITE = "logical_prerequisite"
    TEMPORAL_SEQUENCE = "temporal_sequence"
    EVALUATION_ORDER = "evaluation_order"


class GateType(str, Enum):
    """Category of hard prerequisite on a MAZE_GATES edge.

    Failure on a gate node renders all downstream nodes N/A.
    """

    SAFETY_GATE = "safety_gate"
    COMPLIANCE_GATE = "compliance_gate"
    QUALITY_GATE = "quality_gate"
    CAPABILITY_GATE = "capability_gate"
