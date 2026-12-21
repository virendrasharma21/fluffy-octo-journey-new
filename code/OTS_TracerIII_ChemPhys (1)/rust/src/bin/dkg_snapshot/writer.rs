//! Writer — encodes the Snapshot to msgpack, archives history, writes meta.
//!
//! The atomic-rename dance (write to `<output>.tmp`, fsync, rename) prevents
//! the Go file watcher from ever seeing a half-written snapshot.

use std::fs::{self, File, OpenOptions};
use std::io::Write;
use std::path::{Path, PathBuf};

use anyhow::{Context, Result};
use chrono::Utc;
use serde::Serialize;
use sha2::{Digest, Sha256};

use crate::schema::Snapshot;

#[derive(Debug, Serialize)]
struct SnapshotMeta {
    schema_version: u32,
    generated_at: String,
    source_file: String,
    source_sha256: String,
    size_bytes: u64,
    etag: String,
}

pub fn write_snapshot(
    snap: &Snapshot,
    output: &Path,
    history_dir: &Path,
    meta_path: &Path,
    verbose: bool,
) -> Result<()> {
    // Ensure parent dirs exist.
    if let Some(parent) = output.parent() {
        fs::create_dir_all(parent)
            .with_context(|| format!("create output parent: {}", parent.display()))?;
    }
    fs::create_dir_all(history_dir)
        .with_context(|| format!("create history dir: {}", history_dir.display()))?;

    // Archive previous snapshot, if any.
    if output.exists() {
        let ts = Utc::now().format("%Y%m%dT%H%M%SZ");
        let archive_name = format!("{}.msgpack", ts);
        let archive_path: PathBuf = history_dir.join(archive_name);
        match fs::copy(output, &archive_path) {
            Ok(_) => {
                if verbose {
                    eprintln!("[writer] archived previous snapshot -> {}", archive_path.display());
                }
            }
            Err(e) => eprintln!(
                "[writer] warning: could not archive previous snapshot to {}: {e}",
                archive_path.display()
            ),
        }
    }

    // Encode.
    let bytes = rmp_serde::to_vec_named(snap).context("rmp_serde encode Snapshot")?;

    // Atomic write.
    let tmp_path = output.with_extension({
        let ext = output
            .extension()
            .and_then(|e| e.to_str())
            .unwrap_or("msgpack");
        format!("{ext}.tmp")
    });
    {
        let mut file = OpenOptions::new()
            .create(true)
            .write(true)
            .truncate(true)
            .open(&tmp_path)
            .with_context(|| format!("open tmp: {}", tmp_path.display()))?;
        file.write_all(&bytes)
            .with_context(|| format!("write tmp: {}", tmp_path.display()))?;
        file.sync_all()
            .with_context(|| format!("fsync tmp: {}", tmp_path.display()))?;
    }
    fs::rename(&tmp_path, output)
        .with_context(|| format!("rename tmp -> output: {}", output.display()))?;

    // Meta sidecar.
    let mut hasher = Sha256::new();
    hasher.update(&bytes);
    let etag = format!("sha256:{:x}", hasher.finalize());
    let meta = SnapshotMeta {
        schema_version: snap.schema_version,
        generated_at: snap.generated_at.clone(),
        source_file: snap.source_file.clone(),
        source_sha256: snap.source_sha256.clone(),
        size_bytes: bytes.len() as u64,
        etag,
    };
    let meta_json = serde_json::to_vec_pretty(&meta)?;
    if let Some(parent) = meta_path.parent() {
        fs::create_dir_all(parent).ok();
    }
    let mut meta_file = File::create(meta_path)
        .with_context(|| format!("create meta: {}", meta_path.display()))?;
    meta_file.write_all(&meta_json)?;
    meta_file.sync_all().ok();

    if verbose {
        eprintln!(
            "[writer] wrote {} bytes -> {}",
            bytes.len(),
            output.display()
        );
        eprintln!("[writer] wrote meta -> {}", meta_path.display());
    }

    Ok(())
}
