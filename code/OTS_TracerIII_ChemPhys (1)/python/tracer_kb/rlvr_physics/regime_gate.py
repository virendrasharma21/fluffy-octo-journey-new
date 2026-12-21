"""Deterministic physical-regime gate (plan2 CR-1/CR-1b; red_team_report2 FIX-R1/R2/R5).

Keeps fabricated / LLM-chosen inputs, the chosen corpus formula, and the resulting
ground truth in ONE consistent physical regime — classical vs relativistic vs
weak-field-gravity — so a Newtonian formula is never executed at v→c (the reproduced
~43x-wrong kinetic_energy_classical bug) and a weak-field gravity formula is never
executed near a Schwarzschild horizon. Pure, side-effect-free, no API key.

Two checkers (both return [] when OK; a non-empty list means "reject this step"):

  check_regime(func_name, inputs_used, quantity_kinds)
      dimensionless-ratio caps: v/c (classical ≤ 0.1, otherwise strictly sub-luminal)
      and GM/(r c²) (weak-field gravity < 0.01). Ratios needing inputs that are not
      derivable are simply skipped — never a false rejection.

  eval_preconditions(eq_data, inputs_used)
      evaluates each binding=='hard' implicit_constraint `condition_evaluable`
      predicate against the inputs under an AST whitelist; returns the ones that
      evaluate to False. Unevaluable predicates (missing symbol, unparseable) are
      skipped, so this never over-rejects — but the skip is RECORDED, readable via
      skip_report(), because silent skipping is how a corpus-wide dormancy hid (see
      the note above _SKIPPED). A skip is diagnostic; it never enters a return value.

The classical/relativistic split is NOT present in the DKG (the top-level `regime`
field is null on all 3116 equations), so the curated func-name sets below are the
authority for it. Unlisted velocity consumers default to the permissive sub-luminal
band, so a new corpus function is never wrongly rejected — only clear classical-at-
relativistic-v / weak-field-at-strong-gravity cases are caught.
"""
from __future__ import annotations

import ast
import json
import math
import sys
from pathlib import Path
from typing import Any

__all__ = ["check_regime", "check_output_regime", "check_scale_plausibility",
           "check_gt_integrity", "check_output_plausibility",
           "eval_preconditions", "eval_predicates",
           "check_residual_is_structural_zero",
           "unevaluable_hard_predicates", "is_structurally_unevaluable",
           "hard_predicates", "skip_report", "velocity_cap", "BETA_CLASSICAL", "C_LIGHT"]

# --- constants (exact c; CODATA-2018 for the rest; local so the gate imports nothing) ---
C_LIGHT = 2.99792458e8        # m/s
_G = 6.67430e-11              # m^3 kg^-1 s^-2

# Non-relativistic velocity consumers: |v|/c must stay <~ 0.1 (classical KE relative
# error ~= 0.75*beta^2 < ~1% at beta = 0.1). Keyed on EXACT func_name (not substrings)
# so a relativistic function is never mistakenly capped.
_CLASSICAL_V = frozenset({
    "kinetic_energy_classical", "momentum_classical",
    "galilean_transformation", "galilean_velocity_transformation",
    "galilean_acceleration_invariance", "galilean_momentum_transformation",
    "galilean_kinetic_energy_transformation",
    "centripetal_force", "centripetal_acceleration",
    "power_mechanical", "linear_drag_force", "turbulent_drag_force",
    "stokes_drag_force", "lagrangian_free_particle",
})
BETA_CLASSICAL = 0.1
_BETA_SUBLUMINAL = 1.0 - 1e-9

# Weak-field (Newtonian) gravity consumers: GM/(r c^2) must stay < 0.01.
# (Real corpus stems — verified; there is no `newtonian_gravitational_*` family.)
_NEWTONIAN_GRAV = frozenset({
    "gravitational_potential_energy", "escape_velocity",
    "escape_speed_from_potential", "orbital_energy",
    "orbital_velocity_circular", "kepler_third_law_period",
})
_COMPACTNESS_WEAK = 0.01


def _nums(inputs: dict[str, Any], kinds: dict[str, str], kind: str) -> list[float]:
    out: list[float] = []
    for k, x in inputs.items():
        if kinds.get(k) == kind and isinstance(x, (int, float)) and not isinstance(x, bool):
            out.append(float(x))
    return out


def velocity_cap(func_names) -> float | None:
    """Max |v| (m/s) admissible for a slice that consumes a velocity input, based on the
    strictest consuming function: 0.1c when any non-relativistic velocity consumer is
    present, else None (no cap — relativistic/unknown functions may go up to ~c)."""
    for fn in func_names:
        if fn in _CLASSICAL_V:
            return BETA_CLASSICAL * C_LIGHT
    return None


def check_regime(func_name: str, inputs_used: dict[str, Any],
                 quantity_kinds: dict[str, str]) -> list[str]:
    """Dimensionless-ratio regime caps. Returns a list of violation strings ([] = OK)."""
    viol: list[str] = []
    fn = (func_name or "").strip()

    # --- v/c gate ---
    vels = _nums(inputs_used, quantity_kinds, "velocity")
    if vels:
        beta = max(abs(v) for v in vels) / C_LIGHT
        if fn in _CLASSICAL_V:
            if beta > BETA_CLASSICAL:
                viol.append(f"v/c={beta:.4g} exceeds classical band {BETA_CLASSICAL} for {fn}")
        elif beta >= _BETA_SUBLUMINAL:
            viol.append(f"v/c={beta:.4g} >= 1 (super-luminal) for {fn}")

    # --- GM/(r c^2) compactness gate (weak-field gravity only) ---
    if fn in _NEWTONIAN_GRAV:
        masses = _nums(inputs_used, quantity_kinds, "mass")
        lengths = [x for x in _nums(inputs_used, quantity_kinds, "length") if x]
        if masses and lengths:
            M = max(masses)
            r = min(abs(x) for x in lengths)
            if r > 0:
                comp = _G * M / (r * C_LIGHT * C_LIGHT)
                if comp > _COMPACTNESS_WEAK:
                    viol.append(
                        f"GM/rc^2={comp:.4g} exceeds weak-field band {_COMPACTNESS_WEAK} for {fn}")

    # --- hard sign invariants (every regime; run on both fabricated & LLM paths) ---
    # Negative mass or non-positive absolute temperature is unphysical in ANY regime
    # and silently yields e.g. a negative kinetic energy (plan2 CR-8 / FIX-R4).
    for _k, _label in (("mass", "mass"), ("temperature", "absolute temperature")):
        bad = [x for x in _nums(inputs_used, quantity_kinds, _k) if x <= 0]
        if bad:
            viol.append(f"{_label} must be > 0, got {bad[0]:.4g} for {fn}")
    return viol


# --- post-execution OUTPUT regime gate (finite-but-physically-impossible results) ---
# The NaN/Inf check in ground_truth rejects non-finite outputs, but a corpus formula evaluated
# OUTSIDE its domain returns a FINITE garbage number that then gets enshrined as graded GT:
#   - a QCD/QED running coupling alpha past the Landau pole (scale below ~Lambda_QCD): alpha explodes
#     to ~1e11 or goes negative (observed: qcd_running_coupling_one_loop at mu=1e-10 GeV -> 5.87e11).
#   - a Lambda_QCD extractor returning an absurd energy (observed: lambda_qcd_from_rg_ode -> 5.45e8 GeV;
#     the corpus function itself was buggy, yet the value was still enshrined and graded as truth).
# Keyed on EXACT func_name (curated sets) so an ordinary corpus function is NEVER wrongly rejected.
_COUPLING_OUTPUT_FUNCS = frozenset({
    "qcd_running_coupling_one_loop", "qcd_running_coupling_two_loop",
    "alpha_s_three_loop_rg_ode", "alpha_s_two_loop_ode",
    "alpha_s_flavor_threshold_running", "qcd_alpha_s_fn",
    "strong_coupling_at_mz", "qed_running_coupling",
})
# alpha_s/alpha_em are O(0.1-1) perturbatively. This was 3.0, which admitted alpha_s = 1.285
# (bad-physics audit, case_140556) -- a value whose OWN answer key wrote "the resulting coupling
# exceeds unity" while the gate passed it. A coupling at or above 1 makes the loop expansion it
# is computed from meaningless, so 1.0 is the physical boundary, not 3.0 (FIX-3).
_COUPLING_PERT_MAX = 1.0
_LAMBDA_OUTPUT_FUNCS = frozenset({
    "lambda_qcd_from_rg_ode", "lambda_msbar_two_loop", "lambda_msbar_2loop_rootfind",
})
_LAMBDA_MIN_GEV, _LAMBDA_MAX_GEV = 1e-3, 100.0   # Lambda_QCD ~ 0.1-0.3 GeV; this band is generous


def check_output_regime(func_name: str, output: Any) -> list[str]:
    """Post-execution sanity on the COMPUTED GT output. Returns [] when OK; a non-empty list means
    'do NOT enshrine this step as ground truth' (the result is finite but physically impossible).
    Only the curated QCD/QED coupling and Lambda_QCD producers are checked, so normal functions are
    untouched. Complements the NaN/Inf gate, which a finite-but-garbage value slips past."""
    fn = (func_name or "").strip()
    if not isinstance(output, (int, float)) or isinstance(output, bool):
        return []
    out = float(output)
    if not math.isfinite(out):
        return []  # the NaN/Inf gate in ground_truth already handles this
    if fn in _COUPLING_OUTPUT_FUNCS and (out <= 0.0 or out > _COUPLING_PERT_MAX):
        return [f"non-perturbative coupling alpha={out:.4g} from {fn} "
                f"(perturbative range 0 < alpha <= {_COUPLING_PERT_MAX}; scale is below "
                f"Lambda_QCD / past the Landau pole)"]
    if fn in _LAMBDA_OUTPUT_FUNCS and not (_LAMBDA_MIN_GEV <= out <= _LAMBDA_MAX_GEV):
        return [f"implausible Lambda_QCD={out:.4g} GeV from {fn} "
                f"(expected ~{_LAMBDA_MIN_GEV}..{_LAMBDA_MAX_GEV} GeV)"]
    return []


# --- DECLARATIVE output plausibility (bad-physics audit FIX-2) ------------------------------
# check_output_regime above is keyed on curated func-name sets. That is safe but does not
# scale: of the 24 root-cause functions in the bad-physics audit of 20,049 stumped cases,
# 23 were in no set at all, so every one of these finite-but-impossible values was enshrined
# as graded ground truth:
#     flrw_metric_scale_factor_lambda  a(t) = 1.79769e308   (DBL_MAX -- and math.isfinite says True)
#     magnetic_tower_jet_velocity      v    = 8.95e12 m/s   (2.99e4 x c)
#     led_wall_plug_efficiency         eta  = 5.13e6        (documented [0,1])
#     wilson_gauge_action              g    = 20.92         (loop expansion meaningless)
# This gate is keyed on METADATA the corpus already carries -- `return_unit` and the range
# stated in its own `:return:` line -- so it covers the whole corpus and re-derives whenever
# the corpus changes. Generated by scripts/physics_input_domain_sync.py.
_OBOUNDS_PATH = Path(__file__).resolve().parents[3] / "data" / "File" / "_physics_output_bounds.json"
_OBOUNDS_CACHE: dict[str, Any] | None = None

# |out| above this is not a physical answer, it is float64 running out of room. Must be an
# explicit magnitude test: DBL_MAX is a FINITE float, so `math.isfinite` returns True for it
# and the NaN/Inf gate in ground_truth waves it through (26 of 27 flrw cases).
_OVERFLOW_CEILING = 1e300

# Speeds that may legitimately exceed c, so the |v| <= c cap must not touch them. Per the
# audit's own scope correction: a PHASE velocity above c is textbook (plasma above the plasma
# frequency, a waveguide below cutoff, an n<1 metamaterial) and carries no information; a
# GROUP velocity can exceed c or go negative in anomalous dispersion; a four-velocity
# component is gamma*v and unbounded by construction. The audit's superluminal finding was
# scoped to BULK/SIGNAL speeds (Alfven speed, jet propagation, velocity dispersion) and this
# set is the machine-readable form of that scoping.
_SUPERLUMINAL_OK = frozenset({
    "waveguide_phase_velocity", "mhd_wave_phase_diagram", "fluid_gravity_wave_phase",
    "rossby_wave_phase_speed",
    "wave_group_velocity_general", "wave_packet_group_velocity", "waveguide_group_velocity",
    "gravity_wave_group_velocity_deep", "phonon_group_velocity",
    "four_velocity",
    "probability_current_1d", "slow_light_group_index",
})
# em_wave_relation_E_B is deliberately NOT exempt. It returns E0/B0, which is c in vacuum and
# c/n <= c in an ordinary dielectric -- the two media its own docstring names, and the two the
# audit's cases pinned in prose. FIX-6 additionally derives E0 from B0 so the ratio is correct
# by construction; keeping the cap is defence in depth. An n<1 metamaterial case would need an
# explicit exemption here, which is the right place to argue for it.


def _output_bounds() -> dict[str, Any]:
    global _OBOUNDS_CACHE
    if _OBOUNDS_CACHE is None:
        try:
            raw = json.loads(_OBOUNDS_PATH.read_text(encoding="utf-8"))
            speed = raw.get("speed") or {}
            # `speed` maps func_name -> metres-per-second per its OWN return unit. Tolerate the
            # older list form (implicitly m/s) so a stale artifact degrades to the m/s-only
            # behaviour instead of disabling the cap outright.
            if isinstance(speed, (list, tuple)):
                speed = {str(k): 1.0 for k in speed}
            _OBOUNDS_CACHE = {"unit_interval": frozenset(raw.get("unit_interval") or ()),
                              "speed": {str(k): float(v) for k, v in speed.items()}}
        except Exception:  # noqa: BLE001 — a missing artifact must not break GT execution
            _OBOUNDS_CACHE = {"unit_interval": frozenset(), "speed": {}}
    return _OBOUNDS_CACHE


def check_output_plausibility(func_name: str, output: Any) -> list[str]:
    """Declarative sanity on the computed GT output. `[]` when OK.

    Complements `check_output_regime` (curated QCD/QED sets) rather than replacing it. A
    function absent from every table is untouched, so an ordinary case is never rejected.
    """
    fn = (func_name or "").strip()
    if isinstance(output, bool) or not isinstance(output, (int, float)):
        return []
    out = float(output)
    if not math.isfinite(out):
        return []                      # the NaN/Inf gate in ground_truth owns this
    viol: list[str] = []
    b = _output_bounds()

    if abs(out) > _OVERFLOW_CEILING:
        viol.append(f"output {out:.6g} from {fn} is at the float64 ceiling "
                    f"(|out| > {_OVERFLOW_CEILING:.0g}); any nudge to the inputs gives inf, so "
                    f"this is an overflow artefact, not a physical value")

    scale = b["speed"].get(fn)
    if scale is not None and fn not in _SUPERLUMINAL_OK:
        # Compare in SI. faber_jackson_velocity_dispersion returns km/s, so a bare |out| > c
        # test in the function's own unit would only fire above 1000 c and the audit's
        # sigma > c cases would pass untouched.
        si = abs(out) * scale
        if si > C_LIGHT:
            viol.append(f"output {out:.6g} from {fn} is superluminal ({si / C_LIGHT:.4g} x c); "
                        f"its return_unit is a speed and it is not a phase/group/four-velocity")

    if fn in b["unit_interval"] and abs(out) > 1.0:
        viol.append(f"output {out:.6g} from {fn} breaches the range its own :return: documents "
                    f"(|out| <= 1)")

    return viol


# --- characteristic-scale plausibility (homonym-binding guard; case_518) -------------------
# A parameter / output whose physical magnitude is PINNED by the quantity it represents (a
# crystallographic lattice constant is ~0.1-1 nm; an interplanar d-spacing likewise) can be
# silently wired to a SAME-NAMED variable from a DIFFERENT domain. case_518: the lattice
# constant `a` of d_spacing_cubic was bound to `var:a--length`, a tokamak MINOR RADIUS valid
# over 0.1-3 m -- so the fabricator drew an in-range-but-wrong-quantity 0.6482 m and the GT
# (d = 0.18 m) was enshrined ~1e9 too large, failing every correct solver. These checks are
# the homonym guard: GENEROUS curated bounds (cover all real materials) keyed on EXACT
# func_name / (func_name, param_key) -- an unlisted function/param is untouched, so an
# ordinary case is NEVER wrongly rejected. Extend the tables as new pinned-scale families
# are identified. UNITS: bounds are in the corpus @enforce_units code-true unit for that
# func (the unit the GT actually computes in), i.e. SI metres here.
_INPUT_SCALE_BOUNDS: dict[tuple[str, str], tuple[float, float]] = {
    ("d_spacing_cubic", "a"): (1e-12, 1e-7),
    ("d_spacing_hexagonal", "a"): (1e-12, 1e-7),
    ("d_spacing_hexagonal", "c_lat"): (1e-12, 1e-7),
    ("d_spacing_tetragonal", "a"): (1e-12, 1e-7),
    ("d_spacing_tetragonal", "c_lat"): (1e-12, 1e-7),
    ("d_spacing_orthorhombic", "a"): (1e-12, 1e-7),
    ("d_spacing_orthorhombic", "b"): (1e-12, 1e-7),
    ("d_spacing_orthorhombic", "c_lat"): (1e-12, 1e-7),
}
_OUTPUT_SCALE_BOUNDS: dict[str, tuple[float, float]] = {
    "d_spacing_cubic": (1e-12, 1e-7),
    "d_spacing_hexagonal": (1e-12, 1e-7),
    "d_spacing_tetragonal": (1e-12, 1e-7),
    "d_spacing_orthorhombic": (1e-12, 1e-7),
    # Greenwald tokamak density: the corpus _return='m^-3' is WRONG -- the function returns the
    # COEFFICIENT of 10^20 m^-3 (case_299: 3.187 stamped 'm^-3' is really 3.187e20 m^-3), so the
    # raw output is ~1e20 too small to be a real plasma density. This surfaces the mislabel until
    # the function's _return / body is corrected; a genuine ~1e20 m^-3 density then passes.
    "greenwald_density_fn": (1e15, 1e23),
    "greenwald_density_limit": (1e15, 1e23),
}
# General-purpose backstop margin: when the DKG declares an output variable's valid_range,
# a result more than this factor outside it is flagged (very wide, so only an orders-of-
# magnitude wrong-quantity result trips it -- never an ordinary in-band value).
_OUTPUT_RANGE_MARGIN = 1e3


def check_scale_plausibility(func_name: str, inputs_used: dict[str, Any],
                             output: Any = None,
                             output_range: dict | None = None) -> list[str]:
    """Reject a GT step whose input or output MAGNITUDE is physically implausible for the
    quantity the function computes -- the homonym/wrong-variable-binding guard (case_518).
    Returns [] when OK. Uses curated per-func bounds (never touches an unlisted function) plus
    an optional generous check against the DKG-declared output valid_range. Bounds are in the
    func's code-true (@enforce_units) unit, i.e. the unit the GT value is already in."""
    fn = (func_name or "").strip()
    viol: list[str] = []
    for pk, val in (inputs_used or {}).items():
        if not isinstance(val, (int, float)) or isinstance(val, bool):
            continue
        b = _INPUT_SCALE_BOUNDS.get((fn, pk))
        if b and val != 0 and not (b[0] <= abs(float(val)) <= b[1]):
            viol.append(f"input {pk}={float(val):.4g} implausible for {fn} (expected |{pk}| in "
                        f"[{b[0]:.1g}, {b[1]:.1g}]; likely a wrong-quantity / homonym-variable binding)")
    if isinstance(output, (int, float)) and not isinstance(output, bool) and math.isfinite(float(output)):
        o = float(output)
        b = _OUTPUT_SCALE_BOUNDS.get(fn)
        if b and o != 0 and not (b[0] <= abs(o) <= b[1]):
            viol.append(f"output {o:.4g} implausible for {fn} (expected in [{b[0]:.1g}, {b[1]:.1g}])")
        if output_range and o != 0:
            try:
                lo, hi = float(output_range.get("min")), float(output_range.get("max"))
                if math.isfinite(lo) and math.isfinite(hi) and lo < hi and (lo, hi) != (0.0, 0.0):
                    if abs(o) > abs(hi) * _OUTPUT_RANGE_MARGIN or (lo > 0 and abs(o) < lo / _OUTPUT_RANGE_MARGIN):
                        viol.append(f"output {o:.4g} far outside declared range [{lo:.3g}, {hi:.3g}] for {fn}")
            except (TypeError, ValueError):
                pass
    return viol


# --- GT-integrity: catastrophic-cancellation round-off floor (case_230 class) ----------------
# A GT whose formula SUBTRACTS a large known constant (an angle wrap `… - 2*pi`, a phase `… - pi`)
# annihilates its signal to round-off when the true result is far below that constant's float64
# resolution. case_230: `mean(perihelion_spacings) - 2*pi` for a near-Newtonian orbit returns
# exactly -1 ulp(2π) = -8.8818e-16 rad -- pure catastrophic-cancellation noise (wrong magnitude AND
# sign; the true advance is +7.4e-30). Such a GT is non-reproducible by honest arithmetic, so the
# prose lane is FORCED to confabulate a round-off "bridge" onto it (the hallucination). Reject the
# step here, at GT build, BEFORE prose authoring. Fires ONLY when BOTH (a) the formula subtracts a
# recognized cancellation constant AND (b) |output| sits within K ulp of that constant -- so a
# normal-magnitude result, an exact structural zero, or a legitimately-tiny result from a
# non-cancelling formula (graded by relative tolerance) is NEVER touched. Generalizes the
# safe_integrate/safe_quad hardening from quadrature to any "subtract-a-known-constant" GT.
_PI = math.pi
_TWO_PI = 2.0 * math.pi
_CANCEL_FLOOR_ULP = 8        # reject |output| <= K * ulp(constant) (~7e-15 at the 2π scale)
# A quadrature or ODE solve does NOT cancel to one ulp: it accumulates round-off across many
# evaluations, so its noise floor is ~1e3 ulp, not ~1 ulp. case_520 shipped a perihelion advance
# of 7.4607e-13 rad = 840*ulp(2π) obtained by subtracting 2π from a numerically integrated phase;
# the true advance is 1.941e-35 rad, i.e. 2e-20 ulp and utterly unresolvable in float64. The 8-ulp
# floor is 7.1e-15 there, so the key passed at 105x above it. The bound was correct for the
# single-subtraction case it was written against (case_230) and an order of magnitude too tight
# for every numerically-integrated one.
_CANCEL_FLOOR_ULP_NUMERIC = 4096
# Markers that the value reaching the subtraction came out of an iterative/quadrature routine.
_NUMERIC_METHOD_MARKERS = (
    "quad(", "dblquad", "tplquad", "fixed_quad", "quadrature(", "romberg",
    "solve_ivp", "odeint", "ode(", "simpson", "trapezoid", "trapz", "cumulative_trapezoid",
    "newton(", "brentq", "fsolve", "root_scalar", "minimize", "integrate.",
)
_EPS = 2.220446049250313e-16          # float64 machine epsilon
_RESIDUAL_EPS_FLOOR = 4096            # a residual within this many eps of 0 IS zero
_TWO_PI_MARKERS = (
    "-2*math.pi", "-2.0*math.pi", "-2*np.pi", "-2.0*np.pi", "-2*_np.pi", "-2.0*_np.pi",
    "-2*numpy.pi", "-2.0*numpy.pi", "-2*pi", "-2.0*pi", "-tau",
)
_PI_MARKERS = ("-math.pi", "-np.pi", "-_np.pi", "-numpy.pi", "-pi")


def _ulp(x: float) -> float:
    try:
        return math.ulp(abs(float(x))) if x else math.ulp(1.0)
    except (AttributeError, ValueError):  # pragma: no cover - py<3.9 fallback
        return (abs(float(x)) or 1.0) * 2.0 ** -52


def _subtracted_cancellation_constant(formula: str) -> tuple[str, float] | None:
    """If `formula` subtracts a recognized large constant (2π or π -- the angle / phase wraps that
    drive catastrophic cancellation), return (name, value); else None. De-spaced substring match;
    2π is tested first since its markers are a superset of π's."""
    if not formula:
        return None
    f = formula.lower().replace(" ", "")
    if any(m in f for m in _TWO_PI_MARKERS):
        return ("2*pi", _TWO_PI)
    if any(m in f for m in _PI_MARKERS):
        return ("pi", _PI)
    return None


def check_gt_integrity(func_name: str, formula: str, output: Any) -> list[str]:
    """Reject a GT step that is catastrophic-cancellation round-off rather than physics: its formula
    subtracts a large known constant AND |output| sits at/below that constant's float64 resolution
    floor (case_230: `mean(spacings) - 2π` = -1 ulp(2π)). Returns [] when OK. BOTH conditions must
    hold, so a normal-magnitude result, an exact structural zero, or a legitimately-tiny result from
    a non-cancelling formula is never rejected. Pure, side-effect-free, no API key."""
    if not isinstance(output, (int, float)) or isinstance(output, bool):
        return []
    o = float(output)
    if o == 0.0 or not math.isfinite(o):
        return []  # exact zero is structural; NaN/Inf is the finiteness gate's job
    hit = _subtracted_cancellation_constant(formula or "")
    if not hit:
        return []
    name, const = hit
    f = (formula or "").lower().replace(" ", "")
    numeric = any(m in f for m in _NUMERIC_METHOD_MARKERS)
    k = _CANCEL_FLOOR_ULP_NUMERIC if numeric else _CANCEL_FLOOR_ULP
    floor = k * _ulp(const)
    if abs(o) <= floor:
        how = ("a numerically integrated value (error accumulates over many evaluations, so the "
               "noise floor is ~1e3 ulp, not ~1 ulp)" if numeric else "a closed-form value")
        return [f"catastrophic-cancellation round-off: |output|={abs(o):.4g} within "
                f"{k}*ulp of the {name}≈{const:.6g} the formula subtracts from {how} "
                f"(floor {floor:.3g}) -- true signal is below float64 resolution, so the GT is "
                f"round-off noise, not physics ({func_name})"]
    return []


# Cancellation floor measured against the step's OWN working scale rather than a named
# constant. 64*eps ~ 1.4e-14 relative: a result this far below the largest number the function
# actually computed cannot carry signal, because every double-precision operation that produced
# it already carried ~1 ulp of error at that larger scale.
_CANCEL_REL_FLOOR = 64.0 * sys.float_info.epsilon


def check_cancellation_vs_intermediates(func_name: str, output: Any,
                                        intermediates: Any) -> list[str]:
    """Reject a GT that is round-off dust relative to the function's OWN working scale.

    ``check_gt_integrity`` catches this only when the FORMULA STRING literally subtracts pi/2pi
    -- so it is blind whenever the subtraction happens inside a solver, which is exactly where
    the measured failures live:

      * case_1024 (perihelion): 6.283185307179561 - 6.283185307179586 = -2.4869e-14 rad, i.e.
        -28 ulp of 2*pi, produced INSIDE an ODE solve. The true advance is 5.76e-38 rad; the
        graded number is 23 orders of magnitude too large and of the wrong sign.
      * case_1565 (PPN apsidal advance): 2*quadrature - 2*pi = 9 ulp of 2*pi. Re-running the
        same integral gives 10 ulp -- the "answer" is not stable between runs.

    In both, the intermediates the tracer already captured hold the ~6.28 operands while the
    output is ~1e-14. That ratio is the signal, and it needs no re-run, no solver introspection
    and no formula parsing. Returns ``[]`` unless the output is BOTH far below the working
    scale AND that scale is genuinely large, so a legitimately tiny answer computed from
    legitimately tiny inputs is never touched.
    """
    if not isinstance(output, (int, float)) or isinstance(output, bool):
        return []
    o = abs(float(output))
    if o == 0.0 or not math.isfinite(o):
        return []                       # exact zero is structural; NaN/Inf is elsewhere
    if not isinstance(intermediates, dict) or not intermediates:
        return []
    scale = 0.0
    for v in intermediates.values():
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            continue
        av = abs(float(v))
        if math.isfinite(av):
            scale = max(scale, av)
    if scale <= 1.0:
        # No large operand was ever formed, so there was nothing to cancel: a small result
        # here is the physics, not its debris.
        return []
    floor = _CANCEL_REL_FLOOR * scale
    if o <= floor:
        return [f"round-off dust: |output|={o:.4g} is below the float64 noise floor "
                f"{floor:.3g} of this function's own working scale ({scale:.6g}) -- the value "
                f"is the residue of cancelling numbers ~{scale:.3g}, not a computed physical "
                f"quantity, and is not reproducible run-to-run ({func_name})"]
    return []


def check_residual_is_structural_zero(func_name: str, formula: str, output: Any) -> list[str]:
    """Reject a GT that is a residual which is ANALYTICALLY zero, shipped as machine epsilon.

    Distinct from `check_gt_integrity`: there the true answer is merely unresolvable, here it is
    exactly 0 and the float64 result is pure noise about it. case_1708 shipped 4.44089e-16 (= 2*eps)
    as the unitarity residual of a Cayley transform -- but the Cayley transform of a real
    skew-symmetric K is EXACTLY orthogonal, so ||U^T U - I|| is identically zero and every digit of
    the key is round-off. A residual/deviation formula whose output sits within a few thousand eps
    of zero is reporting the arithmetic's noise, not a physical quantity.

    Conservative by construction: it fires only on formulas that visibly compute a residual against
    an identity/reference (a norm of a difference, or an explicit `- eye/- identity/- 1`), so a
    genuinely tiny physical result from a non-residual formula is never touched."""
    if not isinstance(output, (int, float)) or isinstance(output, bool):
        return []
    o = float(output)
    if o == 0.0 or not math.isfinite(o):
        return []                      # an exact 0 is the honest answer, not a defect
    f = (formula or "").lower().replace(" ", "")
    if not f:
        return []
    residual_shape = (
        any(m in f for m in ("-np.eye", "-eye(", "-np.identity", "-identity(", "-_np.eye"))
        or (any(m in f for m in ("norm(", "linalg.norm", "abs(")) and "-" in f
            and any(m in f for m in ("residual", "unitar", "orthogon", "conserv", "invariant")))
    )
    if not residual_shape:
        return []
    floor = _RESIDUAL_EPS_FLOOR * _EPS
    if abs(o) <= floor:
        return [f"structural-zero residual: |output|={abs(o):.4g} <= {_RESIDUAL_EPS_FLOOR}*eps "
                f"({floor:.3g}); the formula computes a deviation from an exact identity, so the "
                f"true value is 0 and the key is float64 noise about it, not physics ({func_name})"]
    return []


# --- safe predicate evaluation for hard preconditions (FIX-R2) ---
_ALLOWED_NODES = (
    ast.Expression, ast.BoolOp, ast.UnaryOp, ast.BinOp, ast.Compare, ast.Call,
    ast.Name, ast.Load, ast.Constant,
    ast.And, ast.Or, ast.Not,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod, ast.FloorDiv, ast.USub, ast.UAdd,
    ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.Eq, ast.NotEq,
    # --- FIX-4 (bad-physics audit): 48 hard predicates across 38 equations were rejected
    # STRUCTURALLY by this whitelist, so they never ran once -- including
    # photonics_metamaterial_neg_index's `eps.real < 0 and mu.real < 0`, the defining
    # precondition of a negative-index metamaterial (5 cases, 100% bad). The rejected forms
    # are all ordinary, side-effect-free physics:
    #     Subscript (20)  v_vec[0]**2 + v_vec[1]**2 + v_vec[2]**2 < c**2   (vector speed caps)
    #     Attribute  (9)  eps.real < 0 / rho.shape == (4, 4)               (complex + array shape)
    #     In         (6)  bell_measurement in (0, 1, 2, 3)
    #     Is/IsNot  (10)  (sphere is None) != (cylinder is None)           (either-or arguments)
    #     IfExp      (2)  (orbital_z if orbital_z is not None else z) > 0
    #     List       (1)  min([5.431, 5.653, 3.615]) > 0
    # None can read state or call out; Attribute is additionally name-restricted below.
    ast.Subscript, ast.Attribute, ast.IfExp, ast.List, ast.Tuple,
    ast.In, ast.NotIn, ast.Is, ast.IsNot, ast.Slice,
)
_ALLOWED_FUNCS = {
    "abs": abs, "min": min, "max": max, "len": len,
    "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "log": math.log, "log10": math.log10, "exp": math.exp,
    "pi": math.pi, "e": math.e,
}
# Attribute access is allowed ONLY for these names. Everything else -- and every dunder --
# is refused, so `x.__class__.__mro__[1].__subclasses__()` and friends cannot be reached.
_ALLOWED_ATTRS = frozenset({"real", "imag", "shape", "ndim", "size", "T"})


def _safe_eval(expr: str, ns: dict[str, Any]):
    tree = ast.parse(expr, mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED_NODES):
            raise ValueError(f"disallowed node {type(node).__name__}")
        if isinstance(node, ast.Call) and not (
            isinstance(node.func, ast.Name) and node.func.id in _ALLOWED_FUNCS
        ):
            raise ValueError("disallowed call")
        if isinstance(node, ast.Attribute) and node.attr not in _ALLOWED_ATTRS:
            raise ValueError(f"disallowed attribute .{node.attr}")
    env = dict(_ALLOWED_FUNCS)
    env.update(ns)
    return eval(compile(tree, "<precondition>", "eval"), {"__builtins__": {}}, env)


def is_structurally_unevaluable(expr: str) -> str:
    """`""` when `expr` could evaluate given the right names; a reason when it never can.

    Separates the TWO reasons `eval_predicates` skips a predicate, which the original
    catch-all conflated (FIX-4):

      * **NameError** -- a symbol is not bound for THIS call (a multi-equation slice binds
        only the inputs it uses). Legitimate, transient, correctly skipped in silence.
      * **AST rejection / SyntaxError** -- the predicate cannot be parsed or is refused by the
        whitelist. PERMANENT: no input set will ever make it run. That is a corpus defect
        wearing the costume of a clean pass, and it is what let a 100%-bad function ship.

    Only the second is reportable, so widening `_ALLOWED_NODES` above shrinks this to a
    regression guard for predicates added later.
    """
    expr = (expr or "").strip()
    if not expr:
        return ""
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as exc:
        return f"unparseable ({exc.msg})"
    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED_NODES):
            return f"disallowed node {type(node).__name__}"
        if isinstance(node, ast.Call) and not (
            isinstance(node.func, ast.Name) and node.func.id in _ALLOWED_FUNCS
        ):
            return "disallowed call"
        if isinstance(node, ast.Attribute) and node.attr not in _ALLOWED_ATTRS:
            return f"disallowed attribute .{node.attr}"
    return ""


# --- skip telemetry (diagnostic ONLY — never reaches a caller's violation list) ---
# A predicate that cannot be EVALUATED is not a predicate that FAILED. Skipping stays
# silent by design so the gate never over-rejects, but that silence is exactly how a
# corpus-wide dormancy survived unnoticed: `condition_evaluable` strings are written
# against the docstring `param_name` (`Z`, `E_MeV`) while `inputs_used` carries the
# lowercase `param_key` (`z`, `e_mev`), so the lookup raises NameError and the predicate
# is dropped. Half the physics corpus's hard preconditions never executed.
#
# These counters exist so that dormancy is MEASURABLE. They must never be folded into
# eval_predicates' return value: ground_truth.py feeds it straight into `gate_viol`,
# which sets status="failed" and drops the step. A skipped predicate reported as a
# failed one would kill every case carrying a name-mismatched predicate, with an error
# string claiming a precondition failed when nothing was ever evaluated.
_SKIPPED: dict[str, dict[str, Any]] = {}


def _record_skip(expr: str, exc: BaseException, ns: dict[str, Any]) -> None:
    rec = _SKIPPED.get(expr)
    if rec is None:
        rec = {"reason": f"{type(exc).__name__}: {exc}", "count": 0, "bound_names": sorted(ns)}
        _SKIPPED[expr] = rec
    rec["count"] += 1


def skip_report(reset: bool = False) -> dict[str, Any]:
    """Predicates `eval_predicates` could not evaluate, with reason and hit count.

    Diagnostic surface for the precondition-dormancy audit. The GT gate never consults
    it; a non-empty report means predicates are silently not running, not that inputs
    are bad. `reset=True` clears the accumulator (use between measured runs)."""
    report = {
        "total_skips": sum(r["count"] for r in _SKIPPED.values()),
        "distinct_predicates": len(_SKIPPED),
        "detail": {k: dict(v) for k, v in _SKIPPED.items()},
    }
    if reset:
        _SKIPPED.clear()
    return report


def eval_predicates(predicates, inputs_used: dict[str, Any]) -> list[str]:
    """Return the subset of `predicates` (condition_evaluable strings) that evaluate to
    False against inputs_used. These predicates are the cross-input COUPLINGS (e.g.
    'n*wavelength <= 2*d_spacing', 'T < Tc') — one input forcing a tighter range on
    another. Unevaluable predicates (missing symbol / unparseable) are skipped, so this is
    conservative — and recorded in `skip_report()`, never in the returned list. Shared by
    eval_preconditions (GT gate) and the value-chooser cross-check."""
    ns: dict[str, Any] = {}
    for k, v in inputs_used.items():
        # FIX-4: scalars only was too narrow. Widening `_ALLOWED_NODES` to Subscript/Is/In
        # accomplishes nothing if a vector input is never BOUND -- `v_vec[0]**2 + ... < c**2`
        # would still NameError-skip, which is how 20 vector speed caps stayed dormant. Bind
        # the types those predicates actually test: sequences (indexing), None (`is None`
        # either-or arguments), str (`geometry != 'annulus'`), complex (`eps.real < 0`).
        # bool is still excluded: True would silently satisfy a `> 0` numeric test.
        if isinstance(v, bool):
            continue
        if isinstance(v, (int, float, complex, str, list, tuple)) or v is None:
            ns[k] = v
            ns.setdefault(k.lower(), v)
    failed: list[str] = []
    for expr in predicates:
        expr = (expr or "").strip()
        if not expr:
            continue
        try:
            ok = bool(_safe_eval(expr, ns))
        except Exception as exc:  # noqa: BLE001 — unevaluable -> skip, never over-reject
            _record_skip(expr, exc, ns)
            continue
        if not ok:
            failed.append(expr)
    return failed


_IDOM_PATH = Path(__file__).resolve().parents[3] / "data" / "File" / "_physics_input_domain.json"
_IDOM_CACHE: dict[str, Any] | None = None


def _corpus_input_domain(func_name: str) -> dict[str, Any]:
    """`input_domain` for one corpus function, from the canonical `_physics_input_domain.json`.

    The DKG equation nodes do NOT carry a top-level ``input_domain`` key --
    ``dkg_physics_input_domain_apply.py`` projects the corpus bands into
    ``implicit_constraints`` and variable ``valid_range`` instead. So reading
    ``eq_data["input_domain"]`` alone found nothing on all 3078 equations and this checker was
    inert regardless of the enforcement flag (stump-audit-4). Fall back to the corpus file.
    """
    global _IDOM_CACHE
    if _IDOM_CACHE is None:
        try:
            _IDOM_CACHE = json.loads(_IDOM_PATH.read_text(encoding="utf-8"))
        except Exception:
            _IDOM_CACHE = {}
    return _IDOM_CACHE.get(func_name) or {}


def check_input_domain_bands(eq_data: dict[str, Any],
                             inputs_used: dict[str, Any]) -> list[str]:
    """Every input against its OWN declared ``input_domain`` min/max. ``[]`` when all inside.

    ENFORCED by default since stump-audit-4 (opt out with ``PHYSICS_ENFORCE_INPUT_DOMAIN=0``).
    The band is otherwise enforced only as a FABRICATOR SAMPLING range:
    ``eval_preconditions`` reads just the ``binding == "hard"`` ``condition_evaluable``
    predicates, so a value that did not come from the sampler was never checked against the
    declared band at all. The measured consequences:

        drag_coefficient_sphere_empirical declares  Re max = 1e6
        case_1704 executed it at            Re = 1.88e8    (188x outside, via reynolds_number)
        its only hard predicate is          `re > 0`

        courant_factor_gr declares          alpha_lapse max = 2.0
        case_199 executed it at             alpha_lapse = 517498      (259000x outside)

        dirac_hydrogen_fine_structure declares  n max = 30
        case_1948 executed it at                n = 54, j = 5.9621 (j must be half-odd-integer)

    The bands were auto-derived ("quantity-kind-floor+reviewed", "general-wide+reviewed"), so
    enforcing can reject cases that would previously have shipped. Read `band_shadow_log()`
    after a batch to triage; set the env var to "0" to fall back to shadow mode.
    """
    dom = (eq_data.get("input_domain") or {}).get("params") or {}
    if not dom:
        fn = (eq_data.get("func_name") or "").strip()
        if fn:
            dom = (_corpus_input_domain(fn).get("params") or {})
    if not dom:
        return []
    # `inputs_used` is keyed on param_key (lower-cased param_name unless two params collide
    # only by case); the corpus file is keyed on param_name. Index both, but NEVER case-fold a
    # name whose lower-case form is ambiguous -- that is the homonym trap `_sig_filter` hit.
    _lc: dict[str, Any] = {}
    _ambiguous = {k.lower() for k in dom if sum(1 for j in dom if j.lower() == k.lower()) > 1}
    for k, v in dom.items():
        if k.lower() not in _ambiguous:
            _lc[k.lower()] = v
    dom = {**_lc, **dom}
    out: list[str] = []
    for pk, val in inputs_used.items():
        spec = dom.get(pk)
        if not isinstance(spec, dict):
            continue
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            continue
        v = float(val)
        if not math.isfinite(v):
            continue
        lo, hi = spec.get("min"), spec.get("max")
        for bound, name, bad in ((lo, "min", lambda a, b: a < b), (hi, "max", lambda a, b: a > b)):
            if isinstance(bound, (int, float)) and not isinstance(bound, bool) \
                    and bad(v, float(bound)):
                factor = (abs(v / float(bound)) if bound else float("inf")) if name == "max" \
                    else (abs(float(bound) / v) if v else float("inf"))
                out.append(f"{pk}={v:.6g} is outside its declared input_domain {name}="
                           f"{float(bound):.6g} (by {factor:.3g}x)")
    return out


def hard_predicates(eq_data: dict[str, Any]) -> list[str]:
    """The equation's binding=='hard' condition_evaluable cross-input coupling predicates."""
    return [(ic.get("condition_evaluable") or "").strip()
            for ic in (eq_data.get("implicit_constraints") or [])
            if ic.get("binding") == "hard" and (ic.get("condition_evaluable") or "").strip()]


def eval_preconditions(eq_data: dict[str, Any], inputs_used: dict[str, Any]) -> list[str]:
    """Hard condition_evaluable predicates that FAIL for these inputs (CR-1b / FIX-R2)."""
    return [f"hard precondition failed: {p}"
            for p in eval_predicates(hard_predicates(eq_data), inputs_used)]


def unevaluable_hard_predicates(eq_data: dict[str, Any]) -> list[str]:
    """Hard predicates that can NEVER run, whatever the inputs (FIX-4).

    A corpus defect, not an input defect, so it depends only on `eq_data`. Separate from
    `eval_preconditions` on purpose: a FAILED precondition means "these inputs are wrong"
    and drops the step, while an UNEVALUABLE one means "this equation's stated physics has
    never been enforced" and is a fault in the equation that no case can fix. Conflating
    them would let a corpus-wide dormancy read as a run of ordinary rejections.

    Transient skips (an unbound symbol in a multi-equation slice) are deliberately NOT
    reported -- see `is_structurally_unevaluable`.
    """
    out: list[str] = []
    for p in hard_predicates(eq_data):
        why = is_structurally_unevaluable(p)
        if why:
            out.append(f"hard precondition can never be evaluated ({why}): {p}")
    return out
