"""Layer 4: Procedures with control flow, branches, and edge cases.

``terms_referenced``, ``blocks_used``, ``equations_used`` are auto-computed
from content at construction time — never hand-maintained.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing_extensions import Self

__all__ = [
    "BranchCondition",
    "EdgeCaseHandler",
    "Procedure",
    "ProcedureStep",
]


class BranchCondition(BaseModel):
    model_config = ConfigDict(frozen=True)

    condition_id: str
    condition: str
    condition_evaluable: str | None = None


class EdgeCaseHandler(BaseModel):
    model_config = ConfigDict(frozen=True)

    case_id: str
    trigger: str
    behavior: str
    visibility: Literal["stated", "implicit", "never_stated"] = "implicit"


class ProcedureStep(BaseModel):
    model_config = ConfigDict(frozen=True)

    step_index: int
    equation_ref: str
    block_ref: str | None = None
    description: str = ""
    branch_conditions: tuple[BranchCondition, ...] = ()
    edge_case_handlers: tuple[EdgeCaseHandler, ...] = ()
    input_variable_ids: tuple[str, ...] = ()
    output_variable_id: str | None = None


class Procedure(BaseModel):
    """Multi-step computation with control flow and ordering."""

    model_config = ConfigDict(frozen=True)

    procedure_id: str
    name: str
    domain: str | None = None
    steps: tuple[ProcedureStep, ...]
    ordering_constraints: tuple[str, ...] = ()
    required_computations: tuple[str, ...] = ()

    terms_referenced: tuple[str, ...] = ()
    blocks_used: tuple[str, ...] = ()
    equations_used: tuple[str, ...] = ()

    @model_validator(mode="after")
    def _auto_compute_references(self) -> Self:
        if self.steps and not self.equations_used:
            eq_refs = tuple(dict.fromkeys(s.equation_ref for s in self.steps))
            blk_refs = tuple(dict.fromkeys(s.block_ref for s in self.steps if s.block_ref))
            var_refs: list[str] = []
            for s in self.steps:
                var_refs.extend(s.input_variable_ids)
                if s.output_variable_id:
                    var_refs.append(s.output_variable_id)
            object.__setattr__(self, "equations_used", eq_refs)
            object.__setattr__(self, "blocks_used", blk_refs)
            object.__setattr__(self, "terms_referenced", tuple(dict.fromkeys(var_refs)))
        return self
