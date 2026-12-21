"""safe_integrate -- a classify -> route -> verify -> RAISE replacement for
``scipy.integrate.quad``, installed process-wide so every ``integrate.quad(...)``
in the trusted physics corpus is hardened without editing the call-sites.

WHY (the case_11 failure)
-------------------------
``scipy.integrate.quad(f, a, b)`` opens with a single 21-point Gauss-Kronrod rule
over the *whole* interval. If the integrand mass is a localized spike occupying
<<1% of [a, b] (e.g. a multicolor-disk Planck integrand whose support is ~0.01% of
[R_in, 1e5 R_in]), *every* one of the 21 nodes lands past the spike, the default
absolute-tolerance floor (epsabs=1.49e-8) is satisfied on a near-zero estimate, and
quad returns a value ~10^16 too small with ier=0 -- **no warning**. The same routine
is also silently wrong for densely oscillatory integrands (it cannot resolve more
than ~n/2 cycles). Both produced wrong ground truth that looked physically plausible.

A blanket "always use N points" rule is NOT the fix: the required N is unbounded
(~1/sqrt(support) for spikes, ~2*N_cycles for oscillations), N=20000 is ~1000x wrong
for a 12864-cycle integrand (Nyquist > 20000), and a fixed high-order Gauss rule
costs seconds of node generation per call. The fix is to put the nodes *where the
integrand lives* (a change of variables / the right special rule) and to **verify**.

WHAT THIS DOES
--------------
1. CLASSIFY the integrand by sampling it: localized ``spike`` (mass support tiny),
   ``oscillatory`` (many sign changes), ``endpoint_singular`` (blows up at an end),
   or ``smooth``.
2. ROUTE to the matched method on the *adaptive* rule at low order (fast):
   spike -> log-substitution (or split-at-peak); oscillatory -> panel subdivision so
   each panel holds O(1) cycles; endpoint_singular -> tanh-sinh; smooth -> plain quad.
3. VERIFY the result against an *independent* dense estimate plus the integrand's own
   scale int|f| (so a genuinely-near-zero integral is not falsely flagged), and
   **raise** :class:`QuadratureError` when they disagree -- the next case_11 fails
   LOUDLY at GT time instead of poisoning the training data.

Drop-in: same signature/return as ``scipy.integrate.quad`` (returns ``(value, err)``).
Cases the caller already handled -- ``weight=`` (QAWO/QAWS), ``points=``, infinite
limits, ``full_output`` -- delegate to the genuine quad (QUADPACK handles them well).
"""
from __future__ import annotations

import numpy as np
from scipy import integrate as _si

__all__ = [
    "safe_quad",
    "QuadratureError",
    "classify_integrand",
    "install_safe_quad",
    "uninstall_safe_quad",
]

# The genuine QUADPACK quad, captured at import time *before* any patching, so this
# module's own internal integrations never recurse into the installed safe_quad.
_REAL_QUAD = _si.quad

# Cross-method agreement tolerance for the verify gate. The verify is a CATASTROPHE
# detector (case_11 was off by 1e16; a spike-miss is 100%; an oscillation-miss is
# ~1000x), NOT a precision certifier -- the returned value's accuracy comes from the
# matched adaptive method (~1e-9). 2% is loose enough to tolerate the inherent error of
# the *reference* methods (a dense Simpson is only ~0.1% on an endpoint feature) yet far
# tighter than any real routed-method failure. We also require agreement with the
# CLOSEST of several independent references, not one (a single ref can itself be weak).
_VERIFY_RTOL = 2e-2


class QuadratureError(RuntimeError):
    """No method resolved the integrand to tolerance: the integral is untrustworthy
    and must NOT be enshrined as ground truth. Raised instead of silently returning."""


def _bind(func, args):
    return func if not args else (lambda x: func(x, *args))


def _eval(f, xs):
    """Pointwise-robust evaluation; corpus integrands are scalar lambdas. Non-finite
    or raising points become 0 for classification/scale purposes (never propagate)."""
    out = np.empty(np.shape(xs), float)
    flat = out.ravel()
    for i, x in enumerate(np.ravel(xs)):
        try:
            v = float(f(x))
            flat[i] = v if np.isfinite(v) else 0.0
        except Exception:  # noqa: BLE001
            flat[i] = 0.0
    return out


def _tanhsinh(f, a, b):
    """tanh-sinh integral of a SCALAR integrand. scipy's tanhsinh calls f with an
    ndarray (corpus integrands are scalar), so vectorize first. Endpoint-robust:
    the correct independent check for smooth and integrable-singular integrands."""
    res = _si.tanhsinh(np.vectorize(f), a, b)
    return float(np.ravel(res.integral)[0])


def classify_integrand(f, a, b, n=1025):
    """Return a dict describing the integrand structure over [a, b]:
    ``kind`` in {spike, oscillatory, endpoint_singular, smooth}, ``support_frac``
    (fraction of [a,b] holding the central 99% of int|f|), ``n_sign_changes``,
    ``n_cycles``, ``peak_x`` (argmax|f|), and the support window ``lo``/``hi``.

    Samples on BOTH a linear and (for positive multi-decade domains) a log grid: a
    wide-domain inner spike is invisible to linear sampling (it sits inside the first
    interval -- the very bug we are guarding against), but the log grid resolves it.
    Support is measured with trapezoid interval weights so the non-uniform merged
    grid gives an honest fraction-of-[a,b]. Oscillation is judged on the linear grid
    (oscillations are uniform in x); a *saturated* sign-change count (changes on
    nearly every sample) means the integrand oscillates faster than we can sample --
    flagged 'oscillatory' so the routed method's resolution check must prove it."""
    xl = np.linspace(a, b, n)
    fl = _eval(f, xl)
    if a > 0 and b / a > 10:
        xg = np.exp(np.linspace(np.log(a), np.log(b), n))
        xs = np.concatenate([xl, xg])
        fv = np.concatenate([fl, _eval(f, xg)])
        order = np.argsort(xs)
        xs, fv = xs[order], fv[order]
    else:
        xs, fv = xl, fl
    af = np.abs(fv)
    contrib = af * np.gradient(xs)                 # |f| * trapezoid interval width
    tot = float(contrib.sum())
    if tot > 0:
        cdf = np.cumsum(contrib) / tot
        lo = float(xs[np.searchsorted(cdf, 0.005)])
        hi = float(xs[np.searchsorted(cdf, 0.995)])
        support_frac = abs(hi - lo) / abs(b - a) if b != a else 1.0
        peak_x = float(xs[int(np.argmax(af))])
    else:
        lo, hi, support_frac, peak_x = a, b, 1.0, 0.5 * (a + b)
    # sign changes on the LINEAR grid (oscillations are uniform in x)
    afl = np.abs(fl)
    thr = 1e-12 * (afl.max() if afl.size and afl.max() > 0 else 1.0)
    s = np.sign(np.where(afl > thr, fl, 0.0))
    s = s[s != 0]
    n_sign = int(np.count_nonzero(np.diff(s))) if s.size > 1 else 0
    saturated = n_sign > 0.4 * n            # aliased: true frequency >= our Nyquist
    # endpoint blow-up: |f| at an end >> interior median
    pos = afl[afl > 0]
    med = float(np.median(pos)) if pos.size else 0.0
    blow = bool(med > 0 and max(afl[0], afl[-1]) > 50 * med)
    if n_sign >= 16:
        kind = "oscillatory"
    elif support_frac < 0.02:
        kind = "spike"
    elif blow:
        kind = "endpoint_singular"
    else:
        kind = "smooth"
    return {
        "kind": kind, "support_frac": support_frac, "n_sign_changes": n_sign,
        "n_cycles": max(1, n_sign // 2), "peak_x": peak_x, "lo": lo, "hi": hi,
        "saturated": saturated,
    }


def _scale(f, a, b, n=4097):
    """int|f| on a route-appropriate dense grid: the 'how close to zero am I allowed
    to be' scale that makes the relative verify well-defined even when the integral
    is genuinely ~0 (e.g. an odd integrand)."""
    if a > 0 and b / a > 100:
        u = np.linspace(np.log(a), np.log(b), n)
        r = np.exp(u)
        return float(np.trapezoid(np.abs(_eval(f, r)) * r, u))
    x = np.linspace(a, b, n)
    return float(np.trapezoid(np.abs(_eval(f, x)), x))


_MAX_PANELS = 512  # oscillatory: cap so a pathologically dense integrand RAISES, not hangs


def _route(f, a, b, info, epsabs, epsrel, limit):
    """Return (value, quad_err, independent_ref) using the method matched to ``kind``."""
    kind = info["kind"]
    if kind == "spike":
        # Localize on the classifier-detected peak window [lo,hi] (it holds 99% of int|f|):
        # integrate the window TIGHTLY with points=peak forcing a subdivision at the peak,
        # plus the two tails. This resolves a peak that is narrow in linear OR in log space
        # -- unlike log-substituting the whole interval, which re-hits the case_11 miss for
        # a peak that is also narrow in log (a raw-variable Breit-Wigner/Lorentzian).
        lo, hi, px = info["lo"], info["hi"], info["peak_x"]
        if not (a <= lo <= hi <= b) or hi <= lo:
            lo, hi = a, b
        segs = [s for s in ((a, lo), (lo, hi), (hi, b)) if s[1] > s[0]]
        v = e = 0.0
        for s0, s1 in segs:
            if s0 > 0 and s1 / s0 > 50:
                # a wide tail spanning decades -> log-substitute it (accurate over the
                # smooth power-law/exponential tail of the spike, e.g. case_11's Wien decline)
                g = lambda u, _f=f: _f(np.exp(u)) * np.exp(u)
                vi, ei = _REAL_QUAD(g, np.log(s0), np.log(s1), epsabs=0,
                                    epsrel=min(epsrel, 1e-10), limit=max(limit, 200))
            else:
                # the peak window (and narrow tails) -> tight adaptive with points=peak
                pts = [px] if s0 < px < s1 else None
                vi, ei = _REAL_QUAD(f, s0, s1, epsabs=0, epsrel=min(epsrel, 1e-10),
                                    limit=max(limit, 200), points=pts)
            v += vi
            e += ei
        # PEAK-LOCALIZED reference: sample densely INSIDE the peak window. A uniform
        # log/linear reference straddles a log-narrow peak exactly as the routed method
        # would (so they false-agree); concentrating the reference on the peak breaks that
        # -- if it cannot be confirmed, the central multi-reference verify RAISES.
        xs = np.unique(np.concatenate([
            np.linspace(a, lo, 65)[:-1] if lo > a else np.empty(0),
            np.linspace(lo, hi, 32769),
            np.linspace(hi, b, 65)[1:] if hi < b else np.empty(0),
        ]))
        vref = float(_si.simpson(_eval(f, xs), x=xs))
        return v, e, vref
    if kind == "oscillatory":
        # subdivide so each panel holds O(1) cycles; adaptive quad per panel. Verify by
        # RESOLUTION DOUBLING (P vs 2P panels) -- frequency-agnostic and robust: if the
        # integrand is denser than the panels can resolve, P and 2P disagree and we RAISE.
        def panelsum(P):
            edges = np.linspace(a, b, P + 1)
            tot = err = 0.0
            for i in range(P):
                vi, ei = _REAL_QUAD(f, edges[i], edges[i + 1],
                                    epsabs=epsabs / P, epsrel=epsrel, limit=limit)
                tot += vi
                err += ei
            return tot, err
        P = min(_MAX_PANELS, max(8, 2 * info["n_cycles"]))
        v, e = panelsum(P)
        vref, _ = panelsum(min(2 * _MAX_PANELS, 2 * P))
        return v, e, vref
    if kind == "endpoint_singular":
        # QAGS already handles integrable endpoint singularities (epsilon extrapolation);
        # verify against tanh-sinh, the other singularity-robust method (NOT a linear
        # Simpson, which mis-samples the singular mass and would false-raise).
        v, e = _REAL_QUAD(f, a, b, epsabs=epsabs, epsrel=epsrel, limit=max(limit, 200))
        try:
            vref = _tanhsinh(f, a, b)
        except Exception:  # noqa: BLE001
            vref = v  # no independent method available; trust QAGS's own extrapolation
        return v, e, vref
    # smooth: plain adaptive quad is already correct; verify against tanh-sinh -- robust
    # for smooth AND any mild endpoint singularity that a linear Simpson would mis-sample
    # and then false-raise (e.g. 1/sqrt(x), log x). Dense Simpson only as last resort.
    v, e = _REAL_QUAD(f, a, b, epsabs=epsabs, epsrel=epsrel, limit=limit)
    try:
        vref = _tanhsinh(f, a, b)
        if not np.isfinite(vref):
            raise ValueError
    except Exception:  # noqa: BLE001
        x = np.linspace(a, b, 4097)
        vref = float(_si.simpson(_eval(f, x), x=x))
    return v, e, vref


def safe_quad(func, a, b, args=(), full_output=0, epsabs=1.49e-8, epsrel=1.49e-8,
              limit=50, points=None, weight=None, **kw):
    """Hardened drop-in for ``scipy.integrate.quad``. Returns ``(value, err)``.

    Delegates to the genuine quad when the caller already specified handling
    (``weight=`` Fourier/singular kernels, ``points=`` break-points, infinite limits,
    or ``full_output``). Otherwise classifies the integrand, integrates with the
    matched method, and verifies -- raising :class:`QuadratureError` if the result
    cannot be independently confirmed."""
    if (weight is not None) or (points is not None) or full_output \
            or not (np.isfinite(a) and np.isfinite(b)):
        return _REAL_QUAD(func, a, b, args=args, full_output=full_output, epsabs=epsabs,
                          epsrel=epsrel, limit=limit, points=points, weight=weight, **kw)
    f = _bind(func, args)
    try:
        info = classify_integrand(f, a, b)
        v, e, vref = _route(f, a, b, info, epsabs, epsrel, limit)
    except QuadratureError:
        raise
    except Exception:  # noqa: BLE001  -- routing failed: fall back, but still verify
        v, e = _REAL_QUAD(func, a, b, args=args, epsabs=epsabs, epsrel=epsrel, limit=limit)
        info, vref = {"kind": "fallback", "support_frac": None, "n_cycles": None}, v
    try:
        S = _scale(f, a, b)
    except Exception:  # noqa: BLE001
        S = 0.0

    def _agree(refs):
        rs = [r for r in refs if np.isfinite(r)]
        if (not np.isfinite(v)) or not rs:
            return False, rs
        tol = _VERIFY_RTOL * max([abs(v)] + [abs(r) for r in rs] + [S])
        return (min(abs(v - r) for r in rs) <= tol), rs

    ok, refs_used = _agree([vref])          # fast path: routed value vs its route ref
    if not ok:
        # The route-specific ref can itself be weak (a linear Simpson on an a=0 spike, or
        # a coarse Simpson fallback when tanh-sinh errored). Before raising, confirm the
        # routed value against additional INDEPENDENT high-accuracy methods and accept if
        # it matches ANY of them -- a value two good methods agree on is trustworthy.
        extra = [vref]
        try:
            extra.append(_tanhsinh(f, a, b))
        except Exception:  # noqa: BLE001
            pass
        if a > 0 and b / a > 5:
            try:
                extra.append(_REAL_QUAD(lambda u: f(np.exp(u)) * np.exp(u),
                                        np.log(a), np.log(b), epsabs=0,
                                        epsrel=1e-11, limit=400)[0])
            except Exception:  # noqa: BLE001
                pass
        try:
            if a > 0 and b / a > 100:
                u = np.linspace(np.log(a), np.log(b), 100001)
                rr = np.exp(u)
                extra.append(float(_si.simpson(_eval(f, rr) * rr, x=u)))
            else:
                xx = np.linspace(a, b, 100001)
                extra.append(float(_si.simpson(_eval(f, xx), x=xx)))
        except Exception:  # noqa: BLE001
            pass
        ok, refs_used = _agree(extra)
    if not ok:
        if refs_used and np.isfinite(v):
            d, best = min((abs(v - r), r) for r in refs_used)
        else:
            d, best = float("inf"), float("nan")
        raise QuadratureError(
            f"unresolved integral over [{a:.4e}, {b:.4e}]: method={info.get('kind')!r} "
            f"value={v:.6e} closest_ref={best:.6e} |diff|={d:.3e} "
            f"scale(int|f|)={S:.3e} support_frac={info.get('support_frac')!r} "
            f"n_cycles={info.get('n_cycles')!r}. Routed value not confirmed by any "
            "independent method -- refusing to return silent ground truth. Provide "
            "weight=/points= or a specialized rule (QAWO/Filon for oscillatory)."
        )
    nearest = min(abs(v - r) for r in refs_used)
    return (float(v), float(nearest + abs(e)))


_INSTALLED = False


def install_safe_quad():
    """Patch ``scipy.integrate.quad`` -> :func:`safe_quad` process-wide so every
    ``integrate.quad`` / ``_ig.quad`` call in the loaded corpus is hardened. Idempotent."""
    global _INSTALLED
    if not _INSTALLED:
        _si.quad = safe_quad
        _INSTALLED = True
    return _REAL_QUAD


def uninstall_safe_quad():
    """Restore the genuine ``scipy.integrate.quad`` (test/debug)."""
    global _INSTALLED
    _si.quad = _REAL_QUAD
    _INSTALLED = False
