// Package maze provides Go types mirroring the Python maze overlay Pydantic
// models, along with Neo4j MERGE Cypher templates and an orchestrated
// threaded ingestion pipeline.
//
// Python ↔ Go type mapping:
//   MazeOverlay              ↔  MazeOverlay
//   DataConstraint           ↔  DataConstraint
//   CoordinationProtocol     ↔  CoordinationProtocol
//   TemporalConstraint       ↔  TemporalConstraint
//   OutputSchema             ↔  OutputSchema
//   MetaCognitiveRequirement ↔  MetaCognitiveRequirement
//   CategoryAssignment       ↔  CategoryAssignment
//   BinaryJudgingCriteria    ↔  BinaryJudgingCriteria
//   MazeTensionEdge          ↔  TensionEdge
//   MazeDependsOnEdge        ↔  DependsOnEdge
//   MazeScopesEdge           ↔  ScopesEdge
//   MazeReinforcesEdge       ↔  ReinforcesEdge
//   MazeGatesEdge            ↔  GatesEdge
//   MazeInformsEdge          ↔  InformsEdge
//   TestsKnowledgeEdge       ↔  TestsKnowledgeEdge
//   MapsToVariableEdge       ↔  MapsToVariableEdge
//   EnforcesRuleEdge         ↔  EnforcesRuleEdge
package maze

import "encoding/json"

// ── Sub-models ──────────────────────────────────────────────────────────────

// BinaryJudgingCriteria is a structured Pass/Fail criterion with judging
// instructions.  Mirrors Python BinaryJudgingCriteria.
type BinaryJudgingCriteria struct {
	FailCondition       string  `json:"fail_condition"`
	ObservableEvidence  string  `json:"observable_evidence"`
	EdgeCaseHandling    *string `json:"edge_case_handling"`
	NACondition         *string `json:"na_condition"`
	JudgingInstructions string  `json:"judging_instructions"`
}

// ExplicitEvidence holds a verbatim citation from the source prompt.
type ExplicitEvidence struct {
	VerbatimQuotation string `json:"verbatim_quotation"`
	SourceLocation    string `json:"source_location"`
}

// ImplicitEvidence holds structured reasoning for an implicit constraint.
type ImplicitEvidence struct {
	Basis                    string   `json:"basis"`
	Reasoning                string   `json:"reasoning"`
	DomainKnowledgeRequired  []string `json:"domain_knowledge_required"`
	ViolationLikelihood      string   `json:"violation_likelihood"`
}

// CategoryAssignment is one ranked evaluation-category assignment.
type CategoryAssignment struct {
	Rank             int                   `json:"rank"`
	Category         string                `json:"category"`
	Visibility       string                `json:"visibility"`
	ExplicitEvidence *ExplicitEvidence     `json:"explicit_evidence"`
	ImplicitEvidence *ImplicitEvidence     `json:"implicit_evidence"`
	Check            BinaryJudgingCriteria `json:"check"`
}

// AdversarialTrapFields holds optional trap metadata on any constraint node.
type AdversarialTrapFields struct {
	TrapType         *string                `json:"trap_type"`
	TrapSeverity     *string                `json:"trap_severity"`
	CorrectHandling  *string                `json:"correct_handling"`
	TrapTargetRef    *string                `json:"trap_target_ref"`
	TrapCheckQuestion *BinaryJudgingCriteria `json:"trap_check_question"`
}

// ── Maze constraint node kinds ───────────────────────────────────────────────

// DataConstraint models shape and quality of data the agent receives.
type DataConstraint struct {
	ID                  string                  `json:"id"`
	Name                string                  `json:"name"`
	Description         string                  `json:"description"`
	SchemaSpec          json.RawMessage         `json:"schema_spec"`
	DataFormat          string                  `json:"data_format"`
	KnownIssues         []string                `json:"known_issues"`
	ColumnCount         *int                    `json:"column_count"`
	RowCountHint        *int                    `json:"row_count_hint"`
	TemporalResolution  *string                 `json:"temporal_resolution"`
	ParentCategories    []string                `json:"parent_categories"`
	CategoryAssignments []CategoryAssignment    `json:"category_assignments"`
	JudgingQuestion     *BinaryJudgingCriteria  `json:"judging_question"`
	AdversarialTrapFields
}

// CoordinationProtocol models multi-agent communication rules.
type CoordinationProtocol struct {
	ID                  string                  `json:"id"`
	Name                string                  `json:"name"`
	Description         string                  `json:"description"`
	ProtocolType        string                  `json:"protocol_type"`
	Participants        []string                `json:"participants"`
	VisibilityRules     json.RawMessage         `json:"visibility_rules"`
	FailureMode         string                  `json:"failure_mode"`
	TimeoutSeconds      *float64                `json:"timeout_seconds"`
	Quorum              *int                    `json:"quorum"`
	ParentCategories    []string                `json:"parent_categories"`
	CategoryAssignments []CategoryAssignment    `json:"category_assignments"`
	JudgingQuestion     *BinaryJudgingCriteria  `json:"judging_question"`
	AdversarialTrapFields
}

// TemporalConstraint models ordering and time-budget constraints.
type TemporalConstraint struct {
	ID                  string                  `json:"id"`
	Name                string                  `json:"name"`
	Description         string                  `json:"description"`
	ConstraintType      string                  `json:"constraint_type"`
	AnchorRef           *string                 `json:"anchor_ref"`
	DurationSeconds     *float64                `json:"duration_seconds"`
	Hard                bool                    `json:"hard"`
	ParentCategories    []string                `json:"parent_categories"`
	CategoryAssignments []CategoryAssignment    `json:"category_assignments"`
	JudgingQuestion     *BinaryJudgingCriteria  `json:"judging_question"`
	AdversarialTrapFields
}

// OutputSchema models required structure of agent deliverables.
type OutputSchema struct {
	ID                  string                  `json:"id"`
	Name                string                  `json:"name"`
	Description         string                  `json:"description"`
	FormatType          string                  `json:"format_type"`
	SchemaSpec          json.RawMessage         `json:"schema_spec"`
	RequiredFields      []string                `json:"required_fields"`
	ForbiddenFields     []string                `json:"forbidden_fields"`
	MaxLength           *int                    `json:"max_length"`
	ParentCategories    []string                `json:"parent_categories"`
	CategoryAssignments []CategoryAssignment    `json:"category_assignments"`
	JudgingQuestion     *BinaryJudgingCriteria  `json:"judging_question"`
	AdversarialTrapFields
}

// MetaCognitiveRequirement models self-monitoring obligations.
type MetaCognitiveRequirement struct {
	ID                  string                  `json:"id"`
	Name                string                  `json:"name"`
	Description         string                  `json:"description"`
	RequirementType     string                  `json:"requirement_type"`
	Threshold           *string                 `json:"threshold"`
	TriggerCondition    *string                 `json:"trigger_condition"`
	ParentCategories    []string                `json:"parent_categories"`
	CategoryAssignments []CategoryAssignment    `json:"category_assignments"`
	JudgingQuestion     *BinaryJudgingCriteria  `json:"judging_question"`
	AdversarialTrapFields
}

// ── Intra-maze edge models ───────────────────────────────────────────────────

// TensionEdge represents a TENSIONS_WITH edge between two constraint nodes.
type TensionEdge struct {
	ID                     string   `json:"id"`
	FromID                 string   `json:"from_id"`
	ToID                   string   `json:"to_id"`
	TensionKind            string   `json:"tension_kind"`
	AffectedCategories     []string `json:"affected_categories"`
	ResolutionStrategy     string   `json:"resolution_strategy"`
	FeasibilityWidth       string   `json:"feasibility_width"`
	DifficultyContribution float64  `json:"difficulty_contribution"`
}

// DependsOnEdge represents a MAZE_DEPENDS_ON edge.
type DependsOnEdge struct {
	ID             string `json:"id"`
	FromID         string `json:"from_id"`
	ToID           string `json:"to_id"`
	DependencyType string `json:"dependency_type"`
	Hard           bool   `json:"hard"`
}

// ScopesEdge represents a MAZE_SCOPES edge.
type ScopesEdge struct {
	ID              string `json:"id"`
	FromID          string `json:"from_id"`
	ToID            string `json:"to_id"`
	ScopeDimension  string `json:"scope_dimension"`
	ScopeExpression string `json:"scope_expression"`
}

// ReinforcesEdge represents a MAZE_REINFORCES edge.
type ReinforcesEdge struct {
	ID                  string  `json:"id"`
	FromID              string  `json:"from_id"`
	ToID                string  `json:"to_id"`
	CompoundMechanism   string  `json:"compound_mechanism"`
	DifficultyMultiplier float64 `json:"difficulty_multiplier"`
}

// GatesEdge represents a MAZE_GATES edge.
type GatesEdge struct {
	ID       string `json:"id"`
	FromID   string `json:"from_id"`
	ToID     string `json:"to_id"`
	GateType string `json:"gate_type"`
	Blocking bool   `json:"blocking"`
}

// InformsEdge represents a MAZE_INFORMS edge.
type InformsEdge struct {
	ID              string `json:"id"`
	FromID          string `json:"from_id"`
	ToID            string `json:"to_id"`
	InformationKind string `json:"information_kind"`
}

// ── Cross-layer edge models ──────────────────────────────────────────────────

// TestsKnowledgeEdge represents a TESTS_KNOWLEDGE edge from overlay to KB.
type TestsKnowledgeEdge struct {
	ID            string `json:"id"`
	FromID        string `json:"from_id"`
	ToID          string `json:"to_id"`
	KnowledgeKind string `json:"knowledge_kind"`
}

// MapsToVariableEdge represents a MAPS_TO_VARIABLE edge from DataConstraint to Variable.
type MapsToVariableEdge struct {
	ID          string `json:"id"`
	FromID      string `json:"from_id"`
	ToID        string `json:"to_id"`
	MappingKind string `json:"mapping_kind"`
}

// EnforcesRuleEdge represents an ENFORCES_RULE edge from CoordinationProtocol to StandardRule.
type EnforcesRuleEdge struct {
	ID                string `json:"id"`
	FromID            string `json:"from_id"`
	ToID              string `json:"to_id"`
	EnforcementLevel  string `json:"enforcement_level"`
}

// ── Container ────────────────────────────────────────────────────────────────

// MazeNode is a tagged union holding one of the five maze constraint node kinds.
// The NodeType field identifies which field is populated.
type MazeNode struct {
	NodeType string `json:"node_type"`

	DataConstraint           *DataConstraint           `json:"DataConstraint,omitempty"`
	CoordinationProtocol     *CoordinationProtocol     `json:"CoordinationProtocol,omitempty"`
	TemporalConstraint       *TemporalConstraint       `json:"TemporalConstraint,omitempty"`
	OutputSchema             *OutputSchema             `json:"OutputSchema,omitempty"`
	MetaCognitiveRequirement *MetaCognitiveRequirement `json:"MetaCognitiveRequirement,omitempty"`
	// RubricComponent nodes are serialized as a flat map — handled via RawNode
	RawNode json.RawMessage `json:"raw_node,omitempty"`
}

// NodeID returns the node's UUID string regardless of kind.
func (m *MazeNode) NodeID() string {
	switch m.NodeType {
	case "DataConstraint":
		if m.DataConstraint != nil {
			return m.DataConstraint.ID
		}
	case "CoordinationProtocol":
		if m.CoordinationProtocol != nil {
			return m.CoordinationProtocol.ID
		}
	case "TemporalConstraint":
		if m.TemporalConstraint != nil {
			return m.TemporalConstraint.ID
		}
	case "OutputSchema":
		if m.OutputSchema != nil {
			return m.OutputSchema.ID
		}
	case "MetaCognitiveRequirement":
		if m.MetaCognitiveRequirement != nil {
			return m.MetaCognitiveRequirement.ID
		}
	}
	// Fallback: parse id from RawNode
	var raw struct {
		ID string `json:"id"`
	}
	_ = json.Unmarshal(m.RawNode, &raw)
	return raw.ID
}

// MazeIntraEdges groups all intra-maze edge slices.
type MazeIntraEdges struct {
	Tensions    []TensionEdge    `json:"tensions"`
	DependsOn   []DependsOnEdge  `json:"depends_on"`
	Scopes      []ScopesEdge     `json:"scopes"`
	Reinforces  []ReinforcesEdge `json:"reinforces"`
	Gates       []GatesEdge      `json:"gates"`
	Informs     []InformsEdge    `json:"informs"`
}

// CrossLayerEdges groups all cross-layer edge slices.
type CrossLayerEdges struct {
	TestsKnowledge  []TestsKnowledgeEdge  `json:"tests_knowledge"`
	MapsToVariable  []MapsToVariableEdge  `json:"maps_to_variable"`
	EnforcesRule    []EnforcesRuleEdge    `json:"enforces_rule"`
}

// MazeOverlay is the complete per-scenario maze constraint graph.
type MazeOverlay struct {
	ID                string          `json:"id"`
	ScenarioID        string          `json:"scenario_id"`
	SourcePromptHash  string          `json:"source_prompt_hash"`
	PipelineVersion   string          `json:"pipeline_version"`
	Nodes             []MazeNode      `json:"nodes"`
	IntraEdges        MazeIntraEdges  `json:"intra_edges"`
	CrossLayerEdges   CrossLayerEdges `json:"cross_layer_edges"`
	DCScore           *float64        `json:"dc_score"`
}
