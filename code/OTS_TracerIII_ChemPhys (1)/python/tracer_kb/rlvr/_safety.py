"""AST whitelist and execution namespace helpers for DKG equation snippets."""

from __future__ import annotations

import ast
import builtins
import decimal
import math
import re
import statistics
from typing import Any, Sequence

import numpy as np

__all__ = [
    "ALLOWED_BUILTINS",
    "ALLOWED_MODULES",
    "FORBIDDEN_NAMES",
    "build_sandbox_namespace",
    "rewrite_ellipsis_signature",
    "validate_ast",
]

# ---------------------------------------------------------------------------
# Allowed import sources — ``from <module> import …`` is permitted for these
# top-level packages (prefix match).  Plain ``import X`` is still blocked.
# ---------------------------------------------------------------------------
ALLOWED_MODULES: frozenset[str] = frozenset({
    "math", "numpy", "decimal", "statistics",
    # scipy sub-packages used by DKG equations
    "scipy", "scipy.stats", "scipy.optimize", "scipy.integrate", "scipy.interpolate",
    # financial / quantitative libraries
    "numpy_financial", "pandas",
    "QuantLib",
    "statsmodels", "statsmodels.tsa", "statsmodels.stats",
    "sklearn", "sklearn.covariance", "sklearn.decomposition",
    "sklearn.ensemble", "sklearn.linear_model", "sklearn.metrics",
    "sklearn.mixture", "sklearn.naive_bayes",
    "arch",
    "lifelines",
    "pypfopt", "pypfopt.risk_models",
    "py_vollib", "py_vollib.black", "py_vollib.black_scholes",
    "linearmodels", "linearmodels.asset_pricing",
    "actuarialmath",
    "quantstats",
    "riskfolio",
    "cvxpy",
    "empyrical",
    "talib",
})

ALLOWED_BUILTINS: frozenset[str] = frozenset(
    {
        "abs",
        "all",
        "any",
        "bool",
        "dict",
        "enumerate",
        "filter",
        "float",
        "int",
        "len",
        "list",
        "map",
        "max",
        "min",
        "pow",
        "range",
        "reversed",
        "round",
        "set",
        "sorted",
        "str",
        "sum",
        "tuple",
        "zip",
    }
)

FORBIDDEN_NAMES: frozenset[str] = frozenset(
    {
        "__import__",
        "breakpoint",
        "compile",
        "delattr",
        "dir",
        "eval",
        "exec",
        "getattr",
        "globals",
        "input",
        "locals",
        "open",
        "setattr",
        "super",
        "type",
        "vars",
    }
)

# ---------------------------------------------------------------------------
# Attribute-root check: blocklist instead of allowlist.
#
# DKG equations create local objects (``model``, ``result``, ``forecast``, …)
# and call methods on them.  A narrow allowlist blocks all of these.  Instead
# we block roots that would give access to the runtime / OS / process state.
# Import validation + FORBIDDEN_NAMES already prevent these modules from being
# available, so this is defence-in-depth.
# ---------------------------------------------------------------------------
_BLOCKED_ATTRIBUTE_ROOTS: frozenset[str] = frozenset({
    "os", "sys", "subprocess", "shutil", "pathlib",
    "socket", "http", "urllib", "requests",
    "importlib", "ctypes", "signal",
    "builtins", "__builtins__",
})

_ELLIPSIS_ARGS_PATTERN = re.compile(
    r"(\b(?:async\s+)?def\s+\w+\s*)\(\s*\.\.\.\s*\)",
    flags=re.MULTILINE,
)


def _attribute_chain_root(node: ast.AST) -> ast.AST | None:
    current: ast.AST = node
    while isinstance(current, ast.Attribute):
        current = current.value
    return current if isinstance(current, ast.Name) else None


def _call_target_name(func: ast.AST) -> str | None:
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return None


def _is_allowed_import(module: str) -> bool:
    """Check if a ``from <module> import …`` is permitted."""
    return any(module == allowed or module.startswith(allowed + ".")
               for allowed in ALLOWED_MODULES)


def validate_ast(code: str) -> list[str]:
    violations: list[str] = []
    try:
        tree = ast.parse(code, mode="exec")
    except SyntaxError as exc:
        return [f"syntax_error: {exc.msg} (line {exc.lineno})"]

    class Visitor(ast.NodeVisitor):
        def visit_Import(self, node: ast.Import) -> None:  # noqa: N802
            for alias in node.names:
                if not _is_allowed_import(alias.name):
                    violations.append(f"import: {alias.name!r} (line {node.lineno})")

        def visit_ImportFrom(self, node: ast.ImportFrom) -> None:  # noqa: N802
            mod = node.module or ""
            if not _is_allowed_import(mod):
                violations.append(f"import_from: {mod!r} (line {node.lineno})")

        def visit_Name(self, node: ast.Name) -> None:  # noqa: N802
            if node.id.startswith("__"):
                violations.append(f"dunder_name: {node.id!r} (line {node.lineno})")

        def visit_Attribute(self, node: ast.Attribute) -> None:  # noqa: N802
            if node.attr.startswith("__"):
                violations.append(f"dunder_attribute: {node.attr!r} (line {node.lineno})")
            root = _attribute_chain_root(node)
            if isinstance(root, ast.Name) and root.id in _BLOCKED_ATTRIBUTE_ROOTS:
                violations.append(f"blocked_attribute_root: {root.id!r} (line {node.lineno})")
            self.generic_visit(node)

        def visit_Call(self, node: ast.Call) -> None:  # noqa: N802
            target = _call_target_name(node.func)
            if target is not None and target in FORBIDDEN_NAMES:
                violations.append(f"forbidden_call: {target!r} (line {node.lineno})")
            self.generic_visit(node)

    Visitor().visit(tree)
    return violations


def rewrite_ellipsis_signature(code: str, param_keys: Sequence[str]) -> str:
    if not _ELLIPSIS_ARGS_PATTERN.search(code):
        msg = "ellipsis_function_args_not_found: expected def name(...): signature"
        raise ValueError(msg)
    for key in param_keys:
        if not key.isidentifier() or key.startswith("__"):
            msg = f"invalid_param_key: {key!r}"
            raise ValueError(msg)

    parseable = _ELLIPSIS_ARGS_PATTERN.sub(r"\1()", code)
    tree = ast.parse(parseable, mode="exec")

    funcs = [s for s in tree.body if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef))]
    if len(funcs) != 1:
        msg = f"expected exactly one top-level function definition, found {len(funcs)}"
        raise ValueError(msg)
    target = funcs[0]

    new_args = ast.arguments(
        posonlyargs=[],
        args=[ast.arg(arg=name) for name in param_keys],
        kwonlyargs=[],
        kw_defaults=[],
        defaults=[],
        vararg=None,
        kwarg=None,
    )
    target.args = new_args
    return ast.unparse(tree)


def build_sandbox_namespace() -> dict[str, Any]:
    ns: dict[str, Any] = {
        "decimal": decimal,
        "math": math,
        "np": np,
        "numpy": np,
        "statistics": statistics,
    }

    # scipy — used by the majority of DKG derivative / risk equations
    try:
        from scipy import stats as _stats
        ns["stats"] = _stats
        ns["norm"] = _stats.norm
    except ImportError:
        pass

    try:
        import scipy.optimize as _opt
        ns["optimize"] = _opt
    except ImportError:
        pass

    # numpy-financial — IRR, NPV, PMT, etc.
    try:
        import numpy_financial as _npf
        ns["npf"] = _npf
        ns["numpy_financial"] = _npf
    except ImportError:
        pass

    # pandas — some equations use DataFrame/Series operations
    try:
        import pandas as _pd
        ns["pd"] = _pd
        ns["pandas"] = _pd
    except ImportError:
        pass

    for name in ALLOWED_BUILTINS:
        ns[name] = getattr(builtins, name)
    return ns
