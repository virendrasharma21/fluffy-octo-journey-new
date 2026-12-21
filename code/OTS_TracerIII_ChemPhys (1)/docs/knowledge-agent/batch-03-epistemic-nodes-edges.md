# Batch 03 — Epistemic nodes & edges

**Scope:** Three **epistemic** node kinds that answer *“Should I trust this output?”* — **`DomainAssumption`**, **`ValidityCondition`**, **`FailureMode`** — plus **26** new directed edge rows (**Global IDs 63–88**) linking the triad internally, binding **computational** nodes ([Batch 01](batch-01-nodes-edges.md)), and linking **governance** ([Batch 02](batch-02-governance-nodes-edges.md)).

**No separate “model risk” node:** risk posture lives as **properties on `EXHIBITS`** (replacing any prior **`EXHIBITS_RISK`** triage). Other “demoted” or cross-cutting relations already in the stack:

| Edge | Where defined | Role with epistemics |
|------|----------------|----------------------|
| `APPROXIMATES` | Batch 01 (`Equation↔Equation`, `Algorithm↔Algorithm`) | Approximation ≠ assumption violation; use epistemic edges for *misuse* and *breakage* |
| `CONFLICTS_WITH` | Batch 02 (`StandardRule↔StandardRule`) | Normative conflict; complements `CONTRADICTS` on `DomainAssumption` |
| `CRITIQUES` | Batch 02 `ProvenanceSource → Model` or `Metric` | **Extended** here to `ProvenanceSource → DomainAssumption` (same `EdgeKind`, new endpoint kind) |

**Global ID convention:** **63–88** continue after Batch 02’s **62**. Rows share a **Local ID (1–26)** with the sections below. Some **names** repeat across batches (`DOCUMENTS`, `CRITIQUES`); validators must use **`(EdgeKind, from_kind, to_kind)`** triples.

**Out of scope:** **Contextual layer** nodes (`Crisis`, `MarketRegime`, `Entity`, `Observation`, …) — §7 lists forward-only edge names.

---

## 1. The epistemic triad (summary)

| Node | Question | When evaluated | Role |
|------|------------|----------------|------|
| **DomainAssumption** | What must be true about the world? | Model / framework selection | Background, often implicit; meaningless—not merely wrong—numbers if false |
| **ValidityCondition** | What must hold *now* for this tool? | Runtime, continuously | Monitorable; binary *holding / violated* |
| **FailureMode** | What goes wrong when it doesn’t? | Post-hoc or real-time detection | Named pattern + history |

**Causal structure**

- **Predictive:** `DomainAssumption` —`OPERATIONALIZED_BY`→ `ValidityCondition` —`VIOLATION_TRIGGERS`→ `FailureMode`
- **Forensic:** `FailureMode` ←`MANIFESTS_AS`— `DomainAssumption`; trace which models `ASSUMES` that assumption

---

## 2. Node definitions

### 2.1 DomainAssumption

**Meaning:** Foundational commitment a **Model**, **Equation**, or **Algorithm** makes about the world—often **not** visible in the formula. Violating it yields **uninterpretable** outputs (“looks fine, means nothing”). High **fan-in**: one assumption → many computations.

**Suggested fields**

| Field | Notes |
|-------|--------|
| `formal_statement` | Text / math |
| `assumption_class` | e.g. `distributional`, `behavioral`, `structural`, `market_microstructure` |
| `testability` | `testable` \| `unfalsifiable` \| `empirically_contested` |
| `empirical_violation_frequency` | Optional evidence |
| `epistemic_status` | `active` \| `challenged` \| `falsified` |

**Examples:** No-arbitrage, frictionless markets, rational expectations, log-normal returns, constant correlation, homogeneous beliefs, going concern, risk-neutral pricing existence, continuous trading.

**Agent parallels:** good-faith queries, accurate sources, cited regulations current.

---

### 2.2 ValidityCondition

**Meaning:** **Contingent**, usually **measurable** state required for a computation to stay within acceptable error. **Operationalizes** domain assumptions into checks. Binary: **holding** / **violated**.

**Suggested fields**

| Field | Notes |
|-------|--------|
| `proxy_variable_or_metric_refs` | What to observe (also see `MONITORED_VIA`) |
| `threshold_definition` | |
| `monitoring_method` | |
| `state` | `holding` \| `violated` (runtime) |
| `historical_violation_frequency` | |
| `degradation_severity_when_violated` | |

**Examples:** Positive rates, VIX &lt; 30, tight bid–ask, going concern (no filing), continuous trading (no halt), sufficient Monte Carlo sample size, non-zero denominator, positive earnings for P/E.

**Agent parallels:** DB reachable, freshness SLA, sufficient user context, entity exists in graph.

---

### 2.3 FailureMode

**Meaning:** Named **pattern of breakdown** — how something fails, how to detect it, exemplars, remediation. One **DomainAssumption** may **MANIFEST_AS** **many** `FailureMode`s (e.g. log-normal failure → smile, fat tails, skew).

**Suggested fields**

| Field | Notes |
|-------|--------|
| `failure_pattern` | Narrative |
| `detection_signal` | (See `DETECTED_VIA` for graph link) |
| `typical_error_magnitude` | |
| `historical_exemplars` | Crises, dates, instruments — later contextual layer |
| `remediation_options` | |
| `severity_class` | |

**Examples:** Volatility smile, correlation spike to 1, fat-tail losses, denominator collapse, P/E infinity, Newton divergence, prepayment model failure, liquidity illusion, negative convexity surprise, Monte Carlo variance blow-up.

**Agent parallels:** hallucinated figures, stale-as-current data, wrong jurisdiction, circular DCF reasoning.

---

## 3. Epistemic spine

```mermaid
flowchart TB
  DA[DomainAssumption]
  VC[ValidityCondition]
  FM[FailureMode]

  DA -->|OPERATIONALIZED_BY| VC
  DA -->|MANIFESTS_AS| FM
  VC -->|VIOLATION_TRIGGERS| FM
  FM -->|CASCADES_TO| FM
```

---

## 4. Edge catalog (26 rows → Global 63–88)

### 4.A Internal epistemic (Local 1–6 → Global 63–68)

#### DomainAssumption ↔ DomainAssumption

| L | G | Edge | From | To | Card | Meaning |
|---|---|------|------|-----|------|---------|
| 1 | 63 | `IMPLIES` | DomainAssumption | DomainAssumption | M:N | Logical entailment |
| 2 | 64 | `CONTRADICTS` | DomainAssumption | DomainAssumption | M:N | Mutually incompatible |

#### DomainAssumption → ValidityCondition

| L | G | Edge | From | To | Card | Meaning |
|---|---|------|------|-----|------|---------|
| 3 | 65 | `OPERATIONALIZED_BY` | DomainAssumption | ValidityCondition | 1:N | Testable proxy for the assumption |

#### DomainAssumption → FailureMode

| L | G | Edge | From | To | Card | Meaning |
|---|---|------|------|-----|------|---------|
| 4 | 66 | `MANIFESTS_AS` | DomainAssumption | FailureMode | 1:N | Violation surfaces as this failure pattern |

#### ValidityCondition → FailureMode

| L | G | Edge | From | To | Card | Meaning |
|---|---|------|------|-----|------|---------|
| 5 | 67 | `VIOLATION_TRIGGERS` | ValidityCondition | FailureMode | M:N | Condition drop activates mode(s) |

#### FailureMode ↔ FailureMode

| L | G | Edge | From | To | Card | Meaning |
|---|---|------|------|-----|------|---------|
| 6 | 68 | `CASCADES_TO` | FailureMode | FailureMode | M:N | Amplification / chaining |

---

### 4.B Computational → epistemic (Local 7–19 → Global 69–81)

#### `ASSUMES` → DomainAssumption

Attach at the **lowest** applicable level; **do not duplicate upward** (e.g. if **Model** `ASSUMES` log-norm, the **Equation** node for BS need not repeat).

| L | G | Edge | From | To | Card |
|---|---|------|------|-----|------|
| 7 | 69 | `ASSUMES` | Model | DomainAssumption | M:N |
| 8 | 70 | `ASSUMES` | Equation | DomainAssumption | M:N |
| 9 | 71 | `ASSUMES` | Algorithm | DomainAssumption | M:N |

**`Metric` does not `ASSUMES`.** Outputs inherit assumptions from producers.

#### `VALID_UNDER` → ValidityCondition

| L | G | Edge | From | To | Card |
|---|---|------|------|-----|------|
| 10 | 72 | `VALID_UNDER` | Model | ValidityCondition | M:N |
| 11 | 73 | `VALID_UNDER` | Equation | ValidityCondition | M:N |
| 12 | 74 | `VALID_UNDER` | Algorithm | ValidityCondition | M:N |
| 13 | 75 | `VALID_UNDER` | Metric | ValidityCondition | M:N |

#### `EXHIBITS` → FailureMode

Properties on the edge (formerly “model risk” metadata):

| Property | Meaning |
|----------|---------|
| `risk_class` | e.g. specification / estimation / misapplication |
| `severity_under_stress` | |
| `mitigant` | |
| `SR_11_7_class` | Where applicable |

| L | G | Edge | From | To | Card |
|---|---|------|------|-----|------|
| 14 | 76 | `EXHIBITS` | Model | FailureMode | M:N |
| 15 | 77 | `EXHIBITS` | Equation | FailureMode | M:N |
| 16 | 78 | `EXHIBITS` | Algorithm | FailureMode | M:N |
| 17 | 79 | `EXHIBITS` | Metric | FailureMode | M:N |

#### Monitoring observables

| L | G | Edge | From | To | Card | Meaning |
|---|---|------|------|-----|------|---------|
| 18 | 80 | `MONITORED_VIA` | ValidityCondition | Variable **or** Metric | 1:N | **Proactive** watch signal |
| 19 | 81 | `DETECTED_VIA` | FailureMode | Variable **or** Metric | 1:N | **Reactive** detection signal |

**Why both:** prevention vs diagnosis; they may differ for the same underlying issue.

---

### 4.C Governance → epistemic (Local 20–26 → Global 82–88)

#### ProvenanceSource → epistemic

| L | G | Edge | From | To | Card | Meaning |
|---|---|------|------|-----|------|---------|
| 20 | 82 | `DOCUMENTS` | ProvenanceSource | DomainAssumption | M:N | Source articulates the assumption |
| 21 | 83 | `DOCUMENTS` | ProvenanceSource | FailureMode | M:N | Source names/describes the pattern |
| 22 | 84 | `DOCUMENTS` | ProvenanceSource | ValidityCondition | M:N | Source states applicability conditions |

**Note:** `DOCUMENTS` already links **ProvenanceSource → Algorithm** (Batch 02, Global **60**). Same `EdgeKind`, additional triples.

| L | G | Edge | From | To | Card | Meaning |
|---|---|------|------|-----|------|---------|
| 23 | 85 | `CRITIQUES` | ProvenanceSource | DomainAssumption | M:N | Substantive challenge to assumption; props: `critique_type`, `severity`, `practitioner_uptake` |

**Note:** `CRITIQUES` already targets **Model | Metric** (Batch 02, Global **62**). Same `EdgeKind`, new target kind.

#### StandardRule → epistemic

| L | G | Edge | From | To | Card | Meaning |
|---|---|------|------|-----|------|---------|
| 24 | 86 | `REQUIRES` | StandardRule | DomainAssumption | M:N | Norm mandates adopting the assumption |
| 25 | 87 | `ADDRESSES` | StandardRule | FailureMode | M:N | Rule responds to / mitigates pattern |
| 26 | 88 | `REQUIRES_MONITORING` | StandardRule | ValidityCondition | M:N | Mandates checking / reporting |

---

### 4.D Parallel structure (computational binders)

|  | DomainAssumption | ValidityCondition | FailureMode |
|--|------------------|-------------------|-------------|
| **Model** | `ASSUMES` | `VALID_UNDER` | `EXHIBITS` |
| **Equation** | `ASSUMES` | `VALID_UNDER` | `EXHIBITS` |
| **Algorithm** | `ASSUMES` | `VALID_UNDER` | `EXHIBITS` |
| **Metric** | — | `VALID_UNDER` | `EXHIBITS` |

---

## 5. Contextual realization (Batch 04)

These edges are **defined** in [batch-04-contextual-nodes-edges.md](batch-04-contextual-nodes-edges.md) (Globals **125–129**):

| Edge | From | To |
|------|------|-----|
| `VIOLATED_DURING` | DomainAssumption | `CrisisEvent` |
| `OBSERVED_DURING` | FailureMode | `CrisisEvent` |
| `HOLDS_DURING` | ValidityCondition | `MarketRegime` |
| `SCOPED_TO` | DomainAssumption | `AssetClass` |
| `AFFECTS` | FailureMode | `AssetClass` |

The working name **`CORRESPONDS_TO`** (`ValidityCondition` → regime) is **superseded** by **`HOLDS_DURING`**.

---

## 6. Adjacency matrix (13 kinds through Batch 03)

The **20×20** matrix including contextual kinds is in [batch-04-contextual-nodes-edges.md §6](batch-04-contextual-nodes-edges.md).  
Below: **Var, Eq, Algo, Met, Mod, Inst, Idx, RegBody, StdRule, Prov, DA, VC, FM** only.

|  | Var | Eq | Algo | Met | Mod | Inst | Idx | RB | Std | Prov | DA | VC | FM |
|--|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Var** | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | | | | ✓ | ✓ |
| **Eq** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Algo** | ✓ | ✓ | ✓ | ✓ | ✓ | | ✓ | | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Met** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | | ✓ | ✓ |
| **Mod** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Inst** | ✓ | ✓ | | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | | | |
| **Idx** | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | | ✓ | | | | |
| **RB** | | | | | | | | ✓ | ✓ | ✓ | | | |
| **Std** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Prov** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **DA** | | ✓ | ✓ | | ✓ | | | | ✓ | ✓ | ✓ | ✓ | ✓ |
| **VC** | ✓ | ✓ | ✓ | ✓ | ✓ | | | | ✓ | ✓ | ✓ | | ✓ |
| **FM** | ✓ | ✓ | ✓ | ✓ | ✓ | | | | ✓ | ✓ | ✓ | ✓ | ✓ |

**Hub density (informal):** `StandardRule` → all 13; `ProvenanceSource` → all except **Index**; **Equation** → all except **RegulatoryBody**. **DomainAssumption** does **not** link directly to **Variable**, **Metric**, **Instrument**, or **Index** — assumptions bind to **frameworks**, not raw instruments.

---

## 7. Running edge counts

| Layer | Rows (globally numbered) | ID range |
|-------|--------------------------|----------|
| Computational (Batch 01) | 34 | **1–34** |
| Governance (Batch 02) | 28 | **35–62** |
| Epistemic (Batch 03) | 26 | **63–88** |
| Contextual (Batch 04) | 41 | **89–129** |
| **Total (architecture)** | **129** | |

**Distinct `EdgeKind` strings** are fewer than 88 (e.g. `DOCUMENTS`, `CRITIQUES`, `ASSUMES`); implement validation on **triples** and optional **global row id** for migrations.

---

## 8. Query examples (illustrative Cypher)

These require **contextual** types (`Observation`, `Entity`, …) for full execution — included as **design tests** for the epistemic layer.

**8.1 Assumption blast radius**

```cypher
MATCH (da:DomainAssumption {name: "Log-Normal Returns"})
OPTIONAL MATCH (m:Model)-[:ASSUMES]->(da)
OPTIONAL MATCH (e:Equation)-[:ASSUMES]->(da)
OPTIONAL MATCH (da)-[:MANIFESTS_AS]->(fm:FailureMode)
RETURN da.name,
       collect(DISTINCT m.name) AS affected_models,
       collect(DISTINCT e.name) AS affected_equations,
       collect(DISTINCT fm.name) AS expected_failures;
```

**8.2 Pre-flight validity**

```cypher
MATCH (m:Model {name: "Black-Scholes"})-[:VALID_UNDER]->(vc:ValidityCondition)
MATCH (vc)-[:MONITORED_VIA]->(v:Variable)
MATCH (obs:Observation)-[:MEASURES]->(v)
WHERE obs.as_of_date = date()
RETURN vc.name, vc.threshold, obs.value,
       CASE WHEN obs.value >= vc.threshold THEN "PASS" ELSE "FAIL" END AS status;
```

**8.3 Forensic trace**

```cypher
MATCH (fm:FailureMode {name: "Correlation Spike to 1.0"})
MATCH (da:DomainAssumption)-[:MANIFESTS_AS]->(fm)
MATCH (other_fm)<-[:MANIFESTS_AS]-(da)
MATCH (mod:Model)-[:ASSUMES]->(da)
MATCH (cascade:FailureMode)<-[:CASCADES_TO]-(fm)
RETURN da.name AS violated_assumption,
       collect(DISTINCT mod.name) AS all_affected_models,
       collect(DISTINCT other_fm.name) AS sibling_failures,
       collect(DISTINCT cascade.name) AS cascade_risks;
```

**8.4 Agent epistemic integrity (sketch)**

```cypher
MATCH (agent:Entity {type: "agent"})-[:PRODUCED]->(response:Observation)
MATCH (response)-[:USED_MODEL]->(mod:Model)-[:VALID_UNDER]->(vc:ValidityCondition)
WHERE NOT (response)-[:CHECKED]->(vc)
RETURN mod.name AS model_used,
       vc.name AS unchecked_condition,
       "FAIL" AS epistemic_integrity;
```

---

## 9. Implementation checklist

- [ ] Extend `NodeKind` with `DomainAssumption | ValidityCondition | FailureMode`
- [ ] Extend `EdgeKind` and/or **triple validator** with §4 rows **63–88**
- [ ] Property schema on `EXHIBITS` per §4.B
- [ ] Union target kinds for `MONITORED_VIA` / `DETECTED_VIA` → `Variable | Metric`
- [ ] Extend `CRITIQUES` and `DOCUMENTS` allow-lists without duplicating string keys

---

## 10. Next batches (placeholders)

| Batch | Topic |
|-------|--------|
| 04 | **Contextual layer** — seven kinds + 41 rows (**89–129**); see [batch-04-contextual-nodes-edges.md](batch-04-contextual-nodes-edges.md) |
| 05 | Ingestion, identity, `CHECKED` / agent-evaluation extensions |
| 06 | Agent affordances + serialization |

---

*End of Batch 03.*
