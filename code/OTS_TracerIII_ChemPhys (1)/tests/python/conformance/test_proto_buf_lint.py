"""Conformance: protobuf + buf toolchain (skipped when `buf` is not installed)."""

from __future__ import annotations

import pathlib
import shutil
import subprocess

import pytest

pytestmark = pytest.mark.conformance


@pytest.mark.skipif(shutil.which("buf") is None, reason="buf CLI not on PATH (brew install buf)")
def test_buf_lint_passes(repo_root: pathlib.Path) -> None:
    proto_dir = repo_root / "proto"
    proc = subprocess.run(
        ["buf", "lint"],
        cwd=proto_dir,
        check=False,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise AssertionError(proc.stdout + proc.stderr)
