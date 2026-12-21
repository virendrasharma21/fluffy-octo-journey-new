"""Safe compilation and execution of DKG Python equation snippets.

Implements the :class:`tracer_kb.rlvr_physics.protocols.GTEngine` structural contract:
``compile_equation`` builds a sandboxed callable from validated AST; ``execute``
runs it with concrete floats and normalizes numeric results.
"""

from __future__ import annotations

import decimal
import sys
import threading
from typing import Any, Callable, cast

import numpy as np

from ._safety import build_sandbox_namespace, rewrite_ellipsis_signature, validate_ast

__all__ = ["DKGExecutor"]


def _default_func_name(eq_id: str) -> str:
    """Derive a Python identifier from a DKG ``node_id`` when ``func_name`` is absent."""
    tail = eq_id.split(":", 1)[-1]
    return tail.replace("-", "_")


class DKGExecutor:
    """Safe equation executor using AST rewriting and a sandboxed namespace."""

    __slots__ = ("_cache", "_lock", "_namespace")

    def __init__(self) -> None:
        self._cache: dict[str, Callable[..., Any]] = {}
        self._lock = threading.Lock()
        self._namespace = build_sandbox_namespace()

    def compile_equation(self, eq_data: dict[str, Any]) -> Callable[..., Any]:
        """Compile a DKG equation dict into a safe callable.

        ``eq_data`` must provide:

        - ``node_id``: equation id (cache key).
        - ``input_variables``: list of dicts with ``param_key`` for the ellipsis rewrite.
        - ``implementations``: ``{"python": {"code": str}}`` with a ``def name(...):`` body.

        Raises:
            ValueError: missing code, rewrite/validation failure, or no callable defined.
        """
        eq_id = eq_data["node_id"]
        cached = self._cache.get(eq_id)
        if cached is not None:
            return cached

        impl = eq_data.get("implementations") or {}
        py = impl.get("python") or {}
        code = py.get("code", "")
        if not code or "def " not in code:
            msg = f"no executable Python for {eq_id!r}"
            raise ValueError(msg)

        param_keys = [
            iv["param_key"]
            for iv in eq_data.get("input_variables") or []
            if isinstance(iv, dict) and iv.get("param_key")
        ]

        rewritten = rewrite_ellipsis_signature(code, param_keys)
        violations = validate_ast(rewritten)
        if violations:
            msg = f"unsafe code in {eq_id!r}: {violations}"
            raise ValueError(msg)

        ns: dict[str, Any] = dict(self._namespace)
        filename = f"<{eq_id}>"
        exec(compile(rewritten, filename, "exec"), ns, ns)

        raw_name = (eq_data.get("func_name") or "").strip()
        func_name = raw_name or _default_func_name(eq_id)
        fn = ns.get(func_name)
        if fn is None or not callable(fn):
            fn = self._first_user_defined_callable(ns)

        if fn is None:
            msg = f"compiled code for {eq_id!r} did not define a callable"
            raise ValueError(msg)

        with self._lock:
            existing = self._cache.get(eq_id)
            if existing is not None:
                return existing
            self._cache[eq_id] = fn
            return fn

    def execute(self, fn: Callable[..., Any], inputs: dict[str, Any]) -> float:
        """Run a compiled equation with concrete inputs and return a float.

        Pure math in the sandbox is assumed bounded; no timeout is applied.
        """
        result = fn(**inputs)
        return _coerce_numeric_result(result)

    def execute_with_intermediates(
        self, fn: Callable[..., Any], inputs: dict[str, Any],
    ) -> tuple[float, dict[str, float]]:
        """Run a compiled equation, capturing intermediate local variables.

        Uses sys.settrace to inspect frame.f_locals at function return.
        Only the equation function's frame is traced (numpy/scipy internals
        are skipped by returning None from the global tracer).
        """
        captured: dict[str, float] = {}
        input_keys = set(inputs.keys())
        target_code = fn.__code__

        def _tracer(frame: Any, event: str, arg: Any) -> Any:
            if event == "call" and frame.f_code is target_code:
                def _local(frame: Any, event: str, arg: Any) -> Any:
                    if event == "return":
                        # arg is the return value object — use identity
                        # to skip the local that IS the return value
                        for k, v in frame.f_locals.items():
                            if k in input_keys or isinstance(v, bool):
                                continue
                            if v is arg:
                                continue
                            if isinstance(v, (int, float)):
                                captured[k] = float(v)
                            elif isinstance(v, np.generic) and np.ndim(v) == 0:
                                captured[k] = float(v)
                            elif isinstance(v, np.ndarray) and v.ndim == 0:
                                captured[k] = float(v.item())
                    return _local
                return _local
            return None

        old_trace = sys.gettrace()
        sys.settrace(_tracer)
        try:
            result = fn(**inputs)
        finally:
            sys.settrace(old_trace)

        return _coerce_numeric_result(result), captured

    def _first_user_defined_callable(self, ns: dict[str, Any]) -> Callable[..., Any] | None:
        for key, value in ns.items():
            if key in self._namespace or not callable(value):
                continue
            return cast(Callable[..., Any], value)
        return None


def _coerce_numeric_result(result: Any) -> float:
    if isinstance(result, bool):
        msg = "equation returned bool; expected a numeric scalar"
        raise TypeError(msg)
    if isinstance(result, (int, float)):
        return float(result)
    if isinstance(result, decimal.Decimal):
        return float(result)
    if isinstance(result, np.generic):
        return float(result)
    msg = f"equation returned non-numeric type: {type(result).__name__}"
    raise TypeError(msg)
