"""Cross-validate GT using Python re-execution (and Julia when available)."""

from __future__ import annotations

from tracer_kb.rlvr_physics.cross_validate import cross_validate_case


class CrossValidator:
    """Cross-validate GT using Python re-execution (and Julia when available)."""

    def validate(self, case_dict: dict, graph) -> tuple[bool, list[str]]:
        """Returns (all_pass, list_of_issues)."""
        result = cross_validate_case(case_dict, graph)
        issues: list[str] = []
        for step in result.steps:
            if not step.agreement:
                issues.append(
                    f"{step.func_name}: py={step.python_output} julia={step.julia_output} "
                    f"diff={step.rel_diff} err={step.julia_error}"
                )
        return result.all_agree, issues
