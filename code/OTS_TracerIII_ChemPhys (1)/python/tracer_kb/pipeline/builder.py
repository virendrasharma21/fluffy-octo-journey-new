"""
═══════════════════════════════════════════════════════════════════════════════
builder.py — Top-level Constraint Graph Construction
═══════════════════════════════════════════════════════════════════════════════

ARCHITECTURAL ROLE:
    Connects the procedurally parsed abstractions from `kb/layers`
    (Terms, Equations, Blocks, Procedures) into a rigid `ConstraintGraphBuilder`.
    This builder compiles the abstractions into the canonical JSON shape expected
    by the Go DKG ingestor and the Rust graph analyzers.

AUTHOR: Yonatan Brander | CREATED: 2026-04-11
═══════════════════════════════════════════════════════════════════════════════
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from tracer_kb.kb.layers.terms import TermRegistry
from tracer_kb.kb.layers.equations import EquationDefinition
from tracer_kb.kb.layers.blocks import BlockDefinition
from tracer_kb.kb.layers.procedures import ProcedureDefinition


class ConstraintGraphBuilder:
    """Builder for orchestrating the final JSON artifact of the DKG.
    
    WHY THIS EXISTS:
        We need a formalized serialization boundary between the Python object
        abstractions and the raw flat JSON representation required by downstream
        engines (Go API, Rust indexer).
    """

    def __init__(self, version: str = "v1") -> None:
        self.version = version
        self.registry = TermRegistry()
        self.equations: List[EquationDefinition] = []
        self.blocks: List[BlockDefinition] = []
        self.procedures: List[ProcedureDefinition] = []

    def register_term(self, term_id: str, bounds: Dict[str, Any]) -> None:
        """Inject a terminal node."""
        self.registry.register(term_id, bounds)

    def add_equation(self, eq: EquationDefinition) -> None:
        """Inject a constraint formula."""
        # Ensure semantic boundaries have been declared for all required variables
        for var_id in eq.inputs + [eq.output]:
            if var_id not in self.registry.all_terms():
                # Auto-initialize with unbounded ranges if missing, to prevent crash,
                # though strict mode would raise an error here.
                self.registry.register(var_id, {"bounds": [-float('inf'), float('inf')]})
                
        self.equations.append(eq)

    def add_block(self, block: BlockDefinition) -> None:
        """Inject a calculation block."""
        self.blocks.append(block)

    def add_procedure(self, proc: ProcedureDefinition) -> None:
        """Inject an orchestrator procedure."""
        self.procedures.append(proc)

    def compile(self) -> Dict[str, Any]:
        """Compile the entire graph into a canonical dictionary."""
        return {
            "metadata": {
                "version": self.version,
                "node_count": len(self.registry.all_terms()) + len(self.equations),
                "generated_by": "ConstraintGraphBuilder",
            },
            "terms": {t: self.registry.resolve(t) for t in self.registry.all_terms()},
            "equations": [eq.serialize() for eq in self.equations],
            "blocks": [b.serialize() for b in self.blocks],
            "procedures": [p.serialize() for p in self.procedures],
        }

    def write_disk(self, target_path: Path | str) -> None:
        """Dump the compiled DKG into staging."""
        out = Path(target_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(self.compile(), f, indent=2)
