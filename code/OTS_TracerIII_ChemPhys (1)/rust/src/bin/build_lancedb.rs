//! Build the TRACER-KB LanceDB store (chunks + functions) and write the BM25 corpus cache.
//!
//! Rust port of the chunks/functions/BM25 portion of `scripts/build_lancedb.py`.
//! This binary does the heavy lifting — JSON parse, embedding calls, Arrow table
//! construction — and writes Arrow IPC files to `lancedb/build_cache/`. The
//! Python orchestrator then imports those files into LanceDB with a few lines
//! of pyarrow/lancedb, and runs the async RAPTOR + propositions passes.
//!
//! The Rust `lancedb` crate is deliberately NOT a dependency: its transitive
//! `lance` crate does not compile on rustc 1.94 due to a type-layout recursion
//! limit in `lance::index` that can only be fixed inside the lance crate.
//!
//! Usage (from repo root):
//!   cargo run --release --bin build_lancedb -- --rebuild
//!   cargo run --release --bin build_lancedb -- --skip-embed

#![forbid(unsafe_code)]

use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::{Duration, SystemTime, UNIX_EPOCH};

use anyhow::{anyhow, Context, Result};
use arrow_array::builder::{FixedSizeListBuilder, Float32Builder};
use arrow_array::{
    BooleanArray, Float32Array, Int32Array, RecordBatch, StringArray,
};
use arrow_ipc::writer::FileWriter;
use arrow_schema::{DataType, Field, Schema};
use clap::Parser;
use reqwest::Client;
use serde::{Deserialize, Serialize};
use serde_json::Value;

const EMBED_MODEL: &str = "qwen/qwen3-embedding-8b";
const EMBED_DIM: usize = 4096;
const EMBED_BATCH: usize = 32;
const FUNC_PREFIX: &str =
    "Instruct: Represent this financial concept for retrieval\nDocument: ";

#[derive(Parser, Debug)]
#[command(about = "Build TRACER-KB chunks + functions Arrow IPC files and BM25 corpus cache.")]
struct Cli {
    /// Reserved — the Python orchestrator replaces tables unconditionally.
    #[arg(long)]
    rebuild: bool,

    /// Skip OpenRouter embedding calls for the functions table (zeros instead).
    #[arg(long)]
    skip_embed: bool,

    /// Repo root override. Defaults to the current working directory.
    #[arg(long)]
    repo_root: Option<PathBuf>,
}

fn repo_root(cli: &Cli) -> Result<PathBuf> {
    if let Some(p) = &cli.repo_root {
        return Ok(p.clone());
    }
    std::env::current_dir().context("current_dir")
}

#[derive(Debug, Deserialize)]
struct Chunk {
    chunk_id: String,
    #[serde(default)]
    parent_id: String,
    source: String,
    #[serde(default)]
    pages: Vec<Value>,
    text: String,
    #[serde(default)]
    parent_text: String,
    #[serde(default = "default_chunk_type")]
    chunk_type: String,
    #[serde(default)]
    has_formula: bool,
    #[serde(default)]
    formula_density: f32,
    #[serde(default)]
    word_count: Option<i32>,
    #[serde(default)]
    embedding: Vec<f32>,
}

fn default_chunk_type() -> String {
    "text".into()
}

#[derive(Debug, Deserialize)]
struct RagIndex {
    #[serde(default)]
    chunks: Vec<Chunk>,
}

#[derive(Debug, Deserialize)]
struct Equation {
    func_name: String,
    #[serde(default)]
    domain: String,
    #[serde(default)]
    description: String,
    #[serde(default)]
    formula: String,
}

#[derive(Debug, Deserialize)]
struct FinanceGraphIr {
    #[serde(default)]
    equations: Vec<Equation>,
}

#[derive(Debug, Serialize)]
struct Bm25Cache {
    corpus: Vec<String>,
    doc_ids: Vec<String>,
    last_modified: f64,
    format: &'static str,
}

#[tokio::main(flavor = "multi_thread")]
async fn main() -> Result<()> {
    let cli = Cli::parse();
    let root = repo_root(&cli)?;
    let lancedb_dir = root.join("lancedb");
    let cache_dir = lancedb_dir.join("build_cache");
    let rag_index_path = root.join("rag_index.json");
    let ir_path = root.join("data").join("graph").join("finance_graph_ir.json");

    std::fs::create_dir_all(&cache_dir)
        .with_context(|| format!("create build_cache dir {}", cache_dir.display()))?;

    // 1. Chunks (embeddings come from rag_index.json, no API calls).
    let chunks = load_chunks(&rag_index_path)?;
    write_chunks_ipc(&cache_dir, &chunks)?;

    // 2. Functions (OpenRouter embeddings unless --skip-embed).
    let equations = load_equations(&ir_path)?;
    write_functions_ipc(&cache_dir, &equations, cli.skip_embed).await?;

    // 3. BM25 corpus cache (JSON; Python side loads and feeds tracer_bm25 on startup).
    write_bm25_cache(&lancedb_dir, &rag_index_path, &chunks)?;

    eprintln!(
        "build_lancedb: chunks={} functions={} ✓",
        chunks.len(),
        equations.len()
    );
    Ok(())
}

// ----- Chunks --------------------------------------------------------------

fn load_chunks(path: &Path) -> Result<Vec<Chunk>> {
    if !path.exists() {
        eprintln!("  [chunks] {} not found", path.display());
        return Ok(vec![]);
    }
    let bytes = std::fs::read(path).with_context(|| format!("read {}", path.display()))?;
    let parsed: RagIndex = serde_json::from_slice(&bytes)
        .with_context(|| format!("parse {}", path.display()))?;
    eprintln!("  [chunks] loading {} rows …", parsed.chunks.len());
    Ok(parsed.chunks)
}

fn chunks_schema() -> Arc<Schema> {
    Arc::new(Schema::new(vec![
        Field::new("chunk_id", DataType::Utf8, false),
        Field::new("parent_id", DataType::Utf8, true),
        Field::new("source", DataType::Utf8, false),
        Field::new("pages_json", DataType::Utf8, true),
        Field::new("text", DataType::Utf8, false),
        Field::new("parent_text", DataType::Utf8, true),
        Field::new("chunk_type", DataType::Utf8, true),
        Field::new("has_formula", DataType::Boolean, true),
        Field::new("formula_density", DataType::Float32, true),
        Field::new("word_count", DataType::Int32, true),
        Field::new(
            "vector",
            DataType::FixedSizeList(
                Arc::new(Field::new("item", DataType::Float32, true)),
                EMBED_DIM as i32,
            ),
            true,
        ),
    ]))
}

fn chunks_to_batch(chunks: &[Chunk], schema: Arc<Schema>) -> Result<RecordBatch> {
    let chunk_id: StringArray = chunks.iter().map(|c| Some(c.chunk_id.as_str())).collect();
    let parent_id: StringArray = chunks.iter().map(|c| Some(c.parent_id.as_str())).collect();
    let source: StringArray = chunks.iter().map(|c| Some(c.source.as_str())).collect();
    let pages_json: StringArray = chunks
        .iter()
        .map(|c| Some(serde_json::to_string(&c.pages).unwrap_or_else(|_| "[]".into())))
        .collect();
    let text: StringArray = chunks.iter().map(|c| Some(c.text.as_str())).collect();
    let parent_text: StringArray = chunks.iter().map(|c| Some(c.parent_text.as_str())).collect();
    let chunk_type: StringArray = chunks.iter().map(|c| Some(c.chunk_type.as_str())).collect();
    let has_formula = BooleanArray::from_iter(chunks.iter().map(|c| Some(c.has_formula)));
    let formula_density =
        Float32Array::from_iter(chunks.iter().map(|c| Some(c.formula_density)));
    let word_count = Int32Array::from_iter(chunks.iter().map(|c| {
        Some(
            c.word_count
                .unwrap_or_else(|| c.text.split_whitespace().count() as i32),
        )
    }));
    let vector = build_fixed_vectors(chunks.iter().map(|c| c.embedding.as_slice()))?;

    RecordBatch::try_new(
        schema,
        vec![
            Arc::new(chunk_id),
            Arc::new(parent_id),
            Arc::new(source),
            Arc::new(pages_json),
            Arc::new(text),
            Arc::new(parent_text),
            Arc::new(chunk_type),
            Arc::new(has_formula),
            Arc::new(formula_density),
            Arc::new(word_count),
            Arc::new(vector),
        ],
    )
    .context("chunks record batch")
}

fn write_chunks_ipc(cache_dir: &Path, chunks: &[Chunk]) -> Result<()> {
    if chunks.is_empty() {
        return Ok(());
    }
    let schema = chunks_schema();
    let batch = chunks_to_batch(chunks, schema.clone())?;
    write_ipc_file(&cache_dir.join("chunks.arrow"), schema, &batch)?;
    eprintln!("  [chunks] ✓ {} rows written", chunks.len());
    Ok(())
}

// ----- Functions -----------------------------------------------------------

fn load_equations(path: &Path) -> Result<Vec<Equation>> {
    if !path.exists() {
        eprintln!("  [functions] {} not found", path.display());
        return Ok(vec![]);
    }
    let bytes = std::fs::read(path).with_context(|| format!("read {}", path.display()))?;
    let parsed: FinanceGraphIr = serde_json::from_slice(&bytes)
        .with_context(|| format!("parse {}", path.display()))?;
    eprintln!("  [functions] loading {} rows …", parsed.equations.len());
    Ok(parsed.equations)
}

fn functions_schema() -> Arc<Schema> {
    Arc::new(Schema::new(vec![
        Field::new("func_name", DataType::Utf8, false),
        Field::new("domain", DataType::Utf8, true),
        Field::new("description", DataType::Utf8, true),
        Field::new("formula", DataType::Utf8, true),
        Field::new(
            "vector",
            DataType::FixedSizeList(
                Arc::new(Field::new("item", DataType::Float32, true)),
                EMBED_DIM as i32,
            ),
            true,
        ),
    ]))
}

async fn write_functions_ipc(
    cache_dir: &Path,
    eqs: &[Equation],
    skip_embed: bool,
) -> Result<()> {
    if eqs.is_empty() {
        return Ok(());
    }

    let api_key = std::env::var("OPENROUTER_API_KEY").unwrap_or_default();
    let embeddings: Vec<Vec<f32>> = if skip_embed || api_key.is_empty() {
        if !skip_embed && api_key.is_empty() {
            eprintln!("  [functions] OPENROUTER_API_KEY not set — writing zero vectors");
        }
        eqs.iter().map(|_| vec![0.0; EMBED_DIM]).collect()
    } else {
        let texts: Vec<String> = eqs
            .iter()
            .map(|e| {
                format!(
                    "{}{}: {}  Formula: {}",
                    FUNC_PREFIX, e.func_name, e.description, e.formula
                )
            })
            .collect();
        embed_all(&api_key, &texts, "functions").await?
    };

    let schema = functions_schema();

    let func_name: StringArray = eqs.iter().map(|e| Some(e.func_name.as_str())).collect();
    let domain: StringArray = eqs.iter().map(|e| Some(e.domain.as_str())).collect();
    let description: StringArray = eqs.iter().map(|e| Some(e.description.as_str())).collect();
    let formula: StringArray = eqs.iter().map(|e| Some(e.formula.as_str())).collect();
    let vector = build_fixed_vectors(embeddings.iter().map(|v| v.as_slice()))?;

    let batch = RecordBatch::try_new(
        schema.clone(),
        vec![
            Arc::new(func_name),
            Arc::new(domain),
            Arc::new(description),
            Arc::new(formula),
            Arc::new(vector),
        ],
    )
    .context("functions record batch")?;

    write_ipc_file(&cache_dir.join("functions.arrow"), schema, &batch)?;
    eprintln!("  [functions] ✓ {} rows written", eqs.len());
    Ok(())
}

// ----- Embeddings ----------------------------------------------------------

#[derive(Debug, Deserialize)]
struct EmbedItem {
    #[serde(default)]
    index: usize,
    embedding: Vec<f32>,
}

#[derive(Debug, Deserialize)]
struct EmbedResponse {
    data: Vec<EmbedItem>,
}

async fn embed_all(api_key: &str, texts: &[String], tag: &str) -> Result<Vec<Vec<f32>>> {
    let client = Client::builder()
        .timeout(Duration::from_secs(120))
        .build()
        .context("reqwest client")?;
    let mut out: Vec<Vec<f32>> = Vec::with_capacity(texts.len());
    let n_batches = texts.len().div_ceil(EMBED_BATCH);
    for (bi, batch) in texts.chunks(EMBED_BATCH).enumerate() {
        if bi % 5 == 0 || bi + 1 == n_batches {
            eprintln!("  [{}] embedding batch {}/{} …", tag, bi + 1, n_batches);
        }
        let vectors = embed_batch(&client, api_key, batch).await?;
        out.extend(vectors);
    }
    Ok(out)
}

async fn embed_batch(client: &Client, api_key: &str, batch: &[String]) -> Result<Vec<Vec<f32>>> {
    let body = serde_json::json!({ "model": EMBED_MODEL, "input": batch });
    let mut last_err: Option<anyhow::Error> = None;
    for attempt in 0..3 {
        let resp = client
            .post("https://openrouter.ai/api/v1/embeddings")
            .bearer_auth(api_key)
            .header("Content-Type", "application/json")
            .json(&body)
            .send()
            .await;
        match resp {
            Ok(r) if r.status().is_success() => {
                let parsed: EmbedResponse = r.json().await.context("parse embed response")?;
                let mut items = parsed.data;
                items.sort_by_key(|i| i.index);
                return Ok(items.into_iter().map(|i| i.embedding).collect());
            }
            Ok(r) => {
                let status = r.status();
                let body_text = r.text().await.unwrap_or_default();
                last_err = Some(anyhow!("embed http {}: {}", status, body_text));
            }
            Err(e) => {
                last_err = Some(anyhow!(e));
            }
        }
        if attempt < 2 {
            let secs = 2u64.pow((attempt + 1) as u32).min(8);
            tokio::time::sleep(Duration::from_secs(secs)).await;
        }
    }
    Err(last_err.unwrap_or_else(|| anyhow!("embed failed")))
}

// ----- BM25 cache ----------------------------------------------------------

fn write_bm25_cache(
    lancedb_dir: &Path,
    rag_index_path: &Path,
    chunks: &[Chunk],
) -> Result<()> {
    if chunks.is_empty() {
        return Ok(());
    }
    let mtime = rag_index_path
        .metadata()
        .and_then(|m| m.modified())
        .map(|t| {
            t.duration_since(UNIX_EPOCH)
                .unwrap_or(Duration::ZERO)
                .as_secs_f64()
        })
        .unwrap_or_else(|_| {
            SystemTime::now()
                .duration_since(UNIX_EPOCH)
                .unwrap_or(Duration::ZERO)
                .as_secs_f64()
        });

    let cache = Bm25Cache {
        corpus: chunks.iter().map(|c| c.text.clone()).collect(),
        doc_ids: chunks.iter().map(|c| c.chunk_id.clone()).collect(),
        last_modified: mtime,
        format: "tracer_kb.bm25.v1",
    };
    let path = lancedb_dir.join("bm25_index.json");
    let writer = std::fs::File::create(&path)
        .with_context(|| format!("create {}", path.display()))?;
    serde_json::to_writer(writer, &cache).context("serialize bm25 cache")?;
    eprintln!("  [bm25] ✓ corpus cache written to {}", path.display());
    Ok(())
}

// ----- Helpers -------------------------------------------------------------

fn build_fixed_vectors<'a, I>(vectors: I) -> Result<arrow_array::FixedSizeListArray>
where
    I: IntoIterator<Item = &'a [f32]>,
{
    let mut builder =
        FixedSizeListBuilder::new(Float32Builder::new(), EMBED_DIM as i32);
    for v in vectors {
        let inner = builder.values();
        if v.len() >= EMBED_DIM {
            inner.append_slice(&v[..EMBED_DIM]);
        } else {
            inner.append_slice(v);
            for _ in v.len()..EMBED_DIM {
                inner.append_value(0.0);
            }
        }
        builder.append(true);
    }
    Ok(builder.finish())
}

fn write_ipc_file(path: &Path, schema: Arc<Schema>, batch: &RecordBatch) -> Result<()> {
    let file = std::fs::File::create(path)
        .with_context(|| format!("create {}", path.display()))?;
    let mut writer = FileWriter::try_new(file, &schema)
        .with_context(|| format!("ipc writer {}", path.display()))?;
    writer
        .write(batch)
        .with_context(|| format!("ipc write batch {}", path.display()))?;
    writer
        .finish()
        .with_context(|| format!("ipc finish {}", path.display()))?;
    Ok(())
}
