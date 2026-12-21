"""DKG enrichment passes 1–8.

Each module exposes a single async function:

    run(dkg, rag, llm, budget, audit, checkpoint, cfg, *, verbose, limit)
        → PassStats

Passes operate on the DKG dict in memory. The orchestrator (scripts/dkg_enrich.py)
is responsible for calling write_staging() between passes.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class PassStats:
    pass_number: int
    nodes_total: int = 0
    nodes_processed: int = 0
    nodes_skipped: int = 0
    nodes_errored: int = 0
    nodes_written: int = 0
    total_cost_usd: float = 0.0
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "pass": self.pass_number,
            "nodes_total": self.nodes_total,
            "nodes_processed": self.nodes_processed,
            "nodes_skipped": self.nodes_skipped,
            "nodes_errored": self.nodes_errored,
            "nodes_written": self.nodes_written,
            "total_cost_usd": round(self.total_cost_usd, 6),
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "warnings": self.warnings,
        }
