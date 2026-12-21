"""Auto-populate the KB procedure layer from dkg_enriched.json.

Transforms:
- Each var: node -> FinancialType + ConfusionPair entries
- Each eq: with Python code -> BuildingBlock (ALGEBRAIC) + Equation (1 step)
- Each equation chain (feeds_in_from/feeds_out_to) -> Procedure with ordered steps
- All wrapped in DomainKBItem with Tier 1 acquisition metadata
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .layers.blocks import (
    AlgebraicPayload,
    BuildingBlock,
    CommonError,
    ExecutionStrategy,
    TestVector,
)
from .layers.equations import Equation, EquationStep
from .layers.item import AcquisitionMetadata, DomainKBItem
from .layers.procedures import (
    BranchCondition,
    EdgeCaseHandler,
    Procedure,
    ProcedureStep,
)
from .layers.terms import ConfusionPair, FinancialType, TypedParam

__all__ = ["PopulatedKB", "populate_from_dkg"]


class PopulatedKB:
    """Container for all KB artifacts auto-generated from DKG data."""

    __slots__ = ("terms", "blocks", "equations", "procedures", "items")

    def __init__(self) -> None:
        self.terms: dict[str, FinancialType] = {}
        self.blocks: dict[str, BuildingBlock] = {}
        self.equations: dict[str, Equation] = {}
        self.procedures: dict[str, Procedure] = {}
        self.items: dict[str, DomainKBItem] = {}

    @property
    def stats(self) -> dict[str, int]:
        return {
            "terms": len(self.terms),
            "blocks": len(self.blocks),
            "equations": len(self.equations),
            "procedures": len(self.procedures),
            "items": len(self.items),
        }


def populate_from_dkg(dkg_path: str | Path) -> PopulatedKB:
    """Read DKG JSON and auto-generate the full KB."""
    with open(dkg_path, encoding="utf-8") as f:  # utf-8: DKG text fields contain non-ASCII (µ, →, ...)
        dkg = json.load(f)

    kb = PopulatedKB()
    variables = dkg.get("variables", [])
    equations = dkg.get("equations", [])

    _populate_terms(kb, variables)
    _populate_blocks_and_equations(kb, equations)
    _populate_procedures(kb, equations)
    _wrap_items(kb)

    return kb


def _populate_terms(kb: PopulatedKB, variables: list[dict]) -> None:
    for var in variables:
        var_id = var.get("node_id", "")
        if not var_id:
            continue

        econ = var.get("economic_type") or "other"
        base_type = econ if econ in (
            "rate", "price", "ratio", "count", "time",
            "currency", "weight", "volatility", "indicator",
        ) else "other"

        vr = var.get("valid_range") or {}
        lo = _safe_float(vr.get("min"))
        hi = _safe_float(vr.get("max"))
        er = var.get("edge_range") or {}
        elo = _safe_float(er.get("min"))
        ehi = _safe_float(er.get("max"))

        confusion_pairs: list[ConfusionPair] = []
        for conf in var.get("confusable_with") or []:
            confusion_pairs.append(ConfusionPair(
                confused_with_id=conf.get("variable_id", ""),
                distinction=conf.get("distinction", ""),
                context=", ".join(conf.get("domains", [])),
                severity="high" if conf.get("cross_domain") else "medium",
            ))

        ft = FinancialType(
            type_id=var_id,
            name=var.get("canonical_name", var_id),
            base_type=base_type,
            unit=var.get("unit"),
            valid_range=(lo, hi) if lo is not None and hi is not None else (None, None),
            edge_range=(elo, ehi) if elo is not None and ehi is not None else (None, None),
            confusion_pairs=tuple(confusion_pairs),
            domain=(var.get("domain") or [None])[0] if var.get("domain") else None,
            source_variable_id=var_id,
        )
        kb.terms[var_id] = ft


def _populate_blocks_and_equations(kb: PopulatedKB, equations: list[dict]) -> None:
    for eq in equations:
        eq_id = eq.get("node_id", "")
        if not eq_id:
            continue

        impl = (eq.get("implementations") or {}).get("python") or {}
        code = impl.get("code", "")
        formula = eq.get("formula", "")

        input_vars = eq.get("input_variables", [])
        typed_params: list[TypedParam] = []
        for iv in input_vars:
            pk = iv.get("param_key", "")
            if pk:
                typed_params.append(TypedParam(
                    param_key=pk,
                    type_ref=iv.get("variable_id", ""),
                    description=iv.get("how_used", "")[:200] if iv.get("how_used") else "",
                ))

        out_var = eq.get("output_variable") or {}
        output_param = TypedParam(
            param_key=out_var.get("variable_id", eq_id).split(":")[-1].replace("-", "_"),
            type_ref=out_var.get("variable_id", ""),
            description=out_var.get("description", "")[:200] if out_var.get("description") else "",
        ) if out_var else None

        common_errors: list[CommonError] = []
        for i, ce in enumerate(eq.get("common_errors") or []):
            text = ce.get("text", "") if isinstance(ce, dict) else str(ce)
            if text:
                common_errors.append(CommonError(
                    error_id=f"ce:{eq_id.split(':')[-1]}:{i:02d}",
                    description=text[:200],
                ))

        test_vectors: list[TestVector] = []
        for tv in (eq.get("cross_validation") or {}).get("test_vectors", []):
            if tv.get("inputs") and tv.get("expected_output") is not None:
                test_vectors.append(TestVector(
                    inputs=tv["inputs"],
                    expected_output=tv["expected_output"],
                    description=tv.get("description"),
                ))

        strategy = _infer_strategy(code)
        payload = _build_payload(strategy, formula, code)

        block = BuildingBlock(
            block_id=f"blk:{eq_id.split(':')[-1]}",
            name=eq.get("human_name", eq.get("func_name", eq_id)),
            strategy=strategy,
            inputs=tuple(typed_params),
            output=output_param,
            payload=payload,
            common_errors=tuple(common_errors),
            test_vectors=tuple(test_vectors),
            source_equation_id=eq_id,
        )
        kb.blocks[block.block_id] = block

        equation = Equation(
            equation_id=eq_id,
            name=eq.get("human_name", eq.get("func_name", eq_id)),
            steps=(EquationStep(step_index=0, block_ref=block.block_id),),
            input_types=tuple(tp.type_ref for tp in typed_params),
            output_type=output_param.type_ref if output_param else None,
            domain=(eq.get("domain") or [None])[0] if eq.get("domain") else None,
            source_equation_id=eq_id,
        )
        kb.equations[eq_id] = equation


def _populate_procedures(kb: PopulatedKB, equations: list[dict]) -> None:
    eq_by_id: dict[str, dict] = {eq["node_id"]: eq for eq in equations if eq.get("node_id")}

    visited: set[str] = set()
    proc_counter = 0

    for eq in equations:
        eq_id = eq.get("node_id", "")
        feeds_out = eq.get("feeds_out_to") or []
        feeds_in = eq.get("feeds_in_from") or []
        if eq_id in visited:
            continue
        if not feeds_out and not feeds_in:
            continue

        chain = _build_chain(eq_id, eq_by_id)
        if len(chain) < 2:
            continue

        for cid in chain:
            visited.add(cid)

        proc_counter += 1
        steps: list[ProcedureStep] = []

        for i, cid in enumerate(chain):
            ceq = eq_by_id.get(cid, {})
            blk_id = f"blk:{cid.split(':')[-1]}"
            input_var_ids = tuple(iv.get("variable_id", "") for iv in ceq.get("input_variables", []))
            output_var_id = (ceq.get("output_variable") or {}).get("variable_id")

            branch_conds: list[BranchCondition] = []
            for j, bc in enumerate(ceq.get("branch_conditions") or []):
                branch_conds.append(BranchCondition(
                    condition_id=bc.get("condition_id", f"bc:{cid.split(':')[-1]}:{j:02d}"),
                    condition=bc.get("condition", ""),
                    condition_evaluable=bc.get("condition_evaluable"),
                ))

            edge_handlers: list[EdgeCaseHandler] = []
            for j, ec in enumerate(ceq.get("edge_cases") or []):
                edge_handlers.append(EdgeCaseHandler(
                    case_id=ec.get("case_id", f"ec:{cid.split(':')[-1]}:{j:02d}"),
                    trigger=ec.get("condition_natural", ""),
                    behavior=ec.get("behavior", ""),
                    visibility=ec.get("visibility", "implicit"),
                ))

            steps.append(ProcedureStep(
                step_index=i,
                equation_ref=cid,
                block_ref=blk_id if blk_id in kb.blocks else None,
                description=ceq.get("human_name", cid),
                branch_conditions=tuple(branch_conds),
                edge_case_handlers=tuple(edge_handlers),
                input_variable_ids=input_var_ids,
                output_variable_id=output_var_id,
            ))

        domain = (eq_by_id[chain[0]].get("domain") or [None])[0] if chain[0] in eq_by_id and eq_by_id[chain[0]].get("domain") else None

        proc = Procedure(
            procedure_id=f"proc:{proc_counter:04d}",
            name=f"Chain from {chain[0]}",
            domain=domain,
            steps=tuple(steps),
        )
        kb.procedures[proc.procedure_id] = proc


def _wrap_items(kb: PopulatedKB) -> None:
    acq = AcquisitionMetadata(tier=1, source="dkg_enriched.json", method="auto_populate")

    for tid, term in kb.terms.items():
        kb.items[f"item:{tid}"] = DomainKBItem(
            item_id=f"item:{tid}", item_type="term", term=term, acquisition=acq,
        )
    for bid, block in kb.blocks.items():
        kb.items[f"item:{bid}"] = DomainKBItem(
            item_id=f"item:{bid}", item_type="block", block=block, acquisition=acq,
        )
    for eid, equation in kb.equations.items():
        kb.items[f"item:{eid}"] = DomainKBItem(
            item_id=f"item:{eid}", item_type="equation", equation=equation, acquisition=acq,
        )
    for pid, proc in kb.procedures.items():
        kb.items[f"item:{pid}"] = DomainKBItem(
            item_id=f"item:{pid}", item_type="procedure", procedure=proc, acquisition=acq,
        )


def _build_chain(start_eq_id: str, eq_by_id: dict[str, dict]) -> list[str]:
    """BFS forward along feeds_out_to to build an ordered chain."""
    chain = [start_eq_id]
    seen = {start_eq_id}
    queue = [start_eq_id]
    while queue:
        current = queue.pop(0)
        for next_id in eq_by_id.get(current, {}).get("feeds_out_to", []):
            if next_id not in seen and next_id in eq_by_id:
                seen.add(next_id)
                chain.append(next_id)
                queue.append(next_id)
                if len(chain) > 20:
                    return chain
    return chain


def _safe_float(val: Any) -> float | None:
    if val is None:
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        return None


def _infer_strategy(code: str) -> ExecutionStrategy:
    if not code:
        return ExecutionStrategy.ALGEBRAIC
    code_lower = code.lower()
    if "scipy.optimize" in code_lower or "root" in code_lower or "fsolve" in code_lower:
        return ExecutionStrategy.ROOT_FINDER
    if "lookup" in code_lower or "table" in code_lower or "dict[" in code_lower:
        return ExecutionStrategy.STATIC_LOOKUP
    if "if " in code_lower and ("elif " in code_lower or code_lower.count("if ") > 2):
        return ExecutionStrategy.DECISION_TREE
    return ExecutionStrategy.ALGEBRAIC


def _build_payload(strategy: ExecutionStrategy, formula: str, code: str) -> Any:
    if strategy == ExecutionStrategy.ALGEBRAIC:
        return AlgebraicPayload(formula=formula, code=code)
    if strategy == ExecutionStrategy.ROOT_FINDER:
        from .layers.blocks import RootFinderPayload
        return RootFinderPayload(objective=formula or code[:100])
    if strategy == ExecutionStrategy.STATIC_LOOKUP:
        from .layers.blocks import StaticLookupPayload
        return StaticLookupPayload()
    if strategy == ExecutionStrategy.DECISION_TREE:
        from .layers.blocks import DecisionTreePayload
        return DecisionTreePayload()
    return AlgebraicPayload(formula=formula, code=code)
