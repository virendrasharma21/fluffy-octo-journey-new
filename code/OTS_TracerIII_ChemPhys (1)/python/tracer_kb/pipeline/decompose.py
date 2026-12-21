"""DKG variable decomposition — populates ``components``, ``decomposition_depth``,
``fully_expanded_atomics``, ``cycles``, and ``produced_by`` for composite variables.

Implements docs/spec/dkg-pipeline.md §6 and domain-knowledge-graph-spec §7.

Algorithm
---------

1. Build two indices from the DKG equations:

   - ``var_to_producing_eqs``: variable_id → list of equation_ids that emit it
     as ``output_variable``.
   - ``eq_to_input_vars``: equation_id → ordered list of input variable_ids.

2. A *composite* variable is one that appears as ``output_variable`` on at
   least one equation. All other variables are *atomic* (leaves of the
   decomposition tree).

3. For each composite variable ``V``, traverse ``OUTPUT_OF → equation →
   INPUT_TO → variables`` recursively, recording:

   - ``components``: the direct input variables of V's producing
     equation(s), in first-seen order.
   - ``decomposition_depth``: longest path (in recursion levels) from V
     down to any reachable atomic. V's own level is 0; direct-input-only
     composites have depth 1.
   - ``fully_expanded_atomics``: all atomic descendants, in first-seen
     traversal order (deterministic).
   - ``cycles``: any cycle encountered is recorded as an arrow-joined
     path and broken at the repeated node.
   - ``produced_by``: ``[{"equation_id": ..., "method": "computed"}]``
     rebuilt from the index (preserves any existing ``method``/``note``).

4. Max recursion depth is 20. If exceeded, the variable's depth is capped,
   a warning is recorded in ``cycles`` (prefixed with ``"MAX_DEPTH:"``),
   and processing continues on remaining paths.

5. ``dimensional_chain`` is left untouched (populated by enrichment pass 6).

Idempotency: given the same input DKG, two successive runs produce the
same output dict (with identical ordering of ``components``,
``fully_expanded_atomics``, ``cycles``, and ``produced_by``).
"""

from __future__ import annotations

import copy
from typing import Any

__all__ = [
    "MAX_DECOMPOSITION_DEPTH",
    "build_equation_var_graph",
    "decompose_all",
    "decompose_variable",
]

MAX_DECOMPOSITION_DEPTH: int = 20


def build_equation_var_graph(
    dkg: dict[str, Any],
) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """Return ``(var_to_producing_eqs, eq_to_input_vars)``.

    Both mappings preserve equation-declaration order and input-variable
    order so that downstream traversal is deterministic.
    """
    var_to_producing_eqs: dict[str, list[str]] = {}
    eq_to_input_vars: dict[str, list[str]] = {}

    for eq in dkg.get("equations", []) or []:
        eq_id = eq.get("node_id")
        if not eq_id:
            continue

        inputs: list[str] = []
        seen_inputs: set[str] = set()
        for iv in eq.get("input_variables", []) or []:
            vid = iv.get("variable_id") if isinstance(iv, dict) else None
            if vid and vid not in seen_inputs:
                inputs.append(vid)
                seen_inputs.add(vid)
        eq_to_input_vars[eq_id] = inputs

        out = eq.get("output_variable")
        out_vid = out.get("variable_id") if isinstance(out, dict) else None
        if out_vid:
            var_to_producing_eqs.setdefault(out_vid, []).append(eq_id)

    return var_to_producing_eqs, eq_to_input_vars


def _is_composite(var_id: str, var_to_producing_eqs: dict[str, list[str]]) -> bool:
    return bool(var_to_producing_eqs.get(var_id))


def decompose_variable(
    var_id: str,
    var_to_producing_eqs: dict[str, list[str]],
    eq_to_input_vars: dict[str, list[str]],
) -> dict[str, Any]:
    """Compute decomposition fields for a single variable.

    Returns a dict with keys ``components``, ``decomposition_depth``,
    ``fully_expanded_atomics``, ``cycles``. Atomic variables return
    empty lists and depth 0.
    """
    if not _is_composite(var_id, var_to_producing_eqs):
        return {
            "components": [],
            "decomposition_depth": 0,
            "fully_expanded_atomics": [],
            "cycles": [],
        }

    components: list[str] = []
    components_seen: set[str] = set()
    for eq_id in var_to_producing_eqs.get(var_id, []):
        for child in eq_to_input_vars.get(eq_id, []):
            if child not in components_seen:
                components.append(child)
                components_seen.add(child)

    atomics: list[str] = []
    atomics_seen: set[str] = set()
    cycles: list[str] = []
    cycles_seen: set[str] = set()
    max_depth_seen = 0

    def walk(node: str, path: list[str], level: int) -> int:
        nonlocal max_depth_seen
        if level > MAX_DECOMPOSITION_DEPTH:
            marker = f"MAX_DEPTH:{'->'.join(path + [node])}"
            if marker not in cycles_seen:
                cycles.append(marker)
                cycles_seen.add(marker)
            return level - 1

        if node in path:
            cycle_path = path[path.index(node):] + [node]
            marker = "->".join(cycle_path)
            if marker not in cycles_seen:
                cycles.append(marker)
                cycles_seen.add(marker)
            return level - 1

        if not _is_composite(node, var_to_producing_eqs):
            if node not in atomics_seen:
                atomics.append(node)
                atomics_seen.add(node)
            if level > max_depth_seen:
                max_depth_seen = level
            return level

        deepest = level
        new_path = path + [node]
        for eq_id in var_to_producing_eqs.get(node, []):
            for child in eq_to_input_vars.get(eq_id, []):
                reached = walk(child, new_path, level + 1)
                if reached > deepest:
                    deepest = reached
        if deepest > max_depth_seen:
            max_depth_seen = deepest
        return deepest

    for child in components:
        walk(child, [var_id], 1)

    if not atomics and not cycles:
        # Composite with no resolvable inputs — treat as depth 0 with self as leaf-less.
        depth = 0
    else:
        depth = max_depth_seen

    return {
        "components": components,
        "decomposition_depth": depth,
        "fully_expanded_atomics": atomics,
        "cycles": cycles,
    }


def decompose_all(dkg: dict[str, Any]) -> dict[str, Any]:
    """Return a deep-copied DKG with decomposition fields populated.

    Non-composite variables get empty ``components``/``fully_expanded_atomics``
    lists, depth 0, and empty ``cycles``. Composite variables get the
    traversal result plus a rebuilt ``produced_by``.

    ``dimensional_chain`` is preserved verbatim (not touched by this pass).
    All other fields on every node are preserved.
    """
    out = copy.deepcopy(dkg)
    var_to_producing_eqs, eq_to_input_vars = build_equation_var_graph(out)

    for var in out.get("variables", []) or []:
        vid = var.get("node_id")
        if not vid:
            continue

        result = decompose_variable(vid, var_to_producing_eqs, eq_to_input_vars)
        var["components"] = result["components"]
        var["decomposition_depth"] = result["decomposition_depth"]
        var["fully_expanded_atomics"] = result["fully_expanded_atomics"]
        var["cycles"] = result["cycles"]

        producing = var_to_producing_eqs.get(vid, [])
        if producing:
            existing_meta = {
                p.get("equation_id"): p
                for p in var.get("produced_by", []) or []
                if isinstance(p, dict)
            }
            rebuilt: list[dict[str, Any]] = []
            for eq_id in producing:
                prior = existing_meta.get(eq_id, {})
                rebuilt.append(
                    {
                        "equation_id": eq_id,
                        "method": prior.get("method", "computed"),
                        "note": prior.get("note"),
                    }
                )
            var["produced_by"] = rebuilt
        else:
            var["produced_by"] = []

    return out
