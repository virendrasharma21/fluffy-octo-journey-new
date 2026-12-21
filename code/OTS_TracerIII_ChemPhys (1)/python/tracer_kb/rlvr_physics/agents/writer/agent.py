from __future__ import annotations

import math

from tracer_kb.rlvr_physics.types import RenderedCase, Exhibit, WorldState
from ..contracts import ArchitectOutput, ExecutorOutput, DocumentarianOutput, ExaminerOutput, WriterOutput
from .scenario_narrator import ScenarioNarrator
from .question_composer import QuestionComposer
from .reference_librarian import ReferenceLibrarian
from .ideal_response_writer import IdealResponseWriter
from .style_editor import StyleEditor


class WriterAgent:
    """Produce prompt + ideal response. Enforces leakage prevention."""

    def __init__(self):
        self.narrator = ScenarioNarrator()
        self.composer = QuestionComposer()
        self.librarian = ReferenceLibrarian()
        self.response_writer = IdealResponseWriter()
        self.editor = StyleEditor()

    def run(self, architect_output: ArchitectOutput, executor_output: ExecutorOutput,
            documentarian_output: DocumentarianOutput, examiner_output: ExaminerOutput,
            graph) -> WriterOutput:
        world = architect_output.world_state
        gt = executor_output.ground_truth
        exhibits = documentarian_output.exhibit_set

        domain = ", ".join(sorted(set(
            d for eq_id in gt.execution_order
            for d in (graph.node_data(eq_id).get("domain", []) if eq_id else [])
        )))

        # 1. Scenario narrative (does NOT see GT)
        scenario = self.narrator.narrate(world, domain, len(gt.steps))

        # 2. Questions (does NOT see GT values)
        exhibit_labels = [ex.exhibit_id for ex in exhibits.exhibits]
        questions = self.composer.compose(
            list(gt.execution_order), exhibit_labels, graph,
            documentarian_output.value_location_map,
        )

        # 3. References
        eq_names = [graph.node_data(eid).get("human_name", eid) for eid in gt.execution_order[:10]]
        var_names = list(executor_output.input_set.values.keys())[:10]
        refs = self.librarian.gather_references(eq_names, var_names)

        # 4. Collect stated constraints
        stated: list[str] = []
        for eq_id in gt.execution_order:
            eq = graph.node_data(eq_id)
            for ov in eq.get("overlays", []):
                if ov.get("visibility") == "stated" and ov.get("constraint_text"):
                    stated.append(ov["constraint_text"])

        # 5. Assemble prompt
        prompt_parts = [scenario, ""]
        for ex in exhibits.exhibits:
            prompt_parts.append(f"--- {ex.exhibit_id}: {ex.title} ---")
            prompt_parts.append(ex.content)
        if stated:
            prompt_parts.append("--- Conventions & Constraints ---")
            for j, s in enumerate(stated[:8], 1):
                prompt_parts.append(f"  {j}. {s}")
        if refs:
            prompt_parts.append("\n--- Reference Materials ---")
            for term, hits in list(refs.items())[:8]:
                for h in hits[:1]:
                    prompt_parts.append(f'  "{h["text"][:150]}" — {h["source"]}, {h["page"]}')
        prompt_parts.append("\n" + "━" * 60)
        prompt_parts.append("QUESTIONS")
        prompt_parts.append("━" * 60 + "\n")
        for q in questions:
            prompt_parts.append(q)
            prompt_parts.append("")

        prompt = "\n".join(prompt_parts)

        # 6. Leakage scan — only flag non-trivial GT outputs
        gt_values_str: set[str] = set()
        for step in gt.steps:
            if step.output is not None and not math.isnan(step.output) and abs(step.output) > 1.0:
                gt_values_str.add(f"{step.output:.6f}")

        leakage = False
        for val_str in gt_values_str:
            if val_str in prompt:
                leakage = True
                break

        # 7. Ideal response (this sub-agent DOES see GT)
        step_dicts = [s.model_dump() for s in gt.steps]
        ideal = self.response_writer.write(questions, step_dicts, exhibit_labels)

        rendered = RenderedCase(
            prompt=prompt,
            context_sections={"domain": domain},
            exhibits=exhibits.exhibits,
            sub_questions=tuple(questions),
            stated_constraints=tuple(stated),
            stressors_applied=(),
        )

        return WriterOutput(
            rendered_case=rendered,
            ideal_response=ideal,
            leakage_scan_passed=not leakage,
        )
