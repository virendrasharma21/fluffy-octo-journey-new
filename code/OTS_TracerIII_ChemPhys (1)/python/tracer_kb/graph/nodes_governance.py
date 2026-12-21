"""Governance layer: 3 node kinds from Batch 02.

RegulatoryBody, StandardRule, ProvenanceSource.
"""

from __future__ import annotations

from datetime import date
from typing import Literal

from tracer_kb.graph.common import NodeBase
from tracer_kb.graph.enums import NodeKind, SourceType, StandardRuleKind


class RegulatoryBody(NodeBase):
    """Institution or actor with formal authority to issue, enforce, or adjudicate rules.

    Governance force originates here.  Agent deployers, platform operators,
    and end users are also modeled as ``RegulatoryBody`` instances so the
    same ``ISSUES`` / ``ENFORCES`` edges apply without new node types.
    """

    kind: Literal[NodeKind.REGULATORY_BODY] = NodeKind.REGULATORY_BODY

    jurisdiction: str | None = None
    mandate_scope: str | None = None
    instrument_types_covered: tuple[str, ...] = ()
    enforcement_mechanism: str | None = None
    international_standards_relationship: str | None = None


class StandardRule(NodeBase):
    """Specific, versioned directive: how items are measured or entities must behave.

    ``rule_kind`` classifies into one of eight categories — from accounting
    standards to agent system prompts.  "Basel III (2010)" and "Basel III
    endgame (20XX)" are different nodes.
    """

    kind: Literal[NodeKind.STANDARD_RULE] = NodeKind.STANDARD_RULE

    rule_identifier: str
    rule_kind: StandardRuleKind
    issuing_body_ref: str | None = None
    effective_date: date | None = None
    jurisdiction_scope_text: str | None = None
    version_identifier: str | None = None
    supersedes_ref: str | None = None
    key_changes_from_prior: str | None = None
    enforcement_consequences: str | None = None
    exemptions: str | None = None
    transition_method: str | None = None
    grandfather_provisions: str | None = None


class ProvenanceSource(NodeBase):
    """Identifiable document or publication carrying authority or influence.

    The chain of custody for "says who?".  Not the same as a StandardRule:
    a rule is an abstract norm; a provenance source is the concrete text
    where it was published.
    """

    kind: Literal[NodeKind.PROVENANCE_SOURCE] = NodeKind.PROVENANCE_SOURCE

    title: str
    source_type: SourceType
    issuing_body_or_author: str | None = None
    publication_date: date | None = None
    binding_authority_level: str | None = None
    doi: str | None = None
    url: str | None = None
    document_identifier: str | None = None
    citation: str | None = None
    version: str | None = None
    supersedes_ref: str | None = None
