from __future__ import annotations

from tracer_kb.rlvr_physics.types import Rubric, RubricItem, ExhibitSet
from ..contracts import ExecutorOutput, DocumentarianOutput, ExaminerOutput
from .constraint_miner import ConstraintMiner
from .trap_designer import TrapDesigner
from .binary_closer import BinaryCloser
from .creative_adversary import CreativeAdversary


class ExaminerAgent:
    """Compile rubric + hidden constraints with adversarial traps."""

    def __init__(self):
        self.miner = ConstraintMiner()
        self.trap_designer = TrapDesigner()
        self.binary_closer = BinaryCloser()
        self.adversary = CreativeAdversary()

    def run(
        self,
        executor_output: ExecutorOutput,
        documentarian_output: DocumentarianOutput,
        graph,
        stated_constraints: list[str] | None = None,
    ) -> ExaminerOutput:
        gt = executor_output.ground_truth
        exhibits = documentarian_output.exhibit_set
        eq_ids = list(gt.execution_order)

        gt_by_eq: dict[str, float] = {}
        for step in gt.steps:
            if step.status == "ok" and step.output is not None:
                gt_by_eq[step.equation_id] = step.output

        # 1. Mine constraints from DKG
        base_items, hidden = self.miner.mine(eq_ids, graph, gt_by_eq)

        # 2. Add extraction checks from exhibits
        for var_id, exhibit_id in documentarian_output.value_location_map.items():
            base_items.append(
                RubricItem(
                    item_id=f"ext_{len(base_items)+1:03d}",
                    equation_id=None,
                    check_type="extraction",
                    description=f"Correctly extract {var_id} from {exhibit_id}",
                    expected=None,
                    tolerance=1e-4,
                    visibility="stated",
                    d_c_weight=0.3,
                    categories=("content_quality_domain_knowledge",),
                    source_constraint_id=None,
                )
            )

        # 3. Design traps
        exhibits_text = "\n".join(ex.content[:200] for ex in exhibits.exhibits)
        trap_items, trap_descs = self.trap_designer.design_traps(
            eq_ids, graph, exhibits_text
        )
        base_items.extend(trap_items)

        # 4. Binary closure
        if stated_constraints:
            closure_items, all_closed = self.binary_closer.close(
                stated_constraints, base_items
            )
            base_items.extend(closure_items)
        else:
            all_closed = True

        # 5. Creative adversary
        chain_summary = " → ".join(eq_ids[:8])
        adversary_findings = self.adversary.invent_failures(chain_summary)

        total_dc = sum(item.d_c_weight for item in base_items)
        rubric = Rubric(items=tuple(base_items), total_d_c=round(total_dc, 3))

        return ExaminerOutput(
            rubric=rubric,
            hidden_constraints=tuple(hidden),
            trap_descriptions=tuple(trap_descs + adversary_findings),
            binary_closure_verified=all_closed,
        )
