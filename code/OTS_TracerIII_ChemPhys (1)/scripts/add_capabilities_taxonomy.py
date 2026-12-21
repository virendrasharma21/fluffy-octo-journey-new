#!/usr/bin/env python3
"""Add TRACER Capabilities Taxonomy v2 to the corporate finance fundamentals
full evaluation package.

- Embeds the full taxonomy as a reference section
- Maps each rubric item to relevant capability_tags
- Adds per-equation and per-category capability coverage summaries
- Updates the key section

Usage:
    python scripts/add_capabilities_taxonomy.py
"""
from __future__ import annotations

import json
import pathlib
import re
from collections import defaultdict

TAXONOMY_PATH = pathlib.Path(
    "data/rlvr/factory/case_bs_european_atm/TRACER_Capabilities_Taxonomy_v2.json"
)
PKG_PATH = pathlib.Path(
    "data/rlvr/factory/case_corporate_finance_fundamentals/full_evaluation_package.json"
)
SHIP_PATH = pathlib.Path(
    "data/rlvr/factory/full eval packages ready to ship/"
    "corporate_finance_fundamentals_full_evaluation_package.json"
)


CATEGORY_TO_CAPABILITIES: dict[str, list[str]] = {
    "quantitative_precision": [
        "numerical_computation",
        "extraction",
        "data_validation",
        "unit_conversion",
    ],
    "content_quality_domain_knowledge": [
        "domain_knowledge_application",
        "information_synthesis",
        "multi_hop_reasoning",
        "contextual_adaptation",
    ],
    "distractor_resistance": [
        "selective_attention",
        "source_authority_assessment",
        "adversarial_robustness",
        "contradiction_detection",
    ],
    "formula_selection_and_application": [
        "domain_knowledge_application",
        "numerical_computation",
        "procedural_reasoning",
        "constraint_satisfaction",
    ],
    "cross_check_and_consistency": [
        "cross_reference",
        "consistency_verification",
        "logical_reasoning",
        "data_validation",
    ],
    "judgment_and_threshold_evaluation": [
        "judgment_calibration",
        "confidence_calibration",
        "risk_assessment",
        "uncertainty_quantification",
    ],
    "communication_clarity": [
        "format_compliance",
        "audience_adaptation",
        "explanation_generation",
        "structured_output",
    ],
}

CHECK_TYPE_CAPABILITIES: dict[str, list[str]] = {
    "formula": ["numerical_computation", "procedural_reasoning"],
    "extraction": ["extraction", "short_context_retrieval", "selective_attention"],
    "categorical": ["domain_knowledge_application", "contextual_adaptation"],
    "llm_judge": ["explanation_generation", "audience_adaptation"],
}

KEYWORD_CAPABILITIES: dict[str, list[str]] = {
    r"(?i)altman.z": ["domain_knowledge_application", "multi_hop_reasoning"],
    r"(?i)free.cash.flow|fcf": ["numerical_computation", "procedural_reasoning"],
    r"(?i)book.value|book.to.market|price.to.book": [
        "domain_knowledge_application",
        "cross_reference",
    ],
    r"(?i)gross.profit": ["numerical_computation"],
    r"(?i)cash.flow.margin": ["numerical_computation"],
    r"(?i)receivable|dso|turnover": [
        "numerical_computation",
        "domain_knowledge_application",
    ],
    r"(?i)distress|bankrupt": [
        "risk_assessment",
        "judgment_calibration",
    ],
    r"(?i)poison|stale|reject|distractor|wrong": [
        "selective_attention",
        "contradiction_detection",
        "adversarial_robustness",
    ],
    r"(?i)reconcil|cross.check|consistency|sum|verify": [
        "cross_reference",
        "consistency_verification",
    ],
    r"(?i)audit|gaap|accounting": [
        "domain_knowledge_application",
        "constraint_satisfaction",
    ],
    r"(?i)explain|reasoning|justify|articulate": [
        "explanation_generation",
    ],
    r"(?i)board|present|report|format": [
        "format_compliance",
        "audience_adaptation",
    ],
    r"(?i)sweep|cash.sweep": [
        "domain_knowledge_application",
        "procedural_reasoning",
    ],
}


def assign_capability_tags(item: dict) -> list[str]:
    """Assign capability_tags to a rubric item based on its metadata."""
    tags: set[str] = set()

    for cat in item.get("categories", []):
        for cap in CATEGORY_TO_CAPABILITIES.get(cat, []):
            tags.add(cap)

    check_type = item.get("check_type", "")
    for cap in CHECK_TYPE_CAPABILITIES.get(check_type, []):
        tags.add(cap)

    desc = item.get("description", "") + " " + item.get("explanation", "")
    for pattern, caps in KEYWORD_CAPABILITIES.items():
        if re.search(pattern, desc):
            for cap in caps:
                tags.add(cap)

    if not tags:
        tags.add("domain_knowledge_application")

    return sorted(tags)


def build_coverage_summary(
    items: list[dict], taxonomy: dict
) -> dict:
    """Build a capability coverage summary from tagged rubric items."""
    cap_counts: dict[str, int] = defaultdict(int)
    cap_pass: dict[str, int] = defaultdict(int)
    cap_fail: dict[str, int] = defaultdict(int)

    for item in items:
        verdict = item.get("verdict")
        for tag in item.get("capability_tags", []):
            cap_counts[tag] += 1
            if verdict is True:
                cap_pass[tag] += 1
            elif verdict is False:
                cap_fail[tag] += 1

    cap_id_to_domain: dict[str, str] = {}
    cap_id_to_name: dict[str, str] = {}
    for cap in taxonomy.get("agent_capabilities", []):
        cap_id_to_domain[cap["capability_id"]] = cap.get("domain", "unknown")
        cap_id_to_name[cap["capability_id"]] = cap.get("capability_name", cap["capability_id"])

    coverage = {}
    for cap_id in sorted(cap_counts.keys()):
        total = cap_counts[cap_id]
        p = cap_pass[cap_id]
        f = cap_fail[cap_id]
        coverage[cap_id] = {
            "capability_name": cap_id_to_name.get(cap_id, cap_id),
            "domain": cap_id_to_domain.get(cap_id, "unmapped"),
            "total_items": total,
            "pass": p,
            "fail": f,
            "skip": total - p - f,
            "pass_rate": round(p / max(p + f, 1) * 100, 1),
        }

    domain_agg: dict[str, dict] = defaultdict(lambda: {"total": 0, "pass": 0, "fail": 0})
    for cap_id, data in coverage.items():
        dom = data["domain"]
        domain_agg[dom]["total"] += data["total_items"]
        domain_agg[dom]["pass"] += data["pass"]
        domain_agg[dom]["fail"] += data["fail"]

    for dom, agg in domain_agg.items():
        agg["pass_rate"] = round(
            agg["pass"] / max(agg["pass"] + agg["fail"], 1) * 100, 1
        )

    return {
        "by_capability": coverage,
        "by_domain": dict(domain_agg),
        "total_unique_capabilities": len(cap_counts),
        "total_taxonomy_capabilities": taxonomy.get("total_capabilities", 0),
        "coverage_pct": round(
            len(cap_counts) / max(taxonomy.get("total_capabilities", 1), 1) * 100, 1
        ),
    }


def main() -> None:
    taxonomy = json.loads(TAXONOMY_PATH.read_bytes())
    pkg = json.loads(PKG_PATH.read_bytes())

    for item in pkg.get("rubric_items", []):
        item["capability_tags"] = assign_capability_tags(item)

    coverage = build_coverage_summary(pkg["rubric_items"], taxonomy)

    pkg["capabilities_taxonomy"] = {
        "version": taxonomy.get("version", "2.0"),
        "total_capabilities": taxonomy.get("total_capabilities", 0),
        "last_updated": taxonomy.get("last_updated", ""),
        "description": taxonomy.get("description", ""),
        "domains": taxonomy.get("domains", []),
        "agent_capabilities": taxonomy.get("agent_capabilities", []),
        "schema": taxonomy.get("schema", {}),
    }

    pkg["capability_coverage"] = coverage

    pkg["key"]["capabilities_taxonomy"] = (
        "TRACER Federated Agent Capabilities Taxonomy v2.0 — 169 capabilities "
        "across 12 domains. Provides the reference vocabulary for capability_tags "
        "on rubric items. Each capability has stressor_affinities, failure_signature, "
        "and public_benchmarks."
    )
    pkg["key"]["capability_coverage"] = (
        "Coverage summary showing which capabilities are exercised by this case's "
        "rubric items, with per-capability and per-domain pass rates."
    )

    tagged_count = sum(
        1 for item in pkg["rubric_items"] if item.get("capability_tags")
    )
    print(f"Tagged {tagged_count}/{len(pkg['rubric_items'])} rubric items with capability_tags")
    print(f"Unique capabilities exercised: {coverage['total_unique_capabilities']}")
    print(f"Taxonomy coverage: {coverage['coverage_pct']}%")

    PKG_PATH.write_text(
        json.dumps(pkg, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"\nWrote {PKG_PATH}  ({PKG_PATH.stat().st_size:,} bytes)")

    if SHIP_PATH.exists():
        SHIP_PATH.write_text(
            json.dumps(pkg, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"Wrote {SHIP_PATH}  ({SHIP_PATH.stat().st_size:,} bytes)")

    print("\nCapability coverage by domain:")
    for dom, agg in sorted(coverage["by_domain"].items()):
        print(f"  {dom:30s}  {agg['total']:3d} items  {agg['pass_rate']:5.1f}% pass")

    print("\nTop capabilities by item count:")
    sorted_caps = sorted(
        coverage["by_capability"].items(),
        key=lambda kv: kv[1]["total_items"],
        reverse=True,
    )
    for cap_id, data in sorted_caps[:15]:
        print(
            f"  {cap_id:40s}  {data['total_items']:3d} items  "
            f"{data['pass_rate']:5.1f}% pass  [{data['domain']}]"
        )


if __name__ == "__main__":
    main()
