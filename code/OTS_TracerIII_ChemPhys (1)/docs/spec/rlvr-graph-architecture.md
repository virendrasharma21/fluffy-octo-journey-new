# The RLVR Graph Architecture

## A Universal Theory of Verifiable Training Data Generation

---

## The Problem

Language models learn from reward. The quality of the reward signal determines the quality of the learned behavior. Today, reward comes from one of three sources: human preference labels (expensive, noisy, non-reproducible), learned reward models (drifts, hallucinates, games itself), or hand-written unit tests (sparse, narrow, brittle). All three share a fatal property: **the judge does not fully understand the domain it is judging**. The human annotator is fatigued. The reward model is a weaker model evaluating a stronger one. The unit test checks output but not reasoning.

There is a fourth option. If the domain's knowledge can be represented as a **graph with executable edges and machine-checkable invariants**, then ground truth can be computed from the graph **before the question is asked**, the reward function can be derived from the graph **without learning**, and the training signal can be made **deterministic, reproducible, and arbitrarily granular** — rewarding not just the final answer but every intermediate step of reasoning.

This document specifies the architecture for doing that in any domain.

---

## The Core Insight

Every sufficiently structured domain has three properties:

1. **Decomposability.** The domain's knowledge can be broken into **atoms** (irreducible facts) and **rules** (transformations that relate atoms). Atoms are things that are true. Rules are processes that produce new truths from existing ones.

2. **Executability.** The rules can be **run**. Given concrete inputs, a rule produces a concrete output. This output is the ground truth — not because an authority declared it, but because the rule's execution determined it.

3. **Composability.** Rules compose. The output of rule A is the input to rule B. Chains of rules form **directed acyclic graphs** (or graphs with labeled cycles). The topology of this graph — which rules feed into which — determines the structure of reasoning in the domain.

Any domain with these three properties can be encoded as an **RLVR graph** — a typed, executable, machine-checkable knowledge graph from which training data with verifiable rewards is generated.

Finance has these properties: the atoms are variables (spot price, risk-free rate), the rules are equations (Black-Scholes, WACC), and compositions are multi-step procedures (DCF valuation requires computing WACC which requires computing cost of equity).

Programming has these properties: the atoms are language constructs and types, the rules are design patterns and transformations, and compositions are systems built from pattern chains.

Medicine, law, engineering, mathematics, logic, chemistry, electrical circuit design, formal verification, tax preparation, musical composition under harmonic rules, chess endgame theory — any domain where "correct" can be defined without asking a human — has these properties.

**The RLVR graph architecture is the universal machine for converting structured domain knowledge into training data with verifiable rewards.**

---

## The Architecture

### Five Graphs, One State Space

The complete state space for one training episode is the composition of five graphs. Each graph contributes one dimension of the evaluation. They stack in a strict dependency order: each layer constrains the next, and ground truth is locked before difficulty or presentation decisions are made.

**Graph 1 — The Domain Knowledge Graph: What Is True**

The environment's ground truth. Contains everything the domain knows about itself: its atoms, its rules, its compositions, the relationships between them, the constraints that govern them, the edge cases where they behave differently, and the ways they can be confused with each other.

This graph is **executable**. Given inputs, it produces outputs. Given a subgraph, it computes all intermediate values. The graph is not a description of knowledge — it is knowledge that runs.

**Graph 2 — The Agentic Constraint Graph: What the Agent Can Do**

The action space. Defines the tools available to the agent, the format of its responses, the information it can request, the multi-turn dynamics of the interaction. This graph constrains *how* the agent interacts with the problem, not *what* the problem is.

**Graph 3 — The Stressor Taxonomy: What Makes It Hard**

The adversarial layer. Catalogs the ways that a problem can be made more difficult *without changing the correct answer*. Confusable concepts presented in the prompt. Red-herring information. Authority figures asserting incorrect methods. Noise injected into data. The stressor taxonomy is the difficulty dial — it turns independently of the ground truth.

**Graph 4 — The Capabilities Taxonomy: What Good Looks Like**

The measurement layer. Catalogs the cognitive skills and behavioral competencies that define expert performance. Each capability specifies what graph structures exercise it and how success is measured. Capabilities drive rubric weighting and curriculum sequencing.

**Graph 5 — The Dynamic Behavior Graph: What Happens When It Runs**

The temporal layer. Models the behavior that emerges when the domain's rules execute over time. In domains with state, concurrency, or feedback loops, the correct answer is not just "what value is produced" but "what sequence of states is traversed, what interactions occur, what properties hold throughout." This graph has no analogue in static domains and is optional — but in domains where it exists, it is where the hardest verification problems live.

### The RL Framing

For a single training episode:

- **S** (state space) = the five graphs composed for one case
- **A** (action space) = defined by Graph 2
- **T** (transition function) = how the environment changes in response to the agent's actions
- **R** (reward function) = a vector of binary and graded checks, derived from S. **Deterministic. Pre-computable. No learned component.**
- **π** (policy) = the agent. The only element not in the graphs. The thing being trained.

---

## The Stacking Process

"Stacking" is the composition of the five graphs into one fully-specified training episode. The order is not arbitrary — it is a **causal chain** where each step's outputs constrain the next step's inputs, and the ground truth is frozen before any presentation or difficulty decisions are made.

### Step 1 — Slice: Choose What to Test

Select a **subgraph** from the Domain Knowledge Graph. This subgraph determines the domain content of the episode: which atoms, which rules, which compositions, which constraints. The topology of the subgraph **is** the reasoning structure — each edge in the composition graph becomes one step in a compound sequential question.

The slice determines not just what the agent must know, but the **shape** of the reasoning the agent must perform. A linear chain (A feeds B feeds C) produces a sequential multi-step question. A diamond (A feeds B and C, both feed D) produces a synthesis question. A tree with branches produces a conditional-reasoning question.

### Step 2 — Intent: Freeze What This Case Is For

Before any inputs are chosen or any content is written, freeze the **purpose** of this case. What capability does it exercise? What is the learning objective? What obligation in the graph is being probed? Intent determines how inputs will be selected in Step 3 — it does not change the graph topology.

### Step 3 — Inputs: Choose Concrete Values

Fix the concrete inputs that instantiate the subgraph. In a quantitative domain, these are numbers. In a programming domain, these are type constraints and function signatures. In a legal domain, these are fact patterns and jurisdictional contexts. In a medical domain, these are patient presentations and lab values.

Inputs can be:
- **Forward-engineered:** Choose inputs, compute outputs. The standard case.
- **Reverse-engineered:** Choose a target output, solve backward for inputs that produce it. Creates boundary cases, near-miss cases, and contradiction cases.
- **Adversarially designed:** Choose inputs that maximize the difficulty of a specific constraint (e.g., inputs that make two confusable concepts produce nearly identical intermediate values, forcing precise disambiguation).

No narrative or presentation exists yet. Only the mathematical/logical skeleton of the case.

### Step 4 — Ground Truth and Rubric: Build the Maze with the Key Inside

**Execute** the subgraph with the chosen inputs. Produce the correct answer at **every intermediate step**, not just the final output. The sequence of intermediate values is the ground truth.

Build the **rubric** directly from the ground truth. Every rubric criterion is one of two types:

1. **Binary (yes/no):** A property holds or it does not. The constraint is satisfied or it is not. The edge case is handled or it is not.
2. **Value + comparison rule:** A produced value is compared to the ground truth value using a specified rule: exact equality, tolerance band, set membership, ordering, or extraction-then-compare.

No criterion exists that cannot be evaluated by a machine or a tightly constrained judge following a binary checklist. **If you cannot write down the comparison rule, the criterion does not belong in the reward function.**

The rubric is **locked to the ground truth**. Changing the rubric requires changing the ground truth, which requires changing the inputs, which requires changing the intent. The causal chain runs forward only.

### Step 5 — Stressors: Make It Hard Without Changing the Answer

Apply adversarial difficulty from Graph 3. Stressors inject confusion, noise, misdirection, and cognitive load into the **presentation** of the problem. They change how hard it is to find the correct answer. They **never change what the correct answer is**.

This is the load-bearing invariant of the entire architecture: **ground truth is never downstream of difficulty.** The maze is built with the key inside before the walls are painted. The walls can be made opaque, misleading, or labyrinthine — but the key does not move.

### Step 6 — Capabilities: Tag What This Tests

Assign capability tags from Graph 4. These tags determine rubric weighting (which steps matter most for this training objective) and enable curriculum sequencing (don't test advanced capabilities before basic ones are demonstrated).

### Step 7 — Dynamic Behavior (If Applicable)

For domains with temporal or concurrent behavior, compute the expected behavioral trajectory from the ground truth. This trajectory is additional GT — the agent's solution must not only produce the right final state but traverse the right intermediate states.

### Step 8 — Render: Generate the Prompt

Materialize the case into the form the agent will see. Apply Graph 2's action constraints (response format, tools, turn limits). Apply **visibility rules**: some constraints are stated in the prompt; some are implicit (the agent should infer them); some are **never stated** (the agent must satisfy them from domain knowledge alone, without being told they exist). The never-stated constraints are the deepest test of domain mastery.

### Step 9 — Evaluate and Export

Run the agent's response through the verification pipeline derived from Steps 4 and 7. Score every rubric criterion. Export the (prompt, response, per-step reward vector) triple as training data in the target format: SFT (correct demonstrations), DPO (chosen/rejected pairs), or GRPO (per-step reward for policy gradient).

---

## The Domain Knowledge Graph: Universal Structure

Regardless of domain, the Domain Knowledge Graph (Graph 1) has a universal internal structure. The node types and edge types vary by domain, but the **architecture of the graph itself** follows invariant principles.

### Node Tiers

Every domain's knowledge decomposes into four tiers. The tiers are not ranked by importance — they are distinguished by **what kind of thing** they represent.

**Tier 1 — Primitives: The Atoms and Laws of the Domain**

The irreducible elements. In any domain, there are **entities** (things that exist), **forms** (shapes that entities take), and **rules** (laws that govern how entities and forms behave). These three categories are exhaustive for Tier 1.

Entities are the atoms of knowledge — the smallest things that have independent meaning. Forms are the structural patterns that entities instantiate. Rules are the invariant truths that constrain how entities and forms interact.

In finance: entities are variables (spot price, risk-free rate), forms are economic types (price, rate, ratio), rules are accounting identities and market microstructure laws.

In programming: entities are language constructs (goroutine, channel), forms are type shapes (interface, struct, function type), rules are semantic guarantees (send on closed channel panics, interface satisfaction is structural).

In medicine: entities are clinical findings (lab values, symptoms, signs), forms are diagnostic categories (syndrome, disease, risk factor), rules are pathophysiological mechanisms (elevated troponin implies myocardial injury).

In law: entities are legal facts (contractual terms, statutory provisions), forms are legal categories (tort, contract, property right), rules are doctrinal principles (consideration is required for contract formation).

**Tier 2 — Compositions: How Knowledge Is Combined**

Compositions are the domain's recipes — the ways that primitives are combined to produce new knowledge. Every domain has:

- **Correct compositions** (patterns): repeatable, validated combinations of primitives that solve a class of problems. They carry executable implementations, test vectors, reasoning traces, and defect surfaces.
- **Incorrect compositions** (anti-patterns): combinations that look correct but violate rules or produce failures. They are the shadows of correct compositions. They are not noise — they are structured incorrectly and their structure is known. They are primary ammunition for DPO training data (the "rejected" response).
- **Conventions** (idioms): community-standard micro-compositions. Too small to be full patterns, too specific to be rules. The style norms that distinguish an expert from a competent non-expert.
- **Frameworks** (paradigms): high-level composition strategies that bundle patterns under shared assumptions. Choosing a framework constrains which patterns are available.

**Tier 3 — Effects: What Happens When Knowledge Executes**

In domains with dynamic behavior, compositions produce **effects** — observable consequences that emerge when rules execute over time or over inputs. Effects include:

- **Runtime entities**: objects that exist during execution with lifecycle and interaction properties.
- **Failure modes**: categorized ways that execution can go wrong, organized in a hierarchy from catastrophic to silent.

Not every domain has Tier 3. Static domains (pure mathematics, formal logic, certain areas of law) may have only Tiers 1, 2, and 4. Tier 3 exists when the domain has **state that evolves** — when the order of operations matters, when concurrency exists, when feedback loops create emergent behavior.

**Tier 4 — Constraints: External Forces**

External forces that restrict how domain knowledge is expressed, checked, and scoped:

- **Sources**: Where knowledge comes from — packages, textbooks, regulatory bodies, professional standards.
- **Enforcers**: Tools that check whether compositions follow rules — linters, auditors, compilers, peer reviewers.
- **Enforcement rules**: Specific machine-checkable rules from enforcers.
- **Temporal scope**: When knowledge is valid — versions, effective dates, jurisdictional boundaries.

### Edge Categories

Edges are not arbitrary. They derive from exactly **five first principles** that apply to any structured domain:

**STRUCTURE edges** — How knowledge is nested, scoped, and referenced. One entity contains another. One composition references a primitive. One rule is scoped to a specific context.

**SEMANTICS edges** — What knowledge means and what governs it. A rule governs an entity. A form satisfies the contract of another form. An anti-pattern violates a rule. A rule prevents a failure mode.

**COMPOSITION edges** — How pieces combine into larger pieces. A pattern requires a primitive. One composition feeds into another. Two compositions are equivalent (parallel paths to the same outcome). Two compositions conflict (cannot coexist). One composition specializes another.

**EXECUTION edges** — What happens at runtime. An entity spawns a runtime effect. An anti-pattern causes a failure. One failure masks another. One failure cascades into another. One runtime entity must happen before another.

**CONSTRAINT edges** — External forces. A tool enforces a rule. A pattern is enabled in a version. One composition supersedes another. A pattern imports from an external source.

The number of specific edge types varies by domain (a programming domain might have 37; a financial domain 35; a medical domain might have 40), but they all decompose into these five categories.

---

## Parallel Paths, Alternative Routes, and Ghost Nodes

### Parallel Paths

In any domain, there may be multiple correct ways to reach the same outcome. In finance, different valuation models produce the same fair value estimate. In programming, different design patterns solve the same problem. In medicine, different treatment protocols achieve the same clinical outcome. In law, different legal theories support the same judgment.

Parallel paths are connected by **equivalence edges** that carry **tradeoff profiles** — structured annotations specifying when each path is preferred. The ground truth engine produces a **solution set**, not a single solution. The rubric distinguishes between:

- **Outcome correctness** (any equivalent path is acceptable)
- **Path selection quality** (the agent chose the best path given constraints)
- **Path-specific mastery** (the agent handled the chosen path's unique edge cases)

This three-tier rubric structure is universal. It produces a richer training signal than "right/wrong" because it rewards reasoning quality, not just output correctness.

### Alternative Routes

For multi-step problems, the **order** in which compositions are applied may be flexible. Different orderings produce different intermediate states, even when the final state is the same. A **route** is a valid ordering through a composition chain.

Routes carry **intermediate state verification**: after each step, the intermediate state must satisfy specified invariants. This gives the reward function granularity within a single problem — not just "is the final answer correct?" but "is every intermediate state valid?" A model that reaches the right answer through invalid intermediate steps receives lower reward than one that maintains validity throughout.

### Ghost Nodes

A **ghost node** is knowledge that the graph does not yet contain but whose existence is implied by graph structure. Ghost detection is an enrichment pass that finds:

1. **Missing intermediates**: Two compositions are connected but the transformation between them is too large for a single step.
2. **Missing equivalents**: An outcome has fewer parallel paths than structurally similar outcomes elsewhere in the graph.
3. **Missing fusions**: Two compositions are frequently co-applied and a known optimization combines them.
4. **Missing reifications**: Multiple compositions share an implicit constraint that should be an explicit entity.

Ghost detection is a **graph health metric** (mature graphs have low ghost density) and a **source of RLVR cases** ("what is missing between A and B?" where the ghost node is the ground truth).

---

## The Defect Surface

Every correct composition in the graph has a **defect surface** — the set of ways that an implementation of that composition can be wrong. The defect surface is not an afterthought; it is a first-class component of the graph, as structured and typed as the compositions themselves.

### Three Defect Classes

**Gaps** — Something is missing. The implementation appears complete but lacks a necessary component. A gap manifests only under specific conditions (high load, edge inputs, resource exhaustion). Gaps are hard to find because tests pass, linters are silent, and the code runs correctly under normal conditions.

**Bugs** — Something is wrong. The implementation does something, but it does the wrong thing. Bugs range from trivial (compiler catches them) to silent (wrong output with no error signal). Bugs interact: one bug can **mask** another (fixing A reveals B), and one bug can **cascade** to another (A's failure triggers B). Bug masking chains are acyclic and create multi-step debugging challenges.

**Vulnerabilities** — Something is exploitable. The implementation has a weakness that an adversary can deliberately trigger. Vulnerabilities carry proof-of-concept exploits that succeed against the defective version and fail against the corrected version. They also carry **false positive patterns** — code that looks vulnerable but is safe — to test the model's discrimination.

### Why the Defect Surface Is Load-Bearing

The defect surface enables **discovery-mode RLVR cases** — training data where the task is not to produce an answer but to **find what is wrong with an answer that looks right**. This is structurally different from generation and produces different (complementary) training signal:

- Generation trains the model to produce correct outputs.
- Discovery trains the model to evaluate, critique, and repair.

The strongest training signal for discovery comes from the anti-pattern mirror graph: every correct composition has shadow compositions that are realistic, tempting, wrong, and structurally characterized. Each anti-pattern carries a **seduction score** (how correct it looks) and a **divergence point** (the exact place where it goes wrong). High-seduction anti-patterns are the most valuable training data because they are the mistakes the model is most likely to make.

The defect masking graph — where fixing bug A reveals bug B — enables **chain reasoning** RLVR cases that test whether the model can track causal dependencies between defects. This is among the most difficult capabilities to train and among the most valuable in practice.

---

## The Failure Hierarchy

Failure modes form a **hierarchy** — a partial order on severity. The hierarchy is domain-general:

**Level 1 — Silent incorrectness:** The system produces a wrong answer with no error signal. The user has no way to know the output is wrong without independent verification. This is the worst failure because it is invisible.

**Level 2 — Degraded operation:** The system continues running but is impaired. Resource leaks, performance degradation, partial results. The user may or may not notice.

**Level 3 — Uncontrolled termination:** The system crashes, deadlocks, or enters an unrecoverable state. Catastrophic but at least visible.

**Level 4 — Controlled termination:** The system detects the problem and shuts down gracefully. An error is reported. The user knows something went wrong and can act.

The hierarchy is inverted from intuition: crashes (Level 3) are **better** than silent wrong answers (Level 1), because crashes are observable. The reward function uses this hierarchy for **graded signal**: a model that produces code with controlled termination on an edge case gets higher reward than one that produces silently incorrect output, even though both are "wrong."

This hierarchy applies in any domain. In medicine, a wrong diagnosis with no red flags (Level 1) is worse than a system that says "I cannot determine the diagnosis with confidence" (Level 4). In law, a legal memo with a silently incorrect citation (Level 1) is worse than one that flags an unresolved ambiguity (Level 4). In finance, a valuation model that silently uses the wrong discount rate (Level 1) is worse than one that errors on a missing input (Level 4).

---

## Key Properties

### 1. Ground truth is never downstream of content generation.

The correct answer is computed at Step 4. The scenario text is written at Step 8. There is no path from Step 8 back to Step 4. The maze is built with the key inside before the walls are painted.

This is the foundational invariant. If it is violated — if the ground truth depends on how the question is phrased — the reward function becomes contingent on the renderer, and the training signal becomes noisy.

### 2. Every reward component is a defined comparison against pre-computed ground truth.

No criterion in the reward function is an unbounded quality score. Every criterion is binary (yes/no) or is a value compared to GT under a specified rule (equality, tolerance, set membership, ordering). If a human or LLM judge is used, it answers a **binary question** with a **rubric that specifies what counts as yes**.

This eliminates reward model drift. The reward function is a program, not a model.

### 3. The graph is the constraint space.

The knowledge graph does not merely describe the domain. It **is** the domain, in the sense that matters for RLVR: it fully specifies what "correct" means for any subgraph. No external oracle is needed. No customer documents are required. The graph is self-contained.

### 4. Topology is question structure.

The shape of a subgraph determines the shape of the question. A linear chain produces a sequential multi-step problem. A diamond produces a synthesis problem. A tree with branches produces a conditional reasoning problem. A cluster of equivalence edges produces a design-choice problem. The slicer does not write questions — it selects topologies, and the topology is the question.

### 5. Difficulty is orthogonal to truth.

Stressors (Graph 3) are applied after ground truth is frozen (Step 4). They change how hard it is to find the answer, not what the answer is. This means difficulty can be tuned independently — the same subgraph can generate an easy case (no stressors, all constraints stated) and a hard case (confusable concepts injected, key constraints never-stated) with **identical ground truth and rubric**.

### 6. Per-step verification produces per-step reward.

Because the ground truth includes intermediate values at every step, the reward function scores every step independently. A model that gets the first 4 steps right and the 5th wrong receives reward for the 4 correct steps. This produces a **dense gradient signal** — far richer than a single binary reward at the end.

### 7. Parallel paths produce a partial order on solutions, not a total order.

When multiple correct paths exist, the reward function recognizes all of them. It does not impose a single "best" solution. It does impose a partial order: solutions that are correct and well-chosen for the constraints outrank solutions that are correct but poorly chosen. This teaches the model not just what works but what is appropriate.

### 8. The graph is enrichable.

The architecture supports iterative enrichment: LLM-assisted retrieval attaches citations, descriptions, confusion surfaces, and practical knowledge to nodes. Enrichment is labeled with provenance (verified vs. ungrounded) so that the machine-verified core of the reward function is never contaminated by unverified enrichment content.

### 9. The anti-pattern graph is as structured as the pattern graph.

Incorrect compositions are not a bag of strings. They are typed, classified, connected to the correct compositions they mirror, annotated with divergence points, scored for seduction, and organized in masking/cascading networks. This structure is what makes DPO training data high-quality: the rejected sample is not random noise but a realistic, tempting, structurally characterized wrong answer.

### 10. Ghost detection is a graph health metric and a case source.

The graph knows what it does not know. Missing intermediates, missing equivalences, missing fusions, and missing reifications are detectable from structure alone. This makes the graph self-improving (ghost detection drives enrichment) and produces a unique RLVR case type: "what is missing?" — where the ghost node is the ground truth.

---

## Instantiation

To instantiate this architecture in a specific domain:

1. **Identify the atoms.** What are the irreducible facts, entities, or constructs of the domain?
2. **Identify the rules.** What are the laws, constraints, or invariant truths that govern the atoms?
3. **Identify the compositions.** How are atoms and rules combined into larger structures? What are the repeatable patterns? What are the known anti-patterns?
4. **Identify the effects.** Does the domain have dynamic behavior? If so, what runtime entities exist and what failure modes can occur?
5. **Identify the constraints.** What external forces (standards, tools, versions, jurisdictions) restrict how knowledge is expressed?
6. **Define the node types.** Map the answers from steps 1-5 to typed nodes. Verify: can two experts independently agree on the classification of any entity? If not, the category boundary is wrong.
7. **Define the edge types.** Derive edges from the five first principles (structure, semantics, composition, execution, constraints). Verify: does each node type participate in at least 3 distinct edge types? If not, it should be a field on another node, not its own type.
8. **Define the invariants.** What structural properties must hold at all times? These are the machine-checkable health conditions of the graph.
9. **Build the GT engine.** Given a subgraph and concrete inputs, execute the compositions and produce ground truth at every step.
10. **Build the slicer.** Given the full graph and an intent, select a subgraph with the right topology, difficulty, and capability coverage.
11. **Build the stressor catalog.** What domain-specific adversarial pressures can be applied without changing ground truth?
12. **Build the capability taxonomy.** What cognitive skills does expert performance require, and how does graph structure map to each skill?
13. **Build the renderer.** Given a stacked case (subgraph + inputs + GT + stressors + capabilities), produce the prompt the agent sees.
14. **Build the evaluator.** Given the agent's response and the pre-computed GT, score every rubric criterion and export the training data.

Steps 1-8 are the knowledge engineering work. Steps 9-14 are the pipeline engineering work. The architecture makes these independent: the graph can be built and enriched without the pipeline, and the pipeline can be developed and tested against a small seed graph before the full graph exists.

---

## What This Enables

A domain encoded as an RLVR graph produces training data with properties that no other method achieves simultaneously:

- **Deterministic reward.** The reward function is a program, not a model. It does not drift, hallucinate, or game itself.
- **Per-step granularity.** Every intermediate step is scored. The gradient signal is dense.
- **Infinite generation.** New cases are generated by slicing the graph in new ways, with new inputs, new stressors, and new routes. The graph is a generator, not a fixed dataset.
- **Curriculum-ready.** Difficulty and capability tags enable automatic curriculum generation: start with simple slices and low stressors, increase as the model improves.
- **Dual-mode training.** The same graph produces both generation cases (write the correct answer) and discovery cases (find what is wrong). These are complementary training signals.
- **Self-improving.** Ghost detection identifies gaps in the graph. Each gap, when filled, produces new training data. The graph grows and the training data grows with it.
- **Domain-portable.** The architecture is the same for any domain with decomposable, executable, composable knowledge. Only the node types, edge types, and GT engine change.

The graph is the curriculum. The graph is the exam. The graph is the answer key. The graph is the teacher. And unlike any human teacher, it never tires, never drifts, and never forgets what "correct" means.
