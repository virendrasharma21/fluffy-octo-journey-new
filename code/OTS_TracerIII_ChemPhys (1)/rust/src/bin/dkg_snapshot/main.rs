//! dkg_snapshot — builds the DKG msgpack snapshot from dkg_enriched.json.
//!
//! Pipeline:
//!   1. load_dkg   — read JSON + compute source_sha256
//!   2. transform  — DkgInput -> schema::Snapshot (fast path or lenient salvage)
//!   3. analytics  — PageRank + SCC + degrees (diff-cached against source hash)
//!   4. layouts    — force_atlas2 + sugiyama + tree
//!   5. write      — atomic rename, archive previous, write meta.json sidecar
//!
//! Exit codes:
//!   0 — success
//!   1 — fatal error (IO, parse, encode)
//!   2 — warning (empty input)

#![forbid(unsafe_code)]

mod analytics;
mod layouts;
mod loader;
mod schema;
mod transform;
mod writer;

use std::path::PathBuf;
use std::process::ExitCode;

use anyhow::{Context, Result};
use clap::Parser;

use crate::schema::{Layouts, CURRENT_SCHEMA_VERSION};

#[derive(Parser, Debug)]
#[command(
    name = "dkg_snapshot",
    about = "Build the DKG msgpack snapshot from dkg_enriched.json"
)]
struct Cli {
    /// Path to dkg_enriched.json (or the .staging.json sibling).
    #[arg(long)]
    input: PathBuf,

    /// Output .msgpack path.
    #[arg(long)]
    output: PathBuf,

    /// Directory where previous snapshots are archived before overwrite.
    #[arg(long, default_value = "data/graph/snapshot_history")]
    history_dir: PathBuf,

    /// Sidecar meta.json path. Defaults to output with `.meta.json` suffix.
    #[arg(long)]
    meta: Option<PathBuf>,

    #[arg(long, short, default_value_t = false)]
    verbose: bool,
}

fn run(cli: Cli) -> Result<i32> {
    let meta_path = cli.meta.clone().unwrap_or_else(|| {
        let mut p = cli.output.clone();
        let new = match p.extension().and_then(|e| e.to_str()) {
            Some(_) => {
                let stem = p
                    .file_stem()
                    .map(|s| s.to_string_lossy().into_owned())
                    .unwrap_or_else(|| "snapshot".to_string());
                format!("{stem}.meta.json")
            }
            None => "snapshot.meta.json".to_string(),
        };
        p.set_file_name(new);
        p
    });

    if cli.verbose {
        eprintln!("[dkg_snapshot] schema v{}", CURRENT_SCHEMA_VERSION);
        eprintln!("[dkg_snapshot] input       = {}", cli.input.display());
        eprintln!("[dkg_snapshot] output      = {}", cli.output.display());
        eprintln!("[dkg_snapshot] history_dir = {}", cli.history_dir.display());
        eprintln!("[dkg_snapshot] meta        = {}", meta_path.display());
    }

    let input =
        loader::load_dkg(&cli.input).context("loader::load_dkg")?;
    if cli.verbose {
        eprintln!("[dkg_snapshot] source_sha256 = {}", input.source_sha256);
    }

    let mut snap = transform::to_snapshot(&input).context("transform::to_snapshot")?;

    if cli.verbose {
        eprintln!(
            "[dkg_snapshot] parsed {} variables / {} equations / {} edges",
            snap.variables.len(),
            snap.equations.len(),
            snap.edges.len()
        );
    }

    let mut empty = false;
    if snap.variables.is_empty() && snap.equations.is_empty() {
        eprintln!("[dkg_snapshot] warning: input produced no variables or equations");
        empty = true;
    }

    analytics::compute_analytics(&mut snap, &cli.history_dir, cli.verbose)
        .context("analytics::compute_analytics")?;

    let (fa2, sug, tree) = layouts::compute_all_layouts(&snap);
    snap.layouts = Layouts {
        force_atlas2: fa2,
        sugiyama: sug,
        tree,
    };

    if cli.verbose {
        eprintln!(
            "[dkg_snapshot] layouts: fa2={} sug={} tree={}",
            snap.layouts.force_atlas2.len(),
            snap.layouts.sugiyama.len(),
            snap.layouts.tree.len()
        );
    }

    writer::write_snapshot(&snap, &cli.output, &cli.history_dir, &meta_path, cli.verbose)
        .context("writer::write_snapshot")?;

    eprintln!(
        "[dkg_snapshot] ok — {} variables, {} equations, {} edges",
        snap.variables.len(),
        snap.equations.len(),
        snap.edges.len()
    );

    Ok(if empty { 2 } else { 0 })
}

fn main() -> ExitCode {
    let cli = Cli::parse();
    match run(cli) {
        Ok(code) => ExitCode::from(code as u8),
        Err(err) => {
            eprintln!("[dkg_snapshot] fatal: {err:#}");
            ExitCode::from(1)
        }
    }
}

// ---------------------------------------------------------------------------
// Integration test
// ---------------------------------------------------------------------------

#[cfg(test)]
mod integration_tests {
    use super::*;
    use std::path::PathBuf;

    fn repo_root() -> PathBuf {
        PathBuf::from(env!("CARGO_MANIFEST_DIR"))
    }

    #[test]
    fn builds_snapshot_from_tiny_fixture() {
        let fixture = repo_root().join("tests/fixtures/dkg_tiny.json");
        assert!(
            fixture.exists(),
            "missing fixture: {}",
            fixture.display()
        );

        let tmp_dir = std::env::temp_dir().join("dkg_snapshot_test");
        let _ = std::fs::remove_dir_all(&tmp_dir);
        std::fs::create_dir_all(&tmp_dir).unwrap();
        let output = tmp_dir.join("snapshot.msgpack");
        let history = tmp_dir.join("history");
        let meta = tmp_dir.join("snapshot.meta.json");

        let input = loader::load_dkg(&fixture).expect("load fixture");
        let mut snap = transform::to_snapshot(&input).expect("transform");
        analytics::compute_analytics(&mut snap, &history, false).expect("analytics");
        let (fa2, sug, tree) = layouts::compute_all_layouts(&snap);
        snap.layouts = Layouts {
            force_atlas2: fa2,
            sugiyama: sug,
            tree,
        };
        writer::write_snapshot(&snap, &output, &history, &meta, false).expect("write");

        // Read back from disk.
        let bytes = std::fs::read(&output).expect("read msgpack");
        let decoded: schema::Snapshot =
            rmp_serde::from_slice(&bytes).expect("decode msgpack");

        assert_eq!(decoded.schema_version, CURRENT_SCHEMA_VERSION);
        assert_eq!(decoded.variables.len(), 5, "expected 5 variables");
        assert_eq!(decoded.equations.len(), 3, "expected 3 equations");
        assert_eq!(
            decoded.layouts.force_atlas2.len(),
            11,
            "expected 11 force_atlas2 coords"
        );
        assert_eq!(
            decoded.layouts.sugiyama.len(),
            11,
            "expected 11 sugiyama coords"
        );
        assert_eq!(decoded.layouts.tree.len(), 11, "expected 11 tree coords");
        assert!(
            !decoded.analytics.pagerank.is_empty(),
            "pagerank should be non-empty"
        );
        assert!(meta.exists(), "meta sidecar should exist");
    }
}
