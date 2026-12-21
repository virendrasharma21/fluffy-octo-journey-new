"""Deterministic C36(b): the last value the response computes IS the sink's value.

WHY A DETERMINISTIC SIBLING
---------------------------
C36 is already in the required-verdict set and is already described in ``AUDIT_SYSTEM`` --
and the LLM auditor still passed four cases in ``testing_models/2/report_physics.md`` whose
declared answer was an interior waypoint rather than the quantity asked:

  * case_467  -- Step 4 derives v' = 1.1877e6 m/s (the asked S'-frame speed); the exported
                 answer is 2.18769e6, the LAB-frame Bohr speed, +84.2%.
  * case_1054 -- the response's own final line reads "Answer: 3.411e3 m/s"; the exported
                 answer is 3261.04, the intermediate rest-frame bar speed.
  * case_1506 -- Step 7 gives v_lab = 29.8431 m/s; the exported answer is 24.8431, the
                 gas-rest-frame value.
  * case_2017 -- the ask names the unreduced deflection alpha-hat, which the response's own
                 algebra produces; the graded value is the Einstein radius theta_E.

Every one is arithmetic, not physics: SOME GT step holds the right number and a DIFFERENT
one was declared. A model asked to re-read its own prose is exactly the wrong instrument for
that; a comparison of two floats is the right one. This module is that comparison.

WHAT IT CHECKS
--------------
(b) TERMINAL only. Closure -- part (a), "no orphan computed number" -- stays with the LLM:
deciding whether a computed value corresponds to a GT quantity is a physics judgment, and
the orphan case (chemistry case_6957) turned on recognising a per-active-site vs
per-molecule distinction that no float comparison can see.

The SINK is the GT step whose output no other step consumes. That is section 3b's own
definition ("a GT output no later step consumes"), read off the frozen GT rather than from
prose, so it cannot drift from what was actually computed.
"""

from __future__ import annotations

import math
from typing import Any

__all__ = ["verify_terminal_answer", "sink_steps"]

_REL_TOL = 1e-3      # 0.1% -- looser than the 1e-6 GT tolerance so rounding in the author's
                     # printed worked_steps value never fires this gate; only a genuinely
                     # DIFFERENT quantity lands outside it.


def _num(x: Any) -> float | None:
    if isinstance(x, bool) or x is None:
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _close(a: float, b: float, rel: float = _REL_TOL) -> bool:
    scale = max(abs(a), abs(b))
    return abs(a - b) <= rel * scale if scale else True


def _step_output(step: dict) -> float | None:
    """The step's graded scalar: the declared asked component of a multi-output step, else
    the plain output. A step with no numeric answer yields ``None`` (not a sink candidate)."""
    gtv = step.get("output_gt") or {}
    comps = gtv.get("components") or []
    if len(comps) > 1:
        # Multi-output: only the terminal component is graded (section 3b). Without a
        # declared asked_component there is no single number to compare, so stay silent.
        return None
    return _num(step.get("output"))


def sink_steps(gt_json: dict) -> list[dict]:
    """GT steps whose output is not consumed by any other step.

    Consumption is detected by VALUE: a step's output appears, within tolerance, among some
    other step's ``inputs_used``. That is how the engine actually routes (``ground_truth``
    writes the produced float into ``working[pk]``), so it needs no separate edge table and
    works for non-multistep cases too.
    """
    steps = [s for s in (gt_json or {}).get("steps", []) if s.get("status") == "ok"]
    consumed_values: list[float] = []
    for s in steps:
        for v in (s.get("inputs_used") or {}).values():
            n = _num(v)
            if n is not None:
                consumed_values.append(n)
    out = []
    for s in steps:
        val = _step_output(s)
        if val is None:
            continue
        if not any(_close(val, c, 1e-9) for c in consumed_values):
            out.append(s)
    return out


def verify_terminal_answer(case_result: dict, gt_json: dict) -> tuple[list[str], list[str]]:
    """``(critical, warnings)``. Critical when the last computed value is not the sink's.

    Silent (``[], []``) whenever the comparison is not well posed -- no worked_steps, no
    numeric sink, several equally-terminal sinks, or a multi-output sink with no single
    graded component. A gate that cannot see the answer must not invent a verdict.
    """
    steps = (case_result or {}).get("worked_steps") or []
    if not steps:
        return [], []
    last_val = _num(steps[-1].get("value"))
    if last_val is None:
        return [], []

    sinks = sink_steps(gt_json)
    if not sinks:
        return [], []
    if len(sinks) > 1:
        # A genuine multi-deliverable case (section 3b explicitly allows several sinks).
        # Passing when the last value matches ANY sink is the correct reading of "the last
        # value computed is the answer" for that shape.
        if any(_close(last_val, _step_output(s) or math.nan) for s in sinks):
            return [], []
        names = ", ".join(str(s.get("func_name")) for s in sinks)
        return [], [f"C36: last computed value {last_val:g} matches none of the "
                    f"{len(sinks)} sink steps ({names}) -- verify the ask targets a sink"]

    sink = sinks[0]
    sink_val = _step_output(sink)
    if sink_val is None or _close(last_val, sink_val):
        return [], []

    # It matched an INTERIOR step: that names the defect precisely -- the response stopped
    # at (or the ask targets) a waypoint. Report which one, so the fix is unambiguous.
    culprit = ""
    for s in (gt_json or {}).get("steps", []):
        if s is sink or s.get("status") != "ok":
            continue
        v = _step_output(s)
        if v is not None and _close(last_val, v):
            culprit = (f" -- it is the output of the interior step "
                       f"{s.get('func_name')!r}, a hidden waypoint (section 3b), not the sink")
            break
    return ([f"C36: the last value ideal_response_md computes ({last_val:g}) is not the sink "
             f"step {sink.get('func_name')!r} = {sink_val:g}{culprit}. Either the ask targets "
             f"a waypoint instead of the terminal quantity, or the response stops short of it. "
             f"Rewrite the ask to the quantity the sink returns; never patch the number."], [])
