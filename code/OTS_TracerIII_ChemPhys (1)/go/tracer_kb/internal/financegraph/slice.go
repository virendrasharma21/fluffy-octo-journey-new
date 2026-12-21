package financegraph

import (
	"fmt"
	"strings"
)

// SliceBundle is a test-case-ready subgraph: node ids, induced edges, and layer hints.
type SliceBundle struct {
	SliceID       string      `json:"slice_id"`
	SeedIDs       []string    `json:"seed_ids"`
	NodeIDs       []string    `json:"node_ids"`
	Edges         []TypedEdge `json:"edges"`
	LayerIDs      []string    `json:"layer_ids"`
	Rationale     string      `json:"rationale"`
	SchemaVersion string      `json:"schema_version"`
}

// SliceSpec selects a subgraph for RLVR case materialization.
type SliceSpec struct {
	// SeedFuncNames are Python function names (not py:// IDs).
	SeedFuncNames []string
	// MaxNodes caps BFS expansion (0 = unlimited).
	MaxNodes int
	// DomainFilter, if non-empty, keeps only equations whose domain contains this substring (case-insensitive).
	DomainFilter string
	// FollowFEEDSINTO expands along FEEDS_INTO direction (from → to).
	FollowFEEDSINTO bool
	// FollowSHAREDInput includes SHARED_INPUT neighbors.
	FollowSHAREDInput bool
}

// SliceFromDocument performs a deterministic BFS from seeds over selected edge types.
func SliceFromDocument(doc *Document, spec SliceSpec) (*SliceBundle, error) {
	if doc == nil {
		return nil, fmt.Errorf("financegraph: nil document")
	}
	base := ""
	if doc.SourcePy != "" {
		parts := strings.Split(doc.SourcePy, "/")
		base = parts[len(parts)-1]
	}
	idByFunc := make(map[string]string, len(doc.Equations))
	domainOf := make(map[string]string, len(doc.Equations))
	for i := range doc.Equations {
		idByFunc[doc.Equations[i].FuncName] = doc.Equations[i].ID
		domainOf[doc.Equations[i].ID] = doc.Equations[i].Domain
	}

	adj := make(map[string][]string)
	for _, e := range doc.Edges {
		switch e.EdgeType {
		case "FEEDS_INTO":
			if spec.FollowFEEDSINTO {
				adj[e.From] = append(adj[e.From], e.To)
			}
		case "SHARED_INPUT":
			if spec.FollowSHAREDInput {
				adj[e.From] = append(adj[e.From], e.To)
				adj[e.To] = append(adj[e.To], e.From)
			}
		}
	}

	var seeds []string
	for _, name := range spec.SeedFuncNames {
		id, ok := idByFunc[name]
		if !ok {
			return nil, fmt.Errorf("financegraph: unknown seed function %q", name)
		}
		if spec.DomainFilter != "" && !strings.Contains(strings.ToLower(domainOf[id]), strings.ToLower(spec.DomainFilter)) {
			continue
		}
		seeds = append(seeds, id)
	}
	if len(seeds) == 0 {
		return nil, fmt.Errorf("financegraph: no valid seeds after filters")
	}

	visited := make(map[string]struct{})
	queue := append([]string(nil), seeds...)
	for _, s := range seeds {
		visited[s] = struct{}{}
	}

	for len(queue) > 0 && (spec.MaxNodes <= 0 || len(visited) < spec.MaxNodes) {
		cur := queue[0]
		queue = queue[1:]
		for _, nb := range adj[cur] {
			if _, ok := visited[nb]; ok {
				continue
			}
			if spec.DomainFilter != "" && !strings.Contains(strings.ToLower(domainOf[nb]), strings.ToLower(spec.DomainFilter)) {
				continue
			}
			if spec.MaxNodes > 0 && len(visited) >= spec.MaxNodes {
				break
			}
			visited[nb] = struct{}{}
			queue = append(queue, nb)
		}
	}

	nodeSlice := make([]string, 0, len(visited))
	for id := range visited {
		nodeSlice = append(nodeSlice, id)
	}

	inSet := make(map[string]struct{}, len(visited))
	for _, id := range nodeSlice {
		inSet[id] = struct{}{}
	}
	var induced []TypedEdge
	for _, e := range doc.Edges {
		if e.EdgeType != "FEEDS_INTO" && e.EdgeType != "SHARED_INPUT" {
			continue
		}
		_, okA := inSet[e.From]
		_, okB := inSet[e.To]
		if okA && okB {
			induced = append(induced, e)
		}
	}

	layerHit := make(map[string]struct{})
	for _, lid := range doc.Layers {
		for _, mid := range lid.Members {
			if _, ok := inSet[mid]; ok {
				layerHit[lid.LayerID] = struct{}{}
			}
		}
	}
	layers := make([]string, 0, len(layerHit))
	for lid := range layerHit {
		layers = append(layers, lid)
	}

	seedNames := append([]string(nil), spec.SeedFuncNames...)
	rat := fmt.Sprintf("BFS from %v over FEEDS_INTO=%v SHARED_INPUT=%v domain_filter=%q max_nodes=%d",
		seedNames, spec.FollowFEEDSINTO, spec.FollowSHAREDInput, spec.DomainFilter, spec.MaxNodes)

	sliceID := "slice"
	if base != "" {
		sliceID = fmt.Sprintf("%s-%d-nodes", strings.TrimSuffix(base, ".py"), len(nodeSlice))
	}

	return &SliceBundle{
		SliceID:       sliceID,
		SeedIDs:       append([]string(nil), seeds...),
		NodeIDs:       nodeSlice,
		Edges:         induced,
		LayerIDs:      layers,
		Rationale:     rat,
		SchemaVersion: SchemaVersion,
	}, nil
}
