//! Loader — reads a DKG JSON file into a lenient intermediate representation.
//!
//! The canonical file is `data/graph/dkg_enriched.json` (or its `.staging.json`
//! sibling). Its shape is looser than `schema::Snapshot`; the transform module
//! is responsible for normalising the two cases:
//!
//! 1. The file already matches the snapshot shape (our tiny fixture) — in which
//!    case transform just `serde_json::from_value`s it directly.
//! 2. The file is the raw enriched DKG — transform salvages what it can.
//!
//! The loader itself does no shape validation. It returns a `DkgInput` that
//! wraps the parsed JSON `Value` plus the sha256 of the on-disk bytes.

use std::fs;
use std::path::{Path, PathBuf};

use anyhow::{Context, Result};
use serde_json::Value;
use sha2::{Digest, Sha256};

pub struct DkgInput {
    pub source_path: PathBuf,
    pub source_sha256: String,
    pub value: Value,
}

pub fn load_dkg(path: &Path) -> Result<DkgInput> {
    let bytes = fs::read(path)
        .with_context(|| format!("failed to read DKG input: {}", path.display()))?;

    let mut hasher = Sha256::new();
    hasher.update(&bytes);
    let source_sha256 = format!("{:x}", hasher.finalize());

    let value: Value = serde_json::from_slice(&bytes)
        .with_context(|| format!("failed to parse JSON: {}", path.display()))?;

    Ok(DkgInput {
        source_path: path.to_path_buf(),
        source_sha256,
        value,
    })
}
