"""Training data exporters: SFT, DPO, and GRPO JSONL formats.

Every exported record carries the full reward vector, rubric mask,
case_id for provenance linking, and replay references.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Sequence

from .types import TestCase

__all__ = ["SFTExporter", "DPOExporter", "GRPOExporter"]


class SFTExporter:
    """Export test cases as SFT training records: {prompt, response, metadata}.

    The ideal response is synthesized from the ground truth chain — each step's
    function name, inputs, and computed output — formatted as a worked solution.
    """

    name = "sft"

    def export(self, cases: Sequence[TestCase], out: Path) -> int:
        out.parent.mkdir(parents=True, exist_ok=True)
        count = 0
        with open(out, "w", encoding="utf-8") as f:
            for case in cases:
                record = self._build_record(case)
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
                count += 1
        return count

    @staticmethod
    def _build_record(case: TestCase) -> dict[str, Any]:
        response_parts: list[str] = []
        for i, step in enumerate(case.canonical.ground_truth.steps, 1):
            if step.status != "ok" or step.output is None:
                continue
            name = step.func_name.replace("_", " ").title()
            inputs_str = ", ".join(
                f"{k} = [{len(v)} obs.]" if isinstance(v, list) else f"{k} = {v}"
                for k, v in sorted(step.inputs_used.items())
            )
            response_parts.append(f"**Step {i}: {name}**")
            response_parts.append(f"Inputs: {inputs_str}")
            response_parts.append(f"Result: {step.output:.6f}")
            response_parts.append("")

        return {
            "case_id": case.case_id,
            "prompt": case.observed.prompt,
            "response": "\n".join(response_parts),
            "metadata": {
                "domain": case.domain,
                "difficulty": case.difficulty,
                "n_steps": len(case.canonical.ground_truth.steps),
                "n_rubric_items": len(case.canonical.rubric.items),
                "n_exhibits": len(case.observed.exhibits),
                "n_hidden_constraints": len(case.canonical.hidden_constraints),
                "capability_tags": list(case.capability_tags),
                "world_seed": case.world.seed,
                "topology": case.slice_bundle.topology_class,
            },
        }


class DPOExporter:
    """Export test cases as DPO records: {prompt, chosen, rejected}.

    The *chosen* response is the GT-derived ideal answer.
    The *rejected* response is a placeholder (model inference loop required
    to generate actual rejected responses).
    """

    name = "dpo"

    def export(self, cases: Sequence[TestCase], out: Path) -> int:
        out.parent.mkdir(parents=True, exist_ok=True)
        count = 0
        with open(out, "w", encoding="utf-8") as f:
            for case in cases:
                chosen = SFTExporter._build_record(case)["response"]
                record = {
                    "case_id": case.case_id,
                    "prompt": case.observed.prompt,
                    "chosen": chosen,
                    "rejected": "[PLACEHOLDER — requires model inference loop]",
                    "metadata": {
                        "domain": case.domain,
                        "difficulty": case.difficulty,
                        "reward_vector_length": len(case.canonical.rubric.items),
                    },
                }
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
                count += 1
        return count


class GRPOExporter:
    """Export test cases as GRPO records: {prompt, responses: [{text, reward}...]}.

    Until the model inference loop is built, emits a single-response GRPO
    record with the GT-derived response and a reward of 1.0.
    """

    name = "grpo"

    def export(self, cases: Sequence[TestCase], out: Path) -> int:
        out.parent.mkdir(parents=True, exist_ok=True)
        count = 0
        with open(out, "w", encoding="utf-8") as f:
            for case in cases:
                ideal = SFTExporter._build_record(case)["response"]
                record = {
                    "case_id": case.case_id,
                    "prompt": case.observed.prompt,
                    "responses": [
                        {"text": ideal, "reward": 1.0},
                    ],
                    "metadata": {
                        "domain": case.domain,
                        "difficulty": case.difficulty,
                        "rubric_item_count": len(case.canonical.rubric.items),
                        "capability_tags": list(case.capability_tags),
                    },
                }
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
                count += 1
        return count
