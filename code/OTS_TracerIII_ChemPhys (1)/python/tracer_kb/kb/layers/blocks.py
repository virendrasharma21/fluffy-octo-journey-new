"""Layer 2: Atomic pure functions with typed execution strategies.

Six strategies: ALGEBRAIC, DISCRETE_BINNING, ROOT_FINDER, STATIC_LOOKUP,
DECISION_TREE, FUZZY_EXTRACT.  Each block carries exactly one matching payload;
validators reject mismatches at construction time.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing_extensions import Self

from .terms import TypedParam

__all__ = [
    "AlgebraicPayload",
    "BuildingBlock",
    "CommonError",
    "DecisionTreePayload",
    "DiscreteBinningPayload",
    "ExecutionStrategy",
    "FuzzyExtractPayload",
    "RootFinderPayload",
    "StaticLookupPayload",
    "TestVector",
]


class ExecutionStrategy(str, Enum):
    ALGEBRAIC = "algebraic"
    DISCRETE_BINNING = "discrete_binning"
    ROOT_FINDER = "root_finder"
    STATIC_LOOKUP = "static_lookup"
    DECISION_TREE = "decision_tree"
    FUZZY_EXTRACT = "fuzzy_extract"


class AlgebraicPayload(BaseModel):
    model_config = ConfigDict(frozen=True)
    formula: str
    code: str


class DiscreteBinningPayload(BaseModel):
    model_config = ConfigDict(frozen=True)
    bins: tuple[tuple[float, float, Any], ...] = ()


class RootFinderPayload(BaseModel):
    model_config = ConfigDict(frozen=True)
    objective: str
    initial_guess: float = 0.0
    bounds: tuple[float, float] = (-1e6, 1e6)


class StaticLookupPayload(BaseModel):
    model_config = ConfigDict(frozen=True)
    table: dict[str, float] = Field(default_factory=dict)
    interpolation: str = "none"


class DecisionTreePayload(BaseModel):
    model_config = ConfigDict(frozen=True)
    conditions: tuple[tuple[str, Any], ...] = ()


class FuzzyExtractPayload(BaseModel):
    model_config = ConfigDict(frozen=True)
    pattern: str = ""
    confidence_threshold: float = 0.8


Payload = Union[
    AlgebraicPayload,
    DiscreteBinningPayload,
    RootFinderPayload,
    StaticLookupPayload,
    DecisionTreePayload,
    FuzzyExtractPayload,
]

_STRATEGY_TO_PAYLOAD: dict[ExecutionStrategy, type] = {
    ExecutionStrategy.ALGEBRAIC: AlgebraicPayload,
    ExecutionStrategy.DISCRETE_BINNING: DiscreteBinningPayload,
    ExecutionStrategy.ROOT_FINDER: RootFinderPayload,
    ExecutionStrategy.STATIC_LOOKUP: StaticLookupPayload,
    ExecutionStrategy.DECISION_TREE: DecisionTreePayload,
    ExecutionStrategy.FUZZY_EXTRACT: FuzzyExtractPayload,
}


class CommonError(BaseModel):
    model_config = ConfigDict(frozen=True)
    error_id: str
    description: str
    trigger_condition: str = ""
    consequence: str = ""


class TestVector(BaseModel):
    model_config = ConfigDict(frozen=True)
    inputs: dict[str, Any]
    expected_output: Any
    description: str | None = None


class BuildingBlock(BaseModel):
    """Atomic pure function with a single execution strategy and typed I/O."""

    model_config = ConfigDict(frozen=True)

    block_id: str
    name: str
    strategy: ExecutionStrategy
    inputs: tuple[TypedParam, ...] = ()
    output: TypedParam | None = None
    payload: Payload
    common_errors: tuple[CommonError, ...] = ()
    test_vectors: tuple[TestVector, ...] = ()
    source_equation_id: str | None = None

    @model_validator(mode="after")
    def _payload_matches_strategy(self) -> Self:
        expected = _STRATEGY_TO_PAYLOAD.get(self.strategy)
        if expected and not isinstance(self.payload, expected):
            msg = (
                f"strategy {self.strategy.value} requires {expected.__name__}, "
                f"got {type(self.payload).__name__}"
            )
            raise ValueError(msg)
        return self
