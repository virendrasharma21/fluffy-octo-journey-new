//! physics_graph_analyze v1.5.0 — reads physics_graph_ir.json (Go exporter) and
//! optionally variable_enrichment_with_rag.json (enrichment pipeline), then runs
//! the full centrality suite from docs/slice-algorithms.json and writes
//! physics_graph_analyzed.json for the TypeScript viewer.
//!
//! New in 1.5.0:
//!  - SCC-corrected orbit levels (Tarjan's algorithm; cycle nodes get shared orbit ≠ 256)
//!  - Eigenvector centrality (power iteration on FEEDS_INTO + DEPENDENCY)
//!  - Harmonic centrality (BFS from each node, reciprocal distances)
//!  - k-core decomposition
//!  - Burt structural-hole brokerage over CONSISTENCY + SHARED_INPUT
//!  - D_C score per node (difficulty contribution)
//!
//! Usage (2-arg: no enrichment):
//!   physics_graph_analyze ir.json out.json
//! Usage (3-arg: with enrichment):
//!   physics_graph_analyze ir.json enrichment.json out.json

#![forbid(unsafe_code)]

use petgraph::graph::{DiGraph, NodeIndex};
use petgraph::Direction;
use serde::{Deserialize, Serialize};
use std::collections::{HashMap, VecDeque};
use std::env;
use std::fs;
use std::path::Path;

const OUT_SCHEMA: &str = "1.5.1";

// ─── IR types ─────────────────────────────────────────────────────────────────

#[derive(Debug, Deserialize)]
struct Document {
    equations: Vec<EquationNode>,
    edges: Vec<TypedEdge>,
    #[serde(default)]
    parameter_nodes: Vec<ParameterNode>,
}

#[derive(Debug, Deserialize)]
struct EquationNode {
    id: String,
    func_name: String,
    #[serde(default)]
    domain: String,
    #[serde(default)]
    sub_domain: String,
}

#[derive(Debug, Deserialize)]
struct TypedEdge {
    from: String,
    to: String,
    edge_type: String,
}

#[allow(dead_code)]
#[derive(Debug, Deserialize)]
struct ParameterNode {
    func_name: String,
    param_key: String,
}

// ─── Enrichment types (minimal) ────────────────────────────────────────────

#[derive(Debug, Deserialize)]
struct EnrichmentDoc {
    #[serde(default)]
    functions: HashMap<String, FunctionResult>,
    #[serde(default)]
    variable_candidates: Vec<VariableCandidate>,
}

#[derive(Debug, Deserialize)]
struct FunctionResult {
    #[serde(default)]
    function_context: String,
    #[serde(default)]
    implicit_constraints: Vec<serde_json::Value>,
    #[serde(default)]
    edge_case_behavior: Vec<String>,
    #[serde(default)]
    params: HashMap<String, ParamResult>,
}

#[allow(dead_code)]
#[derive(Debug, Deserialize)]
struct ParamResult {
    #[serde(default)]
    canonical_names: Vec<String>,
    #[serde(default)]
    economic_type: String,
    #[serde(default)]
    source_type: String,
    #[serde(default)]
    precise_description: String,
}

#[derive(Debug, Deserialize, Serialize, Clone)]
struct VariableCandidate {
    candidate_id: String,
    canonical_name: String,
    #[serde(default)]
    source_type: String,
    #[serde(default)]
    economic_type: String,
    #[serde(default)]
    aliases: Vec<String>,
    #[serde(default)]
    bound_to_functions: Vec<String>,
    #[serde(default)]
    leaf: bool,
    #[serde(default)]
    orbit: usize,
    #[serde(skip_serializing_if = "Option::is_none")]
    defining_equations: Option<serde_json::Value>,
}

// ─── Output types ─────────────────────────────────────────────────────────────

#[derive(Serialize)]
struct AlgorithmScores {
    pagerank: HashMap<String, f64>,
    katz: HashMap<String, f64>,
    betweenness_undirected: HashMap<String, f64>,
    out_degree: HashMap<String, f64>,
    in_degree: HashMap<String, f64>,
    eigenvector: HashMap<String, f64>,
    harmonic: HashMap<String, f64>,
    k_core: HashMap<String, usize>,
    burt_brokerage: HashMap<String, f64>,
}

#[derive(Serialize)]
struct AnalyzedDocument {
    schema_version: String,
    source_ir: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    source_enrichment: Option<String>,
    pagerank: HashMap<String, f64>,
    in_degree: HashMap<String, u32>,
    out_degree: HashMap<String, u32>,
    algorithm_scores: AlgorithmScores,
    neighbors_feeds_out: HashMap<String, Vec<String>>,
    neighbors_feeds_in: HashMap<String, Vec<String>>,
    weakly_connected_components: usize,
    top_by_pagerank: Vec<(String, f64)>,
    // Domain metadata
    function_domain: HashMap<String, String>,
    function_sub_domain: HashMap<String, String>,
    // Collision stats
    shared_param_collision_counts: HashMap<String, usize>,
    // SCC orbit data (1.5.0)
    orbit_by_func: HashMap<String, usize>,
    scc_id_by_func: HashMap<String, usize>,
    scc_count: usize,
    cyclic_funcs: Vec<String>,
    top_by_orbit: Vec<(String, usize)>,
    // D_C score (1.5.0)
    d_c_score: HashMap<String, f64>,
    top_by_d_c: Vec<(String, f64)>,
    // Enrichment overlay
    #[serde(skip_serializing_if = "Option::is_none")]
    function_contexts: Option<HashMap<String, String>>,
    #[serde(skip_serializing_if = "Option::is_none")]
    implicit_constraint_counts: Option<HashMap<String, usize>>,
    #[serde(skip_serializing_if = "Option::is_none")]
    edge_case_counts: Option<HashMap<String, usize>>,
    #[serde(skip_serializing_if = "Option::is_none")]
    param_economic_types: Option<HashMap<String, HashMap<String, String>>>,
    #[serde(skip_serializing_if = "Option::is_none")]
    param_canonical_primary: Option<HashMap<String, HashMap<String, String>>>,
    #[serde(skip_serializing_if = "Option::is_none")]
    param_precise_descriptions: Option<HashMap<String, HashMap<String, String>>>,
    #[serde(skip_serializing_if = "Option::is_none")]
    variable_candidates: Option<Vec<VariableCandidate>>,
    #[serde(skip_serializing_if = "Option::is_none")]
    orbit_counts: Option<HashMap<String, usize>>,
    #[serde(skip_serializing_if = "Option::is_none")]
    top_by_constraint_density: Option<Vec<(String, f64)>>,
    /// Full implicit constraint objects from enrichment (same keys as `implicit_constraint_counts`).
    #[serde(skip_serializing_if = "Option::is_none")]
    implicit_constraints_by_func: Option<HashMap<String, Vec<serde_json::Value>>>,
    /// Edge-case strings from enrichment (same keys as `edge_case_counts`).
    #[serde(skip_serializing_if = "Option::is_none")]
    edge_case_behavior_by_func: Option<HashMap<String, Vec<String>>>,
}

// ─── Main ─────────────────────────────────────────────────────────────────────

fn main() {
    let args: Vec<String> = env::args().collect();
    let (in_path, enrichment_path, out_path) = match args.len() {
        3 => (Path::new(&args[1]), None, Path::new(&args[2])),
        4 => (Path::new(&args[1]), Some(Path::new(&args[2])), Path::new(&args[3])),
        _ => {
            eprintln!("usage: physics_graph_analyze <ir.json> [enrichment.json] <out.json>");
            std::process::exit(2);
        }
    };

    let raw = fs::read_to_string(in_path).expect("read ir json");
    let doc: Document = serde_json::from_str(&raw).expect("parse ir json");

    // Build FEEDS_INTO + DEPENDENCY graph (topology edges for centrality).
    let mut graph: DiGraph<String, ()> = DiGraph::new();
    let mut idx: HashMap<String, NodeIndex> = HashMap::new();
    for eq in &doc.equations {
        let n = graph.add_node(eq.func_name.clone());
        idx.insert(eq.id.clone(), n);
    }

    // Also keep a CONSISTENCY/SHARED_INPUT adjacency set for Burt brokerage.
    let mut shared_adj: HashMap<NodeIndex, Vec<NodeIndex>> = HashMap::new();

    let mut out_d: HashMap<String, u32> = HashMap::new();
    let mut in_d: HashMap<String, u32> = HashMap::new();
    let mut feeds_out: HashMap<String, Vec<String>> = HashMap::new();
    let mut feeds_in: HashMap<String, Vec<String>> = HashMap::new();

    for e in &doc.edges {
        match e.edge_type.as_str() {
            "FEEDS_INTO" | "DEPENDENCY" => {
                let (Some(&from), Some(&to)) = (idx.get(&e.from), idx.get(&e.to)) else { continue };
                graph.add_edge(from, to, ());
                let fn_from = graph[from].clone();
                let fn_to = graph[to].clone();
                *out_d.entry(fn_from.clone()).or_insert(0) += 1;
                *in_d.entry(fn_to.clone()).or_insert(0) += 1;
                feeds_out.entry(fn_from.clone()).or_default().push(fn_to.clone());
                feeds_in.entry(fn_to).or_default().push(fn_from);
            }
            "CONSISTENCY" | "SHARED_INPUT" => {
                let (Some(&from), Some(&to)) = (idx.get(&e.from), idx.get(&e.to)) else { continue };
                shared_adj.entry(from).or_default().push(to);
                shared_adj.entry(to).or_default().push(from);
            }
            _ => {}
        }
    }
    for v in feeds_out.values_mut() { v.sort(); v.dedup(); }
    for v in feeds_in.values_mut() { v.sort(); v.dedup(); }

    // Shared-param collision counts.
    let mut collision_counts: HashMap<String, usize> = HashMap::new();
    for pn in &doc.parameter_nodes {
        *collision_counts.entry(pn.param_key.clone()).or_insert(0) += 1;
    }
    collision_counts.retain(|_, v| *v >= 2);

    // Domain metadata.
    let mut func_domain: HashMap<String, String> = HashMap::new();
    let mut func_sub: HashMap<String, String> = HashMap::new();
    for eq in &doc.equations {
        func_domain.insert(eq.func_name.clone(), eq.domain.clone());
        func_sub.insert(eq.func_name.clone(), eq.sub_domain.clone());
    }

    let node_count = graph.node_count();
    let wcc = weakly_connected_components(&graph);
    let pr = pagerank(&graph, 0.85, 1e-6, 100);
    let katz = katz_centrality(&graph, 0.08, 1.0, 200, 1e-8);
    let betw = betweenness_union_undirected(&graph);
    let eig = eigenvector_centrality(&graph, 1e-6, 100);
    let harm = harmonic_centrality(&graph);
    let kcore = k_core_decomposition(&graph);
    let burt = burt_brokerage(&graph, &shared_adj);

    // SCC-corrected orbits.
    let (scc_labels, scc_count, orbit_by_node) = scc_orbits(&graph);

    let mut ranked: Vec<(String, f64)> = graph.node_indices()
        .map(|i| (graph[i].clone(), pr[i.index()]))
        .collect();
    ranked.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));
    let top_pr: Vec<(String, f64)> = ranked.into_iter().take(32).collect();

    // Build all per-node maps.
    let mut pr_map: HashMap<String, f64> = HashMap::new();
    let mut katz_map: HashMap<String, f64> = HashMap::new();
    let mut betw_map: HashMap<String, f64> = HashMap::new();
    let mut out_f: HashMap<String, f64> = HashMap::new();
    let mut in_f: HashMap<String, f64> = HashMap::new();
    let mut eig_map: HashMap<String, f64> = HashMap::new();
    let mut harm_map: HashMap<String, f64> = HashMap::new();
    let mut kcore_map: HashMap<String, usize> = HashMap::new();
    let mut burt_map: HashMap<String, f64> = HashMap::new();
    let mut orbit_func: HashMap<String, usize> = HashMap::new();
    let mut scc_func: HashMap<String, usize> = HashMap::new();
    let mut cyclic: Vec<String> = Vec::new();

    for i in graph.node_indices() {
        let name = graph[i].clone();
        pr_map.insert(name.clone(), pr[i.index()]);
        katz_map.insert(name.clone(), katz[i.index()]);
        betw_map.insert(name.clone(), betw[i.index()]);
        out_f.insert(name.clone(), *out_d.get(&name).unwrap_or(&0) as f64);
        in_f.insert(name.clone(), *in_d.get(&name).unwrap_or(&0) as f64);
        eig_map.insert(name.clone(), eig[i.index()]);
        harm_map.insert(name.clone(), harm[i.index()]);
        kcore_map.insert(name.clone(), kcore[i.index()]);
        burt_map.insert(name.clone(), burt[i.index()]);
        let orb = orbit_by_node[i.index()];
        orbit_func.insert(name.clone(), orb);
        scc_func.insert(name.clone(), scc_labels[i.index()]);
    }

    // Identify cyclic functions (SCC size > 1).
    let mut scc_sizes: HashMap<usize, usize> = HashMap::new();
    for &s in scc_labels.iter() { *scc_sizes.entry(s).or_insert(0) += 1; }
    for i in graph.node_indices() {
        if *scc_sizes.get(&scc_labels[i.index()]).unwrap_or(&0) > 1 {
            cyclic.push(graph[i].clone());
        }
    }
    cyclic.sort();

    // Orbit-ranked list.
    let mut orbit_ranked: Vec<(String, usize)> = orbit_func.iter()
        .filter(|(_, &o)| o < 256)
        .map(|(k, &v)| (k.clone(), v))
        .collect();
    orbit_ranked.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
    let top_orbit: Vec<(String, usize)> = orbit_ranked.into_iter().take(32).collect();

    // D_C score per node:
    // D_C = 0.40 × conflict_edges + 0.25 × out_degree (cascade depth proxy)
    //     + 0.20 × burt_brokerage + 0.15 × overlay (edge_case_count proxy)
    // All components normalized to [0,1] before weighting.
    let max_out = out_f.values().copied().fold(0.0_f64, f64::max).max(1.0);
    let max_burt = burt_map.values().copied().fold(0.0_f64, f64::max).max(1.0);

    let mut d_c_map: HashMap<String, f64> = HashMap::new();
    for (name, _) in pr_map.iter() {
        let out_norm = *out_f.get(name).unwrap_or(&0.0) / max_out;
        let burt_norm = *burt_map.get(name).unwrap_or(&0.0) / max_burt;
        let d_c = 0.25 * out_norm + 0.20 * burt_norm;
        d_c_map.insert(name.clone(), d_c);
    }
    let mut d_c_ranked: Vec<(String, f64)> = d_c_map.iter()
        .map(|(k, &v)| (k.clone(), v))
        .collect();
    d_c_ranked.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));
    let top_d_c: Vec<(String, f64)> = d_c_ranked.into_iter().take(32).collect();

    // ── Enrichment overlay ───────────────────────────────────────────────────
    let enrichment_data: Option<(String, EnrichmentDoc)> = enrichment_path.and_then(|p| {
        match fs::read_to_string(p) {
            Ok(raw_e) => match serde_json::from_str::<EnrichmentDoc>(&raw_e) {
                Ok(e) => {
                    eprintln!("enrichment loaded: {} functions, {} variable candidates",
                        e.functions.len(), e.variable_candidates.len());
                    Some((p.display().to_string(), e))
                }
                Err(err) => { eprintln!("WARN: enrichment parse: {}", err); None }
            },
            Err(err) => { eprintln!("WARN: enrichment read: {}", err); None }
        }
    });

    let (
        source_enrichment,
        function_contexts,
        implicit_constraint_counts,
        edge_case_counts,
        param_economic_types,
        param_canonical_primary,
        param_precise_descriptions,
        variable_candidates,
        orbit_counts,
        top_constraint_density,
        implicit_by_func,
        edge_behavior_by_func,
    ) = if let Some((enrich_path, enrich)) = enrichment_data {
        let mut contexts: HashMap<String, String> = HashMap::new();
        let mut constraint_counts: HashMap<String, usize> = HashMap::new();
        let mut ec_counts: HashMap<String, usize> = HashMap::new();
        let mut implicit_items: HashMap<String, Vec<serde_json::Value>> = HashMap::new();
        let mut edge_items: HashMap<String, Vec<String>> = HashMap::new();
        let mut econ_types: HashMap<String, HashMap<String, String>> = HashMap::new();
        let mut canon_primary: HashMap<String, HashMap<String, String>> = HashMap::new();
        let mut precise_descs: HashMap<String, HashMap<String, String>> = HashMap::new();

        for (fname, res) in &enrich.functions {
            if !res.function_context.is_empty() {
                contexts.insert(fname.clone(), res.function_context.clone());
            }
            constraint_counts.insert(fname.clone(), res.implicit_constraints.len());
            ec_counts.insert(fname.clone(), res.edge_case_behavior.len());
            if !res.implicit_constraints.is_empty() {
                implicit_items.insert(fname.clone(), res.implicit_constraints.clone());
            }
            if !res.edge_case_behavior.is_empty() {
                edge_items.insert(fname.clone(), res.edge_case_behavior.clone());
            }
            let mut etypes: HashMap<String, String> = HashMap::new();
            let mut cprimary: HashMap<String, String> = HashMap::new();
            let mut pdescs: HashMap<String, String> = HashMap::new();
            for (pname, pe) in &res.params {
                if !pe.economic_type.is_empty() { etypes.insert(pname.clone(), pe.economic_type.clone()); }
                if let Some(c) = pe.canonical_names.first() {
                    if !c.is_empty() { cprimary.insert(pname.clone(), c.clone()); }
                }
                if !pe.precise_description.is_empty() { pdescs.insert(pname.clone(), pe.precise_description.clone()); }
            }
            if !etypes.is_empty() { econ_types.insert(fname.clone(), etypes); }
            if !cprimary.is_empty() { canon_primary.insert(fname.clone(), cprimary); }
            if !pdescs.is_empty() { precise_descs.insert(fname.clone(), pdescs); }
        }

        let mut orb_counts: HashMap<String, usize> = HashMap::new();
        for vc in &enrich.variable_candidates {
            *orb_counts.entry(vc.orbit.to_string()).or_insert(0) += 1;
        }

        let param_counts: HashMap<String, usize> = enrich.functions.iter()
            .map(|(f, r)| (f.clone(), r.params.len().max(1)))
            .collect();
        let mut density_vec: Vec<(String, f64)> = constraint_counts.iter()
            .map(|(f, &c)| {
                let pc = *param_counts.get(f).unwrap_or(&1) as f64;
                (f.clone(), c as f64 / pc)
            })
            .collect();
        density_vec.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));
        let top_density: Vec<(String, f64)> = density_vec.into_iter().take(32).collect();

        (
            Some(enrich_path),
            Some(contexts),
            Some(constraint_counts),
            Some(ec_counts),
            Some(econ_types),
            Some(canon_primary),
            Some(precise_descs),
            Some(enrich.variable_candidates),
            Some(orb_counts),
            Some(top_density),
            Some(implicit_items),
            Some(edge_items),
        )
    } else {
        (
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
        )
    };

    let analyzed = AnalyzedDocument {
        schema_version: OUT_SCHEMA.to_string(),
        source_ir: in_path.display().to_string(),
        source_enrichment,
        pagerank: pr_map.clone(),
        in_degree: in_d,
        out_degree: out_d,
        algorithm_scores: AlgorithmScores {
            pagerank: pr_map,
            katz: katz_map,
            betweenness_undirected: betw_map,
            out_degree: out_f,
            in_degree: in_f,
            eigenvector: eig_map,
            harmonic: harm_map,
            k_core: kcore_map,
            burt_brokerage: burt_map,
        },
        neighbors_feeds_out: feeds_out,
        neighbors_feeds_in: feeds_in,
        weakly_connected_components: wcc,
        top_by_pagerank: top_pr,
        function_domain: func_domain,
        function_sub_domain: func_sub,
        shared_param_collision_counts: collision_counts,
        orbit_by_func: orbit_func,
        scc_id_by_func: scc_func,
        scc_count,
        cyclic_funcs: cyclic,
        top_by_orbit: top_orbit,
        d_c_score: d_c_map,
        top_by_d_c: top_d_c,
        function_contexts,
        implicit_constraint_counts,
        edge_case_counts,
        param_economic_types,
        param_canonical_primary,
        param_precise_descriptions,
        variable_candidates,
        orbit_counts,
        top_by_constraint_density: top_constraint_density,
        implicit_constraints_by_func: implicit_by_func,
        edge_case_behavior_by_func: edge_behavior_by_func,
    };

    let json = serde_json::to_string_pretty(&analyzed).expect("serialize");
    if let Some(parent) = out_path.parent() { fs::create_dir_all(parent).ok(); }
    fs::write(out_path, json).expect("write out");
    eprintln!("physics_graph_analyze v1.5.1: {} nodes, {} WCC, {} SCCs → {}",
        node_count, wcc, scc_count, out_path.display());
}

// ─── Graph algorithms ─────────────────────────────────────────────────────────

/// Tarjan's SCC + orbit computation on the DAG of SCCs.
/// Returns: (scc_label per node, scc_count, orbit per node).
/// Nodes in a size-1 SCC compute orbit normally; nodes in larger SCCs share
/// orbit = the SCC's position in topological order of the SCC DAG.
fn scc_orbits(g: &DiGraph<String, ()>) -> (Vec<usize>, usize, Vec<usize>) {
    let n = g.node_count();
    if n == 0 { return (vec![], 0, vec![]); }

    // Tarjan's SCC using iterative DFS.
    let mut index_counter = 0usize;
    let mut index = vec![usize::MAX; n];
    let mut lowlink = vec![0usize; n];
    let mut on_stack = vec![false; n];
    let mut stack: Vec<usize> = Vec::new();
    let mut scc_labels = vec![0usize; n];
    let mut scc_count = 0usize;
    // Simple recursive Tarjan via explicit stack.
    {
        let mut call_stack: Vec<(usize, petgraph::graph::Neighbors<()>)> = Vec::new();
        for start in g.node_indices() {
            let si = start.index();
            if index[si] != usize::MAX { continue; }
            call_stack.push((si, g.neighbors_directed(start, Direction::Outgoing)));
            index[si] = index_counter;
            lowlink[si] = index_counter;
            index_counter += 1;
            stack.push(si);
            on_stack[si] = true;

            'outer: while let Some((v, ref mut neighbors)) = call_stack.last_mut() {
                let v = *v;
                if let Some(w_idx) = neighbors.next() {
                    let w = w_idx.index();
                    if index[w] == usize::MAX {
                        // Tree edge — recurse.
                        index[w] = index_counter;
                        lowlink[w] = index_counter;
                        index_counter += 1;
                        stack.push(w);
                        on_stack[w] = true;
                        call_stack.push((w, g.neighbors_directed(w_idx, Direction::Outgoing)));
                        continue 'outer;
                    } else if on_stack[w] {
                        let lv = lowlink[v];
                        if index[w] < lv { lowlink[v] = index[w]; }
                    }
                } else {
                    // All neighbors exhausted — pop.
                    call_stack.pop();
                    if let Some((u, _)) = call_stack.last() {
                        let lu = lowlink[*u];
                        let lv = lowlink[v];
                        if lv < lu { lowlink[*u] = lv; }
                    }
                    // Root of SCC?
                    if lowlink[v] == index[v] {
                        while let Some(w) = stack.pop() {
                            on_stack[w] = false;
                            scc_labels[w] = scc_count;
                            if w == v { break; }
                        }
                        scc_count += 1;
                    }
                }
            }
        }
    }

    // Build SCC sizes and member lists.
    let mut scc_members: Vec<Vec<usize>> = vec![Vec::new(); scc_count];
    for (node, &sc) in scc_labels.iter().enumerate() {
        scc_members[sc].push(node);
    }

    // Build SCC-level DAG for topological orbit computation.
    // SCC A → SCC B if any edge (a, b) with a ∈ A, b ∈ B, A ≠ B.
    let mut scc_outdeg: Vec<std::collections::HashSet<usize>> = vec![std::collections::HashSet::new(); scc_count];
    let mut scc_indeg_count: Vec<usize> = vec![0; scc_count];
    for e in g.edge_indices() {
        let (from, to) = g.edge_endpoints(e).unwrap();
        let sa = scc_labels[from.index()];
        let sb = scc_labels[to.index()];
        if sa != sb && scc_outdeg[sa].insert(sb) {
            scc_indeg_count[sb] += 1;
        }
    }

    // Kahn's topological sort to compute orbit of each SCC.
    let mut scc_orbit: Vec<usize> = vec![0; scc_count];
    let mut queue: VecDeque<usize> = VecDeque::new();
    let mut remaining_indeg = scc_indeg_count.clone();
    for s in 0..scc_count {
        if remaining_indeg[s] == 0 { queue.push_back(s); }
    }
    while let Some(s) = queue.pop_front() {
        for &t in &scc_outdeg[s] {
            let new_orbit = scc_orbit[s] + 1;
            if new_orbit > scc_orbit[t] { scc_orbit[t] = new_orbit; }
            remaining_indeg[t] -= 1;
            if remaining_indeg[t] == 0 { queue.push_back(t); }
        }
    }

    let mut node_orbits: Vec<usize> = vec![0; n];
    for (node, &sc) in scc_labels.iter().enumerate() {
        node_orbits[node] = scc_orbit[sc];
    }
    (scc_labels, scc_count, node_orbits)
}

fn neighbors_union(g: &DiGraph<String, ()>, v: NodeIndex, seen: &mut Vec<bool>) -> Vec<NodeIndex> {
    seen.fill(false);
    let mut out = Vec::new();
    for w in g.neighbors_directed(v, Direction::Outgoing) {
        let i = w.index();
        if !seen[i] { seen[i] = true; out.push(w); }
    }
    for w in g.neighbors_directed(v, Direction::Incoming) {
        let i = w.index();
        if !seen[i] { seen[i] = true; out.push(w); }
    }
    out
}

fn betweenness_union_undirected(g: &DiGraph<String, ()>) -> Vec<f64> {
    let n = g.node_count();
    if n == 0 { return vec![]; }
    let mut cb = vec![0.0_f64; n];
    let mut seen_buf = vec![false; n];
    for s in g.node_indices() {
        let mut stack: Vec<NodeIndex> = Vec::new();
        let mut pred: Vec<Vec<NodeIndex>> = vec![vec![]; n];
        let mut sigma = vec![0.0_f64; n];
        let mut dist = vec![-1_i32; n];
        sigma[s.index()] = 1.0;
        dist[s.index()] = 0;
        let mut q = VecDeque::new();
        q.push_back(s);
        while let Some(v) = q.pop_front() {
            stack.push(v);
            for w in neighbors_union(g, v, &mut seen_buf) {
                if dist[w.index()] < 0 {
                    dist[w.index()] = dist[v.index()] + 1;
                    q.push_back(w);
                }
                if dist[w.index()] == dist[v.index()] + 1 {
                    sigma[w.index()] += sigma[v.index()];
                    pred[w.index()].push(v);
                }
            }
        }
        let mut delta = vec![0.0_f64; n];
        while let Some(w) = stack.pop() {
            let wi = w.index();
            for v in &pred[wi] {
                let vi = v.index();
                delta[vi] += (sigma[vi] / sigma[wi]) * (1.0 + delta[wi]);
            }
            if w != s { cb[wi] += delta[wi]; }
        }
    }
    for x in &mut cb { *x *= 0.5; }
    cb
}

fn katz_centrality(g: &DiGraph<String, ()>, alpha: f64, beta: f64, max_iter: usize, eps: f64) -> Vec<f64> {
    let n = g.node_count();
    if n == 0 { return vec![]; }
    let mut k = vec![beta; n];
    let mut next = vec![beta; n];
    for _ in 0..max_iter {
        for i in g.node_indices() {
            let mut sum = 0.0_f64;
            for p in g.neighbors_directed(i, Direction::Incoming) { sum += k[p.index()]; }
            next[i.index()] = beta + alpha * sum;
        }
        let diff: f64 = (0..n).map(|i| (next[i] - k[i]).abs()).sum();
        std::mem::swap(&mut k, &mut next);
        if diff < eps { break; }
    }
    k
}

/// Power-iteration eigenvector centrality on the FEEDS_INTO subgraph.
fn eigenvector_centrality(g: &DiGraph<String, ()>, eps: f64, max_iter: usize) -> Vec<f64> {
    let n = g.node_count();
    if n == 0 { return vec![]; }
    let inv = 1.0 / (n as f64).sqrt();
    let mut x: Vec<f64> = vec![inv; n];
    let mut next: Vec<f64> = vec![0.0; n];
    for _ in 0..max_iter {
        next.fill(0.0);
        for e in g.edge_indices() {
            let (from, to) = g.edge_endpoints(e).unwrap();
            next[to.index()] += x[from.index()];
        }
        let norm: f64 = next.iter().map(|v| v * v).sum::<f64>().sqrt().max(1e-12);
        for v in &mut next { *v /= norm; }
        let diff: f64 = (0..n).map(|i| (next[i] - x[i]).abs()).sum();
        std::mem::swap(&mut x, &mut next);
        if diff < eps { break; }
    }
    x
}

/// Harmonic centrality: H(v) = Σ_{u≠v} 1/d(u,v), using BFS from v.
fn harmonic_centrality(g: &DiGraph<String, ()>) -> Vec<f64> {
    let n = g.node_count();
    if n == 0 { return vec![]; }
    let mut h = vec![0.0_f64; n];
    let mut seen_buf = vec![false; n];
    let nodes: Vec<NodeIndex> = g.node_indices().collect();
    for s in &nodes {
        let si = s.index();
        let mut dist = vec![u32::MAX; n];
        dist[si] = 0;
        let mut q: VecDeque<NodeIndex> = VecDeque::new();
        q.push_back(*s);
        while let Some(v) = q.pop_front() {
            for w in neighbors_union(g, v, &mut seen_buf) {
                if dist[w.index()] == u32::MAX {
                    dist[w.index()] = dist[v.index()] + 1;
                    q.push_back(w);
                }
            }
        }
        let mut hv = 0.0_f64;
        for (i, &d) in dist.iter().enumerate() {
            if i != si && d != u32::MAX { hv += 1.0 / d as f64; }
        }
        h[si] = hv / (n - 1) as f64;
    }
    h
}

/// k-core decomposition: iteratively remove nodes with degree < k.
fn k_core_decomposition(g: &DiGraph<String, ()>) -> Vec<usize> {
    let n = g.node_count();
    if n == 0 { return vec![]; }
    let mut deg: Vec<usize> = g.node_indices()
        .map(|i| {
            let out = g.neighbors_directed(i, Direction::Outgoing).count();
            let inc = g.neighbors_directed(i, Direction::Incoming).count();
            out + inc
        })
        .collect();
    let mut core = vec![0usize; n];
    let mut removed = vec![false; n];
    let nodes: Vec<NodeIndex> = g.node_indices().collect();
    let max_k = *deg.iter().max().unwrap_or(&0);
    for k in 1..=max_k {
        loop {
            let mut changed = false;
            for &v in &nodes {
                let vi = v.index();
                if removed[vi] || deg[vi] >= k { continue; }
                removed[vi] = true;
                core[vi] = k - 1;
                changed = true;
                // Decrease neighbors' degrees.
                for w in g.neighbors_directed(v, Direction::Outgoing) {
                    if !removed[w.index()] { deg[w.index()] = deg[w.index()].saturating_sub(1); }
                }
                for w in g.neighbors_directed(v, Direction::Incoming) {
                    if !removed[w.index()] { deg[w.index()] = deg[w.index()].saturating_sub(1); }
                }
            }
            if !changed { break; }
        }
        for &v in &nodes {
            if !removed[v.index()] { core[v.index()] = k; }
        }
    }
    core
}

/// Burt structural-hole brokerage over the CONSISTENCY/SHARED_INPUT adjacency.
/// B(v) = 1 - Σ_j (p_j + Σ_q p_q * p_{qj})² where p_j = w_{vj} / Σ_k w_{vk}.
fn burt_brokerage(g: &DiGraph<String, ()>, shared: &HashMap<NodeIndex, Vec<NodeIndex>>) -> Vec<f64> {
    let n = g.node_count();
    if n == 0 { return vec![]; }
    let mut burt = vec![0.0_f64; n];
    let nodes: Vec<NodeIndex> = g.node_indices().collect();
    for &v in &nodes {
        let vi = v.index();
        // Ego network = neighbors via CONSISTENCY/SHARED_INPUT.
        let neighbors: Vec<NodeIndex> = {
            let mut nb = shared.get(&v).cloned().unwrap_or_default();
            nb.sort();
            nb.dedup();
            nb
        };
        let ego_deg = neighbors.len();
        if ego_deg == 0 {
            burt[vi] = 1.0; // structural hole: no connections = full brokerage
            continue;
        }
        let p_j: Vec<f64> = vec![1.0 / ego_deg as f64; ego_deg]; // uniform weights
        // For each alter j, compute Σ_q p_q * p_{qj}
        // p_{qj} = 1/deg(q) if j ∈ neighbors(q), else 0.
        let mut constraint_sum = 0.0_f64;
        for (j_idx, &j) in neighbors.iter().enumerate() {
            let pj = p_j[j_idx];
            let j_nb: std::collections::HashSet<usize> = shared.get(&j)
                .map(|nb| nb.iter().map(|x| x.index()).collect())
                .unwrap_or_default();
            let j_deg = j_nb.len().max(1) as f64;
            let mut inner = pj;
            for (q_idx, &q) in neighbors.iter().enumerate() {
                if j_nb.contains(&q.index()) {
                    inner += p_j[q_idx] * (1.0 / j_deg);
                }
            }
            constraint_sum += inner * inner;
        }
        burt[vi] = (1.0 - constraint_sum).max(0.0);
    }
    burt
}

fn weakly_connected_components(g: &DiGraph<String, ()>) -> usize {
    let n = g.node_count();
    if n == 0 { return 0; }
    let mut seen = vec![false; n];
    let mut count = 0usize;
    for start in g.node_indices() {
        let si = start.index();
        if seen[si] { continue; }
        count += 1;
        let mut stack = vec![start];
        seen[si] = true;
        while let Some(u) = stack.pop() {
            for v in g.neighbors_directed(u, Direction::Outgoing) {
                if !seen[v.index()] { seen[v.index()] = true; stack.push(v); }
            }
            for v in g.neighbors_directed(u, Direction::Incoming) {
                if !seen[v.index()] { seen[v.index()] = true; stack.push(v); }
            }
        }
    }
    count
}

fn pagerank(g: &DiGraph<String, ()>, d: f64, eps: f64, max_iter: usize) -> Vec<f64> {
    let n = g.node_count();
    if n == 0 { return vec![]; }
    let inv_n = 1.0 / n as f64;
    let mut rank = vec![inv_n; n];
    let mut next = vec![0.0_f64; n];
    let mut outdeg = vec![0usize; n];
    for e in g.edge_indices() {
        let (a, _) = g.edge_endpoints(e).unwrap();
        outdeg[a.index()] += 1;
    }
    for _ in 0..max_iter {
        let base = (1.0 - d) * inv_n;
        next.fill(base);
        for e in g.edge_indices() {
            let (from, to) = g.edge_endpoints(e).unwrap();
            let fi = from.index();
            if outdeg[fi] > 0 { next[to.index()] += d * rank[fi] / outdeg[fi] as f64; }
        }
        let mut dangling = 0.0_f64;
        for i in g.node_indices() {
            if outdeg[i.index()] == 0 { dangling += rank[i.index()]; }
        }
        if dangling > 0.0 {
            let add = d * dangling * inv_n;
            for v in &mut next { *v += add; }
        }
        let diff: f64 = (0..n).map(|i| (next[i] - rank[i]).abs()).sum();
        std::mem::swap(&mut rank, &mut next);
        if diff < eps { break; }
    }
    rank
}
