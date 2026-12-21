#!/usr/bin/env python3
"""
build_rag.py — God-Tier Upgrade for Tracer III.
Extracts text from financial textbooks using tiered document intelligence,
chunks with parent-child levels, and embeds using Qwen3-8B.

Tiered Extraction:
  1. NVIDIA NeMo Retriever OCR v1 (Primary - text + spatial layout)
  2. docling fallback (Tables)
  3. Gemini 2.5 Flash fallback (Figures)

Usage:
    python build_rag.py --pdfs data/File/ --output rag_index.json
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

# Wire Python package path and scripts path for sibling imports.
_REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO / "python"))
sys.path.insert(0, str(_REPO / "scripts"))

import httpx
from python.tracer_kb.retrieval.chunker import Chunker, Chunk
from extract_documents import process_pdf  # Layer 0 — NeMo OCR / Go extractor

# --- Constants ---
EMBED_MODEL  = "qwen/qwen3-embedding-8b"
EMBED_DIM    = 4096
DOC_PREFIX   = "Instruct: Represent this financial textbook passage for retrieval\nDocument: "
OPENROUTER_EMBED_URL = "https://openrouter.ai/api/v1/embeddings"

# --- API helpers ---

def _backoff(attempt: int) -> None:
    time.sleep(min(2 ** (attempt + 1), 16))

async def _embed_batch_async(api_key: str, texts: list[str], retries: int = 3) -> list[list[float]]:
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    for attempt in range(retries):
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                r = await client.post(OPENROUTER_EMBED_URL, headers=headers,
                                     json={"model": EMBED_MODEL, "input": texts, "seed": 42})
                r.raise_for_status()
            items = sorted(r.json().get("data", []), key=lambda x: x.get("index", 0))
            return [item["embedding"] for item in items]
        except Exception as exc:
            if attempt < retries - 1:
                _backoff(attempt)
            else:
                raise RuntimeError(f"embed failed: {exc}") from exc
    return []

# --- Main Logic ---


async def main_async() -> None:
    ap = argparse.ArgumentParser(description="Build RAG index with God-tier extraction.")
    ap.add_argument("--pdfs", required=True, help="Directory of PDF files")
    ap.add_argument("--output", required=True, help="Output rag_index.json")
    ap.add_argument("--concurrency", type=int, default=20,
                    help="Concurrent Gemini vision requests (default: 20)")
    ap.add_argument("--checkpoint-dir", default=None,
                    help="Directory to save per-PDF checkpoints (allows resume on crash)")
    args = ap.parse_args()

    api_key = os.environ.get("OPENROUTER_API_KEY", "")

    if not api_key:
        print("FATAL: OPENROUTER_API_KEY required for embedding", file=sys.stderr)
        sys.exit(1)

    pdf_dir = Path(args.pdfs)
    pdfs = sorted(p for p in pdf_dir.iterdir() if p.suffix.lower() == ".pdf")
    if not pdfs:
        print(f"No PDFs found in {pdf_dir}", file=sys.stderr)
        sys.exit(1)

    ckpt_dir: Path | None = Path(args.checkpoint_dir) if args.checkpoint_dir else None
    if ckpt_dir:
        ckpt_dir.mkdir(parents=True, exist_ok=True)

    extractor = "Gemini 2.5 Flash via OpenRouter" if api_key else "PyMuPDF"
    print(f"Found {len(pdfs)} PDFs  extractor={extractor}  concurrency={args.concurrency}",
          file=sys.stderr)

    chunker = Chunker()
    all_chunks: list[dict[str, Any]] = []
    source_stats: list[dict[str, Any]] = []

    for pdf_idx, pdf_path in enumerate(pdfs, 1):
        pdf_name = pdf_path.name
        print(f"[{pdf_idx}/{len(pdfs)}] {pdf_name[:70]} ...", file=sys.stderr)

        # Resume from checkpoint if present
        ckpt_file = ckpt_dir / f"{pdf_name}.json" if ckpt_dir else None
        if ckpt_file and ckpt_file.exists():
            saved = json.loads(ckpt_file.read_text())
            all_chunks.extend(saved["chunks"])
            source_stats.append({"file": pdf_name, "chunks": len(saved["chunks"])})
            print(f"  resumed from checkpoint ({len(saved['chunks'])} chunks)", file=sys.stderr)
            continue

        # Extract — Gemini 2.5 Flash with asyncio fan-out
        try:
            extracted_blocks: list[dict[str, Any]] = []
            async for block in process_pdf(str(pdf_path), concurrency=args.concurrency):
                extracted_blocks.append(block)
        except Exception as exc:
            print(f"  [ERROR] extraction failed for {pdf_name}: {exc} — skipping",
                  file=sys.stderr)
            continue

        print(f"  {len(extracted_blocks)} blocks extracted — chunking ...", file=sys.stderr)

        # Parent-child chunking
        chunks = chunker.chunk_document(extracted_blocks, pdf_name)
        chunk_dicts = [
            {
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
                "embedding": [],
            }
            for c in chunks
        ]

        # Embed this PDF's chunks immediately (allows partial progress saves)
        if chunk_dicts:
            print(f"  embedding {len(chunk_dicts)} chunks ...", file=sys.stderr)
            batch_size = 32
            n_batches = (len(chunk_dicts) + batch_size - 1) // batch_size
            for bi in range(n_batches):
                batch = chunk_dicts[bi * batch_size : (bi + 1) * batch_size]
                texts = [DOC_PREFIX + c["text"] for c in batch]
                if bi % 5 == 0 or bi == n_batches - 1:
                    print(f"    embedding batch {bi+1}/{n_batches}", file=sys.stderr)
                vecs = await _embed_batch_async(api_key, texts)
                for c, v in zip(batch, vecs):
                    c["embedding"] = v

        # Save checkpoint
        if ckpt_file:
            ckpt_file.write_text(json.dumps({"chunks": chunk_dicts}))

        all_chunks.extend(chunk_dicts)
        source_stats.append({"file": pdf_name, "chunks": len(chunk_dicts)})
        print(f"  ✓ {len(chunk_dicts)} chunks", file=sys.stderr)

    # Save final index
    use_ocr = False
    out: dict[str, Any] = {
        "metadata": {
            "built_at": datetime.now(timezone.utc).isoformat(),
            "parser": "nemo-ocr-tiered" if use_ocr else "pymupdf",
            "embedding_model": EMBED_MODEL,
            "embedding_dim": EMBED_DIM,
            "sources": source_stats,
            "total_chunks": len(all_chunks),
        },
        "chunks": all_chunks,
    }
    Path(args.output).write_text(
        json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    total_mb = Path(args.output).stat().st_size / 1_048_576
    print(
        f"\nDone. {len(all_chunks)} chunks from {len(pdfs)} PDFs → {args.output} ({total_mb:.1f} MB)",
        file=sys.stderr,
    )

if __name__ == "__main__":
    asyncio.run(main_async())
