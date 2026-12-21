"""Performance characterization via pytest-benchmark (not comparative CI gates)."""

from __future__ import annotations

import pytest

from tracer_iii.pure_math_stack.orchestrate import TracerMathWorkflow, orchestrate

pytestmark = pytest.mark.performance


def test_benchmark_orchestrate_eval_statistics(benchmark) -> None:
    benchmark(orchestrate, TracerMathWorkflow.EVAL_STATISTICS)
