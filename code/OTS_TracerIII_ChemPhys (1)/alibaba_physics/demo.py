"""GT-aware offline demo client for the ``--mock`` path.

``build_demo_client(cfg, qas, trials)`` returns a :class:`MockClient` pre-loaded
with SYNTHETIC per-trial responses derived from each authored Q&A's FROZEN ground
truth, so an offline run exercises the full examine -> grade -> report -> accept
path and renders a realistic results table.

Engineered outcome (deterministic, order-independent — only the right/wrong COUNT
matters to grading):

* the FIRST question is built so Qwen is NOT stumped (it answers correctly
  ``>= ceil(0.6*trials)`` times) — this demonstrates the stumping gate REJECTING
  a question;
* every OTHER question has Qwen stumped (``>= ceil(0.6*trials)`` wrong) and
  Gemini solving (``> ceil(0.6*trials)`` ... actually ``>= frontier_pass``
  correct), i.e. a VALIDATED success.

These responses are NOT real model judgements — they exist solely to validate the
pipeline offline and to show what the table/JSONL look like. Run live (with
``OPENROUTER_API_KEY``) for real stumping results.
"""

from __future__ import annotations

import math
from typing import Any

from .examine import _EXAM_SYSTEM, _exam_user_prompt
from .openrouter import MockClient, _signature
from .schema import AlibabaQA


def _correct_text(qa: AlibabaQA) -> str:
    """A response whose final answer equals the GT (within the 1% band)."""
    body = qa.final_answer_body
    unit = f" \\mathrm{{{qa.answer_unit}}}" if qa.answer_unit else ""
    return (
        "I work through the problem step by step and arrive at the result.\n"
        f"Final Answer: ${body}{unit}$"
    )


def _wrong_text(qa: AlibabaQA) -> str:
    """A response whose final answer is clearly outside tolerance (stumped)."""
    if qa.gt_kind == "bool":
        body = r"\text{True}" if not bool(qa.gt_value) else r"\text{False}"
    else:
        v = float(qa.gt_value)
        if qa.gt_kind == "integer":
            body = str(int(round(v)) + 2)  # off-by-two: wrong integer
        else:
            wrong = v * 1.3 if v != 0 else 1.0  # +30%: well outside 1%
            body = f"{wrong:.6g}"
    unit = f" \\mathrm{{{qa.answer_unit}}}" if qa.answer_unit else ""
    return (
        "I make a conceptual error in an intermediate step.\n"
        f"Final Answer: ${body}{unit}$"
    )


def _pattern(correct: str, wrong: str, *, n_correct: int, trials: int) -> list[str]:
    n = max(0, min(trials, n_correct))
    return [correct] * n + [wrong] * (trials - n)


def build_demo_client(
    cfg: Any, qas: list[AlibabaQA], trials: int = 5
) -> MockClient:
    """Build a MockClient that yields a realistic mix of outcomes for ``qas``."""
    mc = MockClient(cfg)
    stump_min = math.ceil(0.6 * trials)      # Qwen must FAIL >= this to be stumped
    frontier_pass = math.ceil(0.6 * trials)  # a frontier model must PASS >= this
    for k, qa in enumerate(qas):
        messages = [
            {"role": "system", "content": _EXAM_SYSTEM},
            {"role": "user", "content": _exam_user_prompt(qa)},
        ]
        sig = _signature(messages)
        correct = _correct_text(qa)
        wrong = _wrong_text(qa)

        if k == 0:
            # NOT stumped: fail only stump_min-1 times (< the gate) so it rejects.
            qwen_correct = trials - (stump_min - 1)
        else:
            # Stumped: fail exactly stump_min times.
            qwen_correct = trials - stump_min

        mc.queue_keyed_responses(
            "qwen", sig, _pattern(correct, wrong, n_correct=qwen_correct, trials=trials)
        )
        gem_correct = min(trials, frontier_pass + 1)  # clearly solves
        mc.queue_keyed_responses(
            "gemini", sig, _pattern(correct, wrong, n_correct=gem_correct, trials=trials)
        )
        mc.queue_keyed_responses(
            "chatgpt", sig, _pattern(correct, wrong, n_correct=gem_correct, trials=trials)
        )
    return mc
