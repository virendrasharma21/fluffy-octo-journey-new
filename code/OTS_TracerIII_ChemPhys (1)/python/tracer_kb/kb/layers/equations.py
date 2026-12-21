"""Layer 3: Named compositions of building blocks.

Equations are ordered sequences of block references with input mappings.
No branching — control flow belongs in Layer 4 (procedures).
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["Equation", "EquationStep"]


class EquationStep(BaseModel):
    model_config = ConfigDict(frozen=True)

    step_index: int
    block_ref: str
    input_mapping: dict[str, str] = {}


class Equation(BaseModel):
    """Named composition of blocks with typed I/O."""

    model_config = ConfigDict(frozen=True)

    equation_id: str
    name: str
    steps: tuple[EquationStep, ...]
    input_types: tuple[str, ...] = ()
    output_type: str | None = None
    domain: str | None = None
    source_equation_id: str | None = None
