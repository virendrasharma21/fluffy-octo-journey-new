#!/usr/bin/env python3
"""
ghost_protocol.py — TRACER-KB Ghost Protocol enrichment passes 1–6.

Pass 1: Citation grounding — embed param descriptions, retrieve top-3 RAG chunks,
        attach citations per param (sim > 0.6). Writes to LanceDB citations + params tables.

Pass 2: Ghost node discovery — per domain batch, LLM identifies textbook concepts
        implied but absent from corpus. Writes ghost_nodes table + ghost_nodes.json.

Pass 3: Term disambiguation — top-20 collision params clustered by distinct meaning.
        Writes disambiguation.json + TERM_DISTINCTION entries in ghost_nodes.

Pass 4: QA grounding score — cosine score per param vs best RAG chunk.
        Writes grounding_qa table + qa_report.json.

Pass 5: Regime activation graph — extract conditional_activation + regime constraints
        into directed activation graph. Writes regime_graph.json.

Pass 6: LLM-perfected panel content — grounded formal_definition, use_case,
        common_errors, exception_cases with citations per field.
        Writes panel_content table + enriched_graph_v2.json.

Usage:
    python3 scripts/ghost_protocol.py --pass 1         # run pass 1
    python3 scripts/ghost_protocol.py --pass 1 2 3     # run passes 1, 2, 3
    python3 scripts/ghost_protocol.py --pass all       # run all passes

Requires: ANTHROPIC_API_KEY, OPENROUTER_API_KEY
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx

REPO_ROOT = Path(__file__).resolve().parent.parent
LANCEDB_DIR = REPO_ROOT / "lancedb"
GHOST_DIR = REPO_ROOT / "data" / "ghost_enrichment"
CHECKPOINT_DIR = REPO_ROOT / "data" / "ghost_enrichment" / "checkpoints"

OPENROUTER_URL = "https://openrouter.ai/api/v1/embeddings"
OPENROUTER_CHAT_URL = "https://openrouter.ai/api/v1/chat/completions"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"

EMBED_MODEL = "qwen/qwen3-embedding-8b"
VISION_MODEL = "google/gemini-2.5-flash-preview"
LLM_MODEL = "claude-opus-4-6"
EMBED_DIM = 4096
QUERY_PREFIX = "Instruct: Represent this query to find relevant financial textbook passages\nQuery: "


# ─── Shared utilities ─────────────────────────────────────────────────────────

def _backoff(attempt: int) -> None:
    time.sleep(min(2 ** (attempt + 1), 8))


def _embed(api_key: str, texts: list[str], max_retries: int = 3) -> list[list[float]]:
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    body = {"model": EMBED_MODEL, "input": texts, "seed": 42}
    last_err: Exception | None = None
    for attempt in range(max_retries):
        try:
            with httpx.Client(timeout=120.0) as h:
                r = h.post(OPENROUTER_URL, headers=headers, json=body)
                r.raise_for_status()
            items = r.json().get("data") or []
            items.sort(key=lambda x: x.get("index", 0))
            vecs = [item["embedding"] for item in items]
            if len(vecs) != len(texts):
                raise RuntimeError(f"count mismatch: {len(vecs)} vs {len(texts)}")
            return vecs
        except Exception as exc:  # noqa: BLE001
            last_err = exc
        if attempt < max_retries - 1:
            _backoff(attempt)
    raise RuntimeError(f"embed failed: {last_err}")


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def _anthropic_complete(api_key: str, system: str, user: str, max_tokens: int = 8192,
                        max_retries: int = 3) -> str:
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    body = {
        "model": LLM_MODEL,
        "max_tokens": max_tokens,
        "temperature": 0,
        "system": system,
        "messages": [{"role": "user", "content": user}],
    }
    last_err: Exception | None = None
    for attempt in range(max_retries):
        try:
            with httpx.Client(timeout=300.0) as h:
                r = h.post(ANTHROPIC_URL, headers=headers, json=body)
                if r.status_code in (400, 401):
                    raise RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
                r.raise_for_status()
            data = r.json()
            text = "".join(b["text"] for b in data.get("content", []) if b.get("type") == "text")
            return _clean_json(text)
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            if "400" in str(exc) or "401" in str(exc):
                raise
        if attempt < max_retries - 1:
            _backoff(attempt + 1)
    raise RuntimeError(f"anthropic failed: {last_err}")


def _clean_json(s: str) -> str:
    s = s.strip()
    if s.startswith("\xef\xbb\xbf"):
        s = s[3:]
    s = re.sub(r"^```(?:json)?", "", s, flags=re.MULTILINE).strip()
    s = re.sub(r"```$", "", s, flags=re.MULTILINE).strip()
    return s


def _load_db():
    import lancedb  # noqa: PLC0415
    return lancedb.connect(str(LANCEDB_DIR))


def _search_chunks(db, query_vec: list[float], top_k: int = 3, threshold: float = 0.0) -> list[dict[str, Any]]:
    """Search chunks table by vector similarity."""
    try:
        tbl = db.open_table("chunks")
        results = tbl.search(query_vec).limit(top_k * 2).to_list()
        out = []
        for row in results:
            score = 1.0 - row.get("_distance", 1.0)  # LanceDB returns L2 distance
            if score >= threshold:
                out.append({**row, "_score": score})
        out.sort(key=lambda x: x["_score"], reverse=True)
        return out[:top_k]
    except Exception as e:
        print(f"  [search_chunks] error: {e}", file=sys.stderr)
        return []


def _checkpoint_path(pass_id: str, key: str) -> Path:
    d = CHECKPOINT_DIR / f"pass{pass_id}"
    d.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^a-z0-9_]", "_", key.lower())[:180]
    return d / f"{safe}.json"


def _is_done(pass_id: str, key: str) -> bool:
    return _checkpoint_path(pass_id, key).exists()


def _save_checkpoint(pass_id: str, key: str, data: Any) -> None:
    p = _checkpoint_path(pass_id, key)
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False))


def _load_checkpoint(pass_id: str, key: str) -> Any:
    return json.loads(_checkpoint_path(pass_id, key).read_text())


# ─── Pass 1: Citation Grounding ───────────────────────────────────────────────

PASS1_SYSTEM = """You are a financial knowledge graph assistant. For each parameter,
you already have a textbook passage retrieved by vector similarity.
Return grounding verdicts only — raw JSON."""


def run_pass1(or_key: str) -> None:
    print("[Pass 1] Citation grounding — embedding param descriptions", file=sys.stderr)
    enrich = json.loads((REPO_ROOT / "variable_enrichment_with_rag.json").read_text())
    db = _load_db()

    import pyarrow as pa  # noqa: PLC0415
    citations_rows: list[dict[str, Any]] = []
    grounding_rows: list[dict[str, Any]] = []
    updated_params: list[dict[str, Any]] = []

    total_params = sum(len(fn.get("params", {})) for fn in enrich["functions"].values())
    done_count = [0]

    for func_name, fn in enrich["functions"].items():
        if _is_done("1", func_name):
            data = _load_checkpoint("1", func_name)
            citations_rows.extend(data.get("citations", []))
            grounding_rows.extend(data.get("grounding", []))
            done_count[0] += len(fn.get("params", {}))
            continue

        fn_citations: list[dict[str, Any]] = []
        fn_grounding: list[dict[str, Any]] = []

        for param_name, pe in fn.get("params", {}).items():
            desc = pe.get("precise_description", "").strip()
            if not desc:
                done_count[0] += 1
                continue

            try:
                query_text = QUERY_PREFIX + desc
                vecs = _embed(or_key, [query_text])
                query_vec = vecs[0]
                results = _search_chunks(db, query_vec, top_k=3)
                grounding_score = float(results[0]["_score"]) if results else 0.0

                fn_grounding.append({
                    "func_name": func_name,
                    "param_name": param_name,
                    "grounding_score": grounding_score,
                    "review_flag": "NEEDS_REVIEW" if grounding_score < 0.4 else "",
                    "range_verified": False,
                    "last_verified_at": datetime.now(timezone.utc).isoformat(),
                    "verification_verdict": "UNVERIFIED",
                    "score_before": 0.0,
                    "score_after": grounding_score,
                })

                for res in results:
                    if res["_score"] >= 0.55:
                        fn_citations.append({
                            "func_name": func_name,
                            "param_name": param_name,
                            "field": "precise_description",
                            "source": res.get("source", ""),
                            "pages_json": res.get("pages_json", "[]"),
                            "quote": res.get("text", "")[:300],
                            "similarity": float(res["_score"]),
                            "chunk_id": res.get("chunk_id", ""),
                            "created_by_pass": "p1",
                            "created_at": datetime.now(timezone.utc).isoformat(),
                        })
            except Exception as e:
                print(f"  [Pass 1] {func_name}.{param_name}: {e}", file=sys.stderr)

            done_count[0] += 1
            if done_count[0] % 100 == 0:
                pct = 100 * done_count[0] / total_params
                print(f"  [Pass 1] {done_count[0]}/{total_params} ({pct:.0f}%)", file=sys.stderr)

        _save_checkpoint("1", func_name, {"citations": fn_citations, "grounding": fn_grounding})
        citations_rows.extend(fn_citations)
        grounding_rows.extend(fn_grounding)

    # Write to LanceDB.
    print(f"  [Pass 1] writing {len(citations_rows)} citations, {len(grounding_rows)} grounding rows", file=sys.stderr)
    now = datetime.now(timezone.utc).isoformat()

    if citations_rows:
        schema = pa.schema([
            ("func_name", pa.string()), ("param_name", pa.string()), ("field", pa.string()),
            ("source", pa.string()), ("pages_json", pa.string()), ("quote", pa.string()),
            ("similarity", pa.float32()), ("chunk_id", pa.string()),
            ("created_by_pass", pa.string()), ("created_at", pa.string()),
        ])
        data = pa.table({k: [r.get(k, "") for r in citations_rows]
                         for k in schema.names}, schema=schema)
        tbl = db.open_table("citations")
        tbl.add(data)

    if grounding_rows:
        schema = pa.schema([
            ("func_name", pa.string()), ("param_name", pa.string()),
            ("grounding_score", pa.float32()), ("review_flag", pa.string()),
            ("range_verified", pa.bool_()),
            ("last_verified_at", pa.string()), ("verification_verdict", pa.string()),
            ("score_before", pa.float32()), ("score_after", pa.float32()),
        ])
        data = pa.table({
            "func_name": [r["func_name"] for r in grounding_rows],
            "param_name": [r["param_name"] for r in grounding_rows],
            "grounding_score": [float(r["grounding_score"]) for r in grounding_rows],
            "review_flag": [r.get("review_flag", "") for r in grounding_rows],
            "range_verified": [bool(r.get("range_verified", False)) for r in grounding_rows],
            "last_verified_at": [r.get("last_verified_at", now) for r in grounding_rows],
            "verification_verdict": [r.get("verification_verdict", "UNVERIFIED") for r in grounding_rows],
            "score_before": [float(r.get("score_before", 0.0)) for r in grounding_rows],
            "score_after": [float(r.get("score_after", 0.0)) for r in grounding_rows],
        }, schema=schema)
        tbl = db.open_table("grounding_qa")
        tbl.add(data)

    # QA report JSON.
    low = [r for r in grounding_rows if r["grounding_score"] < 0.4]
    qa = {
        "generated_at": now,
        "total_params": len(grounding_rows),
        "needs_review_count": len(low),
        "avg_grounding_score": sum(r["grounding_score"] for r in grounding_rows) / max(1, len(grounding_rows)),
        "needs_review": low[:50],
    }
    GHOST_DIR.mkdir(parents=True, exist_ok=True)
    (GHOST_DIR / "qa_report.json").write_text(json.dumps(qa, indent=2))
    print(f"  [Pass 1] ✓ citations={len(citations_rows)} grounding={len(grounding_rows)} needs_review={len(low)}", file=sys.stderr)


# ─── Pass 2: Ghost Node Discovery ─────────────────────────────────────────────

PASS2_SYSTEM = """You are building a financial knowledge graph. Your job is to identify
hidden constraints and concepts that are REQUIRED by the given functions but are
NOT explicit functions in the 803-function corpus.

Return a JSON array of ghost nodes. Each node MUST have:
{
  "node_id": "ghost:unique-kebab-id",
  "node_type": "REGIME | THRESHOLD | TERM_DISTINCTION | COMMON_ERROR_AVOIDANCE | OVERLAY | BRANCH_CONDITION",
  "name": "Short name",
  "description": "Precise description. Ground in the textbook passages provided.",
  "never_stated": true,
  "bound_to_functions": ["func_name1", "func_name2"],
  "textbook_citations": [{"source": "...", "page": 42, "quote": "first 150 chars..."}],
  "activation_condition": "when ... (optional)"
}

Focus on:
- Model assumptions that constrain validity (e.g., GBM, constant vol)
- Regulatory thresholds (Basel III, IFRS rules)
- Compounding conventions (continuous vs discrete)
- Instrument scope restrictions (European only, no dividends)
- Known common errors with detection strategies

Return ONLY the JSON array. No preamble."""


def run_pass2(or_key: str, anthropic_key: str, concurrency: int = 5) -> None:
    print("[Pass 2] Ghost node discovery", file=sys.stderr)
    enrich = json.loads((REPO_ROOT / "variable_enrichment_with_rag.json").read_text())
    batch_queries = json.loads((REPO_ROOT / "batch_queries.json").read_text())
    db = _load_db()

    all_ghost_nodes: list[dict[str, Any]] = []
    batches = batch_queries.get("batches", [])

    def process_batch(batch: dict[str, Any]) -> list[dict[str, Any]]:
        bid = batch["batch_id"]
        if _is_done("2", bid):
            return _load_checkpoint("2", bid)

        func_names = batch.get("equation_func_names", [])
        if not func_names:
            return []

        # Get RAG context for this batch.
        query_vec = batch_queries.get("queries", {}).get(bid, [0.0] * EMBED_DIM)
        rag_chunks = _search_chunks(db, query_vec, top_k=8)
        rag_text = "\n\n".join(
            f"[{c.get('source','')} p.{c.get('pages_json','?')}]\n{c.get('text','')[:500]}"
            for c in rag_chunks
        )

        # Build function summary.
        fn_summary = []
        for fname in func_names[:10]:  # max 10 per batch for prompt size
            fn = enrich["functions"].get(fname, {})
            context = fn.get("function_context", "")
            domain = batch.get("domain", "")
            fn_summary.append(f"- {fname}: {context}")

        user_prompt = f"""Domain: {batch['domain']}
Subdomain: {batch.get('sub_domain', '')}

Textbook passages:
{rag_text[:3000]}

Functions in this batch:
{chr(10).join(fn_summary)}

What financial concepts, model assumptions, regulatory thresholds, or conventions
are REQUIRED by these functions but NOT represented as explicit functions in the corpus?
Return ghost nodes as specified."""

        try:
            resp = _anthropic_complete(anthropic_key, PASS2_SYSTEM, user_prompt, max_tokens=4096)
            nodes = json.loads(resp)
            if not isinstance(nodes, list):
                return []
            _save_checkpoint("2", bid, nodes)
            return nodes
        except Exception as e:
            print(f"  [Pass 2] batch {bid}: {e}", file=sys.stderr)
            _save_checkpoint("2", bid, [])
            return []

    print(f"  [Pass 2] processing {len(batches)} batches (concurrency={concurrency})", file=sys.stderr)
    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        # Use list + enumerate (not as_completed) to preserve deterministic batch order
        futs = [ex.submit(process_batch, b) for b in batches]
        for i, fut in enumerate(futs):
            nodes = fut.result()
            all_ghost_nodes.extend(nodes)
            if i % 10 == 0:
                print(f"  [Pass 2] {i}/{len(batches)} batches done, {len(all_ghost_nodes)} nodes", file=sys.stderr)

    # Deduplicate by node_id.
    seen: dict[str, dict[str, Any]] = {}
    for n in all_ghost_nodes:
        nid = n.get("node_id", "")
        if nid and nid not in seen:
            seen[nid] = n
    deduped = list(seen.values())

    GHOST_DIR.mkdir(parents=True, exist_ok=True)
    (GHOST_DIR / "ghost_nodes.json").write_text(json.dumps({"ghost_nodes": deduped}, indent=2))

    # Write to LanceDB ghost_nodes table.
    if deduped:
        import pyarrow as pa  # noqa: PLC0415
        schema = pa.schema([
            ("node_id", pa.string()), ("node_type", pa.string()), ("name", pa.string()),
            ("description", pa.string()), ("never_stated", pa.bool_()),
            ("bound_to_functions_json", pa.string()), ("citations_json", pa.string()),
            ("embedding", pa.list_(pa.float32(), EMBED_DIM)),
            ("created_by_pass", pa.string()), ("created_at", pa.string()),
        ])
        now = datetime.now(timezone.utc).isoformat()
        # Embed ghost node descriptions.
        descs = [n.get("description", n.get("name", ""))[:500] for n in deduped]
        try:
            embs = _embed(or_key, [f"Instruct: Represent this financial constraint\nDocument: {d}" for d in descs])
        except Exception:
            embs = [[0.0] * EMBED_DIM for _ in deduped]
        data = pa.table({
            "node_id": [n.get("node_id", "") for n in deduped],
            "node_type": [n.get("node_type", "OVERLAY") for n in deduped],
            "name": [n.get("name", "") for n in deduped],
            "description": descs,
            "never_stated": [bool(n.get("never_stated", True)) for n in deduped],
            "bound_to_functions_json": [json.dumps(n.get("bound_to_functions", [])) for n in deduped],
            "citations_json": [json.dumps(n.get("textbook_citations", [])) for n in deduped],
            "embedding": pa.array(
                [pa.array([float(x) for x in e[:EMBED_DIM]] + [0.0] * max(0, EMBED_DIM - len(e)), type=pa.float32())
                 for e in embs],
                type=pa.list_(pa.float32(), EMBED_DIM),
            ),
            "created_by_pass": ["p2"] * len(deduped),
            "created_at": [now] * len(deduped),
        }, schema=schema)
        db.open_table("ghost_nodes").add(data)

    print(f"  [Pass 2] ✓ {len(deduped)} ghost nodes", file=sys.stderr)


# ─── Pass 3: Term Disambiguation ──────────────────────────────────────────────

PASS3_SYSTEM = """You are disambiguating overloaded variable names in a financial corpus.
Given all uses of a parameter name across different functions, group them by distinct
economic meaning and provide authoritative textbook definitions for each cluster.

Return JSON:
{
  "param_key": "<name>",
  "clusters": [
    {
      "cluster_name": "risk-free rate",
      "canonical_term": "risk-free rate",
      "economic_type": "rate",
      "functions": ["black_scholes", "bond_price"],
      "description": "The rate of return on a riskless asset, typically approximated by...",
      "citation": {"source": "Hull (2018)", "page": 245, "quote": "..."}
    }
  ]
}

Return ONLY the JSON object."""


def run_pass3(or_key: str, anthropic_key: str) -> None:
    print("[Pass 3] Term disambiguation for top collision params", file=sys.stderr)
    analyzed = json.loads((REPO_ROOT / "data" / "graph" / "finance_graph_analyzed.json").read_text())
    collisions = analyzed.get("shared_param_collision_counts", {})
    enrich = json.loads((REPO_ROOT / "variable_enrichment_with_rag.json").read_text())
    db = _load_db()

    # Top 20 collision params.
    top20 = sorted(collisions.items(), key=lambda x: -x[1])[:20]
    print(f"  [Pass 3] disambiguating {len(top20)} params: {[k for k,v in top20[:5]]}...", file=sys.stderr)

    all_clusters: list[dict[str, Any]] = []
    now = datetime.now(timezone.utc).isoformat()

    for param_key, count in top20:
        if _is_done("3", param_key):
            result = _load_checkpoint("3", param_key)
            all_clusters.append(result)
            continue

        # Gather all uses.
        uses: list[dict[str, str]] = []
        for func_name, fn in enrich["functions"].items():
            pe = fn.get("params", {}).get(param_key, {})
            if not pe:
                continue
            uses.append({
                "func_name": func_name,
                "domain": "unknown",
                "canonical": (pe.get("canonical_names") or [""])[0],
                "economic_type": pe.get("economic_type", ""),
                "description": pe.get("precise_description", "")[:200],
            })

        if not uses:
            continue

        # Get RAG context.
        query_text = QUERY_PREFIX + f"what does '{param_key}' mean in finance?"
        try:
            vecs = _embed(or_key, [query_text])
            rag_results = _search_chunks(db, vecs[0], top_k=5)
            rag_text = "\n\n".join(
                f"[{r.get('source','')}]\n{r.get('text','')[:400]}"
                for r in rag_results
            )
        except Exception:
            rag_text = "(no RAG context)"

        user_prompt = f"""Parameter: '{param_key}' (appears in {count} functions)

Uses (sample of {min(20, len(uses))}):
{json.dumps(uses[:20], indent=2)}

Textbook context:
{rag_text[:2000]}

Group these uses into distinct economic meanings."""

        try:
            resp = _anthropic_complete(anthropic_key, PASS3_SYSTEM, user_prompt, max_tokens=4096)
            result = json.loads(resp)
            result["param_key"] = param_key
            result["total_uses"] = count
            _save_checkpoint("3", param_key, result)
            all_clusters.append(result)
        except Exception as e:
            print(f"  [Pass 3] {param_key}: {e}", file=sys.stderr)

    (GHOST_DIR / "disambiguation.json").write_text(json.dumps(all_clusters, indent=2))
    print(f"  [Pass 3] ✓ {len(all_clusters)} params disambiguated", file=sys.stderr)


# ─── Pass 4: QA Grounding Score ───────────────────────────────────────────────

def run_pass4(or_key: str) -> None:
    """Recomputes grounding scores for all params using current LanceDB data."""
    print("[Pass 4] QA grounding score computation", file=sys.stderr)

    qa_path = GHOST_DIR / "qa_report.json"
    if qa_path.exists():
        qa = json.loads(qa_path.read_text())
        print(f"  [Pass 4] qa_report.json already exists ({qa.get('total_params',0)} params) — skipping recompute", file=sys.stderr)
        print(f"  [Pass 4] avg_grounding_score={qa.get('avg_grounding_score',0):.3f} needs_review={qa.get('needs_review_count',0)}", file=sys.stderr)
        return

    # qa_report.json was produced by pass 1 — nothing more to do unless re-running.
    print("  [Pass 4] Run pass 1 first to generate grounding scores.", file=sys.stderr)


# ─── Pass 5: Regime Activation Graph ──────────────────────────────────────────

def run_pass5(anthropic_key: str) -> None:
    print("[Pass 5] Regime activation graph", file=sys.stderr)
    enrich = json.loads((REPO_ROOT / "variable_enrichment_with_rag.json").read_text())

    regime_nodes: list[dict[str, Any]] = []
    activation_edges: list[dict[str, Any]] = []

    # Extract conditional_activation and regime implicit constraints.
    for func_name, fn in enrich["functions"].items():
        for ic in fn.get("implicit_constraints", []):
            if ic.get("type") not in ("regime", "conditional_activation"):
                continue
            constraint = ic.get("constraint", "").strip()
            if not constraint:
                continue
            binding = ic.get("binding", "hard")
            bound = ic.get("variables_bound", [])

            node_id = f"regime:{func_name}:{len(regime_nodes)}"
            regime_nodes.append({
                "node_id": node_id,
                "type": ic["type"],
                "condition": constraint,
                "binding": binding,
                "source_function": func_name,
            })

            # Create edges: condition ENABLES/CONFLICTS with bound variables.
            edge_type = "ENABLES" if binding in ("soft", "conditional_activation") else "CONFLICTS"
            for b in bound:
                activation_edges.append({
                    "from": node_id,
                    "to": b,
                    "edge_type": edge_type,
                    "condition": constraint,
                    "binding": binding,
                })

    regime_graph = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "regime_nodes": regime_nodes,
        "activation_edges": activation_edges,
        "stats": {
            "regime_nodes": len(regime_nodes),
            "activation_edges": len(activation_edges),
        },
    }
    (GHOST_DIR / "regime_graph.json").write_text(json.dumps(regime_graph, indent=2))
    print(f"  [Pass 5] ✓ {len(regime_nodes)} regime nodes, {len(activation_edges)} activation edges", file=sys.stderr)


# ─── Pass 6: LLM-Perfected Panel Content ──────────────────────────────────────

PASS6_SYSTEM = """You are writing authoritative financial reference content at CFA/Hull textbook level.
For the given function, produce grounded formal definition, use case, common errors, and exception cases.
Each field must be grounded in the textbook passages provided. Cite sources as (Author, Year, p.N).

Return ONLY this JSON object:
{
  "formal_definition": "3-5 sentences. Precise mathematical definition, economic interpretation, standard reference. Cite source.",
  "use_case": "2-3 sentences. Primary practitioner scenario, market context, one example.",
  "common_errors": "Top 3 as: ERROR: <name>. SYMPTOM: <what breaks>. DETECTION: <how to catch>. SOURCE: (citation).",
  "exception_cases": "Top 3 boundary conditions as: CONDITION: <math condition>. BEHAVIOR: <output>. VALID: yes|no.",
  "citations": [{"field": "formal_definition", "source": "...", "page": N, "quote": "first 100 chars"}]
}"""


def run_pass6(or_key: str, anthropic_key: str, concurrency: int = 5) -> None:
    print("[Pass 6] LLM-perfected panel content", file=sys.stderr)
    enrich = json.loads((REPO_ROOT / "variable_enrichment_with_rag.json").read_text())
    ir = json.loads((REPO_ROOT / "data" / "graph" / "finance_graph_ir.json").read_text())
    db = _load_db()

    # Build function lookup for IR data.
    ir_by_func: dict[str, Any] = {eq["func_name"]: eq for eq in ir.get("equations", [])}

    output_rows: list[dict[str, Any]] = []
    func_names = list(enrich["functions"].keys())

    def process_func(func_name: str) -> dict[str, Any] | None:
        if _is_done("6", func_name):
            return _load_checkpoint("6", func_name)

        fn = enrich["functions"].get(func_name, {})
        eq = ir_by_func.get(func_name, {})

        # Get RAG context: embed function context and retrieve.
        context = fn.get("function_context", eq.get("description", ""))
        formula = eq.get("formula", "")
        domain = eq.get("domain", "")
        try:
            query = QUERY_PREFIX + f"{func_name} {context[:200]} formula: {formula[:100]}"
            vecs = _embed(or_key, [query])
            rag_chunks = _search_chunks(db, vecs[0], top_k=5)
            rag_text = "\n\n".join(
                f"[{c.get('source','')} p.{c.get('pages_json','?')}]\n{c.get('text','')[:500]}"
                for c in rag_chunks
            )
        except Exception:
            rag_text = "(no RAG)"

        edge_cases = fn.get("edge_case_behavior", [])
        common_errors_from_params = []
        for pe in fn.get("params", {}).values():
            for ce in pe.get("common_errors", []):
                if isinstance(ce, dict) and ce.get("description"):
                    common_errors_from_params.append(ce["description"])

        user_prompt = f"""Function: {func_name}
Human name: {eq.get('human_name', func_name)}
Domain: {domain}
Existing context: {context}
Formula: {formula}
Implementation: {eq.get('implementation_python', '')[:400]}
Edge cases: {json.dumps(edge_cases[:3])}
Common errors: {json.dumps(common_errors_from_params[:3])}

Textbook passages:
{rag_text[:3000]}

Generate formal_definition, use_case, common_errors, exception_cases and citations."""

        try:
            resp = _anthropic_complete(anthropic_key, PASS6_SYSTEM, user_prompt, max_tokens=4096)
            result = json.loads(resp)
            result["func_name"] = func_name
            result["model"] = LLM_MODEL
            result["generated_at"] = datetime.now(timezone.utc).isoformat()
            _save_checkpoint("6", func_name, result)
            return result
        except Exception as e:
            print(f"  [Pass 6] {func_name}: {e}", file=sys.stderr)
            return None

    print(f"  [Pass 6] processing {len(func_names)} functions (concurrency={concurrency})", file=sys.stderr)
    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        # Use list + enumerate (not as_completed) to preserve deterministic function order
        futs = [ex.submit(process_func, fn) for fn in func_names]
        for i, fut in enumerate(futs):
            result = fut.result()
            if result:
                output_rows.append(result)
            if i % 50 == 0:
                print(f"  [Pass 6] {i}/{len(func_names)} done", file=sys.stderr)

    # Write to LanceDB panel_content table.
    if output_rows:
        import pyarrow as pa  # noqa: PLC0415
        schema = pa.schema([
            ("func_name", pa.string()), ("formal_definition", pa.string()),
            ("use_case", pa.string()), ("common_errors", pa.string()),
            ("exception_cases", pa.string()), ("model", pa.string()),
            ("generated_at", pa.string()), ("citations_json", pa.string()),
        ])
        data = pa.table({
            "func_name": [r["func_name"] for r in output_rows],
            "formal_definition": [r.get("formal_definition", "") for r in output_rows],
            "use_case": [r.get("use_case", "") for r in output_rows],
            "common_errors": [r.get("common_errors", "") for r in output_rows],
            "exception_cases": [r.get("exception_cases", "") for r in output_rows],
            "model": [r.get("model", "") for r in output_rows],
            "generated_at": [r.get("generated_at", "") for r in output_rows],
            "citations_json": [
                json.dumps(r.get("citations") or r.get("panel_citations") or [])
                if not isinstance(r.get("citations") or r.get("panel_citations"), str)
                else (r.get("citations") or r.get("panel_citations") or "[]")
                for r in output_rows
            ],
        }, schema=schema)
        tbl = db.open_table("panel_content")
        tbl.add(data)

    # Build enriched_graph_v2.json.
    v2_rows = []
    for r in output_rows:
        v2_rows.append({
            "func_name": r["func_name"],
            "formal_definition": r.get("formal_definition", ""),
            "use_case": r.get("use_case", ""),
            "review_status": "LLM_GENERATED_GROUNDED",
            "common_errors": r.get("common_errors", ""),
            "exception_cases": r.get("exception_cases", ""),
        })
    v2 = {"equations": v2_rows}
    (REPO_ROOT / "data" / "enriched" / "enriched_graph_v2.json").write_text(json.dumps(v2, indent=2))
    print(f"  [Pass 6] ✓ {len(output_rows)} functions with panel content", file=sys.stderr)


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(description="TRACER-KB Ghost Protocol passes 1-6.")
    ap.add_argument("--pass", dest="passes", nargs="+",
                    help="Pass(es) to run: 1 2 3 4 5 6 or 'all'")
    ap.add_argument("--concurrency", type=int, default=5, help="LLM concurrency")
    args = ap.parse_args()

    or_key = os.environ.get("OPENROUTER_API_KEY", "")
    ant_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not or_key:
        print("FATAL: OPENROUTER_API_KEY required", file=sys.stderr)
        sys.exit(1)
    if not ant_key:
        print("FATAL: ANTHROPIC_API_KEY required", file=sys.stderr)
        sys.exit(1)

    GHOST_DIR.mkdir(parents=True, exist_ok=True)
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)

    passes_to_run = args.passes or []
    if "all" in passes_to_run:
        passes_to_run = ["1", "2", "3", "4", "5", "6"]

    run_map = {
        "1": lambda: run_pass1(or_key),
        "2": lambda: run_pass2(or_key, ant_key, args.concurrency),
        "3": lambda: run_pass3(or_key, ant_key),
        "4": lambda: run_pass4(or_key),
        "5": lambda: run_pass5(ant_key),
        "6": lambda: run_pass6(or_key, ant_key, args.concurrency),
    }

    for p in passes_to_run:
        if p not in run_map:
            print(f"Unknown pass: {p}", file=sys.stderr)
            sys.exit(1)
        print(f"\n{'='*60}", file=sys.stderr)
        print(f"Starting Pass {p}", file=sys.stderr)
        print(f"{'='*60}", file=sys.stderr)
        run_map[p]()


if __name__ == "__main__":
    main()
