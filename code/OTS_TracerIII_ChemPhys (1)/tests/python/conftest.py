from __future__ import annotations

import pathlib

import pytest


@pytest.fixture(scope="session")
def repo_root() -> pathlib.Path:
    """Repository root (parent of `tests/`)."""
    return pathlib.Path(__file__).resolve().parents[2]
