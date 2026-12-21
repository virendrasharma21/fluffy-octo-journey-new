#!/usr/bin/env python3
"""
update_rag.py — Incrementally add new PDFs using the God-tier RAG pipeline.
Uses tiered extraction (NeMo OCR) and parent-child chunking.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx
from python.tracer_kb.retrieval.chunker import Chunker
from extract_documents import process_pdf

# --- Constants ---
EMBED_MODEL  = "qwen/qwen3-embedding-8b"
EMBED_DIM    = 4096
DOC_PREFIX   = "Instruct: Represent this financial textbook passage for retrieval\nDocument: "
OPENROUTER_EMBED_URL = "https://openrouter.ai/api/v1/embeddings"

async def _embed_batch_async(api_key: str, texts: list[str], retries: int = 3) -> list[list[float]]:
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    for attempt in range(retries):
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                r = await client.post(OPENROUTER_EMBED_URL, headers=headers,
                                     json={"model": EMBED_MODEL, "input": texts})
                r.raise_for_status()
            items = sorted(r.json().get("data", []), key=lambda x: x.get("index", 0))
            return [item["embedding"] for item in items]
        except Exception as exc:
            if attempt < retries - 1:
                time.sleep(2 ** (attempt + 1))
            else:
                raise RuntimeError(f"embed failed: {exc}") from exc
    return []

async def main_async() -> None:
    ap = argparse.ArgumentParser(description="Incrementally add PDFs to RAG index.")
    ap.add_argument("--pdfs", nargs="+", required=True, help="PDF paths or directory")
    ap.add_argument("--existing", default="rag_index.json", help="Existing index path")
    ap.add_argument("--output", default="rag_index.json", help="Output path")
    ap.add_argument("--force", action="store_true", help="Re-process even if existing")
    args = ap.parse_args()

    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key:
        print("FATAL: OPENROUTER_API_KEY required", file=sys.stderr)
        sys.exit(1)

    # 1. Collect PDF paths
    pdf_paths: list[Path] = []
    for p in args.pdfs:
        path = Path(p)
        if path.is_dir():
            pdf_paths.extend(sorted(path.glob("*.pdf")))
        elif path.suffix.lower() == ".pdf" and path.exists():
            pdf_paths.append(path)

    if not pdf_paths:
        print("No PDF files found.", file=sys.stderr)
        sys.exit(1)

    # 2. Load existing index
    existing_path = Path(args.existing)
    existing_index: dict[str, Any] = {"metadata": {}, "chunks": []}
    if existing_path.exists():
        existing_index = json.loads(existing_path.read_text())

    existing_sources = {
        s["file"] for s in existing_index.get("metadata", {}).get("sources", [])
    }

    # 3. Filter to new PDFs
    new_pdfs = [p for p in pdf_paths if p.name not in existing_sources or args.force]
    if not new_pdfs:
        print("Nothing new to add.", file=sys.stderr)
        return

    print(f"PDFs to add: {len(new_pdfs)}", file=sys.stderr)

    # 4. Extract + Chunk + Embed
    chunker = Chunker()
    all_new_chunks: list[dict[str, Any]] = []
    new_source_stats: list[dict[str, Any]] = []

    for pdf_path in new_pdfs:
        print(f"  Processing {pdf_path.name} ...", file=sys.stderr)
        extracted_blocks = []
        async for block in process_pdf(str(pdf_path)):
            extracted_blocks.append(block)
            
        chunks = chunker.chunk_document(extracted_blocks, pdf_path.name)
        
        chunk_dicts = []
        for c in chunks:
            chunk_dicts.append({
                "chunk_id": c.chunk_id,
                "parent_id": c.parent_id,
                "source": c.source,
                "pages": c.pages,
                "text": c.text,
                "parent_text": c.parent_text,
                "chunk_type": c.chunk_type,
                "has_formula": c.has_formula,
                "formula_density": c.formula_density,
                "citation": c.citation,
                "section": c.section,
                "word_count": len(c.text.split()),
                "embedding": []
            })
            
        # Embed
        print(f"    embedding {len(chunk_dicts)} chunks ...", file=sys.stderr)
        texts = [DOC_PREFIX + c["text"] for c in chunk_dicts]
        vecs = await _embed_batch_async(api_key, texts)
        for c, v in zip(chunk_dicts, vecs):
            c["embedding"] = v
            
        all_new_chunks.extend(chunk_dicts)
        new_source_stats.append({"file": pdf_path.name, "chunks": len(chunk_dicts)})

    # 5. Merge
    merged_chunks = existing_index.get("chunks", []) + all_new_chunks
    existing_stats = existing_index.get("metadata", {}).get("sources", [])
    merged_stats = existing_stats + new_source_stats
    merged_stats.sort(key=lambda s: s["file"])

    merged_meta = {
        "built_at": existing_index.get("metadata", {}).get("built_at", datetime.now(timezone.utc).isoformat()),
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "parser": "nemo-ocr-tiered-incremental",
        "embedding_model": EMBED_MODEL,
        "embedding_dim": EMBED_DIM,
        "sources": merged_stats,
        "total_chunks": len(merged_chunks),
        "new_sources_added": [s["file"] for s in new_source_stats],
    }

    out = {"metadata": merged_meta, "chunks": merged_chunks}
    Path(args.output).write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"Done. Merged {len(all_new_chunks)} chunks. Total: {len(merged_chunks)}", file=sys.stderr)

if __name__ == "__main__":
    asyncio.run(main_async())
