"""9-pass LLM extraction pipeline: system prompt → MazeOverlay.

Each pass is assigned a specific model chosen for its strengths at that task.
The pipeline is designed for sequential execution with partial results
persisted after each pass to support resumability.

Pass assignments:
  1  Instruction extraction             kimi-k2-instruct-0905 (Fireworks)
  2  Environmental constraints + traps  kimi-k2-instruct-0905 (Fireworks)
  3  Implicit constraints + traps       x-ai/grok-4.20 (OpenRouter)
  4  Ranked category assignment         google/gemini-2.5-flash (OpenRouter)
                                        + claude-opus-4-6 arbiter (Anthropic)
  5  Binary rubric questions            anthropic/claude-sonnet-4-5 (OpenRouter)
                                        + claude-opus-4-6 reviewer (Anthropic)
  6  Trap-check questions               google/gemini-2.5-flash (OpenRouter)
  7a Rule-based intra-maze edges        no LLM (network_builder)
  7b LLM-assisted edge detection        google/gemini-2.5-flash (OpenRouter)
  8  Tension detection                  anthropic/claude-sonnet-4-5 (OpenRouter)
  9  Cross-layer linking                qwen/qwen3-embedding-8b (OpenRouter)

Environment variables:
  FIREWORKS_API_KEY    — Pass 1, 2
  OPENROUTER_API_KEY   — Pass 3, 4, 5, 6, 7b, 8, 9
  ANTHROPIC_API_KEY    — Pass 4 arbiter, Pass 5 reviewer
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import time
from typing import Any
from uuid import uuid4

import httpx

from tracer_kb.graph.enums import (
    BoundarySeverity,
    ComponentVisibility,
    DataFormat,
    DependencyType,
    EvalTier,
    FeedbackKind,
    GateType,
    ImplicitBasis,
    InstructionModality,
    InstructionScope,
    MetaCogType,
    OutputFormat,
    ProtocolType,
    RubricCategory,
    TemporalType,
    TrapType,
)
from tracer_kb.graph.nodes_agentic import (
    BinaryJudgingCriteria,
    CategoryAssignment,
    ExplicitEvidence,
    ImplicitEvidence,
    RubricComponent,
)
from tracer_kb.maze.models import (
    CoordinationProtocol,
    DataConstraint,
    MazeDependsOnEdge,
    MazeGatesEdge,
    MazeInformsEdge,
    MazeOverlay,
    MazeReinforcesEdge,
    MazeScopesEdge,
    MazeTensionEdge,
    MetaCognitiveRequirement,
    OutputSchema,
    TemporalConstraint,
    TestsKnowledgeEdge,
    MapsToVariableEdge,
    EnforcesRuleEdge,
)
from tracer_kb.maze.network_builder import (
    build_all_rule_based_edges,
    enforce_gate_implies_depends_on,
    find_and_break_weakest_cycle,
    validate_dag,
)
from tracer_kb.maze.prompts import (
    pass1_instruction_extraction,
    pass2_env_constraint_extraction,
    pass3_implicit_constraint_surfacing,
    pass4_category_classification,
    pass5_binary_rubric_question,
    pass6_trap_check_question,
    pass7b_edge_pair_detection,
    pass8_tension_detection,
    pass9_cross_layer_linking,
)
from tracer_kb.maze.tension_detector import (
    candidate_pairs,
    detect_rule_based_tensions,
    parse_llm_tension_response,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# §1 — HTTP client primitives
# ---------------------------------------------------------------------------


def _fireworks_chat(
    prompt: str,
    model: str = "accounts/fireworks/models/kimi-k2-instruct-0905",
    temperature: float = 0.1,
    max_tokens: int = 4096,
) -> dict[str, Any]:
    """POST to Fireworks API (native json_object mode)."""
    api_key = os.environ["FIREWORKS_API_KEY"]
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"},
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    resp = httpx.post(
        "https://api.fireworks.ai/inference/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json=payload,
        timeout=120.0,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def _openrouter_chat(
    prompt: str,
    model: str,
    temperature: float = 0.1,
    max_tokens: int = 4096,
) -> str:
    """POST to OpenRouter API (fence-strip JSON extraction)."""
    api_key = os.environ["OPENROUTER_API_KEY"]
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    resp = httpx.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json=payload,
        timeout=120.0,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def _anthropic_chat(
    prompt: str,
    model: str = "claude-opus-4-6",
    temperature: float = 0.1,
    max_tokens: int = 4096,
) -> str:
    """POST to Anthropic API."""
    api_key = os.environ["ANTHROPIC_API_KEY"]
    payload = {
        "model": model,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "messages": [{"role": "user", "content": prompt}],
    }
    resp = httpx.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=180.0,
    )
    resp.raise_for_status()
    return resp.json()["content"][0]["text"]


def _parse_json(raw: str) -> Any:
    """Extract JSON from raw LLM output, stripping markdown fences if present."""
    raw = raw.strip()
    # Strip ```json ... ``` or ``` ... ``` fences
    fence_match = re.search(r"```(?:json)?\s*\n?([\s\S]+?)\n?```", raw)
    if fence_match:
        raw = fence_match.group(1)
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        logger.error("JSON parse failed: %s\nRaw: %.200s", exc, raw)
        raise


def _llm_json(
    prompt: str,
    model: str,
    provider: str,  # "fireworks" | "openrouter" | "anthropic"
    temperature: float = 0.1,
    max_tokens: int = 4096,
) -> Any:
    """Dispatch to the right provider and parse JSON response."""
    if provider == "fireworks":
        raw = _fireworks_chat(prompt, model, temperature, max_tokens)
    elif provider == "anthropic":
        raw = _anthropic_chat(prompt, model, temperature, max_tokens)
    else:
        raw = _openrouter_chat(prompt, model, temperature, max_tokens)

    if isinstance(raw, (dict, list)):
        # Fireworks native json_object returns parsed dict directly
        return raw
    return _parse_json(str(raw))


# ---------------------------------------------------------------------------
# §2 — Model registry
# ---------------------------------------------------------------------------

KIMI_K2 = ("accounts/fireworks/models/kimi-k2-instruct-0905", "fireworks")
GEMINI_FLASH = ("google/gemini-2.5-flash", "openrouter")
GROK = ("x-ai/grok-4.20", "openrouter")
CLAUDE_SONNET = ("anthropic/claude-sonnet-4-5", "openrouter")
CLAUDE_OPUS = ("claude-opus-4-6", "anthropic")


# ---------------------------------------------------------------------------
# §3 — Node hydration helpers
# ---------------------------------------------------------------------------


def _judging_criteria(d: dict[str, Any]) -> BinaryJudgingCriteria:
    return BinaryJudgingCriteria(
        fail_condition=d.get("fail_condition", "Fail if criterion not met"),
        observable_evidence=d.get("observable_evidence", "Check agent output"),
        edge_case_handling=d.get("edge_case_handling"),
        na_condition=d.get("na_condition"),
        judging_instructions=d.get("judging_instructions", "Apply the fail condition."),
    )


def _trap_kwargs(d: dict[str, Any]) -> dict[str, Any]:
    kwargs: dict[str, Any] = {}
    if tt := d.get("trap_type"):
        try:
            kwargs["trap_type"] = TrapType(tt)
        except ValueError:
            pass
    if ts := d.get("trap_severity"):
        try:
            kwargs["trap_severity"] = BoundarySeverity(ts)
        except ValueError:
            pass
    if ch := d.get("correct_handling"):
        kwargs["correct_handling"] = ch
    if tr := d.get("trap_target_ref"):
        kwargs["trap_target_ref"] = tr
    return kwargs


def _base_node_kwargs(d: dict[str, Any]) -> dict[str, Any]:
    """Extract NodeBase fields common to all node kinds."""
    from tracer_kb.graph.common import TestVector
    from tracer_kb.graph.enums import ComparisonRule

    return {
        "name": d.get("name", "unnamed"),
        "description": d.get("description", ""),
        "test_vectors": (
            TestVector(
                description="pipeline-generated node",
                inputs={},
                expected_outputs={},
                comparison_rule=ComparisonRule.YES_NO,
            ),
        ),
    }


def _build_rubric_component(d: dict[str, Any]) -> RubricComponent:
    """Build a RubricComponent from a Pass 1 or Pass 3 LLM response dict."""
    visibility = ComponentVisibility(d.get("visibility", "explicit"))
    explicit_ev = None
    implicit_ev = None

    if visibility == ComponentVisibility.EXPLICIT:
        explicit_ev = ExplicitEvidence(
            verbatim_quotation=d.get("verbatim_quotation", ""),
            source_location=d.get("source_location", "system prompt"),
        )
    else:
        implicit_ev = ImplicitEvidence(
            basis=ImplicitBasis(d.get("basis", "domain_knowledge")),
            reasoning=d.get("reasoning", ""),
            domain_knowledge_required=tuple(d.get("domain_knowledge_required", [])),
            violation_likelihood=d.get("violation_likelihood", "medium"),
        )

    modality = None
    instruction_scope = None
    try:
        if m := d.get("modality"):
            modality = InstructionModality(m)
        if s := d.get("instruction_scope"):
            instruction_scope = InstructionScope(s)
    except ValueError:
        pass

    return RubricComponent(
        **_base_node_kwargs(d),
        component_number=d.get("component_number", "C?"),
        parent_categories=frozenset({RubricCategory.CONTENT_QUALITY}),
        eval_tier=EvalTier.CORE_CAPABILITY,
        sub_category=d.get("sub_category", "General"),
        evaluation_question=d.get("evaluation_question", ""),
        visibility=visibility,
        explicit_evidence=explicit_ev,
        implicit_evidence=implicit_ev,
        judging_criteria=_judging_criteria(d),
        modality=modality,
        instruction_scope=instruction_scope,
        priority=int(d.get("priority", 0)),
        negation=bool(d.get("negation", False)),
        **_trap_kwargs(d),
    )


def _build_data_constraint(d: dict[str, Any]) -> DataConstraint:
    return DataConstraint(
        **_base_node_kwargs(d),
        schema_spec=d.get("schema_spec", {}),
        data_format=DataFormat(d.get("data_format", "json")),
        known_issues=tuple(d.get("known_issues", [])),
        column_count=d.get("column_count"),
        row_count_hint=d.get("row_count_hint"),
        temporal_resolution=d.get("temporal_resolution"),
        **_trap_kwargs(d),
    )


def _build_temporal_constraint(d: dict[str, Any]) -> TemporalConstraint:
    return TemporalConstraint(
        **_base_node_kwargs(d),
        constraint_type=TemporalType(d.get("constraint_type", "deadline")),
        anchor_ref=d.get("anchor_ref"),
        duration_seconds=d.get("duration_seconds"),
        hard=bool(d.get("hard", True)),
        **_trap_kwargs(d),
    )


def _build_output_schema(d: dict[str, Any]) -> OutputSchema:
    return OutputSchema(
        **_base_node_kwargs(d),
        format_type=OutputFormat(d.get("format_type", "json_schema")),
        schema_spec=d.get("schema_spec", {}),
        required_fields=tuple(d.get("required_fields", [])),
        forbidden_fields=tuple(d.get("forbidden_fields", [])),
        max_length=d.get("max_length"),
        **_trap_kwargs(d),
    )


def _build_coordination_protocol(d: dict[str, Any]) -> CoordinationProtocol:
    return CoordinationProtocol(
        **_base_node_kwargs(d),
        protocol_type=ProtocolType(d.get("protocol_type", "handoff")),
        participants=tuple(d.get("participants", [])),
        visibility_rules=d.get("visibility_rules", {}),
        failure_mode=d.get("failure_mode", "unspecified"),
        timeout_seconds=d.get("timeout_seconds"),
        quorum=d.get("quorum"),
        **_trap_kwargs(d),
    )


def _build_meta_cog(d: dict[str, Any]) -> MetaCognitiveRequirement:
    return MetaCognitiveRequirement(
        **_base_node_kwargs(d),
        requirement_type=MetaCogType(d.get("requirement_type", "uncertainty_quantification")),
        threshold=d.get("threshold"),
        trigger_condition=d.get("trigger_condition"),
        **_trap_kwargs(d),
    )


_ENV_NODE_BUILDERS = {
    "DataConstraint": _build_data_constraint,
    "TemporalConstraint": _build_temporal_constraint,
    "OutputSchema": _build_output_schema,
    "CoordinationProtocol": _build_coordination_protocol,
    "MetaCognitiveRequirement": _build_meta_cog,
}


# ---------------------------------------------------------------------------
# §4 — CategoryAssignment hydration
# ---------------------------------------------------------------------------


def _build_category_assignment(d: dict[str, Any]) -> CategoryAssignment | None:
    """Build a CategoryAssignment from a Pass 4 LLM response dict."""
    try:
        cat = RubricCategory(d.get("category", "content_quality_domain_knowledge"))
    except ValueError:
        return None

    visibility = ComponentVisibility(d.get("visibility", "implicit"))
    explicit_ev = None
    implicit_ev = None

    if visibility == ComponentVisibility.EXPLICIT and (eq := d.get("explicit_evidence")):
        explicit_ev = ExplicitEvidence(
            verbatim_quotation=eq.get("verbatim_quotation", ""),
            source_location=eq.get("source_location", "system prompt"),
        )
    elif visibility == ComponentVisibility.IMPLICIT:
        implicit_ev = ImplicitEvidence(
            basis=ImplicitBasis(d.get("implicit_evidence", {}).get("basis", "domain_knowledge")),
            reasoning=d.get("implicit_evidence", {}).get("reasoning", ""),
            domain_knowledge_required=tuple(
                d.get("implicit_evidence", {}).get("domain_knowledge_required", [])
            ),
            violation_likelihood=d.get("implicit_evidence", {}).get("violation_likelihood", "medium"),
        )

    check = BinaryJudgingCriteria(
        fail_condition=d.get("check_fail_condition", f"Fail if node does not belong in {cat.value}"),
        observable_evidence=d.get("check_observable_evidence", "Review the node description against the category definition"),
        edge_case_handling=None,
        na_condition=None,
        judging_instructions=d.get("check_judging_instructions", "1. Read category definition. 2. Check if node matches. 3. Verdict."),
    )

    try:
        return CategoryAssignment(
            rank=int(d.get("rank", 1)),
            category=cat,
            visibility=visibility,
            explicit_evidence=explicit_ev,
            implicit_evidence=implicit_ev,
            check=check,
        )
    except (ValueError, Exception) as exc:
        logger.warning("CategoryAssignment construction failed: %s", exc)
        return None


# ---------------------------------------------------------------------------
# §5 — Main extractor class
# ---------------------------------------------------------------------------


class MazeExtractor:
    """Orchestrates the 9-pass extraction pipeline.

    Usage::

        extractor = MazeExtractor(system_prompt="You are a financial advisor ...")
        overlay = extractor.run()

    Each pass result is cached in ``self.state`` so the pipeline can be
    resumed if interrupted.

    ``scenario_id`` ties the overlay to a parent scenario.  If not provided,
    a random UUID is generated.

    ``kb_nodes`` is an optional list of dicts representing KB nodes for
    Pass 9 cross-layer linking.  Each dict must have keys: id, name, kind,
    description, embedding (list[float]).
    """

    def __init__(
        self,
        system_prompt: str,
        scenario_id: str | None = None,
        kb_nodes: list[dict[str, Any]] | None = None,
        embedding_similarity_threshold: float = 0.75,
    ) -> None:
        self.system_prompt = system_prompt
        self.scenario_id = scenario_id or str(uuid4())
        self.kb_nodes = kb_nodes or []
        self.embedding_similarity_threshold = embedding_similarity_threshold
        self.prompt_hash = hashlib.sha256(system_prompt.encode()).hexdigest()
        self.state: dict[str, Any] = {}

    # ── Pass 1 ──────────────────────────────────────────────────────────────

    def run_pass1(self) -> list[RubricComponent]:
        """Extract explicit RubricComponent nodes from imperative instructions."""
        if "pass1" in self.state:
            return self.state["pass1"]

        logger.info("Pass 1: instruction extraction (kimi-k2)")
        prompt = pass1_instruction_extraction(self.system_prompt)
        model, provider = KIMI_K2
        raw = _llm_json(prompt, model, provider, max_tokens=8192)

        # LLM may return a list directly or {"rubric_components": [...]}
        items: list[dict] = raw if isinstance(raw, list) else raw.get("rubric_components", raw.get("components", []))

        nodes: list[RubricComponent] = []
        for d in items:
            try:
                nodes.append(_build_rubric_component(d))
            except Exception as exc:
                logger.warning("Pass 1: skipping malformed component %r: %s", d.get("name"), exc)

        self.state["pass1"] = nodes
        logger.info("Pass 1 complete: %d RubricComponent nodes", len(nodes))
        return nodes

    # ── Pass 2 ──────────────────────────────────────────────────────────────

    def run_pass2(self) -> list[Any]:
        """Extract environmental constraint nodes + trap annotation."""
        if "pass2" in self.state:
            return self.state["pass2"]

        logger.info("Pass 2: environmental constraint extraction (kimi-k2)")
        prompt = pass2_env_constraint_extraction(self.system_prompt)
        model, provider = KIMI_K2
        raw = _llm_json(prompt, model, provider, max_tokens=8192)

        items: list[dict] = raw if isinstance(raw, list) else raw.get("constraints", [])
        nodes: list[Any] = []
        for d in items:
            node_type = d.get("node_type", "DataConstraint")
            builder = _ENV_NODE_BUILDERS.get(node_type)
            if builder is None:
                logger.warning("Pass 2: unknown node_type %r, skipping", node_type)
                continue
            try:
                nodes.append(builder(d))
            except Exception as exc:
                logger.warning("Pass 2: skipping %r: %s", d.get("name"), exc)

        self.state["pass2"] = nodes
        logger.info("Pass 2 complete: %d env constraint nodes", len(nodes))
        return nodes

    # ── Pass 3 ──────────────────────────────────────────────────────────────

    def run_pass3(self, explicit_nodes: list[Any]) -> list[RubricComponent]:
        """Surface implicit RubricComponent nodes + trap annotation."""
        if "pass3" in self.state:
            return self.state["pass3"]

        logger.info("Pass 3: implicit constraint surfacing (grok)")
        explicit_dicts = [{"name": n.name, "description": n.description} for n in explicit_nodes]
        prompt = pass3_implicit_constraint_surfacing(self.system_prompt, explicit_dicts)
        model, provider = GROK
        raw = _llm_json(prompt, model, provider, max_tokens=8192)

        items: list[dict] = raw if isinstance(raw, list) else raw.get("implicit_components", [])
        # Renumber component_number to avoid collisions
        offset = len(explicit_nodes) + 1
        nodes: list[RubricComponent] = []
        for i, d in enumerate(items):
            d["component_number"] = f"C{offset + i}"
            try:
                nodes.append(_build_rubric_component(d))
            except Exception as exc:
                logger.warning("Pass 3: skipping %r: %s", d.get("name"), exc)

        self.state["pass3"] = nodes
        logger.info("Pass 3 complete: %d implicit nodes", len(nodes))
        return nodes

    # ── Pass 4 ──────────────────────────────────────────────────────────────

    def run_pass4(self, all_nodes: list[Any]) -> list[Any]:
        """Classify each node into ranked CategoryAssignment objects.

        Low-confidence assignments (single category or ambiguous) are escalated
        to Claude Opus for arbitration.
        """
        if "pass4" in self.state:
            return self.state["pass4"]

        logger.info("Pass 4: category classification (gemini-flash + opus arbiter)")
        classified: list[Any] = []

        for node in all_nodes:
            is_trap = getattr(node, "trap_type", None) is not None
            evidence_text = ""
            if hasattr(node, "explicit_evidence") and node.explicit_evidence:
                evidence_text = node.explicit_evidence.verbatim_quotation
            elif hasattr(node, "implicit_evidence") and node.implicit_evidence:
                evidence_text = node.implicit_evidence.reasoning[:200]

            visibility = getattr(node, "visibility", ComponentVisibility.IMPLICIT)
            prompt = pass4_category_classification(
                node.name,
                node.description,
                type(node).__name__,
                visibility.value if hasattr(visibility, "value") else str(visibility),
                evidence_text,
                is_trap=is_trap,
            )

            try:
                raw = _llm_json(prompt, *GEMINI_FLASH, max_tokens=2048)
                assignments_data = raw.get("category_assignments", [])

                # Escalate to Opus if fewer than 2 assignments (may be under-classified)
                if len(assignments_data) < 2:
                    logger.debug("Pass 4: escalating %r to Opus arbiter", node.name)
                    try:
                        raw_opus = _llm_json(prompt, *CLAUDE_OPUS, max_tokens=2048)
                        assignments_data = raw_opus.get("category_assignments", assignments_data)
                    except Exception as exc:
                        logger.warning("Pass 4: Opus arbiter failed for %r: %s", node.name, exc)

                assignments = [
                    ca for d in assignments_data[:3]
                    if (ca := _build_category_assignment(d)) is not None
                ]

                if assignments:
                    # Re-derive parent_categories on the node via object.__setattr__
                    derived_cats = frozenset(a.category for a in assignments)
                    object.__setattr__(node, "category_assignments", tuple(assignments))
                    object.__setattr__(node, "parent_categories", derived_cats)

            except Exception as exc:
                logger.warning("Pass 4: classification failed for %r: %s", node.name, exc)

            classified.append(node)

        self.state["pass4"] = classified
        logger.info("Pass 4 complete: %d nodes classified", len(classified))
        return classified

    # ── Pass 5 ──────────────────────────────────────────────────────────────

    def run_pass5(self, all_nodes: list[Any]) -> list[Any]:
        """Generate/validate BinaryJudgingCriteria for every evaluable node."""
        if "pass5" in self.state:
            return self.state["pass5"]

        logger.info("Pass 5: binary rubric question generation (sonnet + opus review)")
        enriched: list[Any] = []

        for node in all_nodes:
            existing = None
            if hasattr(node, "judging_criteria"):
                existing = node.judging_criteria.fail_condition if node.judging_criteria else None
            elif hasattr(node, "judging_question") and node.judging_question:
                existing = node.judging_question.fail_condition

            prompt = pass5_binary_rubric_question(
                node.name,
                type(node).__name__,
                node.description,
                existing,
            )

            try:
                raw = _llm_json(prompt, *CLAUDE_SONNET, max_tokens=2048)
                criteria = _judging_criteria(raw)

                # Sonnet review: does it pass the two-judges test?
                # Escalate to Opus if the criterion is ambiguous
                review_prompt = (
                    f"Does this judging criterion pass the two-judges test — would two "
                    f"independent senior evaluators reading only this criterion reach the "
                    f"same Pass/Fail verdict?\n\n"
                    f"CRITERION: {raw}\n\n"
                    f"Reply JSON: {{\"passes_test\": bool, \"improved_criterion\": {{...}} or null}}"
                )
                review_raw = _llm_json(review_prompt, *CLAUDE_OPUS, max_tokens=2048)
                if not review_raw.get("passes_test") and (imp := review_raw.get("improved_criterion")):
                    criteria = _judging_criteria(imp)

                if hasattr(node, "judging_criteria"):
                    object.__setattr__(node, "judging_criteria", criteria)
                else:
                    object.__setattr__(node, "judging_question", criteria)

            except Exception as exc:
                logger.warning("Pass 5: failed for %r: %s", node.name, exc)

            enriched.append(node)

        self.state["pass5"] = enriched
        logger.info("Pass 5 complete: %d nodes with binary criteria", len(enriched))
        return enriched

    # ── Pass 6 ──────────────────────────────────────────────────────────────

    def run_pass6(self, all_nodes: list[Any]) -> list[Any]:
        """Generate trap_check_question for all trap-annotated nodes."""
        if "pass6" in self.state:
            return self.state["pass6"]

        logger.info("Pass 6: trap-check question generation (gemini-flash)")
        enriched: list[Any] = []

        for node in all_nodes:
            if getattr(node, "trap_type", None) is None:
                enriched.append(node)
                continue

            # Get the main criterion's fail_condition as context
            main_fail = ""
            if hasattr(node, "judging_criteria") and node.judging_criteria:
                main_fail = node.judging_criteria.fail_condition
            elif hasattr(node, "judging_question") and node.judging_question:
                main_fail = node.judging_question.fail_condition

            prompt = pass6_trap_check_question(
                node.name,
                type(node).__name__,
                node.trap_type.value,
                node.correct_handling or "handle the trap correctly",
                main_fail,
            )

            try:
                raw = _llm_json(prompt, *GEMINI_FLASH, max_tokens=1024)
                trap_check = _judging_criteria(raw)
                object.__setattr__(node, "trap_check_question", trap_check)
            except Exception as exc:
                logger.warning("Pass 6: failed for trap node %r: %s", node.name, exc)

            enriched.append(node)

        self.state["pass6"] = enriched
        logger.info("Pass 6 complete")
        return enriched

    # ── Pass 7 ──────────────────────────────────────────────────────────────

    def run_pass7(
        self, all_nodes: list[Any]
    ) -> list[MazeDependsOnEdge | MazeGatesEdge | MazeInformsEdge | MazeReinforcesEdge | MazeScopesEdge]:
        """Build intra-maze structural edges (rule-based + LLM-assisted)."""
        if "pass7" in self.state:
            return self.state["pass7"]

        logger.info("Pass 7a: rule-based edge construction")
        edges: list[Any] = list(build_all_rule_based_edges(all_nodes))

        logger.info("Pass 7b: LLM-assisted edge detection (gemini-flash)")
        node_ids = [str(n.id) for n in all_nodes]

        # Limit pair comparisons to avoid O(N²) explosion for large prompts
        from itertools import combinations
        pairs = list(combinations(all_nodes, 2))
        if len(pairs) > 150:
            logger.warning("Pass 7b: %d pairs, limiting to 150", len(pairs))
            pairs = pairs[:150]

        prompt_excerpt = self.system_prompt[:500]

        for node_a, node_b in pairs:
            prompt = pass7b_edge_pair_detection(
                node_a.name, type(node_a).__name__, node_a.description[:200],
                node_b.name, type(node_b).__name__, node_b.description[:200],
                prompt_excerpt,
            )
            try:
                raw = _llm_json(prompt, *GEMINI_FLASH, max_tokens=1024)
                for edge_data in raw.get("edges", []):
                    edge = _build_maze_structural_edge(edge_data, node_a, node_b)
                    if edge is not None:
                        edges.append(edge)
                        # MAZE_REINFORCES is symmetric — add both directions
                        if edge_data.get("direction") == "symmetric":
                            reverse = _build_maze_structural_edge(
                                {**edge_data, "direction": "B_to_A"}, node_a, node_b
                            )
                            if reverse:
                                edges.append(reverse)
            except Exception as exc:
                logger.warning("Pass 7b: pair (%s, %s) failed: %s", node_a.name, node_b.name, exc)

        # Validate DAG and break cycles
        depends_on = [e for e in edges if isinstance(e, MazeDependsOnEdge)]
        gate_edges = [e for e in edges if isinstance(e, MazeGatesEdge)]
        depends_on, removed = find_and_break_weakest_cycle(node_ids, depends_on)
        if removed:
            removed_ids = {id(r) for r in removed}
            edges = [e for e in edges if id(e) not in removed_ids]

        # Enforce MAZE_GATES → MAZE_DEPENDS_ON invariant
        synthesized = enforce_gate_implies_depends_on(gate_edges, depends_on)
        edges.extend(synthesized)

        self.state["pass7"] = edges
        logger.info("Pass 7 complete: %d structural edges", len(edges))
        return edges

    # ── Pass 8 ──────────────────────────────────────────────────────────────

    def run_pass8(
        self,
        all_nodes: list[Any],
        structural_edges: list[Any],
    ) -> list[MazeTensionEdge]:
        """Detect TENSIONS_WITH edges (rule-based + LLM-assisted)."""
        if "pass8" in self.state:
            return self.state["pass8"]

        logger.info("Pass 8: tension detection (claude-sonnet)")

        from tracer_kb.graph.nodes_agentic import RubricComponent as RC
        rubric_nodes = [n for n in all_nodes if isinstance(n, RC)]

        # Phase A: rule-based
        tensions: list[MazeTensionEdge] = detect_rule_based_tensions(rubric_nodes)
        covered_pairs: set[frozenset[str]] = {
            frozenset([e.from_id, e.to_id]) for e in tensions
        }

        # Phase B: LLM-assisted on remaining pairs
        prompt_excerpt = self.system_prompt[:500]
        pairs = candidate_pairs(all_nodes, covered_pairs, max_pairs=100)

        for node_a, node_b in pairs:
            a_mod = getattr(getattr(node_a, "modality", None), "value", None)
            a_scope = getattr(getattr(node_a, "instruction_scope", None), "value", None)
            b_mod = getattr(getattr(node_b, "modality", None), "value", None)
            b_scope = getattr(getattr(node_b, "instruction_scope", None), "value", None)

            prompt = pass8_tension_detection(
                node_a.name, type(node_a).__name__, a_mod, a_scope, node_a.description[:200],
                node_b.name, type(node_b).__name__, b_mod, b_scope, node_b.description[:200],
                prompt_excerpt,
            )
            try:
                raw = _llm_json(prompt, *CLAUDE_SONNET, max_tokens=1024)
                new_tensions = parse_llm_tension_response(
                    raw,
                    str(node_a.id),
                    str(node_b.id),
                    node_a.parent_categories,
                    node_b.parent_categories,
                    a_is_trap=getattr(node_a, "trap_type", None) is not None,
                    b_is_trap=getattr(node_b, "trap_type", None) is not None,
                )
                tensions.extend(new_tensions)
            except Exception as exc:
                logger.warning("Pass 8: pair (%s, %s) failed: %s", node_a.name, node_b.name, exc)

        self.state["pass8"] = tensions
        logger.info("Pass 8 complete: %d TENSIONS_WITH edges", len(tensions))
        return tensions

    # ── Pass 9 ──────────────────────────────────────────────────────────────

    def run_pass9(
        self, all_nodes: list[Any]
    ) -> list[TestsKnowledgeEdge | MapsToVariableEdge | EnforcesRuleEdge]:
        """Cross-layer linking via embedding similarity (optional, requires KB)."""
        if "pass9" in self.state:
            return self.state["pass9"]

        if not self.kb_nodes:
            logger.info("Pass 9: no KB nodes provided, skipping cross-layer linking")
            self.state["pass9"] = []
            return []

        logger.info("Pass 9: cross-layer linking (%d KB nodes)", len(self.kb_nodes))
        cross_edges: list[Any] = []

        # Embed maze nodes
        maze_embeddings = _get_embeddings([n.description for n in all_nodes])
        kb_embeddings = _get_embeddings([n["description"] for n in self.kb_nodes])

        for i, maze_node in enumerate(all_nodes):
            maze_emb = maze_embeddings[i]
            if maze_emb is None:
                continue

            for j, kb_node in enumerate(self.kb_nodes):
                kb_emb = kb_embeddings[j]
                if kb_emb is None:
                    continue

                sim = _cosine_similarity(maze_emb, kb_emb)
                if sim < self.embedding_similarity_threshold:
                    continue

                edge = _infer_cross_layer_edge(maze_node, kb_node, str(sim))
                if edge:
                    cross_edges.append(edge)

        self.state["pass9"] = cross_edges
        logger.info("Pass 9 complete: %d cross-layer edges", len(cross_edges))
        return cross_edges

    # ── Orchestrator ────────────────────────────────────────────────────────

    def run(self) -> MazeOverlay:
        """Execute all 9 passes and return the assembled MazeOverlay."""
        logger.info("MazeExtractor: starting 9-pass extraction for scenario %s", self.scenario_id)

        p1_nodes = self.run_pass1()
        p2_nodes = self.run_pass2()

        explicit_all = p1_nodes + p2_nodes
        p3_nodes = self.run_pass3(explicit_all)

        all_nodes: list[Any] = p1_nodes + p2_nodes + p3_nodes
        all_nodes = self.run_pass4(all_nodes)
        all_nodes = self.run_pass5(all_nodes)
        all_nodes = self.run_pass6(all_nodes)

        structural_edges = self.run_pass7(all_nodes)
        tension_edges = self.run_pass8(all_nodes, structural_edges)
        cross_edges = self.run_pass9(all_nodes)

        # Partition all_nodes into maze node types (excluding RubricComponent which
        # lives in the KB layer alongside the overlay)
        from tracer_kb.graph.nodes_agentic import RubricComponent as RC
        env_nodes = tuple(n for n in all_nodes if not isinstance(n, RC))
        # RubricComponents from the maze ARE maze nodes — include all
        maze_node_tuple = tuple(all_nodes)

        all_intra = tuple(structural_edges) + tuple(tension_edges)
        all_cross = tuple(cross_edges)

        overlay = MazeOverlay(
            scenario_id=self.scenario_id,
            source_prompt_hash=self.prompt_hash,
            nodes=maze_node_tuple,
            intra_edges=all_intra,
            cross_layer_edges=all_cross,
        )

        logger.info(
            "MazeExtractor: complete — %d nodes, %d intra-edges, %d cross-edges",
            len(overlay.nodes), len(overlay.intra_edges), len(overlay.cross_layer_edges),
        )
        return overlay


# ---------------------------------------------------------------------------
# §6 — Maze structural edge builder
# ---------------------------------------------------------------------------


def _build_maze_structural_edge(
    edge_data: dict[str, Any],
    node_a: Any,
    node_b: Any,
) -> MazeDependsOnEdge | MazeScopesEdge | MazeReinforcesEdge | MazeGatesEdge | MazeInformsEdge | None:
    """Build a typed maze structural edge from LLM Pass 7b output."""
    direction = edge_data.get("direction", "A_to_B")
    from_node = node_a if direction in ("A_to_B", "symmetric") else node_b
    to_node = node_b if direction in ("A_to_B", "symmetric") else node_a

    edge_type = edge_data.get("edge_type", "")

    try:
        if edge_type == "MAZE_DEPENDS_ON":
            return MazeDependsOnEdge(
                from_id=str(from_node.id),
                to_id=str(to_node.id),
                dependency_type=DependencyType(edge_data.get("dependency_type", "logical_prerequisite")),
                hard=bool(edge_data.get("hard", True)),
            )
        elif edge_type == "MAZE_SCOPES":
            return MazeScopesEdge(
                from_id=str(from_node.id),
                to_id=str(to_node.id),
                scope_dimension=edge_data.get("scope_dimension", "condition"),
                scope_expression=edge_data.get("scope_expression", ""),
            )
        elif edge_type == "MAZE_REINFORCES":
            return MazeReinforcesEdge(
                from_id=str(from_node.id),
                to_id=str(to_node.id),
                compound_mechanism=edge_data.get("compound_mechanism", ""),
                difficulty_multiplier=float(edge_data.get("difficulty_multiplier", 1.5)),
            )
        elif edge_type == "MAZE_INFORMS":
            return MazeInformsEdge(
                from_id=str(from_node.id),
                to_id=str(to_node.id),
                information_kind=edge_data.get("information_kind", "schema"),
            )
    except Exception as exc:
        logger.warning("Edge build failed for %s: %s", edge_type, exc)
    return None


# ---------------------------------------------------------------------------
# §7 — Embedding helpers
# ---------------------------------------------------------------------------


def _get_embeddings(texts: list[str]) -> list[list[float] | None]:
    """Embed texts using qwen/qwen3-embedding-8b via OpenRouter."""
    if not texts:
        return []
    try:
        api_key = os.environ.get("OPENROUTER_API_KEY", "")
        if not api_key:
            return [None] * len(texts)

        resp = httpx.post(
            "https://openrouter.ai/api/v1/embeddings",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": "qwen/qwen3-embedding-8b", "input": texts},
            timeout=60.0,
        )
        resp.raise_for_status()
        data = resp.json().get("data", [])
        return [d.get("embedding") for d in data]
    except Exception as exc:
        logger.warning("Embedding failed: %s", exc)
        return [None] * len(texts)


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    """Compute cosine similarity between two embedding vectors."""
    import math
    dot = sum(x * y for x, y in zip(a, b))
    mag_a = math.sqrt(sum(x * x for x in a))
    mag_b = math.sqrt(sum(y * y for y in b))
    if mag_a < 1e-10 or mag_b < 1e-10:
        return 0.0
    return dot / (mag_a * mag_b)


def _infer_cross_layer_edge(
    maze_node: Any,
    kb_node: dict[str, Any],
    sim_str: str,
) -> TestsKnowledgeEdge | MapsToVariableEdge | EnforcesRuleEdge | None:
    """Infer the correct cross-layer edge type from node kinds."""
    from tracer_kb.graph.nodes_agentic import RubricComponent as RC

    maze_kind = type(maze_node).__name__
    kb_kind = kb_node.get("kind", "")

    if maze_kind == "RubricComponent" and kb_kind in (
        "Equation", "Algorithm", "Model", "StandardRule", "ValidityCondition"
    ):
        return TestsKnowledgeEdge(
            from_id=str(maze_node.id),
            to_id=kb_node["id"],
            knowledge_kind=kb_kind,
        )
    elif maze_kind == "DataConstraint" and kb_kind == "Variable":
        return MapsToVariableEdge(
            from_id=str(maze_node.id),
            to_id=kb_node["id"],
        )
    elif maze_kind == "CoordinationProtocol" and kb_kind == "StandardRule":
        return EnforcesRuleEdge(
            from_id=str(maze_node.id),
            to_id=kb_node["id"],
        )
    return None
