"""Function-only vector store + similarity over the physics LanceDB (no books).

Sole embedding source for intra-corpus similarity / clustering and M3 ghost
neighbour expansion — the physics twin of the book-RAG retriever. Reads the
`chunks` (function-text) and `functions` (metadata) tables built by
build_vector_store_physics.py; never touches book/citation tables.

API:
  search(query_text, top_k)        -> semantic search (embed query, vector search)
  nearest(func_name, top_k)        -> functions most similar to a given function
  collision_clusters(min_funcs)    -> param_key -> [func_names] sharing it (the
                                       term-collision source for ghost term-distinction;
                                       param-derived, NOT similarity)

Requires OPENROUTER_API_KEY for search()/nearest() (query embedding).
"""
from __future__ import annotations

import json
import os
from collections import defaultdict
from pathlib import Path
from typing import Any

import httpx

OPENROUTER_URL = "https://openrouter.ai/api/v1/embeddings"
EMBED_MODEL = "qwen/qwen3-embedding-8b"
QUERY_PREFIX = "Instruct: Given a physics query, retrieve the most relevant physics functions\nQuery: "

_REPO = Path(__file__).resolve().parents[3]


class FunctionStore:
    def __init__(self, lancedb_dir: str | Path | None = None, api_key: str | None = None,
                 ir_path: str | Path | None = None) -> None:
        import lancedb  # noqa: PLC0415
        self.db = lancedb.connect(str(lancedb_dir or (_REPO / "lancedb_physics")))
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY", "")
        self.ir_path = Path(ir_path or (_REPO / "data" / "graph" / "physics_graph_ir.json"))
        self._emb_cache: dict[str, list[float]] | None = None  # func_name -> embedding (lazy)

    # ── embedding ────────────────────────────────────────────────────────
    def _embed_query(self, text: str) -> list[float]:
        if not self.api_key:
            raise RuntimeError("OPENROUTER_API_KEY not set (needed for query embedding)")
        hdr = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        r = httpx.post(OPENROUTER_URL, headers=hdr,
                       json={"model": EMBED_MODEL, "input": [QUERY_PREFIX + text], "seed": 42},
                       timeout=120.0)
        r.raise_for_status()
        return r.json()["data"][0]["embedding"]

    # ── similarity ───────────────────────────────────────────────────────
    def search(self, query_text: str, top_k: int = 8, table: str = "chunks") -> list[dict[str, Any]]:
        vec = self._embed_query(query_text)
        rows = self.db.open_table(table).search(vec).limit(top_k).to_list()
        key = "chunk_id" if table == "chunks" else "func_name"
        return [{"func_name": r.get(key), "distance": r.get("_distance"), "text": r.get("text", "")[:200]}
                for r in rows]

    def _func_embeddings(self) -> dict[str, list[float]]:
        if self._emb_cache is None:
            tbl = self.db.open_table("chunks")
            self._emb_cache = {r["chunk_id"]: r["embedding"] for r in tbl.to_arrow().to_pylist()}
        return self._emb_cache

    def nearest(self, func_name: str, top_k: int = 8) -> list[dict[str, Any]]:
        emb = self._func_embeddings().get(func_name)
        if emb is None:
            return []
        rows = self.db.open_table("chunks").search(emb).limit(top_k + 1).to_list()
        return [{"func_name": r["chunk_id"], "distance": r.get("_distance")}
                for r in rows if r["chunk_id"] != func_name][:top_k]

    # ── param-collision clusters (term-distinction source) ───────────────
    def collision_clusters(self, min_funcs: int = 2) -> dict[str, list[str]]:
        """param_key -> sorted func_names sharing it (>= min_funcs). Param-derived
        collision index used by ghost term-distinction (NOT similarity)."""
        ir = json.loads(self.ir_path.read_text(encoding="utf-8"))
        by_key: dict[str, set[str]] = defaultdict(set)
        for pn in ir.get("parameter_nodes", []):
            k = pn.get("param_key") or ""
            if k and k != "self":
                by_key[k].add(pn.get("func_name", ""))
        return {k: sorted(v) for k, v in sorted(by_key.items()) if len(v) >= min_funcs}
