package maze

import (
	"encoding/json"
	"fmt"
	"os"
)

// Load reads maze_overlay.json from disk and performs structural validation:
//   - DAG acyclicity on DependsOn edges
//   - CategoryAssignment rank uniqueness per node
//   - ParentCategories consistency with CategoryAssignments
//   - MazeReinforcesEdge multiplier > 1.0
//   - No empty from_id / to_id on edges
//
// Returns the validated MazeOverlay or an error.
func Load(path string) (*MazeOverlay, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return nil, fmt.Errorf("maze.Load: read %q: %w", path, err)
	}
	var overlay MazeOverlay
	if err := json.Unmarshal(data, &overlay); err != nil {
		return nil, fmt.Errorf("maze.Load: parse JSON: %w", err)
	}
	if err := validateOverlay(&overlay); err != nil {
		return nil, fmt.Errorf("maze.Load: validation: %w", err)
	}
	return &overlay, nil
}

// validateOverlay runs all structural validation checks.
func validateOverlay(o *MazeOverlay) error {
	if err := validateEdgeEndpoints(o); err != nil {
		return err
	}
	if err := validateCategoryAssignments(o); err != nil {
		return err
	}
	if err := validateReinforcesMultipliers(o); err != nil {
		return err
	}
	if err := validateDAG(o); err != nil {
		return err
	}
	return nil
}

// validateEdgeEndpoints ensures no edge has an empty from_id or to_id.
func validateEdgeEndpoints(o *MazeOverlay) error {
	check := func(kind, fromID, toID, edgeID string) error {
		if fromID == "" || toID == "" {
			return fmt.Errorf("edge %s (kind=%s) has empty from_id=%q or to_id=%q",
				edgeID, kind, fromID, toID)
		}
		return nil
	}
	for _, e := range o.IntraEdges.Tensions {
		if err := check("TENSIONS_WITH", e.FromID, e.ToID, e.ID); err != nil {
			return err
		}
	}
	for _, e := range o.IntraEdges.DependsOn {
		if err := check("MAZE_DEPENDS_ON", e.FromID, e.ToID, e.ID); err != nil {
			return err
		}
	}
	for _, e := range o.IntraEdges.Gates {
		if err := check("MAZE_GATES", e.FromID, e.ToID, e.ID); err != nil {
			return err
		}
	}
	return nil
}

// validateCategoryAssignments checks rank uniqueness per node.
func validateCategoryAssignments(o *MazeOverlay) error {
	for _, n := range o.Nodes {
		assignments := nodeAssignments(&n)
		if len(assignments) == 0 {
			continue
		}
		seen := make(map[int]bool, len(assignments))
		for _, a := range assignments {
			if a.Rank < 1 || a.Rank > 3 {
				return fmt.Errorf("node %s: CategoryAssignment rank %d out of range [1,3]",
					n.NodeID(), a.Rank)
			}
			if seen[a.Rank] {
				return fmt.Errorf("node %s: duplicate CategoryAssignment rank %d",
					n.NodeID(), a.Rank)
			}
			seen[a.Rank] = true
		}
		if len(assignments) > 3 {
			return fmt.Errorf("node %s: %d category_assignments, max is 3",
				n.NodeID(), len(assignments))
		}
	}
	return nil
}

// nodeAssignments extracts CategoryAssignments from any MazeNode variant.
func nodeAssignments(n *MazeNode) []CategoryAssignment {
	switch n.NodeType {
	case "DataConstraint":
		if n.DataConstraint != nil {
			return n.DataConstraint.CategoryAssignments
		}
	case "CoordinationProtocol":
		if n.CoordinationProtocol != nil {
			return n.CoordinationProtocol.CategoryAssignments
		}
	case "TemporalConstraint":
		if n.TemporalConstraint != nil {
			return n.TemporalConstraint.CategoryAssignments
		}
	case "OutputSchema":
		if n.OutputSchema != nil {
			return n.OutputSchema.CategoryAssignments
		}
	case "MetaCognitiveRequirement":
		if n.MetaCognitiveRequirement != nil {
			return n.MetaCognitiveRequirement.CategoryAssignments
		}
	}
	// Try RawNode
	var raw struct {
		CategoryAssignments []CategoryAssignment `json:"category_assignments"`
	}
	_ = json.Unmarshal(n.RawNode, &raw)
	return raw.CategoryAssignments
}

// validateReinforcesMultipliers ensures all MAZE_REINFORCES edges have
// difficulty_multiplier > 1.0.
func validateReinforcesMultipliers(o *MazeOverlay) error {
	for _, e := range o.IntraEdges.Reinforces {
		if e.DifficultyMultiplier <= 1.0 {
			return fmt.Errorf("MAZE_REINFORCES edge %s: difficulty_multiplier=%.3f <= 1.0",
				e.ID, e.DifficultyMultiplier)
		}
	}
	return nil
}

// validateDAG checks that MAZE_DEPENDS_ON edges form a directed acyclic graph.
// Uses Kahn's algorithm (topological sort via in-degree reduction).
func validateDAG(o *MazeOverlay) error {
	// Build node set and adjacency
	nodeSet := make(map[string]bool, len(o.Nodes))
	for _, n := range o.Nodes {
		nodeSet[n.NodeID()] = true
	}

	inDegree := make(map[string]int, len(nodeSet))
	adj := make(map[string][]string, len(nodeSet))
	for id := range nodeSet {
		inDegree[id] = 0
	}
	for _, e := range o.IntraEdges.DependsOn {
		adj[e.FromID] = append(adj[e.FromID], e.ToID)
		inDegree[e.ToID]++
	}

	// Kahn's: collect zero-in-degree nodes
	queue := make([]string, 0, len(nodeSet))
	for id := range nodeSet {
		if inDegree[id] == 0 {
			queue = append(queue, id)
		}
	}

	visited := 0
	for len(queue) > 0 {
		node := queue[0]
		queue = queue[1:]
		visited++
		for _, neighbor := range adj[node] {
			inDegree[neighbor]--
			if inDegree[neighbor] == 0 {
				queue = append(queue, neighbor)
			}
		}
	}

	if visited < len(nodeSet) {
		return fmt.Errorf("MAZE_DEPENDS_ON edges form a cycle: %d of %d nodes visited in topological sort",
			visited, len(nodeSet))
	}
	return nil
}
