#!/usr/bin/env python3
"""regulatory_subgraph.py — Five-stage polyglot pipeline for jurisdictional constraint subgraph.

Pipeline:
  Pass 1 (Perplexity): Real-time regulatory fact gathering — current statutes,
      effective dates, rule identifiers, divergence status for US/UK/EU.
  Fetch  (Go):         Download raw statutory text from eCFR, EUR-Lex, legislation.gov.uk
                        via go/tracer_kb/cmd/reg_fetch.
  Extract (Rust):      Deterministic extraction of article boundaries, defined terms,
                        thresholds, cross-references via reg_text_extract binary.
  Pass 2 (Grok 4.20):  Structural synthesis — regulatory topology, 5-tier content model,
      cross-jurisdictional conflicts, overlapping authority maps, constraint edges.
  Pass 3 (Claude):     Schema conformance validation, test vector generation (compliance,
      threshold, conflict), legal-grade provenance, layperson summaries,
      final graph-ready JSON that merges into constraint_graph_ir.json.

Usage:
    python3 scripts/regulatory_subgraph.py --pass p1
    python3 scripts/regulatory_subgraph.py --pass fetch
    python3 scripts/regulatory_subgraph.py --pass extract
    python3 scripts/regulatory_subgraph.py --pass p2
    python3 scripts/regulatory_subgraph.py --pass p3
    python3 scripts/regulatory_subgraph.py --pass all
    python3 scripts/regulatory_subgraph.py --pass all --merge

Requires: PERPLEXITY_API_KEY, OPENROUTER_API_KEY, ANTHROPIC_API_KEY
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

import httpx

REPO_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = REPO_ROOT / "data" / "regulatory"
CHECKPOINT_DIR = OUTPUT_DIR / "checkpoints"
CONSTRAINT_GRAPH_PATH = REPO_ROOT / "constraint_graph_ir.json"

PERPLEXITY_URL = "https://api.perplexity.ai/chat/completions"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"

PERPLEXITY_MODEL = "sonar-pro"
GROK_MODEL = "x-ai/grok-4.20"
CLAUDE_MODEL = "claude-opus-4-6"


# ── Regulatory domain specification ─────────────────────────────────────────

REGULATORY_DOMAINS = [
    {
        "area": "derivatives_clearing_and_trading",
        "us_rules": ["Dodd-Frank Title VII", "CFTC Swap Dealer Registration",
                     "SEC Security-Based Swap Rules", "Volcker Rule"],
        "eu_rules": ["EMIR", "EMIR Refit", "MiFID II/MiFIR"],
        "uk_rules": ["UK EMIR (onshored)", "UK MiFID (onshored)",
                     "FCA SYSC sourcebook"],
        "key_conflicts": [
            "CCP recognition and equivalence (EU vs UK CCPs post-Brexit)",
            "Swap dealer registration scope (US extraterritorial reach)",
            "Trading obligation venue scope (MTF/OTF vs SEF)",
            "Substituted compliance vs equivalence frameworks",
        ],
    },
    {
        "area": "prudential_regulation_and_capital",
        "us_rules": ["Basel III US implementation (Federal Reserve)",
                     "Basel III Endgame (proposed)", "Stress Capital Buffer",
                     "GSIB surcharge", "OCC chartering standards"],
        "eu_rules": ["CRR/CRD IV", "CRR II/CRD V", "CRR III",
                     "Pillar 2 requirements (ECB/SSM)"],
        "uk_rules": ["UK CRR (onshored)", "PRA Rulebook",
                     "Edinburgh Reforms capital package",
                     "Strong and Simple framework"],
        "key_conflicts": [
            "Output floor calibration differences",
            "FRTB implementation timeline divergence",
            "Internal models approval standards",
            "Leverage ratio calculation differences",
        ],
    },
    {
        "area": "disclosure_and_reporting",
        "us_rules": ["SEC 10-K/10-Q requirements", "SEC Climate Disclosure Rule",
                     "Reg S-K/S-X", "Form PF (SEC/CFTC)"],
        "eu_rules": ["CSRD", "SFDR", "EU Taxonomy Regulation",
                     "ESEF", "Transparency Directive"],
        "uk_rules": ["UK SDR", "FCA Listing Rules", "UK Taxonomy (proposed)",
                     "TCFD-aligned disclosures"],
        "key_conflicts": [
            "US GAAP vs IFRS measurement divergence",
            "Sustainability disclosure scope and materiality definitions",
            "Dual-listed company overlapping requirements",
            "Form vs substance: principle-based (UK/EU) vs rules-based (US)",
        ],
    },
    {
        "area": "aml_kyc_and_data",
        "us_rules": ["BSA/AML (FinCEN)", "Corporate Transparency Act / BOI",
                     "OFAC sanctions", "GLBA (financial privacy)"],
        "eu_rules": ["AMLD 5/6", "AMLA (new EU AML Authority)",
                     "GDPR (data/privacy interaction)", "MiCA (crypto AML)"],
        "uk_rules": ["UK MLR 2017 (amended)", "UK GDPR (diverging)",
                     "FCA Financial Crime Guide",
                     "Sanctions and Anti-Money Laundering Act 2018"],
        "key_conflicts": [
            "Beneficial ownership thresholds (US 25% vs EU 25% vs UK 25% with PSC)",
            "PEP definitions and scope differences",
            "Cross-border data transfer constraints (GDPR vs US)",
            "Crypto asset AML scope divergence",
        ],
    },
    {
        "area": "market_conduct_and_investor_protection",
        "us_rules": ["Securities Act 1933/1934", "Regulation Best Interest",
                     "Investment Advisers Act 1940", "FINRA rules"],
        "eu_rules": ["MiFID II investor protection", "PRIIPs KID",
                     "AIFMD", "UCITS"],
        "uk_rules": ["FCA Consumer Duty", "FCA COBS", "UK PRIIPs (diverging)",
                     "FCA FUND sourcebook"],
        "key_conflicts": [
            "Suitability vs best interest standards",
            "PRIIPs methodology divergence UK vs EU",
            "Third-country fund marketing (AIFMD passporting loss)",
            "Retail investor classification differences",
        ],
    },
]

JURISDICTIONS = [
    {"id": "jur:us-federal", "name": "United States — Federal",
     "geographic_scope": "United States of America",
     "level": "federal",
     "applicable_accounting_standard": "US GAAP (ASC)",
     "treaty_memberships": ["IOSCO", "BCBS", "FSB", "FATF"]},
    {"id": "jur:eu", "name": "European Union",
     "geographic_scope": "EU 27 member states",
     "level": "supranational",
     "applicable_accounting_standard": "IFRS (as endorsed by EU)",
     "treaty_memberships": ["IOSCO", "BCBS", "FSB", "FATF", "EEA"]},
    {"id": "jur:uk", "name": "United Kingdom",
     "geographic_scope": "England, Wales, Scotland, Northern Ireland",
     "level": "federal",
     "applicable_accounting_standard": "UK-adopted IFRS / FRS 102",
     "treaty_memberships": ["IOSCO", "BCBS", "FSB", "FATF"],
     "known_divergences": "Post-Brexit onshored EU law under Smarter Regulatory Framework; incremental divergence since Jan 2021"},
]

REGULATORY_BODIES = [
    {"id": "regbody:sec", "name": "SEC", "full_name": "U.S. Securities and Exchange Commission",
     "jurisdiction": "jur:us-federal", "mandate_scope": "Securities markets, public company disclosure, investment advisers",
     "instrument_types_covered": ["equities", "security-based swaps", "investment funds", "municipal securities"],
     "enforcement_mechanism": "Civil enforcement actions, administrative proceedings, disgorgement",
     "international_standards_relationship": "IOSCO member, bilateral MoUs"},
    {"id": "regbody:cftc", "name": "CFTC", "full_name": "U.S. Commodity Futures Trading Commission",
     "jurisdiction": "jur:us-federal", "mandate_scope": "Derivatives, commodities, futures, swap dealers",
     "instrument_types_covered": ["futures", "options on futures", "swaps (non-security-based)"],
     "enforcement_mechanism": "Civil enforcement, administrative actions, whistleblower program",
     "international_standards_relationship": "IOSCO member, CFTC substituted compliance framework"},
    {"id": "regbody:fed", "name": "Federal Reserve", "full_name": "Board of Governors of the Federal Reserve System",
     "jurisdiction": "jur:us-federal", "mandate_scope": "Bank holding companies, systemically important FIs, monetary policy",
     "instrument_types_covered": ["bank capital instruments", "repo", "reserves"],
     "enforcement_mechanism": "Supervisory actions, consent orders, CCAR/DFAST stress testing",
     "international_standards_relationship": "BCBS member, FSB member"},
    {"id": "regbody:occ", "name": "OCC", "full_name": "Office of the Comptroller of the Currency",
     "jurisdiction": "jur:us-federal", "mandate_scope": "National bank chartering and supervision",
     "instrument_types_covered": ["bank deposits", "bank lending", "trust services"],
     "enforcement_mechanism": "Supervisory actions, consent orders, chartering authority",
     "international_standards_relationship": "BCBS participant"},
    {"id": "regbody:fdic", "name": "FDIC", "full_name": "Federal Deposit Insurance Corporation",
     "jurisdiction": "jur:us-federal", "mandate_scope": "Deposit insurance, bank resolution authority",
     "instrument_types_covered": ["insured deposits", "bank holding company debt (resolution)"],
     "enforcement_mechanism": "Deposit insurance, orderly liquidation authority (OLA)",
     "international_standards_relationship": "FSB member (resolution)"},
    {"id": "regbody:finra", "name": "FINRA", "full_name": "Financial Industry Regulatory Authority",
     "jurisdiction": "jur:us-federal", "mandate_scope": "Broker-dealer conduct (SRO)",
     "instrument_types_covered": ["equities", "corporate bonds", "options (listed)"],
     "enforcement_mechanism": "Disciplinary actions, fines, bars, arbitration",
     "international_standards_relationship": "SRO — not federal agency but functionally regulatory"},
    {"id": "regbody:fincen", "name": "FinCEN", "full_name": "Financial Crimes Enforcement Network",
     "jurisdiction": "jur:us-federal", "mandate_scope": "AML/CFT, BSA administration, beneficial ownership",
     "instrument_types_covered": ["all financial transactions above thresholds"],
     "enforcement_mechanism": "CTRs, SARs, civil money penalties, BOI reporting enforcement",
     "international_standards_relationship": "FATF member through US delegation, Egmont Group"},
    {"id": "regbody:esma", "name": "ESMA", "full_name": "European Securities and Markets Authority",
     "jurisdiction": "jur:eu", "mandate_scope": "Securities markets, CCPs, trade repositories, benchmarks",
     "instrument_types_covered": ["equities", "bonds", "derivatives", "structured products", "crypto-assets (MiCA)"],
     "enforcement_mechanism": "Direct supervision (CRAs, TRs), binding technical standards, peer reviews",
     "international_standards_relationship": "IOSCO Board member, equivalence assessments"},
    {"id": "regbody:eba", "name": "EBA", "full_name": "European Banking Authority",
     "jurisdiction": "jur:eu", "mandate_scope": "Banking regulation, prudential standards, resolution",
     "instrument_types_covered": ["bank capital", "bank deposits", "covered bonds"],
     "enforcement_mechanism": "Binding technical standards, stress tests, supervisory convergence",
     "international_standards_relationship": "BCBS observer, EBA-PRA MoU"},
    {"id": "regbody:ecb-ssm", "name": "ECB/SSM", "full_name": "European Central Bank — Single Supervisory Mechanism",
     "jurisdiction": "jur:eu", "mandate_scope": "Direct supervision of significant credit institutions in eurozone",
     "instrument_types_covered": ["bank capital", "bank lending", "reserves"],
     "enforcement_mechanism": "Pillar 2 requirements, SREP, fit and proper assessments",
     "international_standards_relationship": "BCBS member, FSB member"},
    {"id": "regbody:eiopa", "name": "EIOPA",
     "full_name": "European Insurance and Occupational Pensions Authority",
     "jurisdiction": "jur:eu", "mandate_scope": "Insurance supervision, Solvency II, IORP",
     "instrument_types_covered": ["insurance contracts", "reinsurance", "pension schemes"],
     "enforcement_mechanism": "Technical standards, peer reviews, crisis coordination",
     "international_standards_relationship": "IAIS member"},
    {"id": "regbody:fca", "name": "FCA", "full_name": "Financial Conduct Authority",
     "jurisdiction": "jur:uk", "mandate_scope": "Conduct regulation for all UK financial services firms",
     "instrument_types_covered": ["equities", "bonds", "derivatives", "funds", "insurance (conduct)", "crypto (prospective)"],
     "enforcement_mechanism": "Authorisation, enforcement actions, fines, Consumer Duty",
     "international_standards_relationship": "IOSCO Board member, bilateral MoUs with SEC/CFTC/ESMA"},
    {"id": "regbody:pra", "name": "PRA", "full_name": "Prudential Regulation Authority (Bank of England)",
     "jurisdiction": "jur:uk", "mandate_scope": "Prudential supervision of banks, insurers, major investment firms",
     "instrument_types_covered": ["bank capital instruments", "insurance capital", "MREL-eligible debt"],
     "enforcement_mechanism": "Supervisory actions, capital add-ons, s166 skilled persons reviews",
     "international_standards_relationship": "BCBS member, FSB member, PRA-EBA MoU"},
]


def _backoff(attempt: int) -> None:
    time.sleep(min(2 ** (attempt + 1), 16))


def _checkpoint(pass_id: str, key: str) -> Path:
    d = CHECKPOINT_DIR / pass_id
    d.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^a-z0-9_]", "_", key.lower())[:180]
    return d / f"{safe}.json"


def _is_done(pass_id: str, key: str) -> bool:
    return _checkpoint(pass_id, key).exists()


def _save(pass_id: str, key: str, data: Any) -> None:
    _checkpoint(pass_id, key).write_text(json.dumps(data, ensure_ascii=False, indent=2))


def _load(pass_id: str, key: str) -> Any:
    return json.loads(_checkpoint(pass_id, key).read_text())


def _strip_json_fences(text: str) -> str:
    """Remove markdown code fences from LLM JSON output."""
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\s*```\s*$", "", text, flags=re.MULTILINE)
    return text.strip()


# ── API callers ─────────────────────────────────────────────────────────────


def _perplexity(api_key: str, system: str, user: str,
                max_tokens: int = 4096) -> str:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    body = {
        "model": PERPLEXITY_MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "max_tokens": max_tokens,
        "temperature": 0.1,
        "return_citations": True,
    }
    for attempt in range(3):
        try:
            with httpx.Client(timeout=120.0) as h:
                r = h.post(PERPLEXITY_URL, headers=headers, json=body)
                r.raise_for_status()
            data = r.json()
            content = data["choices"][0]["message"]["content"]
            citations = data.get("citations", [])
            return json.dumps({"content": content, "citations": citations})
        except Exception as e:
            print(f"  [Perplexity] attempt {attempt+1}: {e}", file=sys.stderr)
            if attempt == 2:
                raise
            _backoff(attempt)
    return "{}"


def _grok(api_key: str, system: str, user: str,
          max_tokens: int = 16384) -> str:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/tracer-iii",
    }
    body = {
        "model": GROK_MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "max_tokens": max_tokens,
        "temperature": 0.2,
    }
    for attempt in range(3):
        try:
            with httpx.Client(timeout=300.0) as h:
                r = h.post(OPENROUTER_URL, headers=headers, json=body)
                r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
        except Exception as e:
            print(f"  [Grok] attempt {attempt+1}: {e}", file=sys.stderr)
            if attempt == 2:
                raise
            _backoff(attempt)
    return ""


def _claude(api_key: str, system: str, user: str,
            max_tokens: int = 16384) -> str:
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    body = {
        "model": CLAUDE_MODEL,
        "max_tokens": max_tokens,
        "temperature": 0,
        "system": system,
        "messages": [{"role": "user", "content": user}],
    }
    for attempt in range(3):
        try:
            with httpx.Client(timeout=300.0) as h:
                r = h.post(ANTHROPIC_URL, headers=headers, json=body)
                if r.status_code in (400, 401):
                    raise RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
                r.raise_for_status()
            return "".join(
                b["text"] for b in r.json().get("content", [])
                if b.get("type") == "text"
            )
        except Exception as e:
            print(f"  [Claude] attempt {attempt+1}: {e}", file=sys.stderr)
            if attempt == 2:
                raise
            _backoff(attempt + 1)
    return ""


# ── Pass 1: Perplexity — Real-time regulatory fact gathering ───────────────


P1_SYSTEM = """You are a financial regulation research assistant. Your job is to
provide accurate, current factual information about financial regulations across
the US, UK, and EU jurisdictions. Include:
- Official rule/statute identifiers and citations
- Effective dates and transition timelines
- Current enforcement status
- Recent amendments or proposed changes
- Equivalence determinations and substituted compliance status
Always cite your sources. Be precise about dates and legal citations."""

P1_QUERY_TEMPLATE = """Research the following regulatory area for US/UK/EU financial regulation:

**Area:** {area}

**US rules to research:** {us_rules}
**EU rules to research:** {eu_rules}
**UK rules to research:** {uk_rules}

**Key conflict areas to investigate:**
{conflicts}

For each rule, provide:
1. Full official name and citation (e.g., "Regulation (EU) No 648/2012 (EMIR)")
2. Current effective date and any pending amendments with dates
3. Issuing regulatory body
4. Scope of instruments/entities covered
5. Key thresholds and quantitative requirements
6. Current equivalence/substituted compliance status between US↔EU, US↔UK, EU↔UK
7. Post-Brexit divergence status for UK onshored rules (aligned / diverging / diverged)
8. Any enforcement actions or notable guidance from 2024-2026

Return detailed factual findings. This will feed into a knowledge graph."""


def run_p1(pplx_key: str) -> dict[str, Any]:
    print("[P1] Perplexity — regulatory fact gathering", file=sys.stderr)
    all_results: dict[str, Any] = {}

    for domain in REGULATORY_DOMAINS:
        area = domain["area"]
        key = f"p1_{area}"

        if _is_done("p1", key):
            print(f"  [P1] {area}: cached", file=sys.stderr)
            all_results[area] = _load("p1", key)
            continue

        conflicts_text = "\n".join(f"  - {c}" for c in domain["key_conflicts"])
        query = P1_QUERY_TEMPLATE.format(
            area=area.replace("_", " ").title(),
            us_rules=", ".join(domain["us_rules"]),
            eu_rules=", ".join(domain["eu_rules"]),
            uk_rules=", ".join(domain["uk_rules"]),
            conflicts=conflicts_text,
        )

        print(f"  [P1] researching: {area}", file=sys.stderr)
        raw = _perplexity(pplx_key, P1_SYSTEM, query, max_tokens=4096)
        result = json.loads(raw)
        all_results[area] = result
        _save("p1", key, result)
        time.sleep(2)

    output = {
        "pass": "p1",
        "model": PERPLEXITY_MODEL,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "domains": all_results,
    }
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "p1_regulatory_facts.json").write_text(
        json.dumps(output, indent=2, ensure_ascii=False)
    )
    print(f"  [P1] complete: {len(all_results)} domains researched", file=sys.stderr)
    return output


# ── Pass 2: Grok 4.20 — Structural synthesis ──────────────────────────────


P2_SYSTEM = """You are a financial regulatory graph architect. You produce structured
JSON representations of regulatory relationships for a knowledge graph.

The graph schema uses these node types:
- REGULATORY_BODY: Institution with authority to issue/enforce rules
- STANDARD_RULE: Specific versioned regulation/statute/directive
- JURISDICTION: Legal territory where rules apply
- PROCEDURE_STEP: Existing computational nodes in the graph (formulas/calculations)

Edge types available:
- ISSUES: RegulatoryBody → StandardRule
- ENFORCES: RegulatoryBody → StandardRule
- ADOPTS: RegulatoryBody → StandardRule
- OVERSEES: RegulatoryBody → RegulatoryBody
- MEMBER_OF: RegulatoryBody → RegulatoryBody (coordination bodies)
- SUPERSEDES: StandardRule → StandardRule
- REFERENCES: StandardRule → StandardRule
- CONFLICTS_WITH: StandardRule → StandardRule (with activation_conditions, resolution_convention)
- APPLIES_IN: StandardRule → Jurisdiction
- OPERATES_IN: RegulatoryBody → Jurisdiction
- GOVERNS: StandardRule → Metric (links to computational layer)
- COVERS: StandardRule → FinancialInstrument
- SUBJECT_TO: Entity → StandardRule
- REGULATED_BY: Entity → RegulatoryBody

Additional edge type for post-Brexit modeling:
- DERIVED_FROM: StandardRule → StandardRule (UK onshored from EU, with divergence_status)

For CONFLICTS_WITH edges, always include:
- activation_conditions: when the conflict materializes
- resolution_convention: how it is resolved in practice

## Five-tier content model for StandardRule nodes

Every StandardRule must include all 5 tiers:

1. **verbatim_statutory_text**: Exact operative language from the official source.
   Extract the precise statutory/regulatory text — do NOT paraphrase this tier.
2. **authoritative_paraphrase**: Concise restatement with exact citation.
   Format: "<paraphrase> (Source: <regulation> Art./§ <number>)"
3. **structured_extraction**: Machine-readable fields extracted from the text:
   - operative_language: the requirement/prohibition/obligation
   - thresholds: [{name, value, unit, comparator, provision}]
   - defined_terms: [{term, definition, source_section}]
   - scope: {entities, instruments, jurisdictions}
4. **legal_provenance**: Exact legal citations enabling audit trail:
   - us: CFR parts (e.g., "12 CFR § 217.10(a)(1)")
   - eu: CRR/CRD articles (e.g., "CRR Art. 92(1)(a)")
   - uk: PRA rulebook refs (e.g., "PRA Rulebook, Internal Capital Adequacy Assessment, 3.1")
5. **layperson_summary**: Plain-English explanation suitable for non-specialists.

Return ONLY valid JSON."""

P2_QUERY_TEMPLATE = """Using the regulatory research below, produce a structured graph
of StandardRule nodes and their relationships.

## Existing regulatory bodies (pre-defined, use these IDs):
{regbodies_json}

## Existing jurisdictions (pre-defined, use these IDs):
{jurisdictions_json}

## Perplexity research findings:
{research}

## Domain: {area}

Produce a JSON object with:
{{
  "standard_rules": [
    {{
      "id": "rule:<short_identifier>",
      "name": "Official Short Name",
      "full_name": "Full official name with citation",
      "rule_kind": "regulatory_rule|accounting_standard|disclosure_requirement|methodology",
      "rule_identifier": "Official citation (e.g., Regulation (EU) No 648/2012)",
      "issuing_body_ref": "<regbody id from list above>",
      "effective_date": "YYYY-MM-DD or null",
      "jurisdiction_scope_text": "Description of where it applies",
      "version_identifier": "Current version/amendment",
      "supersedes_ref": "rule:<id> or null",
      "key_changes_from_prior": "Summary of key changes or null",
      "enforcement_consequences": "What happens on non-compliance",
      "exemptions": "Notable exemptions or null",
      "key_thresholds": {{"threshold_name": "value"}},
      "instrument_scope": ["list of instrument types covered"],
      "entity_scope": "What entities are subject to this rule",
      "divergence_status": "aligned|diverging|diverged (for UK onshored only, null otherwise)",
      "divergence_from_ref": "rule:<eu_source_id> or null (for UK onshored only)",
      "description": "Concise description of what this rule requires",
      "tier_1_verbatim_statutory_text": "Exact operative language from the official source",
      "tier_2_authoritative_paraphrase": "Concise restatement (Source: <regulation> Art./§ <number>)",
      "tier_3_structured_extraction": {{
        "operative_language": "the requirement/prohibition/obligation",
        "thresholds": [{{"name": "...", "value": "...", "unit": "...", "comparator": ">=", "provision": "..."}}],
        "defined_terms": [{{"term": "...", "definition": "...", "source_section": "..."}}],
        "scope": {{"entities": "...", "instruments": "...", "jurisdictions": "..."}}
      }},
      "tier_4_legal_provenance": {{
        "primary_citation": "e.g., 12 CFR § 217.10(a)(1) or CRR Art. 92(1)(a)",
        "cfr_parts": ["12 CFR Part 217"],
        "crr_articles": ["Art. 92(1)"],
        "pra_rulebook_refs": ["Internal Capital Adequacy Assessment 3.1"],
        "legislative_history": "key amendments with dates"
      }},
      "tier_5_layperson_summary": "Plain-English explanation for non-specialists"
    }}
  ],
  "edges": [
    {{
      "from": "<node_id>",
      "to": "<node_id>",
      "edge_type": "ISSUES|ENFORCES|ADOPTS|CONFLICTS_WITH|SUPERSEDES|REFERENCES|APPLIES_IN|DERIVED_FROM",
      "properties": {{}}
    }}
  ],
  "cross_jurisdictional_conflicts": [
    {{
      "rule_a": "rule:<id>",
      "rule_b": "rule:<id>",
      "conflict_type": "overlapping_scope|contradictory_requirement|gap|threshold_mismatch",
      "activation_conditions": "When does this conflict materialize?",
      "resolution_convention": "How is it resolved in practice?",
      "affected_entity_types": ["swap_dealer", "bank", "fund_manager"],
      "stressor_value": "HIGH|MEDIUM|LOW (difficulty for RLVR training)"
    }}
  ],
  "computational_links": [
    {{
      "rule_id": "rule:<id>",
      "procedure_step_pattern": "func_name pattern that this rule governs",
      "link_type": "GOVERNS|PRESCRIBES|MANDATES",
      "description": "How this rule connects to the computational graph"
    }}
  ]
}}

Be thorough. Include ALL rules mentioned in the research. Map every cross-jurisdictional
conflict. Identify which existing computational procedures these rules govern."""


def run_p2(or_key: str) -> dict[str, Any]:
    print("[P2] Grok 4.20 — structural synthesis", file=sys.stderr)

    p1_path = OUTPUT_DIR / "p1_regulatory_facts.json"
    if not p1_path.exists():
        print("  [P2] p1_regulatory_facts.json not found — run p1 first",
              file=sys.stderr)
        sys.exit(1)
    p1_data = json.loads(p1_path.read_text())

    regbodies_json = json.dumps(
        [{"id": rb["id"], "name": rb["name"], "full_name": rb["full_name"],
          "jurisdiction": rb["jurisdiction"]}
         for rb in REGULATORY_BODIES], indent=2
    )
    jurisdictions_json = json.dumps(
        [{"id": j["id"], "name": j["name"], "level": j["level"]}
         for j in JURISDICTIONS], indent=2
    )

    all_results: dict[str, Any] = {}

    for domain in REGULATORY_DOMAINS:
        area = domain["area"]
        key = f"p2_{area}"

        if _is_done("p2", key):
            print(f"  [P2] {area}: cached", file=sys.stderr)
            all_results[area] = _load("p2", key)
            continue

        research = p1_data["domains"].get(area, {})
        research_text = research.get("content", "") if isinstance(research, dict) else str(research)

        query = P2_QUERY_TEMPLATE.format(
            regbodies_json=regbodies_json,
            jurisdictions_json=jurisdictions_json,
            research=research_text[:12000],
            area=area.replace("_", " ").title(),
        )

        print(f"  [P2] synthesizing: {area}", file=sys.stderr)
        raw = _grok(or_key, P2_SYSTEM, query, max_tokens=16384)
        cleaned = _strip_json_fences(raw)

        try:
            result = json.loads(cleaned)
        except json.JSONDecodeError:
            print(f"  [P2] WARNING: {area} — JSON parse failed, saving raw",
                  file=sys.stderr)
            result = {"raw": cleaned, "parse_error": True}

        all_results[area] = result
        _save("p2", key, result)
        time.sleep(3)

    output = {
        "pass": "p2",
        "model": GROK_MODEL,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "domains": all_results,
    }
    (OUTPUT_DIR / "p2_structural_synthesis.json").write_text(
        json.dumps(output, indent=2, ensure_ascii=False)
    )
    print(f"  [P2] complete: {len(all_results)} domains synthesized",
          file=sys.stderr)
    return output


# ── Pass 3: Claude — Validation, test vectors, final graph JSON ────────────


P3_SYSTEM = """You are the schema conformance validator for TRACER KB, an RLVR
training data generator for financial domain reasoning. Your job is to take
structured regulatory graph data and produce final, validated graph nodes and
edges that conform exactly to the TRACER KB ontological schema.

The constraint graph IR schema requires:
- Nodes have: id, node_type, visibility, verification, d_c_weight, never_stated, plus type-specific fields
- Edges have: from, to, edge_type, binding (hard|soft), plus optional properties
- Every StandardRule node MUST have at least one test_vector

For regulatory nodes, use these node_types:
- "REGULATORY_BODY" for regulators
- "STANDARD_RULE" for regulations/rules/statutes
- "JURISDICTION" for legal territories

For RLVR training data quality:
- Test vectors must be machine-verifiable (yes/no or value comparison)
- Conflicts between rules are HIGH-VALUE for training: they create natural
  multi-constraint pressure where the model must identify which rule applies
- Jurisdictional ambiguity scenarios are prime stressor material
- Post-Brexit divergence creates temporal trap scenarios

Return ONLY valid JSON. No prose."""

P3_QUERY = """Take the following regulatory graph synthesis and produce the FINAL
constraint graph nodes and edges for injection into constraint_graph_ir.json.

## Existing jurisdictions:
{jurisdictions_json}

## Existing regulatory bodies:
{regbodies_json}

## Grok synthesis data (all domains combined):
{synthesis}

## Required output format:
{{
  "regulatory_nodes": [
    {{
      "id": "reg://<jurisdiction>/<rule_identifier>",
      "node_type": "STANDARD_RULE",
      "visibility": "stated",
      "verification": "formula",
      "d_c_weight": 0.6,
      "never_stated": false,
      "rule_name": "...",
      "rule_identifier": "...",
      "rule_kind": "...",
      "issuing_body_ref": "regbody:...",
      "effective_date": "YYYY-MM-DD",
      "jurisdiction_scope": ["jur:..."],
      "domain": "...",
      "sub_domain": "...",
      "description": "...",
      "key_thresholds": {{}},
      "instrument_scope": [],
      "entity_scope": "...",
      "divergence_status": null,
      "divergence_from_ref": null,
      "tier_1_verbatim_statutory_text": "Exact operative language from the official source",
      "tier_2_authoritative_paraphrase": "Concise restatement with exact citation",
      "tier_3_structured_extraction": {{
        "operative_language": "...",
        "thresholds": [{{"name": "...", "value": "...", "unit": "...", "comparator": ">=", "provision": "..."}}],
        "defined_terms": [{{"term": "...", "definition": "...", "source_section": "..."}}],
        "scope": {{"entities": "...", "instruments": "...", "jurisdictions": "..."}}
      }},
      "tier_4_legal_provenance": {{
        "primary_citation": "e.g., 12 CFR § 217.10(a)(1)",
        "cfr_parts": [],
        "crr_articles": [],
        "pra_rulebook_refs": [],
        "legislative_history": "..."
      }},
      "tier_5_layperson_summary": "Plain-English explanation for non-specialists",
      "test_vectors": [
        {{
          "description": "...",
          "test_type": "compliance_determination|threshold_calculation|conflict_resolution",
          "inputs": {{}},
          "expected_outputs": {{}},
          "comparison_rule": "yes_no|exact_decimal|set_membership|categorical_match",
          "tags": ["standard_case"]
        }}
      ]
    }}
  ],
  "jurisdiction_nodes": [
    {{
      "id": "jur:...",
      "node_type": "JURISDICTION",
      "visibility": "stated",
      "verification": "categorical",
      "d_c_weight": 0.3,
      "never_stated": false,
      "name": "...",
      "geographic_scope": "...",
      "applicable_accounting_standard": "...",
      "treaty_memberships": [],
      "description": "..."
    }}
  ],
  "regbody_nodes": [
    {{
      "id": "regbody:...",
      "node_type": "REGULATORY_BODY",
      "visibility": "stated",
      "verification": "categorical",
      "d_c_weight": 0.4,
      "never_stated": false,
      "name": "...",
      "full_name": "...",
      "jurisdiction": "jur:...",
      "mandate_scope": "...",
      "instrument_types_covered": [],
      "description": "..."
    }}
  ],
  "edges": [
    {{
      "from": "...",
      "to": "...",
      "edge_type": "ISSUES|ENFORCES|CONFLICTS_WITH|APPLIES_IN|OPERATES_IN|GOVERNS|DERIVED_FROM|...",
      "binding": "hard",
      "properties": {{}}
    }}
  ],
  "stressor_scenarios": [
    {{
      "name": "...",
      "scenario_type": "jurisdictional_ambiguity|false_equivalence|temporal_trap|authority_conflict|regulatory_arbitrage",
      "rules_involved": ["reg://..."],
      "jurisdictions_involved": ["jur:..."],
      "description": "...",
      "constraint_density": 0.0,
      "difficulty_class": "HIGH|MEDIUM|LOW"
    }}
  ]
}}

Requirements:
1. Every StandardRule node needs at least 3 test vectors with verifiable outputs:
   - At least 1 compliance_determination (yes/no: is entity X compliant under rule Y?)
   - At least 1 threshold_calculation (numeric: compute required ratio/amount under rule Y)
   - At least 1 conflict_resolution (categorical: which rule applies when X and Y conflict?)
2. Every StandardRule MUST include all 5 content tiers:
   - tier_1_verbatim_statutory_text (exact operative language — NOT paraphrased)
   - tier_2_authoritative_paraphrase (with exact citation)
   - tier_3_structured_extraction (thresholds, defined terms, scope as structured data)
   - tier_4_legal_provenance (CFR parts, CRR articles, PRA rulebook refs as applicable)
   - tier_5_layperson_summary (plain English for non-specialists)
3. Include ALL CONFLICTS_WITH edges with activation_conditions and resolution_convention
4. Include DERIVED_FROM edges for UK onshored rules with divergence_status
5. Include GOVERNS edges linking rules to computational procedure patterns
6. Map regulatory body → jurisdiction via OPERATES_IN
7. Map rule → jurisdiction via APPLIES_IN
8. Generate at least 5 stressor scenarios for RLVR training
9. d_c_weight should reflect constraint difficulty:
   - 0.8+ for rules with cross-jurisdictional conflicts
   - 0.6 for standard regulatory rules
   - 0.4 for procedural/administrative rules
"""


def run_p3(ant_key: str) -> dict[str, Any]:
    """Run Claude validation per-domain to stay within output token limits.

    Rather than one monolithic Claude call across all 5 domains (which overflows
    the 32k output limit), we run one call per domain and then assemble the
    combined graph in a final pass.  Per-domain results are checkpointed
    individually so reruns are incremental.
    """
    print("[P3] Claude — validation and final graph JSON (per-domain)", file=sys.stderr)

    p2_path = OUTPUT_DIR / "p2_structural_synthesis.json"
    if not p2_path.exists():
        print("  [P3] p2_structural_synthesis.json not found — run p2 first",
              file=sys.stderr)
        sys.exit(1)
    p2_data = json.loads(p2_path.read_text())

    regbodies_json = json.dumps(
        [{"id": rb["id"], "name": rb["name"], "full_name": rb["full_name"],
          "jurisdiction": rb["jurisdiction"], "mandate_scope": rb["mandate_scope"]}
         for rb in REGULATORY_BODIES], indent=2
    )
    jurisdictions_json = json.dumps(JURISDICTIONS, indent=2)

    domain_results: list[dict[str, Any]] = []

    for domain in REGULATORY_DOMAINS:
        area = domain["area"]
        key = f"p3_{area}"

        if _is_done("p3", key):
            print(f"  [P3] {area}: cached", file=sys.stderr)
            domain_results.append(_load("p3", key))
            continue

        domain_synthesis = p2_data.get("domains", {}).get(area, {})
        if isinstance(domain_synthesis, dict) and domain_synthesis.get("parse_error"):
            print(f"  [P3] {area}: skipped (p2 parse error)", file=sys.stderr)
            continue

        synthesis_text = json.dumps(domain_synthesis, indent=1)[:10000]

        query = P3_QUERY.format(
            jurisdictions_json=jurisdictions_json,
            regbodies_json=regbodies_json,
            synthesis=f"### {area.replace('_', ' ').title()}\n{synthesis_text}",
        )

        print(f"  [P3] validating: {area}", file=sys.stderr)
        raw = _claude(ant_key, P3_SYSTEM, query, max_tokens=32000)
        cleaned = _strip_json_fences(raw)

        try:
            result = json.loads(cleaned)
            print(
                f"  [P3] {area}: {len(result.get('regulatory_nodes', []))} rules, "
                f"{len(result.get('edges', []))} edges",
                file=sys.stderr,
            )
        except json.JSONDecodeError as exc:
            print(f"  [P3] WARNING: {area} — JSON parse failed at {exc.pos}: {exc.msg}",
                  file=sys.stderr)
            result = {"raw": cleaned, "parse_error": True, "area": area}

        _save("p3", key, result)
        if not result.get("parse_error"):
            domain_results.append(result)
        time.sleep(2)

    # Assemble combined graph from all per-domain results.
    combined: dict[str, Any] = {
        "regulatory_nodes": [],
        "jurisdiction_nodes": [],
        "regbody_nodes": [],
        "edges": [],
        "stressor_scenarios": [],
    }
    seen_ids: set[str] = set()
    for dr in domain_results:
        for key in ("regulatory_nodes", "jurisdiction_nodes", "regbody_nodes"):
            for node in dr.get(key, []):
                if node.get("id") not in seen_ids:
                    combined[key].append(node)
                    seen_ids.add(node.get("id", ""))
        combined["edges"].extend(dr.get("edges", []))
        combined["stressor_scenarios"].extend(dr.get("stressor_scenarios", []))

    # Deduplicate edges (same from/to/edge_type).
    seen_edges: set[tuple[str, str, str]] = set()
    deduped_edges: list[dict[str, Any]] = []
    for e in combined["edges"]:
        sig = (e.get("from", ""), e.get("to", ""), e.get("edge_type", ""))
        if sig not in seen_edges:
            deduped_edges.append(e)
            seen_edges.add(sig)
    combined["edges"] = deduped_edges

    output = {
        "pass": "p3",
        "model": CLAUDE_MODEL,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "graph": combined,
    }
    (OUTPUT_DIR / "p3_validated_graph.json").write_text(
        json.dumps(output, indent=2, ensure_ascii=False)
    )

    n_rules = len(combined["regulatory_nodes"])
    n_jur = len(combined["jurisdiction_nodes"])
    n_rb = len(combined["regbody_nodes"])
    n_edges = len(combined["edges"])
    n_stressors = len(combined["stressor_scenarios"])
    print(
        f"  [P3] complete: {n_rules} rules, {n_jur} jurisdictions, "
        f"{n_rb} reg bodies, {n_edges} edges, {n_stressors} stressors",
        file=sys.stderr,
    )
    return output


# ── Merge into constraint_graph_ir.json ────────────────────────────────────


def merge_into_constraint_graph() -> None:
    """Merge validated regulatory subgraph into the main constraint graph IR."""
    print("[Merge] injecting regulatory nodes into constraint_graph_ir.json",
          file=sys.stderr)

    p3_path = OUTPUT_DIR / "p3_validated_graph.json"
    if not p3_path.exists():
        print("  [Merge] p3_validated_graph.json not found — run p3 first",
              file=sys.stderr)
        sys.exit(1)

    p3_data = json.loads(p3_path.read_text())
    graph = p3_data.get("graph", {})
    if graph.get("parse_error"):
        print("  [Merge] p3 had parse errors — cannot merge", file=sys.stderr)
        sys.exit(1)

    cg = json.loads(CONSTRAINT_GRAPH_PATH.read_text())

    existing_ids = {n["id"] for n in cg.get("nodes", [])}
    new_nodes: list[dict[str, Any]] = []
    new_edges: list[dict[str, Any]] = []

    for node in graph.get("jurisdiction_nodes", []):
        if node["id"] not in existing_ids:
            new_nodes.append(node)
            existing_ids.add(node["id"])

    for node in graph.get("regbody_nodes", []):
        if node["id"] not in existing_ids:
            new_nodes.append(node)
            existing_ids.add(node["id"])

    for node in graph.get("regulatory_nodes", []):
        if node["id"] not in existing_ids:
            new_nodes.append(node)
            existing_ids.add(node["id"])

    for edge in graph.get("edges", []):
        if edge.get("from") in existing_ids or edge.get("to") in existing_ids:
            new_edges.append(edge)

    cg["nodes"].extend(new_nodes)
    cg["edges"].extend(new_edges)

    stats = cg.get("stats", {})
    stats["total_nodes"] = len(cg["nodes"])
    stats["total_edges"] = len(cg["edges"])

    node_type_counts = stats.get("node_type_counts", {})
    for node in new_nodes:
        nt = node.get("node_type", "UNKNOWN")
        node_type_counts[nt] = node_type_counts.get(nt, 0) + 1
    stats["node_type_counts"] = node_type_counts

    edge_type_counts = stats.get("edge_type_counts", {})
    for edge in new_edges:
        et = edge.get("edge_type", "UNKNOWN")
        edge_type_counts[et] = edge_type_counts.get(et, 0) + 1
    stats["edge_type_counts"] = edge_type_counts

    cg["stats"] = stats
    cg["regulatory_subgraph_merged_at"] = datetime.now(timezone.utc).isoformat()

    backup_path = CONSTRAINT_GRAPH_PATH.with_suffix(".pre-regulatory.json")
    if not backup_path.exists():
        import shutil
        shutil.copy2(CONSTRAINT_GRAPH_PATH, backup_path)
        print(f"  [Merge] backed up to {backup_path.name}", file=sys.stderr)

    CONSTRAINT_GRAPH_PATH.write_text(
        json.dumps(cg, indent=2, ensure_ascii=False)
    )

    stressors = graph.get("stressor_scenarios", [])
    if stressors:
        (OUTPUT_DIR / "stressor_scenarios.json").write_text(
            json.dumps(stressors, indent=2, ensure_ascii=False)
        )

    print(
        f"  [Merge] complete: +{len(new_nodes)} nodes, +{len(new_edges)} edges "
        f"→ {stats['total_nodes']} total nodes, {stats['total_edges']} total edges",
        file=sys.stderr,
    )


# ── Polyglot intermediary steps ─────────────────────────────────────────────


def run_go_fetch() -> None:
    """Invoke Go reg_fetch to download raw regulatory source text."""
    import subprocess

    output_dir = REPO_ROOT / "data" / "regulatory" / "sources"
    output_dir.mkdir(parents=True, exist_ok=True)
    go_dir = REPO_ROOT / "go"

    print("[Go] Fetching regulatory sources...", file=sys.stderr)
    result = subprocess.run(
        ["go", "run", "./tracer_kb/cmd/reg_fetch",
         "--output", str(output_dir)],
        cwd=str(go_dir),
        capture_output=True, text=True, timeout=300,
    )
    print(result.stdout, file=sys.stderr)
    if result.returncode != 0:
        print(f"  [Go] fetch failed: {result.stderr}", file=sys.stderr)
    else:
        summary_path = output_dir / "fetch_summary.json"
        if summary_path.exists():
            summary = json.loads(summary_path.read_text())
            ok = sum(1 for r in summary if not r.get("error") and 200 <= r.get("http_status", 0) < 300)
            print(f"  [Go] {ok}/{len(summary)} sources fetched successfully", file=sys.stderr)


def run_rust_extract() -> None:
    """Invoke Rust reg_text_extract on each fetched source."""
    import subprocess

    sources_dir = REPO_ROOT / "data" / "regulatory" / "sources"
    extract_dir = REPO_ROOT / "data" / "regulatory" / "extractions"
    extract_dir.mkdir(parents=True, exist_ok=True)

    if not sources_dir.exists():
        print("  [Rust] no sources dir — run go-fetch first", file=sys.stderr)
        return

    source_map = {"ecfr": "ecfr", "eurlex": "eurlex", "legislation_uk": "legislation_uk"}

    for meta_file in sorted(sources_dir.glob("*.meta.json")):
        meta = json.loads(meta_file.read_text())
        rule_id = meta.get("rule_id", "")
        source_type = meta.get("source", "unknown")
        raw_path = meta.get("raw_text_path", "")

        if not raw_path or meta.get("error"):
            continue

        out_path = extract_dir / f"{rule_id}.json"
        if out_path.exists():
            print(f"  [Rust] {rule_id}: cached", file=sys.stderr)
            continue

        print(f"  [Rust] extracting: {rule_id}", file=sys.stderr)
        result = subprocess.run(
            ["cargo", "run", "--bin", "reg_text_extract", "--",
             "--input", raw_path,
             "--source", source_map.get(source_type, source_type),
             "--rule-id", rule_id,
             "--output", str(out_path)],
            cwd=str(REPO_ROOT),
            capture_output=True, text=True, timeout=120,
        )
        if result.returncode != 0:
            print(f"  [Rust] {rule_id} failed: {result.stderr[:200]}", file=sys.stderr)
        else:
            print(f"  [Rust] {rule_id}: ok", file=sys.stderr)


# ── Main ───────────────────────────────────────────────────────────────────


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Five-stage regulatory subgraph pipeline "
        "(Perplexity + Go fetch + Rust extract + Grok + Claude)."
    )
    ap.add_argument(
        "--pass", dest="passes", nargs="+",
        choices=["p1", "fetch", "extract", "p2", "p3", "all"],
        help="p1 (Perplexity) | fetch (Go) | extract (Rust) | p2 (Grok) | p3 (Claude) | all",
    )
    ap.add_argument(
        "--merge", action="store_true",
        help="Merge p3 output into constraint_graph_ir.json after generation",
    )
    args = ap.parse_args()

    pplx_key = os.environ.get("PERPLEXITY_API_KEY", "")
    or_key = os.environ.get("OPENROUTER_API_KEY", "")
    ant_key = os.environ.get("ANTHROPIC_API_KEY", "")

    passes = args.passes or []
    if "all" in passes:
        passes = ["p1", "fetch", "extract", "p2", "p3"]

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)

    run_map: dict[str, Any] = {
        "p1": lambda: run_p1(pplx_key),
        "fetch": run_go_fetch,
        "extract": run_rust_extract,
        "p2": lambda: run_p2(or_key),
        "p3": lambda: run_p3(ant_key),
    }

    for p in passes:
        if p not in run_map:
            print(f"Unknown pass: {p}", file=sys.stderr)
            sys.exit(1)
        print(f"\n{'='*60}\nStarting {p}\n{'='*60}", file=sys.stderr)
        run_map[p]()

    if args.merge:
        merge_into_constraint_graph()


if __name__ == "__main__":
    main()
