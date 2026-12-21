"""Physics eval bridge: ground-truth EXECUTION (Cluster D) + input RANGES (Cluster A).

The physics corpus is TRUSTED code, so ground truth = call the REAL decorated
function from the imported module against the module's OWN namespace. This:
  * resolves every name (np, scipy const/special/integrate, sympy, module
    constants c/hbar/k_B/G, private helpers convert_units/_safe_derivative) that
    the finance sandbox lacks -- the Cluster-D NameError fix;
  * runs the @enforce_units wrapper + body exactly as authored;
  * handles non-scalar (tuple/list/ndarray/dict) returns natively (~991 fns),
    coerced component-wise -- the Cluster-D scalar-only fix.

The finance sandbox (_safety.py / executor.py) is left BYTE-FOR-BYTE intact; this
is a parallel physics executor the eval Pipeline selects when the DKG is physics.

Cluster A: fabrication ranges are driven off the LLM valid_range when present,
else a physical per-quantity_kind table whose floor is 0 / sub-unit (allowing
1e-10 m, 1e-19 J) -- NOT the finance max(lo, 0.001) floor that would forbid
Angstrom lengths and eV energies.
"""
from __future__ import annotations

import functools
import importlib.util
import inspect
import math
import sys
import threading
from collections import Counter
from pathlib import Path
from collections.abc import Sequence
from types import CodeType
from typing import Any, Callable

import numpy as np

from .branch_trace import fired_branch
from .types import GTComponent, GTValue

__all__ = [
    "load_physics_corpus",
    "PhysicsExecutor",
    "coerce_physics_result",
    "build_gt_value",
    "physics_range",
    "QUANTITY_RANGES",
]


def _as_finite_scalar(v: Any) -> float | None:
    """Coerce a value to a finite real float, or None if it is not a real 0-d scalar
    (rejects bool, complex, arrays, NaN/Inf). Used to keep only the genuinely-numeric
    intermediate locals of a corpus function."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        fv = float(v)
        return fv if math.isfinite(fv) else None
    if isinstance(v, np.generic):          # numpy scalar (np.float64, np.int64, ...)
        try:
            # np.complex128 is an np.generic with ndim 0, and float() on it SUCCEEDS --
            # silently returning the real part with only a ComplexWarning. That is worse
            # than dropping the local: `g = cgamma(complex(s, eta))` would be published as
            # 0.996788, which is neither |Gamma| (0.997541) nor |Gamma|^2 (0.995089), and an
            # ideal-response author transcribing it would state a number no formula produces.
            # The docstring already promised complex was rejected; the numpy branch never
            # checked. Surfaced by tracing nested closures, where complex intermediates live.
            if isinstance(v, (np.bool_, np.complexfloating)) or np.ndim(v) != 0:
                return None
            fv = float(v)
            return fv if math.isfinite(fv) else None
        except (TypeError, ValueError):
            return None
    return None


def _run_capturing_scalar_locals(
    fn: Callable[..., Any], kwargs: dict[str, Any],
) -> tuple[Any, dict[str, float], int | None]:
    """Call ``fn(**kwargs)`` and capture the finite real SCALAR local variables of fn's
    OWN frame at its return event -- the code-true intermediate values the corpus actually
    computed. Returns (result, {local_name: value}, fired_lineno).

    ``fired_lineno`` is the source line of the ``return`` the OUTER function exited from --
    the observation ``branch_trace.fired_branch`` turns into "which branch of this piecewise
    function actually ran". ``None`` when tracing did not see the outer frame return (an
    exception path, or the untraced fallback). It is pure observation: capturing it cannot
    change the returned value.

    Design notes:
      * Only fn's own frame is traced (nested/library frames return None immediately), so
        overhead is bounded and scipy-internal locals are never captured (plan2 ENG-7: a
        numerical solver simply yields few/no scalar locals -> {} -> today's behavior).
      * The function parameters and private (_-prefixed) locals are excluded -- params are
        already known givens, and the useful intermediates are the named sub-results.
      * The result is the UNMODIFIED return value; tracing never changes the number, and any
        tracing failure falls back to a clean untraced call, so GT is never at risk.
    """
    code = getattr(fn, "__code__", None)
    # @enforce_units / decorators wrap the body: unwrap to the real function so we trace the
    # frame that holds the physics locals, not the wrapper's (which only holds *args/**kwargs).
    inner = inspect.unwrap(fn)
    inner_code = getattr(inner, "__code__", None)
    targets = {c for c in (code, inner_code) if c is not None}
    if not targets:
        return fn(**kwargs), {}, None
    param_names: set[str] = set()
    for c in targets:
        param_names.update(c.co_varnames[: c.co_argcount + c.co_kwonlyargcount])
    # Also trace helper closures DEFINED INSIDE the corpus function. Their locals are where
    # a multi-factor formula actually lives: beta_decay_spectrum_fermi computes s, eta,
    # |Gamma(s+i*eta)|^2 and the finite-size factor inside a nested `fermi_function`, so the
    # outer frame yields only R_nat / m_e_c2 / lambda_bar_fm. That blind spot let an ideal
    # response state |Gamma|^2 = 1.0040 (true 0.995089) AND silently drop the 1.0077
    # finite-size factor -- two errors that cancel to 0.14%, so the endpoint still matched
    # the frozen GT and C30 (which iterates GT STEPS, not formula factors) passed it.
    nested: set[Any] = set()
    def _collect(c: Any, depth: int) -> None:
        for const in getattr(c, "co_consts", ()) or ():
            if isinstance(const, CodeType) and const not in nested:
                nested.add(const)
                if depth > 1:
                    _collect(const, depth - 1)
    for c in list(targets):
        _collect(c, 2)
    traced = targets | nested

    snapshot: dict[str, float] = {}
    nested_snap: dict[Any, dict[str, float]] = {}
    calls: Counter = Counter()
    fired: dict[str, int] = {}
    # The frame whose return line identifies the branch: the undecorated body.
    branch_code = inner_code if inner_code is not None else code

    def _tracer(frame, event, arg):
        code = frame.f_code
        if code not in traced:
            return None                     # do not descend into library calls
        if event == "call":
            calls[code] += 1
        if event == "return":
            if code is branch_code:
                # The line the corpus function's OWN body returned from. Must be the
                # UNWRAPPED code: `@enforce_units` wraps the body, its frame returns LAST,
                # and its return line lives in the decorator's source -- recording any
                # frame in `targets` lets the wrapper overwrite the real branch with a
                # line number that is not in the corpus function at all.
                fired["lineno"] = frame.f_lineno
            bucket = snapshot if code in targets else nested_snap.setdefault(code, {})
            for name, val in list(frame.f_locals.items()):
                if name in param_names or name.startswith("_"):
                    continue
                fv = _as_finite_scalar(val)
                if fv is not None:
                    bucket[name] = fv       # last binding wins (final loop value etc.)
        return _tracer

    old = sys.gettrace()
    try:
        sys.settrace(_tracer)
        try:
            result = fn(**kwargs)
        finally:
            sys.settrace(old)
    except Exception:                       # tracing must NEVER break GT
        return fn(**kwargs), {}, None

    # Merge in the helper closures, but ONLY those invoked exactly once. A closure called
    # repeatedly (N_of_E under scipy.integrate.quad, an objective under a root finder) would
    # otherwise contribute the locals of an ARBITRARY quadrature node, which an ideal-response
    # author would then transcribe as "the" intermediate -- manufacturing precisely the
    # plausible-but-wrong number this capture exists to prevent. A single call is the only
    # case where the captured value is unambiguously "the" value.
    # Outer-frame names win: the corpus function's own locals are the authoritative ones,
    # and a closure reusing a name (`p`, `W`) must not shadow them.
    for code, vals in nested_snap.items():
        if calls.get(code, 0) != 1:
            continue
        for name, val in vals.items():
            snapshot.setdefault(name, val)
    return result, snapshot, fired.get("lineno")


# Physical SI ranges per quantity_kind (lo, hi). Broad but PHYSICAL: floors are 0
# or sub-unit so Angstrom lengths / eV energies are allowed (Cluster A). Signed
# kinds use a negative lo. valid_range (from LLM Phase D) overrides these.
QUANTITY_RANGES: dict[str, tuple[float, float]] = {
    "length": (1e-12, 1e6), "area": (1e-24, 1e12), "volume": (1e-30, 1e9),
    "wavenumber": (1e-3, 1e12),
    "time": (1e-12, 1e17), "frequency": (1e-3, 1e20), "angular_velocity": (1e-6, 1e15),
    "mass": (1e-30, 1e6), "mass_density": (1e-6, 1e20),
    "velocity": (-3e8, 3e8), "acceleration": (-1e15, 1e15),
    "momentum": (-1e6, 1e6), "angular_momentum": (-1e6, 1e6),
    "force": (-1e6, 1e6), "energy": (1e-25, 1e6), "specific_energy": (1e-6, 1e14),
    "power": (1e-12, 1e30), "pressure": (1e-6, 1e12),
    "temperature": (1e-3, 1e9), "amount": (1e-9, 1e3), "molar_concentration": (1e-6, 1e5),
    "charge": (-1e3, 1e3), "current": (-1e6, 1e6), "voltage": (-1e9, 1e9),
    "resistance": (1e-6, 1e12), "capacitance": (1e-15, 1e3), "inductance": (1e-12, 1e6),
    "magnetic_flux": (-1e3, 1e3), "magnetic_flux_density": (-1e3, 1e3),
    "electric_field": (-1e12, 1e12), "magnetic_field_h": (-1e9, 1e9),
    "angle": (0.0, 6.283185307179586), "solid_angle": (0.0, 12.566370614359172),
    "absorbed_dose": (0.0, 1e4), "equivalent_dose": (0.0, 1e4), "activity": (1.0, 1e20),
    "dynamic_viscosity": (1e-6, 1e6), "kinematic_viscosity": (1e-9, 1e3),
    "torque": (-1e6, 1e6), "dimensionless": (0.0, 10.0),
}
# Fallbacks: unit_unknown is often a small integer index / quantum number / order.
_UNKNOWN_RANGE = (1.0, 12.0)
_OTHER_RANGE = (0.0, 1e6)


def physics_range(quantity_kind: str, valid_range: dict | None = None) -> tuple[float, float]:
    """Sensible (lo, hi) for a physics input. valid_range (LLM) wins; then the
    per-quantity_kind physical table; floor is 0 / sub-unit, never 0.001."""
    if valid_range:
        lo, hi = valid_range.get("min"), valid_range.get("max")
        try:
            lo_f, hi_f = float(lo), float(hi)
            if lo_f < hi_f:
                return (lo_f, hi_f)
        except (TypeError, ValueError):
            pass
    if quantity_kind in QUANTITY_RANGES:
        return QUANTITY_RANGES[quantity_kind]
    if quantity_kind in ("unit_unknown", "", None):
        return _UNKNOWN_RANGE
    return _OTHER_RANGE


@functools.lru_cache(maxsize=8)
def load_physics_corpus(module_path: str):
    """Import the physics corpus module once (cached). Import is safe: it never
    triggers the lazy _cooling_tables_grackle.npz load."""
    p = Path(module_path).resolve()
    spec = importlib.util.spec_from_file_location("physics_corpus_exec", str(p))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import physics corpus from {p}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # Harden EVERY quad call in the corpus (the case_11 fix): route scipy.integrate.quad
    # through safe_quad so a localized-spike or oscillatory integrand can never silently
    # return wrong ground truth -- it is integrated with the matched method (log-sub /
    # panel-subdivision / tanh-sinh) or RAISES loudly. The corpus resolves _ig.quad /
    # integrate.quad against this shared module symbol at call time, so this single patch
    # covers all ~269 quad sites with no edits to the corpus. Active whenever the
    # fabricator loads the corpus for GT execution.
    from .safe_integrate import install_safe_quad
    install_safe_quad()
    # Class-A float-noise canonicalization (the case_64 fix): a zero at a non-representable
    # point (sin(57*np.pi), a Bessel root) evaluates to rounding residue, and sinc^2 turned
    # one into a 3.6e-33 "GT" for the intensity AT a minimum -- a guaranteed false stump.
    # install_snap_zero rebinds THIS module's `np` to a scalar-path snap proxy and patches
    # the zero-bearing scipy.special functions globally (function-local `from scipy import
    # special` imports bypass any module binding -- same rationale as install_safe_quad).
    # Snapped values become EXACTLY 0; gray-zone / pole-proximity / beyond-reduction calls
    # emit quarantine events that compute_ground_truth drains per step and routes to input
    # redraw. See snap_zero.py for the rules, caps, and documented exclusions.
    from .snap_zero import install_snap_zero
    install_snap_zero(mod)
    return mod


def coerce_physics_result(result: Any) -> Any:
    """Vector/tuple/dict-aware GT coercion (Cluster D). Scalars -> float; arrays
    -> nested float lists; tuples/lists -> lists; dicts -> {k: coerced}."""
    if isinstance(result, bool):
        return result  # keep python booleans (e.g. is_stable flags)
    if isinstance(result, np.bool_):
        return bool(result)  # numpy bool -> python bool, never a float
    if isinstance(result, (complex, np.complexfloating)):
        # MUST precede the np.generic branch: np.complex128 IS an np.generic, and
        # float() on it silently discards the imaginary part (plan2 complex-missed).
        return {"real": float(result.real), "imag": float(result.imag)}
    if isinstance(result, (int, float)):
        return float(result)
    if isinstance(result, np.generic):
        return float(result)
    if isinstance(result, np.ndarray):
        if np.iscomplexobj(result):
            return {"real": np.real(result).tolist(), "imag": np.imag(result).tolist()}
        return result.tolist()
    if isinstance(result, (list, tuple)):
        return [coerce_physics_result(x) for x in result]
    if isinstance(result, dict):
        return {k: coerce_physics_result(v) for k, v in result.items()}
    # last resort: numeric string -> float; genuine enum string -> kept; any other
    # uncoercible object -> raise so the caller marks the step failed, never enshrine
    # a stringified object as graded GT (plan2 H-missed / C7-4).
    try:
        return float(result)
    except (TypeError, ValueError):
        if isinstance(result, str):
            return result
        raise TypeError(f"uncoercible GT return type: {type(result).__name__}")


def _gt_leaves(value: Any, path: str = ""):
    """Yield (path, scalar) for every scalar leaf of a coerced GT value."""
    if isinstance(value, bool):
        yield (path, value)
    elif isinstance(value, (int, float)):
        yield (path, float(value))
    elif isinstance(value, str):
        yield (path, value)
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from _gt_leaves(v, f"{path}.{k}" if path else str(k))
    elif isinstance(value, (list, tuple)):
        for i, v in enumerate(value):
            yield from _gt_leaves(v, f"{path}[{i}]")
    else:
        yield (path, str(value))


def _leaf_is_finite(v: Any) -> bool:
    if isinstance(v, bool) or isinstance(v, str):
        return True
    if isinstance(v, (int, float)):
        return math.isfinite(v)
    return True


# log / affine-offset return units: graded on an absolute band, not a relative one (C2-7)
_LOG_AFFINE_UNITS = frozenset({"dB", "dBm", "dBi", "dBA", "dB/km", "dB/cm", "degC", "°C"})

# Reserved paths for DERIVED 1-D reductions of a multi-component result. They are real
# frozen-GT components (computed here, at GT-build time, from the same solver output as
# every other leaf) precisely so a question may ASK for one: an audit rule that requires
# the asked quantity to be something the step returns is then satisfied by construction,
# and the graded number never has to be re-derived downstream from the raw components.
MAGNITUDE_PATH = "|.|"
PHASE_PATH = "arg"
DERIVED_PATHS = frozenset({MAGNITUDE_PATH, PHASE_PATH})


def pick_terminal_path(leaves: Sequence[tuple[str, Any]], kind: str = "",
                       hint: str = "") -> str | None:
    """Path of the DELIVERABLE component of a multi-output result, or ``None``.

    The single engine-side authority for "which of these numbers is the answer", so the
    rubric builder and the case's declared ask cannot disagree.  Deliberately
    deterministic -- ground truth must be reproducible and is never LLM-chosen.

    1. An explicit ``hint`` (a curated ``terminal`` designation), when it names a real
       numeric component.
    2. For a complex result, the modulus: a complex amplitude's physical deliverable is
       ``|z|``, not whichever part serialises last.
    3. Otherwise the LAST numeric non-bool RAW component.  The frozen component order IS
       the function's return order (dicts preserve insertion order, tuples are indexed),
       and a multi-output function returns its synthesising result after its building
       blocks, so "last numeric" is the return-order deliverable -- e.g.
       ``rolling_with_slipping`` -> ``energy_dissipated``, skipping the ``slipped`` bool.
       Derived reductions are excluded here: being appended they would always win, and a
       norm is the right ask only when chosen deliberately.

    Mirrored by ``alibaba_physics.decompose._pick_terminal``, which applies the same rule
    when GRADING (that package is a black box behind its orchestrator and so does not
    import this module); ``scripts/check_asked_component_physics.py`` asserts they agree.
    """
    def _num(v: Any) -> bool:
        return isinstance(v, (int, float)) and not isinstance(v, bool)

    if hint:
        for p, v in leaves:
            if p == hint and _num(v):
                return p
    if str(kind).lower() == "complex":
        for p, v in leaves:
            if p == MAGNITUDE_PATH and _num(v):
                return p
    raw = [p for p, v in leaves if _num(v) and p not in DERIVED_PATHS]
    return raw[-1] if raw else None


def _derived_leaves(kind: str, leaves: list[tuple[str, Any]], unit: str | None,
                    leaf_units: dict[str, str | None]) -> list[tuple[str, float, str | None]]:
    """1-D reductions to append as real GT leaves: ``[(path, value, unit), ...]``.

    A vector/tensor deliverable is only askable as a SINGLE number (the client format
    admits one value), so the honest options are one named component, the magnitude, or --
    for a complex result -- the phase.  Components already exist as leaves; this adds the
    other two where they are physically meaningful:

    * complex -> ``|.|`` (modulus, same unit as the parts) and ``arg`` (radians).
    * vector / tensor -> ``|.|`` ONLY when every numeric leaf carries the SAME unit.  A
      norm over mixed dimensions (a 2-tuple of a time and a speed) is dimensionally
      meaningless and would have no assignable answer unit, so it is not offered.

    A magnitude is deliberately NOT offered for ``dict`` results: a named multi-output
    dict is a bundle of distinct physical quantities, not the components of one vector.
    """
    nums = [(p, v) for p, v in leaves
            if isinstance(v, (int, float)) and not isinstance(v, bool)]
    if len(nums) < 2:
        return []
    if kind == "complex":
        d = dict(nums)
        re_, im_ = d.get("real"), d.get("imag")
        if re_ is None or im_ is None:
            return []
        return [(MAGNITUDE_PATH, math.hypot(float(re_), float(im_)), unit),
                (PHASE_PATH, math.atan2(float(im_), float(re_)), "rad")]
    if kind in ("vector", "tensor"):
        us = {leaf_units.get(p) for p, _ in nums}
        if len(us) != 1:
            return []                      # mixed dimensions -> no meaningful norm
        u = next(iter(us))
        if u is None:
            return []                      # unit unknown -> no assignable answer unit
        return [(MAGNITUDE_PATH,
                 math.sqrt(sum(float(v) * float(v) for _, v in nums)), u)]
    return []


def build_gt_value(coerced: Any, unit: str | None = None,
                   tol_rel: float = 1e-3, tol_abs: float = 0.0,
                   unit_map: dict[str, str] | None = None) -> GTValue:
    """Wrap a coerce_physics_result() value as a structured GTValue with atomic leaf
    components + finiteness (plan2 RC1/H1, PHYS-04). `unit` is the canonical scalar
    return_unit (correct for scalar / homogeneous vector / tensor / complex results).

    `unit_map` is the per-output-path unit map for a MULTI-OUTPUT dict result
    (``{path: unit}``, harvested from the function's ``@enforce_units(_returns=...)``
    via ``return_units``). For a dict each leaf is stamped with ITS OWN unit looked up
    by path; a boolean leaf never carries a unit. When a dict result has NO unit_map we
    stamp ``None`` rather than BROADCASTING the scalar `unit` across mixed-dimension
    leaves — broadcasting a single time/length/... unit onto every output of a dict
    (e.g. energy_dissipated labelled "s") enshrines a known-wrong unit, which violates
    CLAUDE.md invariant 1. None ("unit unknown") is the honest, audit-safe interim."""
    if isinstance(coerced, bool):
        kind, cmp = "bool", "bool_exact"
    elif isinstance(coerced, str):
        kind, cmp = "enum", "enum_membership"
    elif isinstance(coerced, dict):
        if set(coerced.keys()) == {"real", "imag"}:
            kind, cmp = "complex", "complex_magphase"
        else:
            kind, cmp = "dict", "dict_keys"
    elif isinstance(coerced, list):
        kind = "tensor" if any(isinstance(x, list) for x in coerced) else "vector"
        cmp = "vector_componentwise"
    else:
        kind, cmp = "scalar", "scalar_tol"
    if kind in ("bool", "enum"):
        unit = None  # a boolean / enum result carries no physical unit (C7-5)
    if unit in _LOG_AFFINE_UNITS:
        # log / affine-offset scale (dB-family, degC): a RELATIVE tolerance is meaningless
        # (3 dB is not 0.3%); grade on an absolute band instead (C2-7).
        tol_rel, tol_abs = 0.0, max(tol_abs, 0.1)
    leaves = list(_gt_leaves(coerced))
    # Drop a numerically-zero imaginary residue (QUADPACK quadrature noise) so it is not
    # graded as a full-weight leaf; a genuinely complex result keeps both parts
    # (plan2 RC1 / C7-1). finite is computed over the SURVIVING leaves.
    collapsed = False
    if kind == "complex":
        d = dict(leaves)
        re_, im_ = d.get("real"), d.get("imag")
        if (isinstance(re_, (int, float)) and isinstance(im_, (int, float))
                and abs(im_) <= 1e-9 * max(abs(re_), 1.0)):
            leaves = [("real", re_)]
            cmp = "scalar_tol"
            collapsed = True
    multi = kind in ("dict", "vector", "tensor")

    def _leaf_unit(path: str, value: Any) -> str | None:
        # A boolean / enum leaf carries no physical unit (C7-5).
        if isinstance(value, bool) or isinstance(value, str):
            return None
        # Multi-output dict / tuple (-> vector/tensor): each leaf gets its OWN unit by
        # path from the per-output unit_map (dict keys, or '[i]' positions for tuples).
        if multi and unit_map:
            u = unit_map.get(path)
            if isinstance(u, dict):           # tolerate the harvester's nested form
                u = u.get("unit")
            return u or None
        # No per-path map: a heterogeneous DICT must not broadcast the scalar `unit`
        # onto mixed-dimension leaves (invariant 1) -> None. A vector/tensor is a
        # homogeneous quantity, so its single `unit` is correct and is broadcast.
        if kind == "dict":
            return None
        return unit

    comp_list = [
        GTComponent(path=p, value=v, unit=_leaf_unit(p, v), tol_rel=tol_rel, tol_abs=tol_abs)
        for p, v in leaves
    ]
    # Append the 1-D reductions (magnitude / phase) as real leaves so a vector or complex
    # result has something a single-number question can legally ask for. Skipped when a
    # complex has already collapsed to one real leaf (it is effectively scalar: |re| and
    # arg=0 would be noise).
    if not collapsed:
        comp_list += [
            GTComponent(path=p, value=v, unit=u, tol_rel=tol_rel, tol_abs=tol_abs)
            for p, v, u in _derived_leaves(
                kind, leaves, unit, {c.path: c.unit for c in comp_list})
        ]
    comps = tuple(comp_list)
    finite = all(_leaf_is_finite(v) for _, v in leaves)
    # A heterogeneous dict has no single top-level unit; the meaningful units live on
    # the per-path components. Everything else keeps its canonical scalar unit.
    top_unit = None if kind == "dict" else unit
    return GTValue(kind=kind, value=coerced, unit=top_unit, components=comps,
                   compare_kind=cmp, finite=finite)


def _sig_filter(fn: Callable[..., Any], inputs: dict[str, Any]) -> dict[str, Any]:
    """Map fabricated inputs onto the function's REAL parameter names.

    The DKG lowercases param_keys, but the corpus uses physics casing (N, T, Z, A,
    L_char, Delta_gap, F_func, P_s, ...). Match exact-case first, then CASE-
    INSENSITIVELY -- a safe deterministic rename (no positional guessing, no wrong-GT
    risk). @enforce_units uses functools.wraps, so inspect.signature follows __wrapped__
    to the true params. Extra keys are dropped; a genuinely missing REQUIRED arg then
    surfaces as a normal TypeError handled by the caller (honest)."""
    try:
        params = inspect.signature(fn).parameters
    except (ValueError, TypeError):
        return dict(inputs)
    if any(p.kind is inspect.Parameter.VAR_KEYWORD for p in params.values()):
        return dict(inputs)
    by_lower = {name.lower(): name for name in params}
    mapped: dict[str, Any] = {}
    for k, v in inputs.items():
        if k in params:
            mapped[k] = v
        elif k.lower() in by_lower:
            mapped[by_lower[k.lower()]] = v
    return mapped


def _convert_inputs(convert, fn, filtered, dkg_units):
    """Convert each input from its DKG-declared unit to the corpus @enforce_units
    code-true unit (plan2 CR-9 / C2-5). Same dimension -> converted; incompatible
    dimension or unparseable unit -> raise so the caller fails the step rather than
    enshrine a wrong-unit GT. Params with no declared/known unit are left as-is."""
    if not dkg_units or convert is None:
        return filtered
    exp = getattr(fn, "input_units", None) or {}
    if not exp:
        return filtered
    renamed = _sig_filter(fn, dkg_units)
    out = dict(filtered)
    for pk, val in filtered.items():
        du = renamed.get(pk)
        eu = exp.get(pk)
        if du and eu and du != eu and isinstance(val, (int, float)) and not isinstance(val, bool):
            try:
                out[pk] = convert(val, du, eu)
            except Exception as exc:  # noqa: BLE001
                raise ValueError(
                    f"input unit mismatch for '{pk}': DKG '{du}' vs corpus '{eu}' ({exc})")
    return out


class PhysicsExecutor:
    """Ground-truth executor that calls the REAL corpus function.

    Mirrors DKGExecutor's structural contract (compile_equation / execute) so the
    Pipeline can swap it in for physics DKGs, but executes the authored function
    from the imported module rather than exec'ing a sandboxed snippet.
    """

    def __init__(self, module_path: str) -> None:
        self._module = load_physics_corpus(module_path)
        self._cache: dict[str, Callable[..., Any]] = {}

    @property
    def convert_units(self):
        """The corpus unit converter (or None) -- lets the fabricator fabricate in SI."""
        return getattr(self._module, "convert_units", None)

    def compile_equation(self, eq_data: dict[str, Any]) -> Callable[..., Any]:
        fn_name = (eq_data.get("func_name") or "").strip()
        if not fn_name:
            raise ValueError(f"physics eq {eq_data.get('node_id')!r} has no func_name")
        cached = self._cache.get(fn_name)
        if cached is not None:
            return cached
        fn = getattr(self._module, fn_name, None)
        if fn is None or not callable(fn):
            raise ValueError(f"physics corpus has no callable {fn_name!r}")
        self._cache[fn_name] = fn
        return fn

    def execute(self, fn: Callable[..., Any], inputs: dict[str, Any],
                dkg_units: dict[str, str] | None = None) -> Any:
        """Call the real function on fabricated inputs; coerce component-wise.

        Cooling functions that need the Grackle sidecar raise FileNotFoundError /
        KeyError -- callers should catch and skip-and-flag such cases.
        """
        conv = getattr(self._module, "convert_units", None)
        filtered = _convert_inputs(conv, fn, _sig_filter(fn, inputs), dkg_units)
        return coerce_physics_result(fn(**filtered))

    def execute_with_intermediates(
        self, fn: Callable[..., Any], inputs: dict[str, Any],
        dkg_units: dict[str, str] | None = None,
    ) -> tuple[Any, dict[str, Any]]:
        """Like execute(), but also returns named intermediates -- the signature
        ground_truth.py calls (plan2 ENG-2/H2; finance had only execute()).

        Two intermediate sources, so the ideal-response author transcribes the SOLVER's
        own numbers instead of re-deriving them from memory (the source of 'a+b vs a-b'
        symbolic drift and 'forced 1+1=3' arithmetic):
          * dict-returning functions -- their keys ARE the named sub-results;
          * scalar-returning closed-form functions -- the finite real SCALAR locals of
            the function's own frame, captured via a scoped trace (plan2 ENG-7 found this
            yields little for scipy-backed numerical routines, which simply return {} here
            and behave exactly as before -- so it is strictly additive and GT-safe).
        The returned output is byte-identical to execute() either way."""
        conv = getattr(self._module, "convert_units", None)
        filtered = _convert_inputs(conv, fn, _sig_filter(fn, inputs), dkg_units)
        raw, scalar_locals, fired_lineno = _run_capturing_scalar_locals(fn, filtered)
        # Which branch of a piecewise function ran. Published on a THREAD-LOCAL (not the
        # instance) because the pipeline executes steps concurrently and a shared attribute
        # would let one worker read another's branch. ground_truth reads it immediately
        # after this call, on the same thread. Never affects `out`.
        self._obs.fired_branch = fired_branch(fn, fired_lineno)
        out = coerce_physics_result(raw)
        intermediates: dict[str, Any] = {}
        if isinstance(out, dict) and set(out.keys()) != {"real", "imag"}:
            intermediates = dict(out)       # dict components are the intermediates
        elif scalar_locals:
            intermediates = scalar_locals   # code-true sub-results of a scalar formula
        return out, intermediates

    @property
    def _obs(self) -> threading.local:
        """Per-thread slot for the last execution's observations (fired branch)."""
        obs = getattr(self, "_obs_local", None)
        if obs is None:
            obs = threading.local()
            self._obs_local = obs
        return obs

    def last_fired_branch(self) -> dict[str, Any] | None:
        """The branch entry the most recent ``execute_with_intermediates`` on THIS thread
        returned from, or ``None`` (single-return function, or tracing saw nothing)."""
        return getattr(self._obs, "fired_branch", None)
