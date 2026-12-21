from __future__ import annotations

from tracer_kb.rlvr_physics.types import RubricItem


class ConstraintMiner:
    """Extract implicit constraints, edge cases, and overlays from DKG."""

    def mine(
        self,
        eq_ids: list[str],
        graph,
        gt_by_eq: dict[str, float],
    ) -> tuple[list[RubricItem], list[str]]:
        """Returns (rubric_items, hidden_constraints)."""
        items: list[RubricItem] = []
        hidden: list[str] = []
        counter = 0

        for eq_id in eq_ids:
            try:
                eq = graph.node_data(eq_id)
            except KeyError:
                continue

            cats = tuple(
                c.get("category", "") for c in eq.get("category_assignments", [])
            )
            gt_val = gt_by_eq.get(eq_id)

            if gt_val is not None:
                counter += 1
                items.append(
                    RubricItem(
                        item_id=f"gt_{counter:03d}",
                        equation_id=eq_id,
                        check_type="formula",
                        description=f"Correct output for {eq.get('human_name', eq_id)}",
                        expected=gt_val,
                        tolerance=1e-4,
                        visibility="stated",
                        d_c_weight=1.0,
                        categories=cats,
                        source_constraint_id=None,
                    )
                )

            for ic in eq.get("implicit_constraints", []):
                counter += 1
                vis = "never_stated" if ic.get("never_stated") else "implicit"
                items.append(
                    RubricItem(
                        item_id=f"ic_{counter:03d}",
                        equation_id=eq_id,
                        check_type="formula",
                        description=ic.get("constraint", ""),
                        expected=True,
                        tolerance=0.0,
                        visibility=vis,
                        d_c_weight=0.3 if ic.get("binding") == "hard" else 0.15,
                        categories=cats,
                        source_constraint_id=ic.get("constraint_id"),
                    )
                )
                if ic.get("never_stated"):
                    hidden.append(ic.get("constraint", ""))

            for ec in eq.get("edge_cases", []):
                counter += 1
                items.append(
                    RubricItem(
                        item_id=f"ec_{counter:03d}",
                        equation_id=eq_id,
                        check_type="categorical",
                        description=ec.get("condition_natural", ""),
                        expected=None,
                        tolerance=0.0,
                        visibility=ec.get("visibility", "implicit"),
                        d_c_weight=ec.get("d_c_weight", 0.2),
                        categories=cats,
                        source_constraint_id=ec.get("case_id"),
                    )
                )

            for ov in eq.get("overlays", []):
                if ov.get("verification") == "llm_judge" and ov.get("judge_rubric"):
                    counter += 1
                    items.append(
                        RubricItem(
                            item_id=f"ov_{counter:03d}",
                            equation_id=eq_id,
                            check_type="llm_judge",
                            description=ov["judge_rubric"],
                            expected=True,
                            tolerance=0.0,
                            visibility=ov.get("visibility", "stated"),
                            d_c_weight=ov.get("d_c_weight", 0.2),
                            categories=cats,
                            source_constraint_id=ov.get("overlay_id"),
                        )
                    )

        return items, hidden
