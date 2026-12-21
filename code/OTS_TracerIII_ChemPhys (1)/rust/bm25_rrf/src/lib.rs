//! tracer_bm25 — Production BM25Okapi + RRF, exposed as a Python extension via PyO3.
//!
//! Rayon parallelises scoring across the corpus; SIMD-friendly f32 accumulation.
//! Build: `maturin develop --release` from rust/bm25_rrf/
use pyo3::prelude::*;
use rayon::prelude::*;
use std::collections::HashMap;

/// BM25Okapi with k1=1.5, b=0.75.
#[pyclass]
pub struct BM25Index {
    /// Tokenised corpus: each doc is a list of token strings.
    tokenised: Vec<Vec<String>>,
    /// doc_ids parallel to tokenised.
    doc_ids: Vec<String>,
    /// Inverse document frequency per term.
    idf: HashMap<String, f32>,
    /// Average document length (tokens).
    avgdl: f32,
    /// BM25 k1 parameter.
    k1: f32,
    /// BM25 b parameter.
    b: f32,
}

#[pymethods]
impl BM25Index {
    #[new]
    #[pyo3(signature = (k1=1.5, b=0.75))]
    pub fn new(k1: f32, b: f32) -> Self {
        Self {
            tokenised: Vec::new(),
            doc_ids: Vec::new(),
            idf: HashMap::new(),
            avgdl: 0.0,
            k1,
            b,
        }
    }

    /// Build the index from a list of (chunk_id, text) pairs.
    pub fn build(&mut self, docs: Vec<(String, String)>) {
        self.doc_ids = docs.iter().map(|(id, _)| id.clone()).collect();
        self.tokenised = docs
            .iter()
            .map(|(_, text)| tokenise(text))
            .collect();

        let n = self.tokenised.len() as f32;
        let total_len: usize = self.tokenised.iter().map(|t| t.len()).sum();
        self.avgdl = if n > 0.0 { total_len as f32 / n } else { 1.0 };

        // IDF: log((N - df + 0.5) / (df + 0.5) + 1)
        let mut df: HashMap<String, usize> = HashMap::new();
        for doc in &self.tokenised {
            let unique: std::collections::HashSet<_> = doc.iter().cloned().collect();
            for term in unique {
                *df.entry(term).or_insert(0) += 1;
            }
        }
        self.idf = df
            .into_iter()
            .map(|(term, freq)| {
                let idf = ((n - freq as f32 + 0.5) / (freq as f32 + 0.5) + 1.0).ln();
                (term, idf.max(0.0))
            })
            .collect();
    }

    /// Score query against corpus. Returns (chunk_id, normalised_score) sorted descending.
    pub fn search(&self, query: &str, top_k: usize) -> Vec<(String, f32)> {
        let q_tokens = tokenise(query);
        if q_tokens.is_empty() || self.tokenised.is_empty() {
            return Vec::new();
        }

        // Parallel scoring via Rayon.
        let mut scores: Vec<(usize, f32)> = self
            .tokenised
            .par_iter()
            .enumerate()
            .map(|(idx, doc)| {
                let dl = doc.len() as f32;
                let norm = 1.0 - self.b + self.b * dl / self.avgdl;
                let score: f32 = q_tokens
                    .iter()
                    .filter_map(|t| self.idf.get(t))
                    .zip(q_tokens.iter().map(|t| doc.iter().filter(|d| *d == t).count() as f32))
                    .map(|(idf, tf)| idf * (tf * (self.k1 + 1.0)) / (tf + self.k1 * norm))
                    .sum();
                (idx, score)
            })
            .collect();

        // Sort descending, take top_k.
        scores.sort_unstable_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));
        scores.truncate(top_k);

        // Normalise to [0, 1].
        let max_score = scores.first().map(|(_, s)| *s).unwrap_or(1.0);
        let denom = if max_score > 0.0 { max_score } else { 1.0 };

        scores
            .into_iter()
            .map(|(idx, s)| (self.doc_ids[idx].clone(), s / denom))
            .collect()
    }

    /// Number of indexed documents.
    pub fn len(&self) -> usize {
        self.tokenised.len()
    }

    pub fn is_empty(&self) -> bool {
        self.tokenised.is_empty()
    }
}

/// Reciprocal Rank Fusion over multiple ranked lists.
///
/// `ranked_lists`: list of lists of (chunk_id, score).
/// `k`: RRF constant (default 60).
/// Returns merged list sorted by fused score descending.
#[pyfunction]
#[pyo3(signature = (ranked_lists, k=60))]
pub fn rrf_merge(ranked_lists: Vec<Vec<(String, f32)>>, k: usize) -> Vec<(String, f32)> {
    let mut fused: HashMap<String, f32> = HashMap::new();
    for list in &ranked_lists {
        for (rank, (chunk_id, _)) in list.iter().enumerate() {
            *fused.entry(chunk_id.clone()).or_insert(0.0) += 1.0 / (k + rank + 1) as f32;
        }
    }
    let mut result: Vec<(String, f32)> = fused.into_iter().collect();
    result.sort_unstable_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));
    result
}

fn tokenise(text: &str) -> Vec<String> {
    text.to_lowercase()
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| s.len() > 1)
        .map(str::to_string)
        .collect()
}

#[pymodule]
fn tracer_bm25(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<BM25Index>()?;
    m.add_function(wrap_pyfunction!(rrf_merge, m)?)?;
    Ok(())
}
