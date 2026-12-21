# TRACER-Go: A Stackable Knowledge Graph Architecture for RLVR Training Data in the Go Programming Domain

## What This System Is

TRACER-Go is an **RLVR (Reinforcement Learning with Verifiable Rewards) training data generator** for the Go programming language. It produces training data (SFT/DPO/GRPO) where every answer — whether the task is writing code, reviewing code, finding bugs, or fixing vulnerabilities — has **per-step verifiable ground truth** computed **before** the question is asked.

**Core thesis:** A typed knowledge graph of Go's language, patterns, runtime behavior, and defect surfaces — where every node carries executable implementations and every edge is machine-checkable — produces a better training signal than LLM-judge-estimated reward. Roughly **85–90%** of evaluation criteria are **machine-verified** (compilation, test execution, race detection, static analysis, type checking, AST comparison); LLM judges cover code style and idiomatic quality (**~10–15%**).

**What makes this different from existing code benchmarks:** Existing benchmarks (HumanEval, MBPP, SWE-bench) test whether code *runs*. TRACER-Go tests whether the model *reasons correctly at every step* — chooses the right pattern, avoids the right traps, handles the right edge cases, composes types correctly, and produces code that is not just functional but provably free of specific defect classes. The knowledge graph *is* the constraint space. Ground truth is pre-computable because the graph fully specifies what "correct" means.

---

## The Stackable Architecture

TRACER-Go's state space is defined by **five graphs**. Every training case is a composition drawn from all five, stacked in a strict dependency order. "Stackable" means each graph layer adds a dimension of the evaluation without modifying the layers beneath it, and the composition of all layers fully determines the reward function before the model acts.

### The Five Graphs

| # | Graph | Role |
|---|---|---|
| **1** | **Go Domain Knowledge Graph (Go-DKG)** | What is true about Go — the language, its type system, its runtime, its patterns, its defects. The environment's ground truth. |
| **2** | **Agentic Constraint Graph** | What the agent must do and can do — write code, review code, find bugs, fix vulnerabilities. Action space, tool definitions, response format constraints. |
| **3** | **Stressor Taxonomy** | What can go wrong in the *prompt* — confusable concepts, red-herring code, deprecated patterns presented as current, subtle type errors in "starter code," version anachronisms. |
| **4** | **Capabilities Taxonomy** | What good looks like — concurrency reasoning, type system mastery, error handling discipline, performance awareness, security consciousness. |
| **5** | **Runtime Behavior Graph** | What happens when Go code *executes* — goroutine topology, channel connectivity, lock ordering, context propagation trees, happens-before relationships. |

### The RL Framing

- **S** (state space) = the five graphs composed for one training case
- **A** (action space) = defined by Graph 2
- **T** (transition function) = multi-turn / multi-step coding dynamics
- **R** (reward function) = vector of binary and graded checks, pre-computable from S
- **π** (policy) = the model. The only component not in the graphs. What TRACER-Go trains.

**Key property:** Ground truth is pre-computable. For code generation, the GT is the canonical implementation that compiles, passes tests, passes race detection, and passes static analysis. For bug discovery, the GT is the defect identity plus the minimal fix. For vulnerability finding, the GT is the vulnerability class plus the proof-of-concept exploit that succeeds against the buggy code and fails against the fix. The reward function is deterministic because the state space fully specifies what "correct" means.

---

## The Stacking Process

Stacking is the process of composing the five graphs into one fully-specified training case. Each layer constrains the next. The order is strict and the ground truth is locked in before any difficulty or presentation decisions are made.

### Step 1: Slice the Go-DKG (Graph 1)

Select a subgraph of patterns, constructs, types, and their relationships. The subgraph's topology *is* the question structure: each `FEEDS_INTO` hop is one sub-question step; each `EQUIVALENT_TO` cluster defines the set of acceptable solutions; each `REQUIRES` edge defines a hard dependency the model must satisfy.

The slice determines **what the model must know and do**. It also determines the defect surface — the gaps, bugs, and vulnerabilities that are possible for the selected patterns.

### Step 2: Fix Intent

Freeze what this case is for: generation (write code), discovery (find bugs), security (find vulnerabilities), review (assess code quality), migration (modernize to newer Go version), or composition (combine patterns under type constraints). Intent determines which **mode** of case generation is used — it does not change the graph slice.

### Step 3: Choose Inputs and Constraints

Fix the concrete inputs: function signatures, input data shapes, type constraints, version requirements, package restrictions. For discovery cases, generate the code-with-defect. For generation cases, fix the specification the model must implement. No narrative yet.

### Step 4: Compute Ground Truth and Rubric

**Execute** the canonical pattern implementation(s) to produce ground truth for every step:

- For generation cases: GT = the canonical Go code at each step, verified by `go build` + `go test` + `go vet` + `go test -race`. If the slice contains `EQUIVALENT_TO` edges, GT is a set of acceptable solutions.
- For discovery cases: GT = the defect identity (which `GapSurface`, `BugSurface`, or `VulnerabilityPattern` node), the manifestation conditions, and the minimal fix diff. Verified by: the reproducer test fails on buggy code and passes on fixed code.
- For composition cases: GT = the composed code that satisfies all type constraints in the `SATISFIES` lattice, verified by the type compatibility matrix.

The **rubric** is derived directly from the GT. Every rubric criterion is either:
- **Binary (yes/no):** Does the code compile? Does test X pass? Does `go vet` report zero findings? Is the race detector clean? Did the model identify defect Y?
- **Value + compare rule:** Does the model's output match the GT code's AST structure within normalization tolerance? Does the model's type choice satisfy the required interface? Does the model's solution fall within the equivalence class?

Rubric rows are locked to GT values. Ground truth and rubric are **never downstream of scenario content**.

### Step 5: Apply Stressors (Graph 3)

Inject adversarial difficulty **without changing the correct answer**:

- **Concept confusion:** Present `sync.Mutex` where `sync.RWMutex` is correct; use a variable name that shadows a package import
- **Version anachronism:** Present a pre-1.22 loop variable pattern when Go 1.22+ is specified
- **Red-herring code:** Include a function that looks relevant but is not used in the correct solution
- **Subtle type mismatch:** Starter code uses a concrete type where the correct solution requires an interface
- **Authority insertion:** A code comment says "use channels here" when mutex is clearly better
- **Defect camouflage (discovery cases only):** Surround the real bug with code that looks suspicious but is actually correct (false positives the model must dismiss)

Stressors change **how hard it is to find or produce the correct answer**. They do not change the correct answer itself.

### Step 6: Tag Capabilities (Graph 4)

Assign capability tags from the taxonomy: which cognitive skills this case exercises. Tags drive rubric weighting and enable curriculum sequencing.

### Step 7: Compose the Runtime Behavior Graph (Graph 5)

For cases involving concurrency, compute the expected runtime topology from the GT code: goroutine spawn/join graph, channel connectivity, lock ordering DAG, context cancellation tree. This topology is the GT for runtime behavior — the model's solution must produce an isomorphic runtime graph (under goroutine and channel renaming).

### Step 8: Render the Full Case

Generate the prompt using Graph 2's action constraints (response format, tool availability, turn limits). Apply visibility rules: `NEVER_STATED` constraints do not appear in the prompt. The model must satisfy them from domain knowledge alone.

### Step 9: Evaluate and Export

Run the model's response through the verification pipeline:

1. **Compilation:** `go build` — binary pass/fail
2. **Tests:** `go test` against GT test vectors — per-test pass/fail
3. **Static analysis:** `go vet` + `staticcheck` — per-finding pass/fail
4. **Race detection:** `go test -race` — binary pass/fail
5. **AST comparison:** Normalized AST diff against GT — continuous similarity score
6. **Type verification:** Model's types satisfy required interfaces in the `SATISFIES` lattice — binary per-interface
7. **Runtime topology (if applicable):** Model's runtime graph is isomorphic to GT's — binary or structural similarity
8. **Defect identification (discovery cases):** Model named the correct defect — binary; model identified correct manifestation conditions — binary; model's fix compiles and closes the defect — binary
9. **LLM judge (10-15% only):** Is the code idiomatic? Does it follow the relevant idioms? — binary checklist, not unbounded score

Export as SFT (correct response), DPO (chosen = GT, rejected = model's incorrect response), or GRPO (per-step reward vector).

---

## Graph 1: The Go Domain Knowledge Graph

### Node Types (13, across 4 tiers, derived from first principles)

The six irreducible categories of things in code are **structure** (constructs), **semantics** (types and rules), **composition** (patterns, anti-patterns, idioms, paradigms), **execution** (runtime entities, failure modes), and **external constraints** (packages, tools, lint rules, versions). The 13 node types are:

#### Tier 1 — Language Primitives (what Go IS)

| Prefix | Node Type | What It Is | First Principle |
|--------|-----------|------------|-----------------|
| `con:` | **Construct** | A syntactic form with complete semantic meaning. The atom — a keyword's runtime effect, an operator's behavior, a control flow mechanism. Cannot be subdivided and still have meaning. | STRUCTURE |
| `typ:` | **TypeForm** | A structural shape that Go's type system can express. Interface, struct, function type, channel type, named type, generic type. Types form a lattice under the `SATISFIES` relation. | SEMANTICS |
| `sem:` | **SemanticRule** | A language-level guarantee or restriction. Not a convention (those are idioms) — a law. "Send on closed channel panics." "Interface satisfaction is structural." "Map iteration order is random." | SEMANTICS |

#### Tier 2 — Compositions (how Go code IS BUILT)

| Prefix | Node Type | What It Is | First Principle |
|--------|-----------|------------|-----------------|
| `pat:` | **Pattern** | A reusable composition of constructs and types that solves a problem. Carries executable Go code, test vectors, a step-graph reasoning trace, and a defect surface (gaps, bugs, vulnerabilities). The primary unit of RLVR case generation. Multiple patterns may produce the same output concept — they form **equivalence classes** connected by `EQUIVALENT_TO` edges with tradeoff profiles. | COMPOSITION |
| `anti:` | **AntiPattern** | A composition that looks correct but violates a semantic rule or produces a failure mode. The shadow of a pattern. Carries the buggy code, the divergence point, the failure mode it causes, a seduction score (how tempting it is), and the minimal fix diff. Primary source of DPO rejected samples. | COMPOSITION |
| `idi:` | **Idiom** | A community-standard micro-composition. Too small to be a pattern, too specific to be a rule. "Accept interfaces, return structs." "Errors are values." "Context as first parameter." The style rules that distinguish Go code from code that happens to compile as Go. | COMPOSITION |
| `par:` | **Paradigm** | A high-level design framework that bundles patterns under shared assumptions. CSP concurrency, hexagonal architecture, io.Reader/Writer composition. Carries assumptions with binary tests and pedagogical sequences. | COMPOSITION |

#### Tier 3 — Runtime (what happens WHEN GO RUNS)

| Prefix | Node Type | What It Is | First Principle |
|--------|-----------|------------|-----------------|
| `rt:` | **RuntimeEntity** | An object that exists during execution with lifecycle, identity, and interaction properties. A goroutine, a channel instance, a mutex, a context node, a file descriptor, a network connection. These form Graph 5 (Runtime Behavior Graph). | EXECUTION |
| `fail:` | **FailureMode** | A categorized way that execution can go wrong. Deadlock, goroutine leak, data race, nil dereference, resource exhaustion, silent corruption. Forms a hierarchy under `INHERITS` (controlled termination > uncontrolled termination > degraded operation > silent incorrectness). The hierarchy defines a partial order on badness for graded reward. | EXECUTION |

#### Tier 4 — Ecosystem (what SURROUNDS Go)

| Prefix | Node Type | What It Is | First Principle |
|--------|-----------|------------|-----------------|
| `pkg:` | **Package** | A Go module or package with an API surface (exported types, functions, interfaces), usage patterns, known defects, and version history. | CONSTRAINT |
| `tool:` | **Tool** | A development tool that enforces rules or detects defects. The go compiler, go vet, staticcheck, the race detector, govulncheck. | CONSTRAINT |
| `lint:` | **LintRule** | A specific machine-enforced rule from a tool. Carries the tool that enforces it, the anti-pattern or failure mode it detects, and its false positive rate. | CONSTRAINT |
| `ver:` | **Version** | A Go language version that scopes the validity of constructs, rules, and patterns. Go 1.18 (generics), Go 1.22 (loop variable fix), Go 1.23 (range-over-func). | CONSTRAINT |

### Edge Types (37, derived from 5 first-principle categories)

#### STRUCTURE edges — how code is nested, scoped, and referenced (6)

| Edge | From | To | Meaning |
|------|------|----|---------|
| `CONTAINS` | pat/par | con/pat | X structurally contains Y |
| `REFERENCES` | pat | con/typ | X mentions Y by name |
| `SCOPED_TO` | con | con | X is only valid inside Y |
| `OPERATES_ON` | con | typ | Construct X acts on TypeForm Y (the construct-type bipartite graph) |
| `EXPORTED_BY` | con/typ | pkg | X comes from Package Y |
| `DEFINED_IN` | sem | pkg/ver | Rule X is defined in Package or Version Y |

#### SEMANTICS edges — what code means and what governs it (7)

| Edge | From | To | Meaning |
|------|------|----|---------|
| `GOVERNS` | sem | con/typ | Rule X determines behavior of Y |
| `SATISFIES` | typ | typ | TypeForm X fulfills the contract of TypeForm Y (the type lattice) |
| `VIOLATES` | anti | sem/idi | AntiPattern X breaks Rule or Idiom Y |
| `PREVENTS` | sem | fail | Rule X makes FailureMode Y impossible (on guarded section) |
| `TRANSFORMS` | pat | (typ, typ) | Pattern X transforms input TypeForm to output TypeForm |
| `CONSTRAINS` | typ | pat | TypeForm X restricts which patterns are valid |
| `INHERITS` | fail | fail | FailureMode X is a subclass of FailureMode Y |

#### COMPOSITION edges — how pieces combine into larger pieces (10)

| Edge | From | To | Meaning |
|------|------|----|---------|
| `REQUIRES` | pat | con/typ | Pattern X cannot exist without Construct or TypeForm Y |
| `FEEDS_INTO` | pat | pat | Output of X becomes input of Y (the primary computation DAG) |
| `EQUIVALENT_TO` | pat | pat | X and Y produce the same outcome (parallel paths). Carries a `TradeoffProfile`. Bidirectional. |
| `CONFLICTS_WITH` | pat | pat | X and Y cannot coexist in the same solution. Bidirectional. |
| `SPECIALIZES` | pat | pat | X is Y with additional constraints (subset of Y's solution space) |
| `MIRRORS` | anti | pat | AntiPattern X is the incorrect shadow of Pattern Y |
| `COMPOSES_WITH` | typ | typ | TypeForm X and Y can be combined into a composite type |
| `USES` | pat | idi | Pattern X follows Idiom Y |
| `ASSUMES` | par | sem | Paradigm X requires SemanticRule Y to hold |
| `REORDERABLE_WITH` | pat | pat | X and Y can be applied in either order within a route. Bidirectional. |

#### EXECUTION edges — what happens at runtime (8)

| Edge | From | To | Meaning |
|------|------|----|---------|
| `SPAWNS` | con | rt | Execution of Construct X creates RuntimeEntity Y |
| `CAUSES` | anti | fail | AntiPattern X produces FailureMode Y at runtime |
| `MANIFESTS_AS` | rt | fail | RuntimeEntity state X becomes observable FailureMode Y |
| `HAPPENS_BEFORE` | rt | rt | RuntimeEntity X is guaranteed to precede Y (Go memory model) |
| `BLOCKS` | rt | rt | RuntimeEntity X suspends until RuntimeEntity Y acts |
| `MASKS` | fail | fail | FailureMode X hides FailureMode Y (fixing X reveals Y). Acyclic. |
| `CASCADES_TO` | fail | fail | FailureMode X triggers FailureMode Y |
| `LIFECYCLE` | rt | rt | RuntimeEntity X is the parent of RuntimeEntity Y (context tree, goroutine tree) |

#### CONSTRAINT edges — external forces on code (6)

| Edge | From | To | Meaning |
|------|------|----|---------|
| `ENFORCED_BY` | lint | tool | LintRule X is checked by Tool Y |
| `DETECTS` | lint/tool | anti/fail | X identifies AntiPattern or FailureMode Y |
| `ENABLED_IN` | con/pat | ver | X is available starting from Version Y |
| `DEPRECATED_IN` | pat | ver | X is discouraged starting from Version Y |
| `SUPERSEDES` | pat | pat | X replaces Y across versions |
| `IMPORTS` | pat | pkg | Pattern X requires Package Y |

---

## Structural Extensions Beyond the Base Graph

### Parallel Paths and Equivalence Classes

Multiple patterns can produce the same correct outcome. Patterns connected by `EQUIVALENT_TO` edges form an **equivalence class**. Each `EQUIVALENT_TO` edge carries a `TradeoffProfile` specifying when each path is preferred (readability, performance, complexity, safety, minimum Go version).

The GT engine produces a **solution set** — one canonical solution plus acceptable alternatives. The rubric has two tiers: Tier 1 (path-independent: compiles, tests pass, correct output) accepts any equivalent path; Tier 2 (path-dependent: optimal selection given constraints, path-specific edge cases handled) rewards the best choice.

### Alternative Routes

For multi-step tasks, the order in which patterns are applied may be flexible. A **Route** is a valid ordering through a chain of patterns to reach an outcome. Routes are derived structures (not nodes) computed from the pattern graph. Each route carries intermediate state verification — after each step, the code must independently compile, and specified tests must pass.

The slicer selects both a subgraph and a route. Different routes produce different compound sequential question structures for the same domain content.

### Ghost Node Discovery

A **ghost node** is a concept, pattern, or edge that does not exist in the graph but whose existence is implied by graph structure. Four types:

1. **Missing intermediates:** A `FEEDS_INTO` edge spans too large a concept gap — there should be an intermediate pattern
2. **Missing equivalence class members:** An output concept has fewer equivalent patterns than structurally similar concepts
3. **Missing fusion patterns:** Two patterns are frequently co-selected and a known idiom fuses them
4. **Missing constraint reification:** 3+ patterns share an implicit constraint that should be a first-class concept node

Ghost discovery is an enrichment pass that proposes candidates. Proposed ghosts can also become RLVR cases ("what pattern is missing between X and Y?").

### Defect Surfaces (Gaps, Bugs, Vulnerabilities)

Every pattern carries three defect surfaces:

**GapSurface** — structural omissions (missing context propagation, missing Close() call, missing error check). Each gap specifies: what's missing, where it should be, what conditions trigger manifestation, what symptoms appear, how detectable it is (compiler, vet, staticcheck, tests, review-only), blast radius, and time to manifest.

**BugSurface** — implementation defects (off-by-one, race on map, deferred function captures loop variable). Each bug specifies: the buggy code fragment, the correct code fragment, root cause, surface plausibility (how correct it looks), test escape probability, trigger condition, symptoms, a minimal reproducer test, and the fix diff. Bugs interact via `MASKS` (fixing A reveals B) and `CASCADES_TO` (A's failure triggers B) edges.

**VulnerabilityPattern** — exploitable weaknesses (SQL injection via fmt.Sprintf, TOCTOU race, goroutine bomb). Each vulnerability carries: CWE mapping, attack vector, proof-of-concept exploit code, the vulnerable code template, the secure code template, the fix diff, and false positive patterns (code that looks vulnerable but isn't).

### The Runtime Behavior Graph (Graph 5)

For concurrency-involving cases, the GT includes a runtime topology: the directed graph of goroutine spawns, channel connections, mutex acquisitions, and context derivations that the correct code produces when executed. RuntimeEntity nodes (`rt:`) are the nodes of this graph; `HAPPENS_BEFORE`, `BLOCKS`, `SPAWNS`, and `LIFECYCLE` edges define its structure.

Graph 5 enables verification properties that no test suite can catch:
- **Deadlock freedom:** No cycles in the lock ordering subgraph
- **Goroutine leak freedom:** Every goroutine node has a path to termination
- **Race freedom:** No two goroutines access the same memory without a happens-before edge between them

### Temporal Evolution

Patterns carry version edges (`ENABLED_IN`, `DEPRECATED_IN`, `SUPERSEDES`) that track how Go evolves. This enables migration RLVR cases: "This code works in Go 1.20. Migrate to idiomatic Go 1.23." GT = the canonical modern version, verified by compilation with the target Go version.

### The Type Lattice

TypeForm nodes connected by `SATISFIES` edges form a computable lattice. The lattice determines which patterns can compose, which type assertions are safe, and which interface satisfactions hold. The type lattice is extracted mechanically from Go source code and is the GT for type-reasoning RLVR cases.

---

## The Operational Sequence (Per Training Case)

| Step | What Happens | Graphs Used |
|------|-------------|-------------|
| **1. Slice** | Select a subgraph from the Go-DKG. The topology of the slice is the question structure. Also select a route (ordering) through the slice. | Graph 1 |
| **2. Intent** | Freeze what this case tests: generation, discovery, security, review, migration, or composition. Determines case mode. | — |
| **3. Inputs** | Fix concrete inputs: function signatures, type constraints, version, package restrictions. For discovery cases, generate the code-with-defect. | Graph 1 |
| **4. Ground Truth + Rubric** | Execute canonical implementation(s). GT at every step. Rubric criteria are binary or value-compare, locked to GT. For equivalence classes, GT is a solution set. | Graph 1, Graph 5 |
| **5. Stressors** | Inject adversarial difficulty without changing the correct answer. Concept confusion, version anachronisms, red herrings, type mismatches, authority insertion. | Graph 3 |
| **6. Capabilities** | Tag which cognitive skills this case exercises. Drives rubric weighting and curriculum sequencing. | Graph 4 |
| **7. Runtime Topology** | For concurrency cases, compute expected goroutine/channel/lock/context graph from GT code. | Graph 5 |
| **8. Render** | Generate the prompt with Graph 2's action constraints. Apply visibility rules (NEVER_STATED defect surfaces are not mentioned). | Graph 2 |
| **9. Evaluate + Export** | Compile, test, vet, race-detect, AST-compare, type-verify, topology-check, defect-identify, LLM-judge. Export SFT/DPO/GRPO. | All 5 |

**Invariant: Ground truth (Step 4) is never downstream of stressors (Step 5) or content generation (Step 8).**

---

## Case Modes

The same graph supports multiple RLVR case types through different slicing and rendering modes:

| Mode | What the Model Does | GT Source | Primary Verification |
|------|--------------------|-----------|--------------------|
| **Generation** | Write Go code from spec | Canonical pattern implementation | compile + test + vet + race |
| **Discovery (Bugs)** | Find defects in given code | BugSurface entries + MASKS chains | defect identification + fix verification |
| **Discovery (Gaps)** | Find missing functionality | GapSurface entries | gap identification + fix compilation |
| **Security** | Find vulnerabilities | VulnerabilityPattern + PoC exploit | vuln identification + exploit succeeds on buggy, fails on fixed |
| **Review** | Assess code quality | Anti-pattern identification + idiom compliance | anti-pattern detection + false positive discrimination |
| **Migration** | Modernize to newer Go version | SUPERSEDES edges + version-specific patterns | compilation with target Go version + test equivalence |
| **Composition** | Combine patterns under type constraints | Type lattice (SATISFIES) + compatibility matrix | type verification + interface satisfaction |
| **Debugging** | Fix a failing test | BugSurface + reproducer test | reproducer passes after fix + no regression |

---

## Verification Methods

| Method | What It Checks | Deterministic? | Fraction of Rubric |
|--------|---------------|----------------|-------------------|
| `go build` | Code compiles | Yes | ~10% |
| `go test` | Test vectors pass | Yes | ~25% |
| `go vet` | Static analysis clean | Yes | ~10% |
| `go test -race` | No data races | Yes | ~10% |
| AST normalization + comparison | Semantic equivalence to GT | Yes (within normalization) | ~15% |
| Type lattice check | Interface satisfaction holds | Yes | ~5% |
| Runtime topology isomorphism | Correct concurrency structure | Yes (under renaming) | ~10% |
| Defect identification match | Model found the right defect | Yes (exact match) | variable by mode |
| LLM judge (binary checklist) | Idiomatic style, follows idioms | No (constrained judge) | ~10-15% |

**~85-90% machine-verified. ~10-15% constrained LLM judge.**

---

## Key Invariants

1. **Ground truth is never downstream of content generation.** The maze is built with the key inside before the walls are painted.
2. **Every machine-verified criterion has a provenance chain** to pattern -> implementation -> test vector -> Go compiler/runtime.
3. **NEVER_STATED constraints never appear in rendered prompts.** The model must satisfy them from domain knowledge.
4. **The Go-DKG is deterministic from source:** same Go spec + stdlib + enrichment corpus -> same node/edge multiset. Supplemental enrichment (LLM-assisted) is labeled with provenance.
5. **Anti-pattern seduction scores are calibrated:** high-seduction anti-patterns (look correct, are wrong) are the most valuable for DPO training data.
6. **Equivalence classes are exhaustive within the graph:** if a pattern produces the same output concept as another pattern and is not in the equivalence class, that is a graph defect (a ghost node of Type 2).
7. **The type lattice is mechanically extracted** from Go source and is never hand-maintained.
8. **Every constraint and answer component is judgeable as yes/no or as a value** under a defined rule. No orphan criteria.
9. **Bug masking chains are acyclic.** If A masks B, then B cannot mask A.
10. **Every VulnerabilityPattern has a PoC exploit** that succeeds against the vulnerable code and fails against the secure code.
11. **The failure mode hierarchy defines a partial order on badness** that the reward function uses for graded signal: silent incorrectness > degraded operation > uncontrolled termination > controlled termination.
12. **Route intermediate states are independently verifiable.** After each step in a route, the code must compile and specified tests must pass.
