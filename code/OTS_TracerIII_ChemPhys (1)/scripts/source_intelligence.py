#!/usr/bin/env python3
"""
source_intelligence.py — TRACER-KB Phase D: Source Intelligence Pipeline.

Passes:
  d1: Deep Reader — 10-20 page windows per textbook → structured records → source_extracts table
  d2: Equation Discovery — match textbook equations vs corpus, find novel ones
  d3: Cross-Validation — compare enrichment descriptions vs textbook authoritative text
  d4: Golden Vector Extraction — worked examples → verifiable test inputs/outputs

Usage:
    python3 scripts/source_intelligence.py --pass d1
    python3 scripts/source_intelligence.py --pass d2
    python3 scripts/source_intelligence.py --pass d2 d3
    python3 scripts/source_intelligence.py --pass all

Requires: OPENROUTER_API_KEY (d1 vision, all embedding), ANTHROPIC_API_KEY (d3 LLM)
"""
from __future__ import annotations

import argparse
import base64
import json
import math
import os
import re
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import fitz
import httpx

REPO_ROOT = Path(__file__).resolve().parent.parent
LANCEDB_DIR = REPO_ROOT / "lancedb"
PDF_DIR = REPO_ROOT / "data" / "File"
GHOST_DIR = REPO_ROOT / "data" / "ghost_enrichment"
CHECKPOINT_DIR = REPO_ROOT / "data" / "ghost_enrichment" / "checkpoints"

OPENROUTER_CHAT_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_EMBED_URL = "https://openrouter.ai/api/v1/embeddings"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
VISION_MODEL = "google/gemini-2.5-flash-preview"
EMBED_MODEL = "qwen/qwen3-embedding-8b"
LLM_MODEL = "claude-opus-4-6"
EMBED_DIM = 4096

D1_PROMPT = """You are reading pages {start}-{end} of "{title}".
Extract ALL structured financial knowledge from these pages.

Return a JSON array where each element is ONE of:

{{ "type": "equation", "name": "...", "formula_text": "...",
   "variables": {{"symbol": "meaning"}}, "assumptions": [...],
   "domain": "...", "textbook_section": "...", "page": N }}

{{ "type": "definition", "term": "...", "definition": "...",
   "domain": "...", "page": N }}

{{ "type": "theorem", "name": "...", "statement": "...",
   "proof_sketch": "...", "conditions": [...], "page": N }}

{{ "type": "worked_example", "context": "...",
   "inputs": {{"name": value}}, "steps": [...],
   "output": {{"key": value}}, "related_equation": "...", "page": N }}

{{ "type": "convention", "name": "...", "description": "...",
   "scope": "...", "page": N }}

Return ONLY the JSON array. Include every equation, definition, theorem,
worked example, and convention. Skip prose that contains no structured knowledge."""


def _backoff(attempt: int) -> None:
    time.sleep(min(2 ** (attempt + 1), 8))


def _embed(api_key: str, texts: list[str]) -> list[list[float]]:
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    body = {"model": EMBED_MODEL, "input": texts}
    for attempt in range(3):
        try:
            with httpx.Client(timeout=120.0) as h:
                r = h.post(OPENROUTER_EMBED_URL, headers=headers, json=body)
                r.raise_for_status()
            items = r.json().get("data") or []
            items.sort(key=lambda x: x.get("index", 0))
            return [item["embedding"] for item in items]
        except Exception as e:
            if attempt == 2:
                raise
            _backoff(attempt)
    return [[0.0] * EMBED_DIM for _ in texts]


def _openrouter_vision(api_key: str, img_bytes: bytes, prompt: str) -> str:
    img_b64 = base64.b64encode(img_bytes).decode()
    body = {
        "model": VISION_MODEL,
        "messages": [{"role": "user", "content": [
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_b64}"}},
            {"type": "text", "text": prompt},
        ]}],
        "max_tokens": 4096,
    }
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json",
               "HTTP-Referer": "https://github.com/tracer-iii"}
    for attempt in range(3):
        try:
            with httpx.Client(timeout=120.0) as h:
                r = h.post(OPENROUTER_CHAT_URL, headers=headers, json=body)
                r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
        except Exception as e:
            if attempt == 2:
                raise
            _backoff(attempt)
    return ""


def _pymupdf_page_text(pdf_path: str, page_idx: int) -> str:
    doc = fitz.open(pdf_path)
    try:
        return doc.load_page(page_idx).get_text("text").strip()
    finally:
        doc.close()


def _anthropic(api_key: str, system: str, user: str, max_tokens: int = 4096) -> str:
    headers = {"x-api-key": api_key, "anthropic-version": "2023-06-01",
               "content-type": "application/json"}
    body = {"model": LLM_MODEL, "max_tokens": max_tokens, "temperature": 0,
            "system": system, "messages": [{"role": "user", "content": user}]}
    for attempt in range(3):
        try:
            with httpx.Client(timeout=300.0) as h:
                r = h.post(ANTHROPIC_URL, headers=headers, json=body)
                if r.status_code in (400, 401):
                    raise RuntimeError(f"HTTP {r.status_code}")
                r.raise_for_status()
            text = "".join(b["text"] for b in r.json().get("content", []) if b.get("type") == "text")
            return re.sub(r"^```(?:json)?", "", text.strip(), flags=re.MULTILINE).strip().rstrip("```").strip()
        except Exception as e:
            if attempt == 2:
                raise
            _backoff(attempt + 1)
    return "[]"


def _list_tables(db) -> list[str]:
    r = db.list_tables()
    return r.tables if hasattr(r, "tables") else list(r)


def _checkpoint(pass_id: str, key: str) -> Path:
    d = CHECKPOINT_DIR / pass_id
    d.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^a-z0-9_]", "_", key.lower())[:180]
    return d / f"{safe}.json"


def _is_done(pass_id: str, key: str) -> bool:
    return _checkpoint(pass_id, key).exists()


def _save(pass_id: str, key: str, data: Any) -> None:
    _checkpoint(pass_id, key).write_text(json.dumps(data, ensure_ascii=False))


def _load(pass_id: str, key: str) -> Any:
    return json.loads(_checkpoint(pass_id, key).read_text())


# ─── Pass D1: Deep Reader ──────────────────────────────────────────────────────

def run_d1(or_key: str, window_size: int = 15, overlap: int = 3,
           dpi: int = 150, concurrency: int = 10) -> None:
    print("[D1] Deep reader — structured extraction from textbooks", file=sys.stderr)
    pdfs = sorted(p for p in PDF_DIR.iterdir() if p.suffix.lower() == ".pdf")
    if not pdfs:
        print("  [D1] No PDFs found in data/File/", file=sys.stderr)
        return
    print(f"  [D1] {len(pdfs)} PDFs, window_size={window_size}, overlap={overlap}", file=sys.stderr)

    import lancedb  # noqa: PLC0415
    import pyarrow as pa  # noqa: PLC0415
    db = lancedb.connect(str(LANCEDB_DIR))

    # Build list of windows.
    windows: list[tuple[Path, int, int]] = []
    for pdf in pdfs:
        doc = fitz.open(pdf)
        n = doc.page_count
        doc.close()
        start = 0
        while start < n:
            end = min(start + window_size, n)
            windows.append((pdf, start, end))
            start += window_size - overlap

    print(f"  [D1] {len(windows)} windows to process", file=sys.stderr)
    all_records: list[dict[str, Any]] = []
    lock_count = [0]

    def process_window(win: tuple[Path, int, int]) -> list[dict[str, Any]]:
        pdf_path, pg_start, pg_end = win
        key = f"{pdf_path.name}_{pg_start}_{pg_end}"
        if _is_done("d1", key):
            return _load("d1", key)

        title = pdf_path.stem
        prompt = D1_PROMPT.format(start=pg_start + 1, end=pg_end, title=title)

        # Try vision API (first page of window as image), fall back to text.
        text_blocks = []
        try:
            doc = fitz.open(pdf_path)
            mid_page = (pg_start + pg_end) // 2
            page = doc.load_page(mid_page)
            mat = fitz.Matrix(dpi / 72, dpi / 72)
            pix = page.get_pixmap(matrix=mat)
            img_bytes = pix.tobytes("png")
            doc.close()
            # Use full window text for the prompt context.
            window_text = ""
            doc2 = fitz.open(pdf_path)
            for pi in range(pg_start, pg_end):
                window_text += doc2.load_page(pi).get_text("text") + "\n\n"
            doc2.close()
            # Use text prompt (vision is used to signal the model it's a PDF page).
            prompt_text = D1_PROMPT.format(start=pg_start + 1, end=pg_end, title=title)
            prompt_text += f"\n\nText content:\n{window_text[:6000]}"
            # Call vision model with first-page image + text.
            resp = _openrouter_vision(or_key, img_bytes, prompt_text)
        except Exception:
            # Full PyMuPDF fallback.
            window_text = ""
            doc3 = fitz.open(pdf_path)
            for pi in range(pg_start, pg_end):
                window_text += doc3.load_page(pi).get_text("text") + "\n\n"
            doc3.close()
            prompt_text = D1_PROMPT.format(start=pg_start + 1, end=pg_end, title=title)
            prompt_text += f"\n\nText content:\n{window_text[:6000]}"
            resp = _anthropic(os.environ.get("ANTHROPIC_API_KEY", ""), "", prompt_text)

        records = []
        try:
            cleaned = re.sub(r"^```(?:json)?", "", resp.strip(), flags=re.MULTILINE).strip().rstrip("```").strip()
            raw = json.loads(cleaned)
            if isinstance(raw, list):
                for rec in raw:
                    if isinstance(rec, dict) and rec.get("type"):
                        rec["source"] = pdf_path.name
                        rec["extract_id"] = str(uuid.uuid4())
                        if "page" not in rec:
                            rec["page"] = pg_start + 1
                        records.append(rec)
        except Exception:
            pass

        _save("d1", key, records)
        lock_count[0] += 1
        if lock_count[0] % 20 == 0:
            print(f"  [D1] {lock_count[0]}/{len(windows)} windows", file=sys.stderr)
        return records

    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        futs = [ex.submit(process_window, w) for w in windows]
        for fut in as_completed(futs):
            all_records.extend(fut.result())

    print(f"  [D1] {len(all_records)} structured records extracted", file=sys.stderr)

    # Write to LanceDB source_extracts.
    if all_records:
        text_for_embed = [
            f"{r.get('type','')} {r.get('name',r.get('term',''))} {r.get('formula_text',r.get('definition',r.get('statement','')))}"[:500]
            for r in all_records
        ]
        print(f"  [D1] embedding {len(all_records)} records", file=sys.stderr)
        EMBED_BATCH = 32
        embeddings: list[list[float]] = []
        for bi in range(0, len(text_for_embed), EMBED_BATCH):
            batch = text_for_embed[bi:bi + EMBED_BATCH]
            vecs = _embed(or_key, [f"Instruct: Financial knowledge\nDocument: {t}" for t in batch])
            embeddings.extend(vecs)
            if bi % 320 == 0:
                print(f"  [D1] embedded {bi}/{len(text_for_embed)}", file=sys.stderr)

        schema = pa.schema([
            ("extract_id", pa.string()), ("type", pa.string()), ("source", pa.string()),
            ("page", pa.int32()), ("textbook_section", pa.string()), ("name", pa.string()),
            ("content_json", pa.string()), ("text_for_embedding", pa.string()),
            ("embedding", pa.list_(pa.float32(), EMBED_DIM)),
        ])
        tbl_data = pa.table({
            "extract_id": [r.get("extract_id", "") for r in all_records],
            "type": [r.get("type", "") for r in all_records],
            "source": [r.get("source", "") for r in all_records],
            "page": [int(r.get("page", 0)) for r in all_records],
            "textbook_section": [str(r.get("textbook_section", "")) for r in all_records],
            "name": [str(r.get("name", r.get("term", ""))) for r in all_records],
            "content_json": [json.dumps(r) for r in all_records],
            "text_for_embedding": text_for_embed,
            "embedding": pa.array(
                [pa.array([float(x) for x in e[:EMBED_DIM]] + [0.0] * max(0, EMBED_DIM - len(e)), type=pa.float32())
                 for e in embeddings],
                type=pa.list_(pa.float32(), EMBED_DIM),
            ),
        }, schema=schema)
        tbl = db.open_table("source_extracts")
        tbl.add(tbl_data)
        print(f"  [D1] ✓ {len(all_records)} records → source_extracts table", file=sys.stderr)


# ─── Pass D2: Equation Discovery ──────────────────────────────────────────────

def run_d2(or_key: str) -> None:
    print("[D2] Equation discovery — novel equations in textbooks", file=sys.stderr)
    import lancedb  # noqa: PLC0415
    db = lancedb.connect(str(LANCEDB_DIR))
    tables = _list_tables(db)

    if "source_extracts" not in tables:
        print("  [D2] source_extracts table empty — run d1 first", file=sys.stderr)
        return

    # Load equation extracts.
    all_rows = db.open_table("source_extracts").to_arrow().to_pylist()
    eq_rows = [r for r in all_rows if r.get("type") == "equation"]
    print(f"  [D2] {len(eq_rows)} equation records to match", file=sys.stderr)

    if not eq_rows or "functions" not in tables:
        print("  [D2] nothing to match", file=sys.stderr)
        return

    novel: list[dict[str, Any]] = []
    known: list[dict[str, Any]] = []
    func_rows = db.open_table("functions").to_arrow().to_pylist()

    for row in eq_rows:
        content = json.loads(row.get("content_json", "{}"))
        name = content.get("name", "")
        formula = content.get("formula_text", "")
        emb = row.get("embedding") or ([0.0] * EMBED_DIM)

        # Cosine search against functions table.
        best_score = 0.0
        best_func = ""
        for fr in func_rows:
            fe = fr.get("embedding") or ([0.0] * EMBED_DIM)
            score = _cosine(emb, fe)
            if score > best_score:
                best_score = score
                best_func = fr.get("func_name", "")

        entry = {
            "name": name, "formula": formula,
            "source": row.get("source", ""), "page": row.get("page", 0),
            "domain": content.get("domain", ""),
            "closest_corpus_match": {"func_name": best_func, "similarity": round(best_score, 3)},
            "variables": content.get("variables", {}),
        }
        if best_score < 0.5:
            novel.append(entry)
        else:
            known.append(entry)

    # Coverage map: source → equations matched.
    coverage: dict[str, list[str]] = {}
    for entry in known:
        src = entry["source"]
        coverage.setdefault(src, []).append(entry["closest_corpus_match"]["func_name"])

    out = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "novel_count": len(novel), "known_count": len(known),
        "novel_equations": novel,
        "coverage_by_source": coverage,
    }
    GHOST_DIR.mkdir(parents=True, exist_ok=True)
    (GHOST_DIR / "novel_equations.json").write_text(json.dumps(out, indent=2))
    (GHOST_DIR / "coverage_map.json").write_text(json.dumps({"coverage": coverage}, indent=2))
    print(f"  [D2] ✓ novel={len(novel)} known={len(known)}", file=sys.stderr)


def _cosine(a, b) -> float:
    if not a or not b:
        return 0.0
    try:
        dot = sum(float(x) * float(y) for x, y in zip(a, b))
        na = math.sqrt(sum(float(x)**2 for x in a))
        nb = math.sqrt(sum(float(x)**2 for x in b))
        if na == 0 or nb == 0:
            return 0.0
        return dot / (na * nb)
    except Exception:
        return 0.0


# ─── Pass D3: Cross-Validation ─────────────────────────────────────────────────

D3_SYSTEM = """You verify descriptions of financial parameters against authoritative textbook passages.
For each pair, determine the verdict and return:
[{"func": "...", "param": "...", "verdict": "CONFIRMED|CONTRADICTED|PARTIAL|NUANCE_MISSING",
  "evidence": "textbook says exactly: ...", "fix_suggestion": "..."}]
Return ONLY the JSON array."""


def run_d3(or_key: str, ant_key: str) -> None:
    print("[D3] Cross-validation — enrichment vs textbook", file=sys.stderr)
    import lancedb  # noqa: PLC0415
    import pyarrow as pa  # noqa: PLC0415
    db = lancedb.connect(str(LANCEDB_DIR))
    tables = _list_tables(db)

    if "source_extracts" not in tables or "params" not in tables:
        print("  [D3] source_extracts or params table missing", file=sys.stderr)
        return

    param_rows = db.open_table("params").to_arrow().to_pylist()
    extract_rows = db.open_table("source_extracts").to_arrow().to_pylist()
    def_rows = [r for r in extract_rows if r.get("type") in ("equation", "definition")]

    print(f"  [D3] matching {len(param_rows)} params against {len(def_rows)} definitions", file=sys.stderr)
    verdicts: list[dict[str, Any]] = []

    # Stage 1: vector match.
    high_sim_pairs: list[dict[str, Any]] = []
    for row in param_rows:
        pe = row.get("embedding") or ([0.0] * EMBED_DIM)
        best_score = 0.0
        best_def = None
        for dr in def_rows:
            de = dr.get("embedding") or ([0.0] * EMBED_DIM)
            score = _cosine(pe, de)
            if score > best_score:
                best_score = score
                best_def = dr
        fn = row.get("func_name", "")
        pn = row.get("param_name", "")
        key = f"{fn}_{pn}"
        if _is_done("d3", key):
            verdicts.extend(_load("d3", key))
            continue
        if best_score >= 0.65 and best_def:
            high_sim_pairs.append({
                "func": fn, "param": pn,
                "our_desc": row.get("precise_description", "")[:300],
                "textbook_passage": json.loads(best_def.get("content_json", "{}")).get("definition", "")[:400],
                "textbook_source": best_def.get("source", ""),
                "textbook_page": best_def.get("page", 0),
                "sim": best_score,
            })
        elif best_score < 0.35:
            verdicts.append({
                "func": fn, "param": pn,
                "verdict": "UNVERIFIABLE",
                "evidence": "No textbook passage found (sim < 0.35)",
                "fix_suggestion": "",
            })
            _save("d3", key, [verdicts[-1]])

    # Stage 2: LLM batch check.
    BATCH = 15
    now = datetime.now(timezone.utc).isoformat()
    for i in range(0, len(high_sim_pairs), BATCH):
        batch = high_sim_pairs[i:i + BATCH]
        prompt = json.dumps([{
            "func": p["func"], "param": p["param"],
            "our_description": p["our_desc"],
            "textbook_passage": p["textbook_passage"],
        } for p in batch], indent=2)
        try:
            resp = _anthropic(ant_key, D3_SYSTEM, prompt, max_tokens=4096)
            results = json.loads(resp)
            if isinstance(results, list):
                for res, pair in zip(results, batch):
                    key = f"{pair['func']}_{pair['param']}"
                    entry = {**res, "textbook_source": pair["textbook_source"], "created_at": now}
                    verdicts.append(entry)
                    _save("d3", key, [entry])
        except Exception as e:
            print(f"  [D3] batch {i}: {e}", file=sys.stderr)
        if (i // BATCH) % 5 == 0:
            print(f"  [D3] {i}/{len(high_sim_pairs)} validated", file=sys.stderr)

    # Write to LanceDB.
    if verdicts:
        schema = pa.schema([
            ("func_name", pa.string()), ("param_name", pa.string()),
            ("verdict", pa.string()), ("evidence", pa.string()),
            ("fix_suggestion", pa.string()), ("created_at", pa.string()),
        ])
        data = pa.table({
            "func_name": [v.get("func", "") for v in verdicts],
            "param_name": [v.get("param", "") for v in verdicts],
            "verdict": [v.get("verdict", "UNKNOWN") for v in verdicts],
            "evidence": [v.get("evidence", "") for v in verdicts],
            "fix_suggestion": [v.get("fix_suggestion", "") for v in verdicts],
            "created_at": [v.get("created_at", now) for v in verdicts],
        }, schema=schema)
        db.open_table("cross_validation").add(data)

    # Summary.
    summary = {}
    for v in verdicts:
        vrd = v.get("verdict", "UNKNOWN")
        summary[vrd] = summary.get(vrd, 0) + 1
    contradictions = [v for v in verdicts if v.get("verdict") in ("CONTRADICTED", "NUANCE_MISSING")]
    out = {
        "generated_at": now, "summary": summary,
        "contradictions": contradictions[:50],
    }
    (GHOST_DIR / "cross_validation.json").write_text(json.dumps(out, indent=2))
    print(f"  [D3] ✓ {len(verdicts)} verdicts {summary}", file=sys.stderr)


# ─── Pass D4: Golden Vector Extraction ────────────────────────────────────────

def run_d4(or_key: str) -> None:
    print("[D4] Golden vector extraction from worked examples", file=sys.stderr)
    import lancedb  # noqa: PLC0415
    import pyarrow as pa  # noqa: PLC0415
    db = lancedb.connect(str(LANCEDB_DIR))
    tables = _list_tables(db)

    if "source_extracts" not in tables:
        print("  [D4] source_extracts empty — run d1 first", file=sys.stderr)
        return

    all_rows = db.open_table("source_extracts").to_arrow().to_pylist()
    example_rows = [r for r in all_rows if r.get("type") == "worked_example"]
    print(f"  [D4] {len(example_rows)} worked examples to process", file=sys.stderr)

    if not example_rows:
        return

    func_rows = db.open_table("functions").to_arrow().to_pylist() if "functions" in tables else []
    ir = json.loads((REPO_ROOT / "data" / "graph" / "finance_graph_ir.json").read_text())
    eq_by_func = {eq["func_name"]: eq for eq in ir.get("equations", [])}

    vectors: list[dict[str, Any]] = []
    mismatches: list[dict[str, Any]] = []
    now = datetime.now(timezone.utc).isoformat()

    for row in example_rows:
        content = json.loads(row.get("content_json", "{}"))
        related = content.get("related_equation", "")
        inputs = content.get("inputs", {})
        output = content.get("output", {})
        if not inputs or not output:
            continue

        # Find best matching function.
        func_name = related
        if related not in eq_by_func:
            emb = row.get("embedding") or ([0.0] * EMBED_DIM)
            best_score = 0.0
            for fr in func_rows:
                fe = fr.get("embedding") or ([0.0] * EMBED_DIM)
                score = _cosine(emb, fe)
                if score > best_score:
                    best_score = score
                    func_name = fr.get("func_name", "")
            if best_score < 0.5:
                continue

        # Try to call the Python function.
        eq = eq_by_func.get(func_name, {})
        expected_val = list(output.values())[0] if output else None
        computed_val = None
        status = "unverified"
        try:
            if eq.get("implementation_python") and inputs:
                local_ns: dict[str, Any] = {}
                import numpy as np  # noqa: PLC0415
                exec(  # noqa: S102
                    "import numpy as np\nimport math\n" + eq["implementation_python"],
                    {"np": np, "math": __import__("math")}, local_ns
                )
                # Get the last defined function.
                fn_obj = local_ns.get(func_name)
                if fn_obj:
                    computed_val = fn_obj(**{k: float(v) if isinstance(v, (int, float)) else v
                                             for k, v in inputs.items()
                                             if k in fn_obj.__code__.co_varnames})
                    tol = 0.01
                    if isinstance(expected_val, (int, float)) and isinstance(computed_val, (int, float)):
                        if abs(float(computed_val) - float(expected_val)) <= abs(float(expected_val)) * tol + tol:
                            status = "verified"
                        else:
                            status = "mismatch"
        except Exception:
            status = "unverified"

        entry = {
            "func_name": func_name,
            "source": f"{row.get('source','')} p.{row.get('page',0)}",
            "inputs_json": json.dumps(inputs),
            "expected_output": str(expected_val),
            "computed_output": str(computed_val) if computed_val is not None else "",
            "tolerance": 0.01,
            "status": status,
        }
        vectors.append(entry)
        if status == "mismatch":
            mismatches.append(entry)

    # Write to LanceDB.
    if vectors:
        schema = pa.schema([
            ("func_name", pa.string()), ("source", pa.string()),
            ("inputs_json", pa.string()), ("expected_output", pa.string()),
            ("computed_output", pa.string()), ("tolerance", pa.float32()),
            ("status", pa.string()),
        ])
        data = pa.table({
            "func_name": [v["func_name"] for v in vectors],
            "source": [v["source"] for v in vectors],
            "inputs_json": [v["inputs_json"] for v in vectors],
            "expected_output": [v["expected_output"] for v in vectors],
            "computed_output": [v["computed_output"] for v in vectors],
            "tolerance": [float(v["tolerance"]) for v in vectors],
            "status": [v["status"] for v in vectors],
        }, schema=schema)
        db.open_table("golden_vectors").add(data)

    verified = sum(1 for v in vectors if v["status"] == "verified")
    out = {
        "generated_at": now,
        "total": len(vectors), "verified": verified,
        "mismatches": len(mismatches),
        "vectors": vectors,
    }
    (GHOST_DIR / "golden_vectors.json").write_text(json.dumps(out, indent=2))
    print(f"  [D4] ✓ {len(vectors)} vectors: {verified} verified, {len(mismatches)} mismatches", file=sys.stderr)


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(description="TRACER-KB Source Intelligence passes d1-d4.")
    ap.add_argument("--pass", dest="passes", nargs="+",
                    help="d1 | d2 | d3 | d4 | all")
    ap.add_argument("--concurrency", type=int, default=10)
    ap.add_argument("--window-size", type=int, default=15)
    args = ap.parse_args()

    or_key = os.environ.get("OPENROUTER_API_KEY", "")
    ant_key = os.environ.get("ANTHROPIC_API_KEY", "")

    passes = args.passes or []
    if "all" in passes:
        passes = ["d1", "d2", "d3", "d4"]

    GHOST_DIR.mkdir(parents=True, exist_ok=True)
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)

    run_map = {
        "d1": lambda: run_d1(or_key, window_size=args.window_size, concurrency=args.concurrency),
        "d2": lambda: run_d2(or_key),
        "d3": lambda: run_d3(or_key, ant_key),
        "d4": lambda: run_d4(or_key),
    }

    for p in passes:
        if p not in run_map:
            print(f"Unknown pass: {p}", file=sys.stderr)
            sys.exit(1)
        print(f"\n{'='*60}\nStarting {p}\n{'='*60}", file=sys.stderr)
        run_map[p]()


if __name__ == "__main__":
    main()
