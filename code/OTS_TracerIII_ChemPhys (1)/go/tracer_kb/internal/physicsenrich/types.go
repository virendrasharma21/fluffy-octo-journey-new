// Package physicsenrich loads physics_graph_ir.json and runs concurrent,
// de-RAG'd LLM enrichment to build a physics variable universe. It is the
// physics twin of internal/enrich (finance left intact). Enrichment source is
// each function's OWN docstring + code + the F0 SI-unit typing -- never books.
//
// The JSON key "economic_type" is KEPT as an opaque slot that now holds a
// physics quantity_kind VALUE (energy|length|time|mass|...), so the merge key
// and downstream consumers need no field rename. SI unit/dimension flow through
// the IR, not the LLM (the LLM TRUSTS the units and only classifies the kind).
package physicsenrich

import "encoding/json"

// ─── IR types (match physics_graph_ir.json) ───────────────────────────────

// IR is the top-level structure of physics_graph_ir.json.
type IR struct {
	SchemaVersion  string          `json:"schema_version"`
	SourcePy       string          `json:"source_py"`
	GeneratedAt    string          `json:"generated_at"`
	Equations      []Equation      `json:"equations"`
	Edges          []Edge          `json:"edges"`
	Layers         []Layer         `json:"layers"`
	ParameterNodes []ParameterNode `json:"parameter_nodes"`
	Stats          IRStats         `json:"stats"`
}

// Equation is one physics function in the IR.
type Equation struct {
	ID                   string    `json:"id"`
	FuncName             string    `json:"func_name"`
	HumanName            string    `json:"human_name"`
	Domain               string    `json:"domain"`
	SubDomain            string    `json:"sub_domain"`
	Description          string    `json:"description"`
	Formula              string    `json:"formula"`
	FormulaKind          string    `json:"formula_kind"`
	ReturnDescription    string    `json:"return_description"`
	ReturnUnit           string    `json:"return_unit"`
	ReturnQuantityKind   string    `json:"return_quantity_kind"`
	Params               []IRParam `json:"params"`
	YAsX                 []string  `json:"y_as_x"`
	DynamicalUses        string    `json:"dynamical_uses"`
	StartLine            int       `json:"start_line"`
	ComputationSteps     []string  `json:"computation_steps"`
	ImplementationPython string    `json:"implementation_python"`
}

// IRParam is one parameter entry in an Equation, SI-unit/quantity-kind typed.
type IRParam struct {
	Name         string    `json:"name"`
	Desc         string    `json:"desc"`
	Definition   string    `json:"definition"`
	Unit         string    `json:"unit"`
	Dimension    []float64 `json:"dimension"`
	QuantityKind string    `json:"quantity_kind"`
	Default      string    `json:"default"`
	HasDefault   bool      `json:"has_default"`
}

// Edge is one directed relationship in the graph.
type Edge struct {
	From     string `json:"from"`
	To       string `json:"to"`
	EdgeType string `json:"edge_type"`
}

// Layer groups equation IDs by (domain, sub_domain).
type Layer struct {
	LayerID   string   `json:"layer_id"`
	Domain    string   `json:"domain"`
	SubDomain string   `json:"sub_domain"`
	Members   []string `json:"members"`
}

// ParameterNode is one param slot in the IR parameter_nodes array.
type ParameterNode struct {
	ID           string    `json:"id"`
	EquationID   string    `json:"equation_id"`
	FuncName     string    `json:"func_name"`
	ParamName    string    `json:"param_name"`
	ParamKey     string    `json:"param_key"`
	Definition   string    `json:"definition"`
	DocDesc      string    `json:"doc_desc"`
	Unit         string    `json:"unit"`
	Dimension    []float64 `json:"dimension"`
	QuantityKind string    `json:"quantity_kind"`
}

// IRStats summarises the IR build (unknown extra fields are ignored).
type IRStats struct {
	EquationCount          int `json:"equation_count"`
	ParameterNodeCount     int `json:"parameter_node_count"`
	EdgeCount              int `json:"edge_count"`
	FeedsIntoCount         int `json:"feeds_into_count"`
	SharedParamCount       int `json:"shared_param_count"`
	UsesParameterEdgeCount int `json:"uses_parameter_edge_count"`
	DanglingYAsX           int `json:"dangling_y_as_x"`
}

// ─── Batch types (derived from IR layers) ─────────────────────────────────

// Batch is one enrichment unit: functions from the same domain/subdomain.
type Batch struct {
	BatchID         string   `json:"batch_id"`
	Domain          string   `json:"domain"`
	SubDomain       string   `json:"sub_domain"`
	FuncNames       []string `json:"func_names"`
	IntraBatchEdges []string `json:"intra_batch_edges"`
}

// ─── RAG types (kept for compile parity; bypassed under --no-rag) ──────────

// RAGIndex is rag_index.json (function-store in physics; unused when --no-rag).
type RAGIndex struct {
	Metadata RAGMeta    `json:"metadata"`
	Chunks   []RAGChunk `json:"chunks"`
}

// RAGMeta is the metadata block.
type RAGMeta struct {
	Parser         string `json:"parser"`
	EmbeddingModel string `json:"embedding_model"`
	EmbeddingDim   int    `json:"embedding_dim"`
	TotalChunks    int    `json:"total_chunks"`
}

// RAGChunk is one embedded passage; UnmarshalJSON converts []float64→[]float32.
type RAGChunk struct {
	ChunkID   string    `json:"chunk_id"`
	Source    string    `json:"source"`
	Pages     []int     `json:"pages"`
	Text      string    `json:"text"`
	WordCount int       `json:"word_count"`
	Embedding []float32 `json:"embedding"`
}

func (c *RAGChunk) UnmarshalJSON(data []byte) error {
	type raw struct {
		ChunkID   string    `json:"chunk_id"`
		Source    string    `json:"source"`
		Pages     []int     `json:"pages"`
		Text      string    `json:"text"`
		WordCount int       `json:"word_count"`
		Embedding []float64 `json:"embedding"`
	}
	var r raw
	if err := json.Unmarshal(data, &r); err != nil {
		return err
	}
	c.ChunkID, c.Source, c.Pages, c.Text, c.WordCount = r.ChunkID, r.Source, r.Pages, r.Text, r.WordCount
	if len(r.Embedding) > 0 {
		c.Embedding = make([]float32, len(r.Embedding))
		for i, v := range r.Embedding {
			c.Embedding[i] = float32(v)
		}
	}
	return nil
}

// QueryIndex is batch_queries.json (unused when --no-rag).
type QueryIndex struct {
	Metadata QueryMeta            `json:"metadata"`
	Batches  []QueryBatch         `json:"batches"`
	Queries  map[string][]float32 `json:"queries"`
}

func (q *QueryIndex) UnmarshalJSON(data []byte) error {
	type raw struct {
		Metadata QueryMeta            `json:"metadata"`
		Batches  []QueryBatch         `json:"batches"`
		Queries  map[string][]float64 `json:"queries"`
	}
	var r raw
	if err := json.Unmarshal(data, &r); err != nil {
		return err
	}
	q.Metadata, q.Batches = r.Metadata, r.Batches
	q.Queries = make(map[string][]float32, len(r.Queries))
	for k, vec := range r.Queries {
		emb := make([]float32, len(vec))
		for i, v := range vec {
			emb[i] = float32(v)
		}
		q.Queries[k] = emb
	}
	return nil
}

// QueryMeta is the metadata block in batch_queries.json.
type QueryMeta struct {
	EmbeddingModel string `json:"embedding_model"`
	EmbeddingDim   int    `json:"embedding_dim"`
	BatchCount     int    `json:"batch_count"`
}

// QueryBatch is one entry in batch_queries.json batches array.
type QueryBatch struct {
	BatchID           string   `json:"batch_id"`
	Domain            string   `json:"domain"`
	SubDomain         string   `json:"sub_domain"`
	EquationFuncNames []string `json:"equation_func_names"`
}

// ─── LLM output types ─────────────────────────────────────────────────────

// Pass1Result is the LLM enrichment output for one function.
type Pass1Result struct {
	FunctionName        string                     `json:"function_name"`
	FunctionContext     string                     `json:"function_context"`
	Params              map[string]ParamEnrichment `json:"params"`
	ImplicitConstraints []ImplicitConstraint       `json:"implicit_constraints"`
	EdgeCaseBehavior    []string                   `json:"edge_case_behavior"`
}

// ParamEnrichment is enriched metadata for one parameter. EconomicType keeps the
// json:"economic_type" slot but now holds a physics quantity_kind VALUE.
type ParamEnrichment struct {
	PreciseDescription string   `json:"precise_description"`
	CanonicalNames     []string `json:"canonical_names"`
	SourceType         string   `json:"source_type"`
	EconomicType       string   `json:"economic_type"`
	IsNot              []string `json:"is_not"`
	ValidRange         *Range   `json:"valid_range,omitempty"`
	EdgeRange          *Range   `json:"edge_range,omitempty"`
	InvalidConditions  []string `json:"invalid_conditions,omitempty"`
}

// Range is a bounded interval; Min/Max are any (LLM may emit "∞"/"N/A").
type Range struct {
	Min  any    `json:"min,omitempty"`
	Max  any    `json:"max,omitempty"`
	Note string `json:"note,omitempty"`
}

// ImplicitConstraint is a structured implicit rule. Per Bug-Audit C1, LLM-extracted
// constraints default to verification=llm_judge (with a binary judge_rubric) unless
// they carry an AST-safe condition_evaluable; only then may they be formula-verified.
type ImplicitConstraint struct {
	Type               string   `json:"type"`
	Constraint         string   `json:"constraint"`
	Binding            string   `json:"binding"`
	VariablesBound     []string `json:"variables_bound"`
	Verification       string   `json:"verification,omitempty"`        // "llm_judge" (default) | "formula"
	ConditionEvaluable string   `json:"condition_evaluable,omitempty"` // AST-safe Python bool expr (enables formula)
	JudgeRubric        string   `json:"judge_rubric,omitempty"`        // binary yes/no rubric for llm_judge
}

// ─── Final output types ───────────────────────────────────────────────────

// VariableEnrichment is the merged output file variable_enrichment_physics.json.
type VariableEnrichment struct {
	Metadata           OutputMeta             `json:"metadata"`
	Functions          map[string]Pass1Result `json:"functions"`
	VariableCandidates []VariableCandidate    `json:"variable_candidates"`
	VariableDAG        DAGOutput              `json:"variable_dag"`
}

// OutputMeta summarises one enrichment run.
type OutputMeta struct {
	GeneratedAt       string `json:"generated_at"`
	SourceIR          string `json:"source_ir"`
	EquationCount     int    `json:"equation_count"`
	Model             string `json:"model"`
	RAGChunksUsed     int    `json:"rag_chunks_used"`
	TotalInputTokens  int    `json:"total_input_tokens"`
	TotalOutputTokens int    `json:"total_output_tokens"`
}

// VariableCandidate is one deduplicated physics variable. EconomicType keeps the
// json:"economic_type" slot but holds a quantity_kind VALUE.
type VariableCandidate struct {
	CandidateID       string                      `json:"candidate_id"`
	CanonicalName     string                      `json:"canonical_name"`
	SourceType        string                      `json:"source_type"`
	EconomicType      string                      `json:"economic_type"`
	Aliases           []string                    `json:"aliases"`
	BoundToFunctions  []string                    `json:"bound_to_functions"`
	Leaf              bool                        `json:"leaf"`
	Orbit             int                         `json:"orbit"`
	DefiningEquations map[string]DefiningEquation `json:"defining_equations,omitempty"`
}

// DefiningEquation captures the key formula fields for one defining function.
type DefiningEquation struct {
	Formula           string   `json:"formula"`
	ReturnDescription string   `json:"return_description,omitempty"`
	Description       string   `json:"description,omitempty"`
	ComputationSteps  []string `json:"computation_steps,omitempty"`
	Domain            string   `json:"domain,omitempty"`
}

// DAGOutput holds the function-level dependency graph.
type DAGOutput struct {
	Edges       []DAGEdge      `json:"edges"`
	OrbitCounts map[string]int `json:"orbit_counts"`
}

// DAGEdge is one FEEDS_INTO edge between functions.
type DAGEdge struct {
	From        string `json:"from"`
	To          string `json:"to"`
	ViaFunction string `json:"via_function"`
}
