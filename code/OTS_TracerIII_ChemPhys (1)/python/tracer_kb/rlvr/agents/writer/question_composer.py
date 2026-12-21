from __future__ import annotations

from ..consensus import call_single_model, MODELS
from ..prompts import QUESTION_COMPOSER_SYSTEM


class QuestionComposer:
    """Compose compound sequential questions. Does NOT see GT values or formulas."""

    def compose(self, execution_order: list[str], exhibit_labels: list[str], graph, exhibit_var_map: dict[str, str]) -> list[str]:
        questions = []
        for i, eq_id in enumerate(execution_order, 1):
            try:
                eq = graph.node_data(eq_id)
            except KeyError:
                questions.append(f"Q{i}. Compute the next value in the analysis chain.")
                continue

            name = eq.get("human_name", eq.get("func_name", eq_id))

            relevant_exhibits: set[str] = set()
            for iv in eq.get("input_variables", []):
                vid = iv.get("variable_id", "")
                if vid in exhibit_var_map:
                    relevant_exhibits.add(exhibit_var_map[vid])

            ex_ref = f" (refer to {', '.join(sorted(relevant_exhibits))})" if relevant_exhibits else ""

            if i == 1:
                q = f"Q{i}. Using the data provided{ex_ref}, compute the **{name}**. Show your work."
            else:
                q = f"Q{i}. Using your result from Q{i-1}{ex_ref}, compute the **{name}**. Show all calculations."
            questions.append(q)

        return questions
