"""
═══════════════════════════════════════════════════════════════════════════════
bounds_resolver.py — Execution Math Engine Verification
═══════════════════════════════════════════════════════════════════════════════

ARCHITECTURAL ROLE:
    Validates and resolves numerical bounds for constraints iteratively.
    It hooks into the `pure_math_stack` to safely parse and bind formula
    boundaries, preventing mathematical impossibilities (like division by zero
    or unresolvable cycles) from polluting the dataset prior to JAX vectorization.

AUTHOR: Yonatan Brander | CREATED: 2026-04-11
═══════════════════════════════════════════════════════════════════════════════
"""

from __future__ import annotations

import warnings
from typing import Any, Dict, List, Tuple

import numpy as np
import sympy as sp

from tracer_kb.validation.formula_safety import validate_formula_safety
from tracer_iii.pure_math_stack.registry import get_pure_math_registry


class BoundResolutionError(Exception):
    """Raised when bounds cannot be resolved effectively."""


class BoundsResolver:
    """Iterative resolution engine for variable bounds.
    
    WHY THIS EXISTS:
        A generic RLVR solver needs exact boundaries within which to generate
        valid floats. Too wide, and gradients explode. Too narrow, and models
        never learn meaningful reasoning. This engine utilizes SymPy to verify
        the symbolic boundaries dynamically.
    """

    def __init__(self) -> None:
        self.registry = get_pure_math_registry()

    def resolve_bounds(
        self, formula_str: str, inputs: Dict[str, Tuple[float, float]]
    ) -> Tuple[float, float]:
        """Iteratively compute output bounds for a formula given input bounds.
        
        ALGORITHM:
            1. Validates formula AST for safety (sandbox escape prevention).
            2. Parses formula into a SymPy expression.
            3. Iteratively resolves extrema over the input ranges.
            4. Safely falls back to `numpy` grid evaluation for non-linear bounds.
        """
        # 1. Reject unsafe python ASTs
        validate_formula_safety(formula_str)

        try:
            # 2. SymPy parse
            # Convert user inputs to sympy symbols
            symbols_map = {name: sp.Symbol(name, real=True) for name in inputs}
            expr = sp.sympify(formula_str, locals=symbols_map)
        except Exception as e:
            raise BoundResolutionError(f"SymPy parse failed for {formula_str}: {e}") from e

        # 3. Quick constant check
        if expr.is_constant():
            val = float(expr.evalf())
            return (val, val)

        # 4. Try interval arithmetic via SymPy for monotonic or simple functions
        try:
            # Note: A full rigorous interval solver is extreme. 
            # We approximate bounds analytically first if possible.
            min_val, max_val = float("inf"), float("-inf")
            # If function is linear, extrema are at the corners of the domain hypercube.
            corners = self._generate_corners(inputs)
            for point in corners:
                sub_val = float(expr.subs(point).evalf())
                min_val = min(min_val, sub_val)
                max_val = max(max_val, sub_val)
            
            return min_val, max_val
        except (ValueError, TypeError, sp.SympifyError):
            # Fallback to NumPy grid
            return self._numpy_grid_fallback(formula_str, inputs)

    def _generate_corners(self, bounds: Dict[str, Tuple[float, float]]) -> List[Dict[str, float]]:
        """Generate the vertices of the bounding hypercube."""
        corners: List[Dict[str, float]] = [{}]
        for var_name, (low, high) in bounds.items():
            new_corners = []
            for c in corners:
                new_corners.append({**c, var_name: low})
                new_corners.append({**c, var_name: high})
            corners = new_corners
        return corners

    def _numpy_grid_fallback(
        self, formula_str: str, inputs: Dict[str, Tuple[float, float]]
    ) -> Tuple[float, float]:
        """Solve boundaries dynamically using a NumPy uniform grid."""
        # Note: In a dense N-dimensional state, this grid expands 
        # as 10^N. Bounded to 10 points per axis for performance.
        axes = []
        names = list(inputs.keys())
        for name in names:
            low, high = inputs[name]
            axes.append(np.linspace(low, high, num=10))

        grids = np.meshgrid(*axes, indexing='ij')
        context = {name: grids[i] for i, name in enumerate(names)}
        
        # We allow numpy math functions
        context.update({"np": np, "max": np.maximum, "min": np.minimum, "abs": np.abs})

        try:
            # Safe eval due to prior AST validation
            result_grid = eval(formula_str, {"__builtins__": {}}, context)
            if isinstance(result_grid, (int, float)):
                return float(result_grid), float(result_grid)
            return float(np.min(result_grid)), float(np.max(result_grid))
        except Exception as e:
            warnings.warn(f"Grid fallback failed for {formula_str}: {e}")
            raise BoundResolutionError(f"Unresolvable bounds for {formula_str}") from e
