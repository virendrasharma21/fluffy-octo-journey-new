"""End-to-end: optional subprocess matrix (enable with TRACER_E2E_SUBPROCESS=1)."""

from __future__ import annotations

import os
import pathlib
import shutil
import subprocess
import sys

import pytest

pytestmark = [pytest.mark.e2e]


def _run(cmd: list[str], cwd: pathlib.Path) -> None:
    proc = subprocess.run(cmd, cwd=cwd, check=False, capture_output=True, text=True)
    if proc.returncode != 0:
        msg = proc.stdout + proc.stderr
        raise AssertionError(f"command failed: {cmd}\n{msg}")


@pytest.mark.skipif(
    not os.environ.get("TRACER_E2E_SUBPROCESS"),
    reason="set TRACER_E2E_SUBPROCESS=1 to run cross-language subprocess gates",
)
def test_cargo_test_workspace(repo_root: pathlib.Path) -> None:
    cargo = shutil.which("cargo")
    assert cargo, "cargo not on PATH"
    _run([cargo, "test", "-q"], cwd=repo_root)


@pytest.mark.skipif(
    not os.environ.get("TRACER_E2E_SUBPROCESS"),
    reason="set TRACER_E2E_SUBPROCESS=1 to run cross-language subprocess gates",
)
def test_go_test_module(repo_root: pathlib.Path) -> None:
    go = shutil.which("go")
    assert go, "go not on PATH"
    _run([go, "test", "./..."], cwd=repo_root / "go")


@pytest.mark.skipif(
    not os.environ.get("TRACER_E2E_SUBPROCESS"),
    reason="set TRACER_E2E_SUBPROCESS=1 to run cross-language subprocess gates",
)
def test_python_tests_unit_subset(repo_root: pathlib.Path) -> None:
    py = sys.executable
    cmd = [py, "-m", "pytest", "tests/python/unit", "-q"]
    _run(cmd, cwd=repo_root)
