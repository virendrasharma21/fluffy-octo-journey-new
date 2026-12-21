from __future__ import annotations

import json
import os
import pickle
import sys
from pathlib import Path
from typing import Any, Optional

# Prefer the Rust extension (10–100× faster); fall back to pure-Python rank_bm25.
try:
    from tracer_bm25 import BM25Index as _RustBM25, rrf_merge as rust_rrf_merge  # type: ignore
    _RUST_AVAILABLE = True
except ImportError:
    _RUST_AVAILABLE = False
    from rank_bm25 import BM25Okapi

# --- Paths ---
REPO_ROOT   = Path(__file__).resolve().parent.parent.parent.parent # Tracer III root
LANCEDB_DIR = REPO_ROOT / "lancedb"
BM25_INDEX_PATH = LANCEDB_DIR / "bm25_index.pkl"
BM25_INDEX_JSON_PATH = LANCEDB_DIR / "bm25_index.json"  # Written by rust build_lancedb
RAG_INDEX_METADATA_PATH = REPO_ROOT / "rag_index.json" # Used for mtime invalidation

class BM25Index:
    """BM25 index backed by the Rust tracer_bm25 extension when compiled,
    otherwise falling back to pure-Python rank_bm25.  The external interface
    is identical in both cases."""

    def __init__(self):
        self._rust: Optional[Any] = None          # _RustBM25 instance
        self.bm25: Optional[Any] = None           # BM25Okapi (pure-Python)
        self.corpus: Optional[list[str]] = None
        self.doc_ids: Optional[list[str]] = None
        self.last_modified: Optional[float] = None
        self._stale: bool = False
        self._load_index()

    def _get_rag_index_mtime(self) -> float:
        if RAG_INDEX_METADATA_PATH.exists():
            return RAG_INDEX_METADATA_PATH.stat().st_mtime
        return 0.0

    def _load_index(self) -> None:
        # Prefer the JSON corpus cache written by the Rust build_lancedb binary.
        # Fall back to the legacy pickle for installs that still use the pure-Python builder.
        if BM25_INDEX_JSON_PATH.exists():
            source = "json"
            loader = self._load_json
        elif BM25_INDEX_PATH.exists():
            source = "pickle"
            loader = self._load_pickle
        else:
            print("BM25 index file not found. Will build on next call to .build_index().", file=sys.stderr)
            return

        current_mtime = self._get_rag_index_mtime()
        try:
            loader()
        except Exception as e:
            print(f"Error loading BM25 index ({source}): {e}. Will rebuild.", file=sys.stderr)
            self.bm25 = None
            self._rust = None
            return

        if self.last_modified is not None and self.last_modified < current_mtime:
            self._stale = True
            self.bm25 = None
            self._rust = None
            return

        if self.corpus is None or self.doc_ids is None:
            return

        if _RUST_AVAILABLE:
            self._rust = _RustBM25()
            self._rust.build(list(zip(self.doc_ids, self.corpus)))
            print(f"BM25 index loaded (Rust backend, {source}).", file=sys.stderr)
        else:
            tokenised = [d.lower().split() for d in self.corpus]
            self.bm25 = BM25Okapi(tokenised)
            print(f"BM25 index loaded (Python backend, {source}).", file=sys.stderr)

    def _load_json(self) -> None:
        with open(BM25_INDEX_JSON_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.corpus = data["corpus"]
        self.doc_ids = data["doc_ids"]
        self.last_modified = float(data.get("last_modified", 0.0))

    def _load_pickle(self) -> None:
        with open(BM25_INDEX_PATH, "rb") as f:
            data = pickle.load(f)
        self.corpus = data["corpus"]
        self.doc_ids = data["doc_ids"]
        self.last_modified = data["last_modified"]

    def build_index(self, chunks: list[dict[str, Any]], rebuild: bool = False):
        print("\n--- Building BM25 Index ---")
        already_loaded = self._rust is not None or self.bm25 is not None
        if already_loaded and not rebuild:
            print("BM25 index already built and up-to-date. Use --rebuild to force.")
            return
        if self._stale and not rebuild:
            print("BM25 index is stale, rebuilding.", file=sys.stderr)
        
        if not chunks:
            print("No chunks provided to build BM25 index.", file=sys.stderr)
            return

        # Tokenize the corpus. BM25Okapi expects a list of lists of tokens.
        # We'll use simple whitespace tokenization for now, could integrate a more advanced tokenizer later.
        self.corpus = [chunk["text"] for chunk in chunks]
        self.doc_ids = [chunk["chunk_id"] for chunk in chunks]

        print(f"Indexing {len(self.corpus)} documents for BM25 ({'Rust' if _RUST_AVAILABLE else 'Python'} backend)...")
        if _RUST_AVAILABLE:
            self._rust = _RustBM25()
            self._rust.build(list(zip(self.doc_ids, self.corpus)))
            self.bm25 = None
        else:
            tokenized_corpus = [doc.lower().split() for doc in self.corpus]
            self.bm25 = BM25Okapi(tokenized_corpus)
            self._rust = None
        self.last_modified = self._get_rag_index_mtime()
        
        # Ensure LanceDB directory exists for storing the pickle file
        LANCEDB_DIR.mkdir(parents=True, exist_ok=True)

        with open(BM25_INDEX_PATH, "wb") as f:
            pickle.dump({"bm25": self.bm25, 
                         "corpus": self.corpus,
                         "doc_ids": self.doc_ids,
                         "last_modified": self.last_modified},
                        f)
        print(f"BM25 index built and saved to {BM25_INDEX_PATH}")

    def search(self, query: str, top_k: int = 10) -> list[tuple[str, float]]:
        if self._rust is not None:
            return self._rust.search(query, top_k)

        if self.bm25 is None or self.corpus is None or self.doc_ids is None:
            print("BM25 index not built or loaded. Call .build_index() first.", file=sys.stderr)
            return []

        tokenized_query = query.lower().split()
        doc_scores = self.bm25.get_scores(tokenized_query)
        scored_docs = sorted(zip(self.doc_ids, doc_scores), key=lambda x: x[1], reverse=True)

        max_score = scored_docs[0][1] if scored_docs and scored_docs[0][1] > 0 else 1.0
        return [(doc_id, score / max_score) for doc_id, score in scored_docs[:top_k]]

if __name__ == "__main__":
    # Example usage for direct script execution
    # In a real scenario, this would be integrated into build_lancedb.py
    
    # Dummy chunks for testing
    dummy_chunks = [
        {"chunk_id": "c1", "text": "The quick brown fox jumps over the lazy dog.", "source": "doc1"},
        {"chunk_id": "c2", "text": "Never jump over the brown fox quickly.", "source": "doc2"},
        {"chunk_id": "c3", "text": "Lazy dogs are not quick and brown.", "source": "doc3"},
        {"chunk_id": "c4", "text": "Financial accounting concepts and principles.", "source": "doc4"},
    ]

    # To test building the index, you'd need to mock or load actual rag_index.json content
    # For this example, we'll simulate the process.
    # Ensure the lancedb directory exists for the pickle file
    LANCEDB_DIR.mkdir(parents=True, exist_ok=True)

    # Create a dummy rag_index.json for mtime tracking
    with open(RAG_INDEX_METADATA_PATH, "w") as f:
        json.dump({"metadata": {"built_at": "2026-04-09T10:00:00Z"}, "chunks": dummy_chunks}, f)

    bm25_index = BM25Index()
    bm25_index.build_index(dummy_chunks, rebuild=True)

    print("\nSearching for 'quick brown fox':")
    results = bm25_index.search("quick brown fox", top_k=2)
    for doc_id, score in results:
        print(f"  Chunk ID: {doc_id}, Score: {score:.4f}")

    print("\nSearching for 'financial concepts':")
    results = bm25_index.search("financial concepts", top_k=1)
    for doc_id, score in results:
        print(f"  Chunk ID: {doc_id}, Score: {score:.4f}")
    
    # Clean up dummy file
    os.remove(RAG_INDEX_METADATA_PATH)
