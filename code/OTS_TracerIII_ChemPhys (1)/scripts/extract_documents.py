"""
extract_documents.py — Layer 0 Document Intelligence via Gemini 2.5 Flash.

Architecture:
  - Python rasterises each PDF page to JPEG via PyMuPDF
  - asyncio.Semaphore fans out up to 20 concurrent Gemini 2.5 Flash
    vision requests via OpenRouter
  - Gemini returns rich structured markdown (formulas, tables, headings)
  - classify_block() tags each block with chunk_type (formula/table/definition/text)

Fallback: PyMuPDF text extraction when OPENROUTER_API_KEY absent.
"""
from __future__ import annotations

import asyncio
import base64
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, AsyncGenerator

import fitz   # PyMuPDF
import httpx

# ── Config ────────────────────────────────────────────────────────────────────

OPENROUTER_CHAT_URL  = "https://openrouter.ai/api/v1/chat/completions"
GEMINI_MODEL         = "google/gemini-2.5-flash"   # confirmed working with vision
OPENROUTER_API_KEY   = os.environ.get("OPENROUTER_API_KEY", "")
VERTEX_AI_API_KEY    = os.environ.get("VERTEX_AI_API_KEY", "")
VERTEX_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models"
    "/gemini-2.5-flash:generateContent"
)

EXTRACTION_PROMPT = """Extract ALL text from this financial textbook page.

CRITICAL REQUIREMENTS:
- Preserve mathematical formulas in plain text notation
  (e.g., "P = F / (1 + r/m)^(m*T)" not LaTeX).
- Preserve ALL variable definitions completely. If the page says
  "where r is the risk-free rate", keep that full definition.
- Preserve table structure using markdown tables (| col | col |).
- Preserve section headings and hierarchy (## / ###).
- Preserve numbered lists, bullet points, figure/table captions.
- Keep assumptions and conditions with the formulas they apply to.
  Do NOT separate "assuming continuous compounding" from its formula.
- If there are sidebars or callout boxes, mark with [SIDEBAR] or [BOX].
- Skip page headers, footers, and page numbers.
- If content continues from a previous page, mark with [CONTINUED].
- If the page is mostly a figure, briefly describe it and extract labels.

Output the clean extracted text only. No commentary."""

# ── Block classifier ──────────────────────────────────────────────────────────

_FORMULA_CHARS = set("=∑∫√×÷≤≥±∂∇∞∈∉∀∃αβγδεζθλμπσφ")


def classify_block(text: str) -> str:
    """Infer chunk_type from Gemini-extracted text content."""
    if not text:
        return "text"

    # Table: markdown table rows
    if re.search(r"\|.+\|", text):
        return "table"

    # Formula: math symbol density or variable-assignment pattern
    density = sum(1 for c in text if c in _FORMULA_CHARS) / max(len(text), 1)
    if density > 0.025 or re.search(r"\b[A-Z]\w*\s*=\s*[\w(]", text):
        return "formula"

    # Definition: term followed by colon or bold term
    if re.match(r"^[A-Z][^.\n]{2,60}:\s", text) or text.strip().startswith("**"):
        return "definition"

    return "text"


def _formula_density(text: str) -> float:
    return sum(1 for c in text if c in _FORMULA_CHARS) / max(len(text), 1)


# ── Gemini extraction (async, semaphore-limited) ──────────────────────────────

async def _gemini_extract_page(
    client: httpx.AsyncClient,
    sem: asyncio.Semaphore,
    or_key: str,
    page_num: int,
    source: str,
    img_bytes: bytes,
    retries: int = 3,
) -> dict[str, Any] | None:
    """Call Gemini 2.5 Flash vision via OpenRouter and return an annotated block."""
    img_b64 = base64.b64encode(img_bytes).decode()

    payload = {
        "model": GEMINI_MODEL,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_b64}"}},
                {"type": "text",      "text": EXTRACTION_PROMPT},
            ],
        }],
        "max_tokens": 4096,
        "temperature": 0,
        "seed": 42,
    }
    headers = {
        "Authorization":  f"Bearer {or_key}",
        "Content-Type":   "application/json",
        "HTTP-Referer":   "https://github.com/tracer-iii",
        "X-Title":        "Tracer III Financial RAG",
    }

    async with sem:
        for attempt in range(retries):
            try:
                resp = await client.post(
                    OPENROUTER_CHAT_URL, headers=headers, json=payload, timeout=120.0
                )
                resp.raise_for_status()
                text = resp.json()["choices"][0]["message"]["content"].strip()
                if text:
                    ct = classify_block(text)
                    return {
                        "text":            text,
                        "source":          source,
                        "page_num":        page_num,
                        "citation":        f"{source}, p.{page_num + 1}",
                        "chunk_type":      ct,
                        "has_formula":     ct == "formula",
                        "formula_density": float(_formula_density(text)),
                    }
            except httpx.HTTPStatusError as e:
                if e.response.status_code == 429:
                    await asyncio.sleep(min(2 ** (attempt + 2), 30))
                    continue
                print(f"  [warn] p.{page_num} HTTP {e.response.status_code}: {e}",
                      file=sys.stderr)
                if attempt == retries - 1:
                    return None
            except Exception as e:
                print(f"  [warn] p.{page_num}: {e}", file=sys.stderr)
                if attempt == retries - 1:
                    return None
                await asyncio.sleep(2 ** attempt)
    return None


async def _process_pdf_gemini(
    pdf_path: str,
    concurrency: int = 20,
) -> AsyncGenerator[dict[str, Any], None]:
    """Fan-out Gemini 2.5 Flash vision extraction across all pages."""
    source_name = Path(pdf_path).name
    doc = fitz.open(pdf_path)
    n_pages = doc.page_count
    print(f"  [Gemini 2.5 Flash] {source_name}  ({n_pages} pages, {concurrency} concurrent)",
          file=sys.stderr)

    # Pre-rasterise all pages at once in a thread (non-blocking)
    def _rasterize_all() -> list[bytes]:
        pages_bytes = []
        d = fitz.open(pdf_path)
        for i in range(d.page_count):
            pix = d.load_page(i).get_pixmap(dpi=150)
            pages_bytes.append(pix.tobytes("png"))   # Gemini requires PNG
        d.close()
        return pages_bytes

    pages_bytes = await asyncio.to_thread(_rasterize_all)
    print(f"    rasterised {n_pages} pages → calling Gemini ...", file=sys.stderr)

    sem = asyncio.Semaphore(concurrency)
    or_key = OPENROUTER_API_KEY

    async with httpx.AsyncClient() as client:
        tasks = [
            _gemini_extract_page(client, sem, or_key, i, source_name, pages_bytes[i])
            for i in range(n_pages)
        ]

        # Use gather (not as_completed) to preserve deterministic page order
        results = await asyncio.gather(*tasks)
        for i, block in enumerate(results, 1):
            if i % 50 == 0:
                print(f"    {i}/{n_pages} pages complete ...", file=sys.stderr)
            if block:
                yield block

    doc.close()
    print(f"    ✓ {source_name} complete", file=sys.stderr)


# ── PyMuPDF fallback ──────────────────────────────────────────────────────────

async def _process_pdf_pymupdf(pdf_path: str) -> AsyncGenerator[dict[str, Any], None]:
    source_name = Path(pdf_path).name
    doc = fitz.open(pdf_path)
    for page_num in range(doc.page_count):
        text = doc.load_page(page_num).get_text("text").strip()
        if not text:
            continue
        ct = classify_block(text)
        yield {
            "text":            text,
            "source":          source_name,
            "page_num":        page_num,
            "citation":        f"{source_name}, p.{page_num + 1}",
            "chunk_type":      ct,
            "has_formula":     ct == "formula",
            "formula_density": float(_formula_density(text)),
        }
    doc.close()


# ── Public API ────────────────────────────────────────────────────────────────

async def process_pdf(
    pdf_path: str,
    concurrency: int = 20,
) -> AsyncGenerator[dict[str, Any], None]:
    """Route to Gemini extraction or PyMuPDF fallback."""
    if OPENROUTER_API_KEY:
        async for block in _process_pdf_gemini(pdf_path, concurrency=concurrency):
            yield block
    else:
        print(f"  [PyMuPDF fallback — no OPENROUTER_API_KEY] {Path(pdf_path).name}",
              file=sys.stderr)
        async for block in _process_pdf_pymupdf(pdf_path):
            yield block
