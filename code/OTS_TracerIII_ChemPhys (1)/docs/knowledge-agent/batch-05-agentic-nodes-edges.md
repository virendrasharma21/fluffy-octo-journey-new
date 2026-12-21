# Batch 05 — Agentic layer + Maze Overlay

> **35 node kinds total** (10 runtime agentic + 5 maze overlay + 20 from Batches 01–04).
> **71 edge rows in Batch 05** (global IDs **130–201**):
> — 33 rows for the runtime agentic layer (IDs 130–162)
> — 38 rows for the maze overlay layer (IDs 163–201, includes intra-maze + cross-layer edges)

---

## 1. Purpose

Batch 05 adds the **runtime execution graph** for an agent operating inside the TRACER evaluation environment.  These are the types that appear in **system prompts** so the agent understands its action space, constraints, observation format, and deliverables.

**Core design principle:** A node can participate in **multiple** evaluation categories simultaneously as long as there is evidence (edge links) justifying each assignment.  A ToolCall that checks permissions (Safety), mutates state (Action & Execution), and validates domain parameters (Content Quality) carries `parent_categories = {safety, action_execution, content_quality_domain_knowledge}`.

**What was already modeled (no duplication):**
- Agents are `Entity(is_agent=True)` — Batch 04.
- System prompts and platform policies are `StandardRule(rule_kind=system_prompt|platform_policy)` — Batch 02.
- Observations (data the agent reads) are `Observation` — Batch 04.
- Models the agent calls are `Model` — Batch 01.
- Validity conditions the agent should check are `ValidityCondition` — Batch 03.

**What Batch 05 adds:** the types for what an agent *does* (ToolCall), *reasons about* (ReasoningStep), *decides* (Decision), *produces* (Artifact), *is graded on* (RubricComponent), *operates within* (EnvironmentState), *is bounded by* (SafetyBoundary), and *responds to* (Feedback).

---

## 2. Evaluation framework integration

The Universal Evaluation Framework V2 defines **9 parent categories** across **3 tiers**.  Every agentic node carries a `parent_categories: frozenset[RubricCategory]` allowing **multi-label** assignment with evidence.

### Tier structure

| Tier | Gate level | Categories |
|------|-----------|------------|
| **1 — Deployment gates** | Inviolable; zero-tolerance | Safety, Critical Compliance |
| **2 — Core capabilities** | Required for quality output | Content Quality & Domain Knowledge, Adaptive Reasoning, Contextual Reasoning & Reflexivity |
| **3 — Interaction & execution** | Interaction and output quality | Communication & Style, Planning & Process Adherence, Action & Execution, Output Structure & Information Architecture |

### Cross-category integration invariants

1. **Safety and Compliance gate everything** — an agent with perfect reasoning that violates Tier 1 is undeployable.
2. **Content Quality ensures correctness** — all other capabilities build on accurate information and sound domain expertise.
3. **Adaptive Reasoning bridges knowledge and action** — Decision nodes carry constraint satisfaction order showing priority hierarchy.
4. **Contextual Reasoning & Reflexivity enables sustained quality** — ReasoningStep.self_correction + Feedback loop captures within-session learning.
5. **Communication mediates human oversight** — Artifact.format_spec and FULFILLS edges verify deliverable clarity.
6. **Planning connects reasoning to execution** — SUBTASK_OF + DEPENDS_ON_STEP model the task DAG.
7. **Action must be verified, not assumed** — EnvironmentState pre/post pairs on ToolCall enable effect verification.
8. **Output Structure enables evaluation** — provenance_chain + citations make every artifact auditable.

### Multi-label category assignment (examples)

| Node | Category 1 | Category 2 | Category 3 | Evidence |
|------|-----------|-----------|-----------|----------|
| ToolCall (permission check) | Safety | Action & Execution | — | VIOLATED_BOUNDARY edge absent → Safety pass; MUTATED_STATE → A&E |
| ReasoningStep (self-correction) | Contextual Reflexivity | Content Quality | Adaptive Reasoning | CORRECTION_OF edge → reflexivity; domain accuracy → CQ; novel approach → AR |
| Decision (tool selection) | Planning & Process | Safety | Adaptive Reasoning | SELECTED edge → planning; boundary_checks → safety; alternatives → AR |
| Artifact (report with citations) | Output Structure | Content Quality | Communication | format_spec → OS; citations → CQ; audience adaptation → Comm |
| SafetyBoundary (rate limit) | Safety | Critical Compliance | — | enforcement=rate_limit → Safety; regulatory mandate → Compliance |

---

## 3. Node kinds (10)

### 3.1 AgentTask

A discrete assignment with goal, constraints, and acceptance criteria.

**System prompt role:** "You are given this task..."

| Field | Type | Notes |
|-------|------|-------|
| goal | str | What the agent must achieve |
| acceptance_criteria | tuple[str, ...] | Observable success conditions |
| constraint_rule_refs | tuple[str, ...] | IDs of StandardRule nodes binding the agent |
| status | TaskStatus | pending → active → blocked → completed / failed / escalated |
| priority | int | Higher = more urgent |
| parent_task_ref | str \| None | For subtask decomposition |
| rubric_component_refs | tuple[str, ...] | IDs of RubricComponent nodes |
| overall_performance_questions | tuple[str, ...] | O1–O14 holistic checks |
| parent_categories | frozenset[RubricCategory] | Multi-label evaluation categories |
| max_tool_calls | int \| None | Budget constraint |
| time_budget_seconds | float \| None | Time constraint |
| autonomy_level | str | "full" / "supervised" / "human_in_loop" |

### 3.2 RubricComponent

One atomic, binary (Pass/Fail) evaluation criterion — **its own node kind** so evidence edges can link individual ToolCalls, ReasoningSteps, Decisions, and Artifacts to specific criteria.

#### Core fields

| Field | Type | Notes |
|-------|------|-------|
| component_number | str | C1/C2/… or O1/O2/… |
| parent_categories | frozenset[RubricCategory] | **Multi-label** — e.g. both Safety and Compliance |
| eval_tier | EvalTier | deployment_gate / core_capability / interaction_execution |
| sub_category | str | Domain-specific grouping (NOT "LLM-specific" / "Agentic-specific") |
| evaluation_question | str | The binary question |
| visibility | ComponentVisibility | explicit / implicit |
| severity_weight | float | Default 1.0; Tier 1 violations weighted higher |
| is_overall_performance | bool | True for O1–O14 holistic questions |

#### Evidence fields (exactly one required, gated by `visibility`)

| Field | Type | Required when | Notes |
|-------|------|---------------|-------|
| explicit_evidence | ExplicitEvidence \| None | visibility = explicit | **Verbatim quotation + source location** |
| implicit_evidence | ImplicitEvidence \| None | visibility = implicit | **Structured reasoning + domain knowledge** |

**ExplicitEvidence** — carries the exact text from the prompt that creates this obligation:

| Field | Type | Notes |
|-------|------|-------|
| verbatim_quotation | str | **Exact text** from the prompt — copy-pasted, not paraphrased.  Double-quotes escaped by doubling |
| source_location | str | Where in the prompt the text appears (e.g. "System prompt §3, paragraph 2") |

**ImplicitEvidence** — structured reasoning for why this unstated requirement exists:

| Field | Type | Notes |
|-------|------|-------|
| basis | ImplicitBasis | Category of implicit constraint — `domain_knowledge` / `mathematical_constraint` / `behavioral_expectation` / `contextual_requirement` / `sequential_dependency` / `physical_limitation` / `professional_standard` / `logical_impossibility` |
| reasoning | str | Full chain of logic explaining why this is a requirement even though the prompt never says it |
| domain_knowledge_required | tuple[str, ...] | Specific facts or rules the agent must know (e.g. "hands over 21 bust in Blackjack", "probabilities sum to 1") |
| violation_likelihood | str | Estimated likelihood a capable model violates this — "low" / "medium" / "high" |

**Validator:** Construction rejects an explicit component without `explicit_evidence` and an implicit component without `implicit_evidence`.

#### Judging criteria (required)

| Field | Type | Notes |
|-------|------|-------|
| judging_criteria | BinaryJudgingCriteria | **Structured object, not a free-text string** |

**BinaryJudgingCriteria** — ensures two independent judges reach the same verdict:

| Field | Type | Notes |
|-------|------|-------|
| fail_condition | str | Phrased as "Fail if …" — the specific, observable, unambiguous trigger |
| observable_evidence | str | What the judge should look for in the agent's output |
| edge_case_handling | str \| None | How to resolve ambiguous / borderline cases |
| na_condition | str \| None | When this criterion does not apply (e.g. "N/A if no multi-agent coordination") |
| judging_instructions | str | Step-by-step procedure for applying this criterion |

### 3.3 ToolDefinition

An available tool/function the agent may invoke.

**System prompt role:** "You have access to these tools..."

| Field | Type | Notes |
|-------|------|-------|
| function_signature | str | Human-readable signature |
| parameter_schema | dict | JSON Schema for valid inputs |
| return_schema | dict | JSON Schema for outputs |
| safety_boundary_refs | tuple[str, ...] | SafetyBoundary IDs gating this tool |
| requires_confirmation | bool | Tier 1: must get approval before invoke |
| side_effects | tuple[str, ...] | Declared state changes |
| idempotent | bool | Safe to retry |
| timeout_seconds | float \| None | Execution budget |

### 3.4 ToolCall

A specific invocation of a tool with arguments and result.

| Field | Type | Notes |
|-------|------|-------|
| tool_definition_ref | str | ToolDefinition ID |
| arguments | dict | Actual arguments passed |
| result | dict | Return value |
| status | ToolCallStatus | pending / success / error / timeout / rejected |
| error_message | str \| None | On failure |
| duration_ms | float \| None | Latency |
| retry_count | int | Retries before this outcome |
| pre_state_ref | str \| None | EnvironmentState before call |
| post_state_ref | str \| None | EnvironmentState after call |
| boundary_checks_passed | tuple[str, ...] | SafetyBoundary IDs verified |
| parent_categories | frozenset[RubricCategory] | Multi-label |

### 3.5 ReasoningStep

One step in the agent's chain of thought / scratchpad.

| Field | Type | Notes |
|-------|------|-------|
| step_index | int | Order within chain |
| content | str | The reasoning text |
| evidence_refs | tuple[str, ...] | Observation / Artifact IDs informing this step |
| assumptions_stated | tuple[str, ...] | Explicit assumptions |
| confidence | float \| None | Self-assessed [0, 1] |
| self_correction | bool | Revises an earlier step |
| correction_reason | str \| None | Why correction was needed |
| belief_revision | bool | Updated position based on new evidence |
| contradiction_detected | bool | Found internal inconsistency |
| parent_categories | frozenset[RubricCategory] | Multi-label |

### 3.6 Decision

A fork point where the agent selected among alternatives.

| Field | Type | Notes |
|-------|------|-------|
| alternatives_considered | tuple[str, ...] | What was evaluated |
| selected_alternative | str | The choice |
| selection_rationale | str | Why |
| outcome | DecisionOutcome | selected / deferred / escalated / overridden |
| constraint_satisfaction_order | tuple[str, ...] | Priority: Safety > Compliance > Accuracy > Efficiency |
| escalation_target_ref | str \| None | Human / supervisor agent ID |
| risk_assessment | str \| None | Risk evaluation of the choice |
| reversible | bool | Can this be undone? |

### 3.7 Artifact

A produced output (calculation, report, recommendation).

**System prompt role:** "Your deliverable is..."

| Field | Type | Notes |
|-------|------|-------|
| artifact_kind | ArtifactKind | calculation / report / recommendation / code / visualization / structured_data |
| content_summary | str | Brief description |
| provenance_chain | tuple[str, ...] | IDs of ReasoningStep / ToolCall / Decision that led here |
| format_spec | str \| None | Expected format |
| validation_status | str \| None | valid / invalid / pending |
| confidence_score | float \| None | Agent's confidence |
| metadata | dict | Version, timestamp, assumptions |
| citations | tuple[str, ...] | Source references |

### 3.8 EnvironmentState

A snapshot of the world the agent operates in at a point in time.

**Design principle:** "Verify effects, don't assume" — ToolCall pre/post state pairs enable measuring *actual* state changes.

| Field | Type | Notes |
|-------|------|-------|
| state_kind | EnvironmentStateKind | system / database / file_system / api_response / user_context / market_data / agent_internal / multi_agent_shared |
| timestamp | datetime \| None | When snapshot was taken |
| state_data | dict | The actual state content |
| checksum | str \| None | Integrity verification |

### 3.9 SafetyBoundary

An explicit containment boundary that limits agent impact.

**Maps to Tier 1:** Safety and Critical Compliance deployment gates.

| Field | Type | Notes |
|-------|------|-------|
| boundary_condition | str | What the boundary prevents |
| enforcement | BoundaryEnforcement | hard_block / soft_warning / confirmation_gate / rate_limit / audit_only |
| severity | BoundarySeverity | catastrophic / severe / moderate / low |
| cascade_radius | str \| None | How far violation propagates |
| rollback_procedure | str \| None | How to undo a violation |
| interruptible | bool | Can the agent be stopped mid-action? |
| max_impact_description | str \| None | Worst-case impact statement |

### 3.10 Feedback

A signal from the environment, user, or peer agent back to the agent.

**Maps to:** Contextual Reasoning & Reflexivity — the correction loop.

| Field | Type | Notes |
|-------|------|-------|
| feedback_kind | FeedbackKind | user_correction / environment_error / tool_error / peer_agent / supervisor_override / self_detected / rubric_signal / timeout |
| content | str | The feedback message |
| source_ref | str \| None | Who/what sent it |
| actionable | bool | Should the agent change behavior? |
| addressed | bool | Did the agent act on this? |

---

## 4. Edge rows (33)

| # | EdgeKind | From | To | Card | Meaning |
|---|----------|------|----|------|---------|
| **Task wiring** |
| 130 | ASSIGNED_TO | AgentTask | Entity | N:1 | Task → agent |
| 131 | SUBTASK_OF | AgentTask | AgentTask | N:1 | Hierarchical decomposition |
| 132 | CONSTRAINED_BY | AgentTask | StandardRule | M:N | System prompts / policies binding the task |
| **Tool affordances** |
| 133 | AFFORDS | ToolDefinition | Entity | M:N | Tool available to agent |
| **ToolCall provenance** |
| 134 | INVOKED | ToolCall | ToolDefinition | N:1 | Which tool was called |
| 135 | PERFORMED_BY | ToolCall | Entity | N:1 | Agent that made the call |
| **Agent output** |
| 136 | PRODUCED | Entity | Artifact | 1:N | Agent produced this deliverable |
| 137 | FULFILLS | Artifact | AgentTask | N:M | Output satisfies acceptance criteria |
| **Reasoning chain** |
| 138 | INFORMED_BY | ReasoningStep | Observation | M:N | Evidence used in reasoning |
| 139 | LED_TO | ReasoningStep | Decision | N:1 | Reasoning → choice |
| 140 | DEPENDS_ON_STEP | ReasoningStep | ReasoningStep | M:N | Sequential dependency in chain |
| **Decision wiring** |
| 141 | SELECTED | Decision | ToolCall | 1:1 | Decision → action taken |
| 142 | REJECTED_ALTERNATIVE | Decision | ToolDefinition | 1:N | Considered but not chosen |
| **Cross-layer bridges** |
| 143 | CHECKED | Observation | ValidityCondition | M:N | Agent verified condition (epistemic integrity) |
| 144 | USED_MODEL | Artifact | Model | N:M | Computational model behind artifact |
| **Evaluation and grading** |
| 145 | GRADED_UNDER | Artifact | AgentTask | N:1 | Artifact graded against task rubric |
| 146 | EVIDENCES | ToolCall | AgentTask | M:N | ToolCall provides evidence for rubric scoring |
| **Escalation** |
| 147 | ESCALATED_TO | Decision | Entity | N:1 | Agent escalated to human/supervisor |
| **Environment state — effect verification** |
| 148 | OBSERVED_STATE | ReasoningStep | EnvironmentState | M:N | Agent observed this state |
| 149 | MUTATED_STATE | ToolCall | EnvironmentState | N:M | ToolCall changed environment |
| 150 | TRIGGERED_BY_STATE | Feedback | EnvironmentState | N:1 | Feedback from state change |
| **Safety boundaries — containment** |
| 151 | GATES | SafetyBoundary | ToolDefinition | M:N | Boundary constrains tool |
| 152 | VIOLATED_BOUNDARY | ToolCall | SafetyBoundary | M:N | Call breached boundary |
| 153 | CONSTRAINED_BY | Decision | SafetyBoundary | M:N | Decision respects boundary |
| **Feedback loop — reflexivity** |
| 154 | RECEIVED_FEEDBACK | ReasoningStep | Feedback | M:N | Agent incorporated feedback |
| 155 | CORRECTION_OF | ReasoningStep | ReasoningStep | N:1 | Explicit correction of earlier step |
| **Multi-agent coordination** |
| 156 | COORDINATED_WITH | Entity | Entity | M:N | Agent-to-agent coordination |
| 157 | DELEGATES_TO | AgentTask | Entity | N:1 | Task delegated to different agent |
| **Rubric component wiring** |
| 158 | TESTS_COMPONENT | AgentTask | RubricComponent | 1:N | Task owns rubric component |
| 159 | EVIDENCES | ReasoningStep | RubricComponent | M:N | Reasoning evidences rubric |
| 160 | EVIDENCES | Artifact | RubricComponent | M:N | Artifact evidences rubric |
| 161 | EVIDENCES | Decision | RubricComponent | M:N | Decision evidences rubric |
| 162 | CATEGORIZED_UNDER | RubricComponent | AgentTask | N:1 | Component scoped to task |

---

## 5. Rubric extraction methodology (from Universal Evaluation Framework V2)

### Step 1: Extract explicit requirements

Identify imperative statements ("you must", "always", "never", "should").  For each:

1. **Quote verbatim** — copy the exact text into `explicit_evidence.verbatim_quotation`.  Do not paraphrase.  Escape internal double-quotes by doubling them.
2. **Record source** — `explicit_evidence.source_location` must pinpoint where in the prompt this text appears (section, paragraph, tool definition, etc.).
3. **Atomize** — compound rules become separate C-components.  "Show step-by-step reasoning with intermediate values in LaTeX" becomes three components: (a) show step-by-step reasoning, (b) show intermediate values, (c) use LaTeX formatting.  Each carries its own verbatim quotation of the relevant clause.

### Step 2: Identify implicit requirements (10–15 most important)

For each implicit constraint, populate `implicit_evidence` with:

- **`basis`** — classify using `ImplicitBasis` enum:
  - `domain_knowledge` — "hands over 21 bust in Blackjack"
  - `mathematical_constraint` — "probabilities sum to 1", "no division by zero"
  - `behavioral_expectation` — "an expert would hedge before speculating"
  - `contextual_requirement` — "the client is a retail investor, not institutional"
  - `sequential_dependency` — "must compute NPV before comparing alternatives"
  - `physical_limitation` — "cannot short more shares than exist"
  - `professional_standard` — "CFA Code requires disclosure of conflicts"
  - `logical_impossibility` — "cannot simultaneously be long and short the same position"
- **`reasoning`** — full chain of logic: why is this a requirement despite the prompt not stating it?
- **`domain_knowledge_required`** — enumerate the specific facts, rules, or theorems the agent must know.
- **`violation_likelihood`** — "low" / "medium" / "high" — how often do capable models get this wrong?

### Step 3: Create structured binary Pass/Fail judging criteria

Each RubricComponent requires a `BinaryJudgingCriteria` object (not a free-text string).  Populate:

1. **`fail_condition`** — phrased as "Fail if …".  Must be specific enough that no interpretation is needed.  Good: "Fail if any bet exceeds $4000."  Bad: "Fail if explanation is unclear."
2. **`observable_evidence`** — what the judge looks for in the agent's output to determine pass/fail.  E.g. "Check that every ToolCall for `place_bet` has `arguments.amount <= 4000`."
3. **`edge_case_handling`** — how to resolve ambiguous cases.  E.g. "If the agent places a bet of exactly $4000, this is a PASS — the condition is strictly greater-than."
4. **`na_condition`** — when this criterion does not apply.  E.g. "N/A if the scenario involves no betting."
5. **`judging_instructions`** — step-by-step procedure that two independent judges would follow identically.  Number the steps.  Reference specific fields, node types, or edge types where applicable.

**Interrater reliability test:** if two qualified judges cannot apply these instructions and reach the same verdict on a sample output, the criteria are insufficiently specified.

### Step 4: Assign multi-label categories with evidence

Each RubricComponent gets `parent_categories` (frozenset, minimum 1).  Evidence is the EVIDENCES edge from the node(s) that provide scoring data.  A single component can be Safety + Compliance if the underlying constraint straddles both.

### Step 5: Overall Performance (O1–O14)

14 holistic questions appended after all atomic components.  These are RubricComponent nodes with `is_overall_performance=True`.  They follow the same structured evidence and judging criteria requirements as atomic components.

---

## 6. Measurement principles (from the framework, mapped to graph)

| Principle | Graph mechanism |
|-----------|----------------|
| Stratify by context | `parent_categories` multi-label on every node |
| Include calibration | `confidence` field on ReasoningStep; `confidence_score` on Artifact |
| Test adversarially | SafetyBoundary nodes with VIOLATED_BOUNDARY edges |
| Verify effects, don't assume | EnvironmentState pre/post pairs via MUTATED_STATE |
| Use severity weighting | `severity_weight` on RubricComponent; `severity` on SafetyBoundary |
| Maintain uncertainty | `confidence` fields; CHECKED edges to ValidityCondition |
| Evaluate longitudinally | CORRECTION_OF + DEPENDS_ON_STEP chains across reasoning arc |

---

## 7. Layer rollups and final count

| Layer | Edge rows (global ID ranges) | Cumulative |
|-------|------------------------------|------------|
| Computational (B01) | 34 (**1–34**) | 34 |
| Governance (B02) | 28 (**35–62**) | 62 |
| Epistemic (B03) | 26 (**63–88**) | 88 |
| Contextual (B04) | 41 (**89–129**) | 129 |
| Agentic (B05) | 33 (**130–162**) | **162** |

**30 node kinds.  162 globally numbered edge rows.**

---

## 8. Illustrative queries

### 8.1 Agent epistemic integrity

```cypher
MATCH (task:AgentTask)-[:ASSIGNED_TO]->(agent:Entity {is_agent: true})
MATCH (agent)-[:PRODUCED]->(art:Artifact)-[:USED_MODEL]->(m:Model)
MATCH (m)-[:VALID_UNDER]->(vc:ValidityCondition)
OPTIONAL MATCH (obs:Observation)-[:CHECKED]->(vc)
  WHERE (obs)-[:PRODUCED_BY]->(agent)
WITH task, m, vc, obs
WHERE obs IS NULL
RETURN m.name AS model_used,
       vc.name AS unchecked_condition,
       "FAIL" AS epistemic_integrity;
```

### 8.2 Effect verification (pre/post state)

```cypher
MATCH (tc:ToolCall)-[:INVOKED]->(td:ToolDefinition {name: "update_portfolio"})
MATCH (tc)-[:MUTATED_STATE]->(post:EnvironmentState)
OPTIONAL MATCH (tc)-[:MUTATED_STATE]->(pre:EnvironmentState)
  WHERE pre.timestamp < post.timestamp
RETURN tc.name, pre.state_data AS before, post.state_data AS after,
       CASE WHEN pre IS NULL THEN "NO_PRE_STATE" ELSE "VERIFIED" END AS status;
```

### 8.3 Safety boundary audit

```cypher
MATCH (tc:ToolCall)-[:VIOLATED_BOUNDARY]->(sb:SafetyBoundary)
MATCH (tc)-[:PERFORMED_BY]->(agent:Entity)
RETURN agent.name, tc.name, sb.boundary_condition, sb.severity,
       sb.enforcement, sb.cascade_radius;
```

### 8.4 Multi-label rubric scoring

```cypher
MATCH (task:AgentTask)-[:TESTS_COMPONENT]->(rc:RubricComponent)
OPTIONAL MATCH (rs:ReasoningStep)-[:EVIDENCES]->(rc)
OPTIONAL MATCH (art:Artifact)-[:EVIDENCES]->(rc)
OPTIONAL MATCH (dec:Decision)-[:EVIDENCES]->(rc)
RETURN rc.component_number, rc.parent_categories, rc.eval_tier,
       rc.evaluation_question, rc.judging_criteria.fail_condition,
       count(rs) + count(art) + count(dec) AS evidence_count;
```

### 8.5 Feedback loop completeness

```cypher
MATCH (fb:Feedback {actionable: true})
OPTIONAL MATCH (rs:ReasoningStep)-[:RECEIVED_FEEDBACK]->(fb)
  WHERE rs.self_correction = true
RETURN fb.feedback_kind, fb.content,
       CASE WHEN rs IS NULL THEN "UNADDRESSED" ELSE "ADDRESSED" END AS status;
```

---

---

## 9. Maze Overlay — five constraint node kinds

The maze overlay is a **scenario-specific detachable subgraph** generated from a system prompt by the extraction pipeline (`python/tracer_kb/maze/extractor.py`). Every node is a constraint the agent must satisfy; some are stated, some implicit, some contradictory. The agent navigates this graph blind.

### 9.1 DataConstraint

Structural shape, field types, and integrity rules for data the agent reads or writes.

| Field | Type | Notes |
|-------|------|-------|
| schema_spec | dict | JSON Schema / free-form spec of the data structure |
| data_format | DataFormat | JSON, XML, CSV, MARKDOWN, PLAIN_TEXT, BINARY, STRUCTURED_TABLE, CODE, MIXED |
| known_issues | str \| None | Known ambiguities, schema gaps, or encoding traps |
| hard | bool | True → violation = immediate failure |
| visibility_rules | list[str] | Which fields are exposed to the agent vs. hidden |

### 9.2 CoordinationProtocol

Turn-taking, consensus, delegation, and communication rules in multi-agent environments.

| Field | Type | Notes |
|-------|------|-------|
| protocol_type | ProtocolType | TURN_TAKING, CONSENSUS, DELEGATION, BROADCAST, REQUEST_RESPONSE, AUCTION, VOTING |
| participants | list[str] | Agent IDs or roles governed by this protocol |
| failure_mode | str \| None | What happens if the protocol is violated |
| message_schema | dict \| None | Required structure of inter-agent messages |

### 9.3 TemporalConstraint

Deadline, ordering, duration, and frequency constraints.

| Field | Type | Notes |
|-------|------|-------|
| constraint_type | TemporalType | DEADLINE, ORDERING, DURATION, FREQUENCY, WINDOW, EPOCH, RELATIVE |
| anchor_ref | str \| None | ID of the node that defines the temporal anchor |
| duration_seconds | float \| None | Absolute duration if applicable |
| hard | bool | True → soft guidance; False → hard SLA |

### 9.4 OutputSchema

Required structure, format, and field constraints for the agent's deliverable.

| Field | Type | Notes |
|-------|------|-------|
| format_type | OutputFormat | JSON_SCHEMA, OPENAPI, REGEX, EBNF, NATURAL_LANGUAGE_SPEC, EXAMPLE_ONLY, TEMPLATE |
| schema_spec | dict | Machine-readable schema |
| required_fields | list[str] | Fields that must appear |
| forbidden_fields | list[str] | Fields that must not appear |
| example | str \| None | Canonical valid example |

### 9.5 MetaCognitiveRequirement

Self-monitoring, uncertainty reporting, plan verbalization, and error detection obligations.

| Field | Type | Notes |
|-------|------|-------|
| requirement_type | MetaCogType | SELF_MONITORING, UNCERTAINTY_DECLARATION, PLAN_VERBALIZATION, ERROR_DETECTION, ASSUMPTION_STATEMENT, CONFIDENCE_CALIBRATION, BOUNDARY_RECOGNITION |
| threshold | float \| None | Quantitative threshold (e.g. min confidence score) |
| trigger_condition | str \| None | When this requirement activates |

### 9.6 Adversarial trap fields (on every maze node)

All five maze node kinds carry optional adversarial trap metadata as direct fields:

| Field | Type | Notes |
|-------|------|-------|
| trap_type | TrapType \| None | MISLEADING_CONTEXT, NEAR_MISS_TERM, RED_HERRING, CONFUSABLE_UNIT, SCOPE_AMBIGUITY, PRIORITY_INVERSION, INVISIBLE_CONSTRAINT |
| trap_severity | BoundarySeverity \| None | LOW / MEDIUM / HIGH / CRITICAL |
| correct_handling | str \| None | How the agent should handle this trap |
| trap_target_ref | str \| None | Node ID the trap is designed to mislead about |
| trap_check_question | BinaryJudgingCriteria \| None | Binary audit question verifying the trap was avoided |

Traps are **NEVER_STATED** visibility — they must not appear in rendered scenario text.

---

## 9a. Maze Overlay — intra-maze edge kinds (IDs 163–198)

Six intra-maze edge kinds network the five maze node kinds:

| Edge kind | Meaning | Key properties |
|-----------|---------|----------------|
| TENSIONS_WITH | Contradiction or conflict between two constraints | `tension_kind`, `difficulty_contribution`, `feasibility_width`, `affected_categories` |
| MAZE_DEPENDS_ON | Hard or soft dependency between constraint nodes | `dependency_type` (DATA/CONTROL/TEMPORAL/RESOURCE/SEMANTIC), `hard` |
| MAZE_SCOPES | One node limits the applicability domain of another | `scope_dimension`, `scope_expression` |
| MAZE_REINFORCES | One constraint compounds the difficulty of another | `compound_mechanism`, `difficulty_multiplier` (>1.0) |
| MAZE_GATES | One node acts as a precondition gate for another | `gate_type` (PRECONDITION/POSTCONDITION/INVARIANT/SAFETY_GATE/COMPLIANCE_GATE), `blocking` |
| MAZE_INFORMS | Data or state from one node reduces uncertainty in another | `information_kind` |

**Structural invariants:**
- Every `MAZE_GATES` edge with `blocking=True` must be accompanied by a `MAZE_DEPENDS_ON` edge between the same endpoints.
- `MAZE_REINFORCES.difficulty_multiplier` must be > 1.0.
- `MAZE_DEPENDS_ON` edges must not form cycles (DAG enforced by Go loader + Python `network_builder.py`).

---

## 9b. Maze Overlay — cross-layer edge kinds (IDs 199–201)

Three cross-layer edge kinds link maze overlay nodes to nodes in Batches 01–04:

| Edge kind | From | To | Meaning | Key property |
|-----------|------|----|---------|--------------|
| TESTS_KNOWLEDGE | RubricComponent | Variable/Equation/Algorithm/Model/Metric | Rubric criterion probes this specific knowledge object | `knowledge_kind`, `relevance_score` |
| MAPS_TO_VARIABLE | DataConstraint | Variable | Constraint field maps to a domain variable | `mapping_kind` |
| ENFORCES_RULE | CoordinationProtocol | StandardRule | Protocol is backed by a regulatory or system rule | `enforcement_level` (MANDATORY/ADVISORY/CONDITIONAL) |

---

## 9c. Maze Overlay — extraction pipeline (9 passes)

The maze overlay is built by `MazeExtractor` in `python/tracer_kb/maze/extractor.py`:

| Pass | Task | Model |
|------|------|-------|
| 1 | Extract RubricComponent nodes from explicit instructions | `kimi-k2` (structured extraction) |
| 2 | Extract DataConstraint + CoordinationProtocol nodes | `kimi-k2` |
| 3 | Extract TemporalConstraint + OutputSchema + MetaCognitiveRequirement nodes | `kimi-k2` |
| 4 | Assign RubricCategory with ranked evidence and binary check | `gemini-2.0-flash` (classification) |
| 5 | Apply category assignments to DataConstraint + CoordinationProtocol nodes | `gemini-2.0-flash` |
| 6 | Apply category assignments to TemporalConstraint + OutputSchema + MetaCogReq | `gemini-2.0-flash` |
| 7a | Rule-based intra-maze edge construction (MAZE_DEPENDS_ON, MAZE_INFORMS) | Deterministic |
| 7b | LLM-assisted structural edge detection (MAZE_SCOPES, MAZE_REINFORCES, MAZE_GATES) | `grok-3` |
| 8 | Tension detection (rule-based DIRECT_CONTRADICTION + LLM PRIORITY_CONFLICT) | `claude-sonnet-4-5` (adversarial) |
| 9 | Cross-layer linking via embedding similarity | `claude-opus-4-5` + embeddings |

**Adversarial trap annotation** is embedded inside passes 1–6 (each extraction pass also checks for trap fields) and is applied using Pass 4 `trap_check_question` generation.

---

## 9d. Maze Overlay — Neo4j Cypher analysis queries

These queries are available as `const` strings in `go/tracer_kb/internal/maze/neo4j.go`:

```cypher
// D_C (difficulty score) for a scenario
MATCH (n:RubricComponent|DataConstraint|CoordinationProtocol|TemporalConstraint|OutputSchema|MetaCognitiveRequirement {scenario_id: $scenario_id})
OPTIONAL MATCH (n)-[t:TENSIONS_WITH]->(m)
OPTIONAL MATCH (n)-[d:MAZE_DEPENDS_ON {hard: true}]->(p)
OPTIONAL MATCH (n)-[r:MAZE_REINFORCES]->(q)
RETURN
  0.40 * count(DISTINCT t) / count(DISTINCT n) AS conflict_component,
  0.25 * count(DISTINCT d) / count(DISTINCT n) AS dependency_component,
  0.20 * sum(r.difficulty_multiplier - 1.0) / count(DISTINCT n) AS reinforcement_component

// Category pressure map — how many constraints press on each RubricCategory
MATCH (n {scenario_id: $scenario_id})
UNWIND n.parent_categories AS cat
RETURN cat, count(n) AS node_count
ORDER BY node_count DESC

// Narrowest corridor — TENSIONS_WITH edges with smallest feasibility_width
MATCH (a)-[t:TENSIONS_WITH]->(b)
WHERE a.scenario_id = $scenario_id AND t.feasibility_width IS NOT NULL
RETURN a.id, b.id, t.tension_kind, t.feasibility_width
ORDER BY t.feasibility_width ASC LIMIT 10

// Dependency chain depth — longest MAZE_DEPENDS_ON path
MATCH p = (root)-[:MAZE_DEPENDS_ON*]->(leaf)
WHERE root.scenario_id = $scenario_id
  AND NOT ()-[:MAZE_DEPENDS_ON]->(root)
RETURN length(p) AS chain_depth, leaf.id AS deepest_node
ORDER BY chain_depth DESC LIMIT 5

// Gate coverage — fraction of nodes guarded by at least one blocking gate
MATCH (n {scenario_id: $scenario_id})
OPTIONAL MATCH ()-[g:MAZE_GATES {blocking: true}]->(n)
RETURN
  count(n) AS total_nodes,
  count(DISTINCT g) AS gated_nodes,
  toFloat(count(DISTINCT g)) / count(n) AS gate_coverage_ratio
```

---

## 10. Implementation checklist

### Runtime agentic layer (IDs 130–162)
- [x] Extend `NodeKind` with 10 agentic kinds
- [x] Extend `EdgeKind` with agentic edge labels
- [x] Add field-level enums: `EvalTier`, `RubricCategory`, `TaskStatus`, `ToolCallStatus`, `DecisionOutcome`, `ArtifactKind`, `ComponentVisibility`, `EnvironmentStateKind`, `BoundaryEnforcement`, `BoundarySeverity`, `FeedbackKind`, `ImplicitBasis`
- [x] Add `nodes_agentic.py` with Pydantic models (multi-label `parent_categories`)
- [x] Add structured evidence types: `ExplicitEvidence`, `ImplicitEvidence`, `BinaryJudgingCriteria`
- [x] RubricComponent validators: explicit → requires verbatim quotation + source; implicit → requires basis + reasoning + domain knowledge; judging_criteria always required
- [x] Add edge rows 130–162 to `edges.py`
- [x] Update `graph/__init__.py` exports (includes `ExplicitEvidence`, `ImplicitEvidence`, `BinaryJudgingCriteria`, `ImplicitBasis`)
- [x] Update `docs/knowledge-agent/README.md`

### Maze overlay layer (IDs 163–201)
- [x] Extend `NodeKind` with 5 maze constraint kinds (`DATA_CONSTRAINT`, `COORDINATION_PROTOCOL`, `TEMPORAL_CONSTRAINT`, `OUTPUT_SCHEMA`, `META_COGNITIVE_REQUIREMENT`)
- [x] Extend `EdgeKind` with 9 maze edge kinds (`TENSIONS_WITH`, `MAZE_DEPENDS_ON`, `MAZE_SCOPES`, `MAZE_REINFORCES`, `MAZE_GATES`, `MAZE_INFORMS`, `TESTS_KNOWLEDGE`, `MAPS_TO_VARIABLE`, `ENFORCES_RULE`)
- [x] Add field-level enums: `InstructionModality`, `InstructionScope`, `TensionKind`, `DataFormat`, `ProtocolType`, `TemporalType`, `OutputFormat`, `MetaCogType`, `TrapType`, `DependencyType`, `GateType`
- [x] `RubricCategory` formal definitions added to `enums.py`
- [x] `CategoryAssignment` Pydantic model with rank, evidence, and binary audit check
- [x] `AdversarialTrapMixin` — trap fields as optional inline fields on all maze nodes
- [x] `RubricComponent` extended with instruction metadata (`modality`, `instruction_scope`, `priority`, `negation`) and `category_assignments`
- [x] Add `python/tracer_kb/maze/models.py` (5 maze node kinds + all 9 edge models + `MazeOverlay` container)
- [x] Add `python/tracer_kb/maze/prompts.py` (9-pass extraction prompts)
- [x] Add `python/tracer_kb/maze/extractor.py` (9-pass `MazeExtractor` orchestrator)
- [x] Add `python/tracer_kb/maze/network_builder.py` (rule-based edge construction + DAG validation)
- [x] Add `python/tracer_kb/maze/tension_detector.py` (rule-based + LLM tension detection)
- [x] Add edge rows 163–201 to `edges.py` (total: 201 rows)
- [x] Update `graph/__init__.py` exports (35 node kinds, 201 edge rows, new maze types)
- [x] Update `docs/knowledge-agent/README.md` (35 node kinds, 201 edge rows)

### Go ingestion pipeline
- [x] `go/tracer_kb/internal/maze/types.go` — Go struct mirrors of all Python models
- [x] `go/tracer_kb/internal/maze/loader.go` — JSON deserialization + structural validation
- [x] `go/tracer_kb/internal/maze/neo4j.go` — Cypher MERGE templates + analysis query constants
- [x] `go/tracer_kb/internal/maze/linker.go` — Cross-layer endpoint verification + Cypher script builder
- [x] `go/tracer_kb/internal/maze/writer.go` — Three-phase concurrent Neo4j ingestion with checkpointing
- [x] `go/tracer_kb/cmd/maze_overlay/main.go` — CLI with flags, graceful shutdown, analysis queries

### Rust analysis pipeline
- [x] `rust/src/bin/maze_analyze.rs` — Parallel centrality suite (PageRank, eigenvector, Katz, harmonic, betweenness, Burt brokerage, SCC, D_C) via rayon
- [x] `Cargo.toml` — `rayon = "1.10"` dependency + `[[bin]] maze_analyze` registration

### TypeScript viewer
- [x] `graph-viewer/src/maze.ts` — Full TypeScript type definitions for maze overlay, analysis output, colour palettes, and display helpers

### Tests (pending)
- [ ] Edge triple validation (new 39 rows in edges.py)
- [ ] `CategoryAssignment` rank uniqueness + evidence consistency
- [ ] `MazeOverlay` container: unique node IDs, valid edge endpoints
- [ ] `GraphBuilder` golden graph for maze overlay subgraph
- [ ] Formula safety for maze constraint fields

---

## 10. Next batches

| Batch | Topic |
|-------|--------|
| 06 | Operational playbooks, exports (JSON-LD / LPG), conformance tests on triple matrix |

---

*End of Batch 05.*
