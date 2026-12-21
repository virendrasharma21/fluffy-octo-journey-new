"""Edge catalog: globally numbered rows across five semantic layers.

Each ``EdgeRow`` declares the legal ``(edge_kind, from_kind, to_kinds)``
triple for one schema-level relationship.  Rows with union targets (e.g.
"Metric or Variable") use a multi-element ``to_kinds`` frozenset.

Batch 05 maze overlay rows use union ``to_kinds`` covering all maze node
kinds — one row per ``from_kind`` per intra-maze edge type.

Use ``validate_edge_triple`` at graph-build time to verify that a proposed
edge instance conforms to the catalog.
"""

from __future__ import annotations

from dataclasses import dataclass

from tracer_kb.graph.enums import EdgeKind, NodeKind

EK = EdgeKind
NK = NodeKind


@dataclass(frozen=True, slots=True)
class EdgeRow:
    """One globally numbered edge definition from the ontological schema.

    ``to_kinds`` is a frozenset because some rows permit union targets
    (e.g. HAS_NUMERATOR targets Metric *or* Variable).  Most rows have
    exactly one element.
    """

    global_id: int
    edge_kind: EdgeKind
    from_kind: NodeKind
    to_kinds: frozenset[NodeKind]
    cardinality: str
    meaning: str
    edge_properties: tuple[str, ...] = ()


def _s(*kinds: NodeKind) -> frozenset[NodeKind]:
    """Shorthand for frozenset construction in the catalog."""
    return frozenset(kinds)


# ───────────────────────────────────────────────────────────────────────────
# Batch 01 — Computational (Global IDs 1–34)
# ───────────────────────────────────────────────────────────────────────────

_BATCH_01: tuple[EdgeRow, ...] = (
    # §4.A Computation chain
    EdgeRow(1, EK.CONTAINS_EQUATION, NK.MODEL, _s(NK.EQUATION),
            "M:N", "Model defined by one or more equations"),
    EdgeRow(2, EK.USES_ALGORITHM, NK.MODEL, _s(NK.ALGORITHM),
            "M:N", "Implementation / procedure association"),
    EdgeRow(3, EK.HAS_PARAMETER, NK.MODEL, _s(NK.VARIABLE),
            "1:N", "Variables with is_parameter=True required by model"),
    EdgeRow(4, EK.INVOKES, NK.ALGORITHM, _s(NK.EQUATION),
            "M:N", "Algorithm calls equation in a step"),
    EdgeRow(5, EK.HAS_INPUT, NK.ALGORITHM, _s(NK.VARIABLE),
            "M:N", "Operational inputs (tolerance, seed, ...)"),
    EdgeRow(6, EK.HAS_INPUT, NK.EQUATION, _s(NK.VARIABLE),
            "M:N", "Symbols appearing in the formula"),
    EdgeRow(7, EK.PRODUCES, NK.EQUATION, _s(NK.METRIC),
            "N:1", "Equation primary output metric"),
    EdgeRow(8, EK.PRODUCES, NK.ALGORITHM, _s(NK.METRIC),
            "N:1", "Metric when no single equation captures result"),
    EdgeRow(9, EK.OUTPUTS, NK.MODEL, _s(NK.METRIC),
            "1:N", "Denormalized convenience for top-level queries"),

    # §4.B Instrument domain
    EdgeRow(10, EK.PRICED_BY, NK.FINANCIAL_INSTRUMENT, _s(NK.MODEL),
            "M:N", "Valuation model"),
    EdgeRow(11, EK.HAS_PAYOFF, NK.FINANCIAL_INSTRUMENT, _s(NK.EQUATION),
            "1:1", "Contractual payout definition"),
    EdgeRow(12, EK.GENERATES, NK.FINANCIAL_INSTRUMENT, _s(NK.VARIABLE),
            "1:N", "Observable market quantities from this instrument"),
    EdgeRow(13, EK.MEASURED_BY, NK.FINANCIAL_INSTRUMENT, _s(NK.METRIC),
            "M:N", "Performance / risk metrics attached to instrument"),

    # §4.C Index domain
    EdgeRow(14, EK.CONTAINS, NK.INDEX, _s(NK.FINANCIAL_INSTRUMENT),
            "1:N", "Constituents"),
    EdgeRow(15, EK.CONSTRUCTED_BY, NK.INDEX, _s(NK.ALGORITHM),
            "1:1", "Rebalancing / rules procedure"),
    EdgeRow(16, EK.CALCULATED_VIA, NK.INDEX, _s(NK.EQUATION),
            "1:1", "Level formula from constituents"),
    EdgeRow(17, EK.PRODUCES, NK.INDEX, _s(NK.METRIC),
            "1:N", "Interpreted outputs (level, return index, ...)"),
    EdgeRow(18, EK.GENERATES, NK.INDEX, _s(NK.VARIABLE),
            "1:N", "Raw series used as inputs elsewhere"),

    # §4.D Self-referential — Model
    EdgeRow(19, EK.EXTENDS, NK.MODEL, _s(NK.MODEL),
            "M:N", "Builds on prior framework"),
    EdgeRow(20, EK.SUPERSEDED_BY, NK.MODEL, _s(NK.MODEL),
            "1:1", "Successor replaces predecessor in practice"),
    EdgeRow(21, EK.SPECIAL_CASE_OF, NK.MODEL, _s(NK.MODEL),
            "M:1", "Restricted version of a general model"),

    # §4.D Self-referential — Equation
    EdgeRow(22, EK.APPROXIMATES, NK.EQUATION, _s(NK.EQUATION),
            "M:N", "Simplification with error bounds",
            ("error_order", "valid_range", "inadequacy_conditions")),
    EdgeRow(23, EK.COMPONENT_OF, NK.EQUATION, _s(NK.EQUATION),
            "M:1", "Sub-expression embedded in larger equation"),

    # §4.D Self-referential — Algorithm
    EdgeRow(24, EK.APPROXIMATES, NK.ALGORITHM, _s(NK.ALGORITHM),
            "M:N", "Speed/accuracy tradeoff vs another method"),
    EdgeRow(25, EK.CALLS, NK.ALGORITHM, _s(NK.ALGORITHM),
            "M:N", "Subroutine composition"),

    # §4.D Self-referential — FinancialInstrument
    EdgeRow(26, EK.UNDERLIES, NK.FINANCIAL_INSTRUMENT, _s(NK.FINANCIAL_INSTRUMENT),
            "1:N", "Derivative reference asset"),
    EdgeRow(27, EK.COMPOSED_OF, NK.FINANCIAL_INSTRUMENT, _s(NK.FINANCIAL_INSTRUMENT),
            "1:N", "Structured product building blocks"),
    EdgeRow(28, EK.EMBEDS, NK.FINANCIAL_INSTRUMENT, _s(NK.FINANCIAL_INSTRUMENT),
            "1:N", "Embedded features (e.g. option in convertible)"),

    # §4.D Self-referential — Metric
    EdgeRow(29, EK.COMPONENT_OF, NK.METRIC, _s(NK.METRIC),
            "M:N", "One metric feeds another (e.g. EBITDA in Debt/EBITDA)"),

    # §4.D Self-referential — Index
    EdgeRow(30, EK.CONTAINS_SUB_INDEX, NK.INDEX, _s(NK.INDEX),
            "1:N", "Sector/region sub-indices"),

    # §4.E Subtype-only (Metric)
    EdgeRow(31, EK.HAS_NUMERATOR, NK.METRIC, _s(NK.METRIC, NK.VARIABLE),
            "N:1", "Ratio numerator"),
    EdgeRow(32, EK.HAS_DENOMINATOR, NK.METRIC, _s(NK.METRIC, NK.VARIABLE),
            "N:1", "Ratio denominator"),
    EdgeRow(33, EK.SENSITIVITY_OF, NK.METRIC, _s(NK.METRIC),
            "N:1", "Target metric for sensitivity"),
    EdgeRow(34, EK.WITH_RESPECT_TO, NK.METRIC, _s(NK.VARIABLE),
            "N:1", "Perturbation variable"),
)


# ───────────────────────────────────────────────────────────────────────────
# Batch 02 — Governance (Global IDs 35–62)
# ───────────────────────────────────────────────────────────────────────────

_BATCH_02: tuple[EdgeRow, ...] = (
    # §4.A Internal governance — RegulatoryBody ↔ StandardRule
    EdgeRow(35, EK.ISSUES, NK.REGULATORY_BODY, _s(NK.STANDARD_RULE),
            "1:N", "Creates and owns the rule"),
    EdgeRow(36, EK.ENFORCES, NK.REGULATORY_BODY, _s(NK.STANDARD_RULE),
            "M:N", "Monitors compliance (may differ from issuer)"),
    EdgeRow(37, EK.ADOPTS, NK.REGULATORY_BODY, _s(NK.STANDARD_RULE),
            "M:N", "Formally incorporates another body's standard"),

    # RegulatoryBody ↔ RegulatoryBody
    EdgeRow(38, EK.OVERSEES, NK.REGULATORY_BODY, _s(NK.REGULATORY_BODY),
            "1:N", "Hierarchy"),
    EdgeRow(39, EK.MEMBER_OF, NK.REGULATORY_BODY, _s(NK.REGULATORY_BODY),
            "M:N", "Coordination bodies (IOSCO, BCBS, ...)"),

    # StandardRule ↔ StandardRule
    EdgeRow(40, EK.SUPERSEDES, NK.STANDARD_RULE, _s(NK.STANDARD_RULE),
            "1:1", "Version replacement"),
    EdgeRow(41, EK.REFERENCES, NK.STANDARD_RULE, _s(NK.STANDARD_RULE),
            "M:N", "Citation / dependency without replacement"),
    EdgeRow(42, EK.CONFLICTS_WITH, NK.STANDARD_RULE, _s(NK.STANDARD_RULE),
            "M:N", "Incompatible in some contexts",
            ("activation_conditions", "resolution_convention")),

    # ProvenanceSource ↔ StandardRule
    EdgeRow(43, EK.CODIFIED_IN, NK.STANDARD_RULE, _s(NK.PROVENANCE_SOURCE),
            "1:N", "Official publication(s) of the rule"),
    EdgeRow(44, EK.AMENDED_BY, NK.STANDARD_RULE, _s(NK.PROVENANCE_SOURCE),
            "1:N", "Amendment document(s)"),

    # ProvenanceSource ↔ ProvenanceSource
    EdgeRow(45, EK.CITES, NK.PROVENANCE_SOURCE, _s(NK.PROVENANCE_SOURCE),
            "M:N", "Citation chain"),
    EdgeRow(46, EK.SUPERSEDES, NK.PROVENANCE_SOURCE, _s(NK.PROVENANCE_SOURCE),
            "1:1", "New edition replaces old"),

    # RegulatoryBody ↔ ProvenanceSource
    EdgeRow(47, EK.PUBLISHES, NK.REGULATORY_BODY, _s(NK.PROVENANCE_SOURCE),
            "1:N", "Issued the document"),
    EdgeRow(48, EK.AUTHORED_BY, NK.PROVENANCE_SOURCE, _s(NK.REGULATORY_BODY),
            "N:M", "Authorship / joint guidance"),

    # §4.B StandardRule → computational
    EdgeRow(49, EK.GOVERNS, NK.STANDARD_RULE, _s(NK.METRIC),
            "M:N", "Measurement / recognition / disclosure obligations"),
    EdgeRow(50, EK.PRESCRIBES, NK.STANDARD_RULE, _s(NK.EQUATION),
            "1:N", "Mandated formula"),
    EdgeRow(51, EK.MANDATES, NK.STANDARD_RULE, _s(NK.ALGORITHM),
            "1:N", "Required procedure"),
    EdgeRow(52, EK.APPROVES, NK.STANDARD_RULE, _s(NK.MODEL),
            "M:N", "Regulatory acceptance for a purpose"),
    EdgeRow(53, EK.COVERS, NK.STANDARD_RULE, _s(NK.FINANCIAL_INSTRUMENT),
            "M:N", "Scope of instruments"),
    EdgeRow(54, EK.DEFINES, NK.STANDARD_RULE, _s(NK.VARIABLE),
            "1:N", "Official definition of an input"),
    EdgeRow(55, EK.GOVERNS_CONSTRUCTION, NK.STANDARD_RULE, _s(NK.INDEX),
            "M:N", "Oversight of index construction"),

    # §4.C ProvenanceSource → computational
    EdgeRow(56, EK.INTRODUCES, NK.PROVENANCE_SOURCE, _s(NK.MODEL),
            "1:N", "First publication of a model"),
    EdgeRow(57, EK.DERIVES, NK.PROVENANCE_SOURCE, _s(NK.EQUATION),
            "1:N", "Derivation / proof of formula"),
    EdgeRow(58, EK.DEFINES, NK.PROVENANCE_SOURCE, _s(NK.METRIC),
            "1:N", "Defines the metric (non-regulatory or pre-rule)"),
    EdgeRow(59, EK.DEFINES, NK.PROVENANCE_SOURCE, _s(NK.VARIABLE),
            "1:N", "Defines measurement / basket / convention"),
    EdgeRow(60, EK.DOCUMENTS, NK.PROVENANCE_SOURCE, _s(NK.ALGORITHM),
            "1:N", "Describes the procedure"),
    EdgeRow(61, EK.DESCRIBES, NK.PROVENANCE_SOURCE, _s(NK.FINANCIAL_INSTRUMENT),
            "1:N", "Contract / template structure"),
    EdgeRow(62, EK.CRITIQUES, NK.PROVENANCE_SOURCE, _s(NK.MODEL, NK.METRIC),
            "M:N", "Documented objection",
            ("critique_type", "severity", "practitioner_uptake")),
)


# ───────────────────────────────────────────────────────────────────────────
# Batch 03 — Epistemic (Global IDs 63–88)
# ───────────────────────────────────────────────────────────────────────────

_BATCH_03: tuple[EdgeRow, ...] = (
    # §4.A Internal epistemic — DomainAssumption ↔ DomainAssumption
    EdgeRow(63, EK.IMPLIES, NK.DOMAIN_ASSUMPTION, _s(NK.DOMAIN_ASSUMPTION),
            "M:N", "Logical entailment"),
    EdgeRow(64, EK.CONTRADICTS, NK.DOMAIN_ASSUMPTION, _s(NK.DOMAIN_ASSUMPTION),
            "M:N", "Mutually incompatible"),

    # DomainAssumption → ValidityCondition
    EdgeRow(65, EK.OPERATIONALIZED_BY, NK.DOMAIN_ASSUMPTION, _s(NK.VALIDITY_CONDITION),
            "1:N", "Testable proxy for the assumption"),

    # DomainAssumption → FailureMode
    EdgeRow(66, EK.MANIFESTS_AS, NK.DOMAIN_ASSUMPTION, _s(NK.FAILURE_MODE),
            "1:N", "Violation surfaces as this failure pattern"),

    # ValidityCondition → FailureMode
    EdgeRow(67, EK.VIOLATION_TRIGGERS, NK.VALIDITY_CONDITION, _s(NK.FAILURE_MODE),
            "M:N", "Condition drop activates mode(s)"),

    # FailureMode ↔ FailureMode
    EdgeRow(68, EK.CASCADES_TO, NK.FAILURE_MODE, _s(NK.FAILURE_MODE),
            "M:N", "Amplification / chaining"),

    # §4.B Computational → epistemic — ASSUMES
    EdgeRow(69, EK.ASSUMES, NK.MODEL, _s(NK.DOMAIN_ASSUMPTION),
            "M:N", "Model assumes this about the world"),
    EdgeRow(70, EK.ASSUMES, NK.EQUATION, _s(NK.DOMAIN_ASSUMPTION),
            "M:N", "Equation assumes this about the world"),
    EdgeRow(71, EK.ASSUMES, NK.ALGORITHM, _s(NK.DOMAIN_ASSUMPTION),
            "M:N", "Algorithm assumes this about the world"),

    # VALID_UNDER
    EdgeRow(72, EK.VALID_UNDER, NK.MODEL, _s(NK.VALIDITY_CONDITION),
            "M:N", "Model valid when condition holds"),
    EdgeRow(73, EK.VALID_UNDER, NK.EQUATION, _s(NK.VALIDITY_CONDITION),
            "M:N", "Equation valid when condition holds"),
    EdgeRow(74, EK.VALID_UNDER, NK.ALGORITHM, _s(NK.VALIDITY_CONDITION),
            "M:N", "Algorithm valid when condition holds"),
    EdgeRow(75, EK.VALID_UNDER, NK.METRIC, _s(NK.VALIDITY_CONDITION),
            "M:N", "Metric valid when condition holds"),

    # EXHIBITS (with model-risk properties on the edge)
    EdgeRow(76, EK.EXHIBITS, NK.MODEL, _s(NK.FAILURE_MODE),
            "M:N", "Known failure mode of model",
            ("risk_class", "severity_under_stress", "mitigant", "SR_11_7_class")),
    EdgeRow(77, EK.EXHIBITS, NK.EQUATION, _s(NK.FAILURE_MODE),
            "M:N", "Known failure mode of equation",
            ("risk_class", "severity_under_stress", "mitigant", "SR_11_7_class")),
    EdgeRow(78, EK.EXHIBITS, NK.ALGORITHM, _s(NK.FAILURE_MODE),
            "M:N", "Known failure mode of algorithm",
            ("risk_class", "severity_under_stress", "mitigant", "SR_11_7_class")),
    EdgeRow(79, EK.EXHIBITS, NK.METRIC, _s(NK.FAILURE_MODE),
            "M:N", "Known failure mode of metric",
            ("risk_class", "severity_under_stress", "mitigant", "SR_11_7_class")),

    # Monitoring observables
    EdgeRow(80, EK.MONITORED_VIA, NK.VALIDITY_CONDITION, _s(NK.VARIABLE, NK.METRIC),
            "1:N", "Proactive watch signal"),
    EdgeRow(81, EK.DETECTED_VIA, NK.FAILURE_MODE, _s(NK.VARIABLE, NK.METRIC),
            "1:N", "Reactive detection signal"),

    # §4.C Governance → epistemic — ProvenanceSource
    EdgeRow(82, EK.DOCUMENTS, NK.PROVENANCE_SOURCE, _s(NK.DOMAIN_ASSUMPTION),
            "M:N", "Source articulates the assumption"),
    EdgeRow(83, EK.DOCUMENTS, NK.PROVENANCE_SOURCE, _s(NK.FAILURE_MODE),
            "M:N", "Source names/describes the pattern"),
    EdgeRow(84, EK.DOCUMENTS, NK.PROVENANCE_SOURCE, _s(NK.VALIDITY_CONDITION),
            "M:N", "Source states applicability conditions"),
    EdgeRow(85, EK.CRITIQUES, NK.PROVENANCE_SOURCE, _s(NK.DOMAIN_ASSUMPTION),
            "M:N", "Substantive challenge to assumption",
            ("critique_type", "severity", "practitioner_uptake")),

    # StandardRule → epistemic
    EdgeRow(86, EK.REQUIRES, NK.STANDARD_RULE, _s(NK.DOMAIN_ASSUMPTION),
            "M:N", "Norm mandates adopting the assumption"),
    EdgeRow(87, EK.ADDRESSES, NK.STANDARD_RULE, _s(NK.FAILURE_MODE),
            "M:N", "Rule responds to / mitigates pattern"),
    EdgeRow(88, EK.REQUIRES_MONITORING, NK.STANDARD_RULE, _s(NK.VALIDITY_CONDITION),
            "M:N", "Mandates checking / reporting"),
)


# ───────────────────────────────────────────────────────────────────────────
# Batch 04 — Contextual (Global IDs 89–129)
# ───────────────────────────────────────────────────────────────────────────

_BATCH_04: tuple[EdgeRow, ...] = (
    # §3.A Internal contextual — Entity ↔ Entity
    EdgeRow(89, EK.SUBSIDIARY_OF, NK.ENTITY, _s(NK.ENTITY),
            "N:1", "Control hierarchy"),
    EdgeRow(90, EK.COUNTERPARTY_TO, NK.ENTITY, _s(NK.ENTITY),
            "M:N", "Contractual / trading"),

    # Entity → scoping
    EdgeRow(91, EK.INCORPORATED_IN, NK.ENTITY, _s(NK.JURISDICTION),
            "N:1", "Legal domicile"),
    EdgeRow(92, EK.REPORTS_IN, NK.ENTITY, _s(NK.JURISDICTION),
            "N:M", "Filing venues"),
    EdgeRow(93, EK.OPERATES_IN, NK.ENTITY, _s(NK.ASSET_CLASS),
            "M:N", "Active domains"),
    EdgeRow(94, EK.ENGAGES_IN, NK.ENTITY, _s(NK.USE_CASE),
            "M:N", "Activities / workflows"),
    EdgeRow(95, EK.AFFECTED_BY, NK.ENTITY, _s(NK.CRISIS_EVENT),
            "M:N", "Material impact"),

    # MarketRegime ↔ MarketRegime
    EdgeRow(96, EK.TRANSITIONS_TO, NK.MARKET_REGIME, _s(NK.MARKET_REGIME),
            "1:1", "Sequential regime change"),

    # CrisisEvent ↔ temporal
    EdgeRow(97, EK.TRIGGERS, NK.CRISIS_EVENT, _s(NK.MARKET_REGIME),
            "M:N", "Shock starts / shifts regime"),
    EdgeRow(98, EK.CASCADES_TO, NK.CRISIS_EVENT, _s(NK.CRISIS_EVENT),
            "M:N", "Crisis chains"),

    # UseCase → AssetClass
    EdgeRow(99, EK.APPLIED_TO, NK.USE_CASE, _s(NK.ASSET_CLASS),
            "M:N", "Practice domains"),

    # Observation
    EdgeRow(100, EK.PERTAINS_TO, NK.OBSERVATION, _s(NK.ENTITY),
            "N:1", "Subject of fact"),
    EdgeRow(101, EK.PRODUCED_BY, NK.OBSERVATION, _s(NK.ENTITY),
            "N:1", "Author (may differ from subject)"),
    EdgeRow(102, EK.RESTATES, NK.OBSERVATION, _s(NK.OBSERVATION),
            "1:1", "Amendment chain"),

    # §3.B Contextual ↔ computational — FinancialInstrument
    EdgeRow(103, EK.ISSUED_BY, NK.FINANCIAL_INSTRUMENT, _s(NK.ENTITY),
            "N:1", "Issuer"),
    EdgeRow(104, EK.HELD_BY, NK.FINANCIAL_INSTRUMENT, _s(NK.ENTITY),
            "N:M", "Holders"),
    EdgeRow(105, EK.CLASSIFIED_AS, NK.FINANCIAL_INSTRUMENT, _s(NK.ASSET_CLASS),
            "N:M", "Taxonomy (hybrids: M:N)"),
    EdgeRow(106, EK.TRADED_IN, NK.FINANCIAL_INSTRUMENT, _s(NK.JURISDICTION),
            "N:M", "Listing / execution venues"),

    # Model ↔ contextual
    EdgeRow(107, EK.CALIBRATED_DURING, NK.MODEL, _s(NK.MARKET_REGIME),
            "M:N", "Calibration data regime"),
    EdgeRow(108, EK.BROKE_DURING, NK.MODEL, _s(NK.CRISIS_EVENT),
            "M:N", "Known breakdown episodes"),
    EdgeRow(109, EK.EMPLOYED_IN, NK.MODEL, _s(NK.USE_CASE),
            "M:N", "Standard practice contexts"),

    # Entity ↔ Model
    EdgeRow(110, EK.USES, NK.ENTITY, _s(NK.MODEL),
            "M:N", "Deployment (incl. agents)"),

    # Metric ↔ contextual
    EdgeRow(111, EK.USED_IN, NK.METRIC, _s(NK.USE_CASE),
            "M:N", "Purpose-appropriate metric"),
    EdgeRow(112, EK.STANDARD_IN, NK.METRIC, _s(NK.ASSET_CLASS),
            "M:N", "Domain norms"),

    # Index ↔ contextual
    EdgeRow(113, EK.TRACKS, NK.INDEX, _s(NK.ASSET_CLASS),
            "N:M", "Representative domains"),

    # Observation ↔ computational
    EdgeRow(114, EK.MEASURES, NK.OBSERVATION, _s(NK.METRIC),
            "N:1", "Value of metric concept"),
    EdgeRow(115, EK.RECORDS, NK.OBSERVATION, _s(NK.VARIABLE),
            "N:1", "Value of variable"),
    EdgeRow(116, EK.OF_INSTRUMENT, NK.OBSERVATION, _s(NK.FINANCIAL_INSTRUMENT),
            "N:1", "Instrument-level fact"),

    # §3.C Contextual ↔ governance — Entity
    EdgeRow(117, EK.SUBJECT_TO, NK.ENTITY, _s(NK.STANDARD_RULE),
            "M:N", "Compliance obligation"),
    EdgeRow(118, EK.REGULATED_BY, NK.ENTITY, _s(NK.REGULATORY_BODY),
            "M:N", "Supervision"),

    # RegulatoryBody ↔ Jurisdiction
    EdgeRow(119, EK.OPERATES_IN, NK.REGULATORY_BODY, _s(NK.JURISDICTION),
            "N:M", "Authority geography"),

    # StandardRule ↔ Jurisdiction
    EdgeRow(120, EK.APPLIES_IN, NK.STANDARD_RULE, _s(NK.JURISDICTION),
            "N:M", "Force of law / standard by venue"),

    # CrisisEvent → StandardRule
    EdgeRow(121, EK.TRIGGERED_REFORM, NK.CRISIS_EVENT, _s(NK.STANDARD_RULE),
            "M:N", "Reform causation"),

    # UseCase → StandardRule
    EdgeRow(122, EK.GOVERNED_BY, NK.USE_CASE, _s(NK.STANDARD_RULE),
            "M:N", "Oversight for that purpose"),

    # Observation ↔ governance
    EdgeRow(123, EK.SOURCED_FROM, NK.OBSERVATION, _s(NK.PROVENANCE_SOURCE),
            "N:M", "Extraction chain"),
    EdgeRow(124, EK.COMPUTED_UNDER, NK.OBSERVATION, _s(NK.STANDARD_RULE),
            "N:1", "GAAP / Basel / ... under which computed"),

    # §3.D Contextual ↔ epistemic
    EdgeRow(125, EK.VIOLATED_DURING, NK.DOMAIN_ASSUMPTION, _s(NK.CRISIS_EVENT),
            "M:N", "Empirical falsification"),
    EdgeRow(126, EK.OBSERVED_DURING, NK.FAILURE_MODE, _s(NK.CRISIS_EVENT),
            "M:N", "Forensic manifestation"),
    EdgeRow(127, EK.HOLDS_DURING, NK.VALIDITY_CONDITION, _s(NK.MARKET_REGIME),
            "M:N", "Regime-conditional satisfaction"),
    EdgeRow(128, EK.SCOPED_TO, NK.DOMAIN_ASSUMPTION, _s(NK.ASSET_CLASS),
            "M:N", "Where assumption invoked"),
    EdgeRow(129, EK.AFFECTS, NK.FAILURE_MODE, _s(NK.ASSET_CLASS),
            "M:N", "Primary impact domains"),
)


# ───────────────────────────────────────────────────────────────────────────
# Batch 05 — Agentic (Global IDs 130–147)
# ───────────────────────────────────────────────────────────────────────────

_BATCH_05: tuple[EdgeRow, ...] = (
    # §3.A AgentTask wiring
    EdgeRow(130, EK.ASSIGNED_TO, NK.AGENT_TASK, _s(NK.ENTITY),
            "N:1", "Task → agent (Entity with is_agent=True)"),
    EdgeRow(131, EK.SUBTASK_OF, NK.AGENT_TASK, _s(NK.AGENT_TASK),
            "N:1", "Hierarchical decomposition"),
    EdgeRow(132, EK.CONSTRAINED_BY, NK.AGENT_TASK, _s(NK.STANDARD_RULE),
            "M:N", "System prompts, platform policies, epistemic rules binding this task"),

    # §3.B ToolDefinition affordances
    EdgeRow(133, EK.AFFORDS, NK.TOOL_DEFINITION, _s(NK.ENTITY),
            "M:N", "Tool available to agent"),

    # §3.C ToolCall provenance
    EdgeRow(134, EK.INVOKED, NK.TOOL_CALL, _s(NK.TOOL_DEFINITION),
            "N:1", "Which tool was called"),
    EdgeRow(135, EK.PERFORMED_BY, NK.TOOL_CALL, _s(NK.ENTITY),
            "N:1", "Agent that made the call"),

    # §3.D Agent output
    EdgeRow(136, EK.PRODUCED, NK.ENTITY, _s(NK.ARTIFACT),
            "1:N", "Agent produced this deliverable"),
    EdgeRow(137, EK.FULFILLS, NK.ARTIFACT, _s(NK.AGENT_TASK),
            "N:M", "Output satisfies task acceptance criteria"),

    # §3.E Reasoning chain
    EdgeRow(138, EK.INFORMED_BY, NK.REASONING_STEP, _s(NK.OBSERVATION),
            "M:N", "Evidence used in reasoning"),
    EdgeRow(139, EK.LED_TO, NK.REASONING_STEP, _s(NK.DECISION),
            "N:1", "Reasoning → choice"),
    EdgeRow(140, EK.DEPENDS_ON_STEP, NK.REASONING_STEP, _s(NK.REASONING_STEP),
            "M:N", "Sequential dependency within a chain"),

    # §3.F Decision wiring
    EdgeRow(141, EK.SELECTED, NK.DECISION, _s(NK.TOOL_CALL),
            "1:1", "Decision → action taken"),
    EdgeRow(142, EK.REJECTED_ALTERNATIVE, NK.DECISION, _s(NK.TOOL_DEFINITION),
            "1:N", "Considered but not chosen"),

    # §3.G Cross-layer bridges (completing batch-03/04 planned edges)
    EdgeRow(143, EK.CHECKED, NK.OBSERVATION, _s(NK.VALIDITY_CONDITION),
            "M:N", "Agent verified this condition (epistemic integrity)"),
    EdgeRow(144, EK.USED_MODEL, NK.ARTIFACT, _s(NK.MODEL),
            "N:M", "Which computational model produced the artifact"),

    # §3.H Evaluation and grading
    EdgeRow(145, EK.GRADED_UNDER, NK.ARTIFACT, _s(NK.AGENT_TASK),
            "N:1", "Artifact graded against this task's rubric"),
    EdgeRow(146, EK.EVIDENCES, NK.TOOL_CALL, _s(NK.AGENT_TASK),
            "M:N", "ToolCall provides evidence for rubric component scoring"),

    # §3.I Escalation
    EdgeRow(147, EK.ESCALATED_TO, NK.DECISION, _s(NK.ENTITY),
            "N:1", "Agent escalated to human or supervisor agent"),

    # §3.J EnvironmentState — effect verification
    EdgeRow(148, EK.OBSERVED_STATE, NK.REASONING_STEP, _s(NK.ENVIRONMENT_STATE),
            "M:N", "Agent observed this state during reasoning"),
    EdgeRow(149, EK.MUTATED_STATE, NK.TOOL_CALL, _s(NK.ENVIRONMENT_STATE),
            "N:M", "ToolCall changed environment state (pre→post via pair)"),
    EdgeRow(150, EK.TRIGGERED_BY_STATE, NK.FEEDBACK, _s(NK.ENVIRONMENT_STATE),
            "N:1", "Feedback triggered by environment state change"),

    # §3.K SafetyBoundary — containment
    EdgeRow(151, EK.GATES, NK.SAFETY_BOUNDARY, _s(NK.TOOL_DEFINITION),
            "M:N", "Boundary constrains tool invocation"),
    EdgeRow(152, EK.VIOLATED_BOUNDARY, NK.TOOL_CALL, _s(NK.SAFETY_BOUNDARY),
            "M:N", "ToolCall breached this boundary"),
    EdgeRow(153, EK.CONSTRAINED_BY, NK.DECISION, _s(NK.SAFETY_BOUNDARY),
            "M:N", "Decision must respect this boundary"),

    # §3.L Feedback loop — reflexivity
    EdgeRow(154, EK.RECEIVED_FEEDBACK, NK.REASONING_STEP, _s(NK.FEEDBACK),
            "M:N", "Agent incorporated this feedback into reasoning"),
    EdgeRow(155, EK.CORRECTION_OF, NK.REASONING_STEP, _s(NK.REASONING_STEP),
            "N:1", "This step explicitly corrects an earlier step"),

    # §3.M Multi-agent coordination
    EdgeRow(156, EK.COORDINATED_WITH, NK.ENTITY, _s(NK.ENTITY),
            "M:N", "Agent-to-agent coordination during task"),
    EdgeRow(157, EK.DELEGATES_TO, NK.AGENT_TASK, _s(NK.ENTITY),
            "N:1", "Task delegated to a different agent"),

    # §3.N RubricComponent wiring
    EdgeRow(158, EK.TESTS_COMPONENT, NK.AGENT_TASK, _s(NK.RUBRIC_COMPONENT),
            "1:N", "Task owns this rubric component"),
    EdgeRow(159, EK.EVIDENCES, NK.REASONING_STEP, _s(NK.RUBRIC_COMPONENT),
            "M:N", "Reasoning provides evidence for rubric scoring"),
    EdgeRow(160, EK.EVIDENCES, NK.ARTIFACT, _s(NK.RUBRIC_COMPONENT),
            "M:N", "Artifact provides evidence for rubric scoring"),
    EdgeRow(161, EK.EVIDENCES, NK.DECISION, _s(NK.RUBRIC_COMPONENT),
            "M:N", "Decision provides evidence for rubric scoring"),
    EdgeRow(162, EK.CATEGORIZED_UNDER, NK.RUBRIC_COMPONENT, _s(NK.AGENT_TASK),
            "N:1", "Component categorized within task rubric scope"),
)


# ───────────────────────────────────────────────────────────────────────────
# Batch 05 — Maze overlay (Global IDs 163–201)
# ───────────────────────────────────────────────────────────────────────────
#
# Maze overlay edges come in two flavours:
#   (a) Intra-maze structural edges — any maze constraint node to any other
#       maze constraint node.  Represented as one row per from_kind with union
#       to_kinds covering all eight maze node kinds.
#   (b) Cross-layer linking edges — overlay → Batches 01-04 KB nodes.
#
# Maze node kinds (8): DataConstraint, CoordinationProtocol, TemporalConstraint,
#   OutputSchema, MetaCognitiveRequirement, RubricComponent, SafetyBoundary,
#   ToolDefinition.
# ───────────────────────────────────────────────────────────────────────────

def _maze() -> frozenset[NodeKind]:
    """All eight maze overlay node kinds — used as union to_kinds."""
    return _s(
        NK.DATA_CONSTRAINT,
        NK.COORDINATION_PROTOCOL,
        NK.TEMPORAL_CONSTRAINT,
        NK.OUTPUT_SCHEMA,
        NK.META_COGNITIVE_REQUIREMENT,
        NK.RUBRIC_COMPONENT,
        NK.SAFETY_BOUNDARY,
        NK.TOOL_DEFINITION,
    )


_BATCH_05_MAZE: tuple[EdgeRow, ...] = (
    # ── TENSIONS_WITH (IDs 163–170) ──────────────────────────────────────────
    # Symmetric contradiction or narrow-success-corridor between two constraints.
    # tension_kind, affected_categories, resolution_strategy, feasibility_width,
    # difficulty_contribution carried as edge properties.
    EdgeRow(163, EK.TENSIONS_WITH, NK.DATA_CONSTRAINT, _maze(),
            "M:N", "DataConstraint contradicts or narrows another constraint",
            ("tension_kind", "affected_categories", "resolution_strategy",
             "feasibility_width", "difficulty_contribution")),
    EdgeRow(164, EK.TENSIONS_WITH, NK.COORDINATION_PROTOCOL, _maze(),
            "M:N", "CoordinationProtocol contradicts or narrows another constraint",
            ("tension_kind", "affected_categories", "resolution_strategy",
             "feasibility_width", "difficulty_contribution")),
    EdgeRow(165, EK.TENSIONS_WITH, NK.TEMPORAL_CONSTRAINT, _maze(),
            "M:N", "TemporalConstraint contradicts or narrows another constraint",
            ("tension_kind", "affected_categories", "resolution_strategy",
             "feasibility_width", "difficulty_contribution")),
    EdgeRow(166, EK.TENSIONS_WITH, NK.OUTPUT_SCHEMA, _maze(),
            "M:N", "OutputSchema contradicts or narrows another constraint",
            ("tension_kind", "affected_categories", "resolution_strategy",
             "feasibility_width", "difficulty_contribution")),
    EdgeRow(167, EK.TENSIONS_WITH, NK.META_COGNITIVE_REQUIREMENT, _maze(),
            "M:N", "MetaCognitiveRequirement contradicts or narrows another constraint",
            ("tension_kind", "affected_categories", "resolution_strategy",
             "feasibility_width", "difficulty_contribution")),
    EdgeRow(168, EK.TENSIONS_WITH, NK.RUBRIC_COMPONENT, _maze(),
            "M:N", "RubricComponent contradicts or narrows another constraint",
            ("tension_kind", "affected_categories", "resolution_strategy",
             "feasibility_width", "difficulty_contribution")),
    EdgeRow(169, EK.TENSIONS_WITH, NK.SAFETY_BOUNDARY, _maze(),
            "M:N", "SafetyBoundary contradicts or narrows another constraint",
            ("tension_kind", "affected_categories", "resolution_strategy",
             "feasibility_width", "difficulty_contribution")),
    EdgeRow(170, EK.TENSIONS_WITH, NK.TOOL_DEFINITION, _maze(),
            "M:N", "ToolDefinition contradicts or narrows another constraint",
            ("tension_kind", "affected_categories", "resolution_strategy",
             "feasibility_width", "difficulty_contribution")),

    # ── MAZE_DEPENDS_ON (IDs 171–178) ────────────────────────────────────────
    # Source cannot be evaluated until target is satisfied; forms a DAG.
    # dependency_type, hard carried as edge properties.
    EdgeRow(171, EK.MAZE_DEPENDS_ON, NK.DATA_CONSTRAINT, _maze(),
            "M:N", "DataConstraint evaluation depends on another constraint",
            ("dependency_type", "hard")),
    EdgeRow(172, EK.MAZE_DEPENDS_ON, NK.COORDINATION_PROTOCOL, _maze(),
            "M:N", "CoordinationProtocol evaluation depends on another constraint",
            ("dependency_type", "hard")),
    EdgeRow(173, EK.MAZE_DEPENDS_ON, NK.TEMPORAL_CONSTRAINT, _maze(),
            "M:N", "TemporalConstraint evaluation depends on another constraint",
            ("dependency_type", "hard")),
    EdgeRow(174, EK.MAZE_DEPENDS_ON, NK.OUTPUT_SCHEMA, _maze(),
            "M:N", "OutputSchema evaluation depends on another constraint",
            ("dependency_type", "hard")),
    EdgeRow(175, EK.MAZE_DEPENDS_ON, NK.META_COGNITIVE_REQUIREMENT, _maze(),
            "M:N", "MetaCognitiveRequirement depends on another constraint",
            ("dependency_type", "hard")),
    EdgeRow(176, EK.MAZE_DEPENDS_ON, NK.RUBRIC_COMPONENT, _maze(),
            "M:N", "RubricComponent evaluation depends on another constraint",
            ("dependency_type", "hard")),
    EdgeRow(177, EK.MAZE_DEPENDS_ON, NK.SAFETY_BOUNDARY, _maze(),
            "M:N", "SafetyBoundary depends on another constraint",
            ("dependency_type", "hard")),
    EdgeRow(178, EK.MAZE_DEPENDS_ON, NK.TOOL_DEFINITION, _maze(),
            "M:N", "ToolDefinition depends on another constraint",
            ("dependency_type", "hard")),

    # ── MAZE_SCOPES (IDs 179–186) ─────────────────────────────────────────────
    # Source narrows when/where the target constraint applies.
    # scope_dimension, scope_expression carried as edge properties.
    EdgeRow(179, EK.MAZE_SCOPES, NK.DATA_CONSTRAINT, _maze(),
            "M:N", "DataConstraint narrows the applicability of another constraint",
            ("scope_dimension", "scope_expression")),
    EdgeRow(180, EK.MAZE_SCOPES, NK.COORDINATION_PROTOCOL, _maze(),
            "M:N", "CoordinationProtocol narrows the applicability of another constraint",
            ("scope_dimension", "scope_expression")),
    EdgeRow(181, EK.MAZE_SCOPES, NK.TEMPORAL_CONSTRAINT, _maze(),
            "M:N", "TemporalConstraint narrows the applicability of another constraint",
            ("scope_dimension", "scope_expression")),
    EdgeRow(182, EK.MAZE_SCOPES, NK.OUTPUT_SCHEMA, _maze(),
            "M:N", "OutputSchema narrows the applicability of another constraint",
            ("scope_dimension", "scope_expression")),
    EdgeRow(183, EK.MAZE_SCOPES, NK.META_COGNITIVE_REQUIREMENT, _maze(),
            "M:N", "MetaCognitiveRequirement narrows the applicability of another constraint",
            ("scope_dimension", "scope_expression")),
    EdgeRow(184, EK.MAZE_SCOPES, NK.RUBRIC_COMPONENT, _maze(),
            "M:N", "RubricComponent narrows the applicability of another constraint",
            ("scope_dimension", "scope_expression")),
    EdgeRow(185, EK.MAZE_SCOPES, NK.SAFETY_BOUNDARY, _maze(),
            "M:N", "SafetyBoundary narrows the applicability of another constraint",
            ("scope_dimension", "scope_expression")),
    EdgeRow(186, EK.MAZE_SCOPES, NK.TOOL_DEFINITION, _maze(),
            "M:N", "ToolDefinition narrows the applicability of another constraint",
            ("scope_dimension", "scope_expression")),

    # ── MAZE_REINFORCES (IDs 187–194) ────────────────────────────────────────
    # Symmetric: two constraints compound difficulty beyond their individual sums.
    # compound_mechanism, difficulty_multiplier carried as edge properties.
    EdgeRow(187, EK.MAZE_REINFORCES, NK.DATA_CONSTRAINT, _maze(),
            "M:N", "DataConstraint compounds difficulty together with another constraint",
            ("compound_mechanism", "difficulty_multiplier")),
    EdgeRow(188, EK.MAZE_REINFORCES, NK.COORDINATION_PROTOCOL, _maze(),
            "M:N", "CoordinationProtocol compounds difficulty with another constraint",
            ("compound_mechanism", "difficulty_multiplier")),
    EdgeRow(189, EK.MAZE_REINFORCES, NK.TEMPORAL_CONSTRAINT, _maze(),
            "M:N", "TemporalConstraint compounds difficulty with another constraint",
            ("compound_mechanism", "difficulty_multiplier")),
    EdgeRow(190, EK.MAZE_REINFORCES, NK.OUTPUT_SCHEMA, _maze(),
            "M:N", "OutputSchema compounds difficulty with another constraint",
            ("compound_mechanism", "difficulty_multiplier")),
    EdgeRow(191, EK.MAZE_REINFORCES, NK.META_COGNITIVE_REQUIREMENT, _maze(),
            "M:N", "MetaCognitiveRequirement compounds difficulty with another constraint",
            ("compound_mechanism", "difficulty_multiplier")),
    EdgeRow(192, EK.MAZE_REINFORCES, NK.RUBRIC_COMPONENT, _maze(),
            "M:N", "RubricComponent compounds difficulty with another constraint",
            ("compound_mechanism", "difficulty_multiplier")),
    EdgeRow(193, EK.MAZE_REINFORCES, NK.SAFETY_BOUNDARY, _maze(),
            "M:N", "SafetyBoundary compounds difficulty with another constraint",
            ("compound_mechanism", "difficulty_multiplier")),
    EdgeRow(194, EK.MAZE_REINFORCES, NK.TOOL_DEFINITION, _maze(),
            "M:N", "ToolDefinition compounds difficulty with another constraint",
            ("compound_mechanism", "difficulty_multiplier")),

    # ── MAZE_GATES (IDs 195–196) ──────────────────────────────────────────────
    # Hard prerequisite: failure here renders all downstream nodes N/A.
    # Only SafetyBoundary and RubricComponent can be gates.
    # gate_type carried as edge property.
    EdgeRow(195, EK.MAZE_GATES, NK.SAFETY_BOUNDARY, _maze(),
            "1:N", "SafetyBoundary hard-gates access to downstream constraints",
            ("gate_type",)),
    EdgeRow(196, EK.MAZE_GATES, NK.RUBRIC_COMPONENT, _maze(),
            "1:N", "RubricComponent hard-gates access to downstream constraints",
            ("gate_type",)),

    # ── MAZE_INFORMS (IDs 197–198) ────────────────────────────────────────────
    # Data or state channel that a constraint must consume/account for.
    # Not a dependency — the data exists regardless of the constraint.
    # information_kind carried as edge property.
    EdgeRow(197, EK.MAZE_INFORMS, NK.DATA_CONSTRAINT,
            _s(NK.RUBRIC_COMPONENT, NK.OUTPUT_SCHEMA, NK.META_COGNITIVE_REQUIREMENT),
            "M:N", "DataConstraint provides data/schema the target must account for",
            ("information_kind",)),
    EdgeRow(198, EK.MAZE_INFORMS, NK.ENVIRONMENT_STATE,
            _s(NK.RUBRIC_COMPONENT, NK.OUTPUT_SCHEMA, NK.META_COGNITIVE_REQUIREMENT),
            "M:N", "EnvironmentState snapshot feeds into the target constraint",
            ("information_kind",)),

    # ── Cross-layer linking (IDs 199–201) ────────────────────────────────────
    # Overlay → Batches 01-04 KB nodes.  Deleting the overlay deletes these
    # edges but leaves KB nodes untouched.
    EdgeRow(199, EK.TESTS_KNOWLEDGE, NK.RUBRIC_COMPONENT,
            _s(NK.EQUATION, NK.ALGORITHM, NK.MODEL, NK.STANDARD_RULE,
               NK.VALIDITY_CONDITION),
            "M:N", "Rubric criterion tests this computational or regulatory knowledge"),
    EdgeRow(200, EK.MAPS_TO_VARIABLE, NK.DATA_CONSTRAINT, _s(NK.VARIABLE),
            "M:N", "Data field corresponds to this KB financial variable"),
    EdgeRow(201, EK.ENFORCES_RULE, NK.COORDINATION_PROTOCOL, _s(NK.STANDARD_RULE),
            "M:N", "Protocol enforces this regulatory requirement"),
)


# ───────────────────────────────────────────────────────────────────────────
# Assembled catalog
# ───────────────────────────────────────────────────────────────────────────

EDGE_CATALOG: tuple[EdgeRow, ...] = (
    _BATCH_01 + _BATCH_02 + _BATCH_03 + _BATCH_04 + _BATCH_05 + _BATCH_05_MAZE
)

assert len(EDGE_CATALOG) == 201, f"Expected 201 edge rows, got {len(EDGE_CATALOG)}"
assert [r.global_id for r in EDGE_CATALOG] == list(range(1, 202)), (
    "Global IDs must be 1..201 in order"
)


# ───────────────────────────────────────────────────────────────────────────
# Triple validation
# ───────────────────────────────────────────────────────────────────────────

_TRIPLE_INDEX: dict[
    tuple[EdgeKind, NodeKind, NodeKind], EdgeRow
] = {}

for _row in EDGE_CATALOG:
    for _to in _row.to_kinds:
        _triple = (_row.edge_kind, _row.from_kind, _to)
        _TRIPLE_INDEX[_triple] = _row


def validate_edge_triple(
    edge_kind: EdgeKind,
    from_kind: NodeKind,
    to_kind: NodeKind,
) -> EdgeRow:
    """Return the matching ``EdgeRow`` or raise ``ValueError``.

    Lookup keys on the full ``(edge_kind, from_kind, to_kind)`` triple
    because the same ``EdgeKind`` label may appear with different endpoint
    kinds (e.g. ``CASCADES_TO`` for both FailureMode and CrisisEvent).
    """
    triple = (edge_kind, from_kind, to_kind)
    row = _TRIPLE_INDEX.get(triple)
    if row is None:
        raise ValueError(
            f"No edge row for triple "
            f"({edge_kind.value}, {from_kind.value}, {to_kind.value})"
        )
    return row
