package graph

import (
	"context"
	"encoding/json"
	"fmt"

	"github.com/neo4j/neo4j-go-driver/v5/neo4j"
	"go.uber.org/zap"

	"tracer-iii/orchestrator/tracer_kb/internal/nodes"
)

const (
	// defaultBatchSize controls how many writes are batched per transaction.
	defaultBatchSize = 50
)

// Neo4jBridge implements the Neo4jPersistenceBridge: idempotent MERGE-based Cypher
// writes for all four node labels and twelve relationship types.
// It is never called directly by goroutines — only via EdgeEmitter.
type Neo4jBridge struct {
	driver    neo4j.DriverWithContext
	batchSize int
	log       *zap.Logger
}

// NewNeo4jBridge opens a Neo4j driver connection.
// uri is e.g. "bolt://localhost:7687".
// auth uses neo4j.BasicAuth(user, password, realm).
func NewNeo4jBridge(ctx context.Context, uri string, auth neo4j.AuthToken, log *zap.Logger) (*Neo4jBridge, error) {
	driver, err := neo4j.NewDriverWithContext(uri, auth)
	if err != nil {
		return nil, fmt.Errorf("neo4j: create driver: %w", err)
	}
	if err := driver.VerifyConnectivity(ctx); err != nil {
		driver.Close(ctx)
		return nil, fmt.Errorf("neo4j: verify connectivity at %s: %w", uri, err)
	}
	log.Info("neo4j connected", zap.String("uri", uri))
	return &Neo4jBridge{
		driver:    driver,
		batchSize: defaultBatchSize,
		log:       log,
	}, nil
}

// Close releases the driver.
func (b *Neo4jBridge) Close(ctx context.Context) error {
	return b.driver.Close(ctx)
}

// WriteEquation MERGEs an EquationNode into Neo4j.
func (b *Neo4jBridge) WriteEquation(n *nodes.EquationNode) error {
	ctx := context.Background()
	bundleJSON := ""
	if n.Bundle != nil {
		if data, err := json.Marshal(n.Bundle); err == nil {
			bundleJSON = string(data)
		}
	}
	_, err := neo4j.ExecuteQuery(ctx, b.driver, `
		MERGE (e:EquationNode {item_id: $item_id})
		SET e.formula              = $formula,
		    e.name                 = $name,
		    e.formal_definition    = $formal_definition,
		    e.use_case             = $use_case,
		    e.domain               = $domain,
		    e.sub_domain           = $sub_domain,
		    e.is_adversarial_trap  = $is_adversarial_trap,
		    e.review_status        = $review_status,
		    e.parent_fragment_uri  = $parent_fragment_uri,
		    e.bundle_json          = $bundle_json,
		    e.updated_at           = timestamp()
	`, map[string]any{
		"item_id":             n.ItemID,
		"formula":             n.Formula,
		"name":                n.Name,
		"formal_definition":   n.FormalDefinition,
		"use_case":            n.UseCase,
		"domain":              n.Domain,
		"sub_domain":          n.SubDomain,
		"is_adversarial_trap": n.IsAdversarialTrap,
		"review_status":       n.ReviewStatus.String(),
		"parent_fragment_uri": n.ParentFragmentURI,
		"bundle_json":         bundleJSON,
	}, neo4j.EagerResultTransformer)
	if err != nil {
		return fmt.Errorf("neo4j: merge equation %s: %w", n.ItemID, err)
	}
	return nil
}

// WriteVariable MERGEs a VariableNode.
func (b *Neo4jBridge) WriteVariable(n *nodes.VariableNode) error {
	ctx := context.Background()
	_, err := neo4j.ExecuteQuery(ctx, b.driver, `
		MERGE (v:VariableNode {name: $name})
		SET v.domain          = $domain,
		    v.definition      = $definition,
		    v.source_url      = $source_url,
		    v.xbrl_element_id = $xbrl_element_id,
		    v.review_status   = $review_status,
		    v.updated_at      = timestamp()
	`, map[string]any{
		"name":            n.Name,
		"domain":          n.Domain,
		"definition":      n.Definition,
		"source_url":      n.SourceURL,
		"xbrl_element_id": n.XBRLElementID,
		"review_status":   n.ReviewStatus.String(),
	}, neo4j.EagerResultTransformer)
	if err != nil {
		return fmt.Errorf("neo4j: merge variable %s: %w", n.Name, err)
	}
	return nil
}

// WriteTerm MERGEs a TermNode.
func (b *Neo4jBridge) WriteTerm(n *nodes.TermNode) error {
	ctx := context.Background()
	_, err := neo4j.ExecuteQuery(ctx, b.driver, `
		MERGE (t:TermNode {type_id: $type_id})
		SET t.display_name    = $display_name,
		    t.definition      = $definition,
		    t.domain          = $domain,
		    t.xbrl_element_id = $xbrl_element_id,
		    t.fasb_reference  = $fasb_reference,
		    t.ifrs_reference  = $ifrs_reference,
		    t.review_status   = $review_status,
		    t.updated_at      = timestamp()
	`, map[string]any{
		"type_id":         n.TypeID,
		"display_name":    n.DisplayName,
		"definition":      n.Definition,
		"domain":          n.Domain,
		"xbrl_element_id": n.XBRLElementID,
		"fasb_reference":  n.FASBReference,
		"ifrs_reference":  n.IFRSReference,
		"review_status":   n.ReviewStatus.String(),
	}, neo4j.EagerResultTransformer)
	if err != nil {
		return fmt.Errorf("neo4j: merge term %s: %w", n.TypeID, err)
	}
	return nil
}

// WriteConstraint MERGEs a ConstraintNode.
func (b *Neo4jBridge) WriteConstraint(n *nodes.ConstraintNode) error {
	ctx := context.Background()
	_, err := neo4j.ExecuteQuery(ctx, b.driver, `
		MERGE (c:ConstraintNode {constraint_id: $constraint_id})
		SET c.source_type     = $source_type,
		    c.description     = $description,
		    c.visibility      = $visibility,
		    c.binary_question = $binary_question,
		    c.verification    = $verification,
		    c.derivation      = $derivation,
		    c.kb_item_id      = $kb_item_id,
		    c.review_status   = $review_status,
		    c.updated_at      = timestamp()
	`, map[string]any{
		"constraint_id":   n.ConstraintID,
		"source_type":     n.SourceType.String(),
		"description":     n.Description,
		"visibility":      n.Visibility.String(),
		"binary_question": n.BinaryQuestion,
		"verification":    n.Verification,
		"derivation":      n.Derivation,
		"kb_item_id":      n.KBItemID,
		"review_status":   n.ReviewStatus.String(),
	}, neo4j.EagerResultTransformer)
	if err != nil {
		return fmt.Errorf("neo4j: merge constraint %s: %w", n.ConstraintID, err)
	}
	return nil
}

// WriteEdges writes a batch of edges as MERGE Cypher statements.
// Each edge type uses the appropriate Cypher relationship label.
func (b *Neo4jBridge) WriteEdges(edges []Edge) error {
	if len(edges) == 0 {
		return nil
	}
	ctx := context.Background()
	// Process in batches to avoid large transactions.
	for i := 0; i < len(edges); i += b.batchSize {
		end := i + b.batchSize
		if end > len(edges) {
			end = len(edges)
		}
		if err := b.writeEdgeBatch(ctx, edges[i:end]); err != nil {
			return err
		}
	}
	return nil
}

// writeEdgeBatch writes a single batch of edges in one transaction.
func (b *Neo4jBridge) writeEdgeBatch(ctx context.Context, batch []Edge) error {
	session := b.driver.NewSession(ctx, neo4j.SessionConfig{})
	defer session.Close(ctx)

	_, err := session.ExecuteWrite(ctx, func(tx neo4j.ManagedTransaction) (any, error) {
		for _, edge := range batch {
			cypher := edgeCypher(edge.Type)
			if cypher == "" {
				b.log.Warn("unknown edge type — skipping", zap.String("type", string(edge.Type)))
				continue
			}
			params := map[string]any{
				"from_id":    edge.FromID,
				"to_id":      edge.ToID,
				"provenance": edge.Provenance,
			}
			for k, v := range edge.Properties {
				params[k] = v
			}
			if _, err := tx.Run(ctx, cypher, params); err != nil {
				return nil, fmt.Errorf("write edge %s-[%s]->%s: %w",
					edge.FromID, edge.Type, edge.ToID, err)
			}
		}
		return nil, nil
	})
	return err
}

// edgeCypher returns the MERGE Cypher for a given edge type.
// Node lookup keys vary by label: EquationNode uses item_id, VariableNode uses name,
// TermNode uses type_id, ConstraintNode uses constraint_id.
func edgeCypher(et EdgeType) string {
	switch et {
	case EdgeUsesVariable:
		return `MATCH (a:EquationNode {item_id: $from_id}), (b:VariableNode {name: $to_id})
		         MERGE (a)-[r:USES_VARIABLE]->(b) SET r.provenance=$provenance`
	case EdgeSharedVariable:
		return `MATCH (a:EquationNode {item_id: $from_id}), (b:EquationNode {item_id: $to_id})
		         MERGE (a)-[r:SHARED_VARIABLE]-(b) SET r.provenance=$provenance`
	case EdgeDependency:
		return `MATCH (a:EquationNode {item_id: $from_id}), (b:EquationNode {item_id: $to_id})
		         MERGE (a)-[r:DEPENDENCY]->(b) SET r.provenance=$provenance`
	case EdgeIsomorphicTrap:
		return `MATCH (a:EquationNode {item_id: $from_id}), (b:EquationNode {item_id: $to_id})
		         MERGE (a)-[r:ISOMORPHIC_TRAP]->(b) SET r.provenance=$provenance`
	case EdgeTermConflicts:
		return `MATCH (a:TermNode {type_id: $from_id}), (b:TermNode {type_id: $to_id})
		         MERGE (a)-[r:TERM_CONFLICTS]-(b) SET r.provenance=$provenance`
	case EdgeDomainException:
		return `MATCH (a:EquationNode {item_id: $from_id}), (b:ConstraintNode {constraint_id: $to_id})
		         MERGE (a)-[r:DOMAIN_EXCEPTION]->(b) SET r.provenance=$provenance`
	case EdgeProcedureContains:
		return `MATCH (a:ConstraintNode {constraint_id: $from_id}), (b:ConstraintNode {constraint_id: $to_id})
		         MERGE (a)-[r:PROCEDURE_CONTAINS]->(b) SET r.provenance=$provenance`
	case EdgeSharedInput:
		return `MATCH (a:ConstraintNode {constraint_id: $from_id}), (b:ConstraintNode {constraint_id: $to_id})
		         MERGE (a)-[r:SHARED_INPUT]-(b) SET r.provenance=$provenance`
	case EdgeEnables:
		return `MATCH (a:ConstraintNode {constraint_id: $from_id}), (b:ConstraintNode {constraint_id: $to_id})
		         MERGE (a)-[r:ENABLES]->(b) SET r.provenance=$provenance`
	case EdgeConsistency:
		return `MATCH (a:ConstraintNode {constraint_id: $from_id}), (b:ConstraintNode {constraint_id: $to_id})
		         MERGE (a)-[r:CONSISTENCY]-(b) SET r.provenance=$provenance`
	case EdgeConflicts:
		return `MATCH (a:ConstraintNode {constraint_id: $from_id}), (b:ConstraintNode {constraint_id: $to_id})
		         MERGE (a)-[r:CONFLICTS]-(b) SET r.provenance=$provenance`
	case EdgeOverrides:
		return `MATCH (a:ConstraintNode {constraint_id: $from_id}), (b:ConstraintNode {constraint_id: $to_id})
		         MERGE (a)-[r:OVERRIDES]->(b) SET r.provenance=$provenance`
	default:
		return ""
	}
}
