"""Ground truth computation via topological equation execution.

Alias mapping: when equation A produces output for variable X, only
downstream param_keys whose variable_id matches X receive the value.
This prevents degenerate chains where a ratio overwrites unrelated
inputs (e.g., CET1 ratio overwriting both jurisdiction_buffer_rate
and rwa in a downstream equation).
"""

from __future__ import annotations

from typing import Any

from .executor import DKGExecutor
from .types import GroundTruth, InputSet, SliceBundle, StepResult

__all__ = ["compute_ground_truth"]


def compute_ground_truth(
    slice_bundle: SliceBundle,
    inputs: InputSet,
    graph: object,
    engine: DKGExecutor | None = None,
) -> GroundTruth:
    if engine is None:
        engine = DKGExecutor()

    order = graph.topological_order(list(slice_bundle.eq_ids))

    working: dict[str, float | list[float]] = dict(inputs.values)
    steps: list[StepResult] = []

    # Build COMPLETE alias map with TWO strategies:
    # 1. Exact variable_id match (var:ebit -> param_keys referencing var:ebit)
    # 2. Feeds-into edge match: if eq:A feeds_out_to eq:B, then eq:A's output
    #    should propagate to ALL of eq:B's input param_keys that could receive it
    var_id_to_all_param_keys: dict[str, set[str]] = {}
    for eq_id in order:
        eq_data = graph.node_data(eq_id)
        for iv in eq_data.get("input_variables", []):
            vid = iv.get("variable_id", "")
            pk = iv.get("param_key", "")
            if vid and pk:
                var_id_to_all_param_keys.setdefault(vid, set()).add(pk)

    # Build feeds_into map: for each equation, which downstream equations does it feed?
    # When eq:A feeds eq:B, eq:A's output propagates to eq:B's first unmatched input
    eq_feeds_to: dict[str, list[str]] = {}
    for eq_id in order:
        eq_data = graph.node_data(eq_id)
        for downstream in eq_data.get("feeds_out_to", []):
            if downstream in set(order):
                eq_feeds_to.setdefault(eq_id, []).append(downstream)

    # Build reverse map: for each downstream eq, which upstream eqs feed it?
    # Map upstream output var_id -> downstream input param_keys
    # ONLY when the downstream input's variable_id matches the upstream output.
    for eq_id in order:
        eq_data = graph.node_data(eq_id)
        out_var = (eq_data.get("output_variable") or {}).get("variable_id", "")
        if not out_var:
            continue
        for downstream_eq_id in eq_feeds_to.get(eq_id, []):
            try:
                downstream_eq = graph.node_data(downstream_eq_id)
            except KeyError:
                continue
            for iv in downstream_eq.get("input_variables", []):
                pk = iv.get("param_key", "")
                iv_var_id = iv.get("variable_id", "")
                # Only route the output to param_keys that reference the
                # same variable — prevents CET1 ratio from being injected
                # into unrelated inputs like jurisdiction_buffer_rate or rwa.
                if pk and iv_var_id == out_var:
                    var_id_to_all_param_keys.setdefault(out_var, set()).add(pk)

    for eq_id in order:
        eq_data = graph.node_data(eq_id)
        func_name = eq_data.get("func_name", eq_id)

        eq_inputs: dict[str, Any] = {}
        missing: list[str] = []
        for iv in eq_data.get("input_variables", []):
            pk = iv.get("param_key", "")
            if not pk:
                continue
            if pk in working:
                eq_inputs[pk] = working[pk]
            else:
                missing.append(pk)

        if missing:
            steps.append(StepResult(
                equation_id=eq_id, func_name=func_name,
                inputs_used=eq_inputs, output=None,
                status="skipped", error=f"missing inputs: {missing}",
                tolerance=1e-6,
            ))
            continue

        try:
            fn = engine.compile_equation(eq_data)
            result, raw_intermediates = engine.execute_with_intermediates(fn, eq_inputs)

            steps.append(StepResult(
                equation_id=eq_id, func_name=func_name,
                inputs_used=eq_inputs, output=result,
                intermediates=raw_intermediates or None,
                status="ok", error=None, tolerance=1e-6,
            ))

            # Propagate output to ALL aliases of this variable
            out_var = (eq_data.get("output_variable") or {}).get("variable_id", "")
            if out_var:
                # Method 1: all param_keys that reference this variable_id
                for alias_pk in var_id_to_all_param_keys.get(out_var, set()):
                    working[alias_pk] = result

                # Method 2: slugified variable name as fallback
                slug = out_var.split(":")[-1].replace("-", "_") if ":" in out_var else out_var
                working[slug] = result

                # Method 3: the func_name itself (some equations reference by function name)
                working[func_name] = result

        except Exception as exc:
            steps.append(StepResult(
                equation_id=eq_id, func_name=func_name,
                inputs_used=eq_inputs, output=None,
                status="failed", error=str(exc), tolerance=1e-6,
            ))

    return GroundTruth(steps=tuple(steps), execution_order=tuple(order))
