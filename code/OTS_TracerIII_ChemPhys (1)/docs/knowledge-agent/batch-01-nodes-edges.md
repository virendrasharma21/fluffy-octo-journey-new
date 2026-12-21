# Batch 01 — Computational nodes & edges

**Scope:** Define the seven **node kinds** (entity types) and **34 edge kinds** (relationship types) for the financial computational knowledge graph. This document is the canonical guide for schema design, data loading, and agent reasoning over structure.

**Out of scope for this batch:** Storage technology, embedding strategy, UI, or concrete instance data.

---

## 1. Node kinds (summary)

| Kind | Role | Leaf / hub |
|------|------|------------|
| **Variable** | Atomic or parameter inputs; not derived *within this graph* | Leaf for `is_parameter: false`; parameters are still variables with `is_parameter: true` |
| **Equation** | Single declarative formula; no control flow | Connects to every other kind (hub) |
| **Algorithm** | Procedural method (steps, branching, convergence) | Bridge from models to executable computation |
| **Metric** | Named quantitative output; interpretive weight | Primary “output citizen” |
| **Model** | Coherent framework (authorship, failure modes) | Highest-order computational container |
| **Financial Instrument** | Contract / payoff reality | Domain anchor for pricing & payoffs |
| **Index** | Constructed benchmark with methodology & governance | Aggregates instruments; feeds metrics & variables |

---

## 2. Node definitions

### 2.1 Variable

**Meaning:** The atomic data layer — a primitive, observable, or directly measurable quantity that serves as **input** to equations. Within this graph’s scope, variables are **not derived from other nodes** (they are **leaf** nodes).

**Subtype — Parameter:** `is_parameter: true`. Calibrated, not directly observable; typically set or estimated by the practitioner.

**Suggested fields**

| Field | Notes |
|-------|--------|
| `symbol` | Human/math symbol (e.g. \(R\), \(\sigma\)) |
| `data_kind` | `continuous` \| `discrete` \| `binary` — domain shape |
| `typical_source` | e.g. market feed, filing, central bank |
| `unit` | Physical or currency unit where applicable |
| `endogenous` / `exogenous` | Causal role in the broader model world |
| **Parameter-only:** `calibration_method`, `recalibration_frequency`, `typical_range` | Only when `is_parameter: true` |

**Examples (variable):** Revenue \(R\), volatility \(\sigma\), risk-free rate \(r\), CPI, DSO.

**Examples (parameter):** Mean reversion \(\kappa\), recovery rate, correlation matrix entries.

---

### 2.2 Equation

**Meaning:** A **single** declarative mathematical expression: how outputs follow from inputs. **No** iteration, branching, or convergence inside the equation node itself. The **same** metric may be produced by **multiple** equations (competing assumptions).

**Suggested fields**

| Field | Notes |
|-------|--------|
| `formula` | LaTeX, MathML, or canonical AST id |
| `input_variable_refs` | Multivariate inputs |
| `output_ref` | Typically a **Metric** (see PRODUCES) |
| `algebraic_form` | e.g. additive, multiplicative, differential |
| `derivation_method` | closed_form, identity, definitional, … |

**Examples**

- \(\text{EBITDA} = R - \text{COGS} - \text{OpEx} + \text{D\&A}\)
- Black–Scholes call: \(C = S_0 N(d_1) - K e^{-rT} N(d_2)\)
- CAPM: \(E(R_i) = R_f + \beta_i (E(R_m) - R_f)\)

---

### 2.3 Algorithm

**Meaning:** **Procedural** computation: ordered steps, branching, loops, termination. Often **invokes** equations as sub-steps. Bridges declarative math to runnable code.

**Suggested fields**

| Field | Notes |
|-------|--------|
| `steps` / `pseudocode_ref` | Procedure definition |
| `complexity_class` | e.g. Big-O where meaningful |
| `convergence_criteria` | For iterative methods |
| `stochastic` / `deterministic` | |
| `numerical_stability_notes` | |
| `discretization_parameters` | Grids, time steps, paths, … |

**Examples:** Monte Carlo, binomial trees, Newton–Raphson, gradient descent calibration, bootstrapping, bisection.

---

### 2.4 Metric

**Meaning:** A **named** quantitative output describing state or performance. **Interpretive** — built for comparison, reporting, regulation. Not “raw feed” in the same sense as a standalone observable Variable used only as input (see §6 boundary).

**Subtype — Ratio:** `is_ratio: true`.

**Subtype — Sensitivity:** `is_sensitivity: true`.

**Suggested fields (core)**

| Field | Notes |
|-------|--------|
| `name`, `unit` | |
| `gaap_non_gaap` | Classification |
| `reporting_frequency` | |
| `stock_or_flow` | |
| `statement_container` | e.g. income statement, balance sheet |
| `benchmark_range`, `benchmark_source` | Interpretive context |

**Ratio-only:** `numerator_ref`, `denominator_ref`, `denominator_zero_convention`, `industry_benchmark_range`.

**Sensitivity-only:** `source_metric_ref`, `input_variable_ref`, `derivative_order`, `nonlinearity_flag`.

**Examples:** EBITDA, ROE, VaR, Sharpe. **Ratios:** P/E, Debt/EBITDA, LTV. **Sensitivities:** duration, delta, vega.

---

### 2.5 Model

**Meaning:** A **self-contained** theoretical or empirical **framework** combining variables, parameters, equations, and algorithms. Not a single formula — a **system** with history, scope, and known limitations. May be implemented **multiple** ways.

**Suggested fields**

| Field | Notes |
|-------|--------|
| `authors`, `year` | Provenance |
| `primary_use_case` | |
| `asset_class_scope` | |
| `computational_requirements` | |
| `regulatory_acceptance` | Where relevant |

**Examples:** Black–Scholes, CAPM, Vasicek, Fama–French three-factor, Gaussian copula, DCF, Hull–White.

---

### 2.6 Financial instrument

**Meaning:** A contract or security defining **claims** and **payoff**. Equations and models **act on** instruments; the **same** model behaves differently per instrument.

**Suggested fields**

| Field | Notes |
|-------|--------|
| `instrument_class` | |
| `payoff_structure` | Narrative + link to payoff equation |
| `settlement` | physical / cash |
| `maturity_profile` | fixed / perpetual / amortizing / … |
| `embedded_optionality` | boolean + detail |

**Examples:** Common equity, corporate bond, IRS, CDS, convertible, CLO tranche, European call, barrier option, futures.

---

### 2.7 Index

**Meaning:** A **constructed** benchmark aggregating instruments or metrics, with **methodology**, **governance**, and **rules** — not reducible to a single trivial sum without its divisor/convention story.

**Suggested fields**

| Field | Notes |
|-------|--------|
| `construction_methodology` | Doc ref |
| `rebalancing_frequency` | |
| `weighting_scheme` | cap-weighted, equal, price-weighted, custom |
| `governance_body` | |
| `base_date`, `base_value` | |

**Examples:** S&P 500, VIX, Bloomberg Agg, CPI, SOFR, MSCI World, ICE BofA HY.

---

## 3. Computation spine

Primary chain from framework to outputs:

```mermaid
flowchart TB
  M[Model]
  A[Algorithm]
  E[Equation]
  V[Variable]
  Met[Metric]

  M -->|USES_ALGORITHM| A
  M -->|CONTAINS_EQUATION| E
  A -->|INVOKES| E
  E -->|HAS_INPUT| V
  E -->|PRODUCES| Met
  A -->|PRODUCES| Met
```

**Two paths from Model to Equation**

- **Closed-form models** (e.g. CAPM): `Model --CONTAINS_EQUATION--> Equation` directly.
- **Procedural models** (e.g. American option): `Model --USES_ALGORITHM--> Algorithm --INVOKES--> Equation(s)`.

---

## 4. Edge catalog (34 kinds)

Edges are **directed** unless noted; **cardinality** is semantic (M:N allowed in storage).

### 4.A Computation chain

| ID | Edge | From | To | Cardinality | Meaning |
|----|------|------|-----|-------------|---------|
| 1 | `CONTAINS_EQUATION` | Model | Equation | M:N | Model defined by one or more equations; equation reusable across models |
| 2 | `USES_ALGORITHM` | Model | Algorithm | M:N | Implementation / procedure association |
| 3 | `HAS_PARAMETER` | Model | Variable | 1:N | Variables with `is_parameter: true` required by the model |
| 4 | `INVOKES` | Algorithm | Equation | M:N | Algorithm calls equation in a step |
| 5 | `HAS_INPUT` | Algorithm | Variable | M:N | Operational inputs (tolerance, max iterations, seed, …) |
| 6 | `HAS_INPUT` | Equation | Variable | M:N | Symbols appearing in the formula |
| 7 | `PRODUCES` | Equation | Metric | N:1 | Equation’s primary output metric (many equations may target the same metric) |
| 8 | `PRODUCES` | Algorithm | Metric | N:1 | Metric when no single equation captures the result |
| 9 | `OUTPUTS` | Model | Metric | 1:N | **Denormalized convenience** for top-level queries; derivable via traversal |

**Note on 9:** Keep `OUTPUTS` for fast “what does this model yield?” queries; maintain consistency with the induced set from equations/algorithms.

---

### 4.B Instrument domain

| ID | Edge | From | To | Cardinality | Meaning |
|----|------|------|-----|-------------|---------|
| 10 | `PRICED_BY` | Instrument | Model | M:N | Valuation model |
| 11 | `HAS_PAYOFF` | Instrument | Equation | 1:1 | Contractual payout definition (not necessarily pricing) |
| 12 | `GENERATES` | Instrument | Variable | 1:N | Observable market quantities from this instrument |
| 13 | `MEASURED_BY` | Instrument | Metric | M:N | Performance / risk metrics attached to the instrument |

---

### 4.C Index domain

| ID | Edge | From | To | Cardinality | Meaning |
|----|------|------|-----|-------------|---------|
| 14 | `CONTAINS` | Index | Instrument | 1:N | Constituents |
| 15 | `CONSTRUCTED_BY` | Index | Algorithm | 1:1 | Rebalancing / rules procedure |
| 16 | `CALCULATED_VIA` | Index | Equation | 1:1 | Level formula from constituents |
| 17 | `PRODUCES` | Index | Metric | 1:N | Interpreted outputs (level, return index, …) |
| 18 | `GENERATES` | Index | Variable | 1:N | Raw series used as inputs elsewhere (e.g. SOFR rate) |

**Semantic distinction (17 vs 18):** `PRODUCES` → interpreted metric outputs; `GENERATES` → observables feeding other graphs.

---

### 4.D Self-referential (within kind)

#### Model ↔ Model

| ID | Edge | Cardinality | Meaning |
|----|------|-------------|---------|
| 19 | `EXTENDS` | M:N | Builds on prior framework |
| 20 | `SUPERSEDED_BY` | 1:1 | Successor replaces predecessor in practice |
| 21 | `SPECIAL_CASE_OF` | M:1 | Restricted version of a general model |

#### Equation ↔ Equation

| ID | Edge | Cardinality | Meaning |
|----|------|-------------|---------|
| 22 | `APPROXIMATES` | M:N | Simplification; use properties: `error_order`, `valid_range`, `inadequacy_conditions` |
| 23 | `COMPONENT_OF` | M:1 | Sub-expression embedded in larger equation |

#### Algorithm ↔ Algorithm

| ID | Edge | Cardinality | Meaning |
|----|------|-------------|---------|
| 24 | `APPROXIMATES` | M:N | Speed/accuracy tradeoff vs another method |
| 25 | `CALLS` | M:N | Subroutine composition |

#### Financial instrument ↔ Financial instrument

| ID | Edge | Cardinality | Meaning |
|----|------|-------------|---------|
| 26 | `UNDERLIES` | 1:N | Derivative reference asset |
| 27 | `COMPOSED_OF` | 1:N | Structured product building blocks |
| 28 | `EMBEDS` | 1:N | Embedded features (e.g. option in convertible) |

#### Metric ↔ Metric

| ID | Edge | Cardinality | Meaning |
|----|------|-------------|---------|
| 29 | `COMPONENT_OF` | M:N | One metric feeds another (e.g. EBITDA in Debt/EBITDA) |

#### Index ↔ Index

| ID | Edge | Cardinality | Meaning |
|----|------|-------------|---------|
| 30 | `CONTAINS_SUB_INDEX` | 1:N | Sector/region sub-indices |

---

### 4.E Subtype-only (Metric)

| ID | Edge | From | To | Meaning |
|----|------|------|-----|---------|
| 31 | `HAS_NUMERATOR` | Metric (ratio) | Metric **or** Variable | Ratio numerator |
| 32 | `HAS_DENOMINATOR` | Metric (ratio) | Metric **or** Variable | Ratio denominator |
| 33 | `SENSITIVITY_OF` | Metric (sensitivity) | Metric | Target metric |
| 34 | `WITH_RESPECT_TO` | Metric (sensitivity) | Variable | Perturbation variable |

---

## 5. Adjacency matrix (undirected “may connect”)

Which **kinds** may be related by **some** edge in the schema (either direction):

|  | Var | Eq | Algo | Met | Model | Inst | Idx |
|--|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Variable** | — | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| **Equation** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Algorithm** | ✓ | ✓ | ✓ | ✓ | ✓ | — | ✓ |
| **Metric** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Model** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| **Instrument** | ✓ | ✓ | — | ✓ | ✓ | ✓ | ✓ |
| **Index** | ✓ | ✓ | ✓ | ✓ | — | ✓ | ✓ |

**Hub:** **Equation** connects to all seven kinds (including self). High volume in practice: **Equation ↔ Variable** via `HAS_INPUT`.

---

## 6. Variable ↔ Metric boundary (design decision)

**Tension:** e.g. **Revenue** — reported raw input vs named analytic object.

**Resolution options (pick one before bulk ingestion):**

1. **Dual nodes:** A **Variable** “Revenue (input)” and a **Metric** “Revenue (as reported)” linked by an identity **Equation** or a trivial bridge.
2. **Multi-label node:** One node carrying both roles with edges typed by use (`HAS_INPUT` vs reporting).

Both are compatible with the **34-edge** catalog; batch 02 should record **which convention** you chose and how **deduplication keys** work.

---

## 7. Implementation checklist (for later batches)

- [ ] Enum `NodeKind`: `Variable | Equation | Algorithm | Metric | Model | FinancialInstrument | Index`
- [ ] Enum `EdgeKind`: string union of the 34 names above (exact spelling)
- [ ] Validation rules: cardinality per `(EdgeKind, FromKind, ToKind)`
- [ ] Subtype invariants: ratio/sensitivity Metrics require edges 31–34 when flags set
- [ ] Consistency: `OUTPUTS` ⊆ closure of `CONTAINS_EQUATION` / `USES_ALGORITHM` + `PRODUCES`

---

## 8. Next batches (placeholders)

| Batch | Topic |
|-------|--------|
| 02 | **Governance layer** — three node kinds + 28 edge rows (**35–62**); see [batch-02-governance-nodes-edges.md](batch-02-governance-nodes-edges.md) |
| 03 | **Epistemic triad** — `DomainAssumption`, `ValidityCondition`, `FailureMode` + 26 edge rows (**63–88**); see [batch-03-epistemic-nodes-edges.md](batch-03-epistemic-nodes-edges.md) |
| 04 | **Contextual layer** — 7 kinds, **89–129**; [batch-04-contextual-nodes-edges.md](batch-04-contextual-nodes-edges.md) |
| 05+ | Ingestion, agent edges, export (see repo README) |

---

*End of Batch 01.*
