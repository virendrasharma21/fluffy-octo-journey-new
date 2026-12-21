"""Disease B: is the answer DETERMINED by the inputs as they can be stated?

THE DEFECT
----------
Two ``report_physics.md`` blockers have correct physics, a correct frozen GT, and are still
unanswerable, because the number the prompt can print does not pin the answer:

  * case_2365 (antenna array factor) -- the prompt prints an angle to 4 decimals; the formula
    multiplies it up to ``N*psi/2 ~ 6.3e5`` radians before taking a sine, so that last printed
    digit shifts the sine's argument by 68 radians. The graded value moves +129%. The report
    also measured a 1e-7 relative change in ``d`` moving the answer 13%.
  * case_2238 (time-dependent perturbation) -- ``cos`` of a 4.09e8 rad phase from a frequency
    given to 4 significant figures. Perturbing that 4th figure sweeps the answer across its
    entire range; the report's verdict was "intrinsically ill-posed".

A solver that reads the printed number and does everything right still lands somewhere else.
RCGS **R8** already requires that "every GT input maps to exactly one number" -- this measures
whether that number is *sufficient*, which R8 implies and nothing checks.

WHY A CONDITION NUMBER RATHER THAN THE PRINTED DIGITS
-----------------------------------------------------
Parsing how many digits ``prompt_md`` printed is fragile and only possible after prose. The
amplification factor is printing-independent and available at GT time: perturb an input by a
relative epsilon far smaller than any plausible printed precision, and measure how much the
output moves relative to that. An amplification of A means a print carrying ``1/A`` relative
precision is the *best case* for determining the answer at all.

NOT A CHAOS DETECTOR. A genuinely chaotic system (a Lyapunov exponent, a turbulent statistic)
is supposed to be sensitive -- but its GT is a converged statistic, not a single trajectory
sample, so its amplification stays bounded. What this finds is a case whose graded number
cannot survive being written down.
"""

from __future__ import annotations

import math
from typing import Any, Callable

__all__ = ["check_conditioning", "check_insensitivity", "probe_amplifications",
           "PROBE_REL", "AMPLIFICATION_LIMIT", "INSENSITIVITY_FLOOR"]

PROBE_REL = 1e-8
# A print carrying 6 significant figures gives ~1e-6 relative precision on an input. At
# amplification 1e4 that becomes 1e-2 relative uncertainty on the answer -- exactly the 1%
# grading band. Above this the printed number provably cannot determine the graded value, so
# the threshold is derived from the grading contract, not tuned.
AMPLIFICATION_LIMIT = 1.0e4
# The MIRROR of AMPLIFICATION_LIMIT (see check_insensitivity). An amplification of A means a
# relative move of A in the answer per unit relative move of an input. If the LARGEST A over
# every probed input is below this floor, no input the prompt can print moves the graded value
# at all -- the answer is pinned to a constant and the case verifies nothing.
#
# Why 1e-6 specifically: with PROBE_REL = 1e-8 the smallest output move that survives float64
# is ~2.2e-16 relative, i.e. a measurable amplification floor of ~2.2e-8. 1e-6 sits safely
# above that noise floor and ~5 orders below any genuine physical dependence (even a weak
# out ~ x^0.01 gives A = 0.01, and a logarithmic out ~ ln(x) gives A ~ 0.04).
INSENSITIVITY_FLOOR = 1.0e-6
_MAX_PROBED_INPUTS = 6      # bound the extra evaluations on many-parameter functions
# Only probe steps whose graded call was this fast. A closed-form evaluation is microseconds;
# an ODE solve or adaptive quadrature is tens of milliseconds and up, and probing it would
# multiply total GT time (measured 5x when probing everything).
_MAX_BASE_SECONDS = 0.01


def _num(x: Any) -> float | None:
    if isinstance(x, bool) or x is None:
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def probe_amplifications(call: Callable[[dict[str, Any]], Any],
                         inputs_used: dict[str, Any], output: Any,
                         base_seconds: float = 0.0) -> dict[str, float]:
    """``{param: |dout/out| / PROBE_REL}`` for every probeable scalar input.

    One shared probing pass, so the two verdicts derived from it -- ill-conditioning
    (amplification too HIGH, :func:`check_conditioning`) and degeneracy (amplification too
    LOW, :func:`check_insensitivity`) -- cost one extra evaluation per input in total, not two.

    Returns ``{}`` when nothing could be probed: a zero/non-finite output, a step too slow to
    probe, no scalar inputs, or every perturbation leaving the function's domain. An empty
    result is "no verdict", never "degenerate" -- both callers must treat it as a pass.
    """
    o0 = _num(output)
    if o0 is None or o0 == 0.0:
        return {}                       # a zero answer has no relative scale to amplify
    if base_seconds > _MAX_BASE_SECONDS:
        return {}                       # too expensive to probe; see check_conditioning
    amps: dict[str, float] = {}
    probed = 0
    for pk, val in inputs_used.items():
        if probed >= _MAX_PROBED_INPUTS:
            break
        v0 = _num(val)
        if v0 is None or v0 == 0.0:
            continue                    # a zero input has no relative perturbation either
        probed += 1
        try:
            trial = dict(inputs_used)
            trial[pk] = v0 * (1.0 + PROBE_REL)
            o1 = _num(call(trial))
        except Exception:  # noqa: BLE001 - a perturbation off-domain is not a verdict
            continue
        if o1 is None:
            continue
        amp = abs((o1 - o0) / o0) / PROBE_REL
        if math.isfinite(amp):
            amps[pk] = amp
    return amps


def check_insensitivity(func_name: str, inputs_used: dict[str, Any], output: Any,
                        amps: dict[str, float] | None) -> list[str]:
    """Degeneracy: does the graded answer depend on the case's inputs at all? ``[]`` if it does.

    This is the C41 "the graded value must depend on the inputs" gate, and it replaces an
    earlier implementation that tried to detect a "trivial limit" by comparing the answer to
    ``round(answer)``. That proxy was structurally wrong: ``gap = |v - round(v)|`` can never
    exceed 0.5, so a relative threshold made it fire on EVERY value above ~5e5, while any value
    below 1e-6 rounds to 0 and fired too. Measured over a 1094-case audit-failure corpus it
    produced 659 false positives against 7 genuine catches -- and one of those 7 was itself
    spurious (``nuclear_radius_fn`` returning 4.999999999999999 because A was a perfect cube:
    a perfectly well-determined answer that merely landed on an integer).

    Amplification is the right instrument because it measures the property the rule is named
    for. The degenerate case that motivated the rule -- a virial expansion ``Z = 1 - n*lam^3/(4*sqrt2)``
    evaluated where ``n*lam^3 ~ 6.5e-10`` -- moves the graded value by less than one float64 ulp
    when any input is perturbed, so every amplification is 0. ``nuclear_radius_fn`` gives 1/3.
    No magnitude threshold appears anywhere, so answers of 1e-49 and 1e14 are treated alike.
    """
    if not amps:
        return []                       # nothing probeable -> no verdict (fail-safe)
    pk = max(amps, key=amps.__getitem__)
    top = amps[pk]
    if top >= INSENSITIVITY_FLOOR:
        return []
    return [f"degenerate GT: no input moves the graded answer. The most influential input "
            f"{pk!r} has amplification {top:.3g} (a relative change of {PROBE_REL:g} in it "
            f"moves the output by {top * PROBE_REL:.3g} relative), and every other probed "
            f"input is weaker -- so the answer is pinned to a constant, every input of the "
            f"case is invisible to the grader, and a model answering the limiting value "
            f"scores correct without doing the physics ({func_name}). Resample into a regime "
            f"where the inputs actually determine the answer, or grade the departure from "
            f"the limit instead of the value"]


def check_conditioning(func_name: str, call: Callable[[dict[str, Any]], Any],
                       inputs_used: dict[str, Any], output: Any,
                       base_seconds: float = 0.0,
                       amps: dict[str, float] | None = None) -> list[str]:
    """Amplification of each scalar input into the output. ``[]`` when well conditioned.

    *call* re-executes the equation with a modified input dict and returns its output; any
    exception it raises for a perturbed input is treated as "not probeable" and skipped, never
    as a failure -- a perturbation that leaves the function's domain says nothing about the
    conditioning of the point we actually graded.

    *base_seconds* is how long the graded call itself took. Probing costs one extra evaluation
    per input, so on an ODE/quadrature step it multiplies GT time several-fold (measured: 380%
    when probing unconditionally). Steps slower than ``_MAX_BASE_SECONDS`` are therefore SKIPPED
    -- the defect this finds (an argument amplified into a sine or a huge phase) lives in cheap
    closed-form functions, so the coverage lost by skipping slow numerical routines is small and
    the time saved is large.
    """
    if amps is None:
        amps = probe_amplifications(call, inputs_used, output, base_seconds=base_seconds)
    if not amps:
        return []
    pk = max(amps, key=amps.__getitem__)
    amp = amps[pk]
    if amp <= AMPLIFICATION_LIMIT:
        return []
    digits = max(1, int(math.ceil(math.log10(amp) + 2)))
    return [f"ill-conditioned GT: a relative change of {PROBE_REL:g} in input {pk!r} moves the "
            f"output by {amp * PROBE_REL:.3g} relative (amplification {amp:.3g}). The prompt "
            f"would have to print {pk!r} to ~{digits} significant figures for the answer to be "
            f"determined to the 1% grading band, so a solver reading the stated value cannot "
            f"reach the frozen GT ({func_name})"]
