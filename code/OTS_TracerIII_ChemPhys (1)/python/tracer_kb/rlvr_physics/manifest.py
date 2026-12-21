"""Replay manifest and audit bundle for RLVR case provenance.

Every generated case carries a manifest that makes it replayable:
DKG snapshot hash, world-state seed, strategy args, fabricator version,
exhibit generator model version, and exported dataset row IDs.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

__all__ = [
    "ReplayManifest",
    "AuditBundle",
    "ReleaseReport",
    "compute_dkg_hash",
]


class ReplayManifest(BaseModel):
    """Provenance record sufficient to reproduce a single test case."""

    model_config = ConfigDict(frozen=True)

    case_id: str
    dkg_snapshot_hash: str
    world_seed: int
    strategy_name: str
    strategy_args: dict[str, Any] = Field(default_factory=dict)
    fabricator_name: str
    fabricator_version: str = "v1"
    exhibit_generator_name: str | None = None
    exhibit_noise_level: float | None = None
    rubric_compiler_version: str = "v1"
    renderer_version: str = "v1"
    pipeline_version: str = "v2_enriched"
    generated_at: str = Field(default_factory=lambda: time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))


class AuditBundle(BaseModel):
    """Per-case audit artifact: manifest + structural QA results."""

    model_config = ConfigDict(frozen=True)

    manifest: ReplayManifest
    n_gt_steps: int
    n_rubric_items: int
    n_formula_items: int
    n_judge_items: int
    n_extraction_items: int
    n_hidden_constraints: int
    gt_has_nan: bool
    gt_has_inf: bool
    all_inputs_used: bool
    leakage_flags: tuple[str, ...] = ()


class ReleaseReport(BaseModel):
    """Aggregated release-readiness report for a dataset split."""

    model_config = ConfigDict(frozen=True)

    n_cases: int
    n_passed: int
    n_failed: int
    failures: tuple[str, ...] = ()
    diversity_score: float = 0.0
    domain_coverage: dict[str, int] = Field(default_factory=dict)
    difficulty_distribution: dict[str, int] = Field(default_factory=dict)
    golden_regression_pass: bool = True
    ready_to_ship: bool = False


def compute_dkg_hash(path: str | Path) -> str:
    """SHA-256 of the DKG JSON file for provenance tracking."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 16):
            h.update(chunk)
    return h.hexdigest()[:16]
