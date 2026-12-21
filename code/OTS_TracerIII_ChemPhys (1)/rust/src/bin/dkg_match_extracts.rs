//! dkg_match_extracts — pass-0 batch extract matcher.
//!
//! Takes two Arrow IPC files as input:
//!
//! - `--dkg-nodes` — the DKG node embedding index, with columns
//!   `node_id: Utf8`, `canonical_name: Utf8`, `parent_equation_domain: Utf8`,
//!   `embedding: FixedSizeList<Float32, 4096>`.
//!
//! - `--extracts` — source_extracts rows to match against, with columns
//!   `extract_id: Utf8`, `type: Utf8`, `name: Utf8`,
//!   `embedding: FixedSizeList<Float32, 4096>`.
//!
//! Produces one Arrow IPC file of matches:
//!
//! - `--output` — columns `node_id: Utf8`, `extract_id: Utf8`,
//!   `extract_type: Utf8`, `extract_name: Utf8`, `cosine: Float32`,
//!   `name_score: Float32`, `combined: Float32`.
//!
//! Everything else (cost accounting, candidate emission, actual DKG writeback)
//! lives in the Python pass-0 runner. This binary's only job is fast
//! similarity math at corpus scale.
//!
//! Pure Rust + ndarray + rayon. No HTTP, no LanceDB, no OpenRouter — those
//! are upstream concerns.

#![forbid(unsafe_code)]

use std::fs::File;
use std::path::PathBuf;
use std::sync::Arc;

use anyhow::{anyhow, Context, Result};
use arrow_array::{
    Array, FixedSizeListArray, Float32Array, RecordBatch, RecordBatchIterator, StringArray,
};
use arrow_ipc::reader::FileReader;
use arrow_ipc::writer::FileWriter;
use arrow_schema::{DataType, Field, Schema};
use clap::Parser;
use ndarray::Array2;
use tracer_iii::similarity::{bulk_match, l2_normalize_rows, BulkMatchParams};

#[derive(Parser, Debug)]
#[command(about = "Batch cosine + fuzzy match DKG nodes to source extracts.")]
struct Cli {
    /// Arrow IPC file with DKG node embeddings (the query side).
    #[arg(long)]
    dkg_nodes: PathBuf,

    /// Arrow IPC file with source extract embeddings (the corpus side).
    #[arg(long)]
    extracts: PathBuf,

    /// Arrow IPC file to write matches to.
    #[arg(long)]
    output: PathBuf,

    /// Minimum cosine similarity.
    #[arg(long, default_value_t = 0.75_f32)]
    min_cosine: f32,

    /// Minimum Jaro-Winkler name score.
    #[arg(long, default_value_t = 0.8_f32)]
    min_name_score: f32,

    /// Weight of cosine in the combined score; name gets `1 - weight`.
    #[arg(long, default_value_t = 0.6_f32)]
    cosine_weight: f32,

    /// Keep the top-N matches per DKG node.
    #[arg(long, default_value_t = 5_usize)]
    top_k_per_query: usize,

    #[arg(long, short)]
    verbose: bool,
}

/// Holds the three columns we need out of an embeddings Arrow file.
struct LoadedTable {
    ids: Vec<String>,
    names: Vec<String>,
    /// Optional per-row "type" string for the corpus side (source_extracts).
    types: Option<Vec<String>>,
    embeddings: Array2<f32>,
    embed_dim: usize,
}

fn load_embeddings_ipc(
    path: &PathBuf,
    id_col: &str,
    name_col: &str,
    type_col: Option<&str>,
    embedding_col: &str,
) -> Result<LoadedTable> {
    let file = File::open(path).with_context(|| format!("open {}", path.display()))?;
    let reader = FileReader::try_new(file, None)
        .with_context(|| format!("parse IPC from {}", path.display()))?;

    let mut ids: Vec<String> = Vec::new();
    let mut names: Vec<String> = Vec::new();
    let mut types: Vec<String> = Vec::new();
    let mut flat: Vec<f32> = Vec::new();
    let mut embed_dim: usize = 0;

    for batch_result in reader {
        let batch = batch_result.context("decode Arrow batch")?;
        let id_array = batch
            .column_by_name(id_col)
            .ok_or_else(|| anyhow!("missing column {id_col}"))?
            .as_any()
            .downcast_ref::<StringArray>()
            .ok_or_else(|| anyhow!("column {id_col} is not a StringArray"))?
            .clone();
        let name_array = batch
            .column_by_name(name_col)
            .ok_or_else(|| anyhow!("missing column {name_col}"))?
            .as_any()
            .downcast_ref::<StringArray>()
            .ok_or_else(|| anyhow!("column {name_col} is not a StringArray"))?
            .clone();
        let embedding_array = batch
            .column_by_name(embedding_col)
            .ok_or_else(|| anyhow!("missing column {embedding_col}"))?
            .as_any()
            .downcast_ref::<FixedSizeListArray>()
            .ok_or_else(|| anyhow!("column {embedding_col} is not a FixedSizeList"))?
            .clone();

        let type_array = if let Some(col) = type_col {
            Some(
                batch
                    .column_by_name(col)
                    .ok_or_else(|| anyhow!("missing column {col}"))?
                    .as_any()
                    .downcast_ref::<StringArray>()
                    .ok_or_else(|| anyhow!("column {col} is not a StringArray"))?
                    .clone(),
            )
        } else {
            None
        };

        let list_size = embedding_array.value_length() as usize;
        if embed_dim == 0 {
            embed_dim = list_size;
        } else if embed_dim != list_size {
            return Err(anyhow!(
                "inconsistent embedding dimension: {} vs {}",
                embed_dim,
                list_size
            ));
        }

        for row in 0..batch.num_rows() {
            if id_array.is_null(row) || name_array.is_null(row) || embedding_array.is_null(row) {
                continue;
            }
            ids.push(id_array.value(row).to_string());
            names.push(name_array.value(row).to_string());
            if let Some(t) = &type_array {
                types.push(if t.is_null(row) {
                    String::new()
                } else {
                    t.value(row).to_string()
                });
            }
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

    let n_rows = ids.len();
    if n_rows == 0 {
        return Err(anyhow!("{} contains no rows", path.display()));
    }
    let embeddings = Array2::from_shape_vec((n_rows, embed_dim), flat)
        .context("reshape embedding rows")?;
    Ok(LoadedTable {
        ids,
        names,
        types: if type_col.is_some() { Some(types) } else { None },
        embeddings,
        embed_dim,
    })
}

fn write_matches_ipc(
    path: &PathBuf,
    dkg: &LoadedTable,
    extracts: &LoadedTable,
    matches: &[tracer_iii::similarity::Match],
) -> Result<()> {
    let mut node_ids: Vec<&str> = Vec::with_capacity(matches.len());
    let mut extract_ids: Vec<&str> = Vec::with_capacity(matches.len());
    let mut extract_types: Vec<&str> = Vec::with_capacity(matches.len());
    let mut extract_names: Vec<&str> = Vec::with_capacity(matches.len());
    let mut cosines: Vec<f32> = Vec::with_capacity(matches.len());
    let mut name_scores: Vec<f32> = Vec::with_capacity(matches.len());
    let mut combined: Vec<f32> = Vec::with_capacity(matches.len());

    let extract_type_col = extracts.types.as_ref();
    for m in matches {
        node_ids.push(dkg.ids[m.query_idx].as_str());
        extract_ids.push(extracts.ids[m.corpus_idx].as_str());
        extract_types.push(
            extract_type_col
                .map(|t| t[m.corpus_idx].as_str())
                .unwrap_or(""),
        );
        extract_names.push(extracts.names[m.corpus_idx].as_str());
        cosines.push(m.cosine);
        name_scores.push(m.name_score);
        combined.push(m.combined);
    }

    let schema = Arc::new(Schema::new(vec![
        Field::new("node_id", DataType::Utf8, false),
        Field::new("extract_id", DataType::Utf8, false),
        Field::new("extract_type", DataType::Utf8, true),
        Field::new("extract_name", DataType::Utf8, true),
        Field::new("cosine", DataType::Float32, false),
        Field::new("name_score", DataType::Float32, false),
        Field::new("combined", DataType::Float32, false),
    ]));

    let batch = RecordBatch::try_new(
        schema.clone(),
        vec![
            Arc::new(StringArray::from(node_ids)),
            Arc::new(StringArray::from(extract_ids)),
            Arc::new(StringArray::from(extract_types)),
            Arc::new(StringArray::from(extract_names)),
            Arc::new(Float32Array::from(cosines)),
            Arc::new(Float32Array::from(name_scores)),
            Arc::new(Float32Array::from(combined)),
        ],
    )
    .context("build matches record batch")?;

    let file = File::create(path).with_context(|| format!("create {}", path.display()))?;
    let mut writer =
        FileWriter::try_new(file, &schema).context("open IPC writer for matches")?;
    let _reader = RecordBatchIterator::new(std::iter::once(Ok(batch)), schema);
    for b in _reader {
        writer.write(&b?).context("write matches batch")?;
    }
    writer.finish().context("finish IPC writer")?;
    Ok(())
}

fn main() -> Result<()> {
    let cli = Cli::parse();

    if cli.verbose {
        eprintln!("[match_extracts] loading DKG nodes from {}", cli.dkg_nodes.display());
    }
    let mut dkg = load_embeddings_ipc(
        &cli.dkg_nodes,
        "node_id",
        "canonical_name",
        None,
        "embedding",
    )?;
    if cli.verbose {
        eprintln!(
            "[match_extracts] loaded {} DKG nodes, embed_dim={}",
            dkg.ids.len(),
            dkg.embed_dim
        );
    }

    let mut extracts = load_embeddings_ipc(
        &cli.extracts,
        "extract_id",
        "name",
        Some("type"),
        "embedding",
    )?;
    if cli.verbose {
        eprintln!(
            "[match_extracts] loaded {} extracts, embed_dim={}",
            extracts.ids.len(),
            extracts.embed_dim
        );
    }

    if dkg.embed_dim != extracts.embed_dim {
        return Err(anyhow!(
            "embed_dim mismatch: dkg={} extracts={}",
            dkg.embed_dim,
            extracts.embed_dim
        ));
    }

    l2_normalize_rows(&mut dkg.embeddings);
    l2_normalize_rows(&mut extracts.embeddings);

    if cli.verbose {
        eprintln!(
            "[match_extracts] running bulk_match (cosine>={}, name>={}, top_k={})",
            cli.min_cosine, cli.min_name_score, cli.top_k_per_query
        );
    }

    let matches = bulk_match(&BulkMatchParams {
        query_matrix: dkg.embeddings.view(),
        corpus_matrix: extracts.embeddings.view(),
        query_names: &dkg.names,
        corpus_names: &extracts.names,
        min_cosine: cli.min_cosine,
        min_name_score: cli.min_name_score,
        cosine_weight: cli.cosine_weight,
        top_k_per_query: cli.top_k_per_query,
    });

    eprintln!(
        "[match_extracts] {} matches across {} DKG nodes",
        matches.len(),
        dkg.ids.len()
    );

    write_matches_ipc(&cli.output, &dkg, &extracts, &matches)?;

    if cli.verbose {
        eprintln!("[match_extracts] wrote {}", cli.output.display());
    }
    Ok(())
}
