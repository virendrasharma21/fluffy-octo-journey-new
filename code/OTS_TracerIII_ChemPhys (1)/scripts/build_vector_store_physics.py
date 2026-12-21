#!/usr/bin/env python3
"""build_vector_store_physics.py — function-only LanceDB store for the physics corpus.

Physics twin of build_vector_store.py. NO books: the `chunks` table holds each
function's own enriched docstring text (function narrative + :param + dynamical_uses
+ flattened dynamical_problem_other_group_members), embedded fresh for intra-corpus
similarity / clustering (term collisions, constraint clusters) and M3 ghost neighbour
expansion. `functions` is built from physics_graph_ir.json; `variables`/`params`
from variable_enrichment_physics.json when present (the economic_type slot holds a
quantity_kind value). No rag_index, no citations/grounding/book scaffolds.

Usage:
    python scripts/build_vector_store_physics.py
    python scripts/build_vector_store_physics.py --table chunks
    python scripts/build_vector_store_physics.py --skip-embed

Requires: OPENROUTER_API_KEY (unless --skip-embed)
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
LANCEDB_DIR = REPO_ROOT / "lancedb_physics"
IR_PATH = REPO_ROOT / "data" / "graph" / "physics_graph_ir.json"
ENRICH_PATH = REPO_ROOT / "variable_enrichment_physics.json"
OPENROUTER_URL = "https://openrouter.ai/api/v1/embeddings"
EMBED_MODEL = "qwen/qwen3-embedding-8b"
EMBED_DIM = 4096
EMBED_BATCH = 32
DOC_PREFIX = "Instruct: Represent this physical quantity / equation for retrieval\nDocument: "
MAX_DYN = 1000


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
    n = len(texts)
    out: list[list[float]] = []
    nb = (n + EMBED_BATCH - 1) // EMBED_BATCH
    for bi in range(nb):
        batch = texts[bi * EMBED_BATCH : (bi + 1) * EMBED_BATCH]
        if bi % 10 == 0 or bi == nb - 1:
            print(f"  [{tag}] embedding batch {bi+1}/{nb}", file=sys.stderr)
        out.extend(_embed(api_key, batch))
    return out


def _pad(e: list[float]):
    import pyarrow as pa  # noqa: PLC0415
    return pa.array([float(x) for x in e[:EMBED_DIM]] + [0.0] * max(0, EMBED_DIM - len(e)), type=pa.float32())


def _emb_col(embeddings: list[list[float]]):
    import pyarrow as pa  # noqa: PLC0415
    return pa.array([_pad(e) for e in embeddings], type=pa.list_(pa.float32(), EMBED_DIM))


def _list_tables(db: Any) -> list[str]:
    r = db.list_tables()
    return list(r.tables) if hasattr(r, "tables") else list(r)


def _open_or_create(db: Any, name: str, schema: Any, data: Any) -> Any:
    try:
        if name in _list_tables(db):
            db.drop_table(name)
    except Exception:
        pass
    return db.create_table(name, data=data, schema=schema)


def _flatten_dpogm(themes: list[str]) -> str:
    return "; ".join(themes) if themes else ""


def _function_chunk_text(eq: dict) -> str:
    """The 4 enriched docstring fields concatenated (no books)."""
    parts = [f"{eq['func_name']} ({eq.get('domain','')}): {eq.get('description','')}"]
    if eq.get("return_description"):
        parts.append(f"Returns: {eq['return_description']}")
    pdescs = [f"{p['name']}: {p.get('desc') or p.get('definition') or ''}" for p in (eq.get("params") or [])]
    if pdescs:
        parts.append("Params: " + " | ".join(pdescs))
    du = (eq.get("dynamical_uses") or "")[:MAX_DYN]
    if du:
        parts.append(f"Dynamical uses: {du}")
    th = _flatten_dpogm(eq.get("problem_group_themes") or [])
    if th:
        parts.append(f"Problem groups: {th}")
    return "\n".join(parts)


def build_chunks(db: Any, api_key: str, skip_embed: bool = False) -> None:
    import pyarrow as pa  # noqa: PLC0415
    if not IR_PATH.exists():
        print("  [chunks] physics_graph_ir.json not found — skipping", file=sys.stderr)
        return
    eqs = json.loads(IR_PATH.read_text(encoding="utf-8")).get("equations", [])
    print(f"  [chunks] building {len(eqs)} function-text chunks", file=sys.stderr)
    ids = [e["func_name"] for e in eqs]
    sources = [f"py://physics#{e['func_name']}" for e in eqs]
    texts = [_function_chunk_text(e) for e in eqs]
    wc = [len(t.split()) for t in texts]
    emb = [[0.0] * EMBED_DIM for _ in eqs] if skip_embed else _embed_all(api_key, [DOC_PREFIX + t for t in texts], "chunks")
    schema = pa.schema([
        ("chunk_id", pa.string()), ("source", pa.string()), ("text", pa.string()),
        ("word_count", pa.int32()), ("embedding", pa.list_(pa.float32(), EMBED_DIM)),
    ])
    data = pa.table({"chunk_id": ids, "source": sources, "text": texts,
                     "word_count": wc, "embedding": _emb_col(emb)}, schema=schema)
    _open_or_create(db, "chunks", schema, data)
    print(f"  [chunks] OK {len(eqs)} rows", file=sys.stderr)


def build_functions(db: Any, api_key: str, skip_embed: bool = False) -> None:
    import pyarrow as pa  # noqa: PLC0415
    if not IR_PATH.exists():
        print("  [functions] physics_graph_ir.json not found — skipping", file=sys.stderr)
        return
    eqs = json.loads(IR_PATH.read_text(encoding="utf-8")).get("equations", [])
    print(f"  [functions] building {len(eqs)} rows", file=sys.stderr)
    fns = [e["func_name"] for e in eqs]
    domains = [e.get("domain", "") for e in eqs]
    subs = [e.get("sub_domain", "") for e in eqs]
    descs = [e.get("description", "") for e in eqs]
    formulas = [e.get("formula", "") for e in eqs]
    return_units = [e.get("return_unit", "") or "" for e in eqs]
    quantity_kinds = [e.get("return_quantity_kind", "") or "" for e in eqs]
    if skip_embed:
        emb = [[0.0] * EMBED_DIM for _ in eqs]
    else:
        texts = [DOC_PREFIX + f"{fn}: {d[:600]} Formula: {f} [{ru}]" for fn, d, f, ru in zip(fns, descs, formulas, return_units)]
        emb = _embed_all(api_key, texts, "functions")
    schema = pa.schema([
        ("func_name", pa.string()), ("domain", pa.string()), ("sub_domain", pa.string()),
        ("description", pa.string()), ("formula", pa.string()), ("return_unit", pa.string()),
        ("quantity_kind", pa.string()), ("embedding", pa.list_(pa.float32(), EMBED_DIM)),
    ])
    data = pa.table({"func_name": fns, "domain": domains, "sub_domain": subs, "description": descs,
                     "formula": formulas, "return_unit": return_units, "quantity_kind": quantity_kinds,
                     "embedding": _emb_col(emb)}, schema=schema)
    _open_or_create(db, "functions", schema, data)
    print(f"  [functions] OK {len(eqs)} rows", file=sys.stderr)


def build_variables(db: Any, api_key: str, skip_embed: bool = False) -> None:
    import pyarrow as pa  # noqa: PLC0415
    if not ENRICH_PATH.exists():
        print("  [variables] variable_enrichment_physics.json not found — skipping (run Phase D first)", file=sys.stderr)
        return
    vcs = json.loads(ENRICH_PATH.read_text(encoding="utf-8")).get("variable_candidates", [])
    print(f"  [variables] building {len(vcs)} rows", file=sys.stderr)
    cid = [v["candidate_id"] for v in vcs]
    cn = [v.get("canonical_name", "") for v in vcs]
    st = [v.get("source_type", "") for v in vcs]
    qk = [v.get("economic_type", "") for v in vcs]  # economic_type slot holds quantity_kind
    leaf = [bool(v.get("leaf", False)) for v in vcs]
    orbit = [int(v.get("orbit", 0)) for v in vcs]
    aliases = [json.dumps(v.get("aliases", [])) for v in vcs]
    bound = [json.dumps(v.get("bound_to_functions", [])) for v in vcs]
    emb = [[0.0] * EMBED_DIM for _ in vcs] if skip_embed else _embed_all(api_key, [DOC_PREFIX + f"{c} ({k}, {s})" for c, k, s in zip(cn, qk, st)], "variables")
    schema = pa.schema([
        ("candidate_id", pa.string()), ("canonical_name", pa.string()), ("source_type", pa.string()),
        ("economic_type", pa.string()), ("leaf", pa.bool_()), ("orbit", pa.int32()),
        ("aliases_json", pa.string()), ("bound_to_functions_json", pa.string()),
        ("embedding", pa.list_(pa.float32(), EMBED_DIM)),
    ])
    data = pa.table({"candidate_id": cid, "canonical_name": cn, "source_type": st, "economic_type": qk,
                     "leaf": leaf, "orbit": orbit, "aliases_json": aliases, "bound_to_functions_json": bound,
                     "embedding": _emb_col(emb)}, schema=schema)
    _open_or_create(db, "variables", schema, data)
    print(f"  [variables] OK {len(vcs)} rows", file=sys.stderr)


def build_params(db: Any, api_key: str, skip_embed: bool = False) -> None:
    import pyarrow as pa  # noqa: PLC0415
    if not ENRICH_PATH.exists():
        print("  [params] variable_enrichment_physics.json not found — skipping (run Phase D first)", file=sys.stderr)
        return
    fns = json.loads(ENRICH_PATH.read_text(encoding="utf-8")).get("functions", {})
    rows = []
    for func_name, fn in fns.items():
        for pn, pe in (fn.get("params") or {}).items():
            rows.append({
                "func_name": func_name, "param_name": pn, "param_key": pn.lower().strip("*"),
                "canonical_name": (pe.get("canonical_names") or [""])[0],
                "economic_type": pe.get("economic_type", ""), "source_type": pe.get("source_type", ""),
                "precise_description": pe.get("precise_description", ""),
            })
    print(f"  [params] building {len(rows)} rows", file=sys.stderr)
    if not rows:
        return
    emb = [[0.0] * EMBED_DIM for _ in rows] if skip_embed else _embed_all(
        api_key, [DOC_PREFIX + f"{r['canonical_name']} ({r['economic_type']}): {r['precise_description']}" for r in rows], "params")
    schema = pa.schema([
        ("func_name", pa.string()), ("param_name", pa.string()), ("param_key", pa.string()),
        ("canonical_name", pa.string()), ("economic_type", pa.string()), ("source_type", pa.string()),
        ("precise_description", pa.string()), ("embedding", pa.list_(pa.float32(), EMBED_DIM)),
    ])
    data = pa.table({k: [r[k] for r in rows] for k in
                     ("func_name", "param_name", "param_key", "canonical_name", "economic_type", "source_type", "precise_description")}
                    | {"embedding": _emb_col(emb)}, schema=schema)
    _open_or_create(db, "params", schema, data)
    print(f"  [params] OK {len(rows)} rows", file=sys.stderr)


def build_empty_tables(db: Any) -> None:
    """Minimal scaffolds for M3 ghost (no book/citation tables)."""
    import pyarrow as pa  # noqa: PLC0415
    schemas = {
        "ghost_nodes": pa.schema([
            ("node_id", pa.string()), ("node_type", pa.string()), ("name", pa.string()),
            ("description", pa.string()), ("never_stated", pa.bool_()),
            ("bound_to_functions_json", pa.string()),
            ("embedding", pa.list_(pa.float32(), EMBED_DIM)),
            ("created_by_pass", pa.string()), ("created_at", pa.string()),
        ]),
        "cross_validation": pa.schema([
            ("func_name", pa.string()), ("param_name", pa.string()), ("verdict", pa.string()),
            ("evidence", pa.string()), ("fix_suggestion", pa.string()), ("created_at", pa.string()),
        ]),
    }
    existing = set(_list_tables(db))
    for tname, schema in schemas.items():
        if tname in existing:
            continue
        db.create_table(tname, data=pa.table({f.name: pa.array([], type=f.type) for f in schema}, schema=schema), schema=schema)
        print(f"  [{tname}] created (empty)", file=sys.stderr)


def main() -> None:
    ap = argparse.ArgumentParser(description="Build physics function-only LanceDB store.")
    ap.add_argument("--table", help="Rebuild only this table")
    ap.add_argument("--skip-embed", action="store_true")
    args = ap.parse_args()

    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key and not args.skip_embed:
        print("FATAL: OPENROUTER_API_KEY required (or use --skip-embed)", file=sys.stderr)
        sys.exit(1)

    import lancedb  # noqa: PLC0415
    LANCEDB_DIR.mkdir(parents=True, exist_ok=True)
    db = lancedb.connect(str(LANCEDB_DIR))

    builders = {"chunks": build_chunks, "functions": build_functions,
                "variables": build_variables, "params": build_params}
    if args.table:
        if args.table not in builders:
            print(f"Unknown table: {args.table}. Choose from: {list(builders)}", file=sys.stderr)
            sys.exit(1)
        builders[args.table](db, api_key, skip_embed=args.skip_embed)
    else:
        for name, fn in builders.items():
            print(f"\n--- {name} ---", file=sys.stderr)
            fn(db, api_key, skip_embed=args.skip_embed)
        build_empty_tables(db)
    print(f"\nLanceDB (physics) tables: {_list_tables(db)}", file=sys.stderr)


if __name__ == "__main__":
    main()
