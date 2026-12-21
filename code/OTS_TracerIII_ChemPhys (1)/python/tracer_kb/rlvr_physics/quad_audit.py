"""quad_audit -- empirically measure, across the physics corpus, how the three
strategies behave on every function's real quad integrand:

  * naive adaptive quad   (the current default; the case_11 silent-failure path)
  * fixed 20,000-pt Gauss (the "always use 20k" proposal)
  * safe_quad             (classify -> route -> verify -> raise)

For each corpus function we fabricate plausible inputs from its signature defaults
(filling any required arg with a name-based physical guess), execute it while
intercepting ``scipy.integrate.quad`` to capture the actual integrand + limits, then
integrate that captured integrand three ways and compare against safe_quad's
internally-verified value (its routed result is accepted only after an independent
cross-check agrees, so it is a sound reference for the bulk count; a sampled subset
is adversarially re-verified separately).

Output: a JSON record per quad-using function and an aggregate showing how many
functions a fixed-20k rule would silently break vs how many safe_quad handles.

Run:  python -m tracer_kb.rlvr_physics.quad_audit   (or pass paths as argv 1,2,3)
"""
from __future__ import annotations

import importlib.util
import inspect
import json
import sys
import warnings

import numpy as np
import scipy.integrate as _si
from scipy.special import roots_legendre

warnings.simplefilter("ignore")

CORPUS = sys.argv[1] if len(sys.argv) > 1 else \
    r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py"
SAFE = sys.argv[2] if len(sys.argv) > 2 else \
    r"C:\Users\ISR831\Documents\git\tracer-iii\python\tracer_kb\rlvr_physics\safe_integrate.py"
OUT = sys.argv[3] if len(sys.argv) > 3 else \
    r"C:\Users\ISR831\Documents\git\tracer-iii\python\tracer_kb\rlvr_physics\quad_audit_records.json"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


corpus = _load("corpus_audit", CORPUS)
sm = _load("safe_integrate_audit", SAFE)
RQ = sm._REAL_QUAD                      # the genuine quad, before any patch

# 20,000-point Gauss-Legendre nodes computed ONCE and reused for every function
# (integrand-independent), so the "fixed 20k" cost is paid once, not 269x.
_X20, _W20 = roots_legendre(20000)


def gauss_n(f, a, b, X, W):
    r = 0.5 * (a + b) + 0.5 * (b - a) * X
    fv = np.array([_fscalar(f, x) for x in r])
    return 0.5 * (b - a) * float(np.sum(W * fv))


def _fscalar(f, x):
    try:
        v = float(f(x))
        return v if np.isfinite(v) else 0.0
    except Exception:
        return 0.0


def _rel(v, ref):
    if ref == 0:
        return abs(v)
    return abs(v / ref - 1.0)


# name-substring -> plausible physical value for required args without a default
_HINTS = [
    ("nu", 1.5e14), ("freq", 1e9), ("omega", 1e3), ("wavelength", 5e-7),
    ("r_in", 1e3), ("rin", 1e3), ("r_out", 1e8), ("rout", 1e8),
    ("m_dot", 1e16), ("mdot", 1e16), ("temp", 300.0), ("_t", 300.0),
    ("mass", 1.0), ("energy", 1.0), ("density", 1.0), ("radius", 1.0),
    ("alpha", 0.7), ("beta", 0.5), ("gamma", 2.0), ("redshift", 1.0),
    ("theta", 0.5), ("phi", 0.5), ("z", 1.0), ("b_", 1.0),
]


def _guess(pname):
    n = pname.lower()
    for key, val in _HINTS:
        if key in n:
            return val
    return 1.0


def _build_args(func):
    sig = inspect.signature(func)
    pos, kw = [], {}
    for pn, p in sig.parameters.items():
        if p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD):
            continue
        if p.default is not inspect.Parameter.empty:
            continue                                   # use the default
        if p.kind == inspect.Parameter.KEYWORD_ONLY:
            kw[pn] = _guess(pn)
        else:
            pos.append(_guess(pn))
    return pos, kw


def audit():
    funcs = [(n, f) for n, f in inspect.getmembers(corpus, inspect.isfunction)
             if getattr(f, "__module__", None) == corpus.__name__]
    # Pre-filter to functions whose SOURCE references a 1-D quad (``.quad(`` matches
    # ``_ig.quad(`` / ``integrate.quad(`` but NOT ``dblquad(``/``tplquad(``/``quad_vec(``).
    # Avoids executing all ~3146 corpus functions (slow / risks a hang on a bad guess).
    quad_funcs = []
    for n, f in funcs:
        try:
            src = inspect.getsource(f)
        except Exception:
            continue
        if ".quad(" in src:
            quad_funcs.append((n, f))
    print(f"corpus functions referencing 1-D quad in source: {len(quad_funcs)}", flush=True)
    records = []
    for name, func in quad_funcs:
        try:
            pos, kw = _build_args(func)
        except Exception:
            continue
        captured = []
        orig = _si.quad

        def spy(f, a, b, *A, **K):
            if np.isfinite(a) and np.isfinite(b) and K.get("weight") is None and K.get("points") is None:
                captured.append((f, float(a), float(b)))
            return orig(f, a, b, *A, **K)

        _si.quad = spy
        call_err = None
        try:
            func(*pos, **kw)
        except Exception as e:            # noqa: BLE001
            call_err = f"{type(e).__name__}: {str(e)[:70]}"
        finally:
            _si.quad = orig
        if not captured:
            continue                       # this function did not call quad on these inputs
        f, a, b = captured[0]
        rec = {"name": name, "a": a, "b": b, "n_quad_calls": len(captured),
               "call_error": call_err}
        try:
            info = sm.classify_integrand(f, a, b)
            rec.update(kind=info["kind"], support_frac=info["support_frac"],
                       n_cycles=info["n_cycles"], saturated=info.get("saturated"))
        except Exception as e:             # noqa: BLE001
            rec["kind"] = f"classify_err:{type(e).__name__}"
        try:
            rec["naive"] = float(orig(f, a, b)[0])
        except Exception:
            rec["naive"] = float("nan")
        try:
            rec["g20k"] = gauss_n(f, a, b, _X20, _W20)
        except Exception:
            rec["g20k"] = float("nan")
        try:
            rec["safe"] = float(sm.safe_quad(f, a, b)[0])
            rec["safe_raised"] = False
        except sm.QuadratureError as e:
            rec["safe"] = None
            rec["safe_raised"] = True
            rec["safe_msg"] = str(e)[:90]
        except Exception as e:             # noqa: BLE001
            rec["safe"] = None
            rec["safe_raised"] = True
            rec["safe_msg"] = f"{type(e).__name__}: {str(e)[:70]}"
        ref = rec["safe"]
        if ref is not None and np.isfinite(ref) and ref != 0:
            rec["naive_rel"] = _rel(rec["naive"], ref)
            rec["g20k_rel"] = _rel(rec["g20k"], ref)
            rec["naive_wrong"] = bool(rec["naive_rel"] > 1e-3)
            rec["breaks_20k"] = bool(rec["g20k_rel"] > 1e-3)
        records.append(rec)
    return records


def main():
    records = audit()
    n = len(records)
    naive_wrong = sum(1 for r in records if r.get("naive_wrong"))
    breaks20k = sum(1 for r in records if r.get("breaks_20k"))
    safe_raised = sum(1 for r in records if r.get("safe_raised"))
    by_kind = {}
    for r in records:
        k = r.get("kind", "?")
        by_kind[k] = by_kind.get(k, 0) + 1
    print(f"quad-using functions audited (executed + fired quad): {n}")
    print(f"  naive adaptive quad WRONG  (>1e-3 vs safe_quad): {naive_wrong}")
    print(f"  fixed-20,000-pt Gauss BREAKS (>1e-3 vs safe):    {breaks20k}")
    print(f"  safe_quad RAISED (routed to specialized/needs review): {safe_raised}")
    print(f"  by integrand kind: {by_kind}")
    print("\n  functions a fixed-20k rule would silently break:")
    for r in records:
        if r.get("breaks_20k"):
            print(f"    {r['name']:42s} kind={r.get('kind'):14s} "
                  f"20k_relerr={r.get('g20k_rel'):.2e} support_frac={r.get('support_frac')}")
    with open(OUT, "w") as fh:
        json.dump(records, fh, indent=1, default=str)
    print(f"\n  {n} records -> {OUT}")


if __name__ == "__main__":
    main()
