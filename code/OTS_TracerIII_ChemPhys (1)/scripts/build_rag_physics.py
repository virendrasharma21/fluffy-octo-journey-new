#!/usr/bin/env python3
"""
build_rag_physics.py — Physics RAG checkpoint builder (mirror of build_rag.py).

Produces one per-PDF checkpoint JSON ({"chunks": [...]}) matching the finance
rag_checkpoints schema exactly. Extraction uses Gemini 2.5 Flash vision when
OPENROUTER_API_KEY is set, else PyMuPDF text (good for born-digital PDFs).
Qwen3-8B 4096-dim embeddings are filled when OPENROUTER_API_KEY is set; without
a key, chunks are still written with embedding=[] (re-run later to embed).

Usage:
    python scripts/build_rag_physics.py --pdfs data/physics_books \
        --checkpoint-dir data/rag_checkpoints_physics
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

_REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO))
sys.path.insert(0, str(_REPO / "python"))
sys.path.insert(0, str(_REPO / "scripts"))

import httpx
try:
    from tracer_kb.retrieval.chunker import Chunker
except ModuleNotFoundError:
    from python.tracer_kb.retrieval.chunker import Chunker  # fallback if repo root on path
from extract_documents import process_pdf

EMBED_MODEL = "qwen/qwen3-embedding-8b"
EMBED_DIM = 4096
# Physics-appropriate instruct prefix (finance used "financial textbook passage")
DOC_PREFIX = "Instruct: Represent this physics textbook passage for retrieval\nDocument: "
OPENROUTER_EMBED_URL = "https://openrouter.ai/api/v1/embeddings"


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


async def main_async() -> None:
    ap = argparse.ArgumentParser(description="Build physics RAG checkpoints.")
    ap.add_argument("--pdfs", required=True, help="Directory of PDF files")
    ap.add_argument("--checkpoint-dir", required=True, help="Output dir for per-PDF *.pdf.json")
    ap.add_argument("--output", default=None, help="Optional merged rag_index.json")
    ap.add_argument("--concurrency", type=int, default=20)
    args = ap.parse_args()

    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    extractor = "Gemini 2.5 Flash (OpenRouter)" if api_key else "PyMuPDF (no key)"
    embed_mode = "Qwen3-8B 4096-dim" if api_key else "SKIPPED (no OPENROUTER_API_KEY -> embedding=[])"
    print(f"extractor={extractor}  embeddings={embed_mode}", file=sys.stderr)

    pdf_dir = Path(args.pdfs)
    pdfs = sorted(p for p in pdf_dir.iterdir() if p.suffix.lower() == ".pdf")
    if not pdfs:
        print(f"No PDFs in {pdf_dir}", file=sys.stderr); sys.exit(1)

    ckpt_dir = Path(args.checkpoint_dir); ckpt_dir.mkdir(parents=True, exist_ok=True)
    chunker = Chunker()
    all_chunks: list[dict[str, Any]] = []
    stats = []

    for idx, pdf_path in enumerate(pdfs, 1):
        name = pdf_path.name
        print(f"[{idx}/{len(pdfs)}] {name[:70]} ...", file=sys.stderr)
        try:
            blocks = [b async for b in process_pdf(str(pdf_path), concurrency=args.concurrency)]
        except Exception as exc:
            print(f"  [ERROR] extraction failed: {exc} — skipping", file=sys.stderr); continue

        chunks = chunker.chunk_document(blocks, name)
        chunk_dicts = [{
            "chunk_id": c.chunk_id, "parent_id": c.parent_id, "source": c.source,
            "pages": c.pages, "text": c.text, "parent_text": c.parent_text,
            "chunk_type": c.chunk_type, "has_formula": c.has_formula,
            "formula_density": c.formula_density, "citation": c.citation,
            "section": c.section, "word_count": len(c.text.split()), "embedding": [],
        } for c in chunks]

        if api_key and chunk_dicts:
            bs = 32
            for bi in range((len(chunk_dicts) + bs - 1) // bs):
                batch = chunk_dicts[bi*bs:(bi+1)*bs]
                vecs = await _embed_batch_async(api_key, [DOC_PREFIX + c["text"] for c in batch])
                for c, v in zip(batch, vecs):
                    c["embedding"] = v

        (ckpt_dir / f"{name}.json").write_text(json.dumps({"chunks": chunk_dicts}, ensure_ascii=False), encoding="utf-8")
        all_chunks.extend(chunk_dicts)
        embedded = sum(1 for c in chunk_dicts if c["embedding"])
        stats.append({"file": name, "chunks": len(chunk_dicts), "embedded": embedded})
        print(f"  ✓ {len(chunk_dicts)} chunks ({embedded} embedded)", file=sys.stderr)

    if args.output:
        Path(args.output).write_text(json.dumps({
            "metadata": {"parser": "pymupdf" if not api_key else "gemini-2.5-flash",
                         "embedding_model": EMBED_MODEL, "embedding_dim": EMBED_DIM,
                         "sources": stats, "total_chunks": len(all_chunks)},
            "chunks": all_chunks}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    total_embedded = sum(s["embedded"] for s in stats)
    print(f"\nDone. {len(all_chunks)} chunks from {len(stats)} PDFs -> {ckpt_dir}", file=sys.stderr)
    print(f"Embedded: {total_embedded}/{len(all_chunks)}"
          + ("" if api_key else "  (set OPENROUTER_API_KEY and re-run to fill embeddings)"), file=sys.stderr)
    for s in stats:
        print(f"  {s['file']}: {s['chunks']} chunks", file=sys.stderr)


if __name__ == "__main__":
    asyncio.run(main_async())
