"""Orchestrated pure-math stack for TRACER: Julia, Wolfram, R, MATLAB, MathML."""

from tracer_iii.pure_math_stack.orchestrate import (
    OrchestrationResult,
    TracerMathWorkflow,
    default_tracer_roundtrip,
    orchestrate,
)
from tracer_iii.pure_math_stack.registry import (
    PURE_MATH_SYNTHESIS,
    Layer,
    ToolEntry,
    TOOLS,
    all_subsystems,
    tools_for_layer,
    tools_for_subsystem,
)

__all__ = [
    "PURE_MATH_SYNTHESIS",
    "Layer",
    "ToolEntry",
    "TOOLS",
    "all_subsystems",
    "tools_for_layer",
    "tools_for_subsystem",
    "OrchestrationResult",
    "TracerMathWorkflow",
    "orchestrate",
    "default_tracer_roundtrip",
]
