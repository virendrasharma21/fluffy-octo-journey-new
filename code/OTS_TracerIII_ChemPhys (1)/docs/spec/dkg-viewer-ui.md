# DKG Viewer UI Specification

## §0 Status

Draft v1. Referenced by [dkg-pipeline.md](dkg-pipeline.md). Binding on phase-2 Agent D (TypeScript).

## §1 Principles

- **Evidence cards, not fields.** The detail panel organizes information into semantic units with provenance, not a flat list of JSON keys.
- **Provenance everywhere.** Every piece of content shown in the viewer carries a visible provenance badge. Unsourced content is amber; verified content is green; inconsistent content is red.
- **Keyboard-first navigation.** Vim-style bindings for researchers exploring a 2000-node graph.
- **Live without losing state.** Data updates in place; filters, selection, scroll position, and open panels all survive a data swap.
- **Legacy untouched.** The existing finance graph view is a sibling, not a child, of the DKG view.

## §2 Layout

```
┌───────────────────────────────────────────────────────────────────┐
│ [View: Legacy | DKG]   [Layout: Force | Sugiyama | Tree]   [⚙]   │  Top bar
├──────────┬────────────────────────────────────────┬───────────────┤
│ Filters  │                                        │ Detail        │
│ panel    │                                        │ panel         │
│ (left,   │         Graph canvas                   │ (right,       │
│ collaps- │         (d3-force + zoom + pan)        │ collapsible)  │
│ ible)    │                                        │               │
│          │                                        │               │
│          │                                        │               │
├──────────┴────────────────────────────────────────┤               │
│ Status bar: rows | cost | pass | ws status | time  │               │
└────────────────────────────────────────────────────┴───────────────┘
```

**Top bar**: view mode toggle (Legacy/DKG), layout switcher, settings gear.

**Left filter panel**: 12 filter controls (see §5), collapsible.

**Graph canvas**: the d3-force simulation. Reuses existing pan/zoom/drag infrastructure from [graph-viewer/src/main.ts](../../graph-viewer/src/main.ts). Nodes color-coded by type (see §3).

**Right detail panel**: opens when a node is selected. Shows evidence cards (see §4). Closes with `Escape` or by clicking outside.

**Status bar**: total nodes shown / filtered, current enrichment spend, current pass (if running), WebSocket connection status, last snapshot time.

## §3 Node visual encoding

### Colors by node type

| Type | Color | Hex |
|---|---|---|
| `var` (variable) | fuchsia | `#d946ef` |
| `eq` (equation) | orange | `#f97316` |
| `mod` (model) | purple | `#a78bfa` |
| `modcluster` (cluster) | deep purple | `#6b21a8` |
| `dom` (domain) | emerald | `#10b981` |
| `conv` (convention) | cyan | `#22d3ee` |
| `docschema` (document schema) | teal | `#14b8a6` |
| `reg` (standard rule) | indigo | `#6366f1` |
| `regbody` (regulatory body) | rose | `#f43f5e` |
| `jur` (jurisdiction) | amber | `#fbbf24` |

### Shapes by variable type

- **Circle** — atomic variable
- **Square** — composite variable
- **Diamond** — intermediate variable

### Size by importance

Node radius scales with `analytics.pagerank` (log-scaled) clamped to `[3, 15]`.

### Provenance border

Outer border color reflects the node's overall provenance health:

- **Green border** — all narrative fields are `verified` or `rag_grounded`
- **Amber border** — at least one narrative field is `llm_inferred` or `unpopulated`
- **Red border** — at least one field is `inconsistent`
- **Gray border** — unknown (not yet enriched)

### Labels

- Always show `node_id` on hover
- Show `canonical_name` / `human_name` when zoom level > 1.5
- Show full label with sub-domain when zoom level > 3

## §4 Detail panel — evidence cards

When a node is selected, the right panel opens. Content is organized as evidence cards, each self-contained with a title, body, provenance badge, and an optional audit link.

### Card types and order

For **variable** nodes:

1. **Header card** — `canonical_name`, `symbol`, `variable_type`, `economic_type` / `source_type` chips, overall provenance badge
2. **Aliases card** — structured `aliases[]` entries with per-alias citation
3. **Definitions card** — every entry in `definitions[]` as a sub-card with its citation link; primary definition highlighted
4. **Precise description card** — `precise_description` with provenance
5. **Ranges card** — `valid_range`, `edge_range`, `invalid_conditions`, `boundary_behaviors` as a small table
6. **Confusion surface card** — `is_not[]` entries as contrast pairs; clickable `confusable_with[]` variable links
7. **Decomposition card** — `components` (clickable), `decomposition_depth`, `fully_expanded_atomics` (count + expand-to-list), `cycles` if any, `dimensional_chain` status badge
8. **Appearances card** — `appears_in[]` equations with role chips
9. **Common errors card** — bulleted list with severity markers
10. **Data sources card** — `data_sources[]` entries with provider names
11. **Classification card** — `value_distribution`, `typical_value`, `regime_dependence`, `observability_latency`, `measurement_convention`
12. **Analytics card** — `algorithm_scores` as a small table
13. **Category assignments card** — `category_assignments` with rationale per entry
14. **Provenance and lineage card** — `provenance` chain, `source_file`, enrichment history
15. **Audit card** — button "Show audit log for this node" opens audit panel (§6)

For **equation** nodes:

1. **Header card** — `human_name`, `func_name`, domain/sub-domain chips, difficulty tier, overall provenance badge
2. **Formula card** — LaTeX-rendered `formula` and `formal_definition`
3. **Definitions card** — grounded definitions with citations
4. **Description card** — `description`, `function_context`, `use_case`
5. **Inputs and output card** — `input_variables[]` as clickable chips with role and `param_name`; `output_variable` prominent
6. **Reasoning trace card** — numbered list of reasoning steps with step_type badges
7. **Implementations card** — collapsible code blocks for python/julia/r/rust/wolfram
8. **Canonical scenarios card** — `canonical_scenarios[]` as mini worked examples with inputs/outputs/citation
9. **Edge cases card** — `edge_cases[]` with machine-evaluable conditions
10. **Implicit constraints card** — `implicit_constraints[]` with visibility badges
11. **Overlays card** — `overlays[]` with judge rubrics
12. **Failure modes card** — `failure_modes[]` with alternative-model pointers
13. **Composability card** — `composability_with[]` semantic pointers
14. **Dimensional chain card** — the chain itself, status badge, inconsistency warnings if any
15. **Common errors card** — `common_errors[]` with textbook citations
16. **Exception cases card** — `exception_cases[]` prose
17. **Pedagogical prerequisites card** — clickable equation/concept links
18. **Analytics card** — pagerank, betweenness, orbit, scc_id, in/out degree
19. **Provenance chain card** — source_file → textbook → paper chain
20. **Audit card** — audit log button

For **model**, **modcluster**, **domain**, **convention**, **document schema**, **regulatory** nodes: analogous structure with the fields appropriate to each type.

### Provenance badges

Every card has a provenance badge in the top-right corner:

| Status | Badge |
|---|---|
| verified | green check + source |
| rag_grounded | blue book + chunk_id |
| llm_inferred | amber brain + model version |
| inconsistent | red warning triangle |
| unpopulated | gray dash |

Clicking a badge opens a small popover showing the full `FieldProvenance` object including the prompt hash, model version, RAG chunk IDs, and warnings.

## §5 Filter panel — 12 controls

From [dkg-pipeline.md §5](dkg-pipeline.md#5-enrichment-loop-contract) scope:

1. **Domain** — multi-select from the 32 DKG domains + the level-1/level-2 hierarchy from [dkg-domain-hierarchy.md](dkg-domain-hierarchy.md)
2. **Sub-domain** — multi-select populated from selected domains
3. **Difficulty tier** — 5 checkboxes (1-5)
4. **Node type** — checkboxes (var, eq, mod, modcluster, dom, conv, docschema, reg, regbody, jur)
5. **Variable type** — atomic / composite / intermediate (when node type includes var)
6. **Model membership** — multi-select populated from `model_memberships`
7. **Model cluster** — multi-select from `modcluster:*` nodes
8. **Top-N by metric** — dropdown (pagerank, katz, betweenness, eigenvector, harmonic, k_core, d_c_score, decomposition_depth, appears_in_count, confusable_count) + N input
9. **Confusable edges** — toggle on/off
10. **Decomposition edges** — toggle on/off (for variable→variable `DECOMPOSES_INTO`)
11. **FEEDS_INTO edges** — toggle on/off (for equation→equation)
12. **Provenance health filter** — show only `verified` / show only `inconsistent` / show `unpopulated` / show all

Filters are AND-composed. The filter state is serialized to URL hash and restored on reload.

## §6 Audit panel

Triggered by: clicking the "Show audit log for this node" button on the detail panel, or pressing `a` with a node selected.

Layout: overlay (modal or slide-from-right), full height, closable with `Escape`.

Content per audit entry:

```
┌──────────────────────────────────────────────────────┐
│ Pass 2  │  var:risk-free-rate  │  field: definitions │
│ 2026-04-10 08:42:17  │  cost: $0.0042  │  duration: 1.8s │
│ model: claude-opus-4-6  │  temperature: 0.0         │
│ status: ✓ write                                      │
├──────────────────────────────────────────────────────┤
│ RAG query: "risk-free rate definition"               │
│ ▶ Chunk 1 (score: 0.89) — Hull p.211                 │
│   "The risk-free rate is defined as..."              │
│ ▶ Chunk 2 (score: 0.84) — Fabozzi Ch. 4              │
│   "In the context of fixed income..."                │
├──────────────────────────────────────────────────────┤
│ Prompt: [hash: sha256:abc...]                        │
│ ▶ Expand to see full prompt                          │
├──────────────────────────────────────────────────────┤
│ Response: [hash: sha256:def...]                      │
│ ▶ Expand to see full response                        │
├──────────────────────────────────────────────────────┤
│ Validation: ✓ passed (3 checks)                      │
├──────────────────────────────────────────────────────┤
│ Old value: null                                      │
│ New value: { text: "...", citation: {...} }         │
└──────────────────────────────────────────────────────┘
```

Entries are grouped by `(node_id, field)`, newest first. Clicking an entry expands the prompt and response. Clicking a RAG chunk opens the RAG viewer for that chunk (reuses existing RAG infrastructure if present, otherwise shows inline).

## §7 Keyboard navigation

Vim-style. Active when the graph canvas has focus.

### Global

| Key | Action |
|---|---|
| `?` | Show keyboard help overlay |
| `Escape` | Close any open panel / deselect / exit mode |
| `/` | Open search input (node_id or name) |
| `Ctrl-K` | Command palette (jump to domain, jump to model, etc.) |

### Navigation

| Key | Action |
|---|---|
| `j` / `↓` | Next node in current sort order |
| `k` / `↑` | Previous node in current sort order |
| `h` / `←` | Pan left |
| `l` / `→` | Pan right |
| `gg` | Jump to first node |
| `G` | Jump to last node |
| `+` / `=` | Zoom in |
| `-` | Zoom out |
| `0` | Fit graph to screen |

### Node actions

| Key | Action |
|---|---|
| `Enter` / `o` | Open detail panel for selected node |
| `a` | Open audit panel for selected node |
| `i` | Jump to next `is_not` entry in detail panel |
| `c` | Jump to `confusable_with` entry |
| `d` | Jump to decomposition entry |
| `f` | Jump to formula entry |
| `e` | Jump to equations that use this variable |
| `m` | Jump to model memberships |
| `x` | Collapse current panel |

### Filter shortcuts

| Key | Action |
|---|---|
| `F` | Focus filter panel |
| `1` - `5` | Toggle difficulty tier 1-5 |
| `V` | Toggle variable nodes |
| `E` | Toggle equation nodes |
| `M` | Toggle model nodes |

### Layout

| Key | Action |
|---|---|
| `L F` | Switch to ForceAtlas2 layout |
| `L S` | Switch to Sugiyama layout |
| `L T` | Switch to Tree layout |

## §8 Time-travel

Triggered by: dropdown in the settings menu, or `Ctrl-T`.

Shows a list of archived snapshots from `data/graph/snapshot_history/` served by the Go server at `GET /snapshot/history`. Each entry shows timestamp, source hash, and size.

Selecting a historical snapshot loads it into the viewer in read-only mode with a prominent "VIEWING HISTORY — 2026-04-10 08:42" banner. Exit read-only mode by selecting "current" or pressing `Escape`.

## §9 Staging / promoted toggle

When a `dkg_enriched.staging.json` exists, the viewer shows a prominent top banner:

```
┌───────────────────────────────────────────────────────────┐
│ ⚠ PREVIEWING STAGING  │ [Diff] [Promote] [Discard] [Main] │
└───────────────────────────────────────────────────────────┘
```

- **Diff** — side-by-side view of changes between staging and main
- **Promote** — POST to `/staging/promote` on the Go server, atomically replaces main
- **Discard** — POST to `/staging/discard`, deletes staging, returns to main
- **Main** — toggle between staging and main views without promoting or discarding

The diff view highlights:
- Green: fields added in staging
- Amber: fields modified
- Red: fields removed
- Gray: unchanged

## §10 Live reload behavior

On WebSocket `snapshot_updated` message:

1. Preserve current state: selected node, filter state, scroll position, open panels, graph transform.
2. Fetch new snapshot with ETag check.
3. If new snapshot is available, swap the data in place.
4. Re-run filters against new data.
5. Restore state: if selected node still exists, keep selection; otherwise clear. Keep filter state and panel state.
6. Show a brief toast notification: "Graph updated — 3 fields changed on `var:risk-free-rate`" (if enrichment log makes this discoverable) or just "Graph updated."

On disconnect from WebSocket, show a warning in the status bar and attempt reconnect with exponential backoff.

## §11 Performance targets

- Cold load (first fetch + parse + initial render): under 1 second for full DKG on localhost
- Layout switch: under 100 ms (layouts are precomputed)
- Filter apply: under 16 ms (one frame) for any filter combination
- Node selection: under 16 ms
- Data swap on live reload: under 50 ms, no layout reflow

## §12 Accessibility

- Keyboard navigation fully functional without a mouse
- Color is never the sole carrier of information (always paired with icon or label)
- Text size respects browser zoom
- Provenance badges include text labels, not just icons

## §13 Out of scope for v1

- Mobile / touch support (desktop only)
- Collaborative multi-user editing
- Diff view across three or more snapshots (current: 2-way diff only)
- Custom color schemes / dark mode toggle (single scheme, dark by default)
- Export to SVG / PNG
- Saved filter presets beyond URL hash
