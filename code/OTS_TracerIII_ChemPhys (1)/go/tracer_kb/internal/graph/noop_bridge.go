package graph

import (
	"context"

	"go.uber.org/zap"

	"tracer-iii/orchestrator/tracer_kb/internal/nodes"
)

// NoopNeo4jBridge discards all writes. Use when NEO4J_SKIP=1 for local runs without a database.
type NoopNeo4jBridge struct {
	log *zap.Logger
}

// NewNoopNeo4jBridge returns a persistence sink that logs at debug level and drops data.
func NewNoopNeo4jBridge(log *zap.Logger) *NoopNeo4jBridge {
	return &NoopNeo4jBridge{log: log}
}

// Close is a no-op.
func (NoopNeo4jBridge) Close(context.Context) error { return nil }

// WriteEquation implements Neo4jWriter.
func (n *NoopNeo4jBridge) WriteEquation(eq *nodes.EquationNode) error {
	if n.log != nil {
		n.log.Debug("neo4j noop: equation", zap.String("item_id", eq.ItemID))
	}
	return nil
}

// WriteVariable implements Neo4jWriter.
func (n *NoopNeo4jBridge) WriteVariable(v *nodes.VariableNode) error {
	if n.log != nil {
		n.log.Debug("neo4j noop: variable", zap.String("name", v.Name))
	}
	return nil
}

// WriteTerm implements Neo4jWriter.
func (n *NoopNeo4jBridge) WriteTerm(t *nodes.TermNode) error {
	if n.log != nil {
		n.log.Debug("neo4j noop: term", zap.String("type_id", t.TypeID))
	}
	return nil
}

// WriteConstraint implements Neo4jWriter.
func (n *NoopNeo4jBridge) WriteConstraint(c *nodes.ConstraintNode) error {
	if n.log != nil {
		n.log.Debug("neo4j noop: constraint", zap.String("id", c.ConstraintID))
	}
	return nil
}

// WriteEdges implements Neo4jWriter.
func (n *NoopNeo4jBridge) WriteEdges(edges []Edge) error {
	if n.log != nil {
		n.log.Debug("neo4j noop: edges", zap.Int("count", len(edges)))
	}
	return nil
}
