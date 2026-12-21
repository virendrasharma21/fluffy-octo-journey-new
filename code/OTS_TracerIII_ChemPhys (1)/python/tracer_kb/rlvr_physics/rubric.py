"""Rubric compilation from DKG constraint bundles."""

from __future__ import annotations

import json
import logging
import os
import re
from typing import Any

import httpx

from .physics_eval_bridge import pick_terminal_path
from .types import ExhibitSet, GroundTruth, Rubric, RubricItem, SliceBundle

log = logging.getLogger(__name__)

__all__ = ["DKGRubricCompiler"]


# ---------------------------------------------------------------------------
# Capability auto-tagging from DKG data
# ---------------------------------------------------------------------------

def _domain_slug(domain_str: str) -> str:
    """Normalize a DKG domain string to a short slug."""
    # "Fixed income, bonds & credit markets" → "fixed_income"
    # Take first phrase before comma/ampersand, slugify
    short = domain_str.split(",")[0].split("&")[0].strip().lower()
    return re.sub(r"[^a-z0-9]+", "_", short).strip("_")


def _derive_capabilities(
    check_type: str,
    item_prefix: str,
    eq_data: dict[str, Any] | None,
    var_data: dict[str, Any] | None = None,
) -> tuple[str, ...]:
    """Auto-derive capability_ids for a rubric item from DKG metadata."""
    caps: list[str] = []

    # 1. Check-type prefix
    if item_prefix == "gt":
        caps.append("computation:output")
    elif item_prefix == "int":
        caps.append("computation:intermediate")
    elif item_prefix == "ic":
        caps.append("constraint:implicit")
    elif item_prefix == "ec":
        caps.append("constraint:edge_case")
    elif item_prefix == "ov":
        caps.append("judgment:overlay")
    elif item_prefix == "ext":
        caps.append("extraction:text")
    elif check_type == "chart_extraction":
        caps.append("extraction:visual")
        caps.append("visual:chart_reading")
    elif item_prefix == "fx":
        caps.append("computation:fx_conversion")

    # 2. Equation func_name → specific computation skill
    if eq_data:
        func_name = eq_data.get("func_name", "")
        if func_name:
            caps.append(f"skill:{func_name}")

        # 3. Domain tags
        domains = eq_data.get("domain", [])
        if isinstance(domains, str):
            domains = [domains]
        for d in domains[:2]:
            slug = _domain_slug(d)
            if slug:
                caps.append(f"domain:{slug}")

    # 4. For extraction items, the variable's economic_type
    if var_data and item_prefix == "ext":
        econ = var_data.get("economic_type", "")
        if econ:
            caps.append(f"extraction:{econ}")

    return tuple(dict.fromkeys(caps))  # dedupe, preserve order


class DKGRubricCompiler:
    """Compiles binary rubric items from GT + DKG constraints.

    Walks each successful execution step and emits:
      1. GT value checks (formula)
      2. Implicit constraint checks (formula, never_stated / implicit)
      3. Edge-case categorical checks — only if triggered by actual inputs
      4. LLM-judge overlay checks — only if relevant to the case
      5. Extraction items from exhibit value locations
    """

    def compile(
        self,
        slc: SliceBundle,
        gt: GroundTruth,
        graph: object,
        exhibits: ExhibitSet | None = None,
    ) -> Rubric:
        items: list[RubricItem] = []
        counter = 0

        for step in gt.steps:
            if step.status != "ok":
                continue

            eq_data = graph.node_data(step.equation_id)  # type: ignore[attr-defined]
            eq_cats = tuple(
                c.get("category", "") for c in eq_data.get("category_assignments", [])
            )

            # --- 1. GT value check: ONE atomic item per scalar component.
            #   Physics returns scalars AND vectors/tensors/complex/dicts/bools;
            #   each leaf is graded independently (plan2 RC1/H1, CLAUDE inv. 8).
            gv = step.output_gt
            comps = list(gv.components) if gv is not None else []
            human = eq_data.get("human_name", step.func_name)
            if not comps:
                counter += 1
                items.append(RubricItem(
                    item_id=f"gt_{counter:03d}", equation_id=step.equation_id,
                    check_type="formula",
                    description=f"Correct numeric output for {human}",
                    expected=step.output, compare_kind="scalar_tol",
                    unit=(gv.unit if gv else eq_data.get("return_unit")),
                    tolerance=1e-3, tol_abs=0.0,
                    visibility="stated", d_c_weight=1.0, categories=eq_cats,
                    source_constraint_id=None,
                    capability_ids=_derive_capabilities("formula", "gt", eq_data),
                ))
            else:
                multi = len(comps) > 1
                # A multi-output equation asks for ONE component -- the terminal
                # deliverable -- and its siblings are HIDDEN waypoints the solver must get
                # right without being told (system-prompt §3b, and the audit rule that
                # forbids revealing interior quantities). Marking every component
                # "stated" therefore contradicted the authoring contract; only the
                # deliverable is stated. The siblings stay full-weight graded items
                # (d_c_weight unchanged) -- they are hidden, not discounted.
                term_path = pick_terminal_path(
                    [(c.path, c.value) for c in comps],
                    (gv.kind if gv is not None else ""),
                ) if multi else None
                for comp in comps:
                    counter += 1
                    cpath = comp.path if (multi and comp.path) else ""
                    desc = f"Correct output{(' component ' + cpath) if cpath else ''} for {human}"
                    if isinstance(comp.value, bool):
                        ck = "bool_exact"
                    elif isinstance(comp.value, str):
                        ck = "enum_membership"
                    else:
                        ck = "scalar_tol"
                    items.append(RubricItem(
                        item_id=f"gt_{counter:03d}", equation_id=step.equation_id,
                        check_type="formula", description=desc,
                        expected=comp.value, compare_kind=ck, unit=comp.unit,
                        tolerance=comp.tol_rel, tol_abs=comp.tol_abs,
                        visibility=("stated" if not multi or comp.path == term_path
                                    else "implicit"),
                        d_c_weight=1.0, categories=eq_cats,
                        source_constraint_id=(cpath or None),
                        capability_ids=_derive_capabilities("formula", "gt", eq_data),
                    ))

            # --- 1b. Intermediate value checks (implicit visibility) ---
            if step.intermediates:
                for var_name, var_value in step.intermediates.items():
                    counter += 1
                    items.append(
                        RubricItem(
                            item_id=f"int_{counter:03d}",
                            equation_id=step.equation_id,
                            check_type="formula",
                            description=(
                                f"Intermediate '{var_name}' in "
                                f"{eq_data.get('human_name', step.func_name)}"
                            ),
                            expected=var_value,
                            tolerance=1e-3,
                            visibility="implicit",
                            d_c_weight=0.3,
                            categories=eq_cats,
                            source_constraint_id=None,
                            capability_ids=_derive_capabilities("formula", "int", eq_data),
                        )
                    )

            # --- 2. Implicit constraints (only if relevant to this case) ---
            all_ics = [
                ic for ic in eq_data.get("implicit_constraints", [])
                if ic.get("verification") == "formula" and ic.get("constraint")
            ]
            relevant_ics = _filter_relevant_implicit_constraints(
                all_ics, step.inputs_used, eq_data.get("func_name", ""),
            )
            for ic in relevant_ics:
                counter += 1
                vis = "never_stated" if ic.get("never_stated") else "implicit"
                weight = (
                    (ic.get("d_c_weight") or 0.3)
                    if ic.get("binding") == "hard"
                    else 0.15
                )
                items.append(
                    RubricItem(
                        item_id=f"ic_{counter:03d}",
                        equation_id=step.equation_id,
                        check_type="formula",
                        description=ic["constraint"],
                        expected=True,
                        tolerance=0.0,
                        visibility=vis,
                        d_c_weight=weight,
                        categories=eq_cats,
                        source_constraint_id=ic.get("constraint_id"),
                        capability_ids=_derive_capabilities("formula", "ic", eq_data),
                    )
                )

            # --- 2b. KB-authored llm_judge implicit constraints (CR-7 / C6-1) ---
            # The finance pipeline has a KB-sourced judge lane; the physics fork dropped
            # all 5911 authored llm_judge ICs by keeping only verification=='formula'
            # above. Restore them: physics judgement (regime assumptions, domain-of-
            # validity, approximation validity) is exactly what these encode. Judge
            # rubrics are qualitative, so emitted per equation (deduped by text).
            seen_judge: set[str] = set()
            for ic in eq_data.get("implicit_constraints", []):
                if ic.get("verification") != "llm_judge":
                    continue
                desc = ic.get("judge_rubric") or ic.get("constraint")
                if not desc or desc in seen_judge:
                    continue
                seen_judge.add(desc)
                counter += 1
                items.append(
                    RubricItem(
                        item_id=f"jic_{counter:03d}",
                        equation_id=step.equation_id,
                        check_type="llm_judge",
                        description=desc,
                        expected=True,
                        tolerance=0.0,
                        visibility=("never_stated" if ic.get("never_stated") else "implicit"),
                        d_c_weight=(ic.get("d_c_weight") or 0.3) if ic.get("binding") == "hard" else 0.15,
                        categories=eq_cats,
                        source_constraint_id=ic.get("constraint_id"),
                        capability_ids=_derive_capabilities("llm_judge", "ic", eq_data),
                    )
                )

            # --- 3. Edge cases (only if triggered by actual inputs) ---
            triggered_ecs = _filter_triggered_edge_cases(
                eq_data.get("edge_cases", []),
                step.inputs_used,
                eq_data.get("func_name", ""),
            )
            for ec in triggered_ecs:
                counter += 1
                items.append(
                    RubricItem(
                        item_id=f"ec_{counter:03d}",
                        equation_id=step.equation_id,
                        check_type="categorical",
                        description=ec.get("condition_natural", ec.get("behavior", "")),
                        expected=None,
                        tolerance=0.0,
                        visibility=ec.get("visibility", "implicit"),
                        d_c_weight=ec.get("d_c_weight", 0.2),
                        categories=eq_cats,
                        source_constraint_id=ec.get("case_id"),
                        capability_ids=_derive_capabilities("categorical", "ec", eq_data),
                    )
                )

            # --- 4. Overlay items (only if relevant to the case) ---
            relevant_ovs = _filter_relevant_overlays(
                eq_data.get("overlays", []),
                step.inputs_used,
                eq_data.get("func_name", ""),
            )
            for ov in relevant_ovs:
                if ov.get("verification") != "llm_judge" or not ov.get("judge_rubric"):
                    continue
                counter += 1
                items.append(
                    RubricItem(
                        item_id=f"ov_{counter:03d}",
                        equation_id=step.equation_id,
                        check_type="llm_judge",
                        description=ov["judge_rubric"],
                        expected=True,
                        tolerance=0.0,
                        visibility=ov.get("visibility", "stated"),
                        d_c_weight=ov.get("d_c_weight", 0.2),
                        categories=eq_cats,
                        source_constraint_id=ov.get("overlay_id"),
                        capability_ids=_derive_capabilities("llm_judge", "ov", eq_data),
                    )
                )

        # --- 5. Extraction rubric items from exhibits ---
        if exhibits:
            # Build var_id -> (value, equation_id, var_data) lookup by bridging:
            #   equation.input_variables[].variable_id -> param_key
            #   step.inputs_used[param_key] -> value
            var_id_to_value: dict[str, float | str] = {}
            var_id_to_eq: dict[str, str] = {}
            var_id_to_data: dict[str, dict] = {}
            for step in gt.steps:
                if step.status != "ok":
                    continue
                eq_data_ext = graph.node_data(step.equation_id)  # type: ignore[attr-defined]
                for iv in eq_data_ext.get("input_variables", []):
                    vid = iv.get("variable_id", "")
                    pk = iv.get("param_key", "")
                    if vid and pk and pk in step.inputs_used:
                        val = step.inputs_used[pk]
                        if isinstance(val, (int, float)):
                            var_id_to_value[vid] = float(val)
                        elif isinstance(val, str):
                            var_id_to_value[vid] = val
                        if vid not in var_id_to_eq:
                            var_id_to_eq[vid] = step.equation_id
                        if vid not in var_id_to_data:
                            try:
                                var_id_to_data[vid] = graph.node_data(vid)  # type: ignore[attr-defined]
                            except KeyError:
                                pass

            for var_id, exhibit_id in exhibits.value_locations.items():
                expected_val: float | str | None = var_id_to_value.get(var_id)
                ext_eq_id = var_id_to_eq.get(var_id)
                ext_eq_data = graph.node_data(ext_eq_id) if ext_eq_id else None  # type: ignore[attr-defined]
                ext_var_data = var_id_to_data.get(var_id)
                counter += 1
                items.append(
                    RubricItem(
                        item_id=f"ext_{counter:03d}",
                        equation_id=ext_eq_id,
                        check_type="extraction",
                        description=f"Correctly extract {var_id}",
                        expected=expected_val,
                        tolerance=1e-4,
                        visibility="stated",
                        d_c_weight=0.3,
                        categories=("content_quality_domain_knowledge",),
                        source_constraint_id=var_id,
                        capability_ids=_derive_capabilities(
                            "extraction", "ext", ext_eq_data, ext_var_data,
                        ),
                    )
                )

        # Declaration discipline (plan2 §9 / C6-3/C6-4 / M-8): the solution must declare
        # its reference frame, coordinate system, and physical regime BEFORE computing --
        # graded by the judge and NEVER surfaced in the prompt (the fork's first non-zero
        # never_stated hidden-difficulty surface).
        counter += 1
        items.append(
            RubricItem(
                item_id=f"decl_{counter:03d}",
                equation_id=None,
                check_type="llm_judge",
                description=(
                    "Before computing, the solution explicitly declares the reference "
                    "frame, the coordinate system, and the physical regime (classical / "
                    "relativistic / quantum) it works in. yes/no"
                ),
                expected=True,
                compare_kind="bool_exact",
                unit=None,
                tolerance=0.0,
                tol_abs=0.0,
                visibility="never_stated",
                d_c_weight=0.3,
                categories=(),
                source_constraint_id=None,
                capability_ids=(),
            )
        )

        total_dc = sum(it.d_c_weight for it in items)
        return Rubric(items=tuple(items), total_d_c=round(total_dc, 3))


# ---------------------------------------------------------------------------
# Edge case filtering — only include if actual inputs are near the boundary
# ---------------------------------------------------------------------------

# Patterns that identify boundary conditions in condition_natural text
_NEAR_ZERO_RE = re.compile(
    r"(?:as|when|if)\s+(\w+)\s*(?:→|->|approaches?|close to|=)\s*0\b",
    re.IGNORECASE,
)
_EQUALS_RE = re.compile(
    r"(?:when|if)\s+(\w+)\s*=\s*(\w+)",
    re.IGNORECASE,
)
_NEAR_ZERO_THRESHOLD = 0.01  # value must be below this to count as "near zero"
_ATM_THRESHOLD = 0.02        # relative diff for "equal" checks (e.g. S ≈ K)


def _filter_triggered_edge_cases(
    edge_cases: list[dict],
    inputs_used: dict[str, Any],
    func_name: str,
) -> list[dict]:
    """Keep only edge cases whose boundary condition is triggered by actual inputs."""
    if not edge_cases:
        return []

    # The physics DKG stores edge_cases as plain strings (finance used dicts);
    # normalize to {condition_natural: ...} so downstream .get() access works.
    edge_cases = [
        ({"condition_natural": ec} if isinstance(ec, str) else ec) for ec in edge_cases
    ]

    # Try LLM-based filtering first
    filtered = _llm_filter_edge_cases(edge_cases, inputs_used, func_name)
    if filtered is not None:
        return filtered

    # Fallback: heuristic pattern matching
    triggered = []
    for ec in edge_cases:
        cond = ec.get("condition_natural", "")
        if _is_edge_case_triggered(cond, inputs_used):
            triggered.append(ec)
    return triggered


def _is_edge_case_triggered(condition: str, inputs: dict[str, Any]) -> bool:
    """Heuristic: check if the boundary described in condition matches actual inputs."""
    # "As X → 0" or "X close to zero"
    for m in _NEAR_ZERO_RE.finditer(condition):
        param = m.group(1).lower()
        for k, v in inputs.items():
            if k.lower() == param and isinstance(v, (int, float)):
                if abs(v) < _NEAR_ZERO_THRESHOLD:
                    return True

    # "When X = Y (ATM)" — check if two input params are approximately equal
    for m in _EQUALS_RE.finditer(condition):
        p1, p2 = m.group(1).lower(), m.group(2).lower()
        v1 = _find_input(p1, inputs)
        v2 = _find_input(p2, inputs)
        if v1 is not None and v2 is not None and max(abs(v1), abs(v2)) > 0:
            rel_diff = abs(v1 - v2) / max(abs(v1), abs(v2))
            if rel_diff < _ATM_THRESHOLD:
                return True

    return False


def _find_input(name: str, inputs: dict[str, Any]) -> float | None:
    """Find a numeric input by fuzzy param name match."""
    for k, v in inputs.items():
        if k.lower() == name or k.lower().replace("_", "") == name.replace("_", ""):
            if isinstance(v, (int, float)):
                return float(v)
    return None


# ---------------------------------------------------------------------------
# Implicit constraint filtering — only include if relevant to this case
# ---------------------------------------------------------------------------

def _filter_relevant_implicit_constraints(
    constraints: list[dict],
    inputs_used: dict[str, Any],
    func_name: str,
) -> list[dict]:
    """Keep only implicit constraints that are relevant to the actual inputs/GT."""
    if not constraints:
        return []

    # Try LLM-based filtering
    filtered = _llm_filter_implicit_constraints(constraints, inputs_used, func_name)
    if filtered is not None:
        return filtered

    # Fallback: include only constraints whose variables_bound are all in inputs
    relevant = []
    input_keys = {k.lower() for k in inputs_used}
    for ic in constraints:
        bound = ic.get("variables_bound", [])
        if not bound:
            # No variable binding info — can't tell, include it
            relevant.append(ic)
            continue
        if all(v.lower() in input_keys for v in bound):
            relevant.append(ic)
    return relevant


def _llm_filter_implicit_constraints(
    constraints: list[dict],
    inputs_used: dict[str, Any],
    func_name: str,
) -> list[dict] | None:
    """Use LLM to filter implicit constraints. Returns None if unavailable."""
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    openrouter_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key and not openrouter_key:
        return None

    input_summary = ", ".join(
        f"{k}={v}" for k, v in inputs_used.items()
        if not isinstance(v, list)
    )

    system = (
        "You are a physics test-case rubric expert. Given a function's actual "
        "input values, determine which implicit constraints are RELEVANT to this "
        "specific execution.\n\n"
        "Rules:\n"
        "- A constraint is RELEVANT if it describes a condition that the actual "
        "inputs must satisfy, or that the computation actually depends on.\n"
        "- A constraint is IRRELEVANT if it describes a relationship that requires "
        "additional computation not present in this case (e.g., a conservation "
        "check across a second body not modelled in this case).\n"
        "- A constraint is IRRELEVANT if it describes a theoretical property that "
        "the model is not asked to verify or discuss.\n"
        "- A constraint about input validity (e.g., 'temperature must be positive', "
        "'|v| < c') IS relevant if the actual inputs are of that type.\n"
        "- Be strict: only include constraints that this specific case exercises.\n\n"
        "Return a JSON object: {\"relevant_indices\": [0, 2]}\n"
        "where the numbers are 0-based indices of constraints to keep. "
        "Return empty array if none are relevant."
    )

    prompt = f"Function: {func_name}\nActual inputs: {input_summary}\n\n"
    prompt += "Implicit constraints to evaluate:\n"
    for i, ic in enumerate(constraints):
        prompt += f"  [{i}] {ic.get('constraint', '')}\n"

    try:
        if api_key:
            text = _rubric_call_anthropic(api_key, prompt, system=system)
        else:
            text = _rubric_call_openrouter(openrouter_key, prompt, system=system)
        raw = _rubric_extract_json(text)
        if isinstance(raw, dict):
            indices = raw.get("relevant_indices", [])
            return [constraints[i] for i in indices if 0 <= i < len(constraints)]
    except Exception as e:
        log.warning("LLM implicit constraint filtering failed: %s", e)
    return None


# ---------------------------------------------------------------------------
# Overlay filtering — only include if relevant to the specific case
# ---------------------------------------------------------------------------

def _filter_relevant_overlays(
    overlays: list[dict],
    inputs_used: dict[str, Any],
    func_name: str,
) -> list[dict]:
    """Keep only overlays that are actually exercised by this case's inputs."""
    if not overlays:
        return []

    # Try LLM-based filtering
    filtered = _llm_filter_overlays(overlays, inputs_used, func_name)
    if filtered is not None:
        return filtered

    # Fallback: include only overlays that don't reference concepts
    # beyond what the inputs cover (conservative: include none if unsure)
    return []


# ---------------------------------------------------------------------------
# LLM-based filtering for edge cases and overlays
# ---------------------------------------------------------------------------

_FILTER_SYSTEM_PROMPT = """\
You are a physics test-case rubric expert. Given a function's actual input \
values, determine which edge cases and overlay constraints are TRIGGERED or \
RELEVANT to this specific execution.

Rules:
- An edge case is TRIGGERED only if the actual input values are at or very \
near the boundary described (e.g., "As T → 0" is triggered only if T is \
very small, not if T = 10.53).
- An overlay is RELEVANT only if the case actually exercises the described \
property (e.g., a conservation law is relevant only if the case closes the \
system it applies to).
- Be strict: if the inputs are nowhere near the boundary, exclude the edge case.
- If the overlay describes a general assumption that always applies when \
using this formula (e.g., "assumes the non-relativistic / ideal-gas regime"), include it.
- If the overlay describes a relationship that requires additional \
computation not present in this case, exclude it.

Return a JSON object with two arrays:
{"triggered_edge_cases": [0, 2], "relevant_overlays": [1]}
where the numbers are the indices (0-based) of the items that should be kept.
Return empty arrays if none are triggered/relevant.
"""


def _llm_filter_edge_cases(
    edge_cases: list[dict],
    inputs_used: dict[str, Any],
    func_name: str,
) -> list[dict] | None:
    """Use LLM to filter edge cases. Returns None if unavailable."""
    result = _llm_filter_combined(edge_cases, [], inputs_used, func_name)
    if result is None:
        return None
    indices = result.get("triggered_edge_cases", [])
    return [edge_cases[i] for i in indices if 0 <= i < len(edge_cases)]


def _llm_filter_overlays(
    overlays: list[dict],
    inputs_used: dict[str, Any],
    func_name: str,
) -> list[dict] | None:
    """Use LLM to filter overlays. Returns None if unavailable."""
    result = _llm_filter_combined([], overlays, inputs_used, func_name)
    if result is None:
        return None
    indices = result.get("relevant_overlays", [])
    return [overlays[i] for i in indices if 0 <= i < len(overlays)]


def _llm_filter_combined(
    edge_cases: list[dict],
    overlays: list[dict],
    inputs_used: dict[str, Any],
    func_name: str,
) -> dict | None:
    """Single LLM call to filter both edge cases and overlays."""
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    openrouter_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key and not openrouter_key:
        return None

    # Build compact input summary
    input_summary = ", ".join(
        f"{k}={v}" for k, v in inputs_used.items()
        if not isinstance(v, list)
    )
    array_keys = [k for k, v in inputs_used.items() if isinstance(v, list)]
    if array_keys:
        input_summary += f" (array params: {', '.join(array_keys)})"

    prompt = f"Function: {func_name}\nActual inputs: {input_summary}\n\n"

    if edge_cases:
        prompt += "Edge cases to evaluate:\n"
        for i, ec in enumerate(edge_cases):
            cond = ec.get("condition_natural", ec.get("behavior", ""))
            prompt += f"  [{i}] {cond}\n"
        prompt += "\n"

    if overlays:
        prompt += "Overlays to evaluate:\n"
        for i, ov in enumerate(overlays):
            text = ov.get("judge_rubric", ov.get("constraint_text", ""))
            prompt += f"  [{i}] {text}\n"
        prompt += "\n"

    prompt += "Which edge cases are triggered and which overlays are relevant?"

    try:
        if api_key:
            text = _rubric_call_anthropic(api_key, prompt)
        else:
            text = _rubric_call_openrouter(openrouter_key, prompt)
        raw = _rubric_extract_json(text)
        if isinstance(raw, dict):
            return raw
    except Exception as e:
        log.warning("LLM rubric filtering failed: %s", e)
    return None


def _rubric_call_anthropic(api_key: str, prompt: str, *, system: str = _FILTER_SYSTEM_PROMPT) -> str:
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": "claude-haiku-4-5-20251001",
                "max_tokens": 64000,
                "temperature": 0.0,
                "system": system,
                "messages": [{"role": "user", "content": prompt}],
            },
        )
    data = resp.json()
    if "error" in data:
        raise ValueError(data["error"].get("message", str(data["error"])))
    return data["content"][0]["text"]


def _rubric_call_openrouter(api_key: str, prompt: str, *, system: str = _FILTER_SYSTEM_PROMPT) -> str:
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "google/gemini-2.5-flash",
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt},
                ],
                "max_tokens": 64000,
                "temperature": 0.0,
            },
        )
    data = resp.json()
    if "error" in data:
        raise ValueError(data["error"].get("message", str(data["error"])))
    return data["choices"][0]["message"]["content"]


def _rubric_extract_json(text: str) -> Any:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```\w*\n?", "", text)
        text = re.sub(r"\n?```$", "", text)
    return json.loads(text)