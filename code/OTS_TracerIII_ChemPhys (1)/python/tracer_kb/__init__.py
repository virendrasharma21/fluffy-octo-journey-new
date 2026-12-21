"""tracer_kb — RLVR training data generator for financial domain reasoning.

This package contains:
  - graph: Ontological schema — 20 node kinds, 129 edge rows, validation.
  - validation: Formula safety and cross-field validators.
  - sympy_service: Python gRPC/HTTP server that renders financial formulas.
"""

from __future__ import annotations

__all__: list[str] = ["graph", "sympy_service", "validation"]
