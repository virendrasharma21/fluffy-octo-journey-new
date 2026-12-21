from __future__ import annotations

import math

from ..consensus import call_single_model, MODELS
from ..contracts import WriterOutput, ExaminerOutput, ExecutorOutput, ArchitectOutput, DocumentarianOutput, AuditorVerdict
from .numeric_reverifier import NumericReverifier
from .leakage_hunter import LeakageHunter
from .coherence_checker import CoherenceChecker
from .adversarial_probe import AdversarialProbe
from .citation_verifier import CitationVerifier
from .diversity_checker import DiversityChecker


class AuditorAgent:
    """Final QA gate. Runs all verification checks."""

    def __init__(self):
        self.reverifier = NumericReverifier()
        self.leakage = LeakageHunter()
        self.coherence = CoherenceChecker()
        self.probe = AdversarialProbe()
        self.citations = CitationVerifier()
        self.diversity = DiversityChecker()

    def run(self, architect_output: ArchitectOutput, executor_output: ExecutorOutput,
            documentarian_output: DocumentarianOutput, examiner_output: ExaminerOutput,
            writer_output: WriterOutput, graph,
            existing_case_eqs: list[set[str]] | None = None) -> AuditorVerdict:

        issues: list[str] = []
        warnings: list[str] = []

        gt = executor_output.ground_truth
        prompt = writer_output.rendered_case.prompt

        # 1. Numeric reverification
        step_dicts = [s.model_dump() for s in gt.steps]
        rev_ok, rev_issues = self.reverifier.reverify(step_dicts, graph)
        if not rev_ok:
            issues.extend(rev_issues)

        # 2. Leakage scan
        gt_values = [s.output for s in gt.steps if s.output is not None]
        hidden = list(examiner_output.hidden_constraints)
        leak_ok, leak_flags = self.leakage.hunt(prompt, gt_values, hidden)
        if not leak_ok:
            issues.extend(leak_flags)

        # 3. Writer's own leakage scan
        if not writer_output.leakage_scan_passed:
            issues.append("Writer's internal leakage scan failed")

        # 4. Coherence
        world_dict = architect_output.world_state.model_dump()
        exhibit_dicts = [ex.model_dump() for ex in documentarian_output.exhibit_set.exhibits]
        coh_ok, coh_issues = self.coherence.check(prompt, exhibit_dicts, world_dict)
        if not coh_ok:
            warnings.extend(coh_issues)

        # 5. Rubric completeness
        rubric = examiner_output.rubric
        formula_items = [r for r in rubric.items if r.check_type == "formula" and r.equation_id]
        eq_ids_with_formula = {r.equation_id for r in formula_items}
        for eq_id in gt.execution_order:
            if eq_id not in eq_ids_with_formula:
                issues.append(f"Missing formula rubric item for {eq_id}")

        # 5b. Data availability for rubric questions (W24)
        value_locs = documentarian_output.exhibit_set.value_locations
        for step in gt.steps:
            if step.status != "ok":
                continue
            for var_id in step.inputs_used:
                if var_id not in value_locs:
                    # Input not mapped to any exhibit — check if it's an intermediate output
                    is_intermediate = any(
                        s.equation_id != step.equation_id and s.func_name == var_id
                        for s in gt.steps if s.status == "ok"
                    )
                    if not is_intermediate:
                        issues.append(
                            f"Input '{var_id}' for {step.equation_id} has no exhibit mapping "
                            f"and is not an intermediate output — question is unanswerable"
                        )

        # 6. Adversarial probe
        rubric_summary = f"{len(rubric.items)} items: {sum(1 for r in rubric.items if r.check_type=='formula')} formula, {sum(1 for r in rubric.items if r.check_type=='llm_judge')} judge"
        criticals, probe_warnings = self.probe.probe(prompt, rubric_summary)
        if criticals:
            warnings.extend(criticals)
        if probe_warnings:
            warnings.extend(probe_warnings)

        # 7. Citation accuracy in ideal_response (W26/W48)
        ideal_response = getattr(writer_output, "ideal_response", "")
        if ideal_response:
            cite_ok, cite_issues = self.citations.verify(ideal_response, exhibit_dicts)
            if not cite_ok:
                warnings.extend(cite_issues)

        # 8. Confuser/GT collision check (W12)
        gt_outputs = [s.output for s in gt.steps if s.output is not None and s.status == "ok"]
        for ex in documentarian_output.exhibit_set.exhibits:
            for noise_label, noise_val in ex.noise_values.items():
                for gt_val in gt_outputs:
                    if math.isnan(gt_val) or math.isinf(gt_val):
                        continue
                    tol = max(abs(gt_val) * 1e-4, 1e-6)
                    if abs(noise_val - gt_val) <= tol:
                        issues.append(
                            f"Confuser '{noise_label}' in {ex.exhibit_id} "
                            f"(value={noise_val}) collides with GT output {gt_val}"
                        )

        # 9. Array/matrix input completeness (W22)
        all_exhibit_text = " ".join(ex.content for ex in documentarian_output.exhibit_set.exhibits)
        for step in gt.steps:
            if step.status != "ok":
                continue
            for var_id, val in step.inputs_used.items():
                if not isinstance(val, list) or len(val) < 2:
                    continue
                found = sum(1 for elem in val if isinstance(elem, (int, float)) and f"{elem}" in all_exhibit_text)
                coverage = found / len(val) if val else 1.0
                if coverage < 0.8:
                    warnings.append(
                        f"Array input '{var_id}' for {step.equation_id}: "
                        f"only {found}/{len(val)} elements found in exhibits ({coverage:.0%} coverage)"
                    )

        # 10. Impossible exhibit values — LLM judgment (W31)
        self._check_impossible_values(exhibit_dicts, gt, issues, warnings)

        # 11. Diversity
        if existing_case_eqs:
            case_eqs = set(gt.execution_order)
            div_ok, div_issues = self.diversity.check(case_eqs, existing_case_eqs)
            if not div_ok:
                warnings.extend(div_issues)

        # Determine fix agent
        fix_agent = None
        if issues:
            if any("leakage" in i.lower() or "leaked" in i.lower() for i in issues):
                fix_agent = "writer"
            elif any("rubric" in i.lower() for i in issues):
                fix_agent = "examiner"
            elif any("exhibit" in i.lower() or "document" in i.lower() for i in issues):
                fix_agent = "documentarian"

        verdict = "pass" if not issues else "fail"

        return AuditorVerdict(
            verdict=verdict,
            issues=tuple(issues),
            warnings=tuple(warnings),
            fix_agent=fix_agent,
        )

    @staticmethod
    def _check_impossible_values(
        exhibit_dicts: list[dict],
        gt,
        issues: list[str],
        warnings: list[str],
    ) -> None:
        """Use LLM to flag financially impossible values in exhibits and GT inputs.

        Only flags truly impossible values (negative equity, negative prices, etc.).
        Unusual-but-possible values (high gross margins, extreme ratios) are fine —
        creative freedom must be preserved to avoid model bias.
        """
        # Collect all named values from exhibits and GT inputs
        value_lines: list[str] = []
        for ex in exhibit_dicts:
            for label, val in ex.get("embedded_values", {}).items():
                value_lines.append(f"  {label} = {val}  (exhibit: {ex.get('exhibit_id', '?')})")
            for label, val in ex.get("noise_values", {}).items():
                value_lines.append(f"  {label} = {val}  (noise in: {ex.get('exhibit_id', '?')})")
        for step in gt.steps:
            if step.status != "ok":
                continue
            for k, v in step.inputs_used.items():
                if isinstance(v, (int, float)):
                    value_lines.append(f"  {k} = {v}  (GT input for: {step.equation_id})")

        if not value_lines:
            return

        check_prompt = (
            "Review these financial values for IMPOSSIBLE values only.\n\n"
            "Values:\n" + "\n".join(value_lines[:80]) + "\n\n"
            "Rules:\n"
            "- Flag ONLY truly impossible values: negative equity, negative prices, "
            "negative notional amounts, probabilities outside [0,1], rates that violate "
            "mathematical constraints, or other values that cannot exist in any financial scenario.\n"
            "- Do NOT flag unusual but possible values (high margins, extreme ratios, "
            "large spreads, etc.). Creative freedom in scenario design must be preserved.\n"
            "- Do NOT flag noise/distractor values that are merely wrong — they are intentional.\n\n"
            "Return ONLY a JSON list of objects: [{\"label\": \"...\", \"value\": ..., \"reason\": \"...\"}]\n"
            "Return [] if no impossible values found."
        )

        try:
            result = call_single_model(
                MODELS["claude"],
                "You are a financial data plausibility checker. Flag only impossible values.",
                check_prompt,
                max_tokens=500,
            )
            import json, re
            text = result.get("text", "").strip()
            text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.MULTILINE)
            text = re.sub(r"```\s*$", "", text, flags=re.MULTILINE)
            findings = json.loads(text.strip())
            if isinstance(findings, list):
                for f in findings:
                    issues.append(
                        f"Impossible value: {f.get('label', '?')} = {f.get('value', '?')} — "
                        f"{f.get('reason', 'no reason')}"
                    )
        except Exception:
            pass
