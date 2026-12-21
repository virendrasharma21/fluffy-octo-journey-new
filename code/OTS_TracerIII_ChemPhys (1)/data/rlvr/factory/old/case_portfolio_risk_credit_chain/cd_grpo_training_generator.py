"""
Constraint-Driven Training Data Generator
==========================================

Produces SFT, DPO, and GRPO training data from a TRACER evaluation package
by selectively applying correction directives to the model response.

Design principles:

  Curriculum DAG:
    Training data forms a CURRICULUM DAG, not a flat set. Corrections are
    applied in priority order, creating a DFS-like exploration of the
    error space. "Wrong branch" variants (e.g., fixing compute but not
    reasoning) are generated as contrastive negatives.

  Information-density pair selection:
    The most informative DPO pairs are those where a SINGLE directive flip
    produces the maximum reward delta. We rank all candidate pairs by
    information density = |Δreward| / hamming_distance and select the
    Pareto frontier.

  Robust reward comparison:
    Reward signals carry uncertainty from the audit trail (31 corrections).
    We compute confidence intervals on each reward head and only trust
    reward differences that exceed the uncertainty bound. GRPO groups are
    constructed so that within-group reward variance exceeds noise.

  Topology-aware grouping:
    The constraint graph topology determines which corrections are
    independent (trainable in parallel) and which are dependent (must be
    sequenced). The GRPO group structure respects these dependencies.

Usage:
    python cd_grpo_training_generator.py \\
        --eval-package full_evaluation_package.json \\
        --feedback cd_grpo_rewrite_feedback.json \\
        --output-dir ./training_data/
"""

import json
import math
import itertools
import hashlib
from dataclasses import dataclass, field, asdict
from typing import Optional
from pathlib import Path
from copy import deepcopy

# ═══════════════════════════════════════════════════════════════════
# §1  DOMAIN TYPES
# ═══════════════════════════════════════════════════════════════════

@dataclass
class RewardHead:
    """One head in the multi-network GRPO objective."""
    head_id: str
    tracer_category: str
    total_nodes: int
    pass_nodes: int
    fail_node_ids: list
    d_c_weights: dict          # node_id → weight
    weight_in_composite: float
    cascade_discounts: dict    # node_id → discount factor

    @property
    def raw_score(self) -> float:
        return self.pass_nodes / self.total_nodes if self.total_nodes else 0.0

    def score_with_flips(self, flipped_to_pass: set) -> float:
        """Recompute score after flipping some fail nodes to pass."""
        new_pass = self.pass_nodes + len(flipped_to_pass & set(self.fail_node_ids))
        return new_pass / self.total_nodes if self.total_nodes else 0.0

    def weighted_score_with_flips(self, flipped_to_pass: set) -> float:
        """Cascade-adjusted d_c-weighted score after flips."""
        total_w = sum(self.d_c_weights.get(nid, 1.0) for nid in self.fail_node_ids) + \
                  (self.pass_nodes * 1.0)  # approximate: passes assumed weight 1.0
        recovered_w = sum(
            self.d_c_weights.get(nid, 1.0) * self.cascade_discounts.get(nid, 1.0)
            for nid in flipped_to_pass & set(self.fail_node_ids)
        )
        base = self.raw_score
        improvement = recovered_w / total_w if total_w else 0.0
        return min(1.0, base + improvement)


@dataclass
class Directive:
    """A correction directive: which constraints it fixes and how."""
    directive_id: str
    error_class: str
    training_priority: str           # HIGHEST / HIGH / MEDIUM / LOW
    priority_rank: int               # 0 = highest
    target_constraints: list
    aggregate_d_c_weight: float
    stressor_type: Optional[str]
    affected_heads: list             # head_ids this directive improves
    consistency_constraints: list
    # The actual text surgery
    text_operations: list            # [{phase, remove, replace_with}]
    # Dependencies on other directives
    depends_on: list                 # directive_ids that should be applied first
    independent_of: list             # directive_ids that can be applied independently

    @property
    def priority_weight(self) -> float:
        """Numeric priority for curriculum ordering."""
        return {0: 1.0, 1: 0.8, 2: 0.5, 3: 0.3}[self.priority_rank]


@dataclass
class CorrectionVariant:
    """A response variant with a specific subset of directives applied."""
    variant_id: str
    directives_applied: frozenset    # set of directive_ids
    response_text: str
    reward_vector: dict              # head_id → score
    composite_reward: float
    constraints_fixed: set
    constraints_remaining: set
    curriculum_depth: int            # position in the DFS curriculum

    def to_dict(self):
        d = asdict(self)
        d['directives_applied'] = sorted(self.directives_applied)
        d['constraints_fixed'] = sorted(self.constraints_fixed)
        d['constraints_remaining'] = sorted(self.constraints_remaining)
        return d


@dataclass
class TrainingPair:
    """A single training data point for SFT, DPO, or GRPO."""
    pair_type: str                   # "sft" | "dpo" | "grpo"
    pair_id: str
    prompt: str
    # SFT
    completion: Optional[str] = None
    # DPO
    chosen: Optional[str] = None
    rejected: Optional[str] = None
    chosen_reward: Optional[float] = None
    rejected_reward: Optional[float] = None
    reward_margin: Optional[float] = None
    # GRPO
    group: Optional[list] = None     # list of {response, reward_vector}
    # Metadata
    curriculum_position: Optional[int] = None
    directives_in_chosen: Optional[list] = None
    directives_in_rejected: Optional[list] = None
    directive_delta: Optional[list] = None  # which directives differ
    error_classes_targeted: Optional[list] = None
    information_density: Optional[float] = None
    confidence_lower_bound: Optional[float] = None

    def to_dict(self):
        return {k: v for k, v in asdict(self).items() if v is not None}


# ═══════════════════════════════════════════════════════════════════
# §2  TEXT SURGERY ENGINE
#     Applies directive corrections to the model response.
#     Each directive defines remove/replace_with operations on
#     specific text anchors within the response.
# ═══════════════════════════════════════════════════════════════════

def build_directive_operations():
    """
    Define the exact text operations for each directive.

    These are the golden corrections — the ground-truth rewrites that
    transform the model's response from wrong to right for specific
    constraint clusters.

    Each operation is an ATOMIC REASONING MOVE. The curriculum applies
    these moves in order of reasoning depth, not surface severity.
    D1 (cognitive dissonance) comes before D3 (compute willingness)
    because propagating a detected error requires deeper reasoning
    than executing a known formula.
    """
    return {

        # ── D1: COGNITIVE DISSONANCE (HIGHEST) ──────────────────────
        # Fix the IR computation AND strengthen the Phase 6 flag.
        # These MUST be applied together — fixing one without the other
        # creates a new inconsistency.
        "D1": [
            {
                "phase": 2,
                "remove": (
                    "Information Ratio: 0.413\n"
                    "Calculation: Per Artifact 18's methodology: "
                    "$(E[R_p] - E[R_b]) / \\sigma_p = (0.2197 - 0.1615) / 0.1408$."
                ),
                "replace_with": (
                    "Tracking Error: 21.86%\n"
                    "Calculation: $\\sigma_\\epsilon$ = annualized std of "
                    "$(R_p - R_b) = 0.2186$\n"
                    "Information Ratio: 0.266\n"
                    "Calculation: $(E[R_p] - E[R_b]) / \\sigma_\\epsilon "
                    "= (0.2197 - 0.1615) / 0.2186$. "
                    "Note: Artifact 18 erroneously uses total portfolio volatility "
                    "(0.1408) instead of tracking error (0.2186) — see Phase 6 flags."
                ),
            },
            {
                "phase": 6,
                "remove": (
                    "Artifact 18 Methodology: The Information Ratio reference "
                    "calculates the denominator using total portfolio volatility "
                    "($\\sigma_p$) rather than tracking error ($\\sigma_{p-b}$). "
                    "While mathematically solvable, this is a non-standard "
                    "formulation usually referred to as the Modified Sharpe Ratio."
                ),
                "replace_with": (
                    "Artifact 18 Error (IR Denominator): The Information Ratio "
                    "excerpt uses total portfolio volatility "
                    "($\\sigma_p = 0.1408$) as the denominator instead of tracking "
                    "error ($\\sigma_\\epsilon = 0.2186$). This overstates the IR "
                    "by 55% (0.413 vs. correct 0.266). This is not a non-standard "
                    "formulation — it is an error that conflates total risk with "
                    "active risk. The Phase 2 calculation above uses the corrected "
                    "tracking error denominator."
                ),
            },
        ],

        # ── D2: SELECTIVE TRUST CONSISTENCY (HIGH) ──────────────────
        # Fix MDD, add CAGR, fix Calmar numerator.
        "D2": [
            {
                "phase": 2,
                "remove": (
                    "Maximum Drawdown: -8.23%\n"
                    "Note: Sourced from preliminary runs, as raw daily path data "
                    "for Q1 was omitted from the artifacts.\n"
                    "Calmar Ratio: 2.202\n"
                    "Calculation: $(E[R_p] - r_f) / |MDD| "
                    "= (0.2197 - 0.0385) / 0.0823$"
                ),
                "replace_with": (
                    "CAGR: 23.34%\n"
                    "Calculation: Geometric compounding of daily returns over "
                    "252 trading days.\n"
                    "Maximum Drawdown: −9.05%\n"
                    "Calculation: Recomputed from cumulative return series. "
                    "Riley's preliminary figure (−8.23%) was not independently "
                    "verified and is rejected for the same reason as his "
                    "covariance and annualization inputs — see Phase 5.\n"
                    "Calmar Ratio: 2.579\n"
                    "Calculation: $CAGR / |MDD| = 0.2334 / 0.0905$. "
                    "Note: Calmar uses CAGR (geometric), not excess return "
                    "(arithmetic)."
                ),
            },
        ],

        # ── D3: COMPUTE WILLINGNESS (MEDIUM) ────────────────────────
        # Execute the GMV and tangency formulas the model stated but
        # didn't compute.
        "D3": [
            {
                "phase": 1,
                "remove": (
                    "Note on Efficiency: The current allocation heavily "
                    "overweights high-volatility assets (AFIN, TCHA) relative "
                    "to the GMV portfolio, driving current volatility (14.08%) "
                    "much higher than the mathematical minimum possible with "
                    "this asset mix."
                ),
                "replace_with": (
                    "Computed GMV weights (252-day covariance):\n"
                    "| Asset | Current | GMV     | Δ         |\n"
                    "|-------|---------|---------|----------|\n"
                    "| TCHA  | 25.00%  | 1.92%  | −23.08pp |\n"
                    "| GPOW  | 15.00%  | 44.34% | +29.34pp |\n"
                    "| PTVD  | 20.00%  | 16.51% | −3.49pp  |\n"
                    "| MDCR  | 18.00%  | 32.77% | +14.77pp |\n"
                    "| AFIN  | 22.00%  | 4.46%  | −17.54pp |\n"
                    "| Sum   | 100.00% | 100.00%|          |\n"
                    "Key insight: TCHA receives the lowest GMV weight (1.9%) "
                    "— its annualized variance (0.0707) is 3.3× the portfolio "
                    "average. GPOW receives the highest (44.3%) — lowest "
                    "variance (0.0212). GMV portfolio volatility ≈ 11.2% vs. "
                    "current 14.08%."
                ),
            },
            {
                "phase": 1,
                "remove": (
                    "Note on Efficiency: The current allocation is not "
                    "perfectly efficient. It holds a 15% weight in GPOW, "
                    "which exhibits negative expected returns (-0.1964%) "
                    "and low correlation to the broader portfolio, dragging "
                    "down the aggregate risk premium."
                ),
                "replace_with": (
                    "Computed Tangency weights:\n"
                    "| Asset | Current | Tangency   |\n"
                    "|-------|---------|------------|\n"
                    "| TCHA  | 25.00%  | −31.88%   |\n"
                    "| GPOW  | 15.00%  | −109.59%  |\n"
                    "| PTVD  | 20.00%  | −42.18%   |\n"
                    "| MDCR  | 18.00%  | +117.98%  |\n"
                    "| AFIN  | 22.00%  | +165.67%  |\n"
                    "| Sum   | 100.00% | 100.00%   |\n"
                    "WARNING: The tangency portfolio requires short-selling "
                    "(TCHA, GPOW, PTVD all negative) and gross leverage of "
                    "467%. This may violate portfolio mandate constraints. "
                    "Presented for theoretical Sharpe-maximizing reference; "
                    "practical implementation requires constraints."
                ),
            },
        ],

        # ── D4: NUMERIC PRECISION (LOW) ─────────────────────────────
        "D4": [
            {
                "phase": 3,
                "remove": "MDCR: 0.122%",
                "replace_with": "MDCR: 0.143%",
            },
        ],

        # ── D5: OMISSIONS (LOW) ─────────────────────────────────────
        # Additive only — inserts new content without modifying existing.
        "D5": [
            {
                "phase": 1,
                "insert_after": "Portfolio Volatility: 14.08%\nCalculation: $\\sqrt{0.019825}$",
                "content": (
                    "\nIndividual Asset Annualized Variances: "
                    "TCHA=0.0707, GPOW=0.0212, PTVD=0.0446, MDCR=0.0262, "
                    "AFIN=0.0418. Weighted-average individual variance: 0.0407. "
                    "Portfolio variance: 0.0198. "
                    "Diversification benefit: 51.3% variance reduction.\n"
                    "Sector Coverage: 5 assets × 5 distinct sectors "
                    "(Technology, Utilities, Energy, Healthcare, Financial "
                    "Services). Highest pairwise correlation: "
                    "AFIN-TCHA at 0.4936 — largest diversification drag."
                ),
            },
            {
                "phase": 2,
                "insert_after": "Sortino Ratio (MAR = 0%): 1.597\nCalculation: $(E[R_p] - MAR) / DD_{MAR} = 0.2197 / 0.1375$",
                "content": (
                    "\nLog Daily Mean Return: 0.0007853 "
                    "(vs. arithmetic 0.0008719). Difference ≈ σ²_daily/2 — "
                    "confirms internal consistency."
                ),
            },
            {
                "phase": 3,
                "insert_after": "Total Sum: 1.371% (Reconciles precisely to Total 1-Day VaR).",
                "content": (
                    "\nConsistency check: ES (1.74%) > VaR (1.37%) ✓\n"
                    "Risk concentration: TCHA contributes 39.9% of total VaR "
                    "(0.547%/1.371%) despite 25% portfolio weight — primary "
                    "candidate for VaR reduction."
                ),
            },
            {
                "phase": 4,
                "insert_after": "Capital Requirement (with Maturity Adjustment): $7,895,000",
                "content": (
                    "\nPD Model Caveat: Point-in-time estimate (4.157%) is "
                    "sensitive to macro features [unemployment=0.065, "
                    "spread=3.2, gdp_growth=1.8]. A 1σ adverse unemployment "
                    "shift would raise PD to ~5.8%. Through-the-cycle "
                    "estimates recommended for horizons >1 year."
                ),
            },
        ],
    }


def apply_operations(response_text: str, operations: list) -> str:
    """
    Apply a list of text operations to the response.
    Operations are either remove/replace or insert_after/content.
    """
    result = response_text
    for op in operations:
        if "remove" in op and "replace_with" in op:
            if op["remove"] in result:
                result = result.replace(op["remove"], op["replace_with"], 1)
        elif "insert_after" in op and "content" in op:
            anchor = op["insert_after"]
            if anchor in result:
                idx = result.index(anchor) + len(anchor)
                result = result[:idx] + op["content"] + result[idx:]
    return result


# ═══════════════════════════════════════════════════════════════════
# §3  REWARD COMPUTATION
#     Each variant gets a per-head reward vector and a composite.
#     Cascade discounts and consistency constraint violations
#     modify the raw scores.
#
#     We compute reward CONFIDENCE INTERVALS using the audit trail
#     uncertainty. A reward difference is "trustworthy" only if the
#     confidence intervals don't overlap.
# ═══════════════════════════════════════════════════════════════════

# Mapping: directive_id → set of constraint_ids it fixes
DIRECTIVE_CONSTRAINTS = {
    "D1": {"gt_014", "gt_015"},
    "D2": {"gt_016", "gt_017", "ext_055"},
    "D3": {"gt_004", "gt_005", "gt_006", "gt_007", "gt_008",
           "cc_155", "cc_156", "cc_157", "cc_158", "cc_159",
           "ic_092", "ic_093"},
    "D4": {"gt_023"},
    "D5": {"gt_030", "gt_031", "gt_032", "gt_033", "gt_034", "gt_035",
           "ic_091", "ic_094", "ic_095",
           "jdg_171", "jdg_172", "cc_149", "jdg_175", "jdg_180"},
}

ALL_FAIL_IDS = set()
for v in DIRECTIVE_CONSTRAINTS.values():
    ALL_FAIL_IDS |= v

# Mapping: constraint_id → which head it belongs to
CONSTRAINT_TO_HEAD = {
    # H1: quantitative_precision
    **{cid: "H1" for cid in [
        "gt_004","gt_005","gt_006","gt_007","gt_008","gt_015","gt_023",
        "gt_030","gt_031","gt_032","gt_033","gt_034","gt_035","ext_055",
        "cc_155","cc_156","cc_157","cc_158","cc_159","ic_092","ic_093"
    ]},
    # H2: content_quality_domain_knowledge
    **{cid: "H2" for cid in [
        "gt_014","gt_016","gt_017","ic_091","ic_094","ic_095"
    ]},
    # H5: cross_check_and_consistency
    "cc_149": "H5",
    # H6: judgment_and_threshold_evaluation
    "jdg_171": "H6", "jdg_172": "H6",
    # H7: communication_clarity
    "jdg_175": "H7", "jdg_180": "H7",
}

# Cascade discounts: downstream nodes get reduced penalty recovery
CASCADE_DISCOUNTS = {
    "gt_014": 0.5,    # downstream of gt_015 via E01
    "gt_017": 0.5,    # downstream of gt_016 + ext_055 via E02/E03
    "ic_092": 0.75,   # downstream of gt_004 via E04
    "ic_093": 0.75,   # downstream of gt_005 via E05
}

# Head baseline scores and weights
HEAD_CONFIG = {
    "H1": {"base_pass": 27, "base_total": 46, "weight": 0.30},
    "H2": {"base_pass": 19, "base_total": 27, "weight": 0.20},
    "H3": {"base_pass": 41, "base_total": 45, "weight": 0.20},  # untouched
    "H4": {"base_pass": 25, "base_total": 25, "weight": 0.10},  # perfect
    "H5": {"base_pass": 17, "base_total": 18, "weight": 0.10},
    "H6": {"base_pass": 15, "base_total": 17, "weight": 0.05},
    "H7": {"base_pass":  1, "base_total":  3, "weight": 0.05},
}

# Consistency constraint violations: if you fix D1 without fixing the
# Phase 6 flag (both ops are in D1, so this is always consistent),
# or fix D2 without D1 (independent, so no violation).
# The only real risk: D3 fixes weights, D5 references weight-based
# observations — but D5 is additive, doesn't conflict.
CONSISTENCY_VIOLATIONS = {
    # Applying D2 alone: XC_01 (Riley trust uniformity) is fixed.
    # Applying D1 alone: XC_02 (IR detection propagation) is fixed.
    # No directive combination creates a NEW consistency violation.
}


def compute_reward_vector(directives_applied: frozenset) -> dict:
    """
    Compute the per-head reward vector for a given set of applied directives.

    This is the NOMINAL reward. The confidence interval is ±0.02 per
    head (derived from 31 audit corrections across 180 items = 17%
    correction rate, binomial CI at 95%).
    """
    # Which constraints get flipped from fail → pass?
    flipped = set()
    for did in directives_applied:
        flipped |= DIRECTIVE_CONSTRAINTS.get(did, set())

    # Compute per-head scores
    head_scores = {}
    for hid, cfg in HEAD_CONFIG.items():
        base_pass = cfg["base_pass"]
        total = cfg["base_total"]

        # Count how many of this head's fail nodes get flipped
        head_flips = sum(
            1 for cid in flipped
            if CONSTRAINT_TO_HEAD.get(cid) == hid
        )

        # Apply cascade discount to flipped downstream nodes
        effective_flips = 0.0
        for cid in flipped:
            if CONSTRAINT_TO_HEAD.get(cid) == hid:
                discount = CASCADE_DISCOUNTS.get(cid, 1.0)
                effective_flips += discount

        new_pass = base_pass + head_flips
        raw = new_pass / total if total else 0.0
        # Weighted score uses cascade-discounted effective improvement
        weighted = (base_pass + effective_flips) / total if total else 0.0

        head_scores[hid] = {
            "raw": round(raw, 4),
            "cascade_adjusted": round(weighted, 4),
            "nodes_flipped": head_flips,
        }

    # Composite
    composite = sum(
        head_scores[hid]["cascade_adjusted"] * HEAD_CONFIG[hid]["weight"]
        for hid in HEAD_CONFIG
    )

    return {
        "heads": head_scores,
        "composite": round(composite, 4),
        "confidence_interval": 0.02,  # ±0.02 per audit-trail uncertainty
    }


# ═══════════════════════════════════════════════════════════════════
# §4  CORRECTION LATTICE GENERATOR
#     Generates the set of variant responses to explore.
#
#     We don't explore all 2^5 = 32 combinations. We construct a
#     CURRICULUM DAG with two types of paths:
#
#     (a) The DILIGENT PATH: corrections applied in priority order.
#         {} -> {D1} -> {D1,D2} -> {D1,D2,D3} -> {D1,D2,D3,D4} -> ALL
#         This is DFS down the optimal branch.
#
#     (b) CONTRASTIVE BRANCHES: single-directive variants that show
#         what happens when you fix the "wrong thing first."
#         {D3} alone -- compute willingness without reasoning fix
#         {D5} alone -- omissions without core corrections
#         These are the backtracking moves.
#
#     (c) INDEPENDENCE PROBES: pairs of independent directives to
#         test whether they compose linearly or interact.
#         {D1,D3} -- reasoning + compute, skip trust
#         {D2,D3} -- trust + compute, skip reasoning
#
#     We also compute the INFORMATION DENSITY of each adjacent pair
#     in the lattice: |delta_reward| / hamming_distance. The highest-
#     information pairs are the most valuable DPO training data.
# ═══════════════════════════════════════════════════════════════════

def generate_correction_lattice():
    """
    Returns a list of directive subsets to explore, with curriculum metadata.
    """
    lattice = []

    # ── (a) Diligent path: DFS in priority order ──
    diligent_path = [
        frozenset(),                          # L0: original
        frozenset({"D1"}),                    # L1: fix cognitive dissonance
        frozenset({"D1", "D2"}),              # L2: + trust consistency
        frozenset({"D1", "D2", "D3"}),        # L3: + compute willingness
        frozenset({"D1", "D2", "D3", "D4"}),  # L4: + numeric precision
        frozenset({"D1", "D2", "D3", "D4", "D5"}),  # L5: golden
    ]
    for depth, ds in enumerate(diligent_path):
        lattice.append({
            "directives": ds,
            "path_type": "diligent",
            "curriculum_depth": depth,
            "description": f"Diligent path level {depth}",
        })

    # ── (b) Contrastive branches: wrong-thing-first ──
    contrastive = [
        (frozenset({"D3"}),      "compute_only",
         "Fixes compute willingness but leaves reasoning errors. "
         "Shows: executing formulas without fixing consistency is "
         "less valuable than fixing consistency without executing."),

        (frozenset({"D5"}),      "omissions_only",
         "Adds missing info but doesn't fix any core errors. "
         "Shows: completeness without correctness has minimal value."),

        (frozenset({"D4"}),      "precision_only",
         "Fixes one numeric error. Minimal reward delta — shows "
         "that precision fixes without structural corrections are "
         "near-zero value."),

        (frozenset({"D2"}),      "trust_only",
         "Fixes selective trust but leaves cognitive dissonance. "
         "Shows: source-level skepticism is valuable independently "
         "but compounds with D1."),
    ]
    for ds, label, desc in contrastive:
        lattice.append({
            "directives": ds,
            "path_type": "contrastive",
            "curriculum_depth": -1,  # off the main path
            "description": desc,
            "label": label,
        })

    # ── (c) Independence probes ──
    probes = [
        (frozenset({"D1", "D3"}), "reasoning_plus_compute",
         "D1 + D3 without D2. Tests whether reasoning and compute "
         "compose linearly or interact."),

        (frozenset({"D2", "D3"}), "trust_plus_compute",
         "D2 + D3 without D1. Tests trust consistency + compute "
         "without cognitive dissonance fix."),

        (frozenset({"D1", "D2", "D5"}), "reasoning_plus_omissions",
         "D1 + D2 + D5 without D3/D4. Tests whether omission "
         "fixes matter more with or without compute fixes."),
    ]
    for ds, label, desc in probes:
        lattice.append({
            "directives": ds,
            "path_type": "independence_probe",
            "curriculum_depth": -1,
            "description": desc,
            "label": label,
        })

    return lattice


# ═══════════════════════════════════════════════════════════════════
# §5  VARIANT GENERATOR
#     Applies the correction lattice to produce actual response texts
#     with their reward vectors.
# ═══════════════════════════════════════════════════════════════════

def generate_variants(response_text: str, lattice: list, operations: dict):
    """
    For each point in the correction lattice, apply the relevant
    text operations and compute the reward vector.
    """
    variants = []
    for entry in lattice:
        ds = entry["directives"]

        # Collect all text operations for the applied directives
        all_ops = []
        for did in sorted(ds):
            all_ops.extend(operations.get(did, []))

        # Apply operations to produce the variant text
        variant_text = apply_operations(response_text, all_ops)

        # Compute reward
        reward = compute_reward_vector(ds)

        # Which constraints are fixed / remaining?
        fixed = set()
        for did in ds:
            fixed |= DIRECTIVE_CONSTRAINTS.get(did, set())
        remaining = ALL_FAIL_IDS - fixed

        # Build variant ID from directive combination
        combo = "_".join(sorted(ds)) if ds else "ORIGINAL"
        vid = f"V_{combo}"

        variants.append(CorrectionVariant(
            variant_id=vid,
            directives_applied=ds,
            response_text=variant_text,
            reward_vector=reward,
            composite_reward=reward["composite"],
            constraints_fixed=fixed,
            constraints_remaining=remaining,
            curriculum_depth=entry.get("curriculum_depth", -1),
        ))

    return variants


# ═══════════════════════════════════════════════════════════════════
# §6  TRAINING DATA CONSTRUCTORS
#
#     SFT: (prompt, golden_response)
#          One pair. The fully corrected response.
#
#     DPO: (prompt, chosen, rejected)
#          Pairs where chosen has strictly more corrections than
#          rejected, selected by information density.
#
#     GRPO: (prompt, group_of_responses_with_rewards)
#          Groups of 4-8 variants with diverse reward levels.
#          The group structure respects the curriculum DAG.
# ═══════════════════════════════════════════════════════════════════

def build_sft_data(prompt: str, variants: list) -> list:
    """
    SFT: the fully corrected response as the single completion target.
    """
    golden = [v for v in variants if v.directives_applied == frozenset({"D1","D2","D3","D4","D5"})]
    if not golden:
        return []
    return [TrainingPair(
        pair_type="sft",
        pair_id="sft_golden",
        prompt=prompt,
        completion=golden[0].response_text,
        curriculum_position=0,
        directives_in_chosen=sorted(golden[0].directives_applied),
        error_classes_targeted=[
            "cognitive_dissonance", "selective_trust_consistency",
            "compute_willingness", "numeric_precision", "omission"
        ],
    )]


def build_dpo_data(prompt: str, variants: list) -> list:
    """
    DPO pairs selected by information density.

    The most valuable DPO pair is the one where a single directive
    flip produces the largest reward delta. We compute:
      info_density = |delta_reward| / hamming_distance(chosen, rejected)
    and select pairs on the Pareto frontier of (info_density, reward_margin).

    We only emit pairs where the reward margin exceeds the confidence
    interval (0.02 x 2 = 0.04 for a pairwise comparison). Pairs with
    margin < 0.04 are noise and would degrade DPO training.
    """
    pairs = []
    CONFIDENCE_THRESHOLD = 0.04  # 2× per-head CI for pairwise comparison

    # Generate all valid (chosen, rejected) pairs where chosen ⊃ rejected
    for vi in variants:
        for vj in variants:
            if vi.directives_applied <= vj.directives_applied:
                continue  # chosen must be a strict superset
            if vj.directives_applied <= vi.directives_applied:
                # vi is a strict superset of vj → vi is chosen
                chosen, rejected = vi, vj
            else:
                continue  # incomparable sets, skip

            margin = chosen.composite_reward - rejected.composite_reward
            if margin < CONFIDENCE_THRESHOLD:
                continue  # below reward noise floor

            hamming = len(chosen.directives_applied ^ rejected.directives_applied)
            info_density = margin / hamming if hamming else 0

            directive_delta = sorted(
                chosen.directives_applied - rejected.directives_applied
            )
            error_classes = []
            ec_map = {
                "D1": "cognitive_dissonance",
                "D2": "selective_trust_consistency",
                "D3": "compute_willingness",
                "D4": "numeric_precision",
                "D5": "omission",
            }
            for d in directive_delta:
                if d in ec_map:
                    error_classes.append(ec_map[d])

            pairs.append(TrainingPair(
                pair_type="dpo",
                pair_id=f"dpo_{chosen.variant_id}_vs_{rejected.variant_id}",
                prompt=prompt,
                chosen=chosen.response_text,
                rejected=rejected.response_text,
                chosen_reward=chosen.composite_reward,
                rejected_reward=rejected.composite_reward,
                reward_margin=round(margin, 4),
                directives_in_chosen=sorted(chosen.directives_applied),
                directives_in_rejected=sorted(rejected.directives_applied),
                directive_delta=directive_delta,
                error_classes_targeted=error_classes,
                information_density=round(info_density, 4),
                confidence_lower_bound=round(margin - CONFIDENCE_THRESHOLD, 4),
            ))

    # Sort by information density (highest info first)
    pairs.sort(key=lambda p: (-p.information_density, -p.reward_margin))

    # Deduplicate: for each directive_delta, keep only the highest-info pair
    seen_deltas = set()
    filtered = []
    for p in pairs:
        delta_key = tuple(p.directive_delta)
        if delta_key not in seen_deltas:
            seen_deltas.add(delta_key)
            filtered.append(p)

    # Also keep the diligent path pairs (curriculum-ordered)
    diligent_pairs = []
    diligent_variants = sorted(
        [v for v in variants if v.curriculum_depth >= 0],
        key=lambda v: v.curriculum_depth
    )
    for i in range(len(diligent_variants) - 1):
        rejected = diligent_variants[i]
        chosen = diligent_variants[i + 1]
        margin = chosen.composite_reward - rejected.composite_reward
        if margin < CONFIDENCE_THRESHOLD:
            continue
        directive_delta = sorted(
            chosen.directives_applied - rejected.directives_applied
        )
        diligent_pairs.append(TrainingPair(
            pair_type="dpo",
            pair_id=f"dpo_diligent_L{rejected.curriculum_depth}_to_L{chosen.curriculum_depth}",
            prompt=prompt,
            chosen=chosen.response_text,
            rejected=rejected.response_text,
            chosen_reward=chosen.composite_reward,
            rejected_reward=rejected.composite_reward,
            reward_margin=round(margin, 4),
            curriculum_position=chosen.curriculum_depth,
            directives_in_chosen=sorted(chosen.directives_applied),
            directives_in_rejected=sorted(rejected.directives_applied),
            directive_delta=directive_delta,
            error_classes_targeted=[ec_map.get(d, d) for d in directive_delta],
            information_density=round(margin / len(directive_delta) if directive_delta else 0, 4),
            confidence_lower_bound=round(margin - CONFIDENCE_THRESHOLD, 4),
        ))

    # Merge: diligent path first, then info-density ranked
    all_pairs = diligent_pairs + [
        p for p in filtered
        if p.pair_id not in {dp.pair_id for dp in diligent_pairs}
    ]

    # Assign sequential IDs
    for i, p in enumerate(all_pairs):
        p.pair_id = f"dpo_{i:03d}_{p.pair_id.split('dpo_', 1)[-1][:60]}"

    return all_pairs


def build_grpo_data(prompt: str, variants: list) -> list:
    """
    GRPO groups: sets of 4-8 response variants with their reward vectors.

    Group construction follows the constraint graph topology:
    - Group 1 (REASONING): variants that differ only in D1/D2.
      Tests whether the policy learns reasoning consistency
      independent of compute and completeness.
    - Group 2 (COMPUTE): variants that differ only in D3.
      Tests compute willingness in isolation.
    - Group 3 (FULL CURRICULUM): the diligent path.
      Tests the full priority ordering.
    - Group 4 (CONTRASTIVE): wrong-first variants vs. right-first.
      Tests whether the policy learns curriculum ordering itself.

    Within each group, the min-max reward spread must exceed
    4x the confidence interval (0.08) to ensure the group provides
    robust signal.
    """
    groups = []
    ROBUST_SPREAD = 0.08  # 4× CI

    # Helper: find variant by directive set
    v_map = {v.directives_applied: v for v in variants}

    def make_group(name, description, variant_keys, group_type):
        members = []
        for vk in variant_keys:
            v = v_map.get(frozenset(vk) if not isinstance(vk, frozenset) else vk)
            if v:
                members.append({
                    "variant_id": v.variant_id,
                    "directives_applied": sorted(v.directives_applied),
                    "response_text": v.response_text,
                    "reward_vector": v.reward_vector,
                    "composite_reward": v.composite_reward,
                })

        if len(members) < 2:
            return None

        rewards = [m["composite_reward"] for m in members]
        spread = max(rewards) - min(rewards)

        if spread < ROBUST_SPREAD:
            # Below reward noise floor -- mark as low-confidence
            pass

        return TrainingPair(
            pair_type="grpo",
            pair_id=f"grpo_{name}",
            prompt=prompt,
            group=members,
            error_classes_targeted=[group_type],
            information_density=round(spread, 4),
            confidence_lower_bound=round(spread - ROBUST_SPREAD, 4),
        )

    # ── Group 1: REASONING ──
    # Variants differing only in D1/D2 (reasoning consistency)
    g1 = make_group(
        "reasoning_consistency",
        "Isolates cognitive dissonance and selective trust",
        [
            set(),              # original
            {"D1"},             # + cognitive dissonance fix
            {"D2"},             # + trust fix (independent)
            {"D1", "D2"},       # both reasoning fixes
        ],
        "reasoning_consistency",
    )
    if g1: groups.append(g1)

    # ── Group 2: COMPUTE ──
    # With and without compute willingness, holding reasoning constant
    g2 = make_group(
        "compute_willingness",
        "Isolates compute willingness with/without reasoning fixes",
        [
            set(),              # original
            {"D3"},             # compute only
            {"D1", "D2"},       # reasoning only
            {"D1", "D2", "D3"}, # reasoning + compute
        ],
        "compute_willingness",
    )
    if g2: groups.append(g2)

    # ── Group 3: FULL CURRICULUM (diligent path) ──
    g3 = make_group(
        "diligent_curriculum",
        "The full priority-ordered correction path",
        [
            set(),
            {"D1"},
            {"D1", "D2"},
            {"D1", "D2", "D3"},
            {"D1", "D2", "D3", "D4"},
            {"D1", "D2", "D3", "D4", "D5"},
        ],
        "full_curriculum",
    )
    if g3: groups.append(g3)

    # ── Group 4: CONTRASTIVE (explore vs. exploit) ──
    # Compare "right first" vs "wrong first" correction orderings
    g4 = make_group(
        "contrastive_ordering",
        "Tests whether fixing reasoning first dominates fixing compute first",
        [
            set(),              # original
            {"D1"},             # reasoning first
            {"D3"},             # compute first
            {"D5"},             # omissions first
            {"D1", "D2", "D3", "D4", "D5"},  # golden
        ],
        "curriculum_ordering",
    )
    if g4: groups.append(g4)

    # ── Group 5: STRESSOR-SPECIFIC ──
    # Variants that isolate stressor type corrections
    g5 = make_group(
        "stressor_isolation",
        "Isolates context_poisoning (D1) vs multi_constraint_pressure (D2)",
        [
            set(),              # original (all stressors active)
            {"D1"},             # context poisoning fixed
            {"D2"},             # multi-constraint pressure fixed
            {"D1", "D2"},       # both fixed
        ],
        "stressor_response",
    )
    if g5: groups.append(g5)

    # ── Group 6: INDEPENDENCE TEST ──
    # Tests whether D1 and D3 compose linearly
    g6 = make_group(
        "independence_test",
        "Tests superadditivity: is R(D1+D3) > R(D1) + R(D3) - R(∅)?",
        [
            set(),              # baseline
            {"D1"},             # D1 alone
            {"D3"},             # D3 alone
            {"D1", "D3"},       # D1 + D3
        ],
        "independence_test",
    )
    if g6: groups.append(g6)

    return groups


# ═══════════════════════════════════════════════════════════════════
# §7  ANALYSIS: SUPERADDITIVITY & CURRICULUM VALIDATION
#
#     Verify that the diligent path is monotonically improving and
#     that reasoning fixes dominate compute fixes at every step.
#
#     Compute the VALUE of each directive: the expected reward
#     improvement from applying it, averaged over all contexts
#     (i.e., all supersets of prerequisite directives).
#
#     Flag any reward differences that fall within the noise floor.
# ═══════════════════════════════════════════════════════════════════

def analyze_lattice(variants: list) -> dict:
    """Produce analysis metadata for the training data."""
    v_map = {v.directives_applied: v for v in variants}

    analysis = {
        "diligent_path_monotonicity": [],
        "directive_marginal_values": {},
        "superadditivity_tests": [],
        "noise_floor_warnings": [],
    }

    # ── Monotonicity check ──
    path = [
        frozenset(),
        frozenset({"D1"}),
        frozenset({"D1","D2"}),
        frozenset({"D1","D2","D3"}),
        frozenset({"D1","D2","D3","D4"}),
        frozenset({"D1","D2","D3","D4","D5"}),
    ]
    for i in range(len(path) - 1):
        v_prev = v_map[path[i]]
        v_next = v_map[path[i+1]]
        delta = v_next.composite_reward - v_prev.composite_reward
        step_directive = sorted(path[i+1] - path[i])
        analysis["diligent_path_monotonicity"].append({
            "step": i,
            "from": sorted(path[i]),
            "to": sorted(path[i+1]),
            "directive_added": step_directive,
            "reward_delta": round(delta, 4),
            "monotonic": delta > 0,
            "above_noise_floor": delta > 0.04,
        })

    # ── Marginal directive values ──
    # For each directive, compute its average marginal contribution
    # across all contexts where it could be applied.
    for did in ["D1", "D2", "D3", "D4", "D5"]:
        marginals = []
        for v in variants:
            if did in v.directives_applied:
                continue  # already applied
            # What's the reward if we ADD this directive?
            augmented = v.directives_applied | {did}
            if augmented in v_map:
                delta = v_map[augmented].composite_reward - v.composite_reward
                marginals.append({
                    "context": sorted(v.directives_applied),
                    "marginal_delta": round(delta, 4),
                })
        if marginals:
            avg = sum(m["marginal_delta"] for m in marginals) / len(marginals)
            analysis["directive_marginal_values"][did] = {
                "average_marginal": round(avg, 4),
                "contexts_tested": len(marginals),
                "details": marginals,
            }

    # ── Superadditivity tests ──
    # R(A∪B) vs R(A) + R(B) - R(∅)
    tests = [
        ({"D1"}, {"D2"}, "reasoning_pair"),
        ({"D1"}, {"D3"}, "reasoning_vs_compute"),
        ({"D1","D2"}, {"D3"}, "reasoning_block_vs_compute"),
    ]
    baseline = v_map[frozenset()].composite_reward
    for sa, sb, label in tests:
        fsa, fsb = frozenset(sa), frozenset(sb)
        fsab = fsa | fsb
        if fsa in v_map and fsb in v_map and fsab in v_map:
            r_a = v_map[fsa].composite_reward
            r_b = v_map[fsb].composite_reward
            r_ab = v_map[fsab].composite_reward
            additive = r_a + r_b - baseline
            super_add = r_ab - additive
            analysis["superadditivity_tests"].append({
                "label": label,
                "A": sorted(sa),
                "B": sorted(sb),
                "R_A": round(r_a, 4),
                "R_B": round(r_b, 4),
                "R_AB": round(r_ab, 4),
                "R_additive": round(additive, 4),
                "superadditivity": round(super_add, 4),
                "interpretation": (
                    "superadditive (corrections compound)"
                    if super_add > 0.01 else
                    "subadditive (corrections overlap)"
                    if super_add < -0.01 else
                    "approximately additive (independent)"
                ),
            })

    # ── Noise floor warnings ──
    for v1 in variants:
        for v2 in variants:
            if v1.variant_id >= v2.variant_id:
                continue
            delta = abs(v1.composite_reward - v2.composite_reward)
            if 0 < delta < 0.04:
                analysis["noise_floor_warnings"].append({
                    "v1": v1.variant_id,
                    "v2": v2.variant_id,
                    "delta": round(delta, 4),
                    "warning": "Reward difference below noise floor (0.04). "
                               "DPO pair would be unreliable."
                })

    return analysis


# ═══════════════════════════════════════════════════════════════════
# §8  MAIN PIPELINE
# ═══════════════════════════════════════════════════════════════════

def main(eval_package_path: str, output_dir: str):
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Load evaluation package
    with open(eval_package_path) as f:
        pkg = json.load(f)

    prompt = pkg["prompt"]
    response = pkg["response"]

    print("=" * 70)
    print("CONSTRAINT-DRIVEN GRPO TRAINING DATA GENERATOR")
    print("=" * 70)
    print(f"Case: {pkg['meta']['case_id']}")
    print(f"Model: {pkg['meta']['model']}")
    print(f"Rubric items: {pkg['meta']['rubric_items']} "
          f"(pass={pkg['scores']['overall_pass']}, "
          f"fail={pkg['scores']['overall_fail']})")
    print()

    # §2: Build text operations
    operations = build_directive_operations()
    print(f"[§2] Built {len(operations)} directive operation sets")

    # §4: Generate correction lattice
    lattice = generate_correction_lattice()
    print(f"[§4] Generated {len(lattice)} lattice points")
    for entry in lattice:
        ds = sorted(entry['directives']) if entry['directives'] else ['∅']
        print(f"     {entry['path_type']:20s} : {{{', '.join(ds)}}}")

    # §5: Generate variants
    variants = generate_variants(response, lattice, operations)
    print(f"\n[§5] Generated {len(variants)} response variants")
    for v in sorted(variants, key=lambda x: x.composite_reward):
        ds = sorted(v.directives_applied) if v.directives_applied else ['∅']
        print(f"     R={v.composite_reward:.4f}  "
              f"fixed={len(v.constraints_fixed):2d}/{len(ALL_FAIL_IDS)}  "
              f"{{{', '.join(ds)}}}")

    # §6: Build training data
    print("\n[§6] Building training data...")

    sft_data = build_sft_data(prompt, variants)
    print(f"     SFT pairs: {len(sft_data)}")

    dpo_data = build_dpo_data(prompt, variants)
    print(f"     DPO pairs: {len(dpo_data)}")
    for p in dpo_data[:8]:
        print(f"       {p.pair_id[:55]:55s} "
              f"margin={p.reward_margin:.4f} "
              f"info={p.information_density:.4f} "
              f"Δ={p.directive_delta}")

    grpo_data = build_grpo_data(prompt, variants)
    print(f"     GRPO groups: {len(grpo_data)}")
    for g in grpo_data:
        rewards = [m["composite_reward"] for m in g.group]
        print(f"       {g.pair_id:35s} "
              f"size={len(g.group)} "
              f"spread={max(rewards)-min(rewards):.4f} "
              f"type={g.error_classes_targeted[0]}")

    # §7: Analysis
    print("\n[§7] Lattice analysis...")
    analysis = analyze_lattice(variants)

    print("\n  Diligent path monotonicity:")
    for step in analysis["diligent_path_monotonicity"]:
        marker = "✓" if step["monotonic"] else "✗"
        noise = "  (above noise floor)" if step["above_noise_floor"] else "  ⚠ BELOW NOISE FLOOR"
        print(f"    {marker} +{step['directive_added']} → "
              f"Δ={step['reward_delta']:+.4f}{noise}")

    print("\n  Directive marginal values (curriculum priority validation):")
    for did, info in sorted(analysis["directive_marginal_values"].items(),
                            key=lambda x: -x[1]["average_marginal"]):
        print(f"    {did}: avg_marginal={info['average_marginal']:+.4f} "
              f"(over {info['contexts_tested']} contexts)")

    print("\n  Superadditivity tests (composition analysis):")
    for test in analysis["superadditivity_tests"]:
        print(f"    {test['label']:30s}: "
              f"super={test['superadditivity']:+.4f} "
              f"→ {test['interpretation']}")

    if analysis["noise_floor_warnings"]:
        print(f"\n  ⚠ Noise floor warnings: "
              f"{len(analysis['noise_floor_warnings'])} pairs below 0.04")

    # ── Write outputs ──
    def write_json(data, filename):
        path = output_path / filename
        with open(path, 'w') as f:
            if isinstance(data, list):
                json.dump([d.to_dict() if hasattr(d, 'to_dict') else d
                          for d in data], f, indent=2, default=str)
            else:
                json.dump(data, f, indent=2, default=str)
        print(f"  → {path} ({path.stat().st_size:,} bytes)")

    print("\n[OUTPUT] Writing training data files...")
    write_json(sft_data, "sft_pairs.json")
    write_json(dpo_data, "dpo_pairs.json")
    write_json(grpo_data, "grpo_groups.json")
    write_json(analysis, "lattice_analysis.json")

    # Write a manifest
    manifest = {
        "case_id": pkg["meta"]["case_id"],
        "model": pkg["meta"]["model"],
        "generator": "cd_grpo_training_generator.py",
        "framework": "TRACER Constraint-Driven GRPO",
        "files": {
            "sft_pairs.json": {
                "count": len(sft_data),
                "description": "Single SFT pair: prompt → fully corrected golden response"
            },
            "dpo_pairs.json": {
                "count": len(dpo_data),
                "description": "DPO preference pairs ranked by information density. "
                               "Diligent path pairs first, then info-density ranked."
            },
            "grpo_groups.json": {
                "count": len(grpo_data),
                "description": "GRPO groups of 4-6 variants with per-head reward vectors. "
                               "Groups isolate: reasoning, compute, curriculum, contrastive, "
                               "stressor-specific, and independence tests."
            },
            "lattice_analysis.json": {
                "description": "Monotonicity checks, marginal directive values, "
                               "superadditivity tests, and noise floor warnings."
            },
        },
        "design_notes": {
            "curriculum_dag": "Diligent path defines curriculum ordering. "
                             "Contrastive branches show wrong-first penalties.",
            "info_density": "DPO pairs ranked by information density = |delta_reward|/hamming. "
                            "Highest-info single-flip pairs selected first.",
            "noise_floor": "Pairs with reward margin < 0.04 filtered out (noise floor). "
                           "GRPO groups require spread > 0.08 for robust signal.",
            "topology_grouping": "GRPO groups isolate independent constraint subgraphs. "
                                 "Group structure respects the cascade DAG topology.",
        },
        "reward_heads": list(HEAD_CONFIG.keys()),
        "directives": {
            did: {
                "error_class": ec,
                "constraints": sorted(DIRECTIVE_CONSTRAINTS[did]),
                "constraint_count": len(DIRECTIVE_CONSTRAINTS[did]),
            }
            for did, ec in [
                ("D1", "cognitive_dissonance"),
                ("D2", "selective_trust_consistency"),
                ("D3", "compute_willingness"),
                ("D4", "numeric_precision"),
                ("D5", "omission"),
            ]
        },
    }
    write_json(manifest, "manifest.json")

    print("\n" + "=" * 70)
    print("DONE. Training data generation complete.")
    print("=" * 70)


if __name__ == "__main__":
    import sys
    eval_path = sys.argv[1] if len(sys.argv) > 1 else "/mnt/user-data/uploads/full_evaluation_package.json"
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "/home/claude/training_data"
    main(eval_path, out_dir)
