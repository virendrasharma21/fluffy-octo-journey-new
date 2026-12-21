"""Structural typing contracts for the RLVR test-case generation pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, Protocol, Sequence, runtime_checkable

from .types import (
    ExhibitSet,
    FeasibilityResult,
    GenerationRequest,
    GroundTruth,
    InputSet,
    RenderedCase,
    Rubric,
    ScoredResponse,
    SliceBundle,
    TestCase,
    WorldState,
)

__all__ = [
    "GraphSource",
    "WorldSampler",
    "DistributionDesigner",
    "SliceStrategy",
    "InputFabricator",
    "FeasibilityCompiler",
    "GTEngine",
    "ExhibitGenerator",
    "RubricCompiler",
    "CaseRenderer",
    "Evaluator",
    "Exporter",
]


@runtime_checkable
class GraphSource(Protocol):
    def load(self, path: Path) -> Any:  # returns DKGGraph
        ...

    def executable_subgraph(self) -> Any:
        ...

    def topological_order(self, eq_ids: Sequence[str]) -> list[str]:
        ...

    def leaf_variables(self, eq_ids: Sequence[str]) -> set[str]:
        ...

    def node_data(self, node_id: str) -> dict:
        ...


@runtime_checkable
class WorldSampler(Protocol):
    def sample(self, graph: GraphSource, seed: int | None = None) -> WorldState:
        ...


@runtime_checkable
class DistributionDesigner(Protocol):
    def next_request(self, world: WorldState, split: str) -> GenerationRequest:
        ...

    def record(self, case: TestCase) -> None:
        ...


@runtime_checkable
class SliceStrategy(Protocol):
    name: str

    def select(
        self, graph: GraphSource, world: WorldState, request: GenerationRequest
    ) -> SliceBundle:
        ...


@runtime_checkable
class InputFabricator(Protocol):
    name: str

    def fabricate(
        self, slc: SliceBundle, graph: GraphSource, world: WorldState
    ) -> InputSet:
        ...


@runtime_checkable
class FeasibilityCompiler(Protocol):
    def validate(
        self,
        slc: SliceBundle,
        world: WorldState,
        inputs: InputSet,
        graph: GraphSource,
    ) -> FeasibilityResult:
        ...

    def repair(
        self,
        slc: SliceBundle,
        world: WorldState,
        inputs: InputSet,
        graph: GraphSource,
    ) -> InputSet:
        ...


@runtime_checkable
class GTEngine(Protocol):
    def compile_equation(self, eq_data: dict) -> Callable[..., Any]:
        ...

    def execute(self, fn: Callable[..., Any], inputs: dict[str, float]) -> float:
        ...


@runtime_checkable
class ExhibitGenerator(Protocol):
    def generate(
        self,
        slc: SliceBundle,
        inputs: InputSet,
        gt: GroundTruth,
        graph: GraphSource,
        world: WorldState,
        noise_level: float = 0.5,
    ) -> ExhibitSet:
        ...


@runtime_checkable
class RubricCompiler(Protocol):
    def compile(
        self,
        slc: SliceBundle,
        gt: GroundTruth,
        graph: GraphSource,
        exhibits: ExhibitSet | None = None,
    ) -> Rubric:
        ...


@runtime_checkable
class CaseRenderer(Protocol):
    def render(
        self,
        slc: SliceBundle,
        inputs: InputSet,
        gt: GroundTruth,
        rubric: Rubric,
        graph: GraphSource,
        exhibits: ExhibitSet | None = None,
    ) -> RenderedCase:
        ...


@runtime_checkable
class Evaluator(Protocol):
    def score(
        self, response: str, rubric: Rubric, gt: GroundTruth
    ) -> ScoredResponse:
        ...


@runtime_checkable
class Exporter(Protocol):
    name: str

    def export(self, cases: Sequence[TestCase], out: Path) -> int:
        ...
