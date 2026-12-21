"""Conformance: knowledge-agent markdown corpus structure (Batches 01–05)."""

from __future__ import annotations

import pathlib

import pytest

pytestmark = pytest.mark.conformance

EXPECTED_BATCH_FILES = (
    "batch-01-nodes-edges.md",
    "batch-02-governance-nodes-edges.md",
    "batch-03-epistemic-nodes-edges.md",
    "batch-04-contextual-nodes-edges.md",
    "batch-05-agentic-nodes-edges.md",
)


def test_readme_declares_architecture_scale(repo_root: pathlib.Path) -> None:
    readme = repo_root / "docs" / "knowledge-agent" / "README.md"
    text = readme.read_text(encoding="utf-8")
    assert "30 node kinds" in text
    assert "162" in text and "edge" in text.lower()


def test_canonical_node_kinds_line_present(repo_root: pathlib.Path) -> None:
    readme = repo_root / "docs" / "knowledge-agent" / "README.md"
    text = readme.read_text(encoding="utf-8")
    lowered = text.lower()
    assert "canonical list" in lowered
    assert "`Observation`" in text


@pytest.mark.parametrize("filename", EXPECTED_BATCH_FILES)
def test_each_batch_doc_exists(repo_root: pathlib.Path, filename: str) -> None:
    path = repo_root / "docs" / "knowledge-agent" / filename
    assert path.is_file(), f"missing {path}"
    body = path.read_text(encoding="utf-8")
    assert body.lstrip().startswith("#"), f"{filename} should start with H1 heading"


def test_batch01_declares_edge_inventory(repo_root: pathlib.Path) -> None:
    b01 = repo_root / "docs" / "knowledge-agent" / "batch-01-nodes-edges.md"
    text = b01.read_text(encoding="utf-8")
    assert "34" in text
