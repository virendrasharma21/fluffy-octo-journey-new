//! Split `dkg_enriched.json` into parallel worker shards or merge shards back.
//!
//! Shards include only variables referenced by their equations (smaller prompts for Go LLM workers).
//!
//! Usage:
//!   dkg_shard split <input.json> <out_dir> <shard_count>
//!   dkg_shard merge <shard_dir> <output.json>
//!
//! Typical pipeline (from repo root):
//!   cargo run --release --bin dkg_shard -- split data/graph/dkg_enriched.json data/graph/dkg_shards 8
//!   # parallel (GNU parallel or xargs -P):
//!   for f in data/graph/dkg_shards/shard_*.json; do
//!     go run -C go ./tracer_kb/cmd/dkg_llm_agent --input "$f" --output "${f%.json}_llm.json" --checkpoint "data/graph/dkg_llm_cp/$(basename "$f" .json)" &
//!   done; wait
//!   cargo run --release --bin dkg_shard -- merge data/graph/dkg_shards data/graph/dkg_merged.json

#![forbid(unsafe_code)]

use serde_json::{json, Value};
use std::collections::HashSet;
use std::env;
use std::fs;
use std::path::{Path, PathBuf};

fn usage() -> ! {
    eprintln!(
        "Usage:\n  dkg_shard split <input.json> <out_dir> <shard_count>\n  dkg_shard merge <shard_dir> <output.json>"
    );
    std::process::exit(2);
}

fn var_ids_from_equation(eq: &Value) -> HashSet<String> {
    let mut out = HashSet::new();
    if let Some(ov) = eq.get("output_variable").and_then(|v| v.get("variable_id")) {
        if let Some(s) = ov.as_str() {
            out.insert(s.to_string());
        }
    }
    if let Some(arr) = eq.get("input_variables").and_then(|v| v.as_array()) {
        for iv in arr {
            if let Some(s) = iv.get("variable_id").and_then(|x| x.as_str()) {
                out.insert(s.to_string());
            }
        }
    }
    out
}

fn collect_var_ids(equations: &[Value]) -> HashSet<String> {
    let mut s = HashSet::new();
    for eq in equations {
        s.extend(var_ids_from_equation(eq));
    }
    s
}

fn filter_variables(vars: &[Value], keep: &HashSet<String>) -> Vec<Value> {
    vars.iter()
        .filter(|v| {
            v.get("node_id")
                .and_then(|x| x.as_str())
                .map(|id| keep.contains(id))
                .unwrap_or(false)
        })
        .cloned()
        .collect()
}

fn split_cmd(input: &Path, out_dir: &Path, n: usize) -> Result<(), String> {
    let raw = fs::read_to_string(input).map_err(|e| e.to_string())?;
    let mut doc: Value = serde_json::from_str(&raw).map_err(|e| e.to_string())?;
    let variables = doc
        .get("variables")
        .and_then(|v| v.as_array())
        .cloned()
        .unwrap_or_default();
    let equations = doc
        .get_mut("equations")
        .and_then(|e| e.as_array_mut())
        .ok_or_else(|| "top-level equations array missing".to_string())?;
    let total = equations.len();
    if total == 0 || n == 0 {
        return Err("empty equations or shard_count=0".to_string());
    }
    let chunk = (total + n - 1) / n;

    fs::create_dir_all(out_dir).map_err(|e| e.to_string())?;

    let mut shard_idx = 0;
    let mut start = 0;
    while start < total {
        let end = (start + chunk).min(total);
        let slice: Vec<Value> = equations[start..end].to_vec();
        let keep = collect_var_ids(&slice);
        let filtered = filter_variables(&variables, &keep);
        let shard = json!({
            "meta": {
                "schema": "dkg_shard_v1",
                "shard": shard_idx,
                "shard_count": n,
                "equation_index_range": [start, end],
                "source_file": input.to_string_lossy(),
            },
            "variables": filtered,
            "equations": slice,
        });
        let path: PathBuf = out_dir.join(format!("shard_{:04}.json", shard_idx));
        let pretty = serde_json::to_string_pretty(&shard).map_err(|e| e.to_string())?;
        fs::write(&path, pretty).map_err(|e| e.to_string())?;
        eprintln!("wrote {} (equations {}..{})", path.display(), start, end);
        shard_idx += 1;
        start = end;
    }
    Ok(())
}

fn merge_cmd(shard_dir: &Path, output: &Path) -> Result<(), String> {
    let mut paths: Vec<PathBuf> = fs::read_dir(shard_dir)
        .map_err(|e| e.to_string())?
        .filter_map(|e| e.ok())
        .map(|e| e.path())
        .filter(|p| {
            p.file_name()
                .and_then(|n| n.to_str())
                .map(|n| n.starts_with("shard_") && n.ends_with(".json"))
                .unwrap_or(false)
        })
        .collect();
    paths.sort();

    if paths.is_empty() {
        return Err("no shard_*.json in directory".to_string());
    }

    let mut all_equations: Vec<Value> = Vec::new();
    let mut var_map: std::collections::BTreeMap<String, Value> = std::collections::BTreeMap::new();

    for p in &paths {
        let raw = fs::read_to_string(p).map_err(|e| format!("{}: {}", p.display(), e))?;
        let shard: Value =
            serde_json::from_str(&raw).map_err(|e| format!("{}: {}", p.display(), e))?;
        if let Some(arr) = shard.get("variables").and_then(|v| v.as_array()) {
            for v in arr {
                if let Some(id) = v.get("node_id").and_then(|x| x.as_str()) {
                    var_map.insert(id.to_string(), v.clone());
                }
            }
        }
        if let Some(arr) = shard.get("equations").and_then(|v| v.as_array()) {
            all_equations.extend(arr.clone());
        }
    }

    let variables: Vec<Value> = var_map.into_values().collect();
    let merged = json!({
        "meta": {
            "schema": "dkg_v1",
            "source": "dkg_shard merge",
            "merged_from": paths.len(),
        },
        "stats": Value::Null,
        "variables": variables,
        "equations": all_equations,
    });

    if let Some(parent) = output.parent() {
        if !parent.as_os_str().is_empty() {
            fs::create_dir_all(parent).map_err(|e| e.to_string())?;
        }
    }
    let pretty = serde_json::to_string_pretty(&merged).map_err(|e| e.to_string())?;
    fs::write(output, pretty).map_err(|e| e.to_string())?;
    eprintln!(
        "merged {} shards -> {} ({} variables, {} equations)",
        paths.len(),
        output.display(),
        variables.len(),
        all_equations.len()
    );
    Ok(())
}

fn main() {
    let args: Vec<String> = env::args().skip(1).collect();
    if args.len() < 2 {
        usage();
    }
    let err = match args[0].as_str() {
        "split" => {
            if args.len() != 4 {
                usage();
            }
            let n: usize = args[3].parse().unwrap_or(0);
            split_cmd(Path::new(&args[1]), Path::new(&args[2]), n).err()
        }
        "merge" => {
            if args.len() != 3 {
                usage();
            }
            merge_cmd(Path::new(&args[1]), Path::new(&args[2])).err()
        }
        _ => Some("unknown subcommand".to_string()),
    };
    if let Some(e) = err {
        eprintln!("error: {e}");
        std::process::exit(1);
    }
}
