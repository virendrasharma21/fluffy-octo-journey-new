"""Per-node checkpoint store for the DKG enrichment loop.

Each processed node gets an empty marker file at:
  data/graph/enrichment_checkpoint/pass_<N>_<node_id_slug>.done

The checkpoint survives across runs so the loop can be interrupted and resumed
without re-processing completed nodes. Clearing the checkpoint dir forces
a full re-run of all passes.

Usage:

    store = CheckpointStore(REPO_ROOT / "data" / "graph" / "enrichment_checkpoint")
    if store.is_done("pass_2", "var:risk-free-rate"):
        continue
    # ... process node ...
    store.mark_done("pass_2", "var:risk-free-rate")
"""

from __future__ import annotations

import re
from pathlib import Path


def _slug(node_id: str) -> str:
    """Convert a node_id to a safe filesystem slug."""
    return re.sub(r"[^a-zA-Z0-9\-_]", "_", node_id)


class CheckpointStore:
    def __init__(self, checkpoint_dir: Path) -> None:
        self.checkpoint_dir = checkpoint_dir
        checkpoint_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, pass_name: str, node_id: str) -> Path:
        return self.checkpoint_dir / f"{pass_name}_{_slug(node_id)}.done"

    def is_done(self, pass_name: str, node_id: str) -> bool:
        return self._path(pass_name, node_id).exists()

    def mark_done(self, pass_name: str, node_id: str) -> None:
        self._path(pass_name, node_id).touch()

    def count_done(self, pass_name: str) -> int:
        pattern = f"{pass_name}_*.done"
        return sum(1 for _ in self.checkpoint_dir.glob(pattern))

    def clear_pass(self, pass_name: str) -> int:
        """Remove all checkpoints for a given pass. Returns count cleared."""
        cleared = 0
        for p in self.checkpoint_dir.glob(f"{pass_name}_*.done"):
            p.unlink(missing_ok=True)
            cleared += 1
        return cleared

    def clear_all(self) -> int:
        """Remove all checkpoints. Returns count cleared."""
        cleared = 0
        for p in self.checkpoint_dir.glob("*.done"):
            p.unlink(missing_ok=True)
            cleared += 1
        return cleared
