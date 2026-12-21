package graph

import (
	"context"

	"tracer-iii/orchestrator/tracer_kb/internal/nodes"
)

// Neo4jWriter persists committed nodes and edges. Implemented by Neo4jBridge and NoopNeo4jBridge.
type Neo4jWriter interface {
	WriteEquation(n *nodes.EquationNode) error
	WriteVariable(n *nodes.VariableNode) error
	WriteTerm(n *nodes.TermNode) error
	WriteConstraint(n *nodes.ConstraintNode) error
	WriteEdges(edges []Edge) error
}

// Neo4jPersistCloser is a writer that must be closed after the pipeline run.
type Neo4jPersistCloser interface {
	Neo4jWriter
	Close(ctx context.Context) error
}
