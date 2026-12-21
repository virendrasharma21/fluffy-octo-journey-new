//! Layouts — precomputes three static 2D coordinate sets per snapshot.
//!
//! * `force_atlas2` — a light ForceAtlas2-style spring embedder over every
//!   node in the snapshot.
//! * `sugiyama` — a layered DAG layout over the equation→equation
//!   `FEEDS_INTO` DAG. Equations get non-trivial coordinates; other nodes are
//!   placed beside their connected equation (or at the origin fallback).
//! * `tree` — a rooted BFS tree over the decomposition DAG
//!   (`DECOMPOSES_INTO`), rooted at the composite variable with the highest
//!   out-degree.
//!
//! All three layouts return one coordinate per node in the snapshot so the
//! viewer can freely swap modes without falling back to "unknown position".

use std::collections::{BTreeMap, HashMap, HashSet, VecDeque};

use crate::schema::{Edge, EdgeType, NodeCoord, Snapshot};

const FA2_ITERATIONS: usize = 500;
const FA2_RADIUS: f32 = 400.0;
const FA2_REPULSION: f32 = 2000.0;
const FA2_ATTRACTION: f32 = 0.02;
const FA2_GRAVITY: f32 = 0.01;
const FA2_MAX_DISPLACEMENT: f32 = 10.0;

pub fn all_node_ids(snap: &Snapshot) -> Vec<String> {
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
    ids
}

pub fn compute_force_atlas2(snap: &Snapshot, ids: &[String]) -> Vec<NodeCoord> {
    let n = ids.len();
    if n == 0 {
        return vec![];
    }
    let index_by_id: HashMap<&str, usize> = ids
        .iter()
        .enumerate()
        .map(|(i, s)| (s.as_str(), i))
        .collect();

    // Deterministic initial positions on a circle.
    let mut pos: Vec<(f32, f32)> = (0..n)
        .map(|i| {
            let theta = 2.0 * std::f32::consts::PI * (i as f32) / (n as f32);
            (FA2_RADIUS * theta.cos(), FA2_RADIUS * theta.sin())
        })
        .collect();

    // Build an adjacency set for the attraction step.
    let mut adjacency: Vec<Vec<usize>> = vec![vec![]; n];
    for edge in &snap.edges {
        if let (Some(&a), Some(&b)) = (
            index_by_id.get(edge.from.as_str()),
            index_by_id.get(edge.to.as_str()),
        ) {
            if a != b {
                adjacency[a].push(b);
                adjacency[b].push(a);
            }
        }
    }

    for _iter in 0..FA2_ITERATIONS {
        let mut disp: Vec<(f32, f32)> = vec![(0.0, 0.0); n];

        // Repulsion — O(n^2). Acceptable for the snapshot sizes we target.
        for i in 0..n {
            for j in (i + 1)..n {
                let dx = pos[i].0 - pos[j].0;
                let dy = pos[i].1 - pos[j].1;
                let dist2 = (dx * dx + dy * dy).max(0.01);
                let force = FA2_REPULSION / dist2;
                let dist = dist2.sqrt();
                let fx = force * dx / dist;
                let fy = force * dy / dist;
                disp[i].0 += fx;
                disp[i].1 += fy;
                disp[j].0 -= fx;
                disp[j].1 -= fy;
            }
        }

        // Attraction along edges (treated as undirected).
        for i in 0..n {
            for &j in &adjacency[i] {
                if i < j {
                    let dx = pos[j].0 - pos[i].0;
                    let dy = pos[j].1 - pos[i].1;
                    let fx = FA2_ATTRACTION * dx;
                    let fy = FA2_ATTRACTION * dy;
                    disp[i].0 += fx;
                    disp[i].1 += fy;
                    disp[j].0 -= fx;
                    disp[j].1 -= fy;
                }
            }
        }

        // Gravity toward origin.
        for i in 0..n {
            disp[i].0 -= FA2_GRAVITY * pos[i].0;
            disp[i].1 -= FA2_GRAVITY * pos[i].1;
        }

        // Clamp + apply.
        for i in 0..n {
            let dx = disp[i].0.clamp(-FA2_MAX_DISPLACEMENT, FA2_MAX_DISPLACEMENT);
            let dy = disp[i].1.clamp(-FA2_MAX_DISPLACEMENT, FA2_MAX_DISPLACEMENT);
            pos[i].0 += dx;
            pos[i].1 += dy;
        }
    }

    // Normalise to [-500, 500].
    let (mut min_x, mut min_y) = (f32::INFINITY, f32::INFINITY);
    let (mut max_x, mut max_y) = (f32::NEG_INFINITY, f32::NEG_INFINITY);
    for &(x, y) in &pos {
        min_x = min_x.min(x);
        min_y = min_y.min(y);
        max_x = max_x.max(x);
        max_y = max_y.max(y);
    }
    let span_x = (max_x - min_x).max(1.0);
    let span_y = (max_y - min_y).max(1.0);

    ids.iter()
        .enumerate()
        .map(|(i, id)| {
            let nx = ((pos[i].0 - min_x) / span_x) * 1000.0 - 500.0;
            let ny = ((pos[i].1 - min_y) / span_y) * 1000.0 - 500.0;
            NodeCoord {
                node_id: id.clone(),
                x: nx,
                y: ny,
            }
        })
        .collect()
}

pub fn compute_sugiyama(snap: &Snapshot, ids: &[String]) -> Vec<NodeCoord> {
    // Build the FEEDS_INTO DAG over equations.
    let eq_ids: Vec<&str> = snap.equations.iter().map(|e| e.node_id.as_str()).collect();
    let eq_set: HashSet<&str> = eq_ids.iter().copied().collect();
    let mut preds: HashMap<&str, Vec<&str>> = HashMap::new();
    for eq in &eq_ids {
        preds.insert(eq, vec![]);
    }
    for edge in &snap.edges {
        if edge.edge_type == EdgeType::FeedsInto
            && eq_set.contains(edge.from.as_str())
            && eq_set.contains(edge.to.as_str())
        {
            preds.entry(edge.to.as_str()).or_default().push(edge.from.as_str());
        }
    }

    // Longest-path layering from sources.
    let mut layer: HashMap<&str, usize> = HashMap::new();
    // Iterate until stable — safe because acyclic assumption is best-effort.
    let mut changed = true;
    let mut guard = 0;
    while changed && guard < 64 {
        changed = false;
        guard += 1;
        for eq in &eq_ids {
            let my_layer = preds
                .get(eq)
                .map(|ps| {
                    ps.iter()
                        .map(|p| layer.get(p).copied().unwrap_or(0) + 1)
                        .max()
                        .unwrap_or(0)
                })
                .unwrap_or(0);
            let prev = layer.get(eq).copied().unwrap_or(usize::MAX);
            if prev != my_layer {
                layer.insert(eq, my_layer);
                changed = true;
            }
        }
    }

    // Group by layer.
    let mut by_layer: BTreeMap<usize, Vec<&str>> = BTreeMap::new();
    for eq in &eq_ids {
        by_layer
            .entry(layer.get(eq).copied().unwrap_or(0))
            .or_default()
            .push(eq);
    }

    let mut coords: HashMap<String, (f32, f32)> = HashMap::new();
    let max_layer = by_layer.keys().copied().max().unwrap_or(0);
    let layer_span = (max_layer + 1) as f32;
    for (lyr, nodes) in &by_layer {
        let y = -400.0 + (800.0 * (*lyr as f32) / layer_span.max(1.0));
        let count = nodes.len() as f32;
        for (i, eq) in nodes.iter().enumerate() {
            let x = if count == 1.0 {
                0.0
            } else {
                -400.0 + 800.0 * (i as f32) / (count - 1.0)
            };
            coords.insert((*eq).to_string(), (x, y));
        }
    }

    // Non-equation nodes: place beside their nearest equation if possible.
    // Build a mapping from variable → first equation it touches.
    let mut var_to_eq: HashMap<&str, &str> = HashMap::new();
    for edge in &snap.edges {
        match edge.edge_type {
            EdgeType::InputTo => {
                var_to_eq
                    .entry(edge.from.as_str())
                    .or_insert(edge.to.as_str());
            }
            EdgeType::OutputOf => {
                var_to_eq
                    .entry(edge.to.as_str())
                    .or_insert(edge.from.as_str());
            }
            _ => {}
        }
    }

    ids.iter()
        .map(|id| {
            if let Some(&(x, y)) = coords.get(id) {
                NodeCoord {
                    node_id: id.clone(),
                    x,
                    y,
                }
            } else if let Some(&eq) = var_to_eq.get(id.as_str()) {
                let (ex, ey) = coords.get(eq).copied().unwrap_or((0.0, 0.0));
                NodeCoord {
                    node_id: id.clone(),
                    x: ex + 60.0,
                    y: ey + 40.0,
                }
            } else {
                NodeCoord {
                    node_id: id.clone(),
                    x: 0.0,
                    y: 450.0,
                }
            }
        })
        .collect()
}

pub fn compute_tree(snap: &Snapshot, ids: &[String]) -> Vec<NodeCoord> {
    // Build the DECOMPOSES_INTO child map (parent -> children).
    let mut children: HashMap<&str, Vec<&str>> = HashMap::new();
    let mut all_parents_with_children: HashSet<&str> = HashSet::new();
    for edge in &snap.edges {
        if edge.edge_type == EdgeType::DecomposesInto {
            children
                .entry(edge.from.as_str())
                .or_default()
                .push(edge.to.as_str());
            all_parents_with_children.insert(edge.from.as_str());
        }
    }

    // Root = composite variable with the most outgoing decomposition edges.
    let root: Option<String> = children
        .iter()
        .max_by_key(|(_, v)| v.len())
        .map(|(k, _)| (*k).to_string())
        .or_else(|| ids.first().cloned());

    let mut coords: HashMap<String, (f32, f32)> = HashMap::new();
    if let Some(root) = root {
        let mut queue: VecDeque<(String, usize)> = VecDeque::new();
        let mut seen: HashSet<String> = HashSet::new();
        queue.push_back((root.clone(), 0));
        seen.insert(root);

        // First pass: compute depth per node.
        let mut depth_by_node: HashMap<String, usize> = HashMap::new();
        while let Some((node, d)) = queue.pop_front() {
            depth_by_node.insert(node.clone(), d);
            if let Some(kids) = children.get(node.as_str()) {
                for k in kids {
                    if seen.insert((*k).to_string()) {
                        queue.push_back(((*k).to_string(), d + 1));
                    }
                }
            }
        }

        // Group by depth and assign horizontal position evenly within each layer.
        let mut by_depth: BTreeMap<usize, Vec<String>> = BTreeMap::new();
        for (node, d) in &depth_by_node {
            by_depth.entry(*d).or_default().push(node.clone());
        }
        let max_depth = by_depth.keys().copied().max().unwrap_or(0);
        for (d, nodes) in &by_depth {
            let y = -400.0 + 800.0 * (*d as f32) / (max_depth as f32).max(1.0);
            let count = nodes.len() as f32;
            for (i, node) in nodes.iter().enumerate() {
                let x = if count == 1.0 {
                    0.0
                } else {
                    -400.0 + 800.0 * (i as f32) / (count - 1.0)
                };
                coords.insert(node.clone(), (x, y));
            }
        }
    }

    ids.iter()
        .map(|id| {
            let (x, y) = coords.get(id).copied().unwrap_or((0.0, 450.0));
            NodeCoord {
                node_id: id.clone(),
                x,
                y,
            }
        })
        .collect()
}

pub fn compute_all_layouts(snap: &Snapshot) -> (Vec<NodeCoord>, Vec<NodeCoord>, Vec<NodeCoord>) {
    let ids = all_node_ids(snap);
    let fa2 = compute_force_atlas2(snap, &ids);
    let sug = compute_sugiyama(snap, &ids);
    let tree = compute_tree(snap, &ids);
    (fa2, sug, tree)
}

// Silence unused-import warnings if an integrator refactors Edge out.
#[allow(dead_code)]
fn _edge_touch(_e: &Edge) {}
