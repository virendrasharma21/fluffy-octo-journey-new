#!/usr/bin/env python3
"""
rasterize_pdf.py — Batch rasterize all pages of a PDF to base64 JPEG.

Reads: {"pdf_path": "...", "dpi": 200, "pages": [0,1,2,...]}  (JSON from stdin)
Writes: one NDJSON line per page to stdout:
        {"page_num": 0, "jpeg_b64": "...", "width": 1700, "height": 2200}

This runs as a subprocess of the Go OCR extractor so Go can read pages
as they are ready and immediately fan them out to the NeMo OCR API.
"""
from __future__ import annotations

import base64
import json
import sys

import fitz  # PyMuPDF


def main() -> None:
    raw = sys.stdin.read()
    req = json.loads(raw)

    pdf_path: str = req["pdf_path"]
    dpi: int = req.get("dpi", 200)
    doc = fitz.open(pdf_path)
    n_pages = doc.page_count

    pages_to_render: list[int] = req.get("pages") or list(range(n_pages))

    out = sys.stdout.buffer  # write binary to stdout

    for page_num in pages_to_render:
        if page_num >= n_pages:
            continue
        page = doc.load_page(page_num)
        pix = page.get_pixmap(dpi=dpi)
        jpeg = pix.tobytes("jpeg")
        b64 = base64.b64encode(jpeg).decode("ascii")

        line = json.dumps({
            "page_num": page_num,
            "jpeg_b64": b64,
            "width": pix.width,
            "height": pix.height,
        })
        out.write((line + "\n").encode())
        out.flush()

    doc.close()


if __name__ == "__main__":
    main()
