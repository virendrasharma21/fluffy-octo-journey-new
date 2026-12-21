"""Layer 1: Domain vocabulary as types.

Defines base type, unit, precision, ranges, and confusion pairs with context.
Enables composition-time type checking (e.g. ``qualifying_income`` vs ``gross_income``).
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

__all__ = ["BaseType", "ConfusionPair", "FinancialType", "TypedParam"]

BaseType = Literal[
    "rate", "price", "ratio", "count", "time",
    "currency", "weight", "volatility", "indicator", "other",
]


class ConfusionPair(BaseModel):
    model_config = ConfigDict(frozen=True)

    confused_with_id: str
    distinction: str
    context: str | None = None
    severity: Literal["low", "medium", "high"] = "medium"


class FinancialType(BaseModel):
    """A domain quantity with semantics sufficient for composition-time checking."""

    model_config = ConfigDict(frozen=True)

    type_id: str
    name: str
    base_type: BaseType
    unit: str | None = None
    precision: int | None = None
    valid_range: tuple[float | None, float | None] = (None, None)
    edge_range: tuple[float | None, float | None] = (None, None)
    confusion_pairs: tuple[ConfusionPair, ...] = ()
    domain: str | None = None
    source_variable_id: str | None = None


class TypedParam(BaseModel):
    """A named parameter typed by a :class:`FinancialType`."""

    model_config = ConfigDict(frozen=True)

    param_key: str
    type_ref: str
    description: str = ""
