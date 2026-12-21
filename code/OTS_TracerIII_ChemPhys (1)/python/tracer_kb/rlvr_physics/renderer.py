"""Compound sequential prompt rendering with scenario-grounded narrative.

Produces prompts that read like a real financial analyst's work assignment:
entity-specific context, exhibit-referenced questions, and progressive
dependency between sub-questions.
"""

from __future__ import annotations

from typing import Any

from .types import (
    Exhibit,
    ExhibitSet,
    GroundTruth,
    InputSet,
    RenderedCase,
    Rubric,
    SliceBundle,
    WorldState,
)

__all__ = ["CompoundSequentialRenderer"]

_REGIME_CONTEXT: dict[str, str] = {
    "normal": "Current market conditions are stable with moderate growth expectations.",
    "bull": "Markets are in a sustained bull phase with strong risk appetite and elevated valuations.",
    "bear": "Markets are under significant selling pressure with rising risk premia and widening spreads.",
    "crisis": "A financial stress event is underway. Liquidity is impaired and counterparty risk is elevated.",
    "recovery": "Markets are recovering from a downturn. Spreads are tightening but uncertainty remains.",
    "low_vol": "Implied and realized volatility are at cyclical lows. Carry strategies dominate.",
    "high_vol": "Volatility is elevated across asset classes. Hedging costs are high.",
}

_JURISDICTION_NOTE: dict[str, str] = {
    "US": "US GAAP reporting standards apply unless stated otherwise.",
    "UK": "UK regulatory framework and FCA guidelines apply.",
    "EU": "EU capital markets regulations (MiFID II / CRR) apply.",
    "Japan": "Japanese Financial Services Agency (JFSA) standards apply.",
    "Switzerland": "FINMA regulatory framework applies.",
    "Global": "International standards (IFRS) apply where not otherwise specified.",
}


class CompoundSequentialRenderer:
    """Renders scenario-grounded compound sequential prompts."""

    def render(
        self,
        slc: SliceBundle,
        inputs: InputSet,
        gt: GroundTruth,
        rubric: Rubric,
        graph: Any,
        exhibits: ExhibitSet | None = None,
        world: WorldState | None = None,
    ) -> RenderedCase:
        context_sections: dict[str, str] = {}
        sub_questions: list[str] = []
        stated_constraints: list[str] = []
        stressors: list[str] = []
        exhibit_tuple: tuple[Exhibit, ...] = ()

        domains: set[str] = set()
        for eq_id in slc.eq_ids:
            eq_data = graph.node_data(eq_id)
            for d in eq_data.get("domain", []):
                domains.add(d)
        context_sections["domain"] = ", ".join(sorted(domains))

        for eq_id in slc.eq_ids:
            eq_data = graph.node_data(eq_id)
            for ov in eq_data.get("overlays", []):
                if ov.get("visibility") == "stated" and ov.get("constraint_text"):
                    stated_constraints.append(ov["constraint_text"])

        order = gt.execution_order

        exhibit_lookup: dict[str, str] = {}
        if exhibits:
            exhibit_lookup = dict(exhibits.value_locations)

        if exhibits and exhibits.exhibits:
            exhibit_tuple = exhibits.exhibits
            prompt = _render_document_grounded(
                order, graph, exhibit_tuple, stated_constraints,
                sub_questions, world, exhibit_lookup,
            )
        else:
            prompt = _render_bare(
                order, graph, inputs, stated_constraints, sub_questions, world,
            )

        return RenderedCase(
            prompt=prompt,
            context_sections=context_sections,
            exhibits=exhibit_tuple,
            sub_questions=tuple(sub_questions),
            stated_constraints=tuple(stated_constraints),
            stressors_applied=tuple(stressors),
        )


def _render_document_grounded(
    order: tuple[str, ...],
    graph: Any,
    exhibit_tuple: tuple[Exhibit, ...],
    stated_constraints: list[str],
    sub_questions: list[str],
    world: WorldState | None,
    exhibit_lookup: dict[str, str],
) -> str:
    parts: list[str] = []

    parts.append(_scenario_preamble(world))
    parts.append("")

    for ex in exhibit_tuple:
        parts.append(f"--- {ex.exhibit_id}: {ex.title} ---")
        parts.append(ex.content)

    if stated_constraints:
        parts.append("--- Important Conventions & Constraints ---")
        for j, sc in enumerate(stated_constraints[:8], 1):
            parts.append(f"  {j}. {sc}")
        if len(stated_constraints) > 8:
            parts.append(f"  (... and {len(stated_constraints) - 8} additional constraints)")
        parts.append("")

    parts.append("━" * 68)
    parts.append("QUESTIONS — Answer each in order. Show your reasoning and calculations.")
    parts.append("━" * 68)
    parts.append("")

    from .ground_truth import routed_links
    _links = routed_links(graph, order)
    _order_index = {e: idx for idx, e in enumerate(order)}
    for i, eq_id in enumerate(order, 1):
        eq_data = graph.node_data(eq_id)
        name = eq_data.get("human_name", eq_data.get("func_name", eq_id))
        desc = _extract_description(eq_data)

        input_vars = eq_data.get("input_variables", [])
        relevant_exhibits = _find_relevant_exhibits(input_vars, exhibit_lookup)

        deps = _links.get(eq_id, [])
        earlier_dep = any(_order_index.get(src, 10**9) < (i - 1) for src, _, *_c in deps)
        if i == 1 or not earlier_dep:
            # No genuine data-flow into this step -> do NOT claim a prior-answer
            # dependency (CR-6 / C5-3): parallel / shared-input sub-question.
            exhibit_ref = f" (refer to {relevant_exhibits})" if relevant_exhibits else ""
            q = (
                f"Q{i}. Using the data provided{exhibit_ref}, compute the "
                f"**{name}**.\n"
                f"    {_brief_hint(desc)}"
            )
        else:
            exhibit_ref = f" and {relevant_exhibits}" if relevant_exhibits else ""
            q = (
                f"Q{i}. Using your earlier result(s){exhibit_ref}, compute the "
                f"**{name}**.\n"
                f"    {_brief_hint(desc)}"
            )
        sub_questions.append(q)
        parts.append(q)
        parts.append("")

    return "\n".join(parts)


def _render_bare(
    order: tuple[str, ...],
    graph: Any,
    inputs: InputSet,
    stated_constraints: list[str],
    sub_questions: list[str],
    world: WorldState | None,
) -> str:
    parts: list[str] = []

    parts.append(_scenario_preamble(world))
    parts.append("")
    parts.append("--- Given Values ---")
    parts.append("")

    for pk, val in sorted(inputs.values.items()):
        display = pk.replace("_", " ").title()
        if isinstance(val, list):
            mean = sum(val) / len(val) if val else 0
            parts.append(f"  • {display}: [{len(val)} observations, mean={mean:.4f}]")
        else:
            parts.append(f"  • {display}: {val}")

    parts.append("")

    if stated_constraints:
        parts.append("--- Important Conventions ---")
        for j, sc in enumerate(stated_constraints[:6], 1):
            parts.append(f"  {j}. {sc}")
        parts.append("")

    parts.append("━" * 60)
    parts.append("QUESTIONS — Answer each in order. Show your calculations.")
    parts.append("━" * 60)
    parts.append("")

    from .ground_truth import routed_links
    _links = routed_links(graph, order)
    _order_index = {e: idx for idx, e in enumerate(order)}
    for i, eq_id in enumerate(order, 1):
        eq_data = graph.node_data(eq_id)
        name = eq_data.get("human_name", eq_data.get("func_name", eq_id))
        desc = _extract_description(eq_data)

        deps = _links.get(eq_id, [])
        earlier_dep = any(_order_index.get(src, 10**9) < (i - 1) for src, _, *_c in deps)
        if i == 1 or not earlier_dep:
            q = (
                f"Q{i}. Compute the **{name}** from the given values.\n"
                f"    {_brief_hint(desc)}"
            )
        else:
            q = (
                f"Q{i}. Using your earlier result(s), compute the **{name}**.\n"
                f"    {_brief_hint(desc)}"
            )
        sub_questions.append(q)
        parts.append(q)
        parts.append("")

    return "\n".join(parts)


def _scenario_preamble(world: WorldState | None) -> str:
    if world is None:
        return (
            "You are a senior financial analyst. Review the following materials "
            "carefully, then answer each question in sequence. Show all work."
        )
    regime_ctx = _REGIME_CONTEXT.get(world.regime, "")
    jur_note = _JURISDICTION_NOTE.get(world.jurisdiction, "")
    return (
        f"You are a senior financial analyst advising a {world.entity_type} "
        f"client in {world.jurisdiction}. {regime_ctx}\n\n"
        f"{jur_note} All values are in {world.currency} unless stated otherwise. "
        f"Time horizon: {world.time_horizon}.\n\n"
        f"Review the following materials carefully, then answer each question "
        f"in sequence. Show all reasoning and intermediate calculations."
    )


def _find_relevant_exhibits(
    input_vars: list[dict], exhibit_lookup: dict[str, str],
) -> str:
    exhibit_ids: set[str] = set()
    for iv in input_vars:
        vid = iv.get("variable_id", "")
        if vid in exhibit_lookup:
            exhibit_ids.add(exhibit_lookup[vid])
    if not exhibit_ids:
        return ""
    return ", ".join(sorted(exhibit_ids))


def _extract_description(eq_data: dict) -> str:
    desc = eq_data.get("description") or {}
    if isinstance(desc, dict):
        return desc.get("text", "")
    if isinstance(desc, str):
        return desc
    return ""


def _brief_hint(desc: str) -> str:
    if not desc:
        return ""
    first = desc.split(".")[0].strip()
    if len(first) > 150:
        first = first[:147] + "..."
    return first + "." if first else ""
