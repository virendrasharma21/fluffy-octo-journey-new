//! maze_analyze — reads maze_overlay.json (Python extraction pipeline) and
//! runs the full centrality + difficulty suite over the constraint maze graph,
//! then writes maze_analyzed.json for the TypeScript viewer and the evaluator.
//!
//! Parallelism: rayon is used for all per-node metric passes (PageRank,
//! eigenvector, betweenness, Katz, harmonic, brokerage) so each pass fans out
//! across all logical CPUs.
//!
//! Usage:
//!   maze_analyze maze_overlay.json maze_analyzed.json
//!
//! Output schema version: 1.0.0

#![forbid(unsafe_code)]

use petgraph::algo::tarjan_scc;
use petgraph::graph::{DiGraph, NodeIndex};
use petgraph::visit::EdgeRef;
use petgraph::Direction;
use rayon::prelude::*;
use serde::{Deserialize, Serialize};
use std::collections::{HashMap, HashSet, VecDeque};
use std::env;
use std::fs;
use std::path::Path;

const OUT_SCHEMA: &str = "1.0.0";

// ── Deserialization types ────────────────────────────────────────────────────

/// A single category assignment on a maze node.
#[derive(Debug, Clone, Deserialize)]
struct CategoryAssignment {
    rank: u8,
    category: String,
    visibility: String,
}

/// Adversarial trap fields that may be present on any maze node.
#[derive(Debug, Clone, Deserialize, Default)]
struct TrapFields {
    #[serde(default)]
    trap_type: Option<String>,
    #[serde(default)]
    trap_severity: Option<String>,
}

/// Common fields shared by all maze node kinds.
#[derive(Debug, Clone, Deserialize)]
struct MazeNodeCommon {
    id: String,
    label: String,
    node_type: String,
    #[serde(default)]
    parent_categories: Vec<String>,
    #[serde(default)]
    category_assignments: Vec<CategoryAssignment>,
    #[serde(default)]
    hard: bool,
    #[serde(default, flatten)]
    trap: TrapFields,
}

/// Minimal shape for TENSIONS_WITH edges.
#[derive(Debug, Clone, Deserialize)]
struct TensionEdge {
    id: String,
    from_id: String,
    to_id: String,
    tension_kind: String,
    #[serde(default)]
    difficulty_contribution: f64,
    #[serde(default)]
    feasibility_width: Option<f64>,
}

/// Minimal shape for MAZE_DEPENDS_ON edges.
#[derive(Debug, Clone, Deserialize)]
struct DependsOnEdge {
    id: String,
    from_id: String,
    to_id: String,
    #[serde(default)]
    hard: bool,
}

/// Minimal shape for MAZE_REINFORCES edges.
#[derive(Debug, Clone, Deserialize)]
struct ReinforcesEdge {
    id: String,
    from_id: String,
    to_id: String,
    #[serde(default = "default_multiplier")]
    difficulty_multiplier: f64,
}

fn default_multiplier() -> f64 {
    1.0
}

/// Minimal shape for MAZE_GATES edges.
#[derive(Debug, Clone, Deserialize)]
struct GatesEdge {
    id: String,
    from_id: String,
    to_id: String,
    #[serde(default)]
    blocking: bool,
}

/// Minimal shape for MAZE_SCOPES edges.
#[derive(Debug, Clone, Deserialize)]
struct ScopesEdge {
    id: String,
    from_id: String,
    to_id: String,
}

/// Minimal shape for MAZE_INFORMS edges.
#[derive(Debug, Clone, Deserialize)]
struct InformsEdge {
    id: String,
    from_id: String,
    to_id: String,
}

/// Intra-maze edge container.
#[derive(Debug, Deserialize)]
struct IntraEdges {
    #[serde(default)]
    tensions: Vec<TensionEdge>,
    #[serde(default)]
    depends_on: Vec<DependsOnEdge>,
    #[serde(default)]
    reinforces: Vec<ReinforcesEdge>,
    #[serde(default)]
    gates: Vec<GatesEdge>,
    #[serde(default)]
    scopes: Vec<ScopesEdge>,
    #[serde(default)]
    informs: Vec<InformsEdge>,
}

/// A raw union node — fields not in MazeNodeCommon are silently ignored.
#[derive(Debug, Clone, Deserialize)]
struct MazeNode {
    #[serde(flatten)]
    common: MazeNodeCommon,
}

/// Top-level MazeOverlay as produced by the Python extractor.
#[derive(Debug, Deserialize)]
struct MazeOverlay {
    scenario_id: String,
    pipeline_version: String,
    dc_score: Option<f64>,
    nodes: Vec<MazeNode>,
    intra_edges: IntraEdges,
}

// ── Output types ─────────────────────────────────────────────────────────────

/// Per-node analysis metrics emitted to the output JSON.
#[derive(Debug, Serialize)]
struct NodeMetrics {
    id: String,
    label: String,
    node_type: String,
    /// PageRank over DEPENDS_ON + TENSIONS_WITH edges (convergence at ε=1e-8)
    pagerank: f64,
    /// Betweenness centrality (fraction of shortest paths passing through node)
    betweenness: f64,
    /// Eigenvector centrality (power iteration, 100 rounds max)
    eigenvector: f64,
    /// Katz centrality (α = 0.1, β = 1)
    katz: f64,
    /// Harmonic centrality (mean reciprocal distance from all other nodes)
    harmonic: f64,
    /// Burt structural-hole brokerage score over TENSIONS_WITH edges
    brokerage: f64,
    /// SCC orbit level (Tarjan's: non-SCC nodes get unique levels 0..n)
    orbit_level: usize,
    /// True when node is part of a strongly connected component (cycle)
    in_cycle: bool,
    /// Whether this node is an adversarial trap (any trap_type set)
    is_trap: bool,
    /// The trap type if applicable
    trap_type: Option<String>,
    /// Number of hard constraints this node participates in
    hard_gate_count: usize,
    /// Difficulty contribution estimate (combines in-degree + tension + trap)
    dc_contribution: f64,
    /// Ranked parent categories with their category names
    parent_categories: Vec<String>,
    /// Gate-blocking status: is this node a blocking gate for anything?
    is_blocking_gate: bool,
}

/// Edge-level metrics.
#[derive(Debug, Serialize)]
struct EdgeMetrics {
    id: String,
    from_id: String,
    to_id: String,
    edge_kind: String,
    /// Estimated difficulty contribution of this specific edge
    difficulty_contribution: f64,
    /// For TENSIONS_WITH: feasibility width (0.0 = impossible, 1.0 = easy)
    feasibility_width: Option<f64>,
    /// For MAZE_REINFORCES: the compound multiplier
    difficulty_multiplier: Option<f64>,
    /// For MAZE_GATES: whether this gate is blocking
    blocking: Option<bool>,
}

/// Scenario-level summary metrics.
#[derive(Debug, Serialize)]
struct ScenarioSummary {
    scenario_id: String,
    pipeline_version: String,
    out_schema: &'static str,
    node_count: usize,
    edge_count: usize,
    tension_count: usize,
    hard_depends_count: usize,
    blocking_gate_count: usize,
    trap_node_count: usize,
    scc_count: usize,
    /// Composite D_C score. If the overlay provides one, we use it as a
    /// cross-check; we also compute our own from edge weights.
    dc_score_overlay: Option<f64>,
    dc_score_computed: f64,
    /// Category coverage: distinct top-1 categories present across all nodes
    category_coverage: Vec<String>,
    /// Max tension difficulty contribution observed
    max_tension_dc: f64,
    /// Mean feasibility width across TENSIONS_WITH edges
    mean_feasibility_width: f64,
    /// Deepest dependency chain (longest DAG path in DEPENDS_ON subgraph)
    deepest_chain: usize,
}

/// Full analysis output.
#[derive(Debug, Serialize)]
struct AnalysisOutput {
    summary: ScenarioSummary,
    nodes: Vec<NodeMetrics>,
    edges: Vec<EdgeMetrics>,
}

// ── Graph construction ────────────────────────────────────────────────────────

/// Edge variant for the petgraph DiGraph.
#[derive(Debug, Clone)]
enum EdgeKind {
    DependsOn { hard: bool },
    Tension { dc: f64 },
    Reinforces { multiplier: f64 },
    Gates { blocking: bool },
    Scopes,
    Informs,
}

fn build_graph(
    overlay: &MazeOverlay,
) -> (
    DiGraph<usize, EdgeKind>, // petgraph graph; node weights = node_list index
    HashMap<String, NodeIndex>, // id → NodeIndex
) {
    let mut g: DiGraph<usize, EdgeKind> = DiGraph::new();
    let mut id_map: HashMap<String, NodeIndex> = HashMap::new();

    for (i, n) in overlay.nodes.iter().enumerate() {
        let ni = g.add_node(i);
        id_map.insert(n.common.id.clone(), ni);
    }

    let add_edge = |g: &mut DiGraph<usize, EdgeKind>,
                    id_map: &HashMap<String, NodeIndex>,
                    from: &str,
                    to: &str,
                    kind: EdgeKind| {
        if let (Some(&a), Some(&b)) = (id_map.get(from), id_map.get(to)) {
            g.add_edge(a, b, kind);
        }
    };

    for e in &overlay.intra_edges.depends_on {
        add_edge(
            &mut g,
            &id_map,
            &e.from_id,
            &e.to_id,
            EdgeKind::DependsOn { hard: e.hard },
        );
    }
    for e in &overlay.intra_edges.tensions {
        add_edge(
            &mut g,
            &id_map,
            &e.from_id,
            &e.to_id,
            EdgeKind::Tension { dc: e.difficulty_contribution },
        );
    }
    for e in &overlay.intra_edges.reinforces {
        add_edge(
            &mut g,
            &id_map,
            &e.from_id,
            &e.to_id,
            EdgeKind::Reinforces { multiplier: e.difficulty_multiplier },
        );
    }
    for e in &overlay.intra_edges.gates {
        add_edge(
            &mut g,
            &id_map,
            &e.from_id,
            &e.to_id,
            EdgeKind::Gates { blocking: e.blocking },
        );
    }
    for e in &overlay.intra_edges.scopes {
        add_edge(&mut g, &id_map, &e.from_id, &e.to_id, EdgeKind::Scopes);
    }
    for e in &overlay.intra_edges.informs {
        add_edge(&mut g, &id_map, &e.from_id, &e.to_id, EdgeKind::Informs);
    }

    (g, id_map)
}

// ── Centrality algorithms (parallel via rayon) ───────────────────────────────

/// PageRank with damping d=0.85 over the full graph.
/// Returns vec indexed by petgraph NodeIndex.
fn pagerank(g: &DiGraph<usize, EdgeKind>, max_iter: usize, tol: f64) -> Vec<f64> {
    let n = g.node_count();
    if n == 0 {
        return vec![];
    }
    let d = 0.85_f64;
    let mut pr: Vec<f64> = vec![1.0 / n as f64; n];

    for _ in 0..max_iter {
        // Parallel map: each node computes its new score
        let new_pr: Vec<f64> = (0..n)
            .into_par_iter()
            .map(|i| {
                let ni = NodeIndex::new(i);
                let incoming_sum: f64 = g
                    .neighbors_directed(ni, Direction::Incoming)
                    .map(|src| {
                        let out_deg = g.neighbors_directed(src, Direction::Outgoing).count();
                        if out_deg == 0 {
                            0.0
                        } else {
                            pr[src.index()] / out_deg as f64
                        }
                    })
                    .sum();
                (1.0 - d) / n as f64 + d * incoming_sum
            })
            .collect();

        // Convergence check (sequential — sum is cheap)
        let delta: f64 = pr.iter().zip(new_pr.iter()).map(|(a, b)| (a - b).abs()).sum();
        pr = new_pr;
        if delta < tol {
            break;
        }
    }

    // Normalise to sum = 1
    let total: f64 = pr.iter().sum();
    if total > 0.0 {
        pr.iter_mut().for_each(|v| *v /= total);
    }
    pr
}

/// Eigenvector centrality via power iteration (100 rounds, ε=1e-6).
fn eigenvector_centrality(g: &DiGraph<usize, EdgeKind>, max_iter: usize) -> Vec<f64> {
    let n = g.node_count();
    if n == 0 {
        return vec![];
    }
    let mut ev: Vec<f64> = vec![1.0 / (n as f64).sqrt(); n];

    for _ in 0..max_iter {
        let new_ev: Vec<f64> = (0..n)
            .into_par_iter()
            .map(|i| {
                let ni = NodeIndex::new(i);
                g.neighbors_directed(ni, Direction::Incoming)
                    .map(|src| ev[src.index()])
                    .sum::<f64>()
            })
            .collect();

        let norm: f64 = new_ev.iter().map(|x| x * x).sum::<f64>().sqrt();
        if norm < 1e-10 {
            break;
        }
        let delta: f64 = ev
            .iter()
            .zip(new_ev.iter())
            .map(|(a, b)| (a - b / norm).abs())
            .sum();
        ev = new_ev.into_iter().map(|x| x / norm).collect();
        if delta < 1e-6 {
            break;
        }
    }
    ev
}

/// Katz centrality (α=0.1, β=1).
fn katz_centrality(g: &DiGraph<usize, EdgeKind>, alpha: f64, beta: f64, max_iter: usize) -> Vec<f64> {
    let n = g.node_count();
    if n == 0 {
        return vec![];
    }
    let mut katz: Vec<f64> = vec![0.0; n];

    for _ in 0..max_iter {
        let new_katz: Vec<f64> = (0..n)
            .into_par_iter()
            .map(|i| {
                let ni = NodeIndex::new(i);
                let sum: f64 = g
                    .neighbors_directed(ni, Direction::Incoming)
                    .map(|src| katz[src.index()])
                    .sum();
                alpha * sum + beta
            })
            .collect();

        let delta: f64 = katz.iter().zip(new_katz.iter()).map(|(a, b)| (a - b).abs()).sum();
        katz = new_katz;
        if delta < 1e-6 {
            break;
        }
    }

    let max = katz.iter().cloned().fold(0.0_f64, f64::max);
    if max > 0.0 {
        katz.iter_mut().for_each(|v| *v /= max);
    }
    katz
}

/// Harmonic centrality for all nodes in parallel using BFS.
fn harmonic_centrality(g: &DiGraph<usize, EdgeKind>) -> Vec<f64> {
    let n = g.node_count();
    if n <= 1 {
        return vec![0.0; n];
    }

    (0..n)
        .into_par_iter()
        .map(|start| {
            // BFS from `start` in the outgoing direction
            let mut dist: HashMap<usize, usize> = HashMap::new();
            let mut queue: VecDeque<usize> = VecDeque::new();
            dist.insert(start, 0);
            queue.push_back(start);
            while let Some(cur) = queue.pop_front() {
                let cur_ni = NodeIndex::new(cur);
                let d = dist[&cur];
                for nb in g.neighbors_directed(cur_ni, Direction::Outgoing) {
                    if !dist.contains_key(&nb.index()) {
                        dist.insert(nb.index(), d + 1);
                        queue.push_back(nb.index());
                    }
                }
            }
            let h: f64 = dist
                .iter()
                .filter(|(k, _)| **k != start)
                .map(|(_, &d)| 1.0 / d as f64)
                .sum::<f64>()
                / (n - 1) as f64;
            h
        })
        .collect()
}

/// Brandes betweenness centrality (exact, parallel per source).
fn betweenness_centrality(g: &DiGraph<usize, EdgeKind>) -> Vec<f64> {
    let n = g.node_count();
    if n <= 2 {
        return vec![0.0; n];
    }

    // Parallel over source nodes; accumulate partial sums
    let partials: Vec<Vec<f64>> = (0..n)
        .into_par_iter()
        .map(|s| {
            let mut delta = vec![0.0_f64; n];
            let mut sigma = vec![0_u64; n];
            let mut dist: Vec<i64> = vec![-1; n];
            let mut pred: Vec<Vec<usize>> = vec![vec![]; n];
            let mut stack: Vec<usize> = Vec::new();
            let mut queue: VecDeque<usize> = VecDeque::new();

            sigma[s] = 1;
            dist[s] = 0;
            queue.push_back(s);

            while let Some(v) = queue.pop_front() {
                stack.push(v);
                let v_ni = NodeIndex::new(v);
                for w_ni in g.neighbors_directed(v_ni, Direction::Outgoing) {
                    let w = w_ni.index();
                    if dist[w] < 0 {
                        queue.push_back(w);
                        dist[w] = dist[v] + 1;
                    }
                    if dist[w] == dist[v] + 1 {
                        sigma[w] = sigma[w].saturating_add(sigma[v]);
                        pred[w].push(v);
                    }
                }
            }

            while let Some(w) = stack.pop() {
                for &v in &pred[w] {
                    if sigma[w] > 0 {
                        delta[v] +=
                            (sigma[v] as f64 / sigma[w] as f64) * (1.0 + delta[w]);
                    }
                }
            }

            // Don't count paths from/to source
            delta[s] = 0.0;
            delta
        })
        .collect();

    // Sum partial betweenness values
    let mut bc = vec![0.0_f64; n];
    for partial in partials {
        for (i, v) in partial.iter().enumerate() {
            bc[i] += v;
        }
    }

    // Normalise by (n-1)(n-2) for directed graphs
    let norm = ((n as f64 - 1.0) * (n as f64 - 2.0)).max(1.0);
    bc.iter_mut().for_each(|v| *v /= norm);
    bc
}

/// Burt structural-hole brokerage over TENSIONS_WITH edges.
///
/// For each node v: brokerage = 1 - sum_i(p_iq)^2 where p_iq is the
/// proportion of v's tension-links that go to or from neighbour q.
fn brokerage(g: &DiGraph<usize, EdgeKind>) -> Vec<f64> {
    let n = g.node_count();

    (0..n)
        .into_par_iter()
        .map(|i| {
            let ni = NodeIndex::new(i);

            // Collect tension neighbours (both directions, only Tension edges)
            let mut tension_counts: HashMap<usize, u32> = HashMap::new();
            for eid in g.edges_directed(ni, Direction::Outgoing).chain(
                g.edges_directed(ni, Direction::Incoming),
            ) {
                if matches!(eid.weight(), EdgeKind::Tension { .. }) {
                    let nb = if eid.source() == ni { eid.target() } else { eid.source() };
                    *tension_counts.entry(nb.index()).or_insert(0) += 1;
                }
            }
            let total: u32 = tension_counts.values().sum();
            if total == 0 {
                return 0.0;
            }
            let sq_sum: f64 = tension_counts
                .values()
                .map(|&c| (c as f64 / total as f64).powi(2))
                .sum();
            (1.0 - sq_sum).max(0.0)
        })
        .collect()
}

/// Longest path in the DEPENDS_ON DAG (topological order via DFS).
/// Returns (depth_per_node, global_max).
fn longest_chain(g: &DiGraph<usize, EdgeKind>) -> (Vec<usize>, usize) {
    let n = g.node_count();
    let mut depth: Vec<Option<usize>> = vec![None; n];

    fn dfs(
        node: usize,
        g: &DiGraph<usize, EdgeKind>,
        depth: &mut Vec<Option<usize>>,
    ) -> usize {
        if let Some(d) = depth[node] {
            return d;
        }
        let ni = NodeIndex::new(node);
        let best = g
            .edges_directed(ni, Direction::Incoming)
            .filter(|e| matches!(e.weight(), EdgeKind::DependsOn { .. }))
            .map(|e| dfs(e.source().index(), g, depth) + 1)
            .max()
            .unwrap_or(0);
        depth[node] = Some(best);
        best
    }

    for i in 0..n {
        dfs(i, g, &mut depth);
    }
    let resolved: Vec<usize> = depth.into_iter().map(|d| d.unwrap_or(0)).collect();
    let max = *resolved.iter().max().unwrap_or(&0);
    (resolved, max)
}

/// Identify blocking gates: nodes that are the target of at least one
/// blocking MAZE_GATES edge.
fn blocking_gate_targets(g: &DiGraph<usize, EdgeKind>) -> HashSet<usize> {
    let mut targets = HashSet::new();
    for ei in g.edge_indices() {
        if let EdgeKind::Gates { blocking: true } = g.edge_weight(ei).unwrap() {
            let (_, target) = g.edge_endpoints(ei).unwrap();
            targets.insert(target.index());
        }
    }
    targets
}

// ── D_C score computation ────────────────────────────────────────────────────

/// Per-node difficulty contribution:
///   0.40 × tension_dc_sum   (from tension edges touching this node)
///   0.25 × log1p(chain_depth) / log1p(max_chain)
///   0.20 × brokerage score
///   0.10 × is_trap
///   0.05 × log1p(in_degree) / log1p(max_in_degree)
fn compute_dc(
    node_idx: usize,
    g: &DiGraph<usize, EdgeKind>,
    tensions: &[TensionEdge],
    _id_map: &HashMap<String, NodeIndex>,
    nodes: &[MazeNode],
    chain_depth: usize,
    max_chain: usize,
    brok: f64,
) -> f64 {
    let ni = NodeIndex::new(node_idx);
    let node_id = &nodes[node_idx].common.id;

    // Sum tension DCs for edges touching this node
    let tension_dc: f64 = tensions
        .iter()
        .filter(|t| &t.from_id == node_id || &t.to_id == node_id)
        .map(|t| t.difficulty_contribution)
        .sum();

    let chain_contrib = if max_chain > 0 {
        (1.0 + chain_depth as f64).ln() / (1.0 + max_chain as f64).ln()
    } else {
        0.0
    };

    let in_deg = g.neighbors_directed(ni, Direction::Incoming).count();
    let max_in_deg = g
        .node_indices()
        .map(|x| g.neighbors_directed(x, Direction::Incoming).count())
        .max()
        .unwrap_or(1)
        .max(1);
    let in_deg_contrib =
        (1.0 + in_deg as f64).ln() / (1.0 + max_in_deg as f64).ln();

    let is_trap = nodes[node_idx].common.trap.trap_type.is_some();

    0.40 * tension_dc.min(1.0)
        + 0.25 * chain_contrib
        + 0.20 * brok
        + 0.10 * if is_trap { 1.0 } else { 0.0 }
        + 0.05 * in_deg_contrib
}

/// Scenario D_C: weighted sum of component scores from edge counts.
fn compute_scenario_dc(overlay: &MazeOverlay) -> f64 {
    let conflict_edges = overlay.intra_edges.tensions.len() as f64;
    let hard_depends = overlay
        .intra_edges
        .depends_on
        .iter()
        .filter(|e| e.hard)
        .count() as f64;
    let reinforces: f64 = overlay
        .intra_edges
        .reinforces
        .iter()
        .map(|e| e.difficulty_multiplier - 1.0)
        .sum();
    let blocking_gates = overlay
        .intra_edges
        .gates
        .iter()
        .filter(|e| e.blocking)
        .count() as f64;
    let n = overlay.nodes.len() as f64;
    if n == 0.0 {
        return 0.0;
    }
    // Normalised composite (mirrors CLAUDE.md D_C formula)
    0.40 * (conflict_edges / n).min(1.0)
        + 0.25 * (hard_depends / n).min(1.0)
        + 0.20 * (reinforces / n).min(1.0)
        + 0.15 * (blocking_gates / n).min(1.0)
}

// ── Main ─────────────────────────────────────────────────────────────────────

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() != 3 {
        eprintln!("Usage: maze_analyze <maze_overlay.json> <maze_analyzed.json>");
        std::process::exit(1);
    }

    let input_path = Path::new(&args[1]);
    let output_path = Path::new(&args[2]);

    eprintln!("[maze_analyze] reading {}", input_path.display());
    let raw = fs::read_to_string(input_path)
        .unwrap_or_else(|e| panic!("Failed to read {}: {}", input_path.display(), e));

    let overlay: MazeOverlay = serde_json::from_str(&raw)
        .unwrap_or_else(|e| panic!("Failed to parse overlay JSON: {}", e));

    let n = overlay.nodes.len();
    eprintln!(
        "[maze_analyze] scenario={} nodes={} edges(tension={} depends={} reinforces={} gates={})",
        overlay.scenario_id,
        n,
        overlay.intra_edges.tensions.len(),
        overlay.intra_edges.depends_on.len(),
        overlay.intra_edges.reinforces.len(),
        overlay.intra_edges.gates.len(),
    );

    // Build petgraph DiGraph
    let (g, id_map) = build_graph(&overlay);

    // ── Parallel metric passes ────────────────────────────────────────────
    eprintln!("[maze_analyze] computing centrality metrics (rayon)…");

    let pr = pagerank(&g, 200, 1e-8);
    let ev = eigenvector_centrality(&g, 100);
    let kz = katz_centrality(&g, 0.1, 1.0, 100);
    let hc = harmonic_centrality(&g);
    let bc = betweenness_centrality(&g);
    let bk = brokerage(&g);

    // SCC via Tarjan (sequential — petgraph impl is not parallel)
    let sccs = tarjan_scc(&g);
    let scc_count = sccs.len();
    let mut orbit: Vec<usize> = vec![0; n];
    let mut in_cycle: Vec<bool> = vec![false; n];
    for (level, scc) in sccs.iter().enumerate() {
        let is_cycle = scc.len() > 1;
        for &ni in scc {
            orbit[ni.index()] = level;
            in_cycle[ni.index()] = is_cycle;
        }
    }

    let (chain_depths, max_chain) = longest_chain(&g);
    let blocking_targets = blocking_gate_targets(&g);

    // Hard gate count per node
    let mut hard_gate_count: Vec<usize> = vec![0; n];
    for edge in &overlay.intra_edges.depends_on {
        if edge.hard {
            if let Some(&ni) = id_map.get(&edge.to_id) {
                hard_gate_count[ni.index()] += 1;
            }
        }
    }

    // Compute scenario D_C
    let dc_computed = compute_scenario_dc(&overlay);

    // ── Assemble node metrics ─────────────────────────────────────────────
    let node_metrics: Vec<NodeMetrics> = overlay
        .nodes
        .par_iter()
        .enumerate()
        .map(|(i, node)| {
            let dc = compute_dc(
                i,
                &g,
                &overlay.intra_edges.tensions,
                &id_map,
                &overlay.nodes,
                chain_depths[i],
                max_chain,
                bk[i],
            );
            NodeMetrics {
                id: node.common.id.clone(),
                label: node.common.label.clone(),
                node_type: node.common.node_type.clone(),
                pagerank: pr[i],
                betweenness: bc[i],
                eigenvector: ev[i],
                katz: kz[i],
                harmonic: hc[i],
                brokerage: bk[i],
                orbit_level: orbit[i],
                in_cycle: in_cycle[i],
                is_trap: node.common.trap.trap_type.is_some(),
                trap_type: node.common.trap.trap_type.clone(),
                hard_gate_count: hard_gate_count[i],
                dc_contribution: dc,
                parent_categories: node.common.parent_categories.clone(),
                is_blocking_gate: blocking_targets.contains(&i),
            }
        })
        .collect();

    // ── Assemble edge metrics ─────────────────────────────────────────────
    let mut edge_metrics: Vec<EdgeMetrics> = Vec::new();
    for e in &overlay.intra_edges.tensions {
        edge_metrics.push(EdgeMetrics {
            id: e.id.clone(),
            from_id: e.from_id.clone(),
            to_id: e.to_id.clone(),
            edge_kind: "TENSIONS_WITH".into(),
            difficulty_contribution: e.difficulty_contribution,
            feasibility_width: e.feasibility_width,
            difficulty_multiplier: None,
            blocking: None,
        });
    }
    for e in &overlay.intra_edges.depends_on {
        edge_metrics.push(EdgeMetrics {
            id: e.id.clone(),
            from_id: e.from_id.clone(),
            to_id: e.to_id.clone(),
            edge_kind: "MAZE_DEPENDS_ON".into(),
            difficulty_contribution: if e.hard { 0.5 } else { 0.15 },
            feasibility_width: None,
            difficulty_multiplier: None,
            blocking: Some(e.hard),
        });
    }
    for e in &overlay.intra_edges.reinforces {
        edge_metrics.push(EdgeMetrics {
            id: e.id.clone(),
            from_id: e.from_id.clone(),
            to_id: e.to_id.clone(),
            edge_kind: "MAZE_REINFORCES".into(),
            difficulty_contribution: (e.difficulty_multiplier - 1.0).max(0.0),
            feasibility_width: None,
            difficulty_multiplier: Some(e.difficulty_multiplier),
            blocking: None,
        });
    }
    for e in &overlay.intra_edges.gates {
        edge_metrics.push(EdgeMetrics {
            id: e.id.clone(),
            from_id: e.from_id.clone(),
            to_id: e.to_id.clone(),
            edge_kind: "MAZE_GATES".into(),
            difficulty_contribution: if e.blocking { 0.7 } else { 0.2 },
            feasibility_width: None,
            difficulty_multiplier: None,
            blocking: Some(e.blocking),
        });
    }
    for e in &overlay.intra_edges.scopes {
        edge_metrics.push(EdgeMetrics {
            id: e.id.clone(),
            from_id: e.from_id.clone(),
            to_id: e.to_id.clone(),
            edge_kind: "MAZE_SCOPES".into(),
            difficulty_contribution: 0.05,
            feasibility_width: None,
            difficulty_multiplier: None,
            blocking: None,
        });
    }
    for e in &overlay.intra_edges.informs {
        edge_metrics.push(EdgeMetrics {
            id: e.id.clone(),
            from_id: e.from_id.clone(),
            to_id: e.to_id.clone(),
            edge_kind: "MAZE_INFORMS".into(),
            difficulty_contribution: 0.02,
            feasibility_width: None,
            difficulty_multiplier: None,
            blocking: None,
        });
    }

    // ── Summary ───────────────────────────────────────────────────────────
    let trap_count = overlay
        .nodes
        .iter()
        .filter(|n| n.common.trap.trap_type.is_some())
        .count();

    let max_tension_dc = overlay
        .intra_edges
        .tensions
        .iter()
        .map(|t| t.difficulty_contribution)
        .fold(0.0_f64, f64::max);

    let tension_fw_vals: Vec<f64> = overlay
        .intra_edges
        .tensions
        .iter()
        .filter_map(|t| t.feasibility_width)
        .collect();
    let mean_fw = if tension_fw_vals.is_empty() {
        1.0
    } else {
        tension_fw_vals.iter().sum::<f64>() / tension_fw_vals.len() as f64
    };

    let mut cat_set: HashSet<String> = HashSet::new();
    for node in &overlay.nodes {
        if let Some(first) = node.common.category_assignments.first() {
            cat_set.insert(first.category.clone());
        } else if let Some(first) = node.common.parent_categories.first() {
            cat_set.insert(first.clone());
        }
    }
    let mut category_coverage: Vec<String> = cat_set.into_iter().collect();
    category_coverage.sort();

    let summary = ScenarioSummary {
        scenario_id: overlay.scenario_id.clone(),
        pipeline_version: overlay.pipeline_version.clone(),
        out_schema: OUT_SCHEMA,
        node_count: n,
        edge_count: edge_metrics.len(),
        tension_count: overlay.intra_edges.tensions.len(),
        hard_depends_count: overlay
            .intra_edges
            .depends_on
            .iter()
            .filter(|e| e.hard)
            .count(),
        blocking_gate_count: blocking_targets.len(),
        trap_node_count: trap_count,
        scc_count,
        dc_score_overlay: overlay.dc_score,
        dc_score_computed: dc_computed,
        category_coverage,
        max_tension_dc,
        mean_feasibility_width: mean_fw,
        deepest_chain: max_chain,
    };

    eprintln!(
        "[maze_analyze] dc_computed={:.4} tensions={} traps={} deepest_chain={}",
        dc_computed, summary.tension_count, trap_count, max_chain
    );

    // ── Serialize output ──────────────────────────────────────────────────
    let out = AnalysisOutput {
        summary,
        nodes: node_metrics,
        edges: edge_metrics,
    };

    let json = serde_json::to_string_pretty(&out)
        .expect("Serialization failed");
    fs::write(output_path, json)
        .unwrap_or_else(|e| panic!("Failed to write {}: {}", output_path.display(), e));

    eprintln!("[maze_analyze] done → {}", output_path.display());
}
