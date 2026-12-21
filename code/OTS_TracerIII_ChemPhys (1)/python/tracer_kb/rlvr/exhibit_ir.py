"""Typed intermediate representation for exhibit documents.

The IR is compiled from DKG variable metadata before rendering into
human-facing text.  This separation keeps realism while preserving
control over what values appear where and in what format.
"""

from __future__ import annotations

from typing import Any

from .types import ExhibitSlot, ExhibitIR, InputSet, SliceBundle, WorldState

__all__ = ["compile_exhibit_ir"]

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

_ENTITY_PREFIXES = ("Apex", "Meridian", "Vanguard", "Summit", "Horizon", "Atlas", "Pinnacle", "Northstar")
_ENTITY_SUFFIXES: dict[str, list[str]] = {
    "corporation": ["Industries Inc.", "Corporation", "Holdings Ltd."],
    "bank": ["National Bank N.A.", "Financial Group", "Bancorp"],
    "insurance_co": ["Insurance Holdings", "Assurance Group", "Re Ltd."],
    "fund": ["Capital Partners LP", "Investment Fund", "Asset Management LLC"],
    "sovereign": ["Sovereign Wealth Fund", "Government Investment Corp."],
    "sme": ["Technologies Ltd.", "Services Co.", "Trading LLC"],
}


def compile_exhibit_ir(
    slc: SliceBundle,
    inputs: InputSet,
    graph: Any,
    world: WorldState,
    noise_level: float = 0.5,
) -> list[ExhibitIR]:
    """Plan which documents are needed and what value slots each contains.

    Groups leaf variables by inferred document type, allocates distractor
    slots from confusable_with entries when noise_level > 0.3, and produces
    one :class:`ExhibitIR` per document.
    """
    import random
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
        pk = _resolve_pk(slc, graph, var_id)
        if pk and pk in inputs.values:
            doc_groups.setdefault(doc_type, []).append(
                (var_id, pk, inputs.values[pk], var_data)
            )

    entity = _fake_entity(world, rng)
    quarter = rng.randint(1, 4)
    year = rng.choice([2023, 2024, 2025])
    period = f"For the {'year' if quarter == 4 else 'quarter'} ended {'Dec 31' if quarter == 4 else f'Q{quarter}'}, {year}"

    ir_list: list[ExhibitIR] = []
    counter = 0

    for doc_type, entries in sorted(doc_groups.items()):
        counter += 1
        exhibit_id = f"Exhibit {chr(64 + counter)}"
        title = _DOC_TITLES.get(doc_type, "Data Extract")

        slots: list[ExhibitSlot] = []
        for var_id, pk, value, var_data in entries:
            econ = var_data.get("economic_type", "")
            fmt = _display_format(econ, world.notation_convention)
            scalar_val = (sum(value) / len(value) if value else 0.0) if isinstance(value, list) else value
            slots.append(ExhibitSlot(
                var_id=var_id,
                param_key=pk,
                value=scalar_val,
                display_format=fmt,
                is_distractor=False,
            ))

            if noise_level > 0.3:
                for conf in (var_data.get("confusable_with") or [])[:1]:
                    noise_val = round(scalar_val * rng.uniform(0.85, 1.2), 4)
                    conf_name = conf.get("variable_id", "unknown")
                    slots.append(ExhibitSlot(
                        var_id=conf_name,
                        param_key=conf_name.split(":")[-1].replace("-", "_"),
                        value=noise_val,
                        display_format=fmt,
                        is_distractor=True,
                    ))

        ir_list.append(ExhibitIR(
            exhibit_id=exhibit_id,
            document_type=doc_type,
            title=title,
            entity_name=entity,
            date_label=period,
            sections=(doc_type,),
            value_slots=tuple(slots),
            formatting_notes=f"Currency: {world.currency}; Accounting: {world.accounting_basis}",
        ))

    return ir_list


def _resolve_pk(slc: SliceBundle, graph: Any, var_id: str) -> str | None:
    for eq_id in slc.eq_ids:
        try:
            eq_data = graph.node_data(eq_id)
        except KeyError:
            continue
        for iv in eq_data.get("input_variables", []):
            if iv.get("variable_id") == var_id and iv.get("param_key"):
                return iv["param_key"]
    return None


def _fake_entity(world: WorldState, rng: Any) -> str:
    suffix_list = _ENTITY_SUFFIXES.get(world.entity_type, ["Group International"])
    return f"{rng.choice(_ENTITY_PREFIXES)} {rng.choice(suffix_list)}"


def _display_format(econ: str, notation: str) -> str:
    if econ in ("rate", "weight", "volatility"):
        if notation == "basis_points":
            return "bps"
        return "percent"
    if econ in ("price", "currency"):
        return "currency"
    if econ == "count":
        return "integer"
    if econ == "time":
        return "years"
    return "decimal"
