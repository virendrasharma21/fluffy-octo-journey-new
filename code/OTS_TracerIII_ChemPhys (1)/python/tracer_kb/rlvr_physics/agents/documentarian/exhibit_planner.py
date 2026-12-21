from __future__ import annotations


class ExhibitPlanner:
    """Decide which documents to create and what goes where."""

    SOURCE_TO_DOC = {
        "market": "market_data",
        "market_observable": "market_data",
        "contractual": "term_sheet",
        "derived": "analyst_report",
        "derived_from_model": "financial_statement",
        "assumed": "assumptions_memo",
        "institutional": "regulatory_filing",
        "temporal": "time_series",
    }

    def plan(
        self,
        variable_manifest: dict[str, str],
        graph,
        eq_ids: list[str],
    ) -> dict[str, list[str]]:
        """Returns doc_type -> list of var_ids to embed in that document."""
        groups: dict[str, list[str]] = {}
        for var_id, source_type in variable_manifest.items():
            doc_type = self.SOURCE_TO_DOC.get(source_type, "financial_statement")
            groups.setdefault(doc_type, []).append(var_id)
        return groups
