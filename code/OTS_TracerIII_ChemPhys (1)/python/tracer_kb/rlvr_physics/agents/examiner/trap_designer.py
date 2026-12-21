from __future__ import annotations

from tracer_kb.rlvr_physics.types import RubricItem
from ..consensus import call_single_model, MODELS
from ..prompts import TRAP_DESIGNER_SYSTEM


class TrapDesigner:
    """Design confusable/convention/boundary traps."""

    def design_traps(
        self,
        eq_ids: list[str],
        graph,
        exhibits_content: str,
    ) -> tuple[list[RubricItem], list[str]]:
        """Returns (trap_rubric_items, trap_descriptions)."""
        items: list[RubricItem] = []
        descriptions: list[str] = []
        counter = 0
        seen_pairs: set[tuple[str, str]] = set()

        for eq_id in eq_ids:
            try:
                eq = graph.node_data(eq_id)
            except KeyError:
                continue
            for iv in eq.get("input_variables", []):
                vid = iv.get("variable_id", "")
                try:
                    var = graph.node_data(vid)
                except KeyError:
                    continue
                for conf in var.get("confusable_with", []):
                    conf_vid = conf.get("variable_id", "")
                    pair = (min(vid, conf_vid), max(vid, conf_vid))
                    if pair in seen_pairs:
                        continue
                    seen_pairs.add(pair)

                    counter += 1
                    distinction = conf.get("distinction", "")
                    items.append(
                        RubricItem(
                            item_id=f"trap_{counter:03d}",
                            equation_id=eq_id,
                            check_type="extraction",
                            description=(
                                f"Used correct variable {vid} not confusable "
                                f"{conf_vid}: {distinction}"
                            ),
                            expected=None,
                            tolerance=1e-4,
                            visibility="never_stated",
                            d_c_weight=0.4,
                            categories=("content_quality_domain_knowledge",),
                            source_constraint_id=None,
                        )
                    )
                    descriptions.append(
                        f"Trap: {vid} vs {conf_vid} — {distinction}"
                    )

        if eq_ids:
            try:
                chain_names: list[str] = []
                for eq_id in eq_ids[:6]:
                    try:
                        eq = graph.node_data(eq_id)
                        chain_names.append(eq.get("human_name", eq_id))
                    except KeyError:
                        chain_names.append(eq_id)
                prompt = (
                    f"Chain: {' → '.join(chain_names)}\n\n"
                    "Design 2-3 adversarial traps."
                )
                result = call_single_model(
                    MODELS["claude"],
                    TRAP_DESIGNER_SYSTEM,
                    prompt,
                    max_tokens=800,
                )
                if result.get("text"):
                    descriptions.append(f"LLM traps: {result['text'][:300]}")
            except Exception:
                pass

        return items, descriptions
