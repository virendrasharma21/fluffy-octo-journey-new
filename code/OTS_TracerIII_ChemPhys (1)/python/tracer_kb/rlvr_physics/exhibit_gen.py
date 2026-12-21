"""Synthetic document generation using template-based exhibit IR.

Produces realistic financial exhibits that embed fabricated input values
within plausible institutional context, complete with headers, source
attribution, accounting-period framing, and governed noise.
"""

from __future__ import annotations

import json
import logging
import os
import random
import re
from typing import Any

import httpx

from .types import Exhibit, ExhibitSet, GroundTruth, InputSet, SliceBundle, WorldState

log = logging.getLogger(__name__)

__all__ = ["TemplateExhibitGenerator"]

_SOURCE_TO_DOC: dict[str, str] = {
    "market": "market_data",
    "market_observable": "market_data",
    "contractual": "term_sheet",
    "derived": "analyst_report",
    "assumed": "assumptions_memo",
    "institutional": "regulatory_filing",
    "temporal": "time_series",
}

_DOC_TITLES: dict[str, str] = {
    "market_data": "Market Data Summary",
    "term_sheet": "Transaction Term Sheet",
    "analyst_report": "Equity Research Note",
    "assumptions_memo": "Modeling Assumptions & Key Inputs",
    "regulatory_filing": "Regulatory Filing Extract",
    "time_series": "Historical Data Table",
    "financial_statement": "Financial Statements (Audited)",
}

_CURRENCY_SYMBOLS: dict[str, str] = {
    "USD": "$", "EUR": "€", "GBP": "£", "JPY": "¥", "CHF": "CHF ",
}

_FILLER_BY_DOC: dict[str, list[str]] = {
    "financial_statement": [
        "Goodwill & Intangible Assets", "Deferred Tax Liability",
        "Accumulated Other Comprehensive Income", "Treasury Stock",
        "Minority Interest", "Pension Obligation",
        "Long-term Debt (non-current)", "Accrued Liabilities",
    ],
    "market_data": [
        "52-Week High", "52-Week Low", "Avg. Daily Volume (3M)",
        "Market Cap", "Beta (5Y)", "Dividend Yield (TTM)",
        "P/E (TTM)", "EV/EBITDA",
    ],
    "term_sheet": [
        "Facility Size", "Maturity Date", "Commitment Fee",
        "Lead Arranger", "Governing Law", "Financial Covenants",
        "Prepayment Premium", "Security Package",
    ],
    "analyst_report": [
        "Consensus EPS (FY+1)", "Revenue Estimate (FY+1)",
        "Target Price", "Rating", "Upside/Downside",
        "Peer Group Median P/E", "Sector Beta",
    ],
    "assumptions_memo": [
        "Terminal Growth Rate", "Tax Shield Assumption",
        "Working Capital % of Revenue", "Capex % of Revenue",
        "Debt/Equity Target", "Marginal Tax Rate",
        "Risk Premium Assumption", "Country Risk Premium",
    ],
}


class TemplateExhibitGenerator:
    """Deterministic exhibit generation with realistic institutional formatting."""

    def generate(
        self,
        slc: SliceBundle,
        inputs: InputSet,
        gt: GroundTruth,
        graph: Any,
        world: WorldState,
        noise_level: float = 0.5,
    ) -> ExhibitSet:
        rng = random.Random(world.seed + 7)

        leaf_vars = graph.leaf_variables(slc.eq_ids)
        doc_groups: dict[str, list[tuple[str, str, float, dict]]] = {}

        for var_id in sorted(leaf_vars):
            try:
                var_data = graph.node_data(var_id)
            except KeyError:
                continue

            source_type = var_data.get("source_type", "other")
            doc_type = _SOURCE_TO_DOC.get(source_type, "financial_statement")
            param_key = _resolve_param_key(slc, graph, var_id)
            if param_key and param_key in inputs.values:
                doc_groups.setdefault(doc_type, []).append(
                    (var_id, param_key, inputs.values[param_key], var_data)
                )

        entity = _fake_entity(world, rng)
        currency_sym = _CURRENCY_SYMBOLS.get(world.currency, "$")
        quarter = rng.randint(1, 4)
        year = rng.choice([2023, 2024, 2025])
        period_label = f"For the {'year' if quarter == 4 else 'quarter'} ended {'Dec 31' if quarter == 4 else f'Q{quarter}'}, {year}"

        exhibits: list[Exhibit] = []
        value_locations: dict[str, str] = {}
        exhibit_counter = 0

        for doc_type, var_entries in sorted(doc_groups.items()):
            exhibit_counter += 1
            exhibit_id = f"Exhibit {chr(64 + exhibit_counter)}"
            title = _DOC_TITLES.get(doc_type, "Data Extract")

            lines = _build_header(title, entity, period_label, world, doc_type, rng)
            embedded: dict[str, float | str] = {}
            noise: dict[str, float | str] = {}

            for var_id, pk, value, var_data in var_entries:
                display_name = var_data.get("canonical_name", pk.replace("_", " ").title())
                econ_type = var_data.get("economic_type", "")
                unit = var_data.get("unit", "")

                # Categorical (string) values
                if isinstance(value, str):
                    lines.append(f"  {display_name:<45s} {value:>18s}")
                    value_locations[var_id] = exhibit_id
                    if noise_level > 0.3:
                        allowed = inputs.source_ranges.get(pk)
                        if isinstance(allowed, list):
                            others = [v for v in allowed if v != value]
                            if others:
                                conf_val = rng.choice(others)
                                noise[pk + "_confuser"] = conf_val
                                lines.append(f"  {'(Also referenced)':<45s} {conf_val:>18s}")
                    continue

                # Array values (return series etc.) get a summary line
                scalar_val: float
                if isinstance(value, list):
                    scalar_val = sum(value) / len(value) if value else 0.0
                    formatted = _format_value(scalar_val, econ_type, unit, currency_sym)
                    formatted += f"  ({len(value)} obs.)"
                else:
                    scalar_val = value
                    formatted = _format_value(value, econ_type, unit, currency_sym)
                lines.append(f"  {display_name:<45s} {formatted:>18s}")
                embedded[pk] = scalar_val
                value_locations[var_id] = exhibit_id

                if noise_level > 0.3:
                    for conf in (var_data.get("confusable_with") or [])[:1]:
                        noise_val = round(scalar_val * rng.uniform(0.85, 1.2), 4)
                        conf_name = (
                            conf.get("variable_id", "")
                            .split(":")[-1]
                            .replace("-", " ")
                            .title()
                        )
                        distinction = conf.get("distinction", "")
                        noise[conf_name] = noise_val
                        lines.append(
                            f"  {conf_name:<45s} "
                            f"{_format_value(noise_val, econ_type, unit, currency_sym):>18s}"
                        )
                        if distinction and noise_level > 0.6:
                            lines.append(f"    Note: {distinction[:80]}")

            if noise_level > 0.4:
                fillers = _FILLER_BY_DOC.get(doc_type, _FILLER_BY_DOC["financial_statement"])
                n_filler = rng.randint(2, min(5, len(fillers)))
                chosen_labels = rng.sample(fillers, n_filler)
                filler_vals = _generate_filler_values(
                    chosen_labels, doc_type, currency_sym, inputs, gt,
                )
                lines.append("")
                for label in chosen_labels:
                    fake_val = filler_vals.get(label, _random_filler_value(rng, label, currency_sym))
                    noise[label] = fake_val
                    lines.append(f"  {label:<45s} {str(fake_val):>18s}")

            lines.extend(_build_footer(entity, doc_type, period_label, world, rng))

            exhibits.append(
                Exhibit(
                    exhibit_id=exhibit_id,
                    document_type=doc_type,
                    title=title,
                    content="\n".join(lines),
                    embedded_values=embedded,
                    noise_values=noise,
                    formatting_notes=f"Currency: {world.currency}; Period: {period_label}",
                )
            )

        return ExhibitSet(
            exhibits=tuple(exhibits),
            value_locations=value_locations,
            noise_budget=noise_level,
            extraction_difficulty=min(1.0, noise_level + 0.1 * len(exhibits)),
        )


def _build_header(
    title: str, entity: str, period: str, world: WorldState,
    doc_type: str, rng: random.Random,
) -> list[str]:
    width = 68
    lines = [
        "┌" + "─" * width + "┐",
        f"│{'':>{width}}│",
        f"│  {title:^{width - 4}}  │",
        f"│  {entity:^{width - 4}}  │",
        f"│  {period:^{width - 4}}  │",
    ]
    if doc_type == "financial_statement":
        basis = f"Prepared under {world.accounting_basis}"
        lines.append(f"│  {basis:^{width - 4}}  │")
    if doc_type in ("regulatory_filing",):
        reg_note = f"Filed in {world.jurisdiction}"
        lines.append(f"│  {reg_note:^{width - 4}}  │")
    lines.extend([
        f"│{'':>{width}}│",
        "├" + "─" * width + "┤",
        "",
    ])
    if doc_type == "financial_statement":
        lines.append(f"  {'Item':<45s} {'Amount':>18s}")
        lines.append(f"  {'─' * 45}  {'─' * 18}")
    elif doc_type == "market_data":
        lines.append(f"  {'Metric':<45s} {'Value':>18s}")
        lines.append(f"  {'─' * 45}  {'─' * 18}")
    elif doc_type == "term_sheet":
        lines.append(f"  {'Term':<45s} {'Detail':>18s}")
        lines.append(f"  {'─' * 45}  {'─' * 18}")
    else:
        lines.append(f"  {'Parameter':<45s} {'Value':>18s}")
        lines.append(f"  {'─' * 45}  {'─' * 18}")
    return lines


def _build_footer(
    entity: str, doc_type: str, period: str, world: WorldState,
    rng: random.Random,
) -> list[str]:
    lines = [""]
    if doc_type == "financial_statement":
        lines.append(f"  The accompanying notes are an integral part of these statements.")
        lines.append(f"  Auditor: {rng.choice(['Deloitte', 'PwC', 'EY', 'KPMG'])} LLP")
    elif doc_type == "market_data":
        lines.append(f"  Source: {rng.choice(['Bloomberg Terminal', 'Refinitiv Eikon', 'FactSet', 'S&P Capital IQ'])}")
        lines.append(f"  Data as of close, {period.split(', ')[-1]}.")
    elif doc_type == "term_sheet":
        lines.append(f"  This term sheet is indicative only and does not constitute a binding offer.")
        lines.append(f"  Arranging Bank: {rng.choice(['J.P. Morgan', 'Goldman Sachs', 'Morgan Stanley', 'Citi'])}")
    elif doc_type == "analyst_report":
        analyst = rng.choice(["Chen, W.", "Nakamura, H.", "Patel, A.", "Schneider, K.", "Williams, J."])
        lines.append(f"  Analyst: {analyst} | {rng.choice(['Buy', 'Hold', 'Overweight', 'Neutral'])}")
        lines.append(f"  This report is for informational purposes only.")
    else:
        lines.append(f"  Source: {entity} internal modeling, {period}")

    lines.extend([
        "",
        "└" + "─" * 68 + "┘",
        "",
    ])
    return lines


def _resolve_param_key(slc: SliceBundle, graph: Any, var_id: str) -> str | None:
    for eq_id in slc.eq_ids:
        try:
            eq_data = graph.node_data(eq_id)
        except KeyError:
            continue
        for iv in eq_data.get("input_variables", []):
            if iv.get("variable_id") == var_id and iv.get("param_key"):
                return iv["param_key"]
    return None


def _fake_entity(world: WorldState, rng: random.Random) -> str:
    prefixes = ["Apex", "Meridian", "Vanguard", "Summit", "Horizon", "Atlas", "Pinnacle", "Northstar"]
    suffixes: dict[str, list[str]] = {
        "corporation": ["Industries Inc.", "Corporation", "Holdings Ltd.", "Enterprises PLC"],
        "bank": ["National Bank N.A.", "Financial Group", "Bancorp", "Credit Corp."],
        "insurance_co": ["Insurance Holdings", "Assurance Group", "Re Ltd."],
        "fund": ["Capital Partners LP", "Investment Fund", "Asset Management LLC"],
        "sovereign": ["Sovereign Wealth Fund", "Government Investment Corp."],
        "sme": ["Technologies Ltd.", "Services Co.", "Trading LLC"],
    }
    suffix_list = suffixes.get(world.entity_type, ["Group International"])
    return f"{rng.choice(prefixes)} {rng.choice(suffix_list)}"


def _format_value(value: float, econ_type: str, unit: str, currency_sym: str) -> str:
    if econ_type in ("rate", "weight", "volatility"):
        return f"{value * 100:.2f}%"
    if econ_type == "count":
        return f"{int(value):,}"
    if econ_type in ("price", "currency"):
        if abs(value) >= 1_000_000:
            return f"{currency_sym}{value / 1_000_000:,.1f}M"
        return f"{currency_sym}{value:,.2f}"
    if econ_type == "time":
        return f"{value:.2f} years"
    if abs(value) >= 1_000_000:
        return f"{currency_sym}{value / 1_000_000:,.1f}M"
    if abs(value) >= 1_000:
        return f"{currency_sym}{value:,.0f}"
    return f"{value:,.4f}"


def _random_filler_value(rng: random.Random, label: str, currency_sym: str) -> str:
    """Fallback filler when LLM is unavailable."""
    if any(kw in label.lower() for kw in ("rate", "yield", "beta", "margin", "%")):
        return f"{rng.uniform(0.5, 15.0):.2f}%"
    if "date" in label.lower():
        return rng.choice(["2025-06-30", "2026-12-31", "2027-03-15", "2028-09-01"])
    if "law" in label.lower():
        return rng.choice(["New York", "English", "Delaware", "Swiss"])
    if "rating" in label.lower():
        return rng.choice(["AAA", "AA+", "A-", "BBB+", "BB", "B+"])
    if any(kw in label.lower() for kw in ("arranger", "agent")):
        return rng.choice(["JPMorgan", "Goldman Sachs", "Citi", "BofA Securities"])
    if "covenants" in label.lower():
        return rng.choice(["Debt/EBITDA < 4.0x", "Interest Coverage > 3.0x", "Min. Equity 30%"])
    if "security" in label.lower():
        return rng.choice(["Senior Secured", "Senior Unsecured", "Subordinated"])
    val = rng.uniform(100_000, 50_000_000)
    if val >= 1_000_000:
        return f"{currency_sym}{val / 1_000_000:.1f}M"
    return f"{currency_sym}{val:,.0f}"


# ---------------------------------------------------------------------------
# LLM-based filler generation
# ---------------------------------------------------------------------------

def _generate_filler_values(
    labels: list[str],
    doc_type: str,
    currency_sym: str,
    inputs: InputSet,
    gt: GroundTruth,
) -> dict[str, str | float]:
    """Use LLM to generate plausible filler values, excluding real inputs/GT."""
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    openrouter_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key and not openrouter_key:
        return {}

    # Build exclusion list from inputs and GT
    exclude: list[str] = []
    for k, v in inputs.values.items():
        exclude.append(f"{k} = {v}")
    for step in gt.steps:
        if step.output is not None:
            exclude.append(f"{step.func_name} output = {step.output}")

    prompt = (
        f"Generate plausible realistic values for these fields in a {doc_type} document.\n"
        f"Currency: {currency_sym}\n\n"
        f"Fields:\n"
    )
    for label in labels:
        prompt += f"- {label}\n"
    prompt += (
        f"\nIMPORTANT: Do NOT use any of these actual values from the case:\n"
    )
    for ex in exclude:
        prompt += f"  {ex}\n"
    prompt += (
        "\nReturn a JSON object mapping each field name to a plausible value "
        "(string for text fields, number for numeric fields).\n"
        "Values must look realistic for the document type. "
        "Numeric values should be raw numbers, not formatted strings."
    )

    system = (
        "You are a financial document generator. Return ONLY valid JSON. "
        "Values must be realistic for institutional financial documents."
    )

    try:
        if api_key:
            text = _filler_call_anthropic(api_key, system, prompt)
        else:
            text = _filler_call_openrouter(openrouter_key, system, prompt)
        raw = _filler_extract_json(text)
        if isinstance(raw, dict):
            return raw
    except Exception as e:
        log.warning("LLM filler generation failed: %s", e)
    return {}


def _filler_call_anthropic(api_key: str, system: str, prompt: str) -> str:
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": "claude-haiku-4-5-20251001",
                "max_tokens": 64000,
                "temperature": 0.7,
                "system": system,
                "messages": [{"role": "user", "content": prompt}],
            },
        )
    data = resp.json()
    if "error" in data:
        raise ValueError(data["error"].get("message", str(data["error"])))
    return data["content"][0]["text"]


def _filler_call_openrouter(api_key: str, system: str, prompt: str) -> str:
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "google/gemini-2.5-flash",
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt},
                ],
                "max_tokens": 64000,
                "temperature": 0.7,
            },
        )
    data = resp.json()
    if "error" in data:
        raise ValueError(data["error"].get("message", str(data["error"])))
    return data["choices"][0]["message"]["content"]


def _filler_extract_json(text: str) -> Any:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```\w*\n?", "", text)
        text = re.sub(r"\n?```$", "", text)
    return json.loads(text)
