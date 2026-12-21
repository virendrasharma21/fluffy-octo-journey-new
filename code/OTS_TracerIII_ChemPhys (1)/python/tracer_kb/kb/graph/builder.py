"""GraphBuilder: 4-phase deterministic compile from KB to constraint graph.

Phase 1: Procedure steps -> PROCEDURE_STEP nodes + intra-procedure edges
Phase 2: Cross-procedure consistency (shared variables)
Phase 3: Term distinction nodes (confusion pairs)
Phase 4: Error avoidance nodes (block common errors)

Output: ConstraintGraph — same KB snapshot -> same node/edge multiset.
"""

from __future__ import annotations

from .constraint_types import (
    ConstraintEdge,
    ConstraintEdgeType,
    ConstraintGraph,
    ConstraintNode,
    ConstraintNodeType,
    ConstraintVisibility,
    VerificationMethod,
)
from ..populate import PopulatedKB

__all__ = ["GraphBuilder"]


class GraphBuilder:
    """Deterministic 4-phase constraint graph compiler."""

    def build(self, kb: PopulatedKB) -> ConstraintGraph:
        cg = ConstraintGraph()
        self._phase1_procedure_steps(kb, cg)
        self._phase2_cross_procedure(kb, cg)
        self._phase3_term_distinction(kb, cg)
        self._phase4_error_avoidance(kb, cg)
        return cg

    def _phase1_procedure_steps(self, kb: PopulatedKB, cg: ConstraintGraph) -> None:
        """Each ProcedureStep -> PROCEDURE_STEP node + structural edges."""
        for proc in kb.procedures.values():
            prev_step_id: str | None = None

            for step in proc.steps:
                step_node_id = f"cs:{proc.procedure_id}:{step.step_index:03d}"

                cg.add_node(ConstraintNode(
                    node_id=step_node_id,
                    node_type=ConstraintNodeType.PROCEDURE_STEP,
                    visibility=ConstraintVisibility.IMPLICIT,
                    verification=VerificationMethod.FORMULA,
                    source_procedure_id=proc.procedure_id,
                    source_equation_id=step.equation_ref,
                    source_block_id=step.block_ref,
                    description=step.description,
                ))

                cg.add_edge(ConstraintEdge(
                    from_id=proc.procedure_id,
                    to_id=step_node_id,
                    edge_type=ConstraintEdgeType.PROCEDURE_CONTAINS,
                ))

                if step.equation_ref:
                    cg.add_edge(ConstraintEdge(
                        from_id=step_node_id,
                        to_id=step.equation_ref,
                        edge_type=ConstraintEdgeType.EQUATION_CONTAINS,
                    ))

                if step.block_ref:
                    cg.add_edge(ConstraintEdge(
                        from_id=step_node_id,
                        to_id=step.block_ref,
                        edge_type=ConstraintEdgeType.BLOCK_IMPLEMENTS,
                    ))

                if prev_step_id:
                    cg.add_edge(ConstraintEdge(
                        from_id=prev_step_id,
                        to_id=step_node_id,
                        edge_type=ConstraintEdgeType.DEPENDENCY,
                    ))
                    cg.add_edge(ConstraintEdge(
                        from_id=prev_step_id,
                        to_id=step_node_id,
                        edge_type=ConstraintEdgeType.FEEDS_INTO,
                    ))
                    cg.add_edge(ConstraintEdge(
                        from_id=prev_step_id,
                        to_id=step_node_id,
                        edge_type=ConstraintEdgeType.TEMPORAL_BEFORE,
                    ))

                prev_step_id = step_node_id

                for bc in step.branch_conditions:
                    bc_node_id = f"bc:{bc.condition_id}"
                    cg.add_node(ConstraintNode(
                        node_id=bc_node_id,
                        node_type=ConstraintNodeType.BRANCH_CONDITION,
                        visibility=ConstraintVisibility.IMPLICIT,
                        verification=VerificationMethod.FORMULA,
                        source_procedure_id=proc.procedure_id,
                        source_equation_id=step.equation_ref,
                        description=bc.condition,
                        condition_evaluable=bc.condition_evaluable,
                    ))
                    cg.add_edge(ConstraintEdge(
                        from_id=step_node_id,
                        to_id=bc_node_id,
                        edge_type=ConstraintEdgeType.REQUIRES,
                    ))

                for ec in step.edge_case_handlers:
                    ec_node_id = f"ec:{ec.case_id}"
                    cg.add_node(ConstraintNode(
                        node_id=ec_node_id,
                        node_type=ConstraintNodeType.EDGE_CASE,
                        visibility=ConstraintVisibility.IMPLICIT,
                        verification=VerificationMethod.FORMULA,
                        source_procedure_id=proc.procedure_id,
                        source_equation_id=step.equation_ref,
                        description=ec.trigger,
                        d_c_weight=0.4,
                    ))
                    cg.add_edge(ConstraintEdge(
                        from_id=step_node_id,
                        to_id=ec_node_id,
                        edge_type=ConstraintEdgeType.ENABLES,
                    ))

    def _phase2_cross_procedure(self, kb: PopulatedKB, cg: ConstraintGraph) -> None:
        """For shared variables across procedures: CONSISTENCY + CROSS_PROCEDURE nodes."""
        var_to_steps: dict[str, list[str]] = {}

        for proc in kb.procedures.values():
            for step in proc.steps:
                step_id = f"cs:{proc.procedure_id}:{step.step_index:03d}"
                for vid in step.input_variable_ids:
                    var_to_steps.setdefault(vid, []).append(step_id)
                if step.output_variable_id:
                    var_to_steps.setdefault(step.output_variable_id, []).append(step_id)

        cp_counter = 0
        seen_pairs: set[tuple[str, str]] = set()

        for var_id, step_ids in var_to_steps.items():
            if len(step_ids) < 2:
                continue

            procs_involved = set()
            for sid in step_ids:
                parts = sid.split(":")
                if len(parts) >= 3:
                    procs_involved.add(parts[1])

            if len(procs_involved) >= 2:
                cp_counter += 1
                cp_node_id = f"cp:{cp_counter:04d}"
                cg.add_node(ConstraintNode(
                    node_id=cp_node_id,
                    node_type=ConstraintNodeType.CROSS_PROCEDURE,
                    visibility=ConstraintVisibility.NEVER_STATED,
                    verification=VerificationMethod.FORMULA,
                    description=f"Shared variable {var_id} across procedures",
                    d_c_weight=0.5,
                ))

            for i, sid_a in enumerate(step_ids):
                for sid_b in step_ids[i + 1:]:
                    pair = (min(sid_a, sid_b), max(sid_a, sid_b))
                    if pair in seen_pairs:
                        continue
                    seen_pairs.add(pair)

                    if sid_a in cg.nodes and sid_b in cg.nodes:
                        cg.add_edge(ConstraintEdge(
                            from_id=sid_a,
                            to_id=sid_b,
                            edge_type=ConstraintEdgeType.CONSISTENCY,
                            metadata={"shared_variable": var_id},
                        ))
                        cg.add_edge(ConstraintEdge(
                            from_id=sid_a,
                            to_id=sid_b,
                            edge_type=ConstraintEdgeType.SHARED_INPUT,
                            metadata={"variable": var_id},
                        ))

    def _phase3_term_distinction(self, kb: PopulatedKB, cg: ConstraintGraph) -> None:
        """For each ConfusionPair in terms: TERM_DISTINCTION node (never_stated)."""
        td_counter = 0

        for term in kb.terms.values():
            for cp in term.confusion_pairs:
                td_counter += 1
                td_node_id = f"td:{td_counter:04d}"
                cg.add_node(ConstraintNode(
                    node_id=td_node_id,
                    node_type=ConstraintNodeType.TERM_DISTINCTION,
                    visibility=ConstraintVisibility.NEVER_STATED,
                    verification=VerificationMethod.FORMULA,
                    description=f"Distinguish {term.name} from {cp.confused_with_id}: {cp.distinction}",
                    d_c_weight=0.3,
                ))

                for step_id, step_node in cg.nodes.items():
                    if step_node.node_type != ConstraintNodeType.PROCEDURE_STEP:
                        continue
                    eq_id = step_node.source_equation_id
                    if not eq_id:
                        continue
                    eq = kb.equations.get(eq_id)
                    if eq and term.type_id in eq.input_types:
                        cg.add_edge(ConstraintEdge(
                            from_id=step_id,
                            to_id=td_node_id,
                            edge_type=ConstraintEdgeType.REQUIRES,
                        ))

    def _phase4_error_avoidance(self, kb: PopulatedKB, cg: ConstraintGraph) -> None:
        """For each CommonError in blocks: COMMON_ERROR_AVOIDANCE node (never_stated)."""
        ea_counter = 0

        for block in kb.blocks.values():
            for ce in block.common_errors:
                ea_counter += 1
                ea_node_id = f"ea:{ea_counter:04d}"
                cg.add_node(ConstraintNode(
                    node_id=ea_node_id,
                    node_type=ConstraintNodeType.COMMON_ERROR_AVOIDANCE,
                    visibility=ConstraintVisibility.NEVER_STATED,
                    verification=VerificationMethod.FORMULA,
                    description=ce.description,
                    d_c_weight=0.2,
                ))

                for step_id, step_node in cg.nodes.items():
                    if step_node.source_block_id == block.block_id:
                        cg.add_edge(ConstraintEdge(
                            from_id=step_id,
                            to_id=ea_node_id,
                            edge_type=ConstraintEdgeType.BLOCK_IMPLEMENTS,
                        ))
