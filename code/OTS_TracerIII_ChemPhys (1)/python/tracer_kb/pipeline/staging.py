"""Atomic staging file I/O for the DKG enrichment loop.

Implements the write pattern described in docs/spec/dkg-pipeline.md §5:

    write to .tmp  →  fsync  →  rename to .staging.json

This is atomic on POSIX and prevents file watchers from observing a
half-written file. Promotion (staging → main) and discard are also
exposed as explicit, atomic operations.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

__all__ = ["write_staging", "promote", "discard", "read_current"]


def _atomic_write_json(data: dict[str, Any], final_path: Path) -> None:
    final_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = final_path.with_suffix(final_path.suffix + ".tmp")
    payload = json.dumps(data, indent=2, sort_keys=False, ensure_ascii=False)
    with open(tmp_path, "w", encoding="utf-8") as fh:
        fh.write(payload)
        fh.flush()
        try:
            os.fsync(fh.fileno())
        except OSError:
            pass
    os.replace(tmp_path, final_path)


def write_staging(data: dict[str, Any], staging_path: Path) -> None:
    """Write ``data`` to ``staging_path`` atomically.

    Writes to ``<staging_path>.tmp``, fsyncs, then ``os.replace``s into place.
    """
    _atomic_write_json(data, Path(staging_path))


def promote(staging_path: Path, main_path: Path, keep_backup: bool = True) -> None:
    """Promote staging → main atomically.

    If the main file exists and ``keep_backup`` is True, it is moved to
    ``<main_path>.bak`` (overwriting any prior ``.bak``). Then staging is
    renamed to main. If no staging file exists, this is a no-op.
    """
    staging = Path(staging_path)
    main = Path(main_path)
    if not staging.exists():
        return
    if main.exists():
        if keep_backup:
            backup = main.with_suffix(main.suffix + ".bak")
            os.replace(main, backup)
        else:
            main.unlink()
    os.replace(staging, main)


def discard(staging_path: Path) -> None:
    """Delete the staging file if present; no-op otherwise."""
    staging = Path(staging_path)
    if staging.exists():
        staging.unlink()


def read_current(main_path: Path, staging_path: Path) -> tuple[dict[str, Any], str]:
    """Return ``(data, source)`` where source is ``"staging"`` or ``"main"``.

    Prefers staging if it exists; falls back to main.
    """
    staging = Path(staging_path)
    main = Path(main_path)
    if staging.exists():
        with open(staging, encoding="utf-8") as fh:
            return json.load(fh), "staging"
    with open(main, encoding="utf-8") as fh:
        return json.load(fh), "main"
