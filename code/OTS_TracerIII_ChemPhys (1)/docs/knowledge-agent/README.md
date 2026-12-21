# Knowledge agent — schema guides

This folder holds **batch-by-batch** specifications for the TRACER knowledge graph: what entities exist, how they connect, and how an agent should use them.

| Batch | Document | Status |
|-------|----------|--------|
| **01** | [Computational nodes & edges](batch-01-nodes-edges.md) | **Active** — 7 kinds, **34** edge rows (**1–34**) |
| **02** | [Governance nodes & edges](batch-02-governance-nodes-edges.md) | **Active** — 3 kinds, **28** rows (**35–62**) |
| **03** | [Epistemic nodes & edges](batch-03-epistemic-nodes-edges.md) | **Active** — 3 kinds, **26** rows (**63–88**) |
| **04** | [Contextual nodes & edges](batch-04-contextual-nodes-edges.md) | **Active** — 7 kinds, **41** rows (**89–129**) |
| **05** | [Agentic nodes & edges](batch-05-agentic-nodes-edges.md) | **Active** — 15 kinds (10 runtime + 5 maze overlay), **72** rows (**130–201**) |
| 06 | *(planned)* Query playbooks, serialization (JSON-LD / LPG), conformance tests | TBD |

**Complete architecture (Batches 01–05):** **35 node kinds**, **201 globally numbered edge rows** (`EdgeKind` strings may repeat; validate **`(EdgeKind, from_kind, to_kind)`**).

### Node kinds (canonical list)

`Variable`, `Equation`, `Algorithm`, `Metric`, `Model`, `FinancialInstrument`, `Index`, `RegulatoryBody`, `StandardRule`, `ProvenanceSource`, `DomainAssumption`, `ValidityCondition`, `FailureMode`, `Entity`, `Jurisdiction`, `AssetClass`, `MarketRegime`, `CrisisEvent`, `UseCase`, `Observation`, `AgentTask`, `ToolDefinition`, `ToolCall`, `ReasoningStep`, `Decision`, `Artifact`, `RubricComponent`, `EnvironmentState`, `SafetyBoundary`, `Feedback`, `DataConstraint`, `CoordinationProtocol`, `TemporalConstraint`, `OutputSchema`, `MetaCognitiveRequirement`.

**RLVR alignment:** Ground-truth checks compare outputs to facts and formula-derived values; rubric items should map to **yes/no** or **value + compare rule** (see repo root `CLAUDE.md`, *Atomic judgments*).
