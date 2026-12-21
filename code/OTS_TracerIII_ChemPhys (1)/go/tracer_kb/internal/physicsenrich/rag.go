package physicsenrich

import (
	"encoding/json"
	"fmt"
	"math"
	"os"
	"sort"
)

// LoadRAGIndex reads rag_index.json. RAGChunk.UnmarshalJSON converts embeddings.
func LoadRAGIndex(path string) (*RAGIndex, error) {
	raw, err := os.ReadFile(path)
	if err != nil {
		return nil, fmt.Errorf("enrich rag: read %q: %w", path, err)
	}
	var idx RAGIndex
	if err := json.Unmarshal(raw, &idx); err != nil {
		return nil, fmt.Errorf("enrich rag: json %q: %w", path, err)
	}
	if idx.Metadata.TotalChunks == 0 {
		idx.Metadata.TotalChunks = len(idx.Chunks)
	}
	return &idx, nil
}

// LoadQueryIndex reads batch_queries.json. QueryIndex.UnmarshalJSON converts embeddings.
func LoadQueryIndex(path string) (*QueryIndex, error) {
	raw, err := os.ReadFile(path)
	if err != nil {
		return nil, fmt.Errorf("enrich queries: read %q: %w", path, err)
	}
	var q QueryIndex
	if err := json.Unmarshal(raw, &q); err != nil {
		return nil, fmt.Errorf("enrich queries: json %q: %w", path, err)
	}
	return &q, nil
}

// RAGResult is one retrieved chunk with its cosine similarity score.
type RAGResult struct {
	Chunk RAGChunk
	Score float32
}

// Search runs brute-force cosine similarity over all chunks and returns top-K.
func (idx *RAGIndex) Search(queryEmbedding []float32, topK int) []RAGResult {
	if idx == nil || len(idx.Chunks) == 0 {
		return nil
	}
	if topK <= 0 {
		topK = 1
	}
	scored := make([]RAGResult, 0, len(idx.Chunks))
	for _, ch := range idx.Chunks {
		if len(ch.Embedding) == 0 {
			continue
		}
		scored = append(scored, RAGResult{Chunk: ch, Score: CosineSimilarity(queryEmbedding, ch.Embedding)})
	}
	sort.Slice(scored, func(i, j int) bool { return scored[i].Score > scored[j].Score })
	if len(scored) < topK {
		topK = len(scored)
	}
	return scored[:topK]
}

// CosineSimilarity computes dot(a,b)/(||a||*||b||). Returns 0 when either norm is zero.
func CosineSimilarity(a, b []float32) float32 {
	if len(a) != len(b) || len(a) == 0 {
		return 0
	}
	var dot, na, nb float64
	for i := range a {
		af, bf := float64(a[i]), float64(b[i])
		dot += af * bf
		na += af * af
		nb += bf * bf
	}
	if na == 0 || nb == 0 {
		return 0
	}
	return float32(dot / (math.Sqrt(na) * math.Sqrt(nb)))
}
