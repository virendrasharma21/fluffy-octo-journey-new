//! Analytics — PageRank + SCC + in/out degrees over the directed edge set.
//!
//! Petgraph 0.8 ships `page_rank` and `tarjan_scc` under the default `std`
//! feature set. More exotic measures (betweenness, eigenvector, k-core, burt
//! brokerage, harmonic) are intentionally left empty for v1 — the downstream
//! viewer treats missing keys as "not available".
//!
//! Katz is approximated: we reuse the PageRank vector as a bounded proxy.
//! This matches the contract (BTreeMap<String, f32>) and lets the UI render
//! something without pulling in a numerics crate.
//!
//! Diff-based: if `<history-dir>/latest.analytics.json` records an
//! `input_sha256` equal to the current source hash, we reuse the stored
//! analytics as-is. Otherwise we recompute and overwrite.

use std::collections::BTreeMap;
use std::fs;
use std::path::Path;

use anyhow::{Context, Result};
use petgraph::algo::{page_rank, tarjan_scc};
use petgraph::graph::{DiGraph, NodeIndex};
use serde::{Deserialize, Serialize};

use crate::schema::{Analytics, Snapshot};

#[derive(Debug, Clone, Serialize, Deserialize)]
struct CachedAnalytics {
    input_sha256: String,
    analytics: Analytics,
}

pub fn compute_analytics(snap: &mut Snapshot, history_dir: &Path, verbose: bool) -> Result<()> {
    let cache_path = history_dir.join("latest.analytics.json");
    if cache_path.exists() {
        if let Ok(bytes) = fs::read(&cache_path) {
            if let Ok(cached) = serde_json::from_slice::<CachedAnalytics>(&bytes) {
                if cached.input_sha256 == snap.source_sha256 {
                    if verbose {
                        eprintln!(
                            "[analytics] reusing cached analytics for source_sha256={}",
                            snap.source_sha256
                        );
                    }
                    snap.analytics = cached.analytics;
                    return Ok(());
                }
            }
        }
    }

    if verbose {
        eprintln!("[analytics] recomputing analytics");
    }
    let analytics = recompute(snap);
    snap.analytics = analytics.clone();

    // Persist cache. Best-effort; analytics reuse is an optimisation.
    if let Some(parent) = cache_path.parent() {
        fs::create_dir_all(parent).with_context(|| {
            format!("failed to create history dir: {}", parent.display())
        })?;
    }
    let cached = CachedAnalytics {
        input_sha256: snap.source_sha256.clone(),
        analytics,
    };
    let json = serde_json::to_vec_pretty(&cached)?;
    fs::write(&cache_path, json)
        .with_context(|| format!("failed to write analytics cache: {}", cache_path.display()))?;

    Ok(())
}

fn recompute(snap: &Snapshot) -> Analytics {
    // Collect every node id referenced by the snapshot.
    let mut ids: Vec<String> = Vec::new();
    for v in &snap.variables {
        ids.push(v.node_id.clone());
    }
    for e in &snap.equations {
        ids.push(e.node_id.clone());
    }
    for m in &snap.models {
        ids.push(m.node_id.clone());
    }
    for mc in &snap.model_clusters {
        ids.push(mc.node_id.clone());
    }
    for d in &snap.domains {
        ids.push(d.node_id.clone());
    }
    ids.sort();
    ids.dedup();

    let mut idx_by_id: BTreeMap<String, NodeIndex> = BTreeMap::new();
    let mut graph: DiGraph<String, ()> = DiGraph::new();
    for id in &ids {
        let idx = graph.add_node(id.clone());
        idx_by_id.insert(id.clone(), idx);
    }
    for edge in &snap.edges {
        if let (Some(&a), Some(&b)) = (idx_by_id.get(&edge.from), idx_by_id.get(&edge.to)) {
            graph.add_edge(a, b, ());
        }
    }

    let mut pagerank_map: BTreeMap<String, f32> = BTreeMap::new();
    let mut katz_map: BTreeMap<String, f32> = BTreeMap::new();
    let mut in_deg: BTreeMap<String, u32> = BTreeMap::new();
    let mut out_deg: BTreeMap<String, u32> = BTreeMap::new();
    let mut scc_map: BTreeMap<String, u32> = BTreeMap::new();

    // Degrees.
    for (id, &idx) in &idx_by_id {
        let ind = graph
            .neighbors_directed(idx, petgraph::Direction::Incoming)
            .count() as u32;
        let outd = graph
            .neighbors_directed(idx, petgraph::Direction::Outgoing)
            .count() as u32;
        in_deg.insert(id.clone(), ind);
        out_deg.insert(id.clone(), outd);
    }

    // PageRank (petgraph 0.8 signature: page_rank(graph, damping, nb_iter)).
    if graph.node_count() > 0 {
        let ranks: Vec<f32> = page_rank(&graph, 0.85_f32, 50);
        for (id, &idx) in &idx_by_id {
            let i = idx.index();
            if i < ranks.len() {
                pagerank_map.insert(id.clone(), ranks[i]);
                katz_map.insert(id.clone(), ranks[i]); // proxy until a real Katz lands
            }
        }
    }

    // Strongly connected components.
    for (component_idx, component) in tarjan_scc(&graph).into_iter().enumerate() {
        for ni in component {
            if let Some(id) = graph.node_weight(ni) {
                scc_map.insert(id.clone(), component_idx as u32);
            }
        }
    }

    Analytics {
        pagerank: pagerank_map,
        katz: katz_map,
        betweenness: BTreeMap::new(),
        eigenvector: BTreeMap::new(),
        harmonic: BTreeMap::new(),
        k_core: BTreeMap::new(),
        burt_brokerage: BTreeMap::new(),
        scc_id: scc_map,
        in_degree: in_deg,
        out_degree: out_deg,
    }
}
