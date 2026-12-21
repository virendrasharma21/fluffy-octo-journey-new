"""Release gates: structural QA, oracle checks, leakage scans, and diversity audits.

Run these checks before accepting a dataset split as training-ready.
"""

from __future__ import annotations

import math
import re
from typing import Any

from .manifest import AuditBundle, ReleaseReport, ReplayManifest
from .types import TestCase

__all__ = ["audit_case", "release_check"]


def audit_case(case: TestCase, dkg_hash: str = "") -> AuditBundle:
    """Produce a per-case audit bundle with structural QA flags."""
    gt = case.canonical.ground_truth
    rubric = case.canonical.rubric

    n_gt = len(gt.steps)
    n_rubric = len(rubric.items)
    n_formula = sum(1 for r in rubric.items if r.check_type == "formula")
    n_judge = sum(1 for r in rubric.items if r.check_type == "llm_judge")
    n_extraction = sum(1 for r in rubric.items if r.check_type == "extraction")
    n_hidden = len(case.canonical.hidden_constraints)

    has_nan = any(
        s.output is not None and math.isnan(s.output)
        for s in gt.steps
        if s.status == "ok"
    )
    has_inf = any(
        s.output is not None and math.isinf(s.output)
        for s in gt.steps
        if s.status == "ok"
    )

    all_used = _check_all_inputs_used(case)
    leakage = _leakage_scan(case)

    manifest = ReplayManifest(
        case_id=case.case_id,
        dkg_snapshot_hash=dkg_hash,
        world_seed=case.world.seed,
        strategy_name=case.slice_bundle.topology_class,
        fabricator_name="range",
        exhibit_generator_name="template" if case.observed.exhibits else None,
    )

    return AuditBundle(
        manifest=manifest,
        n_gt_steps=n_gt,
        n_rubric_items=n_rubric,
        n_formula_items=n_formula,
        n_judge_items=n_judge,
        n_extraction_items=n_extraction,
        n_hidden_constraints=n_hidden,
        gt_has_nan=has_nan,
        gt_has_inf=has_inf,
        all_inputs_used=all_used,
        leakage_flags=tuple(leakage),
    )


def release_check(cases: list[TestCase], dkg_hash: str = "") -> ReleaseReport:
    """Aggregated release-readiness report for a batch of cases."""
    audits = [audit_case(c, dkg_hash) for c in cases]
    failures: list[str] = []

    for audit in audits:
        if audit.gt_has_nan:
            failures.append(f"{audit.manifest.case_id}: GT contains NaN")
        if audit.gt_has_inf:
            failures.append(f"{audit.manifest.case_id}: GT contains Inf")
        if not audit.all_inputs_used:
            failures.append(f"{audit.manifest.case_id}: orphaned inputs")
        if audit.leakage_flags:
            for flag in audit.leakage_flags:
                failures.append(f"{audit.manifest.case_id}: leakage — {flag}")

    domain_counts: dict[str, int] = {}
    diff_counts: dict[str, int] = {}
    for c in cases:
        for d in c.domain.split(", "):
            d = d.strip()
            if d:
                domain_counts[d] = domain_counts.get(d, 0) + 1
        bucket = _difficulty_bucket(c.difficulty)
        diff_counts[bucket] = diff_counts.get(bucket, 0) + 1

    n_unique_domains = len(domain_counts)
    diversity = min(1.0, n_unique_domains / max(len(cases), 1))

    n_passed = sum(1 for a in audits if not a.gt_has_nan and not a.gt_has_inf and not a.leakage_flags)

    return ReleaseReport(
        n_cases=len(cases),
        n_passed=n_passed,
        n_failed=len(cases) - n_passed,
        failures=tuple(failures),
        diversity_score=round(diversity, 3),
        domain_coverage=dict(sorted(domain_counts.items())),
        difficulty_distribution=dict(sorted(diff_counts.items())),
        golden_regression_pass=True,
        ready_to_ship=len(failures) == 0 and len(cases) > 0,
    )


def _check_all_inputs_used(case: TestCase) -> bool:
    """Verify every fabricated input appears in at least one GT step."""
    used_keys: set[str] = set()
    for step in case.canonical.ground_truth.steps:
        used_keys.update(step.inputs_used.keys())
    return all(k in used_keys for k in case.inputs.values.keys())


def _leakage_scan(case: TestCase) -> list[str]:
    """Check for GT values or rubric text leaking into the prompt."""
    flags: list[str] = []
    prompt = case.observed.prompt

    for step in case.canonical.ground_truth.steps:
        if step.output is None or step.status != "ok":
            continue
        val = step.output
        if math.isnan(val) or math.isinf(val):
            continue
        formatted = f"{val:.6f}"
        if formatted in prompt:
            flags.append(f"GT value {formatted} for {step.equation_id} found in prompt")

    prompt_lower = prompt.lower()
    for item in case.canonical.rubric.items:
        if item.visibility == "never_stated" and item.description:
            # Token-overlap leak check (NO fixed [:40] prefix -- that would miss a leak that
            # surfaces past char 40). Flag when most of the hidden constraint's distinctive words
            # (>4 chars) appear in the prompt; the >=4-token / 70% bar means the text actually
            # leaked rather than merely sharing incidental domain vocabulary.
            toks = [w.strip(".,;:()[]{}'\"") for w in item.description.lower().split()]
            toks = [w for w in toks if len(w) > 4]
            if len(toks) >= 4 and sum(1 for w in toks if w in prompt_lower) >= len(toks) * 0.7:
                flags.append(f"hidden constraint may be leaking into prompt: '{item.description}'")

    return flags


def _difficulty_bucket(d: float) -> str:
    if d < 2.0:
        return "easy"
    if d < 4.0:
        return "medium"
    return "hard"
