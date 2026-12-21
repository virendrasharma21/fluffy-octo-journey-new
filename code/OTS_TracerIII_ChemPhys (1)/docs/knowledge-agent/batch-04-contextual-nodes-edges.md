# Batch 04 — Contextual nodes & edges

**Scope:** Seven **contextual** node kinds that anchor **who, where, when, why, and what actually happened** — completing the **20-kind** architecture with **41** new globally numbered edge rows (**Global IDs 89–129**).

**Depends on:** [Batch 01](batch-01-nodes-edges.md) (computational), [Batch 02](batch-02-governance-nodes-edges.md) (governance), [Batch 03](batch-03-epistemic-nodes-edges.md) (epistemic).

**Node kind names (this batch):** `Entity`, `Jurisdiction`, `AssetClass`, `MarketRegime`, `CrisisEvent`, `UseCase`, `Observation`.

---

## 1. Contextual function

| Node | Question |
|------|----------|
| **Entity** | Who (actor, subject, reporter)? |
| **Jurisdiction** | Under what legal system? |
| **AssetClass** | In what instrument domain? |
| **MarketRegime** | In what sustained market state (when, structurally)? |
| **CrisisEvent** | What discrete shock (when, acute)? |
| **UseCase** | For what purpose? |
| **Observation** | What measured value (empirical ground truth)? |

**Observation** is the **only** kind whose purpose is to carry **time-stamped, attributed values** tying concepts to reality. Everything else is classification, norm, or structure.

---

## 2. Node definitions

### 2.1 Entity

**Meaning:** Legal, organizational, or operational **actor**: subject of metrics, bearer of constraints, reporter of facts. The **agent** is an `Entity` with `is_agent: true`, jointly subject to agent rules and cited financial rules.

**Suggested fields:** `name`, `legal_entity_type`, `jurisdiction_of_incorporation`, `reporting_standard`, `regulatory_classification` (G-SIB, SIFI, …), `industry_sector` (e.g. GICS), `sub_industry`, `size_tier`, `is_agent`.

**Examples:** JPMorgan Chase, Apple Inc., Cayman SPV, CalPERS, sovereign issuers; “Financial Analyst Agent v2.3”.

---

### 2.2 Jurisdiction

**Meaning:** Legal / regulatory **territory** — fork for definitions, thresholds, disclosures. Not only countries: supranational, federal vs state, offshore domiciles.

**Suggested fields:** `name`, `geographic_scope`, `applicable_accounting_standard`, `treaty_memberships` (Basel, IOSCO, …), `known_divergences`, `tax_treaty_network_notes`.

**Examples:** US, EU, UK, Hong Kong, Cayman, Connecticut (insurance), Singapore (MAS).

---

### 2.3 AssetClass

**Meaning:** Instrument **category** sharing risk, pricing, regulation, and conventions — explicit scope for valid metrics/models.

**Suggested fields:** `name`, `primary_risk_factors`, `typical_liquidity`, `regulatory_capital_treatment`, `valuation_convention`, `earnings_cyclicality_class`.

**Examples:** Public equities, IG credit, HY, sovereign debt, REITs, PE, commodities, FX, listed/OTC derivatives, structured products, money markets.

---

### 2.4 MarketRegime

**Meaning:** **Historical instance** of sustained market behavior (not an abstract bull/bear type **node** — classify with a field). Makes calibration context explicit.

**Suggested fields:** `name`, `regime_class` (bull, bear, crisis, high_vol, low_rate, inflationary, liquidity_freeze, …), `start_date`, `end_date` (null if ongoing), `defining_characteristics`, `triggering_event_ref` (optional link to `CrisisEvent`).

**Examples:** Great Moderation 1982–2007, GFC 2007–2009, post-GFC low-rate 2009–2021, EU negative rates 2014–2022, post-COVID inflation (2021–present).

---

### 2.5 CrisisEvent

**Meaning:** **Discrete** shock or discontinuity — acute, historically identifiable; anchor for failure and reform.

**Suggested fields:** `name`, `start_date`, `end_date`, `asset_classes_affected`, `peak_stress_metrics`, `primary_failure_mechanism`, `severity_class` (localized / systemic / existential).

**Examples:** Black Monday 1987, AFC 1997, LTCM 1998, Enron wave, GFC, Flash Crash 2010, London Whale, COVID liquidity shock, UK gilt 2022, SVB 2023.

---

### 2.6 UseCase

**Meaning:** **Purpose-specific** deployment context — routes which metrics, models, and checks apply.

**Suggested fields:** `name`, `primary_users`, `decision_stakes`, `regulatory_oversight_level`, `typical_time_horizon`, `known_metric_preferences`, `known_metric_aversions`.

**Examples:** LBO valuation, covenant testing, regulatory capital, reserving, sell-side research, rating assessment, comp design, portfolio risk monitoring, tax optimization, M&A diligence, stress testing, agent financial analysis task.

---

### 2.7 Observation

**Meaning:** **Time-stamped, source-attributed** value for a **Metric** or **Variable**, optionally tied to an **Instrument** or **Entity** subjects — the **ground-truth** layer.

**Suggested fields:** `value`, `unit` / `currency`, `as_of_date`, `period_start`, `period_end`, `filing_version`, `restatement` (`original` \| `restated` \| `amended`), `confidence`, `data_quality_flag`.

**Examples:** Apple FY2024 revenue; JPM CET1 as-of date; SOFR print; VIX peak; agent-produced Net Debt/EBITDA for evaluation.

---

## 3. Edge catalog (41 rows → Global 89–129)

**Local ID** L1–L41 below; **Global ID** = **88 + L**.

### 3.A Internal contextual (L1–L14 → G89–G102)

#### Entity ↔ Entity

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 1 | 89 | `SUBSIDIARY_OF` | Entity | Entity | N:1 | Control hierarchy |
| 2 | 90 | `COUNTERPARTY_TO` | Entity | Entity | M:N | Contractual / trading |

#### Entity → scoping

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 3 | 91 | `INCORPORATED_IN` | Entity | Jurisdiction | N:1 | Legal domicile |
| 4 | 92 | `REPORTS_IN` | Entity | Jurisdiction | N:M | Filing venues |
| 5 | 93 | `OPERATES_IN` | Entity | AssetClass | M:N | Active domains (**see §5 homonyms**) |
| 6 | 94 | `ENGAGES_IN` | Entity | UseCase | M:N | Activities / workflows |
| 7 | 95 | `AFFECTED_BY` | Entity | CrisisEvent | M:N | Material impact |

#### MarketRegime ↔ MarketRegime

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 8 | 96 | `TRANSITIONS_TO` | MarketRegime | MarketRegime | 1:1 | Sequential regime change |

#### CrisisEvent ↔ temporal

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 9 | 97 | `TRIGGERS` | CrisisEvent | MarketRegime | M:N | Shock starts / shifts regime |
| 10 | 98 | `CASCADES_TO` | CrisisEvent | CrisisEvent | M:N | Crisis chains (**see §5 homonyms**) |

#### UseCase → AssetClass

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 11 | 99 | `APPLIED_TO` | UseCase | AssetClass | M:N | Practice domains |

#### Observation

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 12 | 100 | `PERTAINS_TO` | Observation | Entity | N:1 | Subject of fact |
| 13 | 101 | `PRODUCED_BY` | Observation | Entity | N:1 | Author (may ≠ subject) |
| 14 | 102 | `RESTATES` | Observation | Observation | 1:1 | Amendment chain |

---

### 3.B Contextual ↔ computational (L15–L28 → G103–G116)

#### FinancialInstrument ↔ contextual

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 15 | 103 | `ISSUED_BY` | FinancialInstrument | Entity | N:1 | Issuer |
| 16 | 104 | `HELD_BY` | FinancialInstrument | Entity | N:M | Holders |
| 17 | 105 | `CLASSIFIED_AS` | FinancialInstrument | AssetClass | N:M | Taxonomy (hybrids: M:N) |
| 18 | 106 | `TRADED_IN` | FinancialInstrument | Jurisdiction | N:M | Listing / execution venues |

#### Model ↔ contextual

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 19 | 107 | `CALIBRATED_DURING` | Model | MarketRegime | M:N | Calibration data regime |
| 20 | 108 | `BROKE_DURING` | Model | CrisisEvent | M:N | Known breakdown episodes |
| 21 | 109 | `EMPLOYED_IN` | Model | UseCase | M:N | Standard practice contexts |

#### Entity ↔ Model

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 22 | 110 | `USES` | Entity | Model | M:N | Deployment (incl. agents) |

#### Metric ↔ contextual

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 23 | 111 | `USED_IN` | Metric | UseCase | M:N | Purpose-appropriate metric |
| 24 | 112 | `STANDARD_IN` | Metric | AssetClass | M:N | Domain norms |

#### Index ↔ contextual

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 25 | 113 | `TRACKS` | Index | AssetClass | N:M | Representative domains |

#### Observation ↔ computational

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 26 | 114 | `MEASURES` | Observation | Metric | N:1 | Value of metric concept |
| 27 | 115 | `RECORDS` | Observation | Variable | N:1 | Value of variable |
| 28 | 116 | `OF_INSTRUMENT` | Observation | FinancialInstrument | N:1 | Instrument-level fact |

---

### 3.C Contextual ↔ governance (L29–L36 → G117–G124)

#### Entity ↔ governance

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 29 | 117 | `SUBJECT_TO` | Entity | StandardRule | M:N | Compliance obligation |
| 30 | 118 | `REGULATED_BY` | Entity | RegulatoryBody | M:N | Supervision |

#### RegulatoryBody ↔ Jurisdiction

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 31 | 119 | `OPERATES_IN` | RegulatoryBody | Jurisdiction | N:M | Authority geography (**§5 homonyms**) |

#### StandardRule ↔ Jurisdiction

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 32 | 120 | `APPLIES_IN` | StandardRule | Jurisdiction | N:M | Force of law / standard by venue |

#### CrisisEvent → StandardRule

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 33 | 121 | `TRIGGERED_REFORM` | CrisisEvent | StandardRule | M:N | Reform causation |

#### UseCase → StandardRule

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 34 | 122 | `GOVERNED_BY` | UseCase | StandardRule | M:N | Oversight for that purpose |

#### Observation ↔ governance

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 35 | 123 | `SOURCED_FROM` | Observation | ProvenanceSource | N:M | Extraction chain |
| 36 | 124 | `COMPUTED_UNDER` | Observation | StandardRule | N:1 | GAAP / Basel / … under which computed |

---

### 3.D Contextual ↔ epistemic (L37–L41 → G125–G129)

Realizes Batch 03 §5 forward references (`HOLDS_DURING` supersedes draft name `CORRESPONDS_TO`).

| L | G | Edge | From | To | Card | Meaning |
|---:|---:|------|------|-----|------|---------|
| 37 | 125 | `VIOLATED_DURING` | DomainAssumption | CrisisEvent | M:N | Empirical falsification |
| 38 | 126 | `OBSERVED_DURING` | FailureMode | CrisisEvent | M:N | Forensic manifestation |
| 39 | 127 | `HOLDS_DURING` | ValidityCondition | MarketRegime | M:N | Regime-conditional satisfaction |
| 40 | 128 | `SCOPED_TO` | DomainAssumption | AssetClass | M:N | Where assumption invoked |
| 41 | 129 | `AFFECTS` | FailureMode | AssetClass | M:N | Primary impact domains |

---

## 4. Observation hub

Edges **from** `Observation` **into** other layers (high-volume query entry):

| Edge | Target kind | Layer |
|------|-------------|--------|
| `MEASURES` | Metric | Computational |
| `RECORDS` | Variable | Computational |
| `OF_INSTRUMENT` | FinancialInstrument | Computational |
| `PERTAINS_TO` | Entity | Contextual |
| `PRODUCED_BY` | Entity | Contextual |
| `SOURCED_FROM` | ProvenanceSource | Governance |
| `COMPUTED_UNDER` | StandardRule | Governance |
| `RESTATES` | Observation | Contextual |

---

## 5. Homonymous `EdgeKind` strings (disambiguate by triple)

| Kind | Batch | Endpoints |
|------|-------|-----------|
| `CASCADES_TO` | 03 | `FailureMode` → `FailureMode` |
| `CASCADES_TO` | 04 | `CrisisEvent` → `CrisisEvent` |
| `OPERATES_IN` | 04 | `Entity` → `AssetClass` |
| `OPERATES_IN` | 04 | `RegulatoryBody` → `Jurisdiction` |

Validators **must** key on **`(EdgeKind, from_kind, to_kind)`**, not the label alone.

---

## 6. Adjacency matrix (20×20)

Abbreviations: **RB** = `RegulatoryBody`, **Std** = `StandardRule`, **Prov** = `ProvenanceSource`, **DA/VC/FM** = epistemic, **Ent** = `Entity`, **Jur** = `Jurisdiction`, **AC** = `AssetClass`, **MR** = `MarketRegime`, **CE** = `CrisisEvent`, **UC** = `UseCase`, **Obs** = `Observation**.  
Cell = at least one **named** edge exists in **either** direction (Batches 01–04).

|  | Var | Eq | Algo | Met | Mod | Inst | Idx | RB | Std | Prov | DA | VC | FM | Ent | Jur | AC | MR | CE | UC | Obs |
|--|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Var** | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | | | | ✓ | ✓ | | | | | | | ✓ |
| **Eq** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | ✓ | ✓ | ✓ | | | | | | | |
| **Algo** | ✓ | ✓ | ✓ | ✓ | ✓ | | ✓ | | ✓ | ✓ | ✓ | ✓ | ✓ | | | | | | | |
| **Met** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | | ✓ | ✓ | | | ✓ | | | ✓ | ✓ |
| **Mod** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | | ✓ | ✓ | ✓ | |
| **Inst** | ✓ | ✓ | | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | | | | ✓ | ✓ | ✓ | | | | ✓ |
| **Idx** | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | | ✓ | | | | | | | ✓ | | | | |
| **RB** | | | | | | | | ✓ | ✓ | ✓ | | | | | ✓ | | | | | |
| **Std** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | | ✓ | ✓ | ✓ |
| **Prov** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | | | | | | | ✓ |
| **DA** | | ✓ | ✓ | | ✓ | | | | ✓ | ✓ | ✓ | ✓ | ✓ | | | ✓ | | ✓ | | |
| **VC** | ✓ | ✓ | ✓ | ✓ | ✓ | | | | ✓ | ✓ | ✓ | | ✓ | | | | ✓ | | | |
| **FM** | ✓ | ✓ | ✓ | ✓ | ✓ | | | | ✓ | ✓ | ✓ | ✓ | ✓ | | | ✓ | | ✓ | | |
| **Ent** | | | | ✓ | ✓ | ✓ | | ✓ | ✓ | | | | | ✓ | ✓ | ✓ | | ✓ | ✓ | ✓ |
| **Jur** | | | | | | ✓ | | ✓ | ✓ | | | | | ✓ | — | | | | | |
| **AC** | | | | ✓ | | ✓ | ✓ | | | | ✓ | | ✓ | ✓ | | — | | | ✓ | |
| **MR** | | | | | ✓ | | | | | | | ✓ | | | | | ✓ | ✓ | | |
| **CE** | | | | | ✓ | | | | ✓ | | ✓ | | ✓ | ✓ | | | ✓ | ✓ | | |
| **UC** | | | | ✓ | ✓ | | | | ✓ | | | | | ✓ | | ✓ | | | — | |
| **Obs** | ✓ | | | ✓ | | ✓ | | | ✓ | ✓ | | | | ✓ | | | | | | ✓ |

---

## 7. Layer rollups and final count

| Layer | Edge rows (global ID ranges) | Cumulative |
|-------|------------------------------|------------|
| Computational (B01) | 34 (**1–34**) | 34 |
| Governance (B02) | 28 (**35–62**) | 62 |
| Epistemic (B03) | 26 (**63–88**) | 88 |
| Contextual (B04) | 41 (**89–129**) | **129** |

**20 node kinds. 129 globally numbered edge rows.** Same `EdgeKind` string may repeat across rows; use **triples** and optional **global row id** in storage.

---

## 8. Illustrative four-layer query

Matches the narrative traverse (DCF, regime shift, assumptions, checks). **`CHECKED`** (`Observation` → `ValidityCondition`) is **not** in the 129-row catalog — add in a **Batch 05** (agent evaluation) extension or treat as application-level provenance.

```cypher
MATCH (agent:Entity {is_agent: true})-[:USES]->(m:Model {name: "DCF"})
MATCH (agent)-[:PRODUCED]->(response:Observation)-[:PERTAINS_TO]->(acme:Entity {name: "Acme Corp"})
MATCH (response)-[:MEASURES]->(met:Metric)
MATCH (m)-[:CALIBRATED_DURING]->(old:MarketRegime {name: "Great Moderation"})
MATCH (current:MarketRegime {name: "Post-COVID Inflationary Regime"})
MATCH (m)-[:ASSUMES]->(da:DomainAssumption)
OPTIONAL MATCH (da)-[:VIOLATED_DURING]->(crisis:CrisisEvent)
  WHERE crisis.start_date > old.end_date
OPTIONAL MATCH (da)-[:MANIFESTS_AS]->(fm:FailureMode)
OPTIONAL MATCH (fm)-[:CASCADES_TO]->(cascade:FailureMode)
MATCH (m)-[:VALID_UNDER]->(vc:ValidityCondition)
OPTIONAL MATCH (vc)-[:HOLDS_DURING]->(current)
RETURN m.name AS model,
       collect(DISTINCT da.name) AS assumptions_at_risk,
       collect(DISTINCT fm.name) AS expected_failure_modes,
       collect(DISTINCT cascade.name) AS cascade_risks,
       collect(DISTINCT vc.name) AS required_checks;
```

---

## 9. Implementation checklist

- [ ] Extend `NodeKind` with seven contextual kinds
- [ ] Extend triple validator with rows **89–129**
- [ ] Enforce disambiguation for `CASCADES_TO`, `OPERATES_IN`
- [ ] Optional Batch 05: `CHECKED`, `USED_MODEL`, `MEASURES`-aligned agent output subgraph

---

## 10. Next batches

| Batch | Topic |
|-------|--------|
| 05 | Ingestion, identity, time series keys, `CHECKED` / agent-evaluation edges |
| 06 | Operational playbooks, exports (JSON-LD / LPG), conformance tests on triple matrix |

---

*End of Batch 04.*
