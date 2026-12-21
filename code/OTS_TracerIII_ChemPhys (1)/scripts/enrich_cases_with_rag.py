#!/usr/bin/env python3
"""Enrich RLVR test cases with RAG-sourced content.

For each equation in a test case, retrieves relevant textbook passages,
definitions, and worked examples from the RAG sidecar, then embeds them
into the test case as:
- Authoritative quotes with source citations
- Definition text for key variables
- Textbook context for the formula/computation
- Convention clarifications from financial references

Usage:
    python scripts/enrich_cases_with_rag.py \
        --cases data/rlvr/god_tier_5.json \
        --output data/rlvr/god_tier_5_enriched.json
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import warnings
from pathlib import Path

import httpx

warnings.filterwarnings("ignore")

RAG_URL = "http://localhost:8790/retrieve"
TIMEOUT = 30.0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", default="data/rlvr/god_tier_5.json")
    parser.add_argument("--output", default="data/rlvr/god_tier_5_enriched.json")
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--max-equations", type=int, default=50,
                        help="Max equations to enrich per case (limit for large chains)")
    args = parser.parse_args()

    with open(args.cases) as f:
        data = json.load(f)

    client = httpx.Client(timeout=TIMEOUT)

    try:
        health = client.get("http://localhost:8790/health").json()
        if not health.get("retriever_ready"):
            print("ERROR: RAG sidecar not ready", file=sys.stderr)
            return 1
        print(f"RAG sidecar ready. Tables: {health.get('lancedb_tables', [])}")
    except Exception as e:
        print(f"ERROR: Cannot reach RAG sidecar: {e}", file=sys.stderr)
        return 1

    total_hits = 0
    total_queries = 0

    for i, case in enumerate(data.get("cases", []), 1):
        print(f"\n=== Case {i}: {case['case_id']} ({case['domain'][:50]}) ===")

        gt_steps = case["canonical"]["ground_truth"]["steps"]
        enrichment: dict = {
            "rag_enrichment_version": "v1",
            "enriched_at": time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()),
            "equation_contexts": {},
            "variable_definitions": {},
            "formula_quotes": [],
            "convention_notes": [],
        }

        equations_to_enrich = gt_steps[:args.max_equations]
        seen_vars: set[str] = set()

        for step in equations_to_enrich:
            eq_id = step["equation_id"]
            func_name = step["func_name"]
            human_name = func_name.replace("_", " ").title()

            eq_context = _enrich_equation(client, eq_id, human_name, func_name, args.top_k)
            if eq_context["quotes"]:
                enrichment["equation_contexts"][eq_id] = eq_context
                total_hits += len(eq_context["quotes"])
            total_queries += 1

            for pk in step["inputs_used"]:
                var_name = pk.replace("_", " ")
                if var_name in seen_vars:
                    continue
                seen_vars.add(var_name)
                var_def = _enrich_variable(client, var_name, args.top_k)
                if var_def:
                    enrichment["variable_definitions"][pk] = var_def
                    total_hits += 1
                total_queries += 1

        enrichment["formula_quotes"] = _collect_formula_quotes(enrichment["equation_contexts"])
        enrichment["convention_notes"] = _collect_convention_notes(enrichment["equation_contexts"])

        case["rag_enrichment"] = enrichment

        n_eq = len(enrichment["equation_contexts"])
        n_var = len(enrichment["variable_definitions"])
        n_quotes = len(enrichment["formula_quotes"])
        print(f"  Enriched: {n_eq} equations, {n_var} variables, {n_quotes} quotes")

        _enrich_rendered_prompt(case)

    client.close()

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\nTotal: {total_queries} RAG queries, {total_hits} hits")
    print(f"Wrote enriched cases to {out_path} ({out_path.stat().st_size:,} bytes)")
    return 0


def _rag_retrieve(client: httpx.Client, query: str, top_k: int = 3) -> list[dict]:
    try:
        resp = client.post(RAG_URL, json={"query": query, "top_k": top_k, "rerank": True})
        data = resp.json()
        return data.get("hits", [])
    except Exception:
        return []


def _enrich_equation(
    client: httpx.Client, eq_id: str, human_name: str, func_name: str, top_k: int,
) -> dict:
    query = f"{human_name} formula calculation definition financial"
    hits = _rag_retrieve(client, query, top_k)

    quotes: list[dict] = []
    for hit in hits:
        text = hit.get("text", "").strip()
        if len(text) < 30:
            continue

        clean_text = _extract_best_passage(text, human_name, func_name)
        if not clean_text:
            continue

        source = hit.get("source", "Unknown")
        pages = hit.get("pages", [])
        page_str = f"p.{pages[0]}" if pages else ""

        short_source = _short_source(source)

        quotes.append({
            "text": clean_text,
            "source": short_source,
            "page": page_str,
            "full_source": source,
            "chunk_id": hit.get("chunk_id", ""),
            "relevance_score": round(hit.get("score", 0.0), 4) if hit.get("score") else None,
        })

    return {
        "equation_id": eq_id,
        "human_name": human_name,
        "quotes": quotes,
        "query_used": query,
    }


def _enrich_variable(client: httpx.Client, var_name: str, top_k: int) -> dict | None:
    query = f"{var_name} definition meaning finance"
    hits = _rag_retrieve(client, query, top_k=2)

    for hit in hits:
        text = hit.get("text", "").strip()
        if len(text) < 20:
            continue

        passage = _extract_definition_passage(text, var_name)
        if not passage:
            continue

        source = hit.get("source", "Unknown")
        pages = hit.get("pages", [])

        return {
            "definition": passage,
            "source": _short_source(source),
            "page": f"p.{pages[0]}" if pages else "",
            "full_source": source,
        }

    return None


def _extract_best_passage(text: str, human_name: str, func_name: str) -> str:
    """Extract the most relevant passage from a RAG chunk."""
    sentences = _split_sentences(text)
    if not sentences:
        return ""

    name_lower = human_name.lower()
    func_lower = func_name.lower().replace("_", " ")

    scored: list[tuple[float, str]] = []
    for sent in sentences:
        sent_lower = sent.lower()
        score = 0.0
        if name_lower in sent_lower:
            score += 2.0
        if func_lower in sent_lower:
            score += 1.5
        for word in name_lower.split():
            if len(word) > 3 and word in sent_lower:
                score += 0.3
        if any(kw in sent_lower for kw in ("formula", "calculat", "equal", "defined as", "computed")):
            score += 1.0
        if any(kw in sent_lower for kw in ("ratio", "measure", "indicator", "metric")):
            score += 0.5
        if 30 < len(sent) < 400:
            score += 0.2
        scored.append((score, sent))

    scored.sort(key=lambda x: -x[0])

    best = []
    total_len = 0
    for score, sent in scored:
        if score < 0.3:
            break
        if total_len + len(sent) > 500:
            break
        best.append(sent)
        total_len += len(sent)

    if not best:
        if sentences and len(sentences[0]) > 30:
            return sentences[0][:300]
        return ""

    return " ".join(best)


def _extract_definition_passage(text: str, var_name: str) -> str:
    """Extract a definition-oriented passage for a variable."""
    sentences = _split_sentences(text)
    name_lower = var_name.lower()
    for sent in sentences:
        if name_lower in sent.lower() and len(sent) > 20:
            return sent[:300]
    if sentences and len(sentences[0]) > 20:
        return sentences[0][:200]
    return ""


def _split_sentences(text: str) -> list[str]:
    import re
    raw = re.split(r'(?<=[.!?])\s+', text)
    return [s.strip() for s in raw if s.strip() and len(s.strip()) > 5]


def _short_source(source: str) -> str:
    """Shorten a PDF filename to a readable citation."""
    name = source.replace(".pdf", "").replace(" - libgen.li", "")
    if "CFA" in name:
        parts = name.split("{")
        return parts[0].strip()[:80]
    if "Dictionary" in name or "Bloomsbury" in name:
        return "Dictionary of Banking and Finance (Bloomsbury, 2015)"
    if "Encyclopedia" in name:
        return "Encyclopedia of Financial Models (Fabozzi)"
    if "Interest Rate" in name:
        return "Interest Rate Modeling: Theory and Practice"
    if "Exotic Derivatives" in name:
        return "Exotic Derivatives and Risk"
    if "Tidy Finance" in name and "Python" in name:
        return "Tidy Finance with Python (Scheuch et al.)"
    if "Tidy Finance" in name and "R" in name:
        return "Tidy Finance with R (Voigt et al.)"
    if "Financial Econometrics" in name:
        return "Financial Econometrics (Rachev et al.)"
    if "Malliavin" in name:
        return "Malliavin Calculus in Finance"
    if "Foundations" in name and "Pricing" in name:
        return "Foundations of Pricing of Financial Derivatives (Brooks & Chance)"
    if "Financial Math" in name:
        return "Financial Math for Business and Economics"
    if len(name) > 80:
        return name[:77] + "..."
    return name


def _collect_formula_quotes(eq_contexts: dict) -> list[dict]:
    """Collect the best formula-related quotes across all equations."""
    quotes: list[dict] = []
    for eq_id, ctx in eq_contexts.items():
        for q in ctx.get("quotes", []):
            text = q["text"]
            if any(kw in text.lower() for kw in ("formula", "calculat", "equal", "=", "defined as")):
                quotes.append({
                    "equation_id": eq_id,
                    "human_name": ctx["human_name"],
                    "quote": text,
                    "citation": f'{q["source"]}, {q["page"]}' if q["page"] else q["source"],
                })
    return quotes


def _collect_convention_notes(eq_contexts: dict) -> list[dict]:
    """Collect convention-related notes from RAG hits."""
    notes: list[dict] = []
    for eq_id, ctx in eq_contexts.items():
        for q in ctx.get("quotes", []):
            text = q["text"]
            if any(kw in text.lower() for kw in ("convention", "standard", "gaap", "ifrs", "day count", "basis")):
                notes.append({
                    "equation_id": eq_id,
                    "note": text[:200],
                    "source": q["source"],
                })
    return notes


def _enrich_rendered_prompt(case: dict) -> None:
    """Inject RAG quotes into the rendered prompt as a 'Reference Materials' section."""
    enrichment = case.get("rag_enrichment", {})
    formula_quotes = enrichment.get("formula_quotes", [])
    var_defs = enrichment.get("variable_definitions", {})

    if not formula_quotes and not var_defs:
        return

    sections: list[str] = []

    if var_defs:
        sections.append("--- Reference: Key Term Definitions ---")
        for pk, vd in list(var_defs.items())[:10]:
            display = pk.replace("_", " ").title()
            sections.append(f'  {display}: "{vd["definition"]}"')
            sections.append(f'    — {vd["source"]}, {vd["page"]}')
        sections.append("")

    if formula_quotes:
        sections.append("--- Reference: Relevant Textbook Passages ---")
        for j, fq in enumerate(formula_quotes[:8], 1):
            sections.append(f'  [{j}] "{fq["quote"]}"')
            sections.append(f'      — {fq["citation"]}')
        sections.append("")

    reference_block = "\n".join(sections)

    prompt = case["observed"]["prompt"]
    marker = "━" * 60
    insert_idx = prompt.find(marker)
    if insert_idx > 0:
        case["observed"]["prompt"] = prompt[:insert_idx] + reference_block + "\n" + prompt[insert_idx:]
    else:
        case["observed"]["prompt"] = prompt + "\n\n" + reference_block


if __name__ == "__main__":
    raise SystemExit(main())
