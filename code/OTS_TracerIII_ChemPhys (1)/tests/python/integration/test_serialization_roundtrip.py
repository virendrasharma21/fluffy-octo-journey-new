"""Integration: cross-format serialization (requires main deps)."""

from __future__ import annotations

import pathlib

import pytest
import yaml
from pydantic import BaseModel, Field

pytestmark = pytest.mark.integration


class SampleModel(BaseModel):
    name: str = Field(min_length=1)
    count: int = Field(ge=0)


def test_pydantic_yaml_roundtrip(tmp_path: pathlib.Path) -> None:
    m = SampleModel(name="tracer", count=3)
    path = tmp_path / "sample.yaml"
    path.write_text(yaml.safe_dump(m.model_dump(), sort_keys=True), encoding="utf-8")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    rebuilt = SampleModel.model_validate(data)
    assert rebuilt == m


def test_orjson_roundtrip() -> None:
    import orjson

    payload = {"ok": True, "values": [1, 2, 3]}
    raw = orjson.dumps(payload)
    assert orjson.loads(raw) == payload
