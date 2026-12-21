from __future__ import annotations

from tracer_kb.rlvr_physics.types import RubricItem


class BinaryCloser:
    """Ensure every prompt-stated constraint has a binary rubric item."""

    def close(
        self,
        stated_constraints: list[str],
        existing_items: list[RubricItem],
    ) -> tuple[list[RubricItem], bool]:
        """Returns (additional_items, all_closed)."""
        existing_descs = {item.description.lower()[:50] for item in existing_items}
        new_items: list[RubricItem] = []
        counter = len(existing_items)

        for constraint in stated_constraints:
            snippet = constraint.lower()[:50]
            if snippet not in existing_descs:
                counter += 1
                new_items.append(
                    RubricItem(
                        item_id=f"bc_{counter:03d}",
                        equation_id=None,
                        check_type="llm_judge",
                        description=f"Did the model satisfy: {constraint}",
                        expected=True,
                        tolerance=0.0,
                        visibility="stated",
                        d_c_weight=0.2,
                        categories=("content_quality_domain_knowledge",),
                        source_constraint_id=None,
                    )
                )

        all_closed = len(new_items) == 0
        return new_items, all_closed
