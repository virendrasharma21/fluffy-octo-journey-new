"""Which BRANCH of a piecewise corpus function actually fired.

WHY THIS EXISTS
---------------
The DKG stores ONE branch of a multi-return corpus function in its ``formula`` field:
measured over the physics corpus, 377 of 476 multi-return functions have a ``formula``
that is exactly one branch's return expression (370 of them the FIRST branch), and the
``branch_conditions`` list holds the ``if``/``elif`` header lines as detached strings with
no link to the return each one guards. The GT engine executes the real function, so the
NUMBER is right -- but every consumer downstream of ``formula`` sees a single branch:

  * ``generate_rlvr_cases_physics.py`` attaches ``formula`` to each GT step, which is what
    the prose author and the auditor read;
  * RCGS **section 1b** ("reconcile each function's CLAIMED regime against what its FORMULA
    actually computes") is therefore *impossible to perform correctly* on a piecewise
    function -- the author is shown one branch and asked to judge the whole.

Measured consequence: ``compressible_drag_coefficient`` shipped ``formula`` =
``"C_D_incomp * (1 + 0.6)  # supersonic"`` and ``drag_coefficient_sphere_empirical``
shipped ``formula`` = ``"0.1"`` -- a bare constant with no Reynolds condition anywhere.
Cases built on them were graded against a branch rule no solver could recover from the
prompt (report_physics.md blockers 9, 55, 66, 135).

WHAT THIS MODULE PROVIDES
-------------------------
``branch_map(fn)``      static: every ``return`` in the function, in source order, with the
                        chain of ``if``/``elif``/``else`` tests that guards it.
``fired_branch(...)``   dynamic: given the line the function returned from, which entry of
                        that map actually executed.

The map is built from the function's own source via ``ast`` -- never from the DKG string --
so it is the code's truth, and it degrades to ``{}`` (never raises) for anything it cannot
parse. Nothing here touches the returned VALUE: this is observation only.
"""

from __future__ import annotations

import ast
import inspect
import textwrap
from typing import Any, Callable

__all__ = ["branch_map", "fired_branch", "is_piecewise", "guarded_formula"]

_MAP_CACHE: dict[Any, dict[int, dict[str, Any]]] = {}


def _unwrap(fn: Callable[..., Any]) -> Callable[..., Any]:
    """The real function behind ``@enforce_units`` (and any other decorator)."""
    try:
        return inspect.unwrap(fn)
    except Exception:  # noqa: BLE001
        return fn


def _guard_text(node: ast.AST) -> str:
    try:
        return ast.unparse(node)
    except Exception:  # noqa: BLE001
        return ""


def _always_returns(body: list[ast.stmt]) -> bool:
    """True when *body* cannot fall through -- its last statement is a ``return``/``raise``.

    Only then does a following statement imply the guard was false; an ``if`` whose body
    merely assigns still falls through on BOTH paths and contributes no negation.
    """
    if not body:
        return False
    last = body[-1]
    if isinstance(last, (ast.Return, ast.Raise)):
        return True
    if isinstance(last, ast.If) and last.orelse:
        return _always_returns(last.body) and _always_returns(last.orelse)
    return False


def _walk(body: list[ast.stmt], guards: list[str], out: list[dict[str, Any]]) -> None:
    """Collect every ``Return`` under *body*, tagging it with the guard chain that reaches it.

    ``guards`` accumulates the conditions that must hold, in order, for control to arrive
    here -- a negated test is rendered ``not (<test>)`` so an ``else`` branch carries the
    real condition rather than the empty string. Loops/try bodies are descended into so a
    ``return`` inside them is still found, but they contribute no guard of their own.
    """
    # An `if` WITHOUT an else that returns does not end the block: everything after it is
    # reached only when that test was false. Without carrying those negations, the common
    # guard-clause shape
    #     if abs(x) < tol: return x / 3.0      <- branch 0, guard "abs(x) < tol"
    #     return 1/tanh(x) - 1/x               <- branch 1, guard "" (WRONG: it is the
    #                                             large-argument branch, not unconditional)
    # hands the judge an empty guard for the branch that actually carries the physics.
    fallthrough: list[str] = []
    for stmt in body:
        here = [*guards, *fallthrough]
        if isinstance(stmt, ast.Return) and stmt.value is not None:
            out.append({
                "lineno": stmt.lineno,
                "guard": " and ".join(g for g in here if g),
                "expr": _guard_text(stmt.value),
            })
        elif isinstance(stmt, ast.If):
            test = _guard_text(stmt.test)
            _walk(stmt.body, [*here, test], out)
            if stmt.orelse:
                _walk(stmt.orelse, [*here, f"not ({test})" if test else ""], out)
            elif test and _always_returns(stmt.body):
                fallthrough.append(f"not ({test})")
        elif isinstance(stmt, (ast.For, ast.While, ast.With, ast.Try)):
            for attr in ("body", "orelse", "finalbody"):
                inner = getattr(stmt, attr, None)
                if inner:
                    _walk(inner, guards, out)
            for handler in getattr(stmt, "handlers", ()) or ():
                _walk(handler.body, guards, out)


def branch_map(fn: Callable[..., Any]) -> dict[int, dict[str, Any]]:
    """``{absolute_lineno: {"index", "guard", "expr", "n_branches"}}`` for *fn*.

    Keys are ABSOLUTE line numbers in the corpus file, so they compare directly against a
    traced frame's ``f_lineno``. Returns ``{}`` for a single-return function (nothing to
    disambiguate) and for anything whose source cannot be read or parsed.
    """
    inner = _unwrap(fn)
    code = getattr(inner, "__code__", None)
    if code is None:
        return {}
    cached = _MAP_CACHE.get(code)
    if cached is not None:
        return cached

    result: dict[int, dict[str, Any]] = {}
    try:
        src = textwrap.dedent(inspect.getsource(inner))
        tree = ast.parse(src)
        fdef = next((n for n in ast.walk(tree)
                     if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))), None)
        if fdef is not None:
            found: list[dict[str, Any]] = []
            _walk(fdef.body, [], found)
            if len(found) > 1:
                # getsource() line 1 is the first decorator (or the def when undecorated);
                # co_firstlineno points at the SAME first line, so the offset is exact
                # regardless of how many decorators sit above the def.
                offset = code.co_firstlineno - 1
                for i, entry in enumerate(found):
                    result[entry["lineno"] + offset] = {
                        "index": i,
                        "guard": entry["guard"],
                        "expr": entry["expr"],
                        "n_branches": len(found),
                    }
    except Exception:  # noqa: BLE001 - observation must never break GT
        result = {}

    _MAP_CACHE[code] = result
    return result


def is_piecewise(fn: Callable[..., Any]) -> bool:
    """True when *fn* has more than one reachable ``return`` expression."""
    return bool(branch_map(fn))


def fired_branch(fn: Callable[..., Any], lineno: int | None) -> dict[str, Any] | None:
    """The branch entry whose ``return`` is at *lineno*, or ``None``.

    ``None`` means "not piecewise, or the fired line is not a recorded return" -- both are
    silent non-events, never errors: a missing observation must not fail a step.
    """
    if lineno is None:
        return None
    bmap = branch_map(fn)
    if not bmap:
        return None
    entry = bmap.get(int(lineno))
    if entry is None:
        return None
    return dict(entry)


def guarded_formula(fn: Callable[..., Any]) -> str:
    """The FULL piecewise formula as one readable string, for the ``formula`` field.

    ``"if Ma < 0.7: C_D_incomp / np.sqrt(1 - Ma ** 2) | elif Ma < 1.2: ... | else: ..."``

    This is what section 1b needs and what the single-branch ``formula`` string withholds.
    Returns ``""`` when the function is not piecewise, so callers keep the existing DKG
    ``formula`` unchanged in that (majority) case.
    """
    bmap = branch_map(fn)
    if not bmap:
        return ""
    parts = []
    for _lineno, e in sorted(bmap.items(), key=lambda kv: kv[1]["index"]):
        guard = e["guard"]
        parts.append(f"if {guard}: {e['expr']}" if guard else f"otherwise: {e['expr']}")
    return " | ".join(parts)
