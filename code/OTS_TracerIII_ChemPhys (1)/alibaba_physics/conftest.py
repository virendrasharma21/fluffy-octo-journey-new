"""pytest bootstrap: put the repo root on sys.path so ``alibaba_physics``
imports regardless of the cwd pytest is invoked from."""

from __future__ import annotations

import os
import sys

_PKG_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(_PKG_DIR)
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)
