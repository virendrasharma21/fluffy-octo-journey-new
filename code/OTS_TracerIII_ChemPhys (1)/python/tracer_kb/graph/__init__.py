"""TRACER KB graph schema — two complementary layers.

Layer 1 (original): Semantic ontology — 35 node kinds across batches 01–05.
  Exports: NodeBase, NodeKind, EdgeKind, EDGE_CATALOG, and all ontological
  node/edge/enum types.

Layer 2 (DKG spec): Domain Knowledge Graph — 9 focused node types forming
  the executable ground-truth environment for RLVR training data generation.
  Full spec: docs/spec/domain-knowledge-graph-spec.md
  Exports: DKGNode, Variable, Equation, Model, Convention, Domain,
  DocumentSchema, StandardRule, RegulatoryBody, Jurisdiction,
  DKG_EDGE_CATALOG, validate_dkg_edge, validate_graph, DKGInvariantError.
"""

from __future__ import annotations

from tracer_kb.graph.common import ConfusionPair, NodeBase, TestVector
from tracer_kb.graph.edges import EDGE_CATALOG, EdgeRow, validate_edge_triple
from tracer_kb.graph.enums import (
    ArtifactKind,
    BoundaryEnforcement,
    BoundarySeverity,
    CapabilityFamily,
    ComparisonRule,
    ComponentVisibility,
    DataFormat,
    DecisionOutcome,
    DependencyType,
    EdgeKind,
    EnvironmentStateKind,
    EvalTier,
    FeedbackKind,
    GateType,
    ImplicitBasis,
    InstructionModality,
    InstructionScope,
    MetaCogType,
    NodeKind,
    OutputFormat,
    ProtocolType,
    RubricCategory,
    TaskStatus,
    TemporalType,
    TensionKind,
    ToolCallStatus,
    TrapType,
)
from tracer_kb.graph.nodes_agentic import (
    AdversarialTrapMixin,
    BinaryJudgingCriteria,
    CategoryAssignment,
    ExplicitEvidence,
    ImplicitEvidence,
)

# ---------------------------------------------------------------------------
# DKG Layer 2 exports — Domain Knowledge Graph (Graph 1 of 4 in TRACER)
# ---------------------------------------------------------------------------
from tracer_kb.graph.edges_dkg import (
    DKG_EDGE_CATALOG,
    DKGEdgeRow,
    is_bidirectional,
    validate_dkg_edge,
)
from tracer_kb.graph.enums_dkg import (
    BIDIRECTIONAL_EDGE_TYPES,
    AssumptionViolationSeverity,
    Binding,
    ConstraintVisibility,
    DKGEdgeType,
    DKGNodeType,
    DKGRubricCategory,
    EconomicType,
    EmpiricalEvidenceStatus,
    ImperfectionFrequency,
    ModelClass,
    ModelRelationshipType,
    ReasoningStepType,
    RetrievalStatus,
    RuleKind,
    VariableSourceType,
    VariableType,
    VerificationMethod,
)
from tracer_kb.graph.invariants_dkg import (
    DKGEdgeInstance,
    DKGGraphState,
    DKGInvariantError,
    validate_graph,
)
from tracer_kb.graph.nodes_dkg import (
    Convention,
    DKGNode,
    DKGNodeBase,
    DocumentSchema,
    Domain,
    Equation,
    Jurisdiction,
    Model,
    RegulatoryBody,
    StandardRule,
    Variable,
)

__all__ = [
    "AdversarialTrapMixin",
    "ArtifactKind",
    "BinaryJudgingCriteria",
    "BoundaryEnforcement",
    "BoundarySeverity",
    "CapabilityFamily",
    "CategoryAssignment",
    "ComparisonRule",
    "ComponentVisibility",
    "ConfusionPair",
    "DataFormat",
    "DecisionOutcome",
    "DependencyType",
    "EDGE_CATALOG",
    "EdgeKind",
    "EdgeRow",
    "EnvironmentStateKind",
    "EvalTier",
    "ExplicitEvidence",
    "FeedbackKind",
    "GateType",
    "ImplicitBasis",
    "ImplicitEvidence",
    "InstructionModality",
    "InstructionScope",
    "MetaCogType",
    "NodeBase",
    "NodeKind",
    "OutputFormat",
    "ProtocolType",
    "RubricCategory",
    "TaskStatus",
    "TemporalType",
    "TensionKind",
    "TestVector",
    "ToolCallStatus",
    "TrapType",
    "validate_edge_triple",
    # DKG Layer 2
    "AssumptionViolationSeverity",
    "BIDIRECTIONAL_EDGE_TYPES",
    "Binding",
    "ConstraintVisibility",
    "Convention",
    "DKG_EDGE_CATALOG",
    "DKGEdgeInstance",
    "DKGEdgeRow",
    "DKGEdgeType",
    "DKGGraphState",
    "DKGInvariantError",
    "DKGNode",
    "DKGNodeBase",
    "DKGNodeType",
    "DKGRubricCategory",
    "DocumentSchema",
    "Domain",
    "EconomicType",
    "EmpiricalEvidenceStatus",
    "Equation",
    "ImperfectionFrequency",
    "is_bidirectional",
    "Jurisdiction",
    "Model",
    "ModelClass",
    "ModelRelationshipType",
    "ReasoningStepType",
    "RegulatoryBody",
    "RetrievalStatus",
    "RuleKind",
    "StandardRule",
    "validate_dkg_edge",
    "validate_graph",
    "Variable",
    "VariableSourceType",
    "VariableType",
    "VerificationMethod",
]
