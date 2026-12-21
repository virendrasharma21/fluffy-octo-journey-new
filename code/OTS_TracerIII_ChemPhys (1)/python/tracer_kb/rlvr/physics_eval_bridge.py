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
from pathlib import Path
from typing import Any, Callable

import numpy as np

__all__ = [
    "load_physics_corpus",
    "PhysicsExecutor",
    "coerce_physics_result",
    "physics_range",
    "QUANTITY_RANGES",
]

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
    return mod


def coerce_physics_result(result: Any) -> Any:
    """Vector/tuple/dict-aware GT coercion (Cluster D). Scalars -> float; arrays
    -> nested float lists; tuples/lists -> lists; dicts -> {k: coerced}."""
    if isinstance(result, bool):
        return result  # keep booleans (e.g. is_stable flags)
    if isinstance(result, (int, float)):
        return float(result)
    if isinstance(result, np.generic):
        return float(result)
    if isinstance(result, (complex, np.complexfloating)):
        return {"real": float(result.real), "imag": float(result.imag)}
    if isinstance(result, np.ndarray):
        if np.iscomplexobj(result):
            return {"real": np.real(result).tolist(), "imag": np.imag(result).tolist()}
        return result.tolist()
    if isinstance(result, (list, tuple)):
        return [coerce_physics_result(x) for x in result]
    if isinstance(result, dict):
        return {k: coerce_physics_result(v) for k, v in result.items()}
    # last resort: try float, else string
    try:
        return float(result)
    except (TypeError, ValueError):
        return str(result)


class PhysicsExecutor:
    """Ground-truth executor that calls the REAL corpus function.

    Mirrors DKGExecutor's structural contract (compile_equation / execute) so the
    Pipeline can swap it in for physics DKGs, but executes the authored function
    from the imported module rather than exec'ing a sandboxed snippet.
    """

    def __init__(self, module_path: str) -> None:
        self._module = load_physics_corpus(module_path)
        self._cache: dict[str, Callable[..., Any]] = {}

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

    def execute(self, fn: Callable[..., Any], inputs: dict[str, Any]) -> Any:
        """Call the real function on fabricated inputs; coerce component-wise.

        Cooling functions that need the Grackle sidecar raise FileNotFoundError /
        KeyError -- callers should catch and skip-and-flag such cases.
        """
        return coerce_physics_result(fn(**inputs))
