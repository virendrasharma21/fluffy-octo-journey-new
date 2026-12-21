"""Evaluator: score model responses against the rubric and ground truth.

Supports three check types:
- formula: compare extracted numeric answer to GT with tolerance
- extraction: verify the model extracted the correct input value
- llm_judge: reserved for future LLM-judge integration via Go fan-out
- categorical: binary check on edge case identification
"""

from __future__ import annotations

import math
import re
from typing import Any

from .types import GroundTruth, Rubric, RubricItem, ScoredResponse

__all__ = ["FormulaEvaluator"]


class FormulaEvaluator:
    """Score model responses using formula checks and numeric extraction.

    LLM-judge items are scored as ``None`` (not evaluated) since the Go
    fan-out service integration is deferred to a later milestone.
    """

    def score(
        self, response: str, rubric: Rubric, gt: GroundTruth
    ) -> ScoredResponse:
        item_scores: dict[str, bool | float] = {}
        reward_bits: list[float] = []

        gt_by_eq: dict[str, float] = {}
        for step in gt.steps:
            if step.status == "ok" and step.output is not None:
                gt_by_eq[step.equation_id] = step.output

        for item in rubric.items:
            result = self._evaluate_item(item, response, gt_by_eq)
            item_scores[item.item_id] = result
            reward_bits.append(1.0 if result is True else 0.0 if result is False else 0.5)

        total = sum(reward_bits)
        n = max(len(reward_bits), 1)

        return ScoredResponse(
            response_text=response,
            item_scores=item_scores,
            reward_vector=tuple(reward_bits),
            aggregate_reward=round(total / n, 4),
        )

    def _evaluate_item(
        self,
        item: RubricItem,
        response: str,
        gt_by_eq: dict[str, float],
    ) -> bool | float | None:
        if item.check_type == "formula":
            return self._check_formula(item, response, gt_by_eq)
        if item.check_type == "extraction":
            return self._check_extraction(item, response)
        if item.check_type == "llm_judge":
            return None
        if item.check_type == "categorical":
            return self._check_categorical(item, response)
        return None

    @staticmethod
    def _check_formula(
        item: RubricItem, response: str, gt_by_eq: dict[str, float]
    ) -> bool | None:
        expected = item.expected
        if expected is None and item.equation_id:
            expected = gt_by_eq.get(item.equation_id)
        if expected is None or not isinstance(expected, (int, float)):
            return None
        if math.isnan(expected) or math.isinf(expected):
            return None

        numbers = _extract_numbers(response)
        if not numbers:
            return False

        tol = item.tolerance if item.tolerance > 0 else 1e-4
        for num in numbers:
            if abs(expected) < 1e-10:
                if abs(num) < tol:
                    return True
            else:
                rel_err = abs(num - expected) / abs(expected)
                if rel_err < tol:
                    return True
        return False

    @staticmethod
    def _check_extraction(item: RubricItem, response: str) -> bool | None:
        if item.expected is None or not isinstance(item.expected, (int, float)):
            return None
        numbers = _extract_numbers(response)
        tol = item.tolerance if item.tolerance > 0 else 1e-4
        for num in numbers:
            if abs(item.expected) < 1e-10:
                if abs(num) < tol:
                    return True
            else:
                rel_err = abs(num - float(item.expected)) / abs(float(item.expected))
                if rel_err < tol:
                    return True
        return False

    @staticmethod
    def _check_categorical(item: RubricItem, response: str) -> bool | None:
        desc = item.description.lower()
        keywords = [w for w in desc.split() if len(w) > 4][:5]
        if not keywords:
            return None
        resp_lower = response.lower()
        matches = sum(1 for kw in keywords if kw in resp_lower)
        return matches >= len(keywords) * 0.4


_NUMBER_RE = re.compile(
    r"(?<![a-zA-Z])"
    r"[-+]?"
    r"(?:\d{1,3}(?:,\d{3})*|\d+)"
    r"(?:\.\d+)?"
    r"(?:[eE][-+]?\d+)?"
    r"(?:%|M|B)?"
    r"(?![a-zA-Z])"
)


def _extract_numbers(text: str) -> list[float]:
    """Extract all plausible numeric values from response text."""
    results: list[float] = []
    for match in _NUMBER_RE.finditer(text):
        raw = match.group()
        multiplier = 1.0
        if raw.endswith("%"):
            raw = raw[:-1]
            multiplier = 0.01
        elif raw.endswith("M"):
            raw = raw[:-1]
            multiplier = 1e6
        elif raw.endswith("B"):
            raw = raw[:-1]
            multiplier = 1e9
        raw = raw.replace(",", "")
        try:
            results.append(float(raw) * multiplier)
        except ValueError:
            continue
    return results
