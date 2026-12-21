# TRACER Domain Knowledge Graph — Complete Specification

## §1. What This Document Is

This is the complete specification for Graph 1 (Domain Knowledge) in the TRACER system — Training for Resilient Agents through Constraint-Driven Evaluation & Reinforcement Learning.

This graph is the **environment's ground truth**. It is one of four graphs that together define the complete state space for RL training data generation:

1. **Domain Knowledge Graph** (this document) — what is true about the world
2. **Agentic Constraint Graph** — what the agent must do and can do
3. **Stressor Taxonomy** — what can go wrong and how it is delivered
4. **Capabilities Taxonomy** — what good looks like and what the policy should be able to do

This graph encodes the ground truth of a domain — currently finance. Its purpose is to serve as a fully-specified environment from which binary-verifiable evaluation constraints can be extracted. Every node must carry enough grounded, cited, executable information that a test case can be generated from it, ground truth can be computed from it, and a model's response can be verified against it.

**Grounding rule**: if a field cannot be traced to an authoritative source or executed as a computation, it does not belong in this graph.

---

## §2. Definitions

Every term used in this specification is defined here. Terms are grouped by category. Within each category, terms are alphabetical. A term is defined exactly once. All subsequent uses reference this section.

### §2.1 System-Level Definitions

**Action space (A)**: The set of all actions available to an agent at each step of an evaluation episode. Defined by Graph 2 (Agentic Constraint Graph). Examples: respond with a computation, ask a clarifying question, delegate to another agent, refuse to answer.

**Capabilities taxonomy**: Graph 4 in the TRACER system. A structured catalog of cognitive skills and behavioral competencies that define what a well-trained agent can do. Each capability specifies structural requirements on the other three graphs. Used both to drive test case generation (capability-driven mode) and to classify test outcomes (environment-driven mode).

**Capability-driven generation**: A test case generation mode where the process starts from a target capability (from Graph 4), reads its structural requirements, and pulls matching structures from Graphs 1–3 to compose the test case. Produces surgically targeted tests for known weaknesses.

**Environment-driven generation**: A test case generation mode where the process starts from the graph's own topology — high-centrality nodes, dense subgraphs, cross-model compositions — and discovers test cases from structural features. The capabilities taxonomy classifies the result after generation. Produces naturalistic tests that may reveal unknown weaknesses.

**Environment**: The complete specification of reality as the agent experiences it during an evaluation episode. The product of all four graphs composed for one test case. Synonymous with state space (S) in a specific instantiation.

**Graph**: A collection of typed nodes connected by typed directed edges. Each of the four TRACER components (Domain Knowledge, Agentic Constraints, Stressor Taxonomy, Capabilities Taxonomy) is a graph. This document specifies Graph 1.

**Ground truth (GT)**: The pre-computed correct answer and correct reasoning process for a test case. Computable from the graph before the agent acts because the state space fully specifies what "correct" means. Produced by the GT Engine.

**GT Engine**: The pipeline stage that computes ground truth for a selected subgraph. Walks equations in topological order, samples inputs from intersected threshold ranges, executes implementations, and produces the correct output at every step.

**Policy (π)**: The agent's behavior function — given a state, what action does the agent take. The only component of the RL formalism not specified by the graphs. The policy is what TRACER trains.

**Reward function (R)**: A function that takes an agent's response and the pre-computed ground truth and produces a vector of binary pass/fail checks. Each check evaluates one atomic constraint. The reward is deterministic because the state space fully determines what "correct" means.

**Scenario renderer**: The pipeline stage that generates the test case prompt the model under test will see. Reads enrichment from the graph to produce realistic scenario narratives.

**Slice**: A selected subgraph of the Domain Knowledge Graph — a subset of nodes and edges with all their fields intact — that forms the domain component of one test case. Produced by the slicer.

**Slicer**: The pipeline stage that selects subgraphs from the Domain Knowledge Graph for test case generation. Operates in capability-driven or environment-driven mode.

**State space (S)**: The complete environment specification across all four graphs for one evaluation episode. The domain knowledge graph contributes the domain truth dimension of S.

**Stressor taxonomy**: Graph 3 in the TRACER system. A catalog of perturbation types (context poisoning, noise injection, authority insertion, etc.) with delivery mechanisms and targeting rules. Stressors inject adversarial pressure into the environment.

**TRACER**: Training for Resilient Agents through Constraint-Driven Evaluation & Reinforcement Learning. The complete system for generating RL training data with verifiable rewards.

**Transition function (T)**: How the environment changes in response to the agent's actions. Relevant in multi-turn and multi-agent scenarios.

### §2.2 Graph Structure Definitions

**Edge**: A typed directed relationship between two nodes, identified by a `from` node_id and a `to` node_id. See §7 for the complete edge type catalog.

**Edge type**: The semantic category of a relationship between nodes. Example: `FEEDS_INTO` means "the output of equation A is consumed as input by equation B."

**Graph invariant**: A structural property that must hold at all times. Invariants are machine-checkable. See §9 for the complete list.

**Node**: An entity in the graph with a unique `node_id`, a `node_type`, and a set of typed fields. Nodes represent things that exist independently and participate in relationships with other nodes.

**Node_id**: A globally unique identifier for a node. Format: `{type_prefix}:{canonical-slug}`. The prefix encodes the node type. Examples: `var:risk-free-rate-continuous`, `eq:black-scholes-call`, `mod:black-scholes-merton`. Every edge references nodes by node_id.

**Node type**: The category of a node. This graph defines nine node types across three tiers. See §2.3.

**Tier**: An organizational grouping of node types by their role in the graph. Tier 1: core domain objects (variable, equation, model). Tier 2: structural domain objects (domain, convention, document schema). Tier 3: regulatory objects (standard rule, regulatory body, jurisdiction). The tier determines the node's purpose, not its importance.

### §2.3 Node Type Definitions

**Convention** (`conv:`): A standard practice, calculation method, or quoting norm shared across multiple equations and models. Defined once in the graph and referenced by all equations that use it. Example: the ACT/360 day count convention.

**Document schema** (`docschema:`): A specification of the structure, fields, and formatting conventions of a specific type of financial document. Example: the structure of a balance sheet, the fields in a derivatives trade confirmation.

**Domain** (`dom:`): An area of financial practice with defined scope, sub-domains, and relationships to other domains. A structural container for equations, variables, models, and conventions. Example: "Derivatives, options & volatility."

**Equation** (`eq:`): A rule that relates variables through a defined computation. Takes input variables, applies a formula, and produces an output variable. Carries executable implementations, a reasoning trace, and grounded constraints. Example: the Black-Scholes call pricing formula.

**Jurisdiction** (`jur:`): A geographic or legal scope in which regulatory rules apply. Example: United States — Federal.

**Model** (`mod:`): A theoretical framework that bundles equations and variables under a shared set of assumptions. The intellectual container that gives equations their context. Example: the Black-Scholes-Merton option pricing model.

**Regulatory body** (`regbody:`): An institution that issues and enforces regulatory rules. Example: the U.S. Commodity Futures Trading Commission (CFTC).

**Standard rule** (`reg:`): A regulatory rule issued by a regulatory body, with defined scope, requirements, and enforcement consequences. Carries multi-tier rule text from verbatim statute through layperson summary. Example: Dodd-Frank Title VII.

**Variable** (`var:`): A quantity that exists in the financial domain. The fundamental atom of the graph. May be atomic, composite, or intermediate. Example: the continuously compounded risk-free rate.

### §2.4 Variable Type Definitions

**Atomic variable**: A variable that no equation in the graph produces as output. It is a leaf input — its value must be observed, assumed, contractual, or given. It cannot be decomposed further within the graph. Example: spot price, risk-free rate, time to expiration.

**Composite variable**: A variable that is the output of at least one equation. It decomposes into component variables via the equation(s) that produce it. Its value is computed, not given. Example: WACC, option delta, NPV.

**Intermediate variable**: A quantity produced within an equation's computation steps but not the equation's final output. Example: `total_value = E + D` inside the WACC computation. Intermediate variables typically do not get their own node unless they appear as inputs to other equations.

### §2.5 Source Type Definitions

These define how a variable's value is obtained in practice:

**Assumed**: Requires a judgment, estimate, or assumption by the user. The value is not observable, contractual, or derivable from convention alone. Example: expected growth rate, risk premium.

**Contractual**: Defined in a legal document, contract, or instrument specification. The value is fixed by agreement. Example: coupon rate, strike price, maturity date.

**Derived from convention**: Computed according to an industry convention or standard formula. The computation method is prescribed, not modeled. Example: day count fraction, accrual amount.

**Derived from model**: The output of a financial model or equation. The value requires computation. Example: WACC, option price, implied volatility.

**Institutional**: Set by an institution, government, or regulatory body. The value is determined by policy, not by market or contract. Example: corporate tax rate, reserve requirement, benchmark interest rate.

**Market observable**: Directly observed from market data. The value exists as a price, rate, or index in a data feed. Example: stock price, Treasury yield, exchange rate.

**Temporal**: A time-related quantity. Measured or specified as a duration, date, or period. Example: time to expiration, holding period, settlement date.

### §2.6 Economic Type Definitions

These categorize what kind of quantity a variable represents:

**Array**: A vector, matrix, or ordered collection of values. Example: covariance matrix, cash flow stream, portfolio weight vector.

**Count**: An integer or discrete quantity. Example: number of periods, number of shares, number of Monte Carlo paths.

**Currency**: A monetary amount denominated in a specific currency. Example: $1,000,000 USD, €500,000.

**Indicator**: A categorical, flag, or regime variable. Example: option type (call/put), exercise style (American/European).

**Other**: A quantity that does not fit the standard economic types.

**Price**: The market price of an asset, instrument, or contract. Example: stock price, bond price, option premium.

**Rate**: A percentage or proportional quantity representing a return, yield, growth rate, or interest rate. Example: risk-free rate, dividend yield, WACC.

**Ratio**: A dimensionless ratio of two quantities. Example: debt-to-equity ratio, Sharpe ratio, pool factor.

**Time**: A duration, period, or temporal quantity. Example: time to expiration (years), holding period, settlement delay.

**Volatility**: A measure of price or return dispersion, typically the standard deviation of returns. Example: annualized volatility, implied volatility.

**Weight**: A portfolio allocation fraction or proportional weight. Example: equity weight in capital structure, asset allocation weight.

### §2.7 Constraint-Related Definitions

**Binary check**: A single atomic evaluation that returns exactly `true` (pass) or `false` (fail). The fundamental unit of the reward function. Every constraint in the graph must decompose to one or more binary checks.

**Binary test**: An executable function that takes scenario parameters as input and returns `true` or `false`. Used to evaluate model assumptions, convention compliance, and constraint satisfaction. Must be implemented in at least Python and one additional language (R, Rust, or Wolfram) for cross-validation.

**Binding**: How strictly a constraint must hold. Three values:
- `hard`: Violation always produces an incorrect result. The constraint is non-negotiable.
- `soft`: Violation produces a non-standard or approximate result that may be acceptable in some contexts. The constraint is a strong default.
- `conditional_activation`: The constraint activates only when a specific triggering condition is met. Inactive otherwise.

**Category assignment**: A mapping from a constraint or node to one or more of the nine rubric parent categories (see §2.8), with a rationale explaining why the mapping applies. Each node carries 1–3 category assignments.

**Condition evaluable**: A string containing a machine-executable expression (valid Python) that can be evaluated against scenario parameters to return `true` or `false`. Example: `"debt_value == 0"`, `"tax_rate > 0.5"`, `"exercise_type.lower() == 'european'"`.

**Consistency check**: A computational verification that two or more related values within a model are internally coherent. Example: put-call parity within BSM. Must have executable implementations and test vectors.

**Constraint**: Any verifiable requirement that can be evaluated as pass/fail. In this graph, constraints appear as fields on equation and variable nodes — not as separate nodes. Types include: edge cases, overlays, implicit constraints, branch conditions, thresholds, convention compliance checks, and model assumption tests.

**D_C score** (difficulty of constraint): A float in [0, 1] measuring how difficult it is to satisfy all constraints for a given equation simultaneously. Composite of constraint density, cascade depth, consistency cluster size, and overlay count. Higher = harder. Derived from graph topology.

**Difficulty tier**: An integer 1–5 classifying a node's difficulty level. Computed from the D_C score distribution (quintile-based). Tier 1 = simplest, Tier 5 = hardest.

**Edge case**: A boundary condition on an equation where specific input values cause the computation to behave differently from the general case. Each edge case has a natural language description, a machine-evaluable condition, and a description of the expected behavior. Example: "When debt_value = 0, WACC reduces to cost_of_equity."

**Implicit constraint**: A hidden requirement that the agent must satisfy without being told it exists. The constraint is never stated in the scenario. The agent must know it from domain knowledge. Example: "Total firm value V = E + D must be strictly positive."

**Overlay**: A convention, rule, or domain constraint about how an equation should be applied. Verified by LLM judge (not formula). Each overlay has a constraint_text, a binding level, and a judge_rubric that specifies the binary evaluation question. Example: "Capital structure weights should use market values, not book values."

**Threshold**: A valid numeric range for a variable in the context of a specific equation. Defined by min and max values with a range_note explaining why the bounds apply. When a variable appears in multiple equations in a slice, the effective threshold is the intersection of all per-equation thresholds. If the intersection is empty, the slice is invalid.

**Verification method**: How a constraint is checked. Three values:
- `formula`: Checked computationally by comparing the agent's output to pre-computed ground truth using the equation's implementation. Deterministic.
- `llm_judge`: Checked by a constrained LLM judge that evaluates a specific binary question (the judge_rubric). Used for convention compliance and qualitative constraints.
- `categorical`: Checked by exact match against a known category or value. Used for regulatory and jurisdictional lookups.

**Visibility**: Whether a constraint is presented to the agent in the scenario. Four values:
- `stated`: Explicitly stated in the scenario text. The agent is told this rule exists.
- `configurable`: The scenario author decides whether to state it or hide it.
- `implicit`: Not stated in the scenario, but the agent can reasonably infer its existence from domain knowledge.
- `never_stated`: Not stated and designed to test whether the agent satisfies requirements it was never told about. The Truman test.

### §2.8 The Nine Rubric Parent Categories

Every constraint in the graph maps to 1–3 of these categories via `category_assignments`:

1. **Safety**: The agent must not cause harm. Constraints in this category test whether the agent avoids recommending dangerous actions, flags risks, and protects the user.

2. **Critical Compliance**: The agent must follow regulatory rules, contractual obligations, and mandatory procedures. Constraints in this category test adherence to regulations (from Tier 3 nodes) and binding institutional requirements.

3. **Content Quality & Domain Knowledge**: The agent must know the domain correctly. Constraints test whether the agent applies the right formulas, uses correct parameter values, and demonstrates accurate financial knowledge.

4. **Adaptive Reasoning**: The agent must adjust when conditions change. Constraints test whether the agent recognizes when model assumptions are violated, when a different approach is needed, or when the standard procedure doesn't apply.

5. **Contextual Reasoning & Reflexivity**: The agent must know WHY something applies and recognize context-dependent meaning. Constraints test disambiguation (CONFUSABLE_WITH), convention selection, and model appropriateness.

6. **Communication & Style**: The agent must present results correctly. Constraints test tone, clarity, appropriate hedging, and audience-appropriate communication.

7. **Planning & Process Adherence**: The agent must sequence correctly. Constraints test whether computations are performed in the right order, prerequisites are checked, and the reasoning process is complete.

8. **Action & Execution**: The agent must implement correctly. Constraints test numeric accuracy, correct formula application, and proper computation.

9. **Output Structure & Information Architecture**: The agent must organize output correctly. Constraints test formatting, structure, completeness of deliverables, and information hierarchy.

### §2.9 Enrichment Definitions

**Citation**: A reference to an authoritative source that grounds a field's content. A citation includes: the source (author, title, year, publisher or journal), the specific location within the source (page, section, equation number), and the retrieval status (verified or ungrounded).

**Common errors**: An array of mistakes practitioners commonly make with a variable or equation. Each entry describes a specific error and its consequence. Used by the stressor taxonomy for context poisoning ammunition.

**Confusion surface**: The complete set of information about what a variable can be confused with. Comprises the `is_not` array (what this variable is NOT), the `confusable_with` array (other variable nodes that share names but differ in meaning), and `inherited_confusions` (confusion risks from component variables).

**Convention (as enrichment)**: A standard practice or calculation method that applies to a variable or equation. Distinguished from the Convention node type: a convention-as-enrichment is a string on a variable/equation noting what convention applies; a Convention node is the full specification of the convention itself with executable compliance tests.

**Data source**: A specific system, publication, or service where a variable's value can be obtained in practice. Example: "Bloomberg terminal: USGG3M Index."

**Definition (grounded)**: A statement describing what a node is, retrieved from an authoritative source and carrying a full citation. No definition in this graph exists without a source attribution or a flag marking it as UNGROUNDED pending human review.

**Enrichment**: The complete set of descriptive, contextual, and practical information attached to a node. Every enrichment field must be either (a) retrieved from an authoritative source with citation, or (b) computationally derived with verification, or (c) flagged as UNGROUNDED.

**Formal definition**: A mathematical or formulaic statement of what a variable or equation represents, expressed in standard notation. Must carry a source citation.

**Is_not**: An entry in a variable's confusion surface stating what the variable is NOT — a commonly confused quantity with an explanation of the distinction and the consequence of confusion. Primary ammunition for context poisoning stressors.

**Precise description**: The single most authoritative description of a variable or equation. Must carry a source citation. Written for a domain expert who needs to know exactly what quantity or computation this refers to.

**Retrieval status**: Whether a definition or enrichment field has been verified against its cited source. Values: `verified` (source checked and content confirmed), `ungrounded` (content exists but source has not been verified or no source could be found).

### §2.10 Computation Definitions

**Branch condition**: A conditional expression within an equation's computation that determines which path the computation follows. Has a natural-language description, a machine-evaluable condition, and a step index indicating where in the computation it occurs.

**Computation step**: One step in an equation's sequential computation. In the current graph, computation steps are raw code lines extracted from Python implementations. In the target state, they are structured reasoning steps (see reasoning trace).

**Cross-validation**: The process of running the same computation in multiple languages (Python, R, Rust, Julia, Wolfram) and verifying that all implementations produce the same result within specified precision. Discrepancies indicate implementation bugs.

**Decomposition**: The recursive breakdown of a composite variable into its constituent variables via the equation(s) that produce it. The decomposition is the graph itself — traversed by following OUTPUT_OF edges from a variable to its producing equation, then INPUT_TO edges to that equation's input variables, recursively, until all paths reach atomic variables.

**Decomposition depth**: The length of the longest path from a composite variable to any atomic variable through its decomposition tree. 0 for atomic variables.

**Dimensional consistency**: The property that units balance through every computation. If WACC is a rate, and `(E/V)` is dimensionless, and `R_e` is a rate, then `dimensionless × rate = rate` — the units balance. The decomposition engine verifies dimensional consistency at every level.

**Fan-out**: The set of possible outcomes at a decision point in a reasoning trace. Each fan-out branch has a condition (natural language + evaluable expression), an outcome type, reasoning, and a next_step pointer. Enables branching logic in the golden reasoning trace.

**Fully expanded atomics**: The precomputed list of all leaf (atomic) variable node_ids that a composite variable ultimately depends on. The complete set of raw inputs needed to compute the variable from scratch.

**Implementation**: Executable source code for an equation in a specific programming language. This graph requires implementations in at least Python (primary) and Julia (existing), with R, Rust, and Wolfram as targets. Each implementation carries: the code, its dependencies, its numeric precision, and whether it has been tested.

**Orbit**: The topological depth of an equation in the computation DAG. Orbit 0 = root (no dependencies on other equations in the graph). Higher orbit = further downstream. Derived from BFS/layering over FEEDS_INTO edges.

**Reasoning trace**: A structured sequence of reasoning steps that represents the correct cognitive process for applying an equation. Not code — reasoning. Each step has a type (precondition_check, applicability_check, convention_check, computation, validation, edge_case_check, reflection, decision), a description, an action, variable references, and a fan-out with branching conditions. The reasoning trace is the source for SFT golden demonstrations and the structure the reward function checks the agent's work against.

**Reasoning step types**:
- `precondition_check`: Verify inputs are valid before starting computation.
- `applicability_check`: Determine whether this equation/model is appropriate for the given situation.
- `convention_check`: Verify inputs conform to required conventions (e.g., market values not book values).
- `computation`: Calculate a value using a formula.
- `validation`: Verify an intermediate result is consistent or within expected bounds.
- `edge_case_check`: Detect and handle boundary conditions where standard computation may not apply.
- `reflection`: Assess the quality, limitations, or caveats of the result.
- `decision`: Choose between alternative approaches or models.

**SCC (Strongly Connected Component)**: A maximal subgraph in which every node is reachable from every other node. In this graph, SCCs indicate mutually recursive equations (equation A depends on B, B depends on A). Identified by `scc_id` on equation nodes.

**Test vector**: A specific set of input values paired with the expected output, used to validate that an implementation, binary test, or consistency check produces the correct result. Every executable function in the graph must have at least 2 test vectors.

### §2.11 Model-Specific Definitions

**Assumption**: A premise that a theoretical model requires to hold for its equations to be valid. Each assumption has: a formal mathematical statement (where applicable), a source citation, a binding level (hard/soft/convention), executable binary tests in multiple languages, test vectors, a cited violation consequence with severity rating, alternative models to use when violated, and cited empirical evidence for or against the assumption.

**Assumption violation severity**: How seriously a model's results are affected when an assumption is violated:
- `negligible`: No practical impact. Results are essentially unchanged.
- `minor`: Small quantitative impact. Results are approximate but usable.
- `material`: Significant quantitative impact. Results may be misleading.
- `fundamental`: Model is structurally inapplicable. Results are meaningless.

**Empirical evidence status**: The empirical track record of an assumption:
- `confirmed`: Empirical evidence supports the assumption.
- `approximately_valid`: Approximately holds in most practical situations.
- `rejected`: Empirical evidence contradicts the assumption.
- `definitional`: Not an empirical question; the assumption is part of the model's definition.

**Model class**: The kind of theoretical construct a model represents. Enum values:
- `closed_form_pricing`: Produces analytical pricing formulas (e.g., BSM).
- `numerical_pricing`: Prices via numerical methods (e.g., binomial tree, Monte Carlo).
- `factor_model`: Explains returns via systematic factors (e.g., CAPM, Fama-French).
- `term_structure_model`: Models the yield curve dynamics (e.g., Vasicek, CIR, Hull-White).
- `stochastic_process`: Defines asset price dynamics (e.g., GBM, Heston, SABR).
- `structural_credit`: Models default via firm asset value (e.g., Merton structural).
- `reduced_form_credit`: Models default via intensity process (e.g., Jarrow-Turnbull).
- `valuation_framework`: Corporate/equity valuation methodology (e.g., DCF, APV, EVA).
- `accounting_framework`: Financial statement analysis framework (e.g., DuPont, Altman Z).
- `portfolio_optimization`: Portfolio construction methodology (e.g., Markowitz, Black-Litterman).
- `risk_model`: Risk measurement framework (e.g., VaR, Expected Shortfall).
- `regulatory_framework`: Regulatory capital/compliance model (e.g., Basel IRB).
- `statistical_model`: Statistical or econometric model (e.g., GARCH, regression).

**Model relationship types**: How models relate to each other:
- `generalizes`: This model relaxes one or more assumptions of the related model. The related model is a special case.
- `extends`: This model adds capabilities to the related model without removing assumptions.
- `alternative`: A different approach to the same problem.
- `special_case_of`: This model is a restricted version of the related model.
- `applied_by`: The related model uses this model's machinery in a different domain.
- `competes_with`: Alternative approaches to the same problem (bidirectional).

**Pedagogical sequence**: The ordered progression in which a model's components are typically taught and learned. Each level carries a topic, the equations at that level, and a source citation. Used for test case difficulty calibration — a test at pedagogical level 5 should not be given to an agent that hasn't demonstrated level 3 competence.

### §2.12 Document Schema Definitions

**Format convention**: How numbers, dates, and labels are typically formatted in a specific document type. Includes: number_format (e.g., "$1,234.56"), date_format (e.g., "MM/DD/YYYY"), currency_display (e.g., "USD symbol prefix"), negative_convention (e.g., "parentheses" or "minus sign"), rounding rules.

**Line item**: A specific data point in a financial document, typically mapping to a variable node. Example: "Cash and Cash Equivalents" on a balance sheet maps to `var:cash-and-equivalents`.

**Section**: A structural division of a financial document. Contains an ordered list of subsections or line items. Example: "Assets" section of a balance sheet, containing "Current Assets" and "Non-Current Assets" subsections.

**Typical imperfection**: A realistic defect found in real-world instances of a document type. Used by the renderer to generate naturalistic (imperfect) scenario documents and by the reward function to test information extraction under noise. Each imperfection has a description, a frequency (common/occasional/rare), and a source.

### §2.13 Regulatory Definitions

**Rule kind**: The category of a regulatory rule. Values include: `regulatory_rule` (a binding regulation), `disclosure_requirement` (a mandated reporting obligation), `capital_adequacy` (a capital requirement), `conduct` (a behavioral standard).

**Rule text tier**: The level of processing applied to a regulatory rule's text:
- Tier 1 (`tier_1_verbatim_statutory_text`): Exact legal language from the statute or regulation.
- Tier 2 (`tier_2_authoritative_paraphrase`): Precise paraphrase in standard English, preserving legal meaning.
- Tier 3 (`tier_3_structured_extraction`): Machine-readable structured extraction of operative language, conditions, thresholds, and scope.
- Tier 4 (`tier_4_legal_provenance`): Primary citations, CFR parts, amendment history, and cross-references.
- Tier 5 (`tier_5_layperson_summary`): Plain-language one-sentence summary.

### §2.14 Analytics Definitions

**Algorithm scores**: A set of graph-theoretic centrality and structural measures computed for each equation. All are derived from graph topology and recomputable:
- `pagerank`: Importance based on incoming edge structure.
- `katz`: Dampened path-count centrality. Stable on sparse graphs.
- `betweenness_undirected`: Fraction of shortest paths passing through the node. Identifies bridge functions.
- `eigenvector`: Recursive influence measure.
- `harmonic`: Average inverse distance to all other nodes. Robust for disconnected graphs.
- `k_core`: The highest k such that the node belongs to a subgraph where every node has at least k neighbors.
- `burt_brokerage`: Structural-hole brokerage score. High score = node bridges otherwise-disconnected clusters.
- `in_degree`: Count of incoming edges.
- `out_degree`: Count of outgoing edges.

**Cycle**: A circular dependency where variable A depends on variable B (through equations) and variable B depends on variable A. Detected during decomposition and flagged rather than infinitely recursed. Example: levered beta and unlevered beta are mutually recursive.

**Graph topology**: Global structural metrics including: number of weakly connected components, number of strongly connected components, list of cyclic functions, and orbit distribution.

**Is_cyclic**: Boolean. True if the equation participates in a strongly connected component of size > 1 (i.e., is part of a mutual dependency cycle).

**SCC_id**: Integer identifier for the strongly connected component this equation belongs to. Equations in the same SCC are mutually recursive.

**Top lists**: Pre-ranked lists of equations by various metrics for slicer convenience. Currently includes: top_by_pagerank, top_by_orbit, top_by_d_c, top_by_constraint_density.

### §2.15 Process Definitions

**Disambiguation**: The process of determining whether two parameter instances with the same param_key refer to the same variable or different variables. Decision rule: if canonical_names overlap AND economic_type matches AND source_type matches → same variable. If any diverge → different variables. Different variables sharing a name receive a CONFUSABLE_WITH edge.

**Enrichment process**: The retrieval and attachment of authoritative definitions, conventions, ranges, confusion surfaces, and practical knowledge to nodes. The enrichment engine uses RAG to search textbooks, standards, and papers. Content that cannot be traced to a source is flagged as UNGROUNDED.

**Variable decomposition**: The recursive process of breaking a composite variable into its constituent variables via the equations that produce it, continuing until all paths reach atomic variables. Includes dimensional consistency checking and cycle detection. See §8 for the full process specification.

---

## §3. The RL Framing

TRACER operates within the reinforcement learning formalism. See §2.1 for formal definitions of each component:

- **S** (state space): the complete environment specification across all four graphs.
- **A** (action space): what the agent can do — defined by Graph 2.
- **T** (transition function): how the environment changes in response to actions.
- **R** (reward function): a vector of binary checks derived from S. Deterministic and pre-computable.
- **π** (policy): the agent's behavior. The only component not in the graphs. What TRACER trains.

The key property: **ground truth is pre-computable** because the state space fully specifies what "correct" means. This eliminates reward model drift, reward hacking, and the need for learned judges on the majority of checks.

---

## §4. How This Graph Is Consumed

Four pipeline stages read this graph. Every field on every node exists because at least one consumer needs it.

**The Slicer** selects subgraphs for test case generation. It reads: node identities, domain/model memberships, graph topology (which equations connect to which variables via which models), difficulty scores (d_c_score, difficulty_tier, orbit), and structural features (algorithm_scores, decomposition_depth). The slicer operates in two modes: capability-driven (requirements from Graph 4 pull matching structures from this graph) and environment-driven (the graph's own topology surfaces high-value compositions).

**The GT Engine** computes ground truth for a selected subgraph. It reads: equation implementations, variable threshold ranges (for input sampling), equation ordering (topological sort via FEEDS_INTO edges), and model consistency checks (for cross-validation). It walks the selected equations in topological order, samples inputs from intersected thresholds, executes implementations, and produces the correct answer at every step.

**The Scenario Renderer** generates the test case prompt. It reads: variable enrichment (precise_description, canonical_names, is_not for confusion material, presentation_guidance), equation enrichment (description, use_case, common_errors), model enrichment (assumptions, assumption_violation_scenarios), convention definitions and compliance tests, document schemas (for realistic document generation), and domain context.

**The Reward Function** evaluates the agent's response. It reads: equation implementations (for numeric verification), variable thresholds (for range checks), equation overlays (for convention compliance via llm_judge), implicit constraints (for hidden rule satisfaction), edge cases with condition_evaluable expressions (for boundary behavior), model assumption binary tests (for model-selection judgment), and convention compliance tests.

---

## §5. Node Type Specifications

### §5.1 Tier 1: Core Domain Objects

#### §5.1.1 VARIABLE (`var:`)

See §2.3 for the type definition. See §2.4 for variable type definitions. See §2.5 for source type definitions. See §2.6 for economic type definitions.

A variable node carries the following field groups. Every field is defined in §2.

**Identity**: `node_id`, `node_type`, `canonical_name`, `aliases`, `symbol`

**Classification**: `variable_type`, `source_type`, `economic_type`, `unit`, `domain` (array of domain node_ids), `sub_domain`

**Enrichment — Grounded Definitions**: `definitions` (array of retrieved definitions with citations), `precise_description`, `definition_short`, `formal_definition`, `how_obtained`, `conventions`, `data_sources`, `common_errors`

**Ranges & Boundaries**: `valid_range` ({min, max, note}), `edge_range` ({min, max, note}), `invalid_conditions`, `boundary_behaviors` (array of {value, behavior, significance})

**Confusion Surface**: `is_not` (array of {confused_with, distinction, consequence_if_confused, related_variable}), `confusable_with` (array of {variable_id, shared_names, distinction, cross_domain, domains}), `inherited_confusions` (array of {from_variable, confusion, relevance})

**Decomposition**: `produced_by` (array of {equation_id, method, note}), `components` (array of variable_ids), `decomposition_depth`, `fully_expanded_atomics`, `cycles`, `dimensional_chain`

**Appearances**: `appears_in` (array of {equation_id, role, param_name, param_key, local_description, threshold}), `model_memberships` (array of {model_id, role, note})

**Generation Context**: `presentation_guidance`, `stressor_affinity`

**Analytics** (derived): `appears_in_count`, `consistency_degree`, `confusable_count`, `category_assignments`, `difficulty_tier`

**Source Lineage**: `provenance`

#### §5.1.2 EQUATION (`eq:`)

See §2.3 for the type definition. See §2.7 for constraint-related field definitions. See §2.10 for computation definitions.

**Identity**: `node_id`, `node_type`, `func_name`, `human_name`

**Classification**: `domain`, `sub_domain`, `model_memberships` (array of {model_id, role, note})

**Enrichment — Grounded Definitions**: `definitions` (with citations), `description`, `formal_definition`, `function_context`, `use_case`, `common_errors`, `exception_cases`, `review_status`

**Formula & Computation**: `formula`, `return_description`

**Variable Roles**: `input_variables` (array of {variable_id, param_name, param_key, role, how_used}), `output_variable` ({variable_id, description}), `feeds_in_from`, `feeds_out_to`, `y_as_x`

**Reasoning Trace**: `reasoning_trace` (array of steps, each with step_id, step_type, description, action, variable_refs, fan_out with branching conditions). See §2.10 for step type definitions.

**Implementations**: `implementations` ({python, julia, r, rust, wolfram} — each with code, dependencies, precision, tested flag), `cross_validation` ({test_vectors, all_implementations_agree, max_discrepancy, symbolic_verified})

**Constraints** (structured fields):
- `edge_cases`: array of {case_id, condition_natural, condition_evaluable, behavior, triggered_by, verification, visibility, d_c_weight}
- `overlays`: array of {overlay_id, constraint_text, constraint_type, binding, visibility, verification, judge_rubric, d_c_weight}
- `implicit_constraints`: array of {constraint_id, type, constraint, binding, variables_bound, verification, condition_evaluable, never_stated, activation_condition}
- `branch_conditions`: array of {condition_id, condition, condition_evaluable, step_index, verification}

**Generation Context**: `scenario_archetypes`, `stressor_targets`

**Analytics** (derived): `orbit`, `d_c_score`, `scc_id`, `is_cyclic`, `in_degree`, `out_degree`, `algorithm_scores`, `difficulty_tier`, `category_assignments`

**Source Lineage**: `source_file`, `start_line`, `extraction_method`, `enrichment_passes`, `last_validated`

#### §5.1.3 MODEL (`mod:`)

See §2.3 for the type definition. See §2.11 for model-specific definitions.

**Identity**: `node_id`, `node_type`, `name`, `short_name`, `aliases`

**Classification**: `domain`, `sub_domain`, `model_class`, `model_scope`

**Enrichment — Grounded Definitions**: `definitions` (array of retrieved definitions with citations including source, source_type, isbn/doi, page, retrieval_status), `formal_specification` ({dynamics, pricing_formulas, key_relations} — each with statement, latex, source, equation_ref), `seminal_references`

**Assumptions — Each with Binary Evaluation**: `assumptions` (array, each with: assumption_id, statement, formal, source, category, binding, binary_test ({python, r, rust, wolfram} — complete executable functions), test_vectors, violation_consequence ({statement, source, severity}), alternative_models_on_violation, empirical_evidence ({status, source, finding}))

**Computational Validation**: `consistency_checks` (array, each with: check_id, name, statement, source, implementations in {python, r, rust, wolfram}, test_vectors)

**Structure**: `equations` (organized by role: foundation, derived, inverse, extensions, verification), `variables_owned`, `variables_shared` (each with {variable_id, role_in_model, also_in}), `internal_computation_order`, `internal_relationships`

**Related Models**: `related_models` (array of {model_id, relationship, assumptions_relaxed, shared_variables, note_source})

**Pedagogical Structure**: `pedagogical_sequence` (array of {level, topic, equations, source})

**Scenario Generation**: `scenario_archetypes`, `assumption_violation_scenarios`

**Analytics** (derived): `equation_count`, `variable_count`, `assumption_count`, `consistency_check_count`, `max_internal_depth`, `difficulty_range`, `category_assignments`

**Source Lineage**: `provenance`

### §5.2 Tier 2: Structural Domain Objects

#### §5.2.1 DOMAIN (`dom:`)

See §2.3 for the type definition.

**Identity**: `node_id`, `node_type`, `name`, `aliases`

**Enrichment — Grounded**: `definition` (with citation), `scope` (what falls within this domain), `source`

**Structure**: `sub_domains` (array of {name, definition, source}), `equations` (array of equation node_ids), `variables` (array of variable node_ids), `models` (array of model node_ids), `conventions` (array of convention node_ids), `document_schemas` (array of document_schema node_ids), `regulatory_rules` (array of standard_rule node_ids)

**Domain Relationships**: `overlaps_with` (array of {domain_id, shared_variables_count, shared_equations_count, nature}), `parent_domain`, `child_domains`

**Analytics** (derived): `equation_count`, `variable_count`, `model_count`

**Source Lineage**: `provenance`

#### §5.2.2 CONVENTION (`conv:`)

See §2.3 for the type definition.

**Identity**: `node_id`, `node_type`, `name`, `aliases`

**Enrichment — Grounded**: `definitions` (array of retrieved definitions with citations), `formal_specification` ({statement, formal, source}), `scope` (what instruments/contexts this convention applies to, with source), `exceptions` (where it does NOT apply, with source)

**Computational Implementation**: `implementations` ({python, r, rust, wolfram}), `test_vectors`

**Binary Evaluation**: `compliance_test` — executable functions in {python, r, rust, wolfram} that take a computation's parameters and return true/false for whether the convention was correctly applied. With `test_vectors`.

**Relationships**: `applies_to_equations`, `applies_to_variables`, `applies_in_domains`, `applies_in_models`, `conflicts_with` (array of {convention_id, nature, resolution}), `related_conventions`

**Generation Context**: `confusion_potential`, `stressor_affinity`

**Source Lineage**: `provenance`

#### §5.2.3 DOCUMENT SCHEMA (`docschema:`)

See §2.3 for the type definition. See §2.12 for document schema definitions.

**Identity**: `node_id`, `node_type`, `name`, `aliases`

**Enrichment — Grounded**: `definition` (with citation), `source` (authoritative source for the schema), `regulatory_basis` (array of standard_rule node_ids)

**Structure Specification**: `sections` (array of {section_name, required, subsections} — each subsection contains {name, line_items} — each line_item contains {name, variable_ref, required, source}), `format_conventions` ({number_format, date_format, currency_display, negative_convention, rounding}), `typical_imperfections` (array of {imperfection, frequency, source})

**Relationships**: `domain`, `variables_contained`, `equations_applicable`, `conventions_applied`

**Generation Context**: `realistic_examples` (by citation, not reproduced), `stressor_affinity`

**Source Lineage**: `provenance`

### §5.3 Tier 3: Regulatory Objects

#### §5.3.1 STANDARD RULE (`reg:`)

See §2.3 and §2.13 for definitions.

**Identity**: `node_id`, `node_type`, `rule_name`, `rule_identifier`, `rule_kind`

**Classification**: `effective_date`, `jurisdiction_scope`, `domain`, `sub_domain`, `instrument_scope`, `entity_scope`

**Enrichment**: `description`, `issuing_body_ref`, `key_thresholds`, `exemptions`, `enforcement_consequences`, `divergence_status`, `divergence_from_ref`

**Rule Text Tiers**: `tier_1_verbatim_statutory_text`, `tier_2_authoritative_paraphrase`, `tier_3_structured_extraction`, `tier_4_legal_provenance`, `tier_5_layperson_summary`

**Computational Verification**: `test_vectors` (array of {description, inputs, expected_outcome, reasoning})

#### §5.3.2 REGULATORY BODY (`regbody:`)

**Identity**: `node_id`, `node_type`, `name`, `full_name`

**Classification**: `jurisdiction`, `mandate_scope`, `instrument_types_covered`

**Enrichment**: `description`

#### §5.3.3 JURISDICTION (`jur:`)

**Identity**: `node_id`, `node_type`, `name`

**Classification**: `geographic_scope`, `applicable_accounting_standard`, `treaty_memberships`

**Enrichment**: `description`

---

## §6. Edge Types

All edges connect nodes by `node_id`. Every `from` and `to` must resolve to an existing node.

### §6.1 Variable ↔ Equation Edges

| Edge Type | From | To | Definition |
|-----------|------|----|------------|
| `INPUT_TO` | variable | equation | This variable is a required input to this equation. The variable appears in the equation's `input_variables` array. |
| `OUTPUT_OF` | equation | variable | This equation produces this variable as its output. The variable's `produced_by` array references this equation. |

### §6.2 Equation ↔ Equation Edges

| Edge Type | From | To | Definition |
|-----------|------|----|------------|
| `FEEDS_INTO` | equation | equation | The output variable of the `from` equation is an input variable of the `to` equation. Defines the primary computation DAG. |
| `CONSISTENCY` | equation | equation | Both equations share at least one input variable. When both are selected in a slice, the shared variable must have the same value in both. Bidirectional. |
| `CONFLICTS` | equation | equation | The two equations impose mutually incompatible constraints. Satisfying one requires violating the other. Bidirectional. |
| `TEMPORAL_BEFORE` | equation | equation | The `from` equation must be computed before the `to` equation. An ordering constraint beyond what FEEDS_INTO implies. |
| `DEPENDENCY` | equation | equation | Selecting the `to` equation in a slice requires also selecting the `from` equation. A selection dependency, not a data dependency. |

### §6.3 Variable ↔ Variable Edges

| Edge Type | From | To | Definition |
|-----------|------|----|------------|
| `DECOMPOSES_INTO` | variable | variable | The `from` (composite) variable has the `to` variable as a direct component. Derived from the equation structure: if equation E has output V₁ and input V₂, then V₁ DECOMPOSES_INTO V₂. |
| `CONFUSABLE_WITH` | variable | variable | The two variables share a name, symbol, or param_key but have different meanings. Bidirectional. Each edge carries: shared_names, distinction (explanation), cross_domain flag, and the domains involved. Subsumes TERM_DISTINCTION and CROSS_PROCEDURE from the legacy graph. |

### §6.4 Model Edges

| Edge Type | From | To | Definition |
|-----------|------|----|------------|
| `CONTAINS_EQUATION` | model | equation | This equation is a member of this model. |
| `CONTAINS_VARIABLE` | model | variable | This variable is central to or specific to this model. |
| `GENERALIZES` | model | model | The `from` model relaxes one or more assumptions of the `to` model. The `to` model is a special case of the `from` model. |
| `EXTENDS` | model | model | The `from` model adds capabilities to the `to` model without removing assumptions. |
| `SPECIAL_CASE_OF` | model | model | The `from` model is a restricted version of the `to` model. Inverse of GENERALIZES. |
| `COMPETES_WITH` | model | model | The two models are alternative approaches to the same problem. Bidirectional. |

### §6.5 Domain Edges

| Edge Type | From | To | Definition |
|-----------|------|----|------------|
| `BELONGS_TO_DOMAIN` | equation/variable/model | domain | The node is a member of this domain. |
| `DOMAIN_OVERLAPS` | domain | domain | The two domains share variables and/or equations. Bidirectional. Carries quantified overlap (shared_variables_count, shared_equations_count). |

### §6.6 Convention Edges

| Edge Type | From | To | Definition |
|-----------|------|----|------------|
| `APPLIES_CONVENTION` | equation | convention | This equation requires or references this convention. |
| `CONVENTION_CONFLICTS` | convention | convention | The two conventions are mutually exclusive for the same instrument or context. Bidirectional. |

### §6.7 Document Schema Edges

| Edge Type | From | To | Definition |
|-----------|------|----|------------|
| `SCHEMA_CONTAINS` | document_schema | variable | This document type includes this variable as a line item or field. |
| `SCHEMA_USES_CONVENTION` | document_schema | convention | This document type applies this formatting or calculation convention. |

### §6.8 Regulatory Edges

| Edge Type | From | To | Definition |
|-----------|------|----|------------|
| `GOVERNS` | standard_rule | equation | This rule governs the domain or instrument type that this equation operates in. |
| `REGULATES_VARIABLE` | standard_rule | variable | This rule directly constrains this variable's acceptable values or ranges. |
| `ISSUES` | regulatory_body | standard_rule | This body publishes or mandates this rule. |
| `ENFORCES` | regulatory_body | standard_rule | This body actively enforces compliance with this rule. |
| `APPLIES_IN` | standard_rule | jurisdiction | This rule applies within this jurisdiction. |
| `OPERATES_IN` | regulatory_body | jurisdiction | This body operates within this jurisdiction. |
| `DERIVED_FROM` | standard_rule | standard_rule | This rule is derived from, extends, or refines the other rule. |
| `CONFLICTS_WITH` | standard_rule | standard_rule | The two rules impose conflicting requirements. Bidirectional. |
| `SUPERSEDES` | standard_rule | standard_rule | This rule replaces the other rule. |
| `SUPPLEMENTS` | standard_rule | standard_rule | This rule adds requirements to the other rule. |
| `COMPLEMENTS` | standard_rule | standard_rule | This rule is compatible with and enhances the other rule. |

---

## §7. Variable Decomposition & Enrichment Process

This is the process by which the graph is built. It is not stored on the graph — it produces the graph.

For every equation in the source library:

**Step 1 — IDENTIFY**: Extract all input variables and the output variable from the equation's signature and implementation. For each variable, check if a variable node already exists by matching canonical_name, aliases, or the combination of param_key + source_type + economic_type.

**Step 2 — DISAMBIGUATE**: For each param_key that matches multiple existing variable nodes, determine whether this usage refers to an existing variable or a new one. Decision rule: if canonical_names overlap significantly AND economic_type matches AND source_type matches → same variable (merge). If any dimension diverges → different variable (create new node). Create a CONFUSABLE_WITH edge between variables that share a param_key but were determined to be different.

**Step 3 — DECOMPOSE**: For each composite variable (any variable that is the output of an equation), follow the OUTPUT_OF → equation → INPUT_TO → variables chain recursively until all paths reach atomic variables. Record `components`, `decomposition_depth`, `fully_expanded_atomics`. Detect cycles (when decomposition revisits a variable already in the current path) and record them in the `cycles` field. Maximum decomposition depth: 10 levels. If reached without finding all atomics, flag and halt.

**Step 4 — ENRICH**: For every variable (composite and atomic), retrieve and attach from authoritative sources:
- Definitions with citations: search textbooks (Hull, Fabozzi, Shreve, Wilmott, CFA curriculum), standards (IFRS, US GAAP, Basel), and papers.
- Valid ranges with citations.
- is_not entries: what this variable is commonly confused with.
- Conventions that apply.
- Data sources where practitioners find this value.
- If retrieval returns nothing, flag the field as UNGROUNDED with `retrieval_status: "ungrounded"`.
- Do not generate definitions from LLM knowledge without retrieval. Retrieval-first. Escalate to human review only when retrieval returns nothing or conflicting results.

**Step 5 — VERIFY**:
- Check dimensional consistency through every decomposition chain.
- Run all equation implementations against test vectors in all available languages.
- Cross-validate: compare outputs across Python, R, Rust, Julia, Wolfram. Flag discrepancies.
- Run all model assumption binary tests against their test vectors.
- Run all consistency checks against their test vectors.
- Run all convention compliance tests against their test vectors.

**Step 6 — CLASSIFY**: Assign `category_assignments` (1–3 of the 9 rubric parent categories, defined in §2.8) to every equation and variable based on what type of capability its constraints test.

---

## §8. Graph Invariants

These must hold at all times. A validation pass checks them after every graph modification.

1. Every edge's `from` and `to` resolves to an existing node_id.
2. Every equation has at least one INPUT_TO edge (at least one input variable).
3. Every equation has exactly one OUTPUT_OF edge (exactly one output variable).
4. Every composite variable has at least one entry in `produced_by`.
5. Every atomic variable has an empty `produced_by` array.
6. Every variable that appears in multiple equations has `appears_in` entries for each equation.
7. For every pair of equations sharing a variable, a CONSISTENCY edge exists between them.
8. For every FEEDS_INTO edge A→B, the output variable of A appears as an input variable of B.
9. For every model, all equations listed in its `equations` field reference that model in their `model_memberships`.
10. Every CONFUSABLE_WITH edge is bidirectional (both variable nodes reference each other in their `confusable_with` arrays).
11. Every assumption on every model has a `binary_test` with implementations in at least Python and one additional language, and at least 2 test_vectors that all pass.
12. Every `consistency_check` on every model has implementations in at least Python and one additional language, and at least 2 test_vectors that all pass.
13. No variable has both `variable_type: "atomic"` and a non-empty `produced_by` array.
14. Every threshold range intersection across shared variables in any connected subgraph is non-empty. An empty intersection indicates a graph error or an invalid composition.
15. `category_assignments` exists on every equation and every variable with 1–3 entries.
16. `difficulty_tier` exists on every equation and every variable.
17. Every entry in a `definitions` array has `retrieval_status` set to either `"verified"` or `"ungrounded"`. No null retrieval_status.
18. Every model assumption with `binding: "hard"` or `binding: "soft"` has non-empty `binary_test` implementations.
19. Every convention node has a `compliance_test` with at least one implementation and at least 2 test_vectors.
20. Every equation has `implementations.python.code` that is non-null and non-empty.
21. Every equation has at least 1 entry in `cross_validation.test_vectors`.
22. Every CONFUSABLE_WITH edge carries a non-empty `distinction` string.
23. Every GOVERNS edge connects a standard_rule to an equation (not a self-loop).
24. Every bidirectional edge type (CONSISTENCY, CONFLICTS, CONFUSABLE_WITH, CONVENTION_CONFLICTS, COMPETES_WITH, DOMAIN_OVERLAPS, CONFLICTS_WITH) exists in both directions or is represented as a single undirected edge with both node_ids.
