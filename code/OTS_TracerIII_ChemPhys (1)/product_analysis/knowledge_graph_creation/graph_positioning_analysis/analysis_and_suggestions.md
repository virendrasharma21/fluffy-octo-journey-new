# Knowledge Graph Positioning Analysis

> **Date:** 2026-04-20
>
> **Method:** Source code inspection of `graph-viewer/src/main.ts`, `graph-viewer/src/dkg/render.ts`, `rust/src/bin/dkg_snapshot/layouts.rs`, `graph-viewer/src/filters.ts`, `graph-viewer/src/edgeTypes.ts`
>
> **Scope:** How node positions are determined, what they mean, and how to make them deterministic

---

## 1. How is each node's position chosen?

**No meaningful initial placement.** D3-force places nodes in a phyllotaxis spiral (golden-angle pattern) when no `x`/`y` is set — which is always the case in the Legacy viewer. Then the simulation runs iteratively with competing forces until equilibrium:

| Force | Legacy Viewer (`main.ts:1793-1810`) | DKG Viewer (`render.ts:416-432`) |
|-------|-------------------------------------|----------------------------------|
| Link (spring pull) | distance=18px, strength=0.14 | distance=60px, strength=0.3 |
| Charge (repulsion) | -42 | -120 |
| Center (gravity) | viewport center | container center |
| Collision (overlap prevention) | 6-10px by node kind | radius + 2px (PageRank-scaled) |
| Alpha (energy) | default 1.0, decay default | 0.7, decay 0.04 |

Nodes settle into equilibrium positions after ~300 simulation ticks. The final layout is purely a product of edge connectivity — **not** domain, importance, or any semantic attribute.

**Source code references:**
- Legacy simulation setup: `main.ts:1793-1810`
- DKG force setup: `dkg/render.ts:416-432`
- SimNode creation (no x/y): `main.ts:198` (buildGraphMulti), `main.ts:319` (buildGraphVariableMode)
- D3-force phyllotaxis init: internal to d3-force library (golden-angle spiral, radius=10)

---

## 2. Does position have meaning?

**Only emergent meaning, not intentional.**

Connected nodes are pulled closer by link springs. Unconnected nodes drift apart from charge repulsion. So:
- **Nearby nodes** = share edges (data-flow or parameter overlap)
- **Distant nodes** = no direct connection

There is **no** explicit force for:
- Domain grouping
- Importance / PageRank
- Node type clustering
- Temporal ordering
- Any semantic attribute

The layout is a pure physics simulation. Any visible patterns (e.g., "lending equations cluster together") are emergent from topology, not coded intent.

---

## 3. Does distance between nodes have meaning?

**Distance reflects connectivity density, not edge weight or semantic similarity.**

All edge types use the **same** spring distance (18px in Legacy, 60px in DKG). There is no differentiation between a FEEDS_INTO edge and a SHARED_INPUT edge in terms of force strength.

However, nodes connected by **multiple** edges (e.g., both FEEDS_INTO and SHARED_INPUT) end up closer because each edge adds a separate spring pull. So:

| Scenario | Relative Distance |
|----------|-------------------|
| Two equations with 1 shared edge | Normal (~18px spring equilibrium) |
| Two equations with 3 shared edges | Closer (3x spring pull vs same repulsion) |
| Two equations with no edges | Far apart (only repulsion) |
| Equation and its parameter node | Close (USES_PARAMETER spring) |

**In the Rust ForceAtlas2 (`layouts.rs`):** All edges use the same attraction constant (0.02). No edge-type weighting.

---

## 4. Are dense areas meaningful?

**Yes — density = high internal connectivity.**

Dense clusters form when a group of equations share many edges among themselves. The combined spring forces overwhelm the repulsion. This correlates with:

| Density Cause | What It Means |
|--------------|---------------|
| Many FEEDS_INTO edges within a group | Tightly coupled computation chain (output of one feeds into the next) |
| Many SHARED_INPUT edges | Equations consuming the same variables (parametric overlap) |
| Many USES_PARAMETER edges to common params | Shared variable vocabulary |
| Many constraint graph satellites | Equations with rich enrichment (edge cases, thresholds, overlays) |

Dense areas often correspond to:
- A single financial procedure broken into many steps (e.g., Altman Z-score with 5 components)
- A group of equations that share a common input variable (e.g., `revenue` used by 15+ equations)
- A domain with high internal connectivity (e.g., derivatives pricing chain)

---

## 5. Is domain reflected in positioning?

**There are NO domain-based forces.** No `forceX`/`forceY` by domain, no radial grouping, no centroid attraction per domain.

Domain clustering is **purely emergent** from edge connectivity:
- Equations in the same domain (e.g., "derivatives") tend to FEEDS_INTO each other
- They share parameter nodes (USES_PARAMETER to common variables like `sigma`, `strike_price`)
- SHARED_INPUT edges connect equations within the same domain

Since within-domain edges create springs, equations from the same domain naturally cluster. But this is an **uncontrolled side effect**, not a design choice. Cross-domain equations (e.g., a credit risk equation that uses a derivatives pricing output) will bridge clusters and may end up between domains.

**In the Rust Sugiyama layout:** Position is determined by the FEEDS_INTO DAG topology (longest-path layer assignment). Domain plays no role; only data-flow depth matters. Equations at the same "depth" in the dependency DAG appear on the same horizontal layer.

---

## 6. How are edges defined in the graph?

### Edge sources

| Edge Type | Source File | Origin | Meaning |
|-----------|------------|--------|---------|
| FEEDS_INTO | `finance_graph_ir.json` | `y_as_x` field in .py docstrings | Equation A's output is Equation B's input |
| SHARED_INPUT | `finance_graph_ir.json` | Shared `param_key` across equations | Two equations consume the same named variable |
| USES_PARAMETER | `finance_graph_ir.json` | All params per equation | Equation → its parameter binding nodes |
| DEPENDENCY | `constraint_graph_ir.json` | Function calls detected in body | Equation calls another equation's function |
| CONSISTENCY | `constraint_graph_ir.json` | Enrichment: mathematical/joint_parameter constraints | Two equations must agree on shared values |
| CONFLICTS | `constraint_graph_ir.json` | Enrichment: regime constraints | Two equations assume incompatible regimes |
| TEMPORAL_BEFORE | `constraint_graph_ir.json` | Enrichment: precondition constraints | One equation must be computed before another |
| REQUIRES | `constraint_graph_ir.json` | Enrichment: valid_range on params | Equation requires a threshold condition |
| ENABLES | `constraint_graph_ir.json` | Enrichment: convention/instrument_scope | Convention enables an equation's applicability |
| BLOCK_IMPLEMENTS | `constraint_graph_ir.json` | Enrichment: common_errors | Links COMMON_ERROR_AVOIDANCE to equation |
| EQUATION_CONTAINS | `constraint_graph_ir.json` | Builder Pass 3 | PROCEDURE_STEP contains satellite nodes |

### Sampling caps (from `edgeTypes.ts:38-48`)

Large edge sets are reservoir-sampled to keep the layout responsive:

| Edge Type | Max Displayed |
|-----------|--------------|
| FEEDS_INTO | 4000 |
| SHARED_INPUT | 1200 |
| USES_PARAMETER | 2500 |
| CONSISTENCY | 2000 |
| EQUATION_CONTAINS | 800 |
| REQUIRES | 800 |
| ENABLES | 600 |
| All others | 4000 |

When multiple edge types are overlaid, caps are further reduced by `cappedMaxForType()` in `filters.ts:91-100`: `cap = max(50, floor(base * max(1, floor(12/typeCount)) / 4))`.

### The reservoir sampling problem

`reservoirSample()` at `main.ts:380-391` uses **`Math.random()`** with no seed. This means a **different subset of edges** is displayed on every page load, directly causing layout non-determinism.

---

## 7. Optimization suggestions

### Layout quality improvements

| Suggestion | What it addresses | Effort | Impact |
|-----------|-------------------|--------|--------|
| **Add domain-based radial force** | No domain visibility. Add `d3.forceRadial()` per domain — each domain gets a target angle on a circle. Makes domain structure instantly visible. | Low (20 lines) | High |
| **Weight link distance by edge type** | All edges treated equally. Set FEEDS_INTO=10px (tighter chains), SHARED_INPUT=18px (moderate), USES_PARAMETER=30px (looser). Data-flow chains become visually distinct from parametric overlap. | Low (10 lines) | Medium |
| **Use PageRank for node mass** | All nodes have equal inertia. High-PageRank nodes should resist movement more (higher mass), becoming stable anchors. Peripheral nodes orbit around them. | Low (5 lines) | Medium |
| **Semantic zoom / LOD** | 3000+ nodes at once. At zoom-out: hide parameter nodes + constraint satellites, show only 813 equations + FEEDS_INTO. At zoom-in: reveal full detail. | Medium | High |
| **Remove USES_PARAMETER from default** | 2500 param edges dominate the layout. Default to FEEDS_INTO + SHARED_INPUT only; show params on hover/demand. | Trivial (config change) | High |

### Visual clarity improvements

| Suggestion | What it addresses | Effort | Impact |
|-----------|-------------------|--------|--------|
| **Edge bundling** | 1200+ SHARED_INPUT edges create visual noise. Use hierarchical edge bundling (curveBundle) to consolidate parallel edges into trunk paths. | Medium | High |
| **Community detection coloring** | Node colors encode kind (equation=blue, param=gold) but not community structure. Run Louvain/Leiden in Rust, assign community IDs, color by community. Makes clusters explicit. | Medium | High |
| **D_C score → node radius** | Fixed radii. Scale equation radius by difficulty contribution score. Important/complex equations are visually larger. Already have the data in `finance_graph_analyzed.json`. | Low (5 lines) | Medium |
| **Domain labels** | No textual indicators of where domains are. Add floating text labels at domain cluster centroids (computed from node positions post-simulation). | Low | Medium |

### Performance improvements

| Suggestion | What it addresses | Effort | Impact |
|-----------|-------------------|--------|--------|
| **Pre-compute layout in Rust** | d3-force runs ~300 ticks in the browser. Rust ForceAtlas2 (already exists, 500 iterations) produces better layouts and is instant to render. Ship positions in the JSON. | Medium (1-2h) | High |
| **WebGL rendering** | SVG with 3000+ nodes + 4000+ edges is slow. Switch to canvas/WebGL (e.g., @pixi/graphics or raw WebGL) for nodes; keep SVG for UI overlays only. | High | High (for large graphs) |
| **Quadtree-accelerated forces** | d3-force already uses Barnes-Hut approximation, but with 3000 nodes the simulation takes 2-3 seconds. Reducing node count via LOD is more effective. | N/A (already done by d3) | — |

---

## 8. How to make positioning deterministic

### Root cause of non-determinism

**`reservoirSample()`** in `main.ts:380-391` uses `Math.random()` without a seed. Different sampled edges → different link set → different simulation equilibrium → different visual layout on every page load.

Secondary contributor: d3-force's phyllotaxis initialization depends on array insertion order, which can vary if the JSON parse order is unstable (rare but possible).

### Fix A: Seeded PRNG (minimal change, 5 minutes)

Replace `Math.random()` in `reservoirSample` with a seeded pseudo-random number generator:

```typescript
// Add at top of main.ts:
function mulberry32(seed: number) {
  return function() {
    seed |= 0; seed = seed + 0x6D2B79F5 | 0;
    let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  }
}
const rng = mulberry32(42); // fixed seed

// In reservoirSample, replace Math.random() with rng():
function reservoirSample<T>(arr: T[], k: number): T[] {
  if (arr.length <= k) return arr;
  const out = arr.slice(0, k);
  for (let i = k; i < arr.length; i++) {
    const j = Math.floor(rng() * (i + 1));  // seeded
    if (j < k) out[j] = arr[i];
  }
  return out;
}
```

**Result:** Same edges sampled every time → same d3-force input → same layout. Run-to-run identical.

### Fix B: Use Rust ForceAtlas2 as default layout (best quality, 1-2 hours)

The Rust `compute_force_atlas2()` in `layouts.rs` is **already fully deterministic**:
- Initial positions: circle with `theta = 2*PI * i / n`, sorted by node ID (lines 60-64)
- Zero randomness: no `rand` crate, no system entropy
- Fixed iterations: 500 (line 19)
- Same input → same output, byte-for-byte

To wire it into the Legacy viewer:

1. In `rust/src/bin/finance_graph_analyze.rs`, after computing centrality, also run ForceAtlas2 on the equation graph and write positions into `finance_graph_analyzed.json`:
   ```json
   "positions": { "gross_profit": {"x": 142.3, "y": -89.7}, ... }
   ```

2. In `main.ts`, after loading `analyzed.json`, apply pre-computed positions:
   ```typescript
   if (analyzed?.positions) {
     simNodes.forEach(n => {
       const p = analyzed.positions[n.funcName];
       if (p) { n.x = p.x; n.y = p.y; n.fx = p.x; n.fy = p.y; }
     });
   }
   ```

3. Skip d3-force simulation entirely when pre-computed positions are available (or run it briefly with very low alpha to fine-tune constraint node placement).

**Result:** Pixel-identical layout every run. No simulation needed. Instant render. Better cluster separation than d3-force (ForceAtlas2 produces tighter clusters with clearer gaps).

### Fix C: Persist final positions to localStorage (pragmatic, 10 minutes)

After d3-force stabilizes, save positions. On next load, restore them:

```typescript
const POSITIONS_KEY = "tracer_graph_positions_v1";

// Save after simulation ends:
simulation.on("end", () => {
  const pos = Object.fromEntries(
    simNodes.map(n => [n.id, { x: n.x, y: n.y }])
  );
  localStorage.setItem(POSITIONS_KEY, JSON.stringify(pos));
});

// Restore on load (before simulation start):
const saved = JSON.parse(localStorage.getItem(POSITIONS_KEY) || "{}");
simNodes.forEach(n => {
  const p = saved[n.id];
  if (p) { n.x = p.x; n.y = p.y; }
});
```

**Result:** First run is random; all subsequent runs reproduce the last layout. User can "Relayout" to get a fresh simulation.

### Recommendation

**Implement Fix A + Fix B together:**
- Fix A (5 min): eliminates the randomness source immediately
- Fix B (1-2 hrs): gives the best deterministic layout with proper cluster separation

The Rust ForceAtlas2 already exists and is proven — it just needs to be wired into the Legacy viewer's data pipeline. This gives you:
- Run-to-run identical layouts
- Better visual quality than d3-force (tighter clusters, clearer inter-cluster gaps)
- Instant render (no 300-tick simulation delay)
- Layout is part of the deterministic pipeline (computed alongside centrality metrics in Phase H)

---

## Summary Table

| Question | Answer |
|----------|--------|
| 1. How is position chosen? | D3-force physics simulation: link springs + charge repulsion + center gravity. No semantic input. |
| 2. Does position have meaning? | Emergent only: connected nodes cluster together. No intentional domain/importance encoding. |
| 3. Does distance have meaning? | More shared edges = closer. No per-edge-type distance weighting. |
| 4. Are dense areas meaningful? | Yes: high internal connectivity (many edges within the group). |
| 5. Is domain reflected? | Not intentionally. Clustering is emergent from same-domain edges. |
| 6. How are edges defined? | FEEDS_INTO from y_as_x, SHARED_INPUT from param overlap, constraint edges from enrichment. |
| 7. Optimization suggestions? | Domain radial force, edge-type distance weighting, PageRank mass, LOD, edge bundling, Rust layout. |
| 8. How to make it deterministic? | Fix A: seed the PRNG (5 min). Fix B: use Rust ForceAtlas2 pre-computed positions (1-2 hrs, best). |