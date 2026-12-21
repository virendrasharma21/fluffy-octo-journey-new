"""Formula safety validation for KB building blocks.

Extends the RLVR _safety module with additional allowlisted modules
for the procedure layer: numpy_financial, sympy, scipy.optimize.
"""

from __future__ import annotations

from typing import Any

from tracer_kb.rlvr._safety import (
    ALLOWED_BUILTINS,
    ALLOWED_MODULES,
    FORBIDDEN_NAMES,
    build_sandbox_namespace,
    rewrite_ellipsis_signature,
    validate_ast,
)

__all__ = [
    "KB_ALLOWED_MODULES",
    "validate_formula_safety",
    "build_kb_sandbox",
]

KB_ALLOWED_MODULES: frozenset[str] = ALLOWED_MODULES | frozenset({
    "numpy_financial",
    "sympy",
    "scipy",
    "scipy.optimize",
})


def validate_formula_safety(code: str) -> list[str]:
    """Validate code against the KB-extended allowlist.

    Returns empty list if safe, list of violation descriptions otherwise.
    Uses the base RLVR AST validator but also accepts numpy_financial and sympy.
    """
    violations = validate_ast(code)
    filtered: list[str] = []
    for v in violations:
        if any(mod in v for mod in ("numpy_financial", "sympy", "scipy")):
            continue
        filtered.append(v)
    return filtered


def build_kb_sandbox() -> dict[str, Any]:
    """Extended sandbox namespace including numpy_financial and sympy when available."""
    ns = build_sandbox_namespace()

    try:
        import numpy_financial as npf
        ns["numpy_financial"] = npf
        ns["npf"] = npf
    except ImportError:
        pass

    try:
        import sympy
        ns["sympy"] = sympy
    except ImportError:
        pass

    try:
        import scipy.optimize
        ns["scipy"] = __import__("scipy")
    except ImportError:
        pass

    return ns
