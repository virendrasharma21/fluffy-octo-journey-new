#!/usr/bin/env python3
"""
build_vector_store.py — Populate the TRACER-KB LanceDB persistent store.

Creates all 8 tables (chunks, functions, variables, params, ghost_nodes,
citations, panel_content, grounding_qa) and embeds everything that needs
embeddings using Qwen3 8B via OpenRouter.

Tables built without embeddings (no API cost):
  - chunks       (embeddings already in rag_index.json)
  - grounding_qa (scores computed from existing embeddings)

Tables requiring embedding API calls:
  - functions  — embed description + formula (~$0.02)
  - variables  — embed canonical_name + description (~$0.01)
  - params     — embed precise_description (~$0.10)

Usage:
    python3 scripts/build_vector_store.py
    python3 scripts/build_vector_store.py --table chunks   # rebuild one table
    python3 scripts/build_vector_store.py --skip-embed     # load without embeddings

Requires: OPENROUTER_API_KEY
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import httpx

REPO_ROOT = Path(__file__).resolve().parent.parent
LANCEDB_DIR = REPO_ROOT / "lancedb"
OPENROUTER_URL = "https://openrouter.ai/api/v1/embeddings"
EMBED_MODEL = "qwen/qwen3-embedding-8b"
EMBED_DIM = 4096
EMBED_BATCH = 32
DOC_PREFIX = "Instruct: Represent this financial concept for retrieval\nDocument: "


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


def _embed_all(api_key: str, texts: list[str], tag: str = "") -> list[list[float]]:
    """Embed all texts in batches, with progress logging."""
    n = len(texts)
    result: list[list[float]] = []
    n_batches = (n + EMBED_BATCH - 1) // EMBED_BATCH
    for bi in range(n_batches):
        batch = texts[bi * EMBED_BATCH : (bi + 1) * EMBED_BATCH]
        if bi % 5 == 0 or bi == n_batches - 1:
            print(f"  [{tag}] embedding batch {bi+1}/{n_batches}", file=sys.stderr)
        vecs = _embed(api_key, batch)
        result.extend(vecs)
    return result


def _list_tables(db: Any) -> list[str]:
    """Get list of table names, compatible with lancedb API differences."""
    r = db.list_tables()
    if hasattr(r, "tables"):
        return r.tables or []
    return list(r)


def _open_or_create(db: Any, name: str, schema: Any, data: Any) -> Any:
    """Drop if exists, then create fresh."""
    try:
        if name in _list_tables(db):
            db.drop_table(name)
    except Exception:
        pass
    return db.create_table(name, data=data, schema=schema)


# ─── Table builders ──────────────────────────────────────────────────────────

def build_chunks(db: Any, api_key: str, skip_embed: bool = False) -> None:
    """Load chunks from rag_index.json — embeddings already present."""
    import pyarrow as pa  # noqa: PLC0415

    rag_path = REPO_ROOT / "rag_index.json"
    if not rag_path.exists():
        print("  [chunks] rag_index.json not found — skipping", file=sys.stderr)
        return

    raw = json.loads(rag_path.read_text())
    chunks = raw.get("chunks", [])
    if not chunks:
        print("  [chunks] no chunks found in rag_index.json", file=sys.stderr)
        return

    print(f"  [chunks] loading {len(chunks)} chunks", file=sys.stderr)
    chunk_ids = [c["chunk_id"] for c in chunks]
    sources = [c["source"] for c in chunks]
    pages_json = [json.dumps(c.get("pages", [])) for c in chunks]
    texts = [c["text"] for c in chunks]
    word_counts = [c.get("word_count", len(c["text"].split())) for c in chunks]
    embeddings = [c.get("embedding", [0.0] * EMBED_DIM) for c in chunks]

    schema = pa.schema([
        ("chunk_id", pa.string()),
        ("source", pa.string()),
        ("pages_json", pa.string()),
        ("text", pa.string()),
        ("word_count", pa.int32()),
        ("embedding", pa.list_(pa.float32(), EMBED_DIM)),
    ])
    data = pa.table({
        "chunk_id": chunk_ids,
        "source": sources,
        "pages_json": pages_json,
        "text": texts,
        "word_count": word_counts,
        "embedding": pa.array(
            [pa.array([float(x) for x in e[:EMBED_DIM]] + [0.0] * max(0, EMBED_DIM - len(e)), type=pa.float32())
             for e in embeddings],
            type=pa.list_(pa.float32(), EMBED_DIM),
        ),
    }, schema=schema)
    _open_or_create(db, "chunks", schema, data)
    print(f"  [chunks] ✓ {len(chunks)} rows", file=sys.stderr)


def build_functions(db: Any, api_key: str, skip_embed: bool = False) -> None:
    import pyarrow as pa  # noqa: PLC0415

    ir_path = REPO_ROOT / "data" / "graph" / "finance_graph_ir.json"
    enrich_path = REPO_ROOT / "variable_enrichment_with_rag.json"
    if not ir_path.exists():
        print("  [functions] finance_graph_ir.json not found — skipping", file=sys.stderr)
        return

    ir = json.loads(ir_path.read_text())
    equations = ir.get("equations", [])

    enrich_fns: dict[str, Any] = {}
    if enrich_path.exists():
        enrich_fns = json.loads(enrich_path.read_text()).get("functions", {})

    print(f"  [functions] building {len(equations)} rows", file=sys.stderr)
    func_names, domains, sub_domains, descriptions, formulas = [], [], [], [], []
    function_contexts, grounding_scores = [], []

    for eq in equations:
        fn = eq["func_name"]
        func_names.append(fn)
        domains.append(eq.get("domain", ""))
        sub_domains.append(eq.get("sub_domain", ""))
        descriptions.append(eq.get("description", ""))
        formulas.append(eq.get("formula", ""))
        ef = enrich_fns.get(fn, {})
        function_contexts.append(ef.get("function_context", ""))
        grounding_scores.append(0.0)

    if skip_embed:
        embeddings = [[0.0] * EMBED_DIM for _ in func_names]
    else:
        embed_texts = [
            DOC_PREFIX + f"{fn}: {desc} Formula: {formula}"
            for fn, desc, formula in zip(func_names, descriptions, formulas)
        ]
        embeddings = _embed_all(api_key, embed_texts, "functions")

    schema = pa.schema([
        ("func_name", pa.string()),
        ("domain", pa.string()),
        ("sub_domain", pa.string()),
        ("description", pa.string()),
        ("formula", pa.string()),
        ("function_context", pa.string()),
        ("grounding_score", pa.float32()),
        ("embedding", pa.list_(pa.float32(), EMBED_DIM)),
    ])
    data = pa.table({
        "func_name": func_names,
        "domain": domains,
        "sub_domain": sub_domains,
        "description": descriptions,
        "formula": formulas,
        "function_context": function_contexts,
        "grounding_score": [float(s) for s in grounding_scores],
        "embedding": pa.array(
            [pa.array([float(x) for x in e[:EMBED_DIM]] + [0.0] * max(0, EMBED_DIM - len(e)), type=pa.float32())
             for e in embeddings],
            type=pa.list_(pa.float32(), EMBED_DIM),
        ),
    }, schema=schema)
    _open_or_create(db, "functions", schema, data)
    print(f"  [functions] ✓ {len(func_names)} rows", file=sys.stderr)


def build_variables(db: Any, api_key: str, skip_embed: bool = False) -> None:
    import pyarrow as pa  # noqa: PLC0415

    enrich_path = REPO_ROOT / "variable_enrichment_with_rag.json"
    if not enrich_path.exists():
        print("  [variables] enrichment file not found — skipping", file=sys.stderr)
        return

    vcs = json.loads(enrich_path.read_text()).get("variable_candidates", [])
    print(f"  [variables] building {len(vcs)} rows", file=sys.stderr)

    cand_ids, canonical_names, source_types, economic_types = [], [], [], []
    leaves, orbits, aliases_json, bound_json = [], [], [], []

    for vc in vcs:
        cand_ids.append(vc["candidate_id"])
        canonical_names.append(vc.get("canonical_name", ""))
        source_types.append(vc.get("source_type", ""))
        economic_types.append(vc.get("economic_type", ""))
        leaves.append(bool(vc.get("leaf", False)))
        orbits.append(int(vc.get("orbit", 0)))
        aliases_json.append(json.dumps(vc.get("aliases", [])))
        bound_json.append(json.dumps(vc.get("bound_to_functions", [])))

    if skip_embed:
        embeddings = [[0.0] * EMBED_DIM for _ in cand_ids]
    else:
        embed_texts = [
            DOC_PREFIX + f"{cn} ({et}, {st})"
            for cn, et, st in zip(canonical_names, economic_types, source_types)
        ]
        embeddings = _embed_all(api_key, embed_texts, "variables")

    schema = pa.schema([
        ("candidate_id", pa.string()),
        ("canonical_name", pa.string()),
        ("source_type", pa.string()),
        ("economic_type", pa.string()),
        ("leaf", pa.bool_()),
        ("orbit", pa.int32()),
        ("aliases_json", pa.string()),
        ("bound_to_functions_json", pa.string()),
        ("embedding", pa.list_(pa.float32(), EMBED_DIM)),
    ])
    data = pa.table({
        "candidate_id": cand_ids,
        "canonical_name": canonical_names,
        "source_type": source_types,
        "economic_type": economic_types,
        "leaf": leaves,
        "orbit": orbits,
        "aliases_json": aliases_json,
        "bound_to_functions_json": bound_json,
        "embedding": pa.array(
            [pa.array([float(x) for x in e[:EMBED_DIM]] + [0.0] * max(0, EMBED_DIM - len(e)), type=pa.float32())
             for e in embeddings],
            type=pa.list_(pa.float32(), EMBED_DIM),
        ),
    }, schema=schema)
    _open_or_create(db, "variables", schema, data)
    print(f"  [variables] ✓ {len(cand_ids)} rows", file=sys.stderr)


def build_params(db: Any, api_key: str, skip_embed: bool = False) -> None:
    """Build params table — 2325 rows, one per param slot in enrichment."""
    import pyarrow as pa  # noqa: PLC0415

    enrich_path = REPO_ROOT / "variable_enrichment_with_rag.json"
    if not enrich_path.exists():
        print("  [params] enrichment file not found — skipping", file=sys.stderr)
        return

    enrich = json.loads(enrich_path.read_text())
    fns = enrich.get("functions", {})
    print(f"  [params] extracting params from {len(fns)} functions", file=sys.stderr)

    rows: list[dict[str, Any]] = []
    for func_name, fn in fns.items():
        for param_name, pe in fn.get("params", {}).items():
            rows.append({
                "func_name": func_name,
                "param_name": param_name,
                "param_key": param_name.lower().strip("*"),
                "canonical_name": (pe.get("canonical_names") or [""])[0],
                "economic_type": pe.get("economic_type", ""),
                "source_type": pe.get("source_type", ""),
                "precise_description": pe.get("precise_description", ""),
                "grounding_score": float(0.0),
                "review_flag": "",
                "citations_json": "[]",
            })

    print(f"  [params] building {len(rows)} rows", file=sys.stderr)
    func_names = [r["func_name"] for r in rows]
    param_names = [r["param_name"] for r in rows]
    param_keys = [r["param_key"] for r in rows]
    canonical_names = [r["canonical_name"] for r in rows]
    econ_types = [r["economic_type"] for r in rows]
    src_types = [r["source_type"] for r in rows]
    descs = [r["precise_description"] for r in rows]
    grounding = [r["grounding_score"] for r in rows]
    review_flags = [r["review_flag"] for r in rows]
    citations = [r["citations_json"] for r in rows]

    if skip_embed:
        embeddings = [[0.0] * EMBED_DIM for _ in rows]
    else:
        embed_texts = [
            DOC_PREFIX + f"{cn} ({et}): {desc}"
            for cn, et, desc in zip(canonical_names, econ_types, descs)
        ]
        embeddings = _embed_all(api_key, embed_texts, "params")

    schema = pa.schema([
        ("func_name", pa.string()),
        ("param_name", pa.string()),
        ("param_key", pa.string()),
        ("canonical_name", pa.string()),
        ("economic_type", pa.string()),
        ("source_type", pa.string()),
        ("precise_description", pa.string()),
        ("grounding_score", pa.float32()),
        ("review_flag", pa.string()),
        ("citations_json", pa.string()),
        ("embedding", pa.list_(pa.float32(), EMBED_DIM)),
    ])
    data = pa.table({
        "func_name": func_names,
        "param_name": param_names,
        "param_key": param_keys,
        "canonical_name": canonical_names,
        "economic_type": econ_types,
        "source_type": src_types,
        "precise_description": descs,
        "grounding_score": grounding,
        "review_flag": review_flags,
        "citations_json": citations,
        "embedding": pa.array(
            [pa.array([float(x) for x in e[:EMBED_DIM]] + [0.0] * max(0, EMBED_DIM - len(e)), type=pa.float32())
             for e in embeddings],
            type=pa.list_(pa.float32(), EMBED_DIM),
        ),
    }, schema=schema)
    _open_or_create(db, "params", schema, data)
    print(f"  [params] ✓ {len(rows)} rows", file=sys.stderr)


def build_empty_tables(db: Any) -> None:
    """Create empty tables for passes that populate them later."""
    import pyarrow as pa  # noqa: PLC0415

    empty_schemas: dict[str, pa.Schema] = {
        "ghost_nodes": pa.schema([
            ("node_id", pa.string()), ("node_type", pa.string()), ("name", pa.string()),
            ("description", pa.string()), ("never_stated", pa.bool_()),
            ("bound_to_functions_json", pa.string()), ("citations_json", pa.string()),
            ("embedding", pa.list_(pa.float32(), EMBED_DIM)),
            ("created_by_pass", pa.string()), ("created_at", pa.string()),
        ]),
        "citations": pa.schema([
            ("func_name", pa.string()), ("param_name", pa.string()), ("field", pa.string()),
            ("source", pa.string()), ("pages_json", pa.string()), ("quote", pa.string()),
            ("similarity", pa.float32()), ("chunk_id", pa.string()),
            ("created_by_pass", pa.string()), ("created_at", pa.string()),
        ]),
        "panel_content": pa.schema([
            ("func_name", pa.string()), ("formal_definition", pa.string()),
            ("use_case", pa.string()), ("common_errors", pa.string()), ("exception_cases", pa.string()),
            ("model", pa.string()), ("generated_at", pa.string()),
            ("citations_json", pa.string()),
        ]),
        "grounding_qa": pa.schema([
            ("func_name", pa.string()), ("param_name", pa.string()),
            ("grounding_score", pa.float32()), ("review_flag", pa.string()),
            ("range_verified", pa.bool_()),
            ("last_verified_at", pa.string()), ("verification_verdict", pa.string()),
            ("score_before", pa.float32()), ("score_after", pa.float32()),
        ]),
        "cross_validation": pa.schema([
            ("func_name", pa.string()), ("param_name", pa.string()),
            ("verdict", pa.string()), ("evidence", pa.string()),
            ("fix_suggestion", pa.string()), ("created_at", pa.string()),
        ]),
        "source_extracts": pa.schema([
            ("extract_id", pa.string()), ("type", pa.string()), ("source", pa.string()),
            ("page", pa.int32()), ("textbook_section", pa.string()), ("name", pa.string()),
            ("content_json", pa.string()), ("text_for_embedding", pa.string()),
            ("embedding", pa.list_(pa.float32(), EMBED_DIM)),
        ]),
        "golden_vectors": pa.schema([
            ("func_name", pa.string()), ("source", pa.string()),
            ("inputs_json", pa.string()), ("expected_output", pa.string()),
            ("computed_output", pa.string()), ("tolerance", pa.float32()),
            ("status", pa.string()),
        ]),
        "novel_equations": pa.schema([
            ("name", pa.string()), ("formula", pa.string()), ("source", pa.string()),
            ("page", pa.int32()), ("domain", pa.string()),
            ("closest_match", pa.string()), ("similarity", pa.float32()),
        ]),
    }

    existing = set(_list_tables(db))
    for tname, schema in empty_schemas.items():
        if tname in existing:
            print(f"  [{tname}] already exists — skipping", file=sys.stderr)
            continue
        empty = pa.table(
            {f.name: pa.array([], type=f.type) for f in schema},
            schema=schema,
        )
        db.create_table(tname, data=empty, schema=schema)
        print(f"  [{tname}] ✓ created (empty, will be filled by later passes)", file=sys.stderr)


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(description="Build TRACER-KB LanceDB persistent store.")
    ap.add_argument("--table", help="Rebuild only this table")
    ap.add_argument("--skip-embed", action="store_true", help="Skip embedding API calls (zero vectors)")
    args = ap.parse_args()

    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key and not args.skip_embed:
        print("FATAL: OPENROUTER_API_KEY required (or use --skip-embed)", file=sys.stderr)
        sys.exit(1)

    import lancedb  # noqa: PLC0415
    LANCEDB_DIR.mkdir(parents=True, exist_ok=True)
    db = lancedb.connect(str(LANCEDB_DIR))

    # Initialise provenance (idempotent).
    sys.path.insert(0, str(Path(__file__).parent))
    from provenance import Provenance, init_provenance  # noqa: PLC0415
    try:
        init_provenance()
    except Exception:
        pass  # already exists
    prov = Provenance("p0", "build_vector_store")
    prov.record_input("rag_index.json")
    prov.record_input("data/graph/finance_graph_ir.json")
    prov.record_input("variable_enrichment_with_rag.json")

    builders = {
        "chunks":    build_chunks,
        "functions": build_functions,
        "variables": build_variables,
        "params":    build_params,
    }

    if args.table:
        if args.table not in builders:
            print(f"Unknown table: {args.table}. Choose from: {list(builders)}", file=sys.stderr)
            sys.exit(1)
        print(f"Rebuilding table: {args.table}", file=sys.stderr)
        builders[args.table](db, api_key, skip_embed=args.skip_embed)
    else:
        print("Building all tables...", file=sys.stderr)
        for name, fn in builders.items():
            print(f"\n--- {name} ---", file=sys.stderr)
            fn(db, api_key, skip_embed=args.skip_embed)
        build_empty_tables(db)

    print(f"\nLanceDB tables: {_list_tables(db)}", file=sys.stderr)
    prov.record_output("lancedb", rows_written=sum(
        db.open_table(t).count_rows() for t in _list_tables(db)
        if t != "provenance"
    ))
    prov.commit()


if __name__ == "__main__":
    main()
