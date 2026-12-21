"""Compartmentalize pipeline state: each agent role may only see allowed facets."""

from __future__ import annotations

from enum import Enum
from typing import Any

__all__ = ["AgentRole", "can_see", "redact_for_agent"]


class AgentRole(str, Enum):
    ORCHESTRATOR = "orchestrator"
    ARCHITECT = "architect"
    EXECUTOR = "executor"
    DOCUMENTARIAN = "documentarian"
    EXAMINER = "examiner"
    WRITER = "writer"
    AUDITOR = "auditor"


_VISIBILITY: dict[AgentRole, frozenset[str]] = {
    AgentRole.ORCHESTRATOR: frozenset(
        {
            "dkg",
            "world",
            "slice",
            "inputs",
            "gt_values",
            "exhibits",
            "rubric",
            "hidden",
            "prompt",
        }
    ),
    AgentRole.ARCHITECT: frozenset({"dkg", "world", "slice"}),
    AgentRole.EXECUTOR: frozenset({"dkg", "world", "slice", "inputs", "gt_values"}),
    AgentRole.DOCUMENTARIAN: frozenset({"world", "slice", "inputs"}),
    AgentRole.EXAMINER: frozenset(
        {"dkg", "slice", "inputs", "gt_values", "exhibits"}
    ),
    AgentRole.WRITER: frozenset({"world", "slice", "inputs", "exhibits"}),
    AgentRole.AUDITOR: frozenset(
        {
            "world",
            "slice",
            "inputs",
            "gt_values",
            "exhibits",
            "rubric",
            "hidden",
            "prompt",
        }
    ),
}

_FIELD_MAP: dict[str, str] = {
    "world": "world",
    "slice_bundle": "slice",
    "inputs": "inputs",
    "ground_truth": "gt_values",
    "canonical": "gt_values",
    "exhibits": "exhibits",
    "rubric": "rubric",
    "hidden_constraints": "hidden",
    "prompt": "prompt",
    "observed": "prompt",
}


def can_see(role: AgentRole, field: str) -> bool:
    return field in _VISIBILITY.get(role, frozenset())


def redact_for_agent(role: AgentRole, data: dict[str, Any]) -> dict[str, Any]:
    """Return a shallow copy of ``data`` with disallowed facets replaced by a redaction token."""
    allowed = _VISIBILITY.get(role, frozenset())
    redacted: dict[str, Any] = {}
    for key, value in data.items():
        mapped = _FIELD_MAP.get(key, key)
        if key not in _FIELD_MAP or mapped in allowed:
            redacted[key] = value
        else:
            redacted[key] = "[REDACTED]"
    return redacted
