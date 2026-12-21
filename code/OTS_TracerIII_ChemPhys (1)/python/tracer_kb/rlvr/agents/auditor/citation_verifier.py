"""Verify that citations in ideal_response point to real exhibit content."""

from __future__ import annotations

import re


class CitationVerifier:
    """Extract exhibit citations from ideal_response and verify against exhibits."""

    _CITE_PATTERN = re.compile(
        r"(?:from|in|per|see|ref(?:erence)?\.?)\s+"
        r"(Exhibit\s+[A-Z0-9]+|Artifact\s+\d+)"
        r"(?:[,\s]+(?:line|row|item)\s+(\d+))?",
        re.IGNORECASE,
    )

    _VALUE_NEAR_CITE = re.compile(
        r"([\d,]+\.?\d*)\s*(?:%|bps)?\s*"
        r"(?:from|in|per)\s+(Exhibit\s+[A-Z0-9]+|Artifact\s+\d+)",
        re.IGNORECASE,
    )

    def verify(
        self,
        ideal_response: str,
        exhibits: list[dict],
    ) -> tuple[bool, list[str]]:
        issues: list[str] = []

        exhibit_by_id: dict[str, str] = {}
        for ex in exhibits:
            eid = ex.get("exhibit_id", "")
            content = ex.get("content", "")
            exhibit_by_id[eid.lower()] = content
            # Also index by common aliases
            for alias in [eid, eid.replace("_", " "), eid.replace("-", " ")]:
                exhibit_by_id[alias.lower()] = content

        # Check value+citation pairs
        for m in self._VALUE_NEAR_CITE.finditer(ideal_response):
            raw_value = m.group(1).replace(",", "")
            cited_exhibit = m.group(2).strip()

            content = exhibit_by_id.get(cited_exhibit.lower(), "")
            if not content:
                issues.append(
                    f"Citation references '{cited_exhibit}' but no such exhibit exists"
                )
                continue

            if raw_value not in content:
                issues.append(
                    f"Value {raw_value} attributed to '{cited_exhibit}' "
                    f"but not found in that exhibit's content"
                )

        return len(issues) == 0, issues