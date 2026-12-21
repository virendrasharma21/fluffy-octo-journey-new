# Design: Python / Go linking bus (barebones graph links, limited LLM)

This document specifies a **cross-language bus** between **Go** (orchestration, IR/slice ownership.validation, merge) and **Python** (structured LLM calls) to produce **sparse**, **auditable** linking artifacts: proposed edges, abstract variables, calculation skeletons, limitations, and bullet-friendly summaries—without running the full `enrich` / `ingest` LLM load.

**Status:** design / implementation target. Today, deterministic edges live in `finance_graph_ir.json` (`FEEDS_INTO` from `y_as_x`, `SHARED_INPUT`, `USES_PARAMETER` in `go/tracer_kb/internal/financegraph`), and **`constraint_graph` is LLM-free** (`go/tracer_kb/internal/constraint`). The bus **does not replace** those paths; it **proposes overlays** under strict budgets and provenance.

---

## 1. Problem

- Full variable enrichment (`cmd/enrich`) and ingestion semantic passes (`cmd/ingest`) assume **many** model calls.
- Authors still need **readable, minimal** artifacts that explain *how* equations tie together, *what* must be known, and *what* is fragile—suitable for **bullet lists** and pedagogy—not only dense JSON.
- Any LLM output must stay **bounded**, **typed**, and **mergeable** with corpus-derived truth (RLVR-style: machine-checkable where possible).

---

## 2. Goals

| Goal | Mechanism |
|------|-----------|
| **Limited LLM** | Hard caps: max calls per job, max output tokens, optional cache key = hash(job + prompt template version). |
| **Barebones links** | Only allowlisted edge kinds + IR-stable node IDs; optional `provisional` refs flagged explicitly. |
| **Variables / steps / limits** | Single schema: abstract variables (not necessarily executable), ordered skeleton steps, limitation objects with kind + scope. |
| **Bullets** | Schema fields `summary_bullets[]`, `rationale_bullets[]`; renderer enforces max count and length. |
| **Narrative cross-tree lines** | Proposed **pedagogical / thematic** connectors between **unrelated trees** (different weakly connected components in the slice) when they remain in the **same subject matter**; not structural IR edges until explicitly promoted. |
| **Python / Go split** | Go: slice, pack job, validate, merge, persist. Python: one HTTP handler or CLI worker: LLM → JSON matching schema. |

**Non-goals (v1):** replacing `constraint.Build`; executing procedures; proving formulas; Neo4j writes from the bus (file-out only until promoted). **Narrative bridges** do not become `FEEDS_INTO` / constraint obligations without a separate promotion step.

---

## 3. High-level architecture

```text
finance_graph_ir.json  ──►  Go: slice + LinkingJob  ──HTTP/JSON──►  Python: /v1/linking/complete
        ▲                              │                                      │
        │                              ▼                                      │
        └── merge (corpus wins) ◄── BarebonesLinkBundle ◄─────────────────────┘
                    │
                    ├── barebones_linking.json (versioned)
                    ├── human_summary.md (optional, deterministic render)
                    ├── narrative_bridges[] (cross-component, same subject matter — dashed “story” lines in viz)
                    └── (phase 2) overlay feed for constraint / enrich translators
```

**Transport (recommended v1):** HTTP + JSON on localhost, same pattern as `python/tracer_kb/sympy_service` and Go `rendering.SympyClient`. **Alternative:** stdin/stdout one JSON object per invocation for CI (`python -m tracer_kb.linking_worker < job.json > result.json`).

---

## 4. Contracts

### 4.1 `LinkingJob` (Go → Python)

| Field | Purpose |
|-------|---------|
| `schema_version` | Bus protocol version string. |
| `slice_id` | Stable id (e.g. hash of sorted equation ids + IR path). |
| `ir_schema_version` | From IR document. |
| `equation_ids` | Subset to explain (already bounded by slice). |
| `context_pack` | Compact per-equation payload: `func_name`, `domain`, `formula` (short), `y_as_x`, `computation_steps` (from IR), existing **corpus** edges touching this id. |
| `candidate_pairs` | Optional Go-precomputed pairs (e.g. same layer, 1-hop neighbors) to **force** the model to consider only those links—reduces hallucinated edges. |
| `budget` | `{ "max_llm_calls": 1, "max_completion_tokens": 2048, "model_tier": "small" \| "frontier" }`. |
| `allow_edge_types` | Subset of IR edge type strings (e.g. `FEEDS_INTO`, `SHARED_INPUT`, `USES_PARAMETER`). |
| `narrative_bridge_mode` | `"off"` \| `"on"` \| `"pairs_only"`. When on, job may include cross-tree narrative output (separate from structural edges). |
| `subject_matter` | Anchor for narrative work: e.g. `{ "domain": "...", "sub_domain": "..." }` or free-text `topic_label` when slice is multi-domain (then bridges must declare which anchor they use). |
| `cross_tree_candidates` | Go-supplied list of **unordered pairs** `{ "a_id", "b_id" }` where `a` and `b` lie in **different** weakly connected components of the slice subgraph (using only corpus `FEEDS_INTO` / configured undirected types), and both fall under the same `subject_matter` / layer. Caps `max_pairs` to bound LLM attention. |
| `output_locale` | e.g. `en`; prompts ask for short bullets. |

Go builds `context_pack` so Python does **not** re-read the full IR file—deterministic packing, reproducible hashes.

**Cross-tree candidate generation (Go):** On `equation_ids`, build adjacency from IR edges (e.g. treat `FEEDS_INTO` as undirected for **component** detection only). Compute WCCs. Within each subject-matter bucket, enumerate pairs `(a,b)` across distinct components up to `max_pairs` (deterministic ordering by id). Optional later: add pairs from embedding similarity in the same bucket—still emitted as `cross_tree_candidates` for the LLM to **accept, refine, or reject** with rationale bullets.

### 4.2 `BarebonesLinkBundle` (Python → Go)

Top-level object written to disk after validation/merge.

| Section | Content |
|---------|---------|
| `meta` | `job_id`, `slice_id`, `llm_model`, `prompt_template_version`, `created_at`, `input_sha256`, `llm_call_count`. |
| `per_equation[]` | Array keyed by `equation_id` (IR id). |
| `per_equation[].summary_bullets` | 3–7 strings; human headline. |
| `per_equation[].edges_proposed[]` | `{ "from_id", "to_id", "edge_type", "rationale_bullets"[], "confidence": 0..1, "provenance": "llm_suggest" }`. |
| `per_equation[].variables_abstract[]` | `{ "name", "role": "input"\|"intermediate"\|"output", "depends_on"[], "notes_bullets"[], "aligns_with_param"?: string }`. |
| `per_equation[].calculation_skeleton[]` | Ordered steps: `{ "step": n, "intent": string, "reads"[], "writes"[], "caveats_bullets"[] }`. |
| `per_equation[].limitations[]` | `{ "kind": "regime"\|"data"\|"model"\|"jurisdiction", "statement": string, "bullets"[]? }`. |
| `job_level_limitations[]` | Cross-equation assumptions for this slice. |
| `narrative_bridges[]` | **Optional.** Thematic / pedagogical links **between trees** (see §4.4). |
| `validation_warnings[]` | Filled by Go post-pass: dropped edges, id mismatch, clamped bullets. |

**Provenance rule:** anything inferred from corpus-only fields in `context_pack` should be copied with `provenance: "corpus"` in Go merge, not attributed to the LLM.

### 4.4 Narrative bridges (cross-tree, same subject matter)

These are **not** alternate names for `FEEDS_INTO`. They answer: “If a learner treats these two **disconnected** procedure clusters as separate trees, **why** might they still be worth connecting in one account of the topic?”

| Field | Purpose |
|-------|---------|
| `bridge_id` | Stable id (e.g. hash of sorted endpoints + slice_id + template version). |
| `from_id`, `to_id` | IR equation ids in **different** WCCs of the slice (validated in Go). |
| `subject_matter_ref` | Must align with job `subject_matter` / per-equation domain bucket. |
| `narrative_bullets` | 2–5 bullets: analogy, sequence in a lesson, shared economic quantity, contrasting use—**no claim of direct data dependency** unless corpus already has an edge. |
| `suggested_flow` | Optional ordered hint for pedagogy: `"first_then_second"` \| `"parallel_compare"` \| `"special_case_of"` \| `"boundary_links"` \| `other` + short label. |
| `confidence` | 0..1; narrative items default to **lower** ceiling than structural `edges_proposed`. |
| `hallucination_risk` | Optional model self-tag: `"low"` \| `"medium"` \| `"high"` when no corpus path exists. |

**Validation (Go):** Reject if `from_id`/`to_id` are in the **same** WCC (that case is ordinary structural linking). Reject if domains contradict `subject_matter_ref`. Never auto-merge narrative bridges into `finance_graph_ir.json`; export them for **viz** (dashed / other stroke) and **human_summary** under a “Cross-tree narrative” heading.

**Visualization:** Render as **distinguished curves** (dashed, neutral or topic color) with labels from first `narrative_bullets` line—distinct from solid FEEDS_INTO arcs.

### 4.3 Validation rules (Go)

1. **ID gate:** every `from_id` / `to_id` must exist in the IR **or** appear in `validation_warnings` as `provisional_skipped`.
2. **Edge gate:** `edge_type ∈ allow_edge_types` and must be compatible with IR vocabulary (`financegraph` / constraint edge families).
3. **Budget gate:** reject oversized arrays (max bullets, max edges per equation)—configurable constants.
4. **Merge gate:** if an edge already exists in IR with same triple `(from,to,type)`, do not duplicate; mark `already_in_corpus`.
5. **Confidence:** optional threshold below which edges move to `suggestions_low_confidence` annex instead of primary bundle.
6. **Narrative gate:** `narrative_bridges[]` bypass the structural **edge_type** allowlist; they use the dedicated schema in §4.4. Cap count per job (`max_narrative_bridges`). Drop any bridge whose endpoints share a corpus path in the **undirected** FEEDS_INTO closure (optional strict mode: “no narrative if any path exists”).

---

## 5. LLM minimization tactics

1. **One call per slice** when `budget.max_llm_calls == 1`: single JSON object covering all `equation_ids` in the job (with strict max token outline).
2. **Candidate pairs only:** Go narrows O(n²) to O(k) plausible links using existing `FEEDS_INTO` / layer metadata from IR.
3. **Prompt contract:** “No prose outside JSON; bullets are strings in arrays; if unknown, empty array”—use Pydantic + Instructor (already in `tracer_iii` stack).
4. **Cache:** optional DuckDB/SQLite table `(prompt_hash, result_json, expires_at)` keyed by `(slice_id, template_version, model)`.
5. **Tiered models:** skeleton + limitations with a small model; optional **second** job only if flag `deepen_high_value` and graph metrics pick ≤ K equation hubs.
6. **Narrative batching:** Prefer **one narrative section** in the same JSON response as the rest of the slice; `cross_tree_candidates` is small and fixed so the model only **selects and explains** a subset rather than searching the full graph.

---

## 6. Module layout (implementation targets)

| Repo area | Responsibility |
|-----------|----------------|
| `go/tracer_kb/internal/linkingbus/` | Job builder from `financegraph.Document` or IR JSON, HTTP client, validate/merge, write `barebones_linking.json`. |
| `go/tracer_kb/cmd/linking_bus/` | CLI: `-ir`, `-slice-json` or seed flags, `-out`, `-python-addr`. |
| `python/tracer_kb/linking/` | Pydantic models mirroring contracts, prompt strings versioned, `complete(job: LinkingJob) -> BarebonesLinkBundle`. |
| `python/tracer_kb/linking/server.py` | `POST /v1/linking/complete` (optional `GET /healthz`). |

Human-readable export: small Go or Python `render_markdown(bundle) -> []byte` with fixed section order—**no LLM**. Include a **“Cross-tree narrative”** section listing each `narrative_bridge` as bullets only.

**Diagram export:** extend architecture / IR viewers to read `narrative_bridges` and draw **dashed narrative lines** (see §4.4).

---

## 7. Relation to existing pipelines

| Artifact | Role |
|----------|------|
| `finance_graph_ir.json` | **Source of truth** for structure; bus **must not** mutate IR in v1. |
| `variable_enrichment*.json` | Rich LLM enrichment; bus output is **shallower** and **cheaper**; optional future “merge into enrich shape” adapter. |
| `constraint_graph_ir.json` | Deterministic from IR + enrich today; phase 2 could ingest **promoted** barebones edges only if stamped and reviewed. |

---

## 8. Success criteria (disappearance test)

A new engineer can:

1. Run one CLI to produce `barebones_linking.json` from a slice with a documented env var and token cap.
2. Open `human_summary.md` and see **only bullets** explaining links, variables, steps, and limitations.
3. Trace every proposed edge to `(slice_id, equation_id, llm_call_count)` and a tie-break with corpus edges.
4. See **narrative bridges** enumerated separately from structural proposals, each with `bridge_id` and cross-component check.

---

## 9. Open decisions

- **Auth:** reuse `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` from Python env only; Go passes no secrets if Python sidecar loads them.
- **Conflict policy:** when LLM proposes an edge contradicting a `CONFLICTS`-class rule (future), bus marks `needs_human` rather than auto-merging.
- **Ontology bridge:** optional field `ontology_hint` on limitations for later mapping to `docs/knowledge-agent` kinds—out of v1.
- **Narrative → RLVR:** whether a promoted narrative bridge ever becomes a `CONSISTENCY`-style obligation is a product call; v1 keeps it **out** of `constraint_graph` generation.

---

## 10. References

- IR shape: `go/tracer_kb/internal/enrich/types.go` (`IR`, `Equation`, `Edge`).
- Deterministic edges: `go/tracer_kb/internal/financegraph/document.go`.
- Constraint build: `go/tracer_kb/internal/constraint/builder.go`.
- SymPy HTTP precedent: `python/tracer_kb/sympy_service/server.go`, `go/tracer_kb/internal/rendering/sympy_client.go`.
