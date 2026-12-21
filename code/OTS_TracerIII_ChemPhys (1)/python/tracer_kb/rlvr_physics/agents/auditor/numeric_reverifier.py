from __future__ import annotations

import math

from tracer_kb.rlvr_physics.executor import DKGExecutor


class NumericReverifier:
    """Re-execute every GT step from scratch."""

    def __init__(self):
        self._engine = DKGExecutor()

    def reverify(self, gt_steps: list[dict], graph) -> tuple[bool, list[str]]:
        issues: list[str] = []
        for step in gt_steps:
            if step.get("status") != "ok" or step.get("output") is None:
                continue
            eq_id = step["equation_id"]
            try:
                eq_data = graph.node_data(eq_id)
                fn = self._engine.compile_equation(eq_data)
                result = self._engine.execute(fn, step["inputs_used"])
                expected = step["output"]
                if math.isnan(expected) or math.isinf(expected):
                    continue
                if abs(expected) > 1e-10:
                    rel = abs(result - expected) / abs(expected)
                    if rel > 1e-6:
                        issues.append(f"{eq_id}: expected {expected}, got {result}, rel_diff={rel}")
                elif abs(result - expected) > 1e-6:
                    issues.append(f"{eq_id}: expected {expected}, got {result}")
            except Exception as e:
                issues.append(f"{eq_id}: reverification error: {e}")
        return len(issues) == 0, issues
