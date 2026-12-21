"""DKG node embedding cache — lazy, content-hash-keyed, LanceDB-backed.

Lives in the LanceDB `dkg_nodes` table. On pass 0 startup, we compute a
content hash for every DKG node, look up the cache, and embed only the
misses. First run pays ~$0.02 for the full DKG (2128 nodes). Subsequent
runs with no changes pay $0. Editing 10 nodes costs ~$0.0001.

Schema:
    node_id: str               (primary key — unique across the DKG)
    content_sha256: str        (hash of the embed_text; changes → re-embed)
    node_type: str             (var | eq | mod | ...)
    canonical_name: str
    parent_equation_domain: str | null
    embed_text: str            (the string that was hashed and embedded)
    embedding: list[f32, 4096]
    embedded_at: timestamp

Why content_sha256 instead of just storing `embed_text` and comparing strings?
Because LanceDB filter queries on long strings are slow and fragile, and a
64-char hex hash compares in O(1). Also makes it trivial to detect whether
the cache is stale without reading the full text column.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Iterable, Sequence

import lancedb
import pyarrow as pa

from tracer_kb.enrichment.embed_client import EMBED_DIM, EmbedClient, FUNC_PREFIX
from tracer_kb.enrichment.rust_bridge import DkgNodeRow

CACHE_TABLE = "dkg_nodes"


def _content_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _iso_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


@dataclass
class EmbedRequest:
    """One DKG node that needs an embedding (or might already have one in
    the cache). Produced by `prepare_requests` from the DKG dict."""

    node_id: str
    node_type: str
    canonical_name: str
    parent_equation_domain: str | None
    embed_text: str
    content_sha256: str


def _cache_schema() -> pa.Schema:
    return pa.schema(
        [
            pa.field("node_id", pa.string(), nullable=False),
            pa.field("content_sha256", pa.string(), nullable=False),
            pa.field("node_type", pa.string(), nullable=False),
            pa.field("canonical_name", pa.string(), nullable=False),
            pa.field("parent_equation_domain", pa.string(), nullable=True),
            pa.field("embed_text", pa.string(), nullable=False),
            pa.field("embedding", pa.list_(pa.float32(), EMBED_DIM), nullable=False),
            pa.field("embedded_at", pa.string(), nullable=False),
        ]
    )


def _embeddings_to_fixed_size_list(
    vectors: Iterable[Sequence[float]],
) -> pa.Array:
    values: list[float] = []
    count = 0
    for vec in vectors:
        row = list(vec)
        if len(row) != EMBED_DIM:
            raise ValueError(
                f"embedding has length {len(row)}, expected {EMBED_DIM}"
            )
        values.extend(float(x) for x in row)
        count += 1
    flat = pa.array(values, type=pa.float32())
    return pa.FixedSizeListArray.from_arrays(flat, EMBED_DIM)


def open_cache(db: lancedb.DBConnection) -> lancedb.table.Table:
    """Open the dkg_nodes cache table, creating it empty if it doesn't exist."""
    try:
        return db.open_table(CACHE_TABLE)
    except Exception:
        schema = _cache_schema()
        empty = pa.Table.from_pylist([], schema=schema)
        return db.create_table(CACHE_TABLE, data=empty, schema=schema)


def prepare_requests(dkg: dict) -> list[EmbedRequest]:
    """Project the DKG dict into a list of EmbedRequest objects.

    One request per variable and per equation. The embed_text is a
    deterministic concatenation of canonical_name + aliases + definition_short
    (or equivalent for equations), so small edits to aliases or definition
    trigger a cache miss and a re-embed, while reordering unrelated fields
    does not.
    """
    out: list[EmbedRequest] = []

    for var in dkg.get("variables") or []:
        node_id = var.get("node_id")
        if not node_id:
            continue
        name = var.get("canonical_name") or node_id
        aliases = var.get("aliases") or []
        alias_names: list[str] = []
        for a in aliases:
            if isinstance(a, str):
                alias_names.append(a)
            elif isinstance(a, dict):
                alias_name = a.get("name")
                if isinstance(alias_name, str):
                    alias_names.append(alias_name)
        def_short = var.get("definition_short")
        if isinstance(def_short, dict):
            def_short = def_short.get("text")
        def_short = def_short or ""

        # parent_equation_domain is inferred from appears_in[0].equation_id's domain,
        # or the variable's own domain as a fallback. We keep the logic simple here
        # because the disambiguation key usage only cares about this being stable
        # across runs; pass0's disambiguation check has its own resolution path
        # that uses the full DKG dict and is authoritative.
        appears = var.get("appears_in") or []
        pe_domain: str | None = None
        if appears:
            first_eq_id = (appears[0] or {}).get("equation_id")
            if first_eq_id:
                for eq in dkg.get("equations") or []:
                    if eq.get("node_id") == first_eq_id:
                        doms = eq.get("domain") or []
                        if doms:
                            pe_domain = str(doms[0])
                        break
        if pe_domain is None:
            doms = var.get("domain") or []
            if doms:
                pe_domain = str(doms[0])

        embed_text = f"{name}"
        if alias_names:
            embed_text += " | " + " | ".join(alias_names)
        if def_short:
            embed_text += " | " + def_short[:300]

        out.append(
            EmbedRequest(
                node_id=node_id,
                node_type="var",
                canonical_name=name,
                parent_equation_domain=pe_domain,
                embed_text=embed_text,
                content_sha256=_content_sha256(embed_text),
            )
        )

    for eq in dkg.get("equations") or []:
        node_id = eq.get("node_id")
        if not node_id:
            continue
        human = eq.get("human_name") or eq.get("func_name") or node_id
        desc = eq.get("description") or ""
        if isinstance(desc, dict):
            desc = desc.get("text") or ""
        formula = eq.get("formula") or ""
        doms = eq.get("domain") or []
        pe_domain = str(doms[0]) if doms else None

        embed_text = f"{human}"
        if desc:
            embed_text += " | " + str(desc)[:300]
        if formula:
            embed_text += " | " + str(formula)[:200]

        out.append(
            EmbedRequest(
                node_id=node_id,
                node_type="eq",
                canonical_name=human,
                parent_equation_domain=pe_domain,
                embed_text=embed_text,
                content_sha256=_content_sha256(embed_text),
            )
        )

    return out


def lookup_cached(
    table: lancedb.table.Table, requests: Sequence[EmbedRequest]
) -> dict[str, dict]:
    """Return a dict of `node_id -> cached row` for cached entries whose
    content_sha256 matches the request's content_sha256. Misses are absent
    from the dict.
    """
    if not requests:
        return {}
    # Read the whole table and filter in Python. LanceDB has WHERE but
    # the ergonomics for `IN (...)` clauses on thousands of IDs are mediocre.
    # At 2128 rows max, reading the full table is ~30ms and simpler.
    try:
        df = table.to_pandas()
    except Exception:
        return {}
    if len(df) == 0:
        return {}
    by_id = df.set_index("node_id").to_dict(orient="index")
    out: dict[str, dict] = {}
    for req in requests:
        row = by_id.get(req.node_id)
        if row is None:
            continue
        if row.get("content_sha256") == req.content_sha256:
            out[req.node_id] = row
    return out


async def embed_misses(
    client: EmbedClient,
    requests: Sequence[EmbedRequest],
    cached: dict[str, dict],
    *,
    verbose: bool = False,
) -> dict[str, list[float]]:
    """Embed every request that is not already in `cached`. Returns a dict
    of `node_id -> embedding`."""
    misses = [r for r in requests if r.node_id not in cached]
    if verbose:
        print(
            f"[dkg_embedding_cache] {len(cached)} cached, {len(misses)} misses",
            flush=True,
        )
    if not misses:
        return {}
    # The batch size is handled inside EmbedClient.embed_batch.
    texts = [r.embed_text for r in misses]
    embeddings = await client.embed_batch(texts, prefix=FUNC_PREFIX)
    return {r.node_id: emb for r, emb in zip(misses, embeddings)}


def write_new_embeddings(
    table: lancedb.table.Table,
    requests: Sequence[EmbedRequest],
    new_embeddings: dict[str, list[float]],
) -> int:
    """Append new rows to the dkg_nodes cache table. Returns the number of
    rows written.

    For rows whose node_id already exists with a stale content_sha256 (the
    node was edited), we do NOT delete the old row here — we just append
    the new one. On read, `lookup_cached` filters to matching
    content_sha256 so the stale row is ignored. A follow-up compaction pass
    can prune them.
    """
    if not new_embeddings:
        return 0

    rows_to_write: list[dict] = []
    for req in requests:
        emb = new_embeddings.get(req.node_id)
        if emb is None:
            continue
        rows_to_write.append(
            {
                "node_id": req.node_id,
                "content_sha256": req.content_sha256,
                "node_type": req.node_type,
                "canonical_name": req.canonical_name,
                "parent_equation_domain": req.parent_equation_domain,
                "embed_text": req.embed_text,
                "embedding": emb,
                "embedded_at": _iso_now(),
            }
        )
    if not rows_to_write:
        return 0

    schema = _cache_schema()
    # Build the pyarrow table manually so the FixedSizeList column has the
    # right dim declaration.
    batch = {
        "node_id": [r["node_id"] for r in rows_to_write],
        "content_sha256": [r["content_sha256"] for r in rows_to_write],
        "node_type": [r["node_type"] for r in rows_to_write],
        "canonical_name": [r["canonical_name"] for r in rows_to_write],
        "parent_equation_domain": [r["parent_equation_domain"] for r in rows_to_write],
        "embed_text": [r["embed_text"] for r in rows_to_write],
        "embedding": _embeddings_to_fixed_size_list(
            r["embedding"] for r in rows_to_write
        ),
        "embedded_at": [r["embedded_at"] for r in rows_to_write],
    }
    pa_table = pa.table(batch, schema=schema)
    table.add(pa_table)
    return len(rows_to_write)


async def build_dkg_node_rows_with_real_embeddings(
    dkg: dict,
    db: lancedb.DBConnection,
    client: EmbedClient,
    *,
    verbose: bool = False,
) -> list[DkgNodeRow]:
    """Return a list of `DkgNodeRow` objects where the `embedding` field is
    a real qwen3-embedding-8b vector (pulled from the cache or freshly
    computed)."""
    table = open_cache(db)
    requests = prepare_requests(dkg)
    if verbose:
        print(f"[dkg_embedding_cache] prepared {len(requests)} requests", flush=True)

    cached = lookup_cached(table, requests)
    new_embeddings = await embed_misses(client, requests, cached, verbose=verbose)
    if new_embeddings:
        n_written = write_new_embeddings(table, requests, new_embeddings)
        if verbose:
            print(
                f"[dkg_embedding_cache] wrote {n_written} new rows to {CACHE_TABLE}",
                flush=True,
            )

    # Assemble DkgNodeRow list.
    rows: list[DkgNodeRow] = []
    for req in requests:
        if req.node_id in new_embeddings:
            emb = new_embeddings[req.node_id]
        else:
            cached_row = cached.get(req.node_id)
            if cached_row is None:
                # Should not happen — we just embedded misses.
                continue
            raw = cached_row["embedding"]
            emb = list(raw) if not isinstance(raw, list) else raw
        rows.append(
            DkgNodeRow(
                node_id=req.node_id,
                canonical_name=req.canonical_name,
                parent_equation_domain=req.parent_equation_domain,
                embedding=emb,
            )
        )
    return rows
