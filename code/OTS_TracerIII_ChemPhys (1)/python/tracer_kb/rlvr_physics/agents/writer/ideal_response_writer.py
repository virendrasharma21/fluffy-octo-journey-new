from __future__ import annotations

from ..consensus import consensus
from ..prompts import IDEAL_RESPONSE_WRITER_SYSTEM


class IdealResponseWriter:
    """Write gold-standard step-by-step solution. Uses multi-LLM consensus."""

    def write(self, questions: list[str], gt_steps: list[dict], exhibit_labels: list[str]) -> str:
        step_details = []
        for i, (q, step) in enumerate(zip(questions, gt_steps), 1):
            inputs_str = ", ".join(f"{k} = [{len(v)} obs.]" if isinstance(v, list) else f"{k} = {v}" for k, v in step.get("inputs_used", {}).items())
            step_details.append(
                f"Q{i}: {step.get('func_name', '?').replace('_', ' ').title()}\n"
                f"  Inputs: {inputs_str}\n"
                f"  Correct output: {step.get('output', '?')}"
            )

        prompt = (
            f"Questions:\n" + "\n".join(questions[:15]) + "\n\n"
            f"Ground truth (write the ideal response showing these calculations):\n" +
            "\n".join(step_details[:15]) + "\n\n"
            f"Exhibits available: {', '.join(exhibit_labels)}\n\n"
            f"Write a complete step-by-step solution."
        )

        try:
            result = consensus(
                IDEAL_RESPONSE_WRITER_SYSTEM, prompt,
                model_keys=["claude", "deepseek"],
                max_tokens=3000,
            )
            if result.text:
                return result.text
        except Exception:
            pass

        # Deterministic fallback
        parts = []
        for i, step in enumerate(gt_steps, 1):
            func = step.get("func_name", "?").replace("_", " ").title()
            inputs_str = ", ".join(f"{k} = [{len(v)} obs.]" if isinstance(v, list) else f"{k} = {v}" for k, v in step.get("inputs_used", {}).items())
            parts.append(f"**Step {i}: {func}**\nInputs: {inputs_str}\nResult: {step.get('output', '?')}\n")
        return "\n".join(parts)
