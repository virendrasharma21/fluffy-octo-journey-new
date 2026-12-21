package physicsenrich

import (
	"fmt"
	"sort"
	"strings"
)

// BuildBatchesFromLayers derives enrichment batches from IR layers.
// Layers in the same domain are merged greedily up to maxSize functions.
// Layers larger than maxSize are split into sub-batches.
func BuildBatchesFromLayers(ir *IR, maxSize int) []Batch {
	if maxSize <= 0 {
		maxSize = 20
	}
	feedsInto := buildFeedsIntoAdj(ir)

	byDomain := make(map[string][]Layer)
	for i := range ir.Layers {
		l := &ir.Layers[i]
		byDomain[l.Domain] = append(byDomain[l.Domain], *l)
	}
	domains := make([]string, 0, len(byDomain))
	for d := range byDomain {
		domains = append(domains, d)
	}
	sort.Strings(domains)

	usedIDs := make(map[string]int)
	var batches []Batch

	for _, domain := range domains {
		layers := byDomain[domain]
		sort.Slice(layers, func(i, j int) bool {
			return len(layers[i].Members) > len(layers[j].Members)
		})

		var curFuncs []string
		var curSubs []string

		flush := func() {
			if len(curFuncs) == 0 {
				return
			}
			subdomain := strings.Join(uniqueStr(curSubs), ", ")
			batchID := makeBatchID(domain, subdomain, usedIDs)
			fs := toStrSet(curFuncs)
			batches = append(batches, Batch{
				BatchID:         batchID,
				Domain:          domain,
				SubDomain:       subdomain,
				FuncNames:       append([]string(nil), curFuncs...),
				IntraBatchEdges: computeIntraEdges(curFuncs, fs, feedsInto),
			})
			curFuncs = nil
			curSubs = nil
		}

		for _, layer := range layers {
			funcs := membersToFuncNames(layer.Members)
			if len(funcs) == 0 {
				continue
			}
			if len(funcs) > maxSize {
				flush()
				for i := 0; i < len(funcs); i += maxSize {
					end := i + maxSize
					if end > len(funcs) {
						end = len(funcs)
					}
					chunk := funcs[i:end]
					batchID := makeBatchID(domain, layer.SubDomain, usedIDs)
					fs := toStrSet(chunk)
					batches = append(batches, Batch{
						BatchID:         batchID,
						Domain:          domain,
						SubDomain:       layer.SubDomain,
						FuncNames:       chunk,
						IntraBatchEdges: computeIntraEdges(chunk, fs, feedsInto),
					})
				}
				continue
			}
			if len(curFuncs)+len(funcs) > maxSize {
				flush()
			}
			curFuncs = append(curFuncs, funcs...)
			curSubs = append(curSubs, layer.SubDomain)
		}
		flush()
	}
	return batches
}

// buildBatchesFromQueryIndex converts QueryIndex.Batches → []Batch, computing
// intra-batch FEEDS_INTO edges from the IR. Called by Run when --queries is provided.
func buildBatchesFromQueryIndex(qi *QueryIndex, ir *IR) []Batch {
	feedsInto := buildFeedsIntoAdj(ir)
	batches := make([]Batch, 0, len(qi.Batches))
	for _, qb := range qi.Batches {
		fs := toStrSet(qb.EquationFuncNames)
		batches = append(batches, Batch{
			BatchID:         qb.BatchID,
			Domain:          qb.Domain,
			SubDomain:       qb.SubDomain,
			FuncNames:       qb.EquationFuncNames,
			IntraBatchEdges: computeIntraEdges(qb.EquationFuncNames, fs, feedsInto),
		})
	}
	return batches
}

// buildFeedsIntoAdj builds from → {to} map from IR FEEDS_INTO edges.
// Uses func_name extracted from the py:// URIs.
func buildFeedsIntoAdj(ir *IR) map[string]map[string]bool {
	m := make(map[string]map[string]bool)
	for _, e := range ir.Edges {
		if e.EdgeType != "FEEDS_INTO" {
			continue
		}
		from := funcNameFromURI(e.From)
		to := funcNameFromURI(e.To)
		if m[from] == nil {
			m[from] = make(map[string]bool)
		}
		m[from][to] = true
	}
	return m
}

// computeIntraEdges lists "a -> b" for FEEDS_INTO edges where both endpoints are in funcSet.
func computeIntraEdges(funcs []string, funcSet map[string]bool, feedsInto map[string]map[string]bool) []string {
	var edges []string
	for _, from := range funcs {
		for to := range feedsInto[from] {
			if funcSet[to] {
				edges = append(edges, from+" -> "+to)
			}
		}
	}
	sort.Strings(edges)
	return edges
}

// funcNameFromURI extracts the function name after '#' in a py:// URI.
// "py://file.py#func_name" → "func_name". Falls back to the whole string.
func funcNameFromURI(uri string) string {
	if i := strings.LastIndex(uri, "#"); i >= 0 {
		return uri[i+1:]
	}
	return uri
}

// membersToFuncNames extracts func names from a layer's Members (py:// URIs).
func membersToFuncNames(members []string) []string {
	out := make([]string, 0, len(members))
	for _, m := range members {
		name := funcNameFromURI(m)
		if name != "" {
			out = append(out, name)
		}
	}
	return out
}

// makeBatchID generates a unique batch ID, appending _2, _3, … on collision.
func makeBatchID(domain, subdomain string, used map[string]int) string {
	base := sanitizeSeg(domain) + "__" + sanitizeSeg(subdomain)
	used[base]++
	n := used[base]
	if n == 1 {
		return base
	}
	return fmt.Sprintf("%s_%d", base, n)
}

// sanitizeSeg lowercases s and replaces non-alphanumeric runs with _.
func sanitizeSeg(s string) string {
	var b strings.Builder
	lastU := false
	for _, r := range strings.ToLower(s) {
		if (r >= 'a' && r <= 'z') || (r >= '0' && r <= '9') {
			b.WriteRune(r)
			lastU = false
		} else {
			if !lastU && b.Len() > 0 {
				b.WriteByte('_')
				lastU = true
			}
		}
	}
	return strings.Trim(b.String(), "_")
}

// toStrSet converts a slice to a set.
func toStrSet(ss []string) map[string]bool {
	m := make(map[string]bool, len(ss))
	for _, s := range ss {
		m[s] = true
	}
	return m
}

// uniqueStr returns ss with duplicates removed, preserving first-occurrence order.
func uniqueStr(ss []string) []string {
	seen := make(map[string]bool)
	var out []string
	for _, s := range ss {
		if !seen[s] {
			seen[s] = true
			out = append(out, s)
		}
	}
	return out
}
