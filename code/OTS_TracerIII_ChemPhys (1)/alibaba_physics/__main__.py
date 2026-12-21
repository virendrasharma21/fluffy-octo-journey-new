"""Module entry point: ``python -m alibaba_physics ...``.

Ensures the repo root is on ``sys.path`` so the package imports whether this is
invoked as ``-m alibaba_physics`` (package already importable) or as a direct
file path (e.g. ``python alibaba_physics/__main__.py``), where the package's
parent directory must be discoverable.
"""

from __future__ import annotations

import os
import sys

# Repo root = parent of this package directory. Insert it so that
# `import alibaba_physics` resolves regardless of how we were launched.
_PKG_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(_PKG_DIR)
for _p in (_REPO_ROOT, _PKG_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

if __package__ in (None, ""):
    # Launched as a file path: import the package explicitly, then dispatch.
    from alibaba_physics.cli import main  # type: ignore[import-not-found]
else:
    from .cli import main


if __name__ == "__main__":
    raise SystemExit(main())
