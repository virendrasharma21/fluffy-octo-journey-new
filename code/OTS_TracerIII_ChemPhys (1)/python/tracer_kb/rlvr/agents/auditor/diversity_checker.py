from __future__ import annotations


class DiversityChecker:
    """Check overlap with existing cases in the battery."""

    def check(self, case_eq_ids: set[str], existing_cases: list[set[str]], max_overlap: float = 0.5) -> tuple[bool, list[str]]:
        issues: list[str] = []
        for i, existing in enumerate(existing_cases):
            overlap = len(case_eq_ids & existing) / max(len(case_eq_ids), 1)
            if overlap > max_overlap:
                issues.append(f"Case overlaps {overlap:.0%} with existing case {i}")
        return len(issues) == 0, issues
