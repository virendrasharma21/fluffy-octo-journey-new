"""Distribution designer: governs dataset mix via quotas and curriculum specs.

The designer tracks what has been generated and steers the next generation
request toward underrepresented capability tags, difficulty bands, topology
classes, and domains.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from .types import GenerationRequest, TestCase, WorldState

__all__ = [
    "DistributionSpec",
    "QuotaDistributionDesigner",
]


class DistributionSpec(BaseModel):
    """Target dataset composition.  Quotas are minimum counts per attribute value."""

    model_config = ConfigDict(frozen=True)

    difficulty_bands: dict[str, tuple[float, float]] = Field(
        default_factory=lambda: {
            "easy": (1.0, 2.0),
            "medium": (2.0, 4.0),
            "hard": (4.0, 5.0),
        }
    )
    topology_quotas: dict[str, int] = Field(
        default_factory=lambda: {
            "single": 10,
            "chain": 30,
            "scored": 10,
        }
    )
    domain_min_coverage: int = 2
    visibility_mix: dict[str, float] = Field(
        default_factory=lambda: {
            "transparent": 0.3,
            "mixed": 0.5,
            "opaque": 0.2,
        }
    )
    negative_fraction: float = 0.05


class QuotaDistributionDesigner:
    """Steers generation requests toward underrepresented dataset regions."""

    def __init__(self, spec: DistributionSpec | None = None) -> None:
        self._spec = spec or DistributionSpec()
        self._domain_counts: dict[str, int] = {}
        self._topology_counts: dict[str, int] = {}
        self._difficulty_counts: dict[str, int] = {}
        self._total: int = 0

    def next_request(self, world: WorldState, split: str = "train") -> GenerationRequest:
        band = self._pick_underrepresented_band()
        lo, hi = self._spec.difficulty_bands[band]
        topology = self._pick_underrepresented_topology()

        return GenerationRequest(
            target_difficulty=(lo, hi),
            target_capabilities=(),
            target_topology=topology,
            target_doc_types=None,
            split=split,
        )

    def record(self, case: TestCase) -> None:
        self._total += 1
        for d in case.domain.split(", "):
            stripped = d.strip()
            if stripped:
                self._domain_counts[stripped] = self._domain_counts.get(stripped, 0) + 1

        topo = case.slice_bundle.topology_class
        self._topology_counts[topo] = self._topology_counts.get(topo, 0) + 1

        diff = case.difficulty
        for band, (lo, hi) in self._spec.difficulty_bands.items():
            if lo <= diff < hi:
                self._difficulty_counts[band] = self._difficulty_counts.get(band, 0) + 1
                break

    @property
    def stats(self) -> dict[str, Any]:
        return {
            "total": self._total,
            "domains": dict(sorted(self._domain_counts.items())),
            "topologies": dict(self._topology_counts),
            "difficulty_bands": dict(self._difficulty_counts),
        }

    def _pick_underrepresented_band(self) -> str:
        bands = list(self._spec.difficulty_bands.keys())
        if not self._difficulty_counts:
            return bands[1] if len(bands) > 1 else bands[0]
        min_band = min(bands, key=lambda b: self._difficulty_counts.get(b, 0))
        return min_band

    def _pick_underrepresented_topology(self) -> str:
        quotas = self._spec.topology_quotas
        if not quotas:
            return "chain"
        deficit = {
            t: max(0, q - self._topology_counts.get(t, 0))
            for t, q in quotas.items()
        }
        if any(d > 0 for d in deficit.values()):
            return max(deficit, key=deficit.get)  # type: ignore[arg-type]
        return "chain"
