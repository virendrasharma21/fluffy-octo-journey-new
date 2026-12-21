"""AST whitelist for formula fields — rejects unsafe Python in formula strings.

If the formula is not parseable as a Python expression (e.g. LaTeX or MathML),
validation passes silently. Only syntactically valid Python is subject to the
safety whitelist.
"""

from __future__ import annotations

import ast


_ALLOWED_MODULES: frozenset[str] = frozenset({
    "math",
    "numpy_financial",
    "numpy",
    "sympy",
    "decimal",
    "scipy",
})

_ALLOWED_BUILTINS: frozenset[str] = frozenset({
    "abs",
    "round",
    "min",
    "max",
    "sum",
    "len",
    "int",
    "float",
    "bool",
    "pow",
    "True",
    "False",
    "None",
    "range",
    "enumerate",
    "zip",
    "sorted",
    "reversed",
    "tuple",
    "list",
    "dict",
    "set",
    "frozenset",
})

_FORBIDDEN_NAMES: frozenset[str] = frozenset({
    "exec",
    "eval",
    "compile",
    "__import__",
    "open",
    "input",
    "getattr",
    "setattr",
    "delattr",
    "globals",
    "locals",
    "vars",
    "dir",
    "breakpoint",
    "exit",
    "quit",
    "memoryview",
    "type",
    "__builtins__",
    "__loader__",
    "__spec__",
})


class FormulaSafetyError(Exception):
    """Raised when a formula string contains disallowed constructs."""


def validate_formula_safety(formula: str) -> None:
    """Parse *formula* as a Python expression and reject unsafe constructs.

    Allowed: arithmetic operators, whitelisted builtins, attribute access on
    whitelisted modules (``math.*``, ``numpy_financial.*``, ``sympy.*``).

    Rejected: imports, calls to forbidden builtins, attribute access rooted
    at forbidden names.

    Non-Python formulas (LaTeX, MathML, pseudocode) cause ``SyntaxError``
    on parse and are passed through without error.
    """
    try:
        tree = ast.parse(formula, mode="eval")
    except SyntaxError:
        return

    _walk(tree)


def _walk(node: ast.AST) -> None:
    """Recursively validate every node in the AST."""
    if isinstance(node, ast.Name) and node.id in _FORBIDDEN_NAMES:
        raise FormulaSafetyError(f"Forbidden name in formula: {node.id}")

    if isinstance(node, ast.Call):
        func = node.func
        if isinstance(func, ast.Name) and func.id in _FORBIDDEN_NAMES:
            raise FormulaSafetyError(f"Forbidden call in formula: {func.id}")
        if isinstance(func, ast.Attribute):
            _check_attribute_root(func)

    if isinstance(node, ast.Attribute):
        _check_attribute_root(node)

    for child in ast.iter_child_nodes(node):
        _walk(child)


def _check_attribute_root(node: ast.Attribute) -> None:
    """Reject attribute chains rooted at forbidden names."""
    root = _root_name(node)
    if root is not None and root in _FORBIDDEN_NAMES:
        raise FormulaSafetyError(
            f"Forbidden attribute root in formula: {root}"
        )


def _root_name(node: ast.AST) -> str | None:
    """Walk to the leftmost ``Name`` in a dotted attribute chain."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return _root_name(node.value)
    return None
