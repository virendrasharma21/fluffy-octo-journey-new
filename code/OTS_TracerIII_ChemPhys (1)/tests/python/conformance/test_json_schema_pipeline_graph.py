"""Conformance: pipeline graph JSON ↔ JSON Schema (draft 2020-12)."""

from __future__ import annotations

import json
import pathlib

import jsonschema
import pytest

pytestmark = pytest.mark.conformance


def test_fixture_instance_validates(repo_root: pathlib.Path) -> None:
    base = repo_root / "fixtures" / "conformance"
    schema_path = base / "pipeline_graph.schema.json"
    data_path = base / "pipeline_graph.valid.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    payload = json.loads(data_path.read_text(encoding="utf-8"))
    jsonschema.validate(payload, schema)
