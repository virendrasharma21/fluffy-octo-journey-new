# Batch 02 — Governance nodes & edges

**Scope:** Three **governance** node kinds (authority, rules, documentary sources) and **28** new directed edge kinds that (a) link governance nodes to each other and (b) link governance to the **seven computational** kinds from [Batch 01](batch-01-nodes-edges.md).

**Edge ID convention:** Governance edges are numbered **35–62** globally (continuing after Batch 01’s **1–34**). Within this document, **Local ID** 1–28 matches the narrative sections below; **Global ID** = **34 + Local ID**.

**Out of scope for this batch:** Legal interpretation, jurisdiction-specific compliance automation, or storage bindings.

---

## 1. Node kinds (summary)

| Kind | Role |
|------|------|
| **RegulatoryBody** | Authority that can issue, enforce, or adopt rules; **source** of the governance layer |
| **StandardRule** | Versioned normative directive (accounting, regulation, disclosure, methodology, or agent policy) |
| **ProvenanceSource** | Concrete document or publication that carries legitimacy (“says who?”) |

**Relationship to Batch 01:** Computational nodes (`Variable`, `Equation`, `Algorithm`, `Metric`, `Model`, `FinancialInstrument`, `Index`) are unchanged; this batch **adds** edges that connect **into** them from governance.

---

## 2. Node definitions

### 2.1 RegulatoryBody

**Meaning:** An institution or actor with formal authority to **issue**, **enforce**, or **adjudicate** rules. Governance force originates here.

**Suggested fields**

| Field | Notes |
|-------|--------|
| `name` | Canonical name |
| `jurisdiction` | Legal / geographic scope |
| `mandate_scope` | What domains it controls |
| `instrument_types_covered` | Optional focus (for finance bodies) |
| `enforcement_mechanism` | How compliance is obtained |
| `international_standards_relationship` | e.g. membership in BCBS, IOSCO, etc. |

**Finance examples:** SEC, FASB, IASB, Federal Reserve, BCBS, ESMA, FCA, CFTC.

**Agent / epistemic examples:** deploying organization (issues system policy), platform operator, end user (session authority), graph architect (epistemic rules). *Modeling choice:* represent these as `RegulatoryBody` instances so the **same** `ISSUES` / `ENFORCES` edges apply without new node types.

---

### 2.2 StandardRule

**Meaning:** A **specific, versioned** directive: how items are measured, how entities must behave, or how an agent must operate. “Basel III (2010)” and “Basel III endgame (20XX)” are **different** nodes.

**Kind taxonomy (`kind` field)**

| `kind` | Domain | Typical issuer | Governs |
|--------|--------|----------------|---------|
| `accounting_standard` | Finance | FASB, IASB | Metric recognition / measurement |
| `regulatory_rule` | Finance | SEC, Fed, BCBS | Obligations, capital, conduct |
| `disclosure_requirement` | Finance | SEC, ESMA | Reporting content and timing |
| `methodology` | Finance / index | Index committee, rating agency | Index or rating construction |
| `system_prompt` | Agent | Deploying organization | Agent behavior envelope |
| `platform_policy` | Agent | Platform operator | Output / tool restrictions |
| `user_instruction` | Agent | User (session) | Session-specific behavior |
| `epistemic_rule` | Agent | Graph architect | Reasoning integrity, evidence rules |

**Suggested fields**

| Field | Notes |
|-------|--------|
| `rule_identifier` | Stable code (e.g. ASC 842, IFRS 9) |
| `kind` | One of the taxonomy values above |
| `issuing_body_ref` | Link to `RegulatoryBody` (also reflected by `ISSUES` edge) |
| `effective_date` | |
| `jurisdiction_scope` | |
| `version_identifier` | |
| `supersedes_ref` | Prior `StandardRule` when known |
| `key_changes_from_prior` | Human or structured diff summary |
| `enforcement_consequences` | |
| `exemptions` | |
| `transition_method`, `grandfather_provisions` | |

**Examples:** ASC 842, IFRS 9, Basel III Pillar 2, Volcker Rule, Rule 10b-5, S&P 500 methodology, literal system-prompt text as a rule artifact.

---

### 2.3 ProvenanceSource

**Meaning:** An identifiable **document** or publication that carries authority or influence — the **chain of custody** for “says who?”

**Source type taxonomy (`source_type`)**

| `source_type` | Authority level | Example |
|---------------|-----------------|--------|
| `regulatory` | Mandatory in scope | FASB ASC Topic 820, BCBS 239 |
| `statutory` | Mandatory | Dodd-Frank, Securities Act of 1933 |
| `academic` | Influential | Fama–French (1993), Black–Scholes (1973) |
| `practitioner` | Conventional | JP Morgan RiskMetrics technical doc |
| `methodology_document` | Binding in rating/index scope | S&P Global Ratings methodology (2023) |
| `contractual` | Binding on parties | Credit agreement, ISDA Master |
| `internal` | Org-internal | Model validation report, SR 11-7 filing |
| `system_prompt_document` | Binding on agent | Archived prompt text |

**Suggested fields**

| Field | Notes |
|-------|--------|
| `title` | |
| `source_type` | From taxonomy |
| `issuing_body_or_author` | Text + optional link to `RegulatoryBody` |
| `publication_date` | |
| `binding_authority_level` | Narrative or enum aligned with `source_type` |
| `doi`, `url`, `document_identifier` | Locators |
| `citation` | Preferred cite string |
| `version` | |
| `supersedes_ref` | Prior `ProvenanceSource` edition |

**Examples:** BCBS publications, ISDA 2002 master, academic PDFs, internal policy PDFs, the literal prompt file for a deployed agent.

---

### 2.4 Rule vs document (critical distinction)

- **StandardRule** = abstract **norm** (“what must hold”).
- **ProvenanceSource** = concrete **text** (“where it was published”).

Basel **III** as a rule object is a `StandardRule`; the December 2010 / revised June 2011 **BCBS paper** is a `ProvenanceSource`. Link them with **`CODIFIED_IN`** (and amendments with **`AMENDED_BY`**).

This supports:

- One provenance introducing **many** rules (e.g. omnibus statute).
- One rule documented by **many** sources (guidance, FAQ, letters).
- Academic **provenance** for a **Model** without elevating the paper to a `StandardRule` unless it is also adopted as policy.

---

## 3. Governance spine

```mermaid
flowchart TB
  RB[RegulatoryBody]
  SR[StandardRule]
  PS[ProvenanceSource]

  RB -->|ISSUES| SR
  RB -->|PUBLISHES| PS
  SR -->|CODIFIED_IN| PS
```

**`ENFORCES` / `ADOPTS`:** body ↔ rule (see §4.A). **`AUTHORED_BY`:** provenance ↔ bodies (joint authorship).

---

## 4. Edge catalog (28 kinds, global IDs 35–62)

### 4.A Internal governance (Locals 1–14 → Global 35–48)

#### RegulatoryBody ↔ StandardRule

| Local | Global | Edge | From | To | Cardinality | Meaning |
|------:|-------:|------|------|-----|-------------|---------|
| 1 | 35 | `ISSUES` | RegulatoryBody | StandardRule | 1:N | Creates and owns the rule |
| 2 | 36 | `ENFORCES` | RegulatoryBody | StandardRule | M:N | Monitors compliance (may ≠ issuer) |
| 3 | 37 | `ADOPTS` | RegulatoryBody | StandardRule | M:N | Formally incorporates another body’s standard |

#### RegulatoryBody ↔ RegulatoryBody

| Local | Global | Edge | From | To | Cardinality | Meaning |
|------:|-------:|------|------|-----|-------------|---------|
| 4 | 38 | `OVERSEES` | RegulatoryBody | RegulatoryBody | 1:N | Hierarchy |
| 5 | 39 | `MEMBER_OF` | RegulatoryBody | RegulatoryBody | M:N | Coordination bodies (IOSCO, BCBS, …) |

#### StandardRule ↔ StandardRule

| Local | Global | Edge | From | To | Cardinality | Meaning |
|------:|-------:|------|------|-----|-------------|---------|
| 6 | 40 | `SUPERSEDES` | StandardRule | StandardRule | 1:1 | Version replacement |
| 7 | 41 | `REFERENCES` | StandardRule | StandardRule | M:N | Citation / dependency without replacement |
| 8 | 42 | `CONFLICTS_WITH` | StandardRule | StandardRule | M:N | Incompatible in some contexts; use props: `activation_conditions`, `resolution_convention` |

#### ProvenanceSource ↔ StandardRule

| Local | Global | Edge | From | To | Cardinality | Meaning |
|------:|-------:|------|------|-----|-------------|---------|
| 9 | 43 | `CODIFIED_IN` | StandardRule | ProvenanceSource | 1:N | Official publication(s) of the rule |
| 10 | 44 | `AMENDED_BY` | StandardRule | ProvenanceSource | 1:N | Amendment document(s) |

*Note:* Local 9–10 are stored **from rule → provenance** so batch queries “show me where this rule is published” are outgoing from `StandardRule`.

#### ProvenanceSource ↔ ProvenanceSource

| Local | Global | Edge | From | To | Cardinality | Meaning |
|------:|-------:|------|------|-----|-------------|---------|
| 11 | 45 | `CITES` | ProvenanceSource | ProvenanceSource | M:N | Citation chain |
| 12 | 46 | `SUPERSEDES` | ProvenanceSource | ProvenanceSource | 1:1 | New edition replaces old |

#### RegulatoryBody ↔ ProvenanceSource

| Local | Global | Edge | From | To | Cardinality | Meaning |
|------:|-------:|------|------|-----|-------------|---------|
| 13 | 47 | `PUBLISHES` | RegulatoryBody | ProvenanceSource | 1:N | Issued the document |
| 14 | 48 | `AUTHORED_BY` | ProvenanceSource | RegulatoryBody | N:M | Authorship / joint guidance (broader than `PUBLISHES`) |

---

### 4.B StandardRule → computational (Locals 15–21 → Global 49–55)

From **`StandardRule`** to Batch 01 node kinds:

| Local | Global | Edge | To (Batch 01 kind) | Cardinality | Meaning |
|------:|-------:|------|-------------------|-------------|---------|
| 15 | 49 | `GOVERNS` | Metric | M:N | Measurement / recognition / disclosure obligations |
| 16 | 50 | `PRESCRIBES` | Equation | 1:N | Mandated formula |
| 17 | 51 | `MANDATES` | Algorithm | 1:N | Required procedure |
| 18 | 52 | `APPROVES` | Model | M:N | Regulatory acceptance for a purpose |
| 19 | 53 | `COVERS` | FinancialInstrument | M:N | Scope of instruments |
| 20 | 54 | `DEFINES` | Variable | 1:N | Official definition of an input |
| 21 | 55 | `GOVERNS_CONSTRUCTION` | Index | M:N | Oversight of index construction |

---

### 4.C ProvenanceSource → computational (Locals 22–28 → Global 56–62)

From **`ProvenanceSource`** to Batch 01 kinds:

| Local | Global | Edge | To (Batch 01 kind) | Cardinality | Meaning |
|------:|-------:|------|-------------------|-------------|---------|
| 22 | 56 | `INTRODUCES` | Model | 1:N | First publication of a model |
| 23 | 57 | `DERIVES` | Equation | 1:N | Derivation / proof of formula |
| 24 | 58 | `DEFINES` | Metric | 1:N | Defines the metric (non-regulatory or pre-rule) |
| 25 | 59 | `DEFINES` | Variable | 1:N | Defines measurement / basket / convention |
| 26 | 60 | `DOCUMENTS` | Algorithm | 1:N | Describes the procedure |
| 27 | 61 | `DESCRIBES` | FinancialInstrument | 1:N | Contract / template structure |
| 28 | 62 | `CRITIQUES` | Model **or** Metric | M:N | Documented objection; props: `critique_type`, `severity`, `practitioner_uptake` |

**Index and provenance:** There is **no** dedicated `ProvenanceSource → Index` edge in this catalog. Index construction is typically **`GOVERNS_CONSTRUCTION`** / methodology **`StandardRule`** plus **`CODIFIED_IN`** provenance, and computational links to `Algorithm` / `Equation` on the index node (Batch 01). If you need a direct `DOCUMENTS` → `Index`, treat it as a **Batch 03** schema extension so Batch 02 stays aligned with your stated adjacency.

---

## 5. Agent governance (same edges, different instances)

Agent policies are **`StandardRule`** nodes with `kind ∈ { system_prompt, platform_policy, user_instruction, epistemic_rule }`. Issuers are **`RegulatoryBody`** nodes (org, platform, user, architect).

| Pattern | Edge(s) | Example |
|---------|---------|---------|
| Org issues prompt rule | `ISSUES` | Deploying org → `system_prompt` rule |
| User issues session rule | `ISSUES` | User body → `user_instruction` rule |
| Prompt text as document | `CODIFIED_IN` | Rule → `ProvenanceSource` (`system_prompt_document`) |
| Prompt delegates to Basel | `REFERENCES` | System prompt rule → `regulatory_rule` (Basel III) |
| Prompt governs output metrics | `GOVERNS` | Citations count, max length as **Metric**-like compliance metrics (model as `Metric` nodes if you track them in the graph) |

The **`REFERENCES`** edge from an agent rule to a financial rule is how **delegated authority** is represented: the prompt binds behavior to external standards **by reference** without duplicating their text.

---

## 6. Adjacency matrix (governance × full schema)

Rows: governance kinds. Columns: **all 10** node kinds. Cell = possible edge in **either** direction per batches 01–02.

| | RegBody | StdRule | Provenance | Var | Eq | Algo | Metric | Model | Inst | Index |
|--|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **RegBody** | ✓ | ✓ | ✓ | — | — | — | — | — | — | — |
| **StdRule** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Provenance** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | —* |

\*No **`ProvenanceSource → Index`** edge in **35–62**; index lineage flows via `StandardRule`, `Algorithm`, `Equation`, and Batch 01 index edges.

**Density:** `StandardRule` is the governance **hub** to all computational kinds — rules touch everything. `RegulatoryBody` only links to **governance** nodes in this catalog (it acts **through** rules and publications).

---

## 7. Running edge count

| Layer | Edge kinds | ID range |
|-------|------------|----------|
| Computational (Batch 01) | 34 | **1–34** |
| Governance internal + cross (Batch 02) | 28 | **35–62** |
| **Total** | **62** | |

**Name reuse:** `DEFINES` and `SUPERSEDES` appear in both governance and computational layers **with different Global IDs** and **endpoint kinds** — validation must key on **`(EdgeKind, from_kind, to_kind)`** triples, not edge name alone.

---

## 8. Implementation checklist (for later batches)

- [ ] Extend `NodeKind` with `RegulatoryBody | StandardRule | ProvenanceSource`
- [ ] Extend `EdgeKind` with the 28 names in §4 (Global 35–62)
- [ ] Validation matrices for allowed `(EdgeKind, From, To)` including Batch 01 targets
- [ ] Optional properties: `CONFLICTS_WITH.*`, `CRITIQUES.*`
- [ ] Agent rule nodes: required `kind` + `CODIFIED_IN` to a `system_prompt_document` when text is fixed

---

## 9. Next batches (placeholders)

| Batch | Topic |
|-------|--------|
| 03 | **Epistemic layer** — assumptions, validity, failure modes + governance/computational bindings (**63–88**); see [batch-03-epistemic-nodes-edges.md](batch-03-epistemic-nodes-edges.md) |
| 04 | **Contextual layer** — full 20-node graph; [batch-04-contextual-nodes-edges.md](batch-04-contextual-nodes-edges.md) |
| 05 | Ingestion: identity keys, dedup, `StandardRule` versioning |
| 06 | Agent retrieval, `REFERENCES` expansion, optional extensions |

---

*End of Batch 02.*
