"""Universal types: TestVector, ConfusionPair, and the NodeBase Pydantic model.

TestVector and ConfusionPair are frozen value objects (dataclasses).
NodeBase is the abstract Pydantic v2 base for all 20 ontological node kinds.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing_extensions import Self

from tracer_kb.graph.enums import (
    AssetClassTag,
    CapabilityFamily,
    ComparisonRule,
    ConfusionFrequency,
    JurisdictionTag,
    NodeKind,
    UseCaseTag,
)


# ---------------------------------------------------------------------------
# Value objects
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class TestVector:
    """Machine-verifiable scenario exercising a knowledge node.

    Every node carries at least one TestVector — this is how subject-matter
    expertise lives in the graph and feeds RLVR ground truth.

    ``tags`` classifies the vector's pedagogical role:
      "standard_case", "edge_case", "near_miss", "boundary",
      "contradiction", "historical_exemplar"
    """

    description: str
    inputs: dict[str, Any]
    expected_outputs: dict[str, Any]
    comparison_rule: ComparisonRule
    tolerance: float | None = None
    tags: frozenset[str] = field(default_factory=frozenset)
    source_ref: str | None = None
    jurisdiction_context: str | None = None
    regime_context: str | None = None


@dataclass(frozen=True, slots=True)
class ConfusionPair:
    """Declared confusion risk between this node and another concept.

    GraphBuilder reads these to inject TERM_DISTINCTION constraint nodes
    into the evaluable obligation graph.
    """

    confused_with_name: str
    distinguishing_context: str
    failure_mode_if_confused: str
    confusion_frequency: ConfusionFrequency


# ---------------------------------------------------------------------------
# NodeBase — abstract root for all 20 node kinds
# ---------------------------------------------------------------------------


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class NodeBase(BaseModel):
    """Abstract base for all 20 ontological node kinds.

    Subclasses override ``kind`` as ``Literal[NodeKind.XXX]`` for
    discriminated-union dispatch and add domain-specific fields.
    """

    model_config = ConfigDict(frozen=True)

    id: UUID = Field(default_factory=uuid4)
    name: str
    kind: NodeKind
    description: str

    # RLVR tagging — drives capability scoring and slice selection
    capability_families: frozenset[CapabilityFamily] = frozenset()
    asset_class_scope: frozenset[AssetClassTag] = frozenset()
    use_case_scope: frozenset[UseCaseTag] = frozenset()
    jurisdiction_scope: frozenset[JurisdictionTag] = frozenset()
    capability_tags: frozenset[str] = frozenset()

    # Cross-reference links (multi-directional)
    provenance_refs: tuple[str, ...] = ()
    related_node_refs: tuple[str, ...] = ()
    confusion_pairs: tuple[ConfusionPair, ...] = ()

    # Test vectors — at least one required (enforced by validator)
    test_vectors: tuple[TestVector, ...] = ()

    # Lifecycle
    schema_version: str = "1.0.0"
    created_at: datetime = Field(default_factory=_utcnow)
    notes: str | None = None

    @model_validator(mode="after")
    def _require_test_vectors(self) -> Self:
        if not self.test_vectors:
            raise ValueError(
                f"{self.kind.value} node {self.name!r} requires at least one TestVector"
            )
        return self

    @model_validator(mode="after")
    def _validate_confusion_pairs(self) -> Self:
        for pair in self.confusion_pairs:
            if not pair.distinguishing_context:
                raise ValueError(
                    f"ConfusionPair on {self.name!r} with "
                    f"{pair.confused_with_name!r} has empty distinguishing_context"
                )
        return self
