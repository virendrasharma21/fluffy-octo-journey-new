"""Route TRACER-style work to the right math layer and list concrete tools."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from tracer_iii.pure_math_stack.registry import (
    PURE_MATH_SYNTHESIS,
    Layer,
    ToolEntry,
    TOOLS,
)


class TracerMathWorkflow(str, Enum):
    """High-level buckets aligned with how TRACER uses math."""

    EXPLORE_ALGORITHMS = "explore_algorithms"
    FORMAL_STRUCTURE = "formal_structure"
    FORMAL_PROOF = "formal_proof"
    SYMBOLIC_VERIFY = "symbolic_verify"
    KNOWLEDGE_QUERY = "knowledge_query"
    EVAL_STATISTICS = "eval_statistics"
    CONVEX_OR_CONSTRAINED_OPT = "convex_or_constrained_opt"
    SPECTRAL_PDE_ODE = "spectral_pde_ode"
    GRAPHS_AND_NETWORKS = "graphs_and_networks"
    RIGOROUS_BOUNDS = "rigorous_bounds"
    QUASI_MC_INTEGRATION = "quasi_mc_integration"
    DOCS_AND_ONTOLOGY_MATH = "docs_and_ontology_math"
    CONTROL_OR_SIGNAL = "control_or_signal"
    TENSOR_DECOMP = "tensor_decomp"


@dataclass(frozen=True, slots=True)
class OrchestrationResult:
    """Primary layers to use first, supporting layers, and the relevant tool rows."""

    workflow: TracerMathWorkflow
    primary_layers: list[Layer]
    supporting_layers: list[Layer]
    tools: list[ToolEntry]
    synthesis: str = PURE_MATH_SYNTHESIS


@dataclass(frozen=True, slots=True)
class _LayerFilter:
    """If subsystems is None, include every catalogued tool for that layer."""

    layer: Layer
    subsystems: frozenset[str] | None


_WORKFLOW_SPECS: dict[TracerMathWorkflow, tuple[list[Layer], list[Layer], tuple[_LayerFilter, ...]]] = {
    TracerMathWorkflow.EXPLORE_ALGORITHMS: (
        [Layer.JULIA],
        [Layer.WOLFRAM, Layer.R, Layer.PYTHON, Layer.RUST, Layer.GO],
        (
            _LayerFilter(Layer.JULIA, None),
            _LayerFilter(
                Layer.WOLFRAM,
                frozenset({"exploration", "interaction", "ecosystem"}),
            ),
            _LayerFilter(Layer.R, frozenset({"base_stats", "numerical_practical"})),
            _LayerFilter(
                Layer.PYTHON,
                frozenset({"core_numeric", "autodiff", "acceleration"}),
            ),
            _LayerFilter(Layer.RUST, frozenset({"linalg", "optimization"})),
            _LayerFilter(
                Layer.GO,
                frozenset({"gonum_core", "gonum_opt", "gonum_floats"}),
            ),
        ),
    ),
    TracerMathWorkflow.FORMAL_STRUCTURE: (
        [Layer.JULIA, Layer.LEAN],
        [Layer.WOLFRAM, Layer.PYTHON],
        (
            _LayerFilter(Layer.JULIA, frozenset({"oscar_stack", "category_theory"})),
            _LayerFilter(
                Layer.LEAN,
                frozenset({"platform", "mathlib", "automation", "stdlib_lean", "docs"}),
            ),
            _LayerFilter(Layer.WOLFRAM, frozenset({"rewriting", "algebra"})),
            _LayerFilter(Layer.PYTHON, frozenset({"formal_smt"})),
        ),
    ),
    TracerMathWorkflow.FORMAL_PROOF: (
        [Layer.LEAN],
        [Layer.PYTHON, Layer.WOLFRAM],
        (
            _LayerFilter(Layer.LEAN, None),
            _LayerFilter(Layer.PYTHON, frozenset({"formal_smt"})),
            _LayerFilter(Layer.WOLFRAM, frozenset({"symbolic_core", "compilation"})),
        ),
    ),
    TracerMathWorkflow.SYMBOLIC_VERIFY: (
        [Layer.WOLFRAM],
        [Layer.JULIA, Layer.MATLAB, Layer.PYTHON],
        (
            _LayerFilter(
                Layer.WOLFRAM,
                frozenset({"symbolic_core", "special_functions", "algebra", "compilation"}),
            ),
            _LayerFilter(Layer.MATLAB, frozenset({"symbolic"})),
            _LayerFilter(Layer.JULIA, frozenset({"rigorous_numerics", "series"})),
            _LayerFilter(Layer.PYTHON, frozenset({"symbolic"})),
        ),
    ),
    TracerMathWorkflow.KNOWLEDGE_QUERY: (
        [Layer.WOLFRAM],
        [Layer.R],
        (
            _LayerFilter(Layer.WOLFRAM, frozenset({"knowledge", "curated_data"})),
            _LayerFilter(Layer.R, frozenset({"classical_stats"})),
        ),
    ),
    TracerMathWorkflow.EVAL_STATISTICS: (
        [Layer.R],
        [Layer.JULIA, Layer.PYTHON, Layer.RUST, Layer.GO],
        (
            _LayerFilter(
                Layer.R,
                frozenset(
                    {
                        "base_stats",
                        "classical_stats",
                        "spatial_stats",
                        "optimization",
                        "graphs",
                        "arbitrary_precision_float",
                    }
                ),
            ),
            _LayerFilter(Layer.PYTHON, frozenset({"stats"})),
            _LayerFilter(Layer.RUST, frozenset({"stats"})),
            _LayerFilter(Layer.GO, frozenset({"gonum_stats"})),
        ),
    ),
    TracerMathWorkflow.CONVEX_OR_CONSTRAINED_OPT: (
        [Layer.JULIA, Layer.MATLAB],
        [Layer.R, Layer.WOLFRAM, Layer.PYTHON, Layer.RUST],
        (
            _LayerFilter(Layer.JULIA, frozenset({"convex_optimization"})),
            _LayerFilter(
                Layer.MATLAB,
                frozenset(
                    {
                        "optimization",
                        "global_optimization",
                        "convex_modeling",
                        "optimization_extended",
                    }
                ),
            ),
            _LayerFilter(Layer.R, frozenset({"optimization"})),
            _LayerFilter(Layer.WOLFRAM, frozenset({"symbolic_core"})),
            _LayerFilter(Layer.PYTHON, frozenset({"optimization"})),
            _LayerFilter(Layer.RUST, frozenset({"optimization"})),
        ),
    ),
    TracerMathWorkflow.SPECTRAL_PDE_ODE: (
        [Layer.JULIA],
        [Layer.MATLAB, Layer.PYTHON],
        (
            _LayerFilter(Layer.JULIA, frozenset({"spectral_methods"})),
            _LayerFilter(Layer.MATLAB, frozenset({"spectral"})),
            _LayerFilter(Layer.PYTHON, frozenset({"core_numeric"})),
        ),
    ),
    TracerMathWorkflow.GRAPHS_AND_NETWORKS: (
        [Layer.WOLFRAM, Layer.R],
        [Layer.JULIA, Layer.MATLAB, Layer.PYTHON, Layer.RUST, Layer.GO],
        (
            _LayerFilter(Layer.WOLFRAM, frozenset({"graphs"})),
            _LayerFilter(Layer.R, frozenset({"graphs"})),
            _LayerFilter(Layer.MATLAB, frozenset({"graphs"})),
            _LayerFilter(Layer.JULIA, frozenset({"combinatorics"})),
            _LayerFilter(Layer.PYTHON, frozenset({"graphs"})),
            _LayerFilter(Layer.RUST, frozenset({"graphs"})),
            _LayerFilter(Layer.GO, frozenset({"gonum_graph"})),
        ),
    ),
    TracerMathWorkflow.RIGOROUS_BOUNDS: (
        [Layer.JULIA],
        [Layer.R, Layer.PYTHON, Layer.RUST],
        (
            _LayerFilter(Layer.JULIA, frozenset({"rigorous_numerics"})),
            _LayerFilter(
                Layer.R,
                frozenset({"arbitrary_precision_float", "arbitrary_precision_int"}),
            ),
            _LayerFilter(Layer.PYTHON, frozenset({"uncertainty"})),
            _LayerFilter(Layer.RUST, frozenset({"numbers"})),
        ),
    ),
    TracerMathWorkflow.QUASI_MC_INTEGRATION: (
        [Layer.JULIA],
        [Layer.R, Layer.PYTHON],
        (
            _LayerFilter(Layer.JULIA, frozenset({"quasi_monte_carlo"})),
            _LayerFilter(Layer.R, frozenset({"numerical_practical"})),
            _LayerFilter(Layer.PYTHON, frozenset({"quasi_monte_carlo"})),
        ),
    ),
    TracerMathWorkflow.DOCS_AND_ONTOLOGY_MATH: (
        [Layer.MATHML],
        [Layer.WOLFRAM],
        (
            _LayerFilter(Layer.MATHML, None),
            _LayerFilter(Layer.WOLFRAM, frozenset({"interaction"})),
        ),
    ),
    TracerMathWorkflow.CONTROL_OR_SIGNAL: (
        [Layer.MATLAB],
        [Layer.JULIA, Layer.PYTHON],
        (
            _LayerFilter(Layer.MATLAB, None),
            _LayerFilter(Layer.JULIA, frozenset({"convex_optimization", "spectral_methods"})),
            _LayerFilter(Layer.PYTHON, frozenset({"core_numeric", "acceleration"})),
        ),
    ),
    TracerMathWorkflow.TENSOR_DECOMP: (
        [Layer.MATLAB],
        [Layer.JULIA, Layer.PYTHON],
        (
            _LayerFilter(Layer.MATLAB, frozenset({"tensors"})),
            _LayerFilter(Layer.JULIA, frozenset({"combinatorics"})),
            _LayerFilter(Layer.PYTHON, frozenset({"autodiff"})),
        ),
    ),
}


def _collect_tools(filters: tuple[_LayerFilter, ...]) -> list[ToolEntry]:
    out: list[ToolEntry] = []
    for lf in filters:
        for t in TOOLS:
            if t.layer is not lf.layer:
                continue
            if lf.subsystems is not None and t.subsystem not in lf.subsystems:
                continue
            out.append(t)
    out.sort(key=lambda x: (x.layer.value, x.subsystem, x.name))
    return out


def orchestrate(workflow: TracerMathWorkflow) -> OrchestrationResult:
    """Return layered guidance and the catalogued tools that match the workflow."""
    primary, supporting, filters = _WORKFLOW_SPECS[workflow]
    return OrchestrationResult(
        workflow=workflow,
        primary_layers=list(primary),
        supporting_layers=list(supporting),
        tools=_collect_tools(filters),
    )


def default_tracer_roundtrip() -> list[OrchestrationResult]:
    """A typical pipeline: explore → verify → evaluate → publish (documentation)."""
    return [
        orchestrate(TracerMathWorkflow.EXPLORE_ALGORITHMS),
        orchestrate(TracerMathWorkflow.SYMBOLIC_VERIFY),
        orchestrate(TracerMathWorkflow.EVAL_STATISTICS),
        orchestrate(TracerMathWorkflow.DOCS_AND_ONTOLOGY_MATH),
    ]


__all__ = [
    "OrchestrationResult",
    "TracerMathWorkflow",
    "default_tracer_roundtrip",
    "orchestrate",
    "PURE_MATH_SYNTHESIS",
]
