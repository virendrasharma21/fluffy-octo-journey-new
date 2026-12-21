//! DKG bulk similarity + fuzzy name matching.
//!
//! Exposes two primary operations:
//!
//! - [`cosine_top_k`] — for a single query vector, return the top-k rows from
//!   a corpus matrix ranked by cosine similarity. Used by the per-request HTTP
//!   server during enrichment.
//!
//! - [`bulk_match`] — for all query rows at once, compute the full cosine
//!   similarity matrix vs. a corpus matrix and emit every `(query, corpus)`
//!   pair whose combined score (cosine × fuzzy name) exceeds a threshold.
//!   Used by the pass-0 batch extract matcher.
//!
//! Both operations assume the input vectors are **L2-normalised** (so cosine
//! similarity reduces to a dot product). The caller is responsible for
//! normalisation — see [`l2_normalize_rows`].
//!
//! Fuzzy name matching uses the Jaro-Winkler distance from the `strsim`
//! crate. Scores are in `[0.0, 1.0]`, higher is better. A name is first
//! normalised via [`normalize_name`] which lower-cases, strips punctuation,
//! and collapses whitespace — tuned for financial variable names.

use ndarray::{Array2, ArrayView1, ArrayView2};
use rayon::prelude::*;
use serde::{Deserialize, Serialize};

/// A single `(query_idx, corpus_idx)` match with its scores.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Match {
    pub query_idx: usize,
    pub corpus_idx: usize,
    pub cosine: f32,
    pub name_score: f32,
    pub combined: f32,
}

/// Parameters for `bulk_match`.
#[derive(Debug, Clone)]
pub struct BulkMatchParams<'a> {
    /// Query embeddings, shape (n_queries, dim). Must be L2-normalised.
    pub query_matrix: ArrayView2<'a, f32>,
    /// Corpus embeddings, shape (n_corpus, dim). Must be L2-normalised.
    pub corpus_matrix: ArrayView2<'a, f32>,
    /// Canonical names for each query row, used for fuzzy match.
    pub query_names: &'a [String],
    /// Canonical names for each corpus row, used for fuzzy match.
    pub corpus_names: &'a [String],
    /// Minimum cosine similarity required to emit a match.
    pub min_cosine: f32,
    /// Minimum fuzzy name score required to emit a match.
    pub min_name_score: f32,
    /// Weight of the cosine score in the combined output. The name score
    /// gets `1.0 - cosine_weight`.
    pub cosine_weight: f32,
    /// Maximum number of matches to retain per query, ordered by
    /// `combined` descending.
    pub top_k_per_query: usize,
}

/// Lowercase, strip punctuation, collapse whitespace. Deterministic and
/// cheap. Applied to both sides before fuzzy matching.
pub fn normalize_name(raw: &str) -> String {
    let mut out = String::with_capacity(raw.len());
    let mut last_was_space = true;
    for ch in raw.chars() {
        if ch.is_alphanumeric() {
            for lc in ch.to_lowercase() {
                out.push(lc);
            }
            last_was_space = false;
        } else if !last_was_space {
            out.push(' ');
            last_was_space = true;
        }
    }
    if out.ends_with(' ') {
        out.pop();
    }
    out
}

/// Jaro-Winkler similarity on normalised names. Returns a score in `[0.0, 1.0]`.
pub fn name_similarity(a: &str, b: &str) -> f32 {
    let na = normalize_name(a);
    let nb = normalize_name(b);
    if na.is_empty() || nb.is_empty() {
        return 0.0;
    }
    strsim::jaro_winkler(&na, &nb) as f32
}

/// In-place L2-normalize every row. Rows whose norm is zero are left alone.
pub fn l2_normalize_rows(matrix: &mut Array2<f32>) {
    for mut row in matrix.axis_iter_mut(ndarray::Axis(0)) {
        let norm: f32 = row.iter().map(|x| x * x).sum::<f32>().sqrt();
        if norm > 0.0 {
            row.mapv_inplace(|x| x / norm);
        }
    }
}

/// For a single already-normalised query vector, return the top-k corpus rows
/// by cosine similarity. The corpus matrix must be L2-normalised.
pub fn cosine_top_k(
    query: ArrayView1<'_, f32>,
    corpus: ArrayView2<'_, f32>,
    k: usize,
) -> Vec<(usize, f32)> {
    let n = corpus.nrows();
    // Dot product row-wise via ndarray's built-in multi-threaded dot when
    // BLAS is linked, or the plain loop otherwise. The explicit loop is
    // adequate for our scale (~8k rows) and doesn't require BLAS.
    let mut scores: Vec<(usize, f32)> = (0..n)
        .into_par_iter()
        .map(|i| {
            let row = corpus.row(i);
            let dot: f32 = row.iter().zip(query.iter()).map(|(a, b)| a * b).sum();
            (i, dot)
        })
        .collect();

    let k = k.min(scores.len());
    // Partial sort: place the top-k at the start, then sort just those.
    scores.select_nth_unstable_by(k.saturating_sub(1).max(0), |a, b| {
        b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal)
    });
    scores.truncate(k);
    scores.sort_unstable_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));
    scores
}

/// Bulk match: for each query row, find all corpus rows whose combined
/// (cosine, name) score exceeds the thresholds. Parallel across queries.
pub fn bulk_match(params: &BulkMatchParams<'_>) -> Vec<Match> {
    assert_eq!(
        params.query_matrix.nrows(),
        params.query_names.len(),
        "query_matrix rows must match query_names length"
    );
    assert_eq!(
        params.corpus_matrix.nrows(),
        params.corpus_names.len(),
        "corpus_matrix rows must match corpus_names length"
    );
    assert_eq!(
        params.query_matrix.ncols(),
        params.corpus_matrix.ncols(),
        "query and corpus must share embedding dim"
    );

    let cosine_weight = params.cosine_weight.clamp(0.0, 1.0);
    let name_weight = 1.0 - cosine_weight;
    let min_cosine = params.min_cosine;
    let min_name = params.min_name_score;
    let top_k = params.top_k_per_query.max(1);

    // Process queries in parallel; each query evaluates the whole corpus
    // serially (ndarray views are cheap to clone, and rayon gives us the
    // outer fan-out for free).
    (0..params.query_matrix.nrows())
        .into_par_iter()
        .flat_map_iter(|qi| {
            let q_row = params.query_matrix.row(qi);
            let q_name = &params.query_names[qi];

            let mut local: Vec<Match> = Vec::with_capacity(top_k * 2);
            for ci in 0..params.corpus_matrix.nrows() {
                let c_row = params.corpus_matrix.row(ci);
                let cosine: f32 = q_row
                    .iter()
                    .zip(c_row.iter())
                    .map(|(a, b)| a * b)
                    .sum();
                if cosine < min_cosine {
                    continue;
                }
                let name_score = name_similarity(q_name, &params.corpus_names[ci]);
                if name_score < min_name {
                    continue;
                }
                let combined = cosine_weight * cosine + name_weight * name_score;
                local.push(Match {
                    query_idx: qi,
                    corpus_idx: ci,
                    cosine,
                    name_score,
                    combined,
                });
            }

            // Sort descending by combined, keep top_k.
            local.sort_unstable_by(|a, b| {
                b.combined
                    .partial_cmp(&a.combined)
                    .unwrap_or(std::cmp::Ordering::Equal)
            });
            local.truncate(top_k);
            local.into_iter()
        })
        .collect()
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

#[cfg(test)]
mod tests {
    use super::*;
    use ndarray::arr2;

    fn unit(v: &[f32]) -> Vec<f32> {
        let n: f32 = v.iter().map(|x| x * x).sum::<f32>().sqrt();
        if n > 0.0 {
            v.iter().map(|x| x / n).collect()
        } else {
            v.to_vec()
        }
    }

    #[test]
    fn normalize_name_basics() {
        assert_eq!(normalize_name("Risk-Free Rate"), "risk free rate");
        assert_eq!(normalize_name("  R_f  "), "r f");
        assert_eq!(normalize_name("WACC"), "wacc");
        assert_eq!(normalize_name("Cost of Equity (R_e)"), "cost of equity r e");
    }

    #[test]
    fn name_similarity_exact_match() {
        let s = name_similarity("risk-free rate", "risk-free rate");
        assert!((s - 1.0).abs() < 1e-6, "expected exact match, got {s}");
    }

    #[test]
    fn name_similarity_close_match() {
        let s = name_similarity("risk free rate", "risk-free rate");
        assert!(s > 0.9, "expected >0.9, got {s}");
    }

    #[test]
    fn name_similarity_different() {
        let s = name_similarity("risk-free rate", "tax rate");
        assert!(s < 0.85, "expected <0.85, got {s}");
    }

    #[test]
    fn cosine_top_k_simple() {
        // Corpus: three 2-d unit vectors pointing (1,0), (0,1), (1,1)/sqrt(2)
        let corpus = arr2(&[
            unit(&[1.0, 0.0]).try_into().unwrap_or([1.0_f32, 0.0]),
            unit(&[0.0, 1.0]).try_into().unwrap_or([0.0_f32, 1.0]),
            unit(&[1.0, 1.0]).try_into().unwrap_or([1.0_f32 / 2f32.sqrt(), 1.0 / 2f32.sqrt()]),
        ]);
        let q_vec = unit(&[1.0, 0.1]);
        let query = ndarray::arr1(&[q_vec[0], q_vec[1]]);

        let top = cosine_top_k(query.view(), corpus.view(), 2);
        assert_eq!(top.len(), 2);
        // (1,0) should be the closest to (1, 0.1)
        assert_eq!(top[0].0, 0);
        // (1,1)/sqrt(2) should be second
        assert_eq!(top[1].0, 2);
    }

    #[test]
    fn bulk_match_fuses_cosine_and_name() {
        // Two queries and three corpus rows. The first query matches corpus[0]
        // both semantically (same vector) and by name.
        let q = Array2::from_shape_vec(
            (2, 2),
            vec![1.0_f32, 0.0, 0.0, 1.0],
        )
        .unwrap();
        let c = Array2::from_shape_vec(
            (3, 2),
            vec![1.0_f32, 0.0, 0.1, 0.99, -1.0, 0.0],
        )
        .unwrap();
        // Already ~unit-length enough for the test.
        let q_names = vec!["risk-free rate".to_string(), "dividend yield".to_string()];
        let c_names = vec![
            "risk-free rate".to_string(),
            "dividend yield".to_string(),
            "something unrelated".to_string(),
        ];

        let matches = bulk_match(&BulkMatchParams {
            query_matrix: q.view(),
            corpus_matrix: c.view(),
            query_names: &q_names,
            corpus_names: &c_names,
            min_cosine: 0.5,
            min_name_score: 0.7,
            cosine_weight: 0.6,
            top_k_per_query: 3,
        });

        // Query 0 should match corpus 0; query 1 should match corpus 1. The
        // unrelated corpus row 2 should not appear.
        assert!(matches.iter().any(|m| m.query_idx == 0 && m.corpus_idx == 0));
        assert!(matches.iter().any(|m| m.query_idx == 1 && m.corpus_idx == 1));
        assert!(!matches.iter().any(|m| m.corpus_idx == 2));
    }

    #[test]
    fn l2_normalize_is_idempotent() {
        let mut m = Array2::from_shape_vec((2, 3), vec![3.0_f32, 4.0, 0.0, 0.0, 0.0, 5.0]).unwrap();
        l2_normalize_rows(&mut m);
        // row 0: magnitude was 5, so expect 0.6, 0.8, 0
        assert!((m[[0, 0]] - 0.6).abs() < 1e-6);
        assert!((m[[0, 1]] - 0.8).abs() < 1e-6);
        // row 1: (0,0,5) -> (0,0,1)
        assert!((m[[1, 2]] - 1.0).abs() < 1e-6);

        let mut m2 = m.clone();
        l2_normalize_rows(&mut m2);
        for (a, b) in m.iter().zip(m2.iter()) {
            assert!((a - b).abs() < 1e-6);
        }
    }
}
