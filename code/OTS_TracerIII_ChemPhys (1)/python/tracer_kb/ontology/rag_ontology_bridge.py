"""Three-stage ontology tag pipeline: harvest → embed-filter → LLM-classify.

Stage 1  Harvest: mine ``variable_enrichment_with_rag.json`` for deterministic
         signals (domain, economic_type, constraint types, instrument_scope).
Stage 2  Embed-filter: cosine-rank equation text vs prototype vectors (same
         model/prefix as ``scripts/rag_server.py``).  Keeps top candidates.
Stage 3  LLM-classify: Gemini Flash primary (structured JSON output), then
         Claude Opus arbiter for low-confidence or disagreeing items.

Output:  ``node_rag_ontology_tags.json`` sidecar with per-equation, per-param,
         and per-constraint-node tags including provenance (which stage assigned).
"""

from __future__ import annotations

import json
import os
import re
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import httpx

from tracer_kb.graph.enums import (
    AssetClassTag,
    CapabilityFamily,
    JurisdictionTag,
    UseCaseTag,
)

# ---------------------------------------------------------------------------
# Constants — match scripts/rag_server.py
# ---------------------------------------------------------------------------

QUERY_PREFIX = (
    "Instruct: Represent this query to find relevant financial knowledge\nQuery: "
)
EMBED_MODEL = "qwen/qwen3-embedding-8b"
EMBED_DIM = 4096
OPENROUTER_URL = "https://openrouter.ai/api/v1/embeddings"
OPENROUTER_CHAT_URL = "https://openrouter.ai/api/v1/chat/completions"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
GEMINI_MODEL = "google/gemini-2.5-flash"
CLAUDE_MODEL = "claude-opus-4-6"
BATCH_SIZE = 32


def _l2_normalize_embedding_rows(mat: Any) -> Any:
    """Row-wise L2 unit vectors so dot products are cosines in [-1, 1].

    Replaces NaN/Inf with 0 before scaling. Rows with negligible norm are zeroed
    so downstream ``matmul`` avoids divide-by-zero / overflow warnings from bad
    API payloads or cache corruption.
    """
    import numpy as np  # noqa: PLC0415

    x = np.asarray(mat, dtype=np.float64, order="C")
    x = np.nan_to_num(x, nan=0.0, posinf=0.0, neginf=0.0)
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    tiny = norms < 1e-12
    scale = np.where(tiny, 1.0, norms)
    x = x / scale
    return np.where(tiny, 0.0, x)


# ---------------------------------------------------------------------------
# Enum glosses (for embedding prototypes + LLM prompt context)
# ---------------------------------------------------------------------------

_CAP_GLOSS: dict[CapabilityFamily, str] = {
    CapabilityFamily.LENDING: "consumer and commercial lending, mortgages, amortization, credit risk, DSCR, LTV",
    CapabilityFamily.CAPITAL_MARKETS: "trading, equities, fixed income, market microstructure, execution",
    CapabilityFamily.WEALTH_MANAGEMENT: "advisory, portfolio allocation, retirement, tax-aware investing",
    CapabilityFamily.INVESTMENT_BANKING: "M&A, ECM, DCM, LBO models, transaction advisory",
    CapabilityFamily.RISK_MANAGEMENT: "VaR, stress testing, portfolio risk, Greeks, exposure limits",
    CapabilityFamily.REGULATORY_COMPLIANCE: "Basel, capital adequacy, RWA, SEC/FINRA style rules, disclosures",
    CapabilityFamily.ACCOUNTING: "financial statements, GAAP metrics, ratios, earnings quality",
    CapabilityFamily.DERIVATIVES_PRICING: "options, futures, swaps, Black-Scholes, volatility surfaces",
}

_ASSET_GLOSS: dict[AssetClassTag, str] = {
    AssetClassTag.PUBLIC_EQUITIES: "listed common and preferred stock, equity indices",
    AssetClassTag.IG_CREDIT: "investment-grade corporate and sovereign credit spreads",
    AssetClassTag.HY_CREDIT: "high-yield bonds, leveraged loans",
    AssetClassTag.SOVEREIGN_DEBT: "government Treasuries and sovereign issuance",
    AssetClassTag.REITS: "real estate investment trusts, property income vehicles",
    AssetClassTag.PRIVATE_EQUITY: "LBO, buyout, venture, illiquid equity stakes",
    AssetClassTag.COMMODITIES: "energy, metals, agricultural futures and spot",
    AssetClassTag.FX: "foreign exchange rates, cross-currency basis",
    AssetClassTag.LISTED_DERIVATIVES: "exchange-traded options and futures",
    AssetClassTag.OTC_DERIVATIVES: "bilaterally cleared swaps and structured OTC",
    AssetClassTag.STRUCTURED_PRODUCTS: "ABS, CLO, CDO, tranches, securitization",
    AssetClassTag.MONEY_MARKETS: "MMFs, CP, short rates, funding",
    AssetClassTag.MUNICIPAL_BONDS: "tax-exempt municipal debt, GO and revenue bonds",
    AssetClassTag.CONVERTIBLES: "convertible bonds and convertible arbitrage",
    AssetClassTag.LOANS: "term loans, revolvers, syndicated lending",
}

_JUR_GLOSS: dict[JurisdictionTag, str] = {
    JurisdictionTag.US: "US GAAP, SEC, Fed/OCC, US federal and state law",
    JurisdictionTag.EU: "EU regulations, ECB, MiFID",
    JurisdictionTag.UK: "UK GAAP/IFRS UK, FCA, PRA",
    JurisdictionTag.HK: "Hong Kong SFC, HKEX",
    JurisdictionTag.SG: "Singapore MAS",
    JurisdictionTag.JP: "Japan FSA, Tokyo conventions",
    JurisdictionTag.CAYMAN: "Cayman funds, SPV domicile, offshore",
    JurisdictionTag.SUPRANATIONAL: "Basel Committee, IOSCO, IMF cross-border",
    JurisdictionTag.GLOBAL: "jurisdiction-agnostic institutional practice",
}

_USE_GLOSS: dict[UseCaseTag, str] = {
    UseCaseTag.LBO_VALUATION: "leveraged buyout models, sponsor returns, exit multiples",
    UseCaseTag.COVENANT_TESTING: "loan covenants, maintenance tests, cure periods",
    UseCaseTag.REGULATORY_CAPITAL: "CET1, leverage ratio, RWA, Pillar metrics",
    UseCaseTag.RESERVING: "insurance reserves, IBNR, actuarial liabilities",
    UseCaseTag.SELL_SIDE_RESEARCH: "equity research, price targets, comps",
    UseCaseTag.RATING_ASSESSMENT: "credit rating, migration, notching",
    UseCaseTag.PORTFOLIO_RISK: "fund risk budgets, factor exposures, drawdown",
    UseCaseTag.TAX_OPTIMIZATION: "after-tax returns, withholding, tax arbitrage",
    UseCaseTag.MA_DILIGENCE: "due diligence, synergy, purchase price allocation",
    UseCaseTag.STRESS_TESTING: "macro scenarios, CCAR-style, reverse stress tests",
    UseCaseTag.COMP_DESIGN: "executive compensation, performance vesting",
    UseCaseTag.AGENT_ANALYSIS: "automated agent financial analysis tasks",
}


def _all_enum_options() -> dict[str, dict[str, str]]:
    """Flat lookup: category → {enum_value: gloss} for prompt generation."""
    return {
        "capability_families": {m.value: _CAP_GLOSS[m] for m in CapabilityFamily},
        "asset_class_scope": {m.value: _ASSET_GLOSS[m] for m in AssetClassTag},
        "jurisdiction_scope": {m.value: _JUR_GLOSS[m] for m in JurisdictionTag},
        "use_case_scope": {m.value: _USE_GLOSS[m] for m in UseCaseTag},
    }


# ---------------------------------------------------------------------------
# Stage 1: Harvest from enrichment JSON
# ---------------------------------------------------------------------------

# Keyword → tag mappings mined from enrichment constraint types, economic_types,
# domain strings, and instrument_scope constraints.  Deterministic, no API cost.

_DOMAIN_CAP_MAP: dict[str, list[str]] = {
    "lending": ["lending"],
    "mortgage": ["lending"],
    "consumer": ["lending"],
    "banking": ["lending", "regulatory_compliance"],
    "credit risk": ["lending", "risk_management"],
    "derivatives": ["derivatives_pricing"],
    "option": ["derivatives_pricing"],
    "volatility": ["derivatives_pricing", "risk_management"],
    "equity valuation": ["capital_markets", "investment_banking"],
    "asset pricing": ["capital_markets"],
    "fixed income": ["capital_markets"],
    "bond": ["capital_markets"],
    "accounting": ["accounting"],
    "financial statement": ["accounting"],
    "ratio": ["accounting"],
    "portfolio": ["wealth_management", "risk_management"],
    "risk": ["risk_management"],
    "var": ["risk_management"],
    "stress": ["risk_management", "stress_testing"],
    "basel": ["regulatory_compliance"],
    "capital adequacy": ["regulatory_compliance"],
    "rwa": ["regulatory_compliance"],
    "solvency": ["regulatory_compliance"],
    "actuarial": ["regulatory_compliance"],
    "insurance": ["regulatory_compliance"],
    "real estate": ["investment_banking", "lending"],
    "project finance": ["investment_banking", "lending"],
    "m&a": ["investment_banking"],
    "lbo": ["investment_banking"],
    "private equity": ["investment_banking"],
    "technical analysis": ["capital_markets"],
    "econometrics": ["capital_markets"],
    "time series": ["capital_markets"],
    "commodity": ["capital_markets"],
    "fx": ["capital_markets"],
    "structured": ["capital_markets"],
    "securitization": ["capital_markets"],
}

_DOMAIN_ASSET_MAP: dict[str, list[str]] = {
    "equity": ["public_equities"],
    "stock": ["public_equities"],
    "bond": ["ig_credit", "sovereign_debt"],
    "credit": ["ig_credit", "hy_credit"],
    "high yield": ["hy_credit"],
    "leverage": ["hy_credit", "loans"],
    "sovereign": ["sovereign_debt"],
    "treasury": ["sovereign_debt"],
    "reit": ["reits"],
    "real estate": ["reits"],
    "private equity": ["private_equity"],
    "lbo": ["private_equity"],
    "commodity": ["commodities"],
    "energy": ["commodities"],
    "fx": ["fx"],
    "currency": ["fx"],
    "exchange rate": ["fx"],
    "option": ["listed_derivatives", "otc_derivatives"],
    "futures": ["listed_derivatives"],
    "swap": ["otc_derivatives"],
    "swaption": ["otc_derivatives"],
    "abs": ["structured_products"],
    "clo": ["structured_products"],
    "cdo": ["structured_products"],
    "tranche": ["structured_products"],
    "securitiz": ["structured_products"],
    "money market": ["money_markets"],
    "commercial paper": ["money_markets"],
    "municipal": ["municipal_bonds"],
    "convertible": ["convertibles"],
    "loan": ["loans"],
    "mortgage": ["loans"],
    "amortiz": ["loans"],
}


@dataclass
class HarvestedTags:
    """Deterministic tags mined from enrichment + IR fields."""

    capability_families: set[str] = field(default_factory=set)
    asset_class_scope: set[str] = field(default_factory=set)
    jurisdiction_scope: set[str] = field(default_factory=set)
    use_case_scope: set[str] = field(default_factory=set)
    evidence: list[str] = field(default_factory=list)


def _kw_match(text: str, mapping: dict[str, list[str]]) -> set[str]:
    low = text.lower()
    hits: set[str] = set()
    for kw, tags in mapping.items():
        if kw in low:
            hits.update(tags)
    return hits


def harvest_tags_from_enrichment(
    eq_ir: dict[str, Any],
    enrich_fn: dict[str, Any] | None,
) -> HarvestedTags:
    """Stage 1: deterministic tag extraction from IR + enrichment."""
    t = HarvestedTags()
    domain = str(eq_ir.get("domain", ""))
    sub = str(eq_ir.get("sub_domain", ""))
    desc = str(eq_ir.get("description", ""))
    formula = str(eq_ir.get("formula", ""))
    corpus = f"{domain} {sub} {desc} {formula}"

    t.capability_families.update(_kw_match(corpus, _DOMAIN_CAP_MAP))
    t.asset_class_scope.update(_kw_match(corpus, _DOMAIN_ASSET_MAP))

    if enrich_fn:
        ctx = str(enrich_fn.get("function_context", ""))
        corpus_e = f"{corpus} {ctx}"
        t.capability_families.update(_kw_match(corpus_e, _DOMAIN_CAP_MAP))
        t.asset_class_scope.update(_kw_match(corpus_e, _DOMAIN_ASSET_MAP))

        for c in enrich_fn.get("implicit_constraints", []):
            ctype = str(c.get("type", "")).lower()
            ctext = str(c.get("constraint", "")).lower()
            if ctype == "instrument_scope":
                t.asset_class_scope.update(_kw_match(ctext, _DOMAIN_ASSET_MAP))
                t.evidence.append(f"instrument_scope: {ctext[:120]}")
            if "jurisdiction" in ctext or "gaap" in ctext or "ifrs" in ctext:
                if "us gaap" in ctext or "sec " in ctext or "fed " in ctext:
                    t.jurisdiction_scope.add("us")
                if "ifrs" in ctext:
                    t.jurisdiction_scope.add("eu")
                    t.jurisdiction_scope.add("global")
                if "basel" in ctext:
                    t.jurisdiction_scope.add("supranational")
                t.evidence.append(f"constraint_jurisdiction: {ctext[:120]}")
            if "regulatory" in ctext or "capital adequacy" in ctext:
                t.use_case_scope.add("regulatory_capital")
            if "stress" in ctext:
                t.use_case_scope.add("stress_testing")
            if "covenant" in ctext:
                t.use_case_scope.add("covenant_testing")

        for p in enrich_fn.get("params", {}).values():
            etype = str(p.get("economic_type", "")).lower()
            stype = str(p.get("source_type", "")).lower()
            if etype in ("rate", "yield", "spread"):
                t.capability_families.add("capital_markets")
            if stype == "contractual":
                t.capability_families.add("lending")
            if stype == "regulatory":
                t.capability_families.add("regulatory_compliance")
                t.use_case_scope.add("regulatory_capital")

    if t.capability_families:
        t.evidence.append(f"harvest_cap: {sorted(t.capability_families)}")
    if t.asset_class_scope:
        t.evidence.append(f"harvest_asset: {sorted(t.asset_class_scope)}")
    return t


# ---------------------------------------------------------------------------
# Stage 2: Embedding pre-filter (reuse from previous version)
# ---------------------------------------------------------------------------

def _prototype_text(category: str, name: str, blurb: str) -> str:
    return (
        f"Ontology tag ({category}) `{name}`: {blurb}. "
        "Used to classify financial knowledge-graph nodes and RLVR scenarios."
    )


def ontology_prototype_specs() -> list[tuple[str, str, str]]:
    """(category, enum_value, text_for_embedding) for all NodeBase scope tags."""
    specs: list[tuple[str, str, str]] = []
    for m in CapabilityFamily:
        specs.append(("capability_families", m.value, _prototype_text("capability_family", m.value, _CAP_GLOSS[m])))
    for m in AssetClassTag:
        specs.append(("asset_class_scope", m.value, _prototype_text("asset_class", m.value, _ASSET_GLOSS[m])))
    for m in JurisdictionTag:
        specs.append(("jurisdiction_scope", m.value, _prototype_text("jurisdiction", m.value, _JUR_GLOSS[m])))
    for m in UseCaseTag:
        specs.append(("use_case_scope", m.value, _prototype_text("use_case", m.value, _USE_GLOSS[m])))
    return specs


def ir_layer_prototype_specs(layers: list[dict[str, Any]]) -> list[tuple[str, str, str]]:
    """One prototype per unique (domain, sub_domain) pair from the IR."""
    seen: set[tuple[str, str]] = set()
    specs: list[tuple[str, str, str]] = []
    for layer in layers:
        dom = str(layer.get("domain", "")).strip()
        sub = str(layer.get("sub_domain", "")).strip()
        if not dom and not sub:
            continue
        key = (dom, sub)
        if key in seen:
            continue
        seen.add(key)
        text = (
            f"Financial topic area (IR layer). Domain: {dom}. "
            f"Sub-domains and themes: {sub}. "
            "Identify equations and metrics that belong to this curriculum bucket."
        )
        specs.append(("ir_layer", f"{dom}|{sub}", QUERY_PREFIX + text))
    return specs


def build_equation_query_text(eq: dict[str, Any]) -> str:
    parts = [
        str(eq.get("human_name", "")),
        str(eq.get("description", "")),
        str(eq.get("formula", "")),
        str(eq.get("return_description", "")),
        f"Domain: {eq.get('domain', '')}. Sub-domain: {eq.get('sub_domain', '')}.",
    ]
    enrich = eq.get("enrichment")
    if isinstance(enrich, dict):
        fd = enrich.get("formal_definition")
        if fd:
            parts.append(str(fd))
    return QUERY_PREFIX + "\n".join(p for p in parts if p.strip())


def load_ir_equations(ir_path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    raw = json.loads(ir_path.read_text(encoding="utf-8"))
    return raw.get("equations", []), raw.get("layers", [])


def _embed_batch(api_key: str, texts: list[str]) -> list[list[float]]:
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    body = {"model": EMBED_MODEL, "input": texts}
    for attempt in range(3):
        try:
            with httpx.Client(timeout=120.0) as h:
                r = h.post(OPENROUTER_URL, headers=headers, json=body)
                r.raise_for_status()
            items = r.json().get("data") or []
            items.sort(key=lambda x: x.get("index", 0))
            vecs = [item["embedding"] for item in items]
            if len(vecs) != len(texts):
                raise RuntimeError(f"embedding count mismatch: {len(vecs)} vs {len(texts)}")
            return vecs
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2 ** (attempt + 1))
    return []  # unreachable


def embed_texts_batched(
    api_key: str,
    texts: list[str],
    log: Callable[[str], None] | None = None,
) -> list[list[float]]:
    out: list[list[float]] = []
    for i in range(0, len(texts), BATCH_SIZE):
        batch = texts[i : i + BATCH_SIZE]
        if log:
            log(f"  embedding {i + len(batch)}/{len(texts)}")
        out.extend(_embed_batch(api_key, batch))
    return out


@dataclass
class EmbedCandidate:
    """Per-category embedding-ranked candidate tags for one equation."""

    capability_families: list[tuple[str, float]] = field(default_factory=list)
    asset_class_scope: list[tuple[str, float]] = field(default_factory=list)
    jurisdiction_scope: list[tuple[str, float]] = field(default_factory=list)
    use_case_scope: list[tuple[str, float]] = field(default_factory=list)
    topical_relevance: list[dict[str, Any]] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Stage 3: LLM classification
# ---------------------------------------------------------------------------

_CLASSIFY_SYSTEM = """You are a financial ontology classifier for TRACER-KB.
Given an equation's metadata and a set of candidate tags per category,
select which tags ACTUALLY apply. Be conservative: only select tags where
there is clear semantic relevance. If unsure, do NOT include the tag.

For jurisdiction_scope: only tag jurisdictions if the equation or its
conventions are SPECIFIC to that jurisdiction. Most equations are "global"
unless they reference GAAP/IFRS/Basel/SEC/specific regulatory regimes.

For use_case_scope: only tag use cases where this equation would be a
CORE TOOL in that workflow, not tangentially related."""


def _build_classify_prompt(
    eq_ir: dict[str, Any],
    enrich_fn: dict[str, Any] | None,
    harvested: HarvestedTags,
    embed_cands: EmbedCandidate,
    all_options: dict[str, dict[str, str]],
) -> str:
    lines = [
        f"# Equation: {eq_ir.get('human_name', eq_ir.get('func_name', ''))}",
        f"**func_name:** {eq_ir.get('func_name', '')}",
        f"**domain:** {eq_ir.get('domain', '')}",
        f"**sub_domain:** {eq_ir.get('sub_domain', '')}",
        f"**description:** {eq_ir.get('description', '')}",
        f"**formula:** {eq_ir.get('formula', '')}",
    ]
    if enrich_fn:
        lines.append(f"**function_context:** {enrich_fn.get('function_context', '')[:500]}")
        constraints = enrich_fn.get("implicit_constraints", [])
        if constraints:
            c_summary = "; ".join(
                f"[{c.get('type','')}] {c.get('constraint','')[:100]}"
                for c in constraints[:5]
            )
            lines.append(f"**constraints:** {c_summary}")

    lines.append("\n## Candidate tags (from Stage 1 harvest + Stage 2 embedding)")
    lines.append("Select the tags that genuinely apply. Return ONLY valid enum values.\n")

    for cat in ["capability_families", "asset_class_scope", "jurisdiction_scope", "use_case_scope"]:
        lines.append(f"### {cat}")
        merged: dict[str, str] = {}
        for tag in getattr(harvested, cat, set()):
            merged[tag] = "harvest"
        for tag, score in getattr(embed_cands, cat, []):
            if tag in merged:
                merged[tag] = f"harvest+embed({score:.3f})"
            else:
                merged[tag] = f"embed({score:.3f})"
        if not merged:
            lines.append("  No candidates — you may add up to 2 from the full set if clearly relevant.")
        for tag, src in sorted(merged.items()):
            gloss = all_options.get(cat, {}).get(tag, "")
            lines.append(f"  - `{tag}` [{src}]: {gloss}")
        lines.append(f"  Full set: {', '.join(all_options.get(cat, {}).keys())}")
        lines.append("")

    lines.append("## Output format")
    lines.append("Return ONLY a JSON object with these exact keys:")
    lines.append('```json')
    lines.append('{')
    lines.append('  "capability_families": ["tag1", ...],')
    lines.append('  "asset_class_scope": ["tag1", ...],')
    lines.append('  "jurisdiction_scope": ["tag1", ...],')
    lines.append('  "use_case_scope": ["tag1", ...],')
    lines.append('  "confidence": "high" | "medium" | "low",')
    lines.append('  "reasoning": "1-2 sentence justification"')
    lines.append('}')
    lines.append('```')
    result = "\n".join(lines)
    # Truncate to ~6000 chars to stay within model input limits
    if len(result) > 6000:
        result = result[:5900] + "\n...(truncated)\nReturn the JSON object only."
    return result


def _call_gemini(api_key: str, prompt: str) -> dict[str, Any]:
    """Gemini Flash via OpenRouter for structured classification."""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/tracer-iii",
        "X-Title": "Tracer III Ontology Tagger",
    }
    combined = f"{_CLASSIFY_SYSTEM}\n\n{prompt}"
    body = {
        "model": GEMINI_MODEL,
        "messages": [
            {"role": "user", "content": combined},
        ],
        "temperature": 0.1,
        "max_tokens": 2048,
    }
    last_err: Exception | None = None
    for attempt in range(3):
        try:
            with httpx.Client(timeout=90.0) as h:
                r = h.post(OPENROUTER_CHAT_URL, headers=headers, json=body)
                if r.status_code >= 400:
                    err_body = r.text[:500]
                    raise RuntimeError(f"Gemini HTTP {r.status_code}: {err_body}")
            text = r.json()["choices"][0]["message"]["content"]
            return _parse_json_from_text(text)
        except Exception as exc:
            last_err = exc
            if attempt < 2:
                time.sleep(2 ** (attempt + 1))
    raise RuntimeError(f"Gemini classification failed after 3 attempts: {last_err}")


def _call_claude_arbiter(api_key: str, prompt: str, gemini_result: dict[str, Any]) -> dict[str, Any]:
    """Claude Opus reviews Gemini's classification for disagreement / low confidence."""
    arbiter_prompt = (
        f"{prompt}\n\n## Gemini's classification (review this):\n"
        f"```json\n{json.dumps(gemini_result, indent=2)}\n```\n\n"
        "Review Gemini's tags. If you agree, return the same JSON. "
        "If you disagree on any tag, return your corrected version "
        "with the same JSON schema. Add a 'corrections' field listing what you changed and why."
    )
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    body = {
        "model": CLAUDE_MODEL,
        "max_tokens": 1024,
        "temperature": 0.0,
        "system": _CLASSIFY_SYSTEM,
        "messages": [{"role": "user", "content": arbiter_prompt}],
    }
    for attempt in range(3):
        try:
            with httpx.Client(timeout=90.0) as h:
                r = h.post(ANTHROPIC_URL, headers=headers, json=body)
                r.raise_for_status()
            text = r.json()["content"][0]["text"]
            return _parse_json_from_text(text)
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2 ** (attempt + 1))
    return {}


def _parse_json_from_text(text: str) -> dict[str, Any]:
    text = text.strip()
    if "```" in text:
        blocks = re.findall(r"```(?:json)?\s*(.*?)```", text, re.DOTALL)
        if blocks:
            text = blocks[0].strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
    return {}


# ---------------------------------------------------------------------------
# Chunk loading (RAG evidence)
# ---------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class ChunkRow:
    chunk_id: str
    source: str
    pages_json: str
    text: str
    embedding: list[float]


def load_chunks_lancedb(lancedb_dir: Path) -> list[ChunkRow]:
    import lancedb  # noqa: PLC0415

    db = lancedb.connect(str(lancedb_dir))
    tables = db.list_tables()
    names = tables.tables if hasattr(tables, "tables") else list(tables)
    if "chunks" not in names:
        raise FileNotFoundError(f"no chunks table in {lancedb_dir}: {names}")
    rows = db.open_table("chunks").to_arrow().to_pylist()
    out: list[ChunkRow] = []
    for r in rows:
        emb = r.get("embedding")
        if emb is None:
            continue
        out.append(
            ChunkRow(
                chunk_id=str(r.get("chunk_id", "")),
                source=str(r.get("source", "")),
                pages_json=str(r.get("pages_json", "[]")),
                text=str(r.get("text", "")),
                embedding=[float(x) for x in emb],
            )
        )
    return out


def _slug_source(name: str) -> str:
    base = Path(name).stem if name else "unknown"
    s = base.lower()
    s = re.sub(r"[^a-z0-9]+", "_", s)
    return s.strip("_") or "unknown"


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------


def run_ontology_rag_pipeline(
    *,
    ir_path: Path,
    lancedb_dir: Path,
    enrichment_path: Path | None,
    constraint_graph_path: Path | None,
    out_path: Path,
    ontology_threshold: float,
    ir_layer_threshold: float,
    rag_top_k: int,
    embed_top_n: int,
    ir_layer_top_n: int,
    cache_dir: Path | None,
    llm_batch_size: int,
    skip_llm: bool,
    log_line: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    """Build node_rag_ontology_tags.json via three-stage pipeline."""
    log = log_line or (lambda _s: None)
    or_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not or_key:
        raise RuntimeError("OPENROUTER_API_KEY is required")
    anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "")

    try:
        import numpy as np  # noqa: PLC0415
    except ImportError as e:
        raise RuntimeError("pip install numpy") from e

    # --- Load data ---
    raw_ir = json.loads(ir_path.read_text(encoding="utf-8"))
    equations = raw_ir.get("equations", [])
    layers = raw_ir.get("layers", [])
    log(f"loaded {len(equations)} equations, {len(layers)} layers")

    enrich_fns: dict[str, Any] = {}
    if enrichment_path and enrichment_path.exists():
        enrich_fns = json.loads(enrichment_path.read_text(encoding="utf-8")).get("functions", {})
        log(f"loaded enrichment for {len(enrich_fns)} functions")

    chunk_rows = load_chunks_lancedb(lancedb_dir)
    log(f"loaded {len(chunk_rows)} RAG chunks")

    # --- Stage 2 prep: embed prototypes + equations ---
    on_specs = ontology_prototype_specs()
    layer_specs = ir_layer_prototype_specs(layers)
    proto_texts = [(QUERY_PREFIX + t) if not t.startswith("Instruct:") else t for _, _, t in on_specs]
    proto_texts.extend([t for _, _, t in layer_specs])

    cache_dir = cache_dir or (ir_path.parent / ".cache" / "rag_ontology")
    cache_dir.mkdir(parents=True, exist_ok=True)
    proto_cache = cache_dir / f"prototypes_{EMBED_MODEL.replace('/', '_')}.json"

    if proto_cache.exists():
        raw_c = json.loads(proto_cache.read_text(encoding="utf-8"))
        proto_vecs = raw_c["embeddings"]
        if len(proto_vecs) != len(proto_texts):
            log("prototype cache stale; re-embedding")
            proto_vecs = embed_texts_batched(or_key, proto_texts, log)
            proto_cache.write_text(json.dumps({"embeddings": proto_vecs, "model": EMBED_MODEL}), encoding="utf-8")
    else:
        proto_vecs = embed_texts_batched(or_key, proto_texts, log)
        proto_cache.write_text(json.dumps({"embeddings": proto_vecs, "model": EMBED_MODEL}), encoding="utf-8")

    n_on = len(on_specs)
    proto_mat = _l2_normalize_embedding_rows(proto_vecs)
    chunk_mat = _l2_normalize_embedding_rows([c.embedding for c in chunk_rows])

    eq_texts = [build_equation_query_text(eq) for eq in equations]
    eq_vecs = embed_texts_batched(or_key, eq_texts, log)
    eq_mat = _l2_normalize_embedding_rows(eq_vecs)

    # Some BLAS builds emit divide/overflow warnings on large GEMM even when inputs
    # are finite L2-normalized rows; similarity is still recovered via nan_to_num.
    with np.errstate(divide="ignore", over="ignore", invalid="ignore"):
        raw_ep = eq_mat @ proto_mat.T
        raw_ec = eq_mat @ chunk_mat.T
    sim_ep = np.nan_to_num(raw_ep, nan=0.0, posinf=0.0, neginf=0.0).tolist()
    sim_ec = np.nan_to_num(raw_ec, nan=0.0, posinf=0.0, neginf=0.0)

    all_options = _all_enum_options()
    equations_out: dict[str, Any] = {}
    chunk_by_id = {c.chunk_id: c for c in chunk_rows}

    # Classify each equation through three stages
    llm_queue: list[tuple[int, str, dict[str, Any], HarvestedTags, EmbedCandidate]] = []

    for ei, eq in enumerate(equations):
        fn = eq["func_name"]
        enrich_fn = enrich_fns.get(fn)

        # --- Stage 1: Harvest ---
        harvested = harvest_tags_from_enrichment(eq, enrich_fn)

        # --- Stage 2: Embed filter ---
        scores = sim_ep[ei]
        on_scores = scores[:n_on]
        layer_scores = scores[n_on:]

        embed_cands = EmbedCandidate()
        for idx, (cat, name, _) in enumerate(on_specs):
            s = on_scores[idx]
            if s >= ontology_threshold:
                getattr(embed_cands, cat).append((name, float(s)))
        for attr in ["capability_families", "asset_class_scope", "jurisdiction_scope", "use_case_scope"]:
            lst = getattr(embed_cands, attr)
            lst.sort(key=lambda x: x[1], reverse=True)
            setattr(embed_cands, attr, lst[:embed_top_n])

        topical: list[dict[str, Any]] = []
        ir_dom = str(eq.get("domain", ""))
        ir_sub = str(eq.get("sub_domain", ""))
        for idx, s in enumerate(layer_scores):
            if s >= ir_layer_threshold:
                lid = layer_specs[idx][1]
                dom, _, sub = lid.partition("|")
                if dom == ir_dom and sub == ir_sub:
                    continue
                topical.append({"domain": dom, "sub_domain": sub, "score": round(float(s), 4), "kind": "ir_layer"})
        topical.sort(key=lambda x: x["score"], reverse=True)
        topical = topical[:ir_layer_top_n]
        if ir_dom or ir_sub:
            topical.insert(0, {"domain": ir_dom, "sub_domain": ir_sub, "score": 1.0, "kind": "ir_primary"})
        embed_cands.topical_relevance = topical

        # RAG hits
        row_sims = sim_ec[ei]
        k = min(rag_top_k, row_sims.shape[0])
        if k > 0:
            top_idx = np.argpartition(-row_sims, min(k - 1, row_sims.shape[0] - 1))[:k]
            top_idx = top_idx[np.argsort(-row_sims[top_idx])]
        else:
            top_idx = np.array([], dtype=int)
        hits: list[dict[str, Any]] = []
        sources: set[str] = set()
        tag_slugs: set[str] = set()
        for ci in top_idx:
            c = chunk_rows[int(ci)]
            sc = float(row_sims[int(ci)])
            hits.append({"chunk_id": c.chunk_id, "score": round(sc, 4), "source": c.source, "pages_json": c.pages_json})
            if c.source:
                sources.add(c.source)
                tag_slugs.add(_slug_source(c.source))

        equations_out[fn] = {
            "ir_primary": {"domain": ir_dom, "sub_domain": ir_sub},
            "topical_relevance": topical,
            "rag": {"tags": sorted(tag_slugs), "sources": sorted(sources), "top_hits": hits},
            "_harvest": harvested,
            "_embed_cands": embed_cands,
        }
        llm_queue.append((ei, fn, eq, harvested, embed_cands))

    # --- Stage 3: LLM classification ---
    if skip_llm:
        log("LLM stage skipped (--skip-llm); using harvest+embed only")
        for _, fn, _, harvested, embed_cands in llm_queue:
            equations_out[fn]["ontology"] = {
                cat: [
                    {"tag": t, "score": 1.0, "source": "harvest"}
                    for t in sorted(getattr(harvested, cat, set()))
                ] + [
                    {"tag": t, "score": round(s, 4), "source": "embed"}
                    for t, s in getattr(embed_cands, cat, [])
                    if t not in getattr(harvested, cat, set())
                ]
                for cat in ["capability_families", "asset_class_scope", "jurisdiction_scope", "use_case_scope"]
            }
            equations_out[fn]["ontology"]["confidence"] = "embed_only"
            del equations_out[fn]["_harvest"]
            del equations_out[fn]["_embed_cands"]
    else:
        log(f"Stage 3: LLM classification for {len(llm_queue)} equations")
        for batch_start in range(0, len(llm_queue), llm_batch_size):
            batch = llm_queue[batch_start : batch_start + llm_batch_size]
            log(f"  LLM batch {batch_start + len(batch)}/{len(llm_queue)}")

            for _, fn, eq, harvested, embed_cands in batch:
                enrich_fn = enrich_fns.get(fn)
                prompt = _build_classify_prompt(eq, enrich_fn, harvested, embed_cands, all_options)

                gemini_result = _call_gemini(or_key, prompt)
                confidence = str(gemini_result.get("confidence", "medium")).lower()

                final_result = gemini_result
                arbiter_used = False

                if confidence in ("low", "medium") and anthropic_key:
                    final_result = _call_claude_arbiter(anthropic_key, prompt, gemini_result)
                    arbiter_used = True

                ontology_block: dict[str, Any] = {}
                for cat in ["capability_families", "asset_class_scope", "jurisdiction_scope", "use_case_scope"]:
                    valid_set = set(all_options.get(cat, {}).keys())
                    raw_tags = final_result.get(cat, [])
                    if isinstance(raw_tags, list):
                        confirmed = [t for t in raw_tags if t in valid_set]
                    else:
                        confirmed = []
                    tagged: list[dict[str, Any]] = []
                    for t in confirmed:
                        src = "llm"
                        if t in getattr(harvested, cat, set()):
                            src = "harvest+llm"
                        elif any(x[0] == t for x in getattr(embed_cands, cat, [])):
                            src = "embed+llm"
                        tagged.append({"tag": t, "source": src})
                    ontology_block[cat] = tagged

                ontology_block["confidence"] = final_result.get("confidence", confidence)
                ontology_block["reasoning"] = final_result.get("reasoning", "")
                ontology_block["arbiter_used"] = arbiter_used
                if arbiter_used:
                    ontology_block["corrections"] = final_result.get("corrections", "")

                equations_out[fn]["ontology"] = ontology_block
                del equations_out[fn]["_harvest"]
                del equations_out[fn]["_embed_cands"]

    # --- Parameter nodes ---
    params_out: dict[str, Any] = {}
    for pn in raw_ir.get("parameter_nodes", []):
        pk = str(pn.get("param_key", ""))
        parent_fn = str(pn.get("func_name", ""))
        if not pk or parent_fn not in equations_out:
            continue
        base = equations_out[parent_fn]
        ptext = " ".join([str(pn.get("param_name", "")), str(pn.get("definition", "")), str(pn.get("doc_desc", ""))]).lower()
        toks = set(re.findall(r"[a-z0-9_]{3,}", ptext))

        def _overlap(hit: dict[str, Any], _toks: set[str] = toks) -> float:
            ch = chunk_by_id.get(hit["chunk_id"])
            if not ch or not _toks:
                return 0.0
            ct = set(re.findall(r"[a-z0-9_]{3,}", ch.text.lower()))
            return len(_toks & ct) / max(1, len(_toks))

        rh = sorted(base["rag"]["top_hits"], key=_overlap, reverse=True)[:rag_top_k]
        params_out[pk] = {
            "equation_id": str(pn.get("equation_id", "")),
            "func_name": parent_fn,
            "ontology": base.get("ontology", {}),
            "topical_relevance": base.get("topical_relevance", []),
            "rag": {"tags": base["rag"]["tags"], "sources": sorted({h["source"] for h in rh if h.get("source")}), "top_hits": rh},
        }

    # --- Constraint nodes ---
    constraint_out: dict[str, Any] = {}
    constraint_source: str | None = None
    if constraint_graph_path and constraint_graph_path.exists():
        constraint_source = str(constraint_graph_path)
        cg = json.loads(constraint_graph_path.read_text(encoding="utf-8"))
        for node in cg.get("nodes", []):
            nid = str(node.get("id", ""))
            if not nid:
                continue
            prov: list[str] = []
            tags_acc: set[str] = set()
            sources_acc: set[str] = set()
            onto_acc: dict[str, list[dict[str, Any]]] = {
                "capability_families": [], "asset_class_scope": [], "jurisdiction_scope": [], "use_case_scope": [],
            }

            fn = str(node.get("func_name", ""))
            if fn and fn in equations_out:
                prov.append(f"eq:{fn}")
                e = equations_out[fn]
                for k in onto_acc:
                    onto_acc[k].extend(e.get("ontology", {}).get(k, []))
                tags_acc.update(e["rag"]["tags"])
                sources_acc.update(e["rag"]["sources"])

            pk = str(node.get("param_key", ""))
            if pk and pk in params_out:
                prov.append(f"param:{pk}")
                p = params_out[pk]
                for k in onto_acc:
                    onto_acc[k].extend(p.get("ontology", {}).get(k, []))
                tags_acc.update(p["rag"]["tags"])
                sources_acc.update(p["rag"]["sources"])

            def _dedupe(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
                best: dict[str, dict[str, Any]] = {}
                for r in rows:
                    t = r.get("tag", "")
                    if t not in best:
                        best[t] = dict(r)
                return sorted(best.values(), key=lambda x: x.get("tag", ""))

            constraint_out[nid] = {
                "node_type": node.get("node_type"),
                "provenance": prov,
                "ontology": {k: _dedupe(v) for k, v in onto_acc.items()},
                "rag": {"tags": sorted(tags_acc), "sources": sorted(sources_acc)},
            }

    # --- Final output ---
    doc: dict[str, Any] = {
        "metadata": {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "pipeline": "three_stage: harvest → embed → llm",
            "source_ir": str(ir_path),
            "source_enrichment": str(enrichment_path) if enrichment_path else None,
            "source_constraint_graph": constraint_source,
            "lancedb_dir": str(lancedb_dir),
            "embedding_model": EMBED_MODEL,
            "llm_primary": GEMINI_MODEL,
            "llm_arbiter": CLAUDE_MODEL,
            "ontology_enum_module": "tracer_kb.graph.enums",
            "knowledge_agent_docs": "docs/knowledge-agent/README.md",
            "thresholds": {"ontology_embed": ontology_threshold, "ir_layer": ir_layer_threshold},
            "rag_top_k": rag_top_k,
        },
        "equations": equations_out,
        "parameters": params_out,
        "constraint_nodes": constraint_out,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log(f"wrote {out_path} ({len(equations_out)} equations, {len(params_out)} params, {len(constraint_out)} constraint nodes)")
    return doc
