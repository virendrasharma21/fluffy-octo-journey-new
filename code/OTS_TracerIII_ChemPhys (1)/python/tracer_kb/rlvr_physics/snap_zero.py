"""Class-A float-noise canonicalization for corpus GT execution (the case_64 fix).

THE DISEASE. A zero of a special function at a non-representable point cannot be hit by
float64 arguments: ``np.pi != pi``, so ``np.sin(57*np.pi)`` returns ~1.8e-14 -- ``sin``
*accurately* evaluating a slightly-wrong argument -- and a downstream ``sinc**2`` turns it
into a "ground truth" of 3.6e-33 for the intensity AT a diffraction minimum. Analytically
the value is exactly 0; numerically it is rounding residue; under the pipeline's
relative-error grading it is a GUARANTEED false stump (a correct answer of 0 scores 100%
error). No referee can rescue it after the fact: re-evaluating at higher precision at the
same float inputs faithfully reproduces the residue, because the noise lives in the
ARGUMENT, not the evaluation. The only correct semantics is the numericist's noise-floor
rule: a result within the argument's own representation error of a zero IS that zero.

THE CURE (two layers):
  1. Snap wrappers, installed at corpus load (same hardening slot as ``install_safe_quad``):
     - the corpus module's ``np`` binding becomes a delegating proxy whose scalar-real
       ``sin/cos/tan/sinc`` snap to EXACTLY 0.0 inside the analytic noise floor
       ``K*eps*|x|`` (slope at every trig zero is +-1, so no probe is needed);
     - ``scipy.special`` zero-bearing functions are patched GLOBALLY (function-local
       ``from scipy import special`` imports bypass any module binding -- the safe_quad
       precedent) with the UNIVERSAL rule: estimated distance-to-zero ``|f/f'| <=
       K*eps*|x|`` with ``f'`` from a raw-reference central difference. The rule
       self-protects genuinely tiny values: ``jv(50, 1) ~ 1e-80`` has ``|f/f'| = x/nu >>
       eps*x`` and passes bit-identically -- a magnitude floor would have destroyed it.
  2. Quarantine events for what must NOT be silently snapped (the review kill-list):
     - the floor is UNBOUNDED in |x|: snapping is allowed only while the floor is tight
       (``< SNAP_CAP``); a below-floor value with a wide floor, or any call once the floor
       exceeds ``WIDE_FLOOR`` (argument reduction meaningless), emits a redraw flag;
     - a cancellation-BUILT argument carries error >> eps*|x|, defeating the floor: values
       in the RELATIVE gray band ``floor < |y| <= GRAY_G*floor`` emit a redraw flag (an
       absolute band would false-flag legitimate small-angle ``sin(1e-10)``);
     - ``tan`` near a pole is the same disease's other face, but injecting a true inf
       mid-solver changes control flow -- so poles FLAG for redraw, value untouched.
     ``compute_ground_truth`` drains the events per step and fails the step with a
     ``regime/precondition (...)`` error, which the existing rejection-sampling machinery
     redraws -- an input-choice zero (theta placed on the 57th minimum) escapes on redraw;
     a structural zero exhausts redraws and the fabrication fails.

SCOPE FENCES (deliberate, documented):
  - dtype bouncer: complex, arrays, and any non-real-scalar pass through verbatim (the
    corpus has ~140 complex sites); eps is taken from the ARGUMENT's dtype.
  - kwargs / ``out=`` / ufunc surface: any non-plain call path goes to the raw function.
  - lambdify punch-through: ``sp.lambdify(..., 'numpy')`` builds its namespace from the
    real numpy at call time (12 corpus sites, all inside non_closed_form solvers) --
    invisible to the proxy, excluded by design.
  - tuple/complex/object returns are not snapped: ``airy`` (4-tuple), ``ellipj``
    (4-tuple), ``hankel1``/``wofz``/``sph_harm*`` (complex), ``hermite/legendre/
    genlaguerre`` (orthopoly objects). Same-species cousins ``arctan2`` (branch-cut
    flips) and ``np.mod`` boundaries are out of scope and land in other gates.
  - enforcement is fenced to closed-form steps (``formula_kind`` scalar/branched) by the
    caller; a quad/ODE integrand legitimately SAMPLES near zeros and poles, and its own
    error scale is solver tolerance, not ulp (that lane is safe_quad's, untouched).
"""
from __future__ import annotations

import math
import threading
from typing import Any, Callable

import numpy as np
import scipy.special as _special

__all__ = [
    "install_snap_zero", "uninstall_snap_zero", "drain_events", "SnapNumpy",
    "REDRAW_KINDS", "K_SNAP", "SNAP_CAP", "WIDE_FLOOR", "GRAY_G", "PROBE_H_MAX",
    "SPECIAL_WRAP",
]

# --- tuning constants (one place; see module docstring for the derivations) -----------
K_SNAP = 4.0        # noise floor = K*eps*|x|: covers np.pi's half-ulp + a few roundings
SNAP_CAP = 1e-8     # snap ONLY while the floor is tighter than this (unbounded-floor kill)
WIDE_FLOOR = 1e-2   # floor beyond this: argument reduction is meaningless -> flag the call
GRAY_G = 1e4        # gray band floor < |y| <= G*floor: cancellation-built-argument net
PROBE_H_MAX = 0.05  # central-difference stride cap: never straddle adjacent Bessel zeros

# Event kinds that must fail the step and trigger an input REDRAW ("quarantine, never lie").
REDRAW_KINDS = frozenset({"below_floor", "gray_zone", "pole_proximity", "beyond_reduction"})

# scipy.special functions wrapped with the universal distance-to-zero rule. The corpus
# actually calls jv / spherical_jn / spherical_yn / lpmv / eval_laguerre / eval_hermite;
# the j*/y*/eval_legendre/eval_chebyt cousins are wrapped too (same rule, zero extra cost,
# future corpus growth). The rare tail (struve, kelvin ber/bei) stays telemetry-gated OFF.
SPECIAL_WRAP = (
    "j0", "j1", "jn", "jv", "y0", "y1", "yn", "yv",
    "spherical_jn", "spherical_yn", "lpmv",
    "eval_legendre", "eval_chebyt", "eval_laguerre", "eval_hermite",
)

_tls = threading.local()


def _event_list() -> list:
    ev = getattr(_tls, "events", None)
    if ev is None:
        ev = []
        _tls.events = ev
    return ev


def _emit(kind: str, func: str, arg: Any, value: Any) -> None:
    try:
        a = float(arg)
    except Exception:  # noqa: BLE001
        a = float("nan")
    try:
        v = float(value)
    except Exception:  # noqa: BLE001
        v = float("nan")
    _event_list().append({"kind": kind, "func": func, "arg": a, "value": v})


def drain_events() -> list:
    """Return and clear this thread's snap events (drained per GT step by the engine;
    also drained-and-discarded BEFORE each step so stray fabricator/feasibility corpus
    calls can never contaminate a step's verdict)."""
    ev = _event_list()
    out = list(ev)
    ev.clear()
    return out


def _eps_of(x: Any) -> float:
    if isinstance(x, np.floating):
        return float(np.finfo(x.dtype).eps)
    return float(np.finfo(np.float64).eps)


def _is_real_scalar(x: Any) -> bool:
    return isinstance(x, (int, float, np.floating, np.integer)) and not isinstance(x, bool)


def _snap_trig(raw: Callable, name: str, has_pole: bool, x: Any):
    """Scalar sin/cos/tan snap: analytic floor (slope at every zero is +-1)."""
    y = raw(x)
    eps = _eps_of(x)
    ax = abs(float(x))
    floor = K_SNAP * eps * ax
    if floor >= WIDE_FLOOR:
        # argument beyond reduction precision: EVERY output here is garbage; never snap,
        # never trust -- quarantine the call (kill #1's degenerate regime).
        _emit("beyond_reduction", name, x, y)
        return y
    try:
        ay = abs(float(y))
    except Exception:  # noqa: BLE001 - non-numeric result: leave untouched
        return y
    if not math.isfinite(ay):
        return y
    if ay <= floor:
        if floor < SNAP_CAP:
            _emit("snapped_zero", name, x, y)
            return 0.0
        # indistinguishable from 0 but the floor is too wide to snap safely -> quarantine
        _emit("below_floor", name, x, y)
        return y
    if floor > 0.0 and ay <= GRAY_G * floor:
        # suspiciously near a zero yet above the representation floor: the signature of a
        # cancellation-BUILT argument (error >> eps*|x|). Relative band, so a legitimate
        # small-angle sin(1e-10)=1e-10 (floor 2e-26) is 12 orders away from flagging.
        _emit("gray_zone", name, x, y)
        return y
    if has_pole and floor > 0.0 and ay >= 1.0 / floor:
        # tan within the argument's representation error of a pole: the true value is a
        # signed infinity, but injecting inf mid-solver changes control flow -- flag only.
        _emit("pole_proximity", name, x, y)
    return y


class SnapNumpy:
    """Delegating numpy proxy for the corpus module's ``np`` binding.

    Only the plain scalar-real, no-kwargs call path of ``sin/cos/tan/sinc`` is snapped;
    arrays, complex, ``out=``/``where=`` and every other numpy attribute pass through to
    the real module verbatim (bit-identical)."""

    _snap_zero_wrapped = True

    def __init__(self, real_numpy) -> None:
        # object.__setattr__ not needed: attributes set before __getattr__ matters
        self._real = real_numpy

    def __getattr__(self, name: str):
        return getattr(self._real, name)

    def sin(self, x, *args, **kwargs):
        if args or kwargs or not _is_real_scalar(x):
            return self._real.sin(x, *args, **kwargs)
        return _snap_trig(self._real.sin, "np.sin", False, x)

    def cos(self, x, *args, **kwargs):
        if args or kwargs or not _is_real_scalar(x):
            return self._real.cos(x, *args, **kwargs)
        return _snap_trig(self._real.cos, "np.cos", False, x)

    def tan(self, x, *args, **kwargs):
        if args or kwargs or not _is_real_scalar(x):
            return self._real.tan(x, *args, **kwargs)
        return _snap_trig(self._real.tan, "np.tan", True, x)

    def sinc(self, x, *args, **kwargs):
        if args or kwargs or not _is_real_scalar(x):
            return self._real.sinc(x, *args, **kwargs)
        y = self._real.sinc(x)
        eps = _eps_of(x)
        # numpy computes sin(pi*x)/(pi*x) internally: the sin's noise ~K*eps*pi*|x| divided
        # by pi*|x| leaves an x-INDEPENDENT output floor K*eps (even integer zeros are
        # dirty: sinc(1.0) ~ 3.9e-17). The snap-cap condition still tracks the internal
        # argument pi*|x|.
        arg_floor = K_SNAP * eps * math.pi * abs(float(x))
        if arg_floor >= WIDE_FLOOR:
            _emit("beyond_reduction", "np.sinc", x, y)
            return y
        floor = K_SNAP * eps
        ay = abs(float(y))
        if not math.isfinite(ay):
            return y
        if ay <= floor:
            if arg_floor < SNAP_CAP:
                _emit("snapped_zero", "np.sinc", x, y)
                return 0.0
            _emit("below_floor", "np.sinc", x, y)
            return y
        if ay <= GRAY_G * floor:
            _emit("gray_zone", "np.sinc", x, y)
        return y


def _wrap_special(name: str, raw: Callable) -> Callable:
    """Universal distance-to-zero wrapper for a scipy.special zero-bearing function.

    The last positional argument is the abscissa x (jv(v, x), lpmv(m, v, x),
    eval_*(n, x), spherical_jn(n, z)); any kwargs / non-scalar x / non-scalar result
    passes through raw. Probes call the RAW reference (never the wrapper -- no
    recursion, no double-snap), with the stride capped so it can never straddle
    adjacent oscillation zeros; a failing or non-finite probe means "no snap"."""

    def wrapped(*args, **kwargs):
        if kwargs or not args or not _is_real_scalar(args[-1]):
            return raw(*args, **kwargs)
        y = raw(*args)
        if not _is_real_scalar(y):
            return y  # complex / array / tuple results are out of scope (dtype bouncer)
        x = float(args[-1])
        eps = _eps_of(args[-1])
        thr = K_SNAP * eps * abs(x)          # the argument's own representation error
        if thr >= WIDE_FLOOR:
            _emit("beyond_reduction", f"special.{name}", x, y)
            return y
        ay = abs(float(y))
        if not math.isfinite(ay) or ay >= 1.0 or thr <= 0.0:
            return y  # nowhere near a zero (or x == 0: exactly representable, no residue)
        h = min(math.sqrt(eps) * max(abs(x), 1.0), PROBE_H_MAX)
        try:
            fp = raw(*args[:-1], x + h)
            fm = raw(*args[:-1], x - h)
        except Exception:  # noqa: BLE001 - domain edge (e.g. yv below 0): no snap
            return y
        if not (_is_real_scalar(fp) and _is_real_scalar(fm)):
            return y
        slope = (float(fp) - float(fm)) / (2.0 * h)
        if not math.isfinite(slope) or slope == 0.0:
            return y
        dist = ay / abs(slope)               # estimated distance to the nearest zero
        if dist <= thr:
            if thr < SNAP_CAP:
                _emit("snapped_zero", f"special.{name}", x, y)
                return 0.0
            _emit("below_floor", f"special.{name}", x, y)
            return y
        if dist <= GRAY_G * thr:
            _emit("gray_zone", f"special.{name}", x, y)
        return y

    wrapped._snap_zero_wrapped = True          # type: ignore[attr-defined]
    wrapped._snap_zero_raw = raw               # type: ignore[attr-defined]
    wrapped.__name__ = getattr(raw, "__name__", name)
    return wrapped


_INSTALLED = False
_RAW_SPECIAL: dict[str, Callable] = {}


def install_snap_zero(corpus_module=None):
    """Install the Class-A snap layer. Idempotent.

    1. Patch ``scipy.special.<name>`` process-wide for every name in ``SPECIAL_WRAP``
       (the safe_quad precedent -- the only way to also cover the corpus's
       function-local ``from scipy import special`` imports), then ASSERT every target
       is wrapped (post-patch identity check).
    2. When *corpus_module* is given, rebind its ``np`` to a :class:`SnapNumpy` proxy
       (corpus functions resolve ``np.sin`` through module globals at call time; the
       corpus has no function-local numpy imports). Returns the proxy (or the existing
       one on a repeat call)."""
    global _INSTALLED
    if not _INSTALLED:
        for name in SPECIAL_WRAP:
            raw = getattr(_special, name, None)
            if raw is None or getattr(raw, "_snap_zero_wrapped", False):
                continue
            _RAW_SPECIAL[name] = raw
            setattr(_special, name, _wrap_special(name, raw))
        _INSTALLED = True
        for name in SPECIAL_WRAP:
            fn = getattr(_special, name, None)
            assert fn is None or getattr(fn, "_snap_zero_wrapped", False), (
                f"snap_zero post-patch assertion failed for scipy.special.{name}")
    proxy = None
    if corpus_module is not None:
        current = getattr(corpus_module, "np", None)
        if current is None:
            proxy = SnapNumpy(np)
            corpus_module.np = proxy
        elif getattr(current, "_snap_zero_wrapped", False):
            proxy = current
        else:
            proxy = SnapNumpy(current)
            corpus_module.np = proxy
    return proxy


def uninstall_snap_zero() -> None:
    """Restore the raw scipy.special functions (test/debug). The corpus-module ``np``
    binding is per-module; reload the corpus to shed the proxy."""
    global _INSTALLED
    for name, raw in _RAW_SPECIAL.items():
        setattr(_special, name, raw)
    _RAW_SPECIAL.clear()
    _INSTALLED = False
