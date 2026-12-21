#!/usr/bin/env python3
"""
Multi-model enrichment swarm for financial equation nodes.

Runs several frontier chat models in parallel on the same structured prompt,
parses JSON fields, then fuses with:
  longest — per-field max length across proposals
  arbiter — one model synthesizes from all proposals
  massgen — MassGen-style coordination: parallel proposals, then a shared round
    where each model either endorses a peer candidate (by index) or submits a
    revised JSON; majority endorsements win, else longest merge over originals
    + revisions. See https://docs.massgen.ai/en/latest/reference/comparisons.html

Optional NotebookLM (`nlm`) joins the swarm when enabled.

Environment (optional overrides):
  ENRICHMENT_OPENAI_MODEL     default gpt-4o
  ENRICHMENT_ANTHROPIC_MODEL  default claude-3-5-sonnet-20241022 (override for Sonnet 4 / Opus)
  ENRICHMENT_ARBITER_MODEL    default same as Anthropic model
  OPENAI_API_KEY / ANTHROPIC_API_KEY — required for each enabled provider

Usage:
  python3 demo/enrich_with_notebooklm.py --py path/to/financial_functions.py \\
      --limit 5 --swarm --workers 2

  python3 demo/enrichment_swarm.py --py ... --limit 5 --merge arbiter --nlm

Integrate: import from demo/ with sys.path, or run via enrich_with_notebooklm --swarm.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import uuid
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Literal, Optional, Tuple

# ── Bootstrap sibling module (enrich_with_notebooklm) ─────────────────────

_DEMO = Path(__file__).resolve().parent
if str(_DEMO) not in sys.path:
    sys.path.insert(0, str(_DEMO))

import enrich_with_notebooklm as _ew  # noqa: E402

PyFunc = _ew.PyFunc
EnrichedEquation = _ew.EnrichedEquation
parse_combined_nlm_answer = _ew.parse_combined_nlm_answer
nlm_query = _ew.nlm_query
snake_to_title = _ew.snake_to_title
NOTEBOOK_ID = _ew.NOTEBOOK_ID
build_graph = _ew.build_graph
generate_html = _ew.generate_html
parse_py_functions = _ew.parse_py_functions
enrichment_output_dir = _ew.enrichment_output_dir

FIELD_KEYS = ("formal_definition", "use_case", "common_errors", "exception_cases")

SYSTEM_COMBINED = (
    "You are a principal quantitative finance educator. "
    "Output exactly one JSON object and no other text. "
    "All values must be JSON strings (escape internal quotes)."
)

# Second round: parallel agents observe peers, then endorse or revise (MassGen-style).
SYSTEM_MASSGEN_COORD = (
    "You are one agent in a multi-agent finance enrichment swarm. "
    "Output exactly one JSON object and no other text. "
    "Either endorse exactly one peer candidate with {\"endorse\": <non-negative int>}, "
    "OR submit a strictly improved synthesis using only these string keys: "
    "formal_definition, use_case, common_errors, exception_cases. "
    "Do not mix endorse with those four keys."
)


def _row_context(fn: PyFunc) -> str:
    human = snake_to_title(fn.name)
    formula = fn.return_desc or fn.description
    return (
        f"Equation: {human}\n"
        f"Python name: {fn.name}\n"
        f"Formula: {formula}\n"
        f"Domain: {fn.domain} — {fn.sub_domain}\n"
        f"Description: {fn.description}\n"
    )


def combined_user_prompt(fn: PyFunc) -> str:
    row = _row_context(fn)
    return (
        f"Context:\n{row}\n\n"
        "Respond with ONLY a single JSON object with exactly these string keys:\n"
        '  "formal_definition" — precise formal definition: formula, variables, notation.\n'
        '  "use_case" — primary financial scenarios; concrete examples.\n'
        '  "common_errors" — frequent mistakes and pitfalls.\n'
        '  "exception_cases" — invalid regimes, boundaries, limitations.\n'
        "Each value is one JSON string."
    )


def _empty_fields() -> Dict[str, str]:
    return {k: "" for k in FIELD_KEYS}


def _parse_json_object(raw: str) -> Dict[str, str]:
    if not raw.strip():
        return _empty_fields()
    parsed = parse_combined_nlm_answer(raw)
    return {k: (parsed.get(k) or "").strip() for k in FIELD_KEYS}


def _json_object_from_text(text: str) -> Optional[dict]:
    text = text.strip()
    if not text:
        return None
    chunks: List[str] = [text]
    for m in re.finditer(r"```(?:json)?\s*([\s\S]*?)```", text, re.IGNORECASE):
        inner = m.group(1).strip()
        if inner:
            chunks.append(inner)
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        chunks.append(text[start : end + 1])
    for chunk in chunks:
        try:
            obj = json.loads(chunk)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            return obj
    return None


def _openai_complete(model: str, user: str, *, system: str = SYSTEM_COMBINED) -> str:
    from openai import OpenAI

    client = OpenAI()
    resp = client.chat.completions.create(
        model=model,
        temperature=0.15,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        response_format={"type": "json_object"},
    )
    choice = resp.choices[0].message
    return (choice.content or "").strip()


def _anthropic_complete(model: str, user: str, *, system: str = SYSTEM_COMBINED) -> str:
    import anthropic

    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=model,
        max_tokens=8192,
        temperature=0.15,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    parts: List[str] = []
    for block in msg.content:
        if block.type == "text":
            parts.append(block.text)
    return "\n".join(parts).strip()


def merge_longest(candidates: List[Dict[str, str]]) -> Dict[str, str]:
    out = _empty_fields()
    for key in FIELD_KEYS:
        best = ""
        for c in candidates:
            v = (c.get(key) or "").strip()
            if len(v) > len(best):
                best = v
        out[key] = best
    return out


def merge_arbiter(
    row_ctx: str,
    candidates: List[Tuple[str, Dict[str, str]]],
    *,
    provider: Literal["openai", "anthropic"],
    model: str,
) -> Dict[str, str]:
    payload = [
        {"generator": name, "fields": {k: fields.get(k, "") for k in FIELD_KEYS}}
        for name, fields in candidates
    ]
    user = (
        f"Context (ground truth for the equation):\n{row_ctx}\n\n"
        "You are given JSON candidates from different models. "
        "Synthesize ONE best JSON object. Prefer correctness, internal consistency, "
        "and alignment with the context. Resolve conflicts explicitly by choosing "
        "the most defensible finance-standard treatment.\n\n"
        f"Candidates:\n{json.dumps(payload, indent=2)}\n\n"
        "Reply with ONLY a JSON object with exactly these string keys: "
        "formal_definition, use_case, common_errors, exception_cases."
    )
    if provider == "openai":
        raw = _openai_complete(model, user)
    else:
        raw = _anthropic_complete(model, user)
    return _parse_json_object(raw)


def synthesize_dual_blend(
    row_ctx: str,
    candidates: List[Tuple[str, Dict[str, str]]],
    *,
    provider: Literal["openai", "anthropic"],
    model: str,
) -> Dict[str, str]:
    """Third pass: one model fuses parallel drafts into a single best JSON."""
    payload = [
        {"generator": name, "fields": {k: fields.get(k, "") for k in FIELD_KEYS}}
        for name, fields in candidates
    ]
    user = (
        f"Equation context:\n{row_ctx}\n\n"
        "Independent drafts from other models are below. Produce ONE JSON object that blends the "
        "best of each: keep the most precise formal_definition, the clearest use_case, the most "
        "actionable common_errors, and the sharpest exception_cases. Drop redundancy; fix anything "
        "that conflicts with the context or standard finance usage.\n\n"
        f"Drafts:\n{json.dumps(payload, indent=2, ensure_ascii=False)}\n\n"
        "Reply with ONLY a JSON object with exactly these string keys: "
        "formal_definition, use_case, common_errors, exception_cases."
    )
    if provider == "openai":
        raw = _openai_complete(model, user, system=SYSTEM_COMBINED)
    else:
        raw = _anthropic_complete(model, user, system=SYSTEM_COMBINED)
    return _parse_json_object(raw)


def _massgen_coordination_prompt(
    row_ctx: str, proposals: List[Tuple[str, Dict[str, str]]]
) -> str:
    blocks: List[str] = []
    for i, (label, d) in enumerate(proposals):
        blocks.append(
            f"Candidate {i} ({label}):\n{json.dumps({k: d.get(k, '') for k in FIELD_KEYS}, ensure_ascii=False)}"
        )
    lim = len(proposals) - 1
    return (
        f"Equation context:\n{row_ctx}\n\n"
        "Peer proposals (same task). You may either:\n"
        f'  • Endorse the single best candidate with {{"endorse": <int>}} where int is 0..{lim}\n'
        "  • Or output an improved JSON with exactly these four string keys: "
        "formal_definition, use_case, common_errors, exception_cases\n\n"
        + "\n\n".join(blocks)
    )


def _parse_massgen_coord(raw: str) -> Tuple[Optional[int], Optional[Dict[str, str]]]:
    """Returns (endorse_index, revised_fields) — mutually exclusive."""
    obj = _json_object_from_text(raw)
    if not obj:
        return None, None
    if "endorse" in obj and obj["endorse"] is not None:
        try:
            idx = int(obj["endorse"])
            return idx, None
        except (TypeError, ValueError):
            return None, None
    sub = {k: str(obj.get(k, "") or "").strip() for k in FIELD_KEYS}
    if any(sub.values()):
        return None, sub
    return None, None


def _massgen_majority_winner(votes: List[int], threshold: float) -> Optional[int]:
    """Return winning index if the top vote share is strictly greater than threshold (tie-safe)."""
    if not votes:
        return None
    best, n = Counter(votes).most_common(1)[0]
    if n / len(votes) > threshold:
        return best
    return None


@dataclass
class SwarmConfig:
    """Runtime knobs for the enrichment swarm."""

    notebook_id: str = NOTEBOOK_ID
    merge: Literal["longest", "arbiter", "massgen"] = "longest"
    include_notebooklm: bool = False
    # Top endorsement share must exceed this (strict >) to win, e.g. 0.5 => need >50% of votes.
    massgen_vote_threshold: float = field(
        default_factory=lambda: float(os.environ.get("ENRICHMENT_MASSGEN_THRESHOLD", "0.5"))
    )
    openai_model: str = field(
        default_factory=lambda: os.environ.get("ENRICHMENT_OPENAI_MODEL", "gpt-4o")
    )
    anthropic_model: str = field(
        default_factory=lambda: os.environ.get(
            "ENRICHMENT_ANTHROPIC_MODEL", "claude-3-5-sonnet-20241022"
        )
    )
    arbiter_provider: Literal["openai", "anthropic"] = field(
        default_factory=lambda: (
            "openai"
            if os.environ.get("ENRICHMENT_ARBITER_PROVIDER", "anthropic").lower() == "openai"
            else "anthropic"
        )
    )
    arbiter_model: str = field(
        default_factory=lambda: os.environ.get(
            "ENRICHMENT_ARBITER_MODEL",
            os.environ.get("ENRICHMENT_ANTHROPIC_MODEL", "claude-3-5-sonnet-20241022"),
        )
    )
    # After parallel generators: optional third call to fuse drafts (fast-llm default on).
    blend_third: bool = False
    blend_provider: Literal["openai", "anthropic"] = field(
        default_factory=lambda: (
            "anthropic"
            if os.environ.get("ENRICHMENT_BLEND_PROVIDER", "openai").lower() == "anthropic"
            else "openai"
        )
    )
    blend_model: str = field(
        default_factory=lambda: os.environ.get("ENRICHMENT_BLEND_MODEL", "gpt-4o")
    )


def _slot_openai(
    model: str, user: str, *, system: str = SYSTEM_COMBINED
) -> Tuple[str, str, Dict[str, str]]:
    label = f"openai:{model}"
    try:
        raw = _openai_complete(model, user, system=system)
        return label, raw, _parse_json_object(raw)
    except Exception as exc:  # noqa: BLE001
        print(f"  [{label}] error: {exc}", file=sys.stderr)
        return label, "", _empty_fields()


def _slot_anthropic(
    model: str, user: str, *, system: str = SYSTEM_COMBINED
) -> Tuple[str, str, Dict[str, str]]:
    label = f"anthropic:{model}"
    try:
        raw = _anthropic_complete(model, user, system=system)
        return label, raw, _parse_json_object(raw)
    except Exception as exc:  # noqa: BLE001
        print(f"  [{label}] error: {exc}", file=sys.stderr)
        return label, "", _empty_fields()


def _slot_notebooklm(
    notebook_id: str,
    user: str,
    timeout_s: int = 180,
    *,
    coord_prefix: str = "",
) -> Tuple[str, str, Dict[str, str]]:
    label = "notebooklm:nlm"
    try:
        u = f"{coord_prefix}{user}" if coord_prefix else user
        raw = nlm_query(notebook_id, u, timeout_s=timeout_s)
        return label, raw, _parse_json_object(raw)
    except Exception as exc:  # noqa: BLE001
        print(f"  [{label}] error: {exc}", file=sys.stderr)
        return label, "", _empty_fields()


def enrich_one_swarm(
    fn: PyFunc,
    idx: int,
    total: int,
    *,
    cfg: SwarmConfig,
) -> EnrichedEquation:
    """Parallel multi-model combined JSON enrichment with merge or arbiter."""
    human = snake_to_title(fn.name)
    formula = fn.return_desc or fn.description
    eq = EnrichedEquation(
        id=str(uuid.uuid4()),
        func_name=fn.name,
        human_name=human,
        formula=formula,
        domain=fn.domain,
        sub_domain=fn.sub_domain,
        params=fn.params,
        y_as_x=fn.y_as_x,
    )
    user = combined_user_prompt(fn)
    row_ctx = _row_context(fn)

    tasks: List[Callable[[], Tuple[str, str, Dict[str, str]]]] = []
    have_openai = bool(os.environ.get("OPENAI_API_KEY"))
    have_anthropic = bool(os.environ.get("ANTHROPIC_API_KEY"))

    if have_openai:
        tasks.append(lambda: _slot_openai(cfg.openai_model, user))
    else:
        print("  [swarm] OPENAI_API_KEY unset — skipping OpenAI slot", file=sys.stderr)

    if have_anthropic:
        tasks.append(lambda: _slot_anthropic(cfg.anthropic_model, user))
    else:
        print("  [swarm] ANTHROPIC_API_KEY unset — skipping Anthropic slot", file=sys.stderr)

    if cfg.include_notebooklm:
        tasks.append(lambda: _slot_notebooklm(cfg.notebook_id, user))

    blend_note = " + blend" if cfg.blend_third else ""
    print(
        f"  [{idx}/{total}] {human} — swarm ({len(tasks)} generators, merge={cfg.merge}{blend_note})",
        flush=True,
    )

    results: List[Tuple[str, str, Dict[str, str]]] = []
    if not tasks:
        eq.review_status = "NEEDS_GROUNDING"
        eq.provenance = {
            "swarm_merge": cfg.merge,
            "error": "no_generators_configured",
            "generators": [],
        }
        return eq

    with ThreadPoolExecutor(max_workers=len(tasks)) as pool:
        futs = [pool.submit(t) for t in tasks]
        for fut in as_completed(futs):
            results.append(fut.result())

    ok_fields = [f for _, _, f in results if any(f.get(k) for k in FIELD_KEYS)]
    gen_meta = [
        {
            "name": name,
            "ok": any(fields.get(k) for k in FIELD_KEYS),
            "raw_chars": len(raw),
        }
        for name, raw, fields in results
    ]

    if not ok_fields:
        eq.review_status = "NEEDS_GROUNDING"
        eq.provenance = {
            "swarm_merge": cfg.merge,
            "generators": gen_meta,
        }
        return eq

    named_ok = [
        (name, flds)
        for name, _, flds in results
        if any(flds.get(k) for k in FIELD_KEYS)
    ]

    merged: Dict[str, str]
    arbiter_used = False
    massgen_detail: Dict[str, Any] = {}
    blend_meta: Dict[str, Any] = {"used": False}
    used_blend = False

    if cfg.blend_third and named_ok:
        bp = cfg.blend_provider
        if bp == "openai" and not have_openai:
            bp = "anthropic" if have_anthropic else None
        elif bp == "anthropic" and not have_anthropic:
            bp = "openai" if have_openai else None
        if bp:
            try:
                print(f"  [{idx}/{total}] {human} — blend ({bp}:{cfg.blend_model})", flush=True)
                bdict = synthesize_dual_blend(
                    row_ctx,
                    named_ok,
                    provider=bp,
                    model=cfg.blend_model,
                )
                if any(bdict.get(k) for k in FIELD_KEYS):
                    merged = {k: (bdict.get(k) or "").strip() for k in FIELD_KEYS}
                    used_blend = True
                    blend_meta = {
                        "used": True,
                        "provider": bp,
                        "model": cfg.blend_model,
                    }
            except Exception as exc:  # noqa: BLE001
                print(f"  [blend] error: {exc}", file=sys.stderr)

    if used_blend:
        pass  # merged set; skip massgen / longest / arbiter
    elif cfg.merge == "massgen":
        named = [
            (name, flds)
            for name, _, flds in results
            if any(flds.get(k) for k in FIELD_KEYS)
        ]
        massgen_detail = {
            "style": "massgen_parallel_coordination",
            "reference": "https://docs.massgen.ai/en/latest/reference/comparisons.html",
            "round1_candidates": len(named),
            "vote_threshold": cfg.massgen_vote_threshold,
        }
        if len(named) <= 1:
            merged = merge_longest([d for _, d in named]) if named else _empty_fields()
            massgen_detail["round2"] = "skipped_single_or_empty"
            massgen_detail["decision"] = "single_or_empty_pool"
        else:
            coord_user = _massgen_coordination_prompt(row_ctx, named)
            r2_tasks: List[Callable[[], Tuple[str, str, Dict[str, str]]]] = []
            if have_openai:
                r2_tasks.append(
                    lambda u=coord_user: _slot_openai(
                        cfg.openai_model, u, system=SYSTEM_MASSGEN_COORD
                    )
                )
            if have_anthropic:
                r2_tasks.append(
                    lambda u=coord_user: _slot_anthropic(
                        cfg.anthropic_model, u, system=SYSTEM_MASSGEN_COORD
                    )
                )
            if cfg.include_notebooklm:
                r2_tasks.append(
                    lambda u=coord_user, nid=cfg.notebook_id: _slot_notebooklm(
                        nid,
                        u,
                        coord_prefix=f"{SYSTEM_MASSGEN_COORD}\n\n",
                    )
                )
            r2_results: List[Tuple[str, str, Dict[str, str]]] = []
            if r2_tasks:
                with ThreadPoolExecutor(max_workers=len(r2_tasks)) as pool:
                    futs2 = [pool.submit(t) for t in r2_tasks]
                    for fut in as_completed(futs2):
                        r2_results.append(fut.result())
            votes: List[int] = []
            revisions: List[Dict[str, str]] = []
            r2_meta: List[Dict[str, Any]] = []
            for name, raw, _ in r2_results:
                endorse_idx, rev = _parse_massgen_coord(raw)
                r2_meta.append(
                    {
                        "name": name,
                        "endorse": endorse_idx,
                        "revised": bool(rev and any(rev.get(k) for k in FIELD_KEYS)),
                    }
                )
                if endorse_idx is not None and 0 <= endorse_idx < len(named):
                    votes.append(endorse_idx)
                elif rev and any(rev.get(k) for k in FIELD_KEYS):
                    revisions.append(rev)
            win = _massgen_majority_winner(votes, cfg.massgen_vote_threshold)
            if win is not None:
                merged = {k: (named[win][1].get(k) or "").strip() for k in FIELD_KEYS}
                massgen_detail["decision"] = f"endorse_majority:index={win}"
            elif revisions:
                pool = [d for _, d in named] + revisions
                merged = merge_longest(pool)
                massgen_detail["decision"] = "fallback_longest_with_revisions"
            else:
                merged = merge_longest([d for _, d in named])
                massgen_detail["decision"] = "fallback_longest_no_majority_vote"
            massgen_detail["round2_agents"] = r2_meta
            massgen_detail["endorsement_votes"] = votes
            massgen_detail["revision_count"] = len(revisions)

    elif cfg.merge == "longest" or len(ok_fields) == 1:
        merged = merge_longest(ok_fields)
    elif not used_blend:
        named_arb = [
            (name, flds)
            for name, _, flds in results
            if any(flds.get(k) for k in FIELD_KEYS)
        ]
        merged = merge_arbiter(
            row_ctx,
            named_arb,
            provider=cfg.arbiter_provider,
            model=cfg.arbiter_model,
        )
        arbiter_used = True

    eq.formal_definition = merged["formal_definition"]
    eq.use_case = merged["use_case"]
    eq.common_errors = merged["common_errors"]
    eq.exception_cases = merged["exception_cases"]
    eq.review_status = "ENRICHED" if (eq.formal_definition or eq.use_case) else "NEEDS_GROUNDING"
    prov: Dict[str, Any] = {
        "swarm_merge": cfg.merge,
        "generators": gen_meta,
        "arbiter": {
            "used": arbiter_used,
            "provider": cfg.arbiter_provider if arbiter_used else None,
            "model": cfg.arbiter_model if arbiter_used else None,
        },
    }
    if massgen_detail:
        prov["massgen"] = massgen_detail
    if blend_meta.get("used"):
        prov["blend"] = blend_meta
    eq.provenance = prov
    return eq


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-model enrichment swarm (standalone)")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument(
        "--py",
        default=str(
            Path(__file__).resolve().parents[1]
            / "data"
            / "File"
            / "financial_functions_03-04-2026_1 (4).py"
        ),
        help="Path to financial_functions_*.py",
    )
    parser.add_argument("--notebook-id", default=NOTEBOOK_ID)
    parser.add_argument(
        "--merge",
        choices=("longest", "arbiter", "massgen"),
        default="longest",
        help="massgen = parallel propose + peer observe + endorse-or-revise + vote",
    )
    parser.add_argument("--nlm", action="store_true", help="Include NotebookLM in the swarm")
    parser.add_argument(
        "--blend",
        action="store_true",
        help="Third pass: fuse parallel drafts with ENRICHMENT_BLEND_MODEL (default gpt-4o)",
    )
    parser.add_argument("--workers", type=int, default=1, help="Parallel equations")
    parser.add_argument(
        "--output-dir",
        default=None,
        metavar="DIR",
        help="Write enriched_graph.json/html here (default: data/enriched or TRACER_ENRICHMENT_OUTPUT_DIR)",
    )
    args = parser.parse_args()

    cfg = SwarmConfig(
        notebook_id=args.notebook_id,
        merge=args.merge,
        include_notebooklm=args.nlm,
        blend_third=args.blend,
    )

    print(f"Parsing {args.py} (limit={args.limit})...")
    fns = parse_py_functions(args.py, args.limit)
    print(f"Parsed {len(fns)} functions. merge={args.merge} nlm={args.nlm}")

    enriched: List[EnrichedEquation] = []
    if args.workers <= 1:
        for i, fn in enumerate(fns, 1):
            print(f"\n[{i}/{len(fns)}] {snake_to_title(fn.name)}")
            enriched.append(enrich_one_swarm(fn, i, len(fns), cfg=cfg))
    else:
        def job(t: Tuple[int, PyFunc]) -> Tuple[int, EnrichedEquation]:
            ix, f = t
            return ix, enrich_one_swarm(f, ix, len(fns), cfg=cfg)

        pairs: List[Tuple[int, EnrichedEquation]] = []
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futs = [pool.submit(job, (i, fn)) for i, fn in enumerate(fns, 1)]
            for fut in as_completed(futs):
                pairs.append(fut.result())
        pairs.sort(key=lambda p: p[0])
        enriched = [p[1] for p in pairs]

    graph = build_graph(enriched)
    out_dir = (
        Path(args.output_dir).expanduser().resolve()
        if args.output_dir
        else enrichment_output_dir()
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "enriched_graph.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(graph, f, indent=2)
    html_path = out_dir / "enriched_graph.html"
    generate_html(graph, html_path)
    print(f"\nWritten: {json_path}\nWritten: {html_path}")


if __name__ == "__main__":
    main()
