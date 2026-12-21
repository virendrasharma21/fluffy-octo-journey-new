"""Maze overlay package — detachable per-scenario constraint graph.

A system prompt enters; a typed ``MazeOverlay`` graph comes out.
Every node is a constraint the agent must navigate — stated or unstated,
environmental or behavioral, compatible or contradictory.

Public surface:
  models    — Pydantic node kinds + CategoryAssignment + MazeOverlay container
  extractor — 9-pass LLM extraction pipeline (system prompt → MazeOverlay)
  network_builder — rule-based intra-maze edge construction + DAG validation
  tension_detector — rule-based + LLM tension detection (TENSIONS_WITH)
"""

from __future__ import annotations

from tracer_kb.maze.models import (
    CoordinationProtocol,
    DataConstraint,
    MazeOverlay,
    MazeTensionEdge,
    MazeDependsOnEdge,
    MazeScopesEdge,
    MazeReinforcesEdge,
    MazeGatesEdge,
    MazeInformsEdge,
    MetaCognitiveRequirement,
    OutputSchema,
    TemporalConstraint,
)

__all__ = [
    "CoordinationProtocol",
    "DataConstraint",
    "MazeDependsOnEdge",
    "MazeGatesEdge",
    "MazeInformsEdge",
    "MazeOverlay",
    "MazeReinforcesEdge",
    "MazeScopesEdge",
    "MazeTensionEdge",
    "MetaCognitiveRequirement",
    "OutputSchema",
    "TemporalConstraint",
]
