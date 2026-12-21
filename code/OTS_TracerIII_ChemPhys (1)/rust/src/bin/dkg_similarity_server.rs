//! dkg_similarity_server — per-request similarity HTTP server.
//!
//! Used by the Go `dkg_rag` fan-out service during enrichment. Holds one or
//! more corpus matrices in memory (loaded at startup from Arrow IPC files)
//! and answers `POST /similarity/top_k` requests from Go by running a
//! cosine top-k against the loaded corpus.
//!
//! This exists because Go doesn't have a native LanceDB SDK, so instead of
//! bolting LanceDB access into Go we serve a thin HTTP layer over the same
//! Rust `similarity` crate used by the batch matcher. Corpus data is read
//! once at startup via the same Arrow IPC format, so it plays cleanly with
//! the existing LanceDB → Arrow IPC handoff pattern.
//!
//! Endpoints:
//!
//!   GET  /health           — returns { corpus: <name>, n_rows, embed_dim }
//!   POST /similarity/top_k — { query: [f32; D], k: u32 } -> [{ idx, id, score }]
//!
//! At startup the binary loads a single named corpus from an Arrow IPC file.
//! Multi-corpus support is a follow-up; for now, we run one server per
//! corpus (cheap: each corpus is ~30 MB for chunks, ~35 MB for source_extracts).

#![forbid(unsafe_code)]

use std::collections::HashMap;
use std::fs::File;
use std::net::SocketAddr;
use std::path::PathBuf;
use std::sync::Arc;

use anyhow::{anyhow, Context, Result};
use arrow_array::{Array, FixedSizeListArray, Float32Array, StringArray};
use arrow_ipc::reader::FileReader;
use axum::extract::State;
use axum::http::StatusCode;
use axum::response::Json;
use axum::routing::{get, post};
use axum::Router;
use clap::Parser;
use ndarray::Array2;
use serde::{Deserialize, Serialize};
use tracer_iii::similarity::{cosine_top_k, l2_normalize_rows};

#[derive(Parser, Debug)]
#[command(about = "HTTP server exposing the DKG similarity library.")]
struct Cli {
    /// Arrow IPC file to load as the corpus.
    #[arg(long)]
    corpus: PathBuf,

    /// Short name for this corpus (returned in /health, used in logs).
    #[arg(long, default_value = "corpus")]
    corpus_name: String,

    /// ID column name in the Arrow file.
    #[arg(long, default_value = "id")]
    id_col: String,

    /// Embedding column name in the Arrow file.
    #[arg(long, default_value = "embedding")]
    embedding_col: String,

    /// Host:port to bind.
    #[arg(long, default_value = "127.0.0.1:8789")]
    bind: String,

    #[arg(long, short)]
    verbose: bool,
}

struct CorpusState {
    name: String,
    ids: Vec<String>,
    matrix: Array2<f32>,
    embed_dim: usize,
}

type SharedCorpus = Arc<CorpusState>;

#[derive(Deserialize)]
struct TopKRequest {
    query: Vec<f32>,
    #[serde(default = "default_k")]
    k: usize,
}

fn default_k() -> usize {
    10
}

#[derive(Serialize)]
struct TopKHit {
    idx: usize,
    id: String,
    score: f32,
}

#[derive(Serialize)]
struct HealthResponse {
    corpus: String,
    n_rows: usize,
    embed_dim: usize,
    status: &'static str,
}

#[derive(Debug, Serialize)]
struct ErrorResponse {
    error: String,
}

fn load_corpus(
    path: &PathBuf,
    id_col: &str,
    embedding_col: &str,
    corpus_name: &str,
) -> Result<CorpusState> {
    let file = File::open(path).with_context(|| format!("open {}", path.display()))?;
    let reader = FileReader::try_new(file, None)
        .with_context(|| format!("parse Arrow IPC from {}", path.display()))?;

    let mut ids: Vec<String> = Vec::new();
    let mut flat: Vec<f32> = Vec::new();
    let mut embed_dim: usize = 0;

    for batch_result in reader {
        let batch = batch_result.context("decode Arrow batch")?;
        let id_array = batch
            .column_by_name(id_col)
            .ok_or_else(|| anyhow!("missing column {id_col}"))?
            .as_any()
            .downcast_ref::<StringArray>()
            .ok_or_else(|| anyhow!("column {id_col} is not StringArray"))?
            .clone();
        let embedding_array = batch
            .column_by_name(embedding_col)
            .ok_or_else(|| anyhow!("missing column {embedding_col}"))?
            .as_any()
            .downcast_ref::<FixedSizeListArray>()
            .ok_or_else(|| anyhow!("column {embedding_col} is not FixedSizeList"))?
            .clone();

        let list_size = embedding_array.value_length() as usize;
        if embed_dim == 0 {
            embed_dim = list_size;
        } else if embed_dim != list_size {
            return Err(anyhow!(
                "inconsistent embed_dim: {} vs {}",
                embed_dim,
                list_size
            ));
        }

        for row in 0..batch.num_rows() {
            if id_array.is_null(row) || embedding_array.is_null(row) {
                continue;
            }
            ids.push(id_array.value(row).to_string());
            let child = embedding_array.value(row);
            let floats = child
                .as_any()
                .downcast_ref::<Float32Array>()
                .ok_or_else(|| anyhow!("embedding child is not Float32Array"))?;
            for i in 0..list_size {
                flat.push(if floats.is_null(i) { 0.0 } else { floats.value(i) });
            }
        }
    }

    if ids.is_empty() {
        return Err(anyhow!("corpus {} is empty", path.display()));
    }

    let n_rows = ids.len();
    let mut matrix = Array2::from_shape_vec((n_rows, embed_dim), flat)
        .context("reshape embedding rows")?;
    l2_normalize_rows(&mut matrix);

    Ok(CorpusState {
        name: corpus_name.to_string(),
        ids,
        matrix,
        embed_dim,
    })
}

async fn health(State(corpus): State<SharedCorpus>) -> Json<HealthResponse> {
    Json(HealthResponse {
        corpus: corpus.name.clone(),
        n_rows: corpus.ids.len(),
        embed_dim: corpus.embed_dim,
        status: "ok",
    })
}

async fn top_k(
    State(corpus): State<SharedCorpus>,
    Json(req): Json<TopKRequest>,
) -> Result<Json<Vec<TopKHit>>, (StatusCode, Json<ErrorResponse>)> {
    if req.query.len() != corpus.embed_dim {
        return Err((
            StatusCode::BAD_REQUEST,
            Json(ErrorResponse {
                error: format!(
                    "query dim {} does not match corpus dim {}",
                    req.query.len(),
                    corpus.embed_dim
                ),
            }),
        ));
    }
    if req.k == 0 {
        return Ok(Json(Vec::new()));
    }

    // Normalise the incoming query vector in-place (the caller probably did
    // not, because it's expensive to do in every language).
    let mut q = req.query;
    let norm: f32 = q.iter().map(|x| x * x).sum::<f32>().sqrt();
    if norm > 0.0 {
        for v in &mut q {
            *v /= norm;
        }
    }
    let q_view = ndarray::ArrayView1::from(&q);

    let hits = cosine_top_k(q_view, corpus.matrix.view(), req.k);
    let result: Vec<TopKHit> = hits
        .into_iter()
        .map(|(idx, score)| TopKHit {
            idx,
            id: corpus.ids[idx].clone(),
            score,
        })
        .collect();
    Ok(Json(result))
}

#[tokio::main(flavor = "multi_thread")]
async fn main() -> Result<()> {
    let cli = Cli::parse();

    tracing_subscriber::fmt()
        .with_env_filter(
            tracing_subscriber::EnvFilter::try_from_default_env()
                .unwrap_or_else(|_| tracing_subscriber::EnvFilter::new("info")),
        )
        .init();

    tracing::info!("loading corpus from {}", cli.corpus.display());
    let corpus = load_corpus(&cli.corpus, &cli.id_col, &cli.embedding_col, &cli.corpus_name)?;
    tracing::info!(
        "loaded corpus {}: {} rows, embed_dim={}",
        corpus.name,
        corpus.ids.len(),
        corpus.embed_dim
    );

    // Quiet the unused warning from the HashMap import used in a future
    // multi-corpus iteration.
    let _future_multi_corpus: HashMap<String, SharedCorpus> = HashMap::new();

    let shared: SharedCorpus = Arc::new(corpus);

    let app = Router::new()
        .route("/health", get(health))
        .route("/similarity/top_k", post(top_k))
        .with_state(shared);

    let addr: SocketAddr = cli.bind.parse().context("parse --bind addr")?;
    tracing::info!("listening on {}", addr);
    let listener = tokio::net::TcpListener::bind(addr)
        .await
        .context("bind listener")?;
    axum::serve(listener, app).await.context("axum serve")?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    // Minimal handler test — builds a small in-memory corpus and calls the
    // handler function directly. No real HTTP, no sockets.
    #[tokio::test]
    async fn top_k_handler_returns_hits() {
        let ids = vec!["a".to_string(), "b".to_string(), "c".to_string()];
        let matrix = Array2::from_shape_vec((3, 2), vec![1.0_f32, 0.0, 0.0, 1.0, 1.0, 1.0]).unwrap();
        let mut matrix = matrix;
        l2_normalize_rows(&mut matrix);
        let corpus = Arc::new(CorpusState {
            name: "test".into(),
            ids,
            matrix,
            embed_dim: 2,
        });

        let req = TopKRequest {
            query: vec![1.0, 0.1],
            k: 2,
        };
        let result = top_k(State(corpus), Json(req)).await.unwrap();
        let hits = result.0;
        assert_eq!(hits.len(), 2);
        assert_eq!(hits[0].id, "a");
    }

    #[tokio::test]
    async fn top_k_handler_rejects_wrong_dim() {
        let ids = vec!["a".to_string()];
        let matrix = Array2::from_shape_vec((1, 2), vec![1.0_f32, 0.0]).unwrap();
        let corpus = Arc::new(CorpusState {
            name: "test".into(),
            ids,
            matrix,
            embed_dim: 2,
        });

        let req = TopKRequest {
            query: vec![1.0, 0.0, 0.0],
            k: 1,
        };
        let result = top_k(State(corpus), Json(req)).await;
        assert!(result.is_err());
    }
}
