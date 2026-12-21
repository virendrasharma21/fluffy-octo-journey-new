"""Orchestrator: state machine dispatch, gate enforcement, retry logic.

Pure deterministic control plane — no LLM calls. Coordinates the 6 worker
agents through a strict gate sequence with retry and rejection handling.
"""

from __future__ import annotations

import hashlib
import math
import time
from typing import Any

from tracer_kb.rlvr_physics.types import (
    CanonicalTruthBundle,
    GroundTruth,
    SliceBundle,
    TestCase,
)

from .contracts import (
    ArchitectOutput,
    AuditorVerdict,
    CaseFactoryResult,
    DocumentarianOutput,
    ExaminerOutput,
    ExecutorOutput,
    GateResult,
    WriterOutput,
)

__all__ = ["Orchestrator"]

MAX_RETRIES = 3


class Orchestrator:
    """State machine that dispatches work to agents and enforces quality gates."""

    def __init__(
        self,
        graph: Any,
        noise_level: float = 0.8,
        min_steps: int = 8,
        max_depth: int = 6,
    ) -> None:
        self.graph = graph
        self.noise_level = noise_level
        self.min_steps = min_steps
        self.max_depth = max_depth
        self._log: list[str] = []
        self._total_cost: float = 0.0
        self._total_calls: int = 0

    def run(
        self,
        seed_eq_id: str,
        seed: int = 42,
        existing_case_eqs: list[set[str]] | None = None,
    ) -> CaseFactoryResult:
        """Execute the full agent pipeline for one case."""
        from .architect import ArchitectAgent
        from .executor_agent import ExecutorAgent
        from .documentarian import DocumentarianAgent
        from .examiner import ExaminerAgent
        from .writer import WriterAgent
        from .auditor import AuditorAgent

        architect = ArchitectAgent()
        executor = ExecutorAgent()
        documentarian = DocumentarianAgent(noise_level=self.noise_level)
        examiner = ExaminerAgent()
        writer = WriterAgent()
        auditor = AuditorAgent()

        self._log_event("start", seed_eq_id=seed_eq_id, seed=seed)

        # ── Stage 1: ARCHITECT ──
        arch_out = self._run_with_retry(
            "architect",
            lambda: architect.run(self.graph, seed_eq_id, seed, self.max_depth, self.min_steps),
            lambda out: self._gate_architect(out),
        )
        if arch_out is None:
            return self._reject("Architect failed after retries")

        # ── Stage 2: EXECUTOR ──
        exec_out = self._run_with_retry(
            "executor",
            lambda: executor.run(arch_out, self.graph),
            lambda out: self._gate_executor(out),
        )
        if exec_out is None:
            return self._reject("Executor failed after retries")

        # ── Stage 3: DOCUMENTARIAN ──
        doc_out = self._run_with_retry(
            "documentarian",
            lambda: documentarian.run(arch_out, exec_out, self.graph),
            lambda out: self._gate_documentarian(out, exec_out),
        )
        if doc_out is None:
            return self._reject("Documentarian failed after retries")

        # ── Stage 4: EXAMINER ──
        stated_constraints: list[str] = []
        for eq_id in exec_out.ground_truth.execution_order:
            eq = self.graph.node_data(eq_id)
            for ov in eq.get("overlays", []):
                if ov.get("visibility") == "stated" and ov.get("constraint_text"):
                    stated_constraints.append(ov["constraint_text"])

        exam_out = self._run_with_retry(
            "examiner",
            lambda: examiner.run(exec_out, doc_out, self.graph, stated_constraints),
            lambda out: self._gate_examiner(out, doc_out),
        )
        if exam_out is None:
            return self._reject("Examiner failed after retries")

        # ── Stage 5: WRITER ──
        writer_out = self._run_with_retry(
            "writer",
            lambda: writer.run(arch_out, exec_out, doc_out, exam_out, self.graph),
            lambda out: self._gate_writer(out, exec_out, exam_out),
        )
        if writer_out is None:
            return self._reject("Writer failed after retries")

        # ── Stage 6: AUDITOR ──
        audit_verdict = auditor.run(
            arch_out, exec_out, doc_out, exam_out, writer_out,
            self.graph, existing_case_eqs,
        )
        self._log_event("auditor", verdict=audit_verdict.verdict, issues=list(audit_verdict.issues)[:3])

        if audit_verdict.verdict == "fail" and audit_verdict.fix_agent:
            self._log_event("audit_fail_routing", fix_agent=audit_verdict.fix_agent)

        # ── Assemble TestCase ──
        test_case = self._assemble(arch_out, exec_out, doc_out, exam_out, writer_out)

        self._log_event("complete", case_id=test_case.get("case_id", "?"))

        return CaseFactoryResult(
            success=audit_verdict.verdict == "pass",
            test_case=test_case,
            rejection_reason=None if audit_verdict.verdict == "pass" else "; ".join(audit_verdict.issues[:3]),
            audit_log=tuple(self._log),
            total_cost_usd=self._total_cost,
            total_llm_calls=self._total_calls,
        )

    def _run_with_retry(self, stage: str, run_fn: Any, gate_fn: Any) -> Any:
        for attempt in range(MAX_RETRIES + 1):
            try:
                self._log_event(f"{stage}_attempt", attempt=attempt)
                result = run_fn()
                gate = gate_fn(result)
                if gate.passed:
                    self._log_event(f"{stage}_pass")
                    return result
                self._log_event(f"{stage}_gate_fail", issues=list(gate.issues)[:3])
            except Exception as exc:
                self._log_event(f"{stage}_error", error=str(exc)[:100])
        return None

    # ── Gate Functions ──

    def _gate_architect(self, out: ArchitectOutput) -> GateResult:
        issues: list[str] = []
        for eq_id in out.slice_bundle.eq_ids:
            try:
                eq = self.graph.node_data(eq_id)
                code = (eq.get("implementations") or {}).get("python", {}).get("code", "")
                if not code or "def " not in code:
                    issues.append(f"{eq_id}: no executable Python code")
            except KeyError:
                issues.append(f"{eq_id}: not found in graph")
        if len(out.slice_bundle.eq_ids) < self.min_steps:
            issues.append(f"Only {len(out.slice_bundle.eq_ids)} steps (need {self.min_steps})")
        return GateResult(gate_name="architect", passed=len(issues) == 0, issues=tuple(issues))

    def _gate_executor(self, out: ExecutorOutput) -> GateResult:
        issues: list[str] = []
        for step in out.ground_truth.steps:
            if step.status != "ok":
                issues.append(f"{step.equation_id}: status={step.status}")
            elif step.output is not None and (math.isnan(step.output) or math.isinf(step.output)):
                issues.append(f"{step.equation_id}: NaN/Inf output")
        if not out.cross_validation_passed:
            issues.append("Cross-validation failed")
        return GateResult(gate_name="executor", passed=len(issues) == 0, issues=tuple(issues))

    def _gate_documentarian(self, out: DocumentarianOutput, exec_out: ExecutorOutput) -> GateResult:
        issues: list[str] = []
        gt_outputs: set[str] = set()
        for step in exec_out.ground_truth.steps:
            if step.output is not None and not math.isnan(step.output) and abs(step.output) > 0.01:
                gt_outputs.add(f"{step.output:.6f}")
        for ex in out.exhibit_set.exhibits:
            for gt_str in gt_outputs:
                if gt_str in ex.content:
                    issues.append(f"GT output {gt_str} leaked into {ex.exhibit_id}")
        return GateResult(gate_name="documentarian", passed=len(issues) == 0, issues=tuple(issues))

    def _gate_examiner(self, out: ExaminerOutput, doc_out: DocumentarianOutput) -> GateResult:
        issues: list[str] = []
        if len(out.rubric.items) < 5:
            issues.append(f"Only {len(out.rubric.items)} rubric items (need >= 5)")
        for hc in out.hidden_constraints:
            for ex in doc_out.exhibit_set.exhibits:
                if hc[:30].lower() in ex.content.lower():
                    issues.append(f"Hidden constraint leaked into exhibit: '{hc[:40]}...'")
        return GateResult(gate_name="examiner", passed=len(issues) == 0, issues=tuple(issues))

    def _gate_writer(self, out: WriterOutput, exec_out: ExecutorOutput, exam_out: ExaminerOutput) -> GateResult:
        issues: list[str] = []
        if not out.leakage_scan_passed:
            issues.append("Writer's leakage scan failed")
        gt_outputs = set()
        for step in exec_out.ground_truth.steps:
            if step.output is not None and not math.isnan(step.output):
                gt_outputs.add(f"{step.output:.6f}")
        for gt_str in gt_outputs:
            if gt_str in out.rendered_case.prompt:
                issues.append(f"GT value {gt_str} found in prompt")
        return GateResult(gate_name="writer", passed=len(issues) == 0, issues=tuple(issues))

    # ── Assembly ──

    def _assemble(
        self,
        arch: ArchitectOutput,
        exec_out: ExecutorOutput,
        doc: DocumentarianOutput,
        exam: ExaminerOutput,
        writer: WriterOutput,
    ) -> dict:
        gt = exec_out.ground_truth
        ok_eq_ids = tuple(s.equation_id for s in gt.steps if s.status == "ok")

        slc = SliceBundle(
            eq_ids=ok_eq_ids,
            var_ids=arch.slice_bundle.var_ids,
            topology_class=arch.slice_bundle.topology_class,
            d_c_estimate=arch.slice_bundle.d_c_estimate,
            capability_tags=arch.slice_bundle.capability_tags,
            rationale=arch.slice_bundle.rationale,
        )

        canonical = CanonicalTruthBundle(
            ground_truth=gt,
            rubric=exam.rubric,
            value_locations=doc.value_location_map,
            hidden_constraints=exam.hidden_constraints,
        )

        domains: set[str] = set()
        for eq_id in ok_eq_ids:
            try:
                for d in self.graph.node_data(eq_id).get("domain", []):
                    domains.add(d)
            except KeyError:
                pass

        case_id = hashlib.sha256(
            f"{arch.world_state.seed}:{':'.join(ok_eq_ids)}".encode()
        ).hexdigest()[:12]

        case = TestCase(
            case_id=case_id,
            world=arch.world_state,
            slice_bundle=slc,
            inputs=exec_out.input_set,
            canonical=canonical,
            observed=writer.rendered_case,
            difficulty=slc.d_c_estimate,
            capability_tags=slc.capability_tags,
            domain=", ".join(sorted(domains)),
        )

        result = case.model_dump(mode="json")
        result["ideal_response"] = writer.ideal_response
        result["intent"] = arch.intent
        result["sanity_warnings"] = list(exec_out.sanity_warnings)
        result["trap_descriptions"] = list(exam.trap_descriptions)
        return result

    # ── Helpers ──

    def _reject(self, reason: str) -> CaseFactoryResult:
        self._log_event("rejected", reason=reason)
        return CaseFactoryResult(
            success=False,
            rejection_reason=reason,
            audit_log=tuple(self._log),
            total_cost_usd=self._total_cost,
            total_llm_calls=self._total_calls,
        )

    def _log_event(self, event: str, **kwargs: Any) -> None:
        ts = time.strftime("%H:%M:%S")
        parts = [f"[{ts}] {event}"]
        for k, v in kwargs.items():
            parts.append(f"{k}={v}")
        self._log.append(" ".join(parts))
