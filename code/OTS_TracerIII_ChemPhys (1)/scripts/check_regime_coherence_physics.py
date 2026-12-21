"""C39 -- regime coherence, judged by an LLM over frozen numeric evidence.

WHY AN LLM AND NOT A THRESHOLD
------------------------------
The tempting design is to bucket each step into a named regime and reject when two buckets
differ. It kills good cases two ways:

  * **Threshold brittleness.** Step 1 at beta = 0.0099 buckets "classical", step 2 at
    beta = 0.0101 buckets "mildly-relativistic". Both are far below 1 and the case is fine --
    but a cutoff fires identically on a 1.2x separation and a 100x separation.
  * **Vocabulary.** Comparing a bucket against a docstring's regime sentence means deciding
    whether "non-relativistic", "classical", "Newtonian limit" and "v << c" are the same
    thing. Keyword matching on that manufactures rejections on healthy cases.

So the deterministic layer (``regime_evidence`` + ``branch_trace``) only MEASURES: raw
dimensionless numbers and the branch guard verbatim, no labels. This module hands those to a
judge, exactly as ``_verify_multistep_edges_llm`` hands routed-edge facts to a judge for the
question units cannot answer.

WHAT IT CATCHES (measured, from report_physics.md)
--------------------------------------------------
Single-equation clashes -- inputs vs the equation's own regime:
  * case_1039 (Mott): inputs give gamma = 103.9, beta = 0.99995, and the formula keeps the
    NON-relativistic Rutherford prefactor (4*E_kin)^2. GT is 3.9x low.
  * case_671 (sphere drag): Re = 9.7e6 evaluated on a branch whose guard is the post-2e5
    fall-through, which is only near-crisis physics.
Chained clashes -- one step's regime vs the next's:
  * case_864 (active matter): Peclet built from a LAB-frame speed while the equation's regime
    is fluid-relative.
  * case_618 (CMB acoustic scale): D_C evaluated with radiation dropped while its own r_s
    keeps it.
"""

from __future__ import annotations

import json
from typing import Any, Callable

__all__ = ["build_regime_payload", "verify_regime_coherence", "REGIME_GATE_SYSTEM"]

REGIME_GATE_SYSTEM = """\
You judge whether one physics case is internally consistent about its PHYSICAL REGIME.

You are given, for each ground-truth step: the corpus function's own documentation, the inputs
it consumed, the dimensionless regime numbers those inputs determine (beta = v/c, GM/rc^2,
Reynolds, Mach, Knudsen, hbar*omega/kT, T/T_F -- only those that were computable appear), and,
for a piecewise function, the VERBATIM guard of the branch that actually executed.

Answer ONE question: do all steps -- and every input to the final (sink) step -- sit in the
same physical regime, and does the function each step calls actually apply in that regime?

WHAT IS NOT A CLASH (do not flag these):
- Different AXES. A relativistic speed (beta = 0.9) with a weak gravitational field
  (GM/rc^2 = 1e-9) is ordinary physics, not a contradiction.
- Numbers near a textbook boundary. beta = 0.0099 in one step and 0.0111 in another are the
  same regime; a factor ~1.2 apart is not a disagreement. Judge the SEPARATION, not which side
  of a round number each value falls on.
- Vocabulary differences. "non-relativistic", "classical", "Newtonian limit" and "v << c" all
  mean the same thing.
- A piecewise function spanning regimes. That is what it is FOR. The defect is a step whose
  fired branch contradicts ANOTHER step, or contradicts its own inputs.

WHAT IS A CLASH (flag these):
- A formula documented for one regime evaluated at inputs deep in another -- e.g. a
  NON-relativistic prefactor at beta = 0.99995, or a correlation whose fired branch guard is a
  narrow window evaluated decades outside it.
- A chained input carrying one regime into a step that assumes another -- e.g. a lab-frame
  speed fed to a quantity defined relative to the fluid, or one step keeping a physical term
  that a later step evaluating the same system drops.
- The response's stated regime (if given) contradicting the numbers.

Default to coherent=true when the evidence is thin: a missing indicator is a missing
MEASUREMENT, never a claim about the physics. Only flag a clash you can point at with a
specific number and a specific documented assumption.

Return STRICT JSON and nothing else:
{"coherent": true, "regime_summary": "<one clause naming the case's regime per axis>",
 "clashes": [{"steps": ["<func>", "<func>"], "axis": "<velocity|gravity|thermal|flow|...>",
              "why": "<one sentence citing the numbers>"}]}
"""


def build_regime_payload(gt_json: dict, capability: Callable[[str], dict] | None = None,
                         ideal_response_md: str = "") -> dict:
    """The evidence bundle for the judge: per-step numbers, guards and documentation.

    *capability* resolves a func_name to its documented contract (the generator's
    ``_function_capability``); when absent the payload carries evidence only, which is still
    enough for step-vs-step comparison but not for input-vs-equation.
    """
    steps = [s for s in (gt_json or {}).get("steps", []) if s.get("status") == "ok"]
    out_steps = []
    for s in steps:
        fb = s.get("fired_branch") or {}
        entry: dict[str, Any] = {
            "func_name": s.get("func_name", ""),
            "computes": s.get("computes", ""),
            "inputs_used": s.get("inputs_used", {}),
            "regime_evidence": s.get("regime_evidence") or {},
        }
        if fb.get("guard"):
            entry["fired_branch_guard"] = fb["guard"]
            entry["fired_branch_expr"] = fb.get("expr", "")
            entry["n_branches"] = fb.get("n_branches")
        if s.get("solve_frame"):
            entry["solve_frame"] = s["solve_frame"]
        if capability is not None:
            cap = capability(s.get("func_name", "")) or {}
            if cap.get("capability"):
                # The documented regime claim lives in the `function:` text; this is the only
                # place the equation states what it assumes.
                entry["documented"] = cap["capability"][:2500]
        out_steps.append(entry)
    payload: dict[str, Any] = {"steps": out_steps}
    # The sink is the last step in execution order that no other step consumes; naming it lets
    # the judge apply the stricter "all inputs to the MAIN equation agree" test.
    if out_steps:
        payload["sink_func_name"] = out_steps[-1]["func_name"]
    if ideal_response_md:
        payload["stated_regime_excerpt"] = ideal_response_md[:1500]
    return payload


def verify_regime_coherence(gt_json: dict, call_llm: Callable[..., str],
                            capability: Callable[[str], dict] | None = None,
                            ideal_response_md: str = "",
                            model: str | None = None) -> list[str] | None:
    """``[]`` (coherent), a list of issue strings (REJECT), or ``None`` when unavailable.

    ``None`` mirrors ``_verify_multistep_edges_llm``: the caller accepts with a warning rather
    than blocking generation on an LLM outage, and the audit-side item remains the net.
    """
    payload = build_regime_payload(gt_json, capability, ideal_response_md)
    if len(payload.get("steps") or []) < 1:
        return []
    # Nothing measured anywhere and no piecewise branch fired: there is no evidence to judge,
    # so spending a call would only invite an unfounded verdict.
    if not any(s.get("regime_evidence") or s.get("fired_branch_guard") for s in payload["steps"]):
        return []
    try:
        raw = call_llm(system=REGIME_GATE_SYSTEM,
                       user=json.dumps(payload, ensure_ascii=False, default=str),
                       model=model)
        data = json.loads(_strip_fence(raw))
    except Exception:  # noqa: BLE001
        return None
    if data.get("coherent", True):
        return []
    issues = []
    for c in data.get("clashes") or []:
        steps = ", ".join(str(x) for x in (c.get("steps") or []))
        issues.append(f"C39: regime clash on the {c.get('axis', '?')} axis between "
                      f"[{steps}] -- {c.get('why', '')}")
    return issues or ["C39: regime incoherence reported without a specific clash"]


def _strip_fence(raw: str) -> str:
    s = (raw or "").strip()
    if s.startswith("```"):
        s = s.split("\n", 1)[-1]
        if s.rstrip().endswith("```"):
            s = s.rstrip()[:-3]
    return s.strip()
