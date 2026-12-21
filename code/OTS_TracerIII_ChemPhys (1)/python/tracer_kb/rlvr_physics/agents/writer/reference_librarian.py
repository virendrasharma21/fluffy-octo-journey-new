from __future__ import annotations

import httpx


class ReferenceLibrarian:
    """Select and format RAG quotes for the prompt."""

    RAG_URL = "http://localhost:8790/retrieve"

    def gather_references(self, equation_names: list[str], variable_names: list[str]) -> dict[str, list[dict]]:
        """Returns {query_term: [{text, source, page}]}."""
        refs: dict[str, list[dict]] = {}
        client = httpx.Client(timeout=30.0)

        for name in equation_names[:10]:
            hits = self._retrieve(client, f"{name} formula calculation financial", top_k=2)
            if hits:
                refs[name] = hits

        for name in variable_names[:10]:
            hits = self._retrieve(client, f"{name} definition meaning finance", top_k=1)
            if hits:
                refs[name] = hits

        client.close()
        return refs

    def _retrieve(self, client: httpx.Client, query: str, top_k: int) -> list[dict]:
        try:
            resp = client.post(self.RAG_URL, json={"query": query, "top_k": top_k, "rerank": True})
            data = resp.json()
            results = []
            for hit in data.get("hits", []):
                text = hit.get("text", "").strip()
                if len(text) < 30:
                    continue
                source = hit.get("source", "Unknown")
                pages = hit.get("pages", [])
                results.append({
                    "text": text[:300],
                    "source": source[:80],
                    "page": f"p.{pages[0]}" if pages else "",
                })
            return results
        except Exception:
            return []
