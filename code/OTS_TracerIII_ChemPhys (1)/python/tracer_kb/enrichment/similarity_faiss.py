"""Faiss + rapidfuzz parallel backend for the pass-0 bulk matcher.

Same input/output contract as `rust_bridge.bulk_match` so the orchestrator
can swap between them via `Pass0Config.backend`.

Why this exists alongside the Rust path:
- Faiss is the standard vector-search library and handles batch top-k in C++
  with SIMD acceleration. At slice-2 scale (8k extracts × 2k DKG nodes) it
  runs in ~10ms on a single CPU core.
- rapidfuzz is the standard Python fuzzy-string library, written in C++ with
  comparable performance to native `strsim` calls.
- Together they cut the cross-language boundary from {Python, Rust} to just
  {Python}, eliminating Arrow IPC marshaling and subprocess overhead.

The Rust path is kept for two reasons:
- It serves the HTTP `dkg_similarity_server` binary needed by the Go fan-out
  service in slice 3
- It's a reference implementation that lets us A/B test the faiss path
  during development

Both backends produce `MatchRow` objects with identical semantics. The
unified pytest in tests/python/test_pass0.py exercises both via parametrize.
"""

from __future__ import annotations

from typing import Sequence

import faiss
import numpy as np
from rapidfuzz import fuzz

from tracer_kb.enrichment.rust_bridge import DkgNodeRow, ExtractRow, MatchRow


def _stack_to_unit_matrix(rows: Sequence[Sequence[float]], dim: int) -> np.ndarray:
    """Stack a list of vectors into a (n, dim) float32 matrix and L2-normalise
    each row in place. faiss.IndexFlatIP gives cosine similarity when both
    sides are unit-normalised.
    """
    if not rows:
        return np.zeros((0, dim), dtype=np.float32)
    arr = np.asarray(rows, dtype=np.float32)
    if arr.ndim != 2 or arr.shape[1] != dim:
        raise ValueError(
            f"expected (n, {dim}) embedding matrix, got shape {arr.shape}"
        )
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    # Avoid divide-by-zero on zero rows; leave them as zero vectors.
    norms[norms == 0] = 1.0
    arr /= norms
    return np.ascontiguousarray(arr, dtype=np.float32)


def _normalize_name(s: str) -> str:
    """Mirror of the Rust `normalize_name` so the two backends agree on
    name comparisons. Lowercase, strip non-alphanumerics, collapse whitespace.
    """
    out: list[str] = []
    last_space = True
    for ch in s:
        if ch.isalnum():
            out.append(ch.lower())
            last_space = False
        elif not last_space:
            out.append(" ")
            last_space = True
    s2 = "".join(out)
    return s2.rstrip()


def _name_similarity(a: str, b: str) -> float:
    """Jaro-Winkler on normalised names, returning a score in [0, 1].

    rapidfuzz.fuzz.token_sort_ratio and WRatio also exist; we use Jaro-Winkler
    specifically to match the Rust `strsim::jaro_winkler` semantics so the
    two backends produce identical name_score values for the same pair.
    """
    na = _normalize_name(a)
    nb = _normalize_name(b)
    if not na or not nb:
        return 0.0
    # rapidfuzz.distance.JaroWinkler.normalized_similarity returns a value in
    # [0, 1] equivalent to strsim::jaro_winkler.
    from rapidfuzz.distance import JaroWinkler

    return float(JaroWinkler.normalized_similarity(na, nb))


def bulk_match(
    dkg_rows: Sequence[DkgNodeRow],
    extract_rows: Sequence[ExtractRow],
    *,
    dim: int,
    min_cosine: float = 0.75,
    min_name_score: float = 0.8,
    cosine_weight: float = 0.6,
    top_k_per_query: int = 5,
    work_dir=None,  # accepted for interface parity, unused
    verbose: bool = False,
) -> list[MatchRow]:
    """Faiss + rapidfuzz implementation of the bulk matcher.

    Mirrors the contract of `rust_bridge.bulk_match`. Returns a flat list of
    `MatchRow` objects sorted within each query by combined score (descending),
    truncated to `top_k_per_query` per query.
    """
    if not dkg_rows or not extract_rows:
        return []

    name_weight = max(0.0, 1.0 - cosine_weight)

    # Stack and normalize both sides.
    query_matrix = _stack_to_unit_matrix(
        [r.embedding for r in dkg_rows], dim
    )
    corpus_matrix = _stack_to_unit_matrix(
        [r.embedding for r in extract_rows], dim
    )

    if verbose:
        print(
            f"[similarity_faiss] {query_matrix.shape[0]} queries × "
            f"{corpus_matrix.shape[0]} corpus rows, dim={dim}",
            flush=True,
        )

    # Faiss IndexFlatIP: brute-force inner product. For our scale this is
    # fastest because no index build cost. If we ever scale to 100k+ rows,
    # switch to IndexIVFFlat or IndexHNSWFlat.
    index = faiss.IndexFlatIP(dim)
    index.add(corpus_matrix)

    # Over-fetch from faiss because the cosine threshold filter happens
    # after the search, and the name-score filter on top of that means we
    # need more raw results than top_k_per_query to fill each query's
    # final top-k after filtering.
    fetch_k = min(corpus_matrix.shape[0], max(top_k_per_query * 4, 16))
    cosines, corpus_idxs = index.search(query_matrix, fetch_k)
    # cosines, corpus_idxs are shape (n_queries, fetch_k).

    out: list[MatchRow] = []
    n_queries = query_matrix.shape[0]
    for qi in range(n_queries):
        q_name = dkg_rows[qi].canonical_name
        local: list[MatchRow] = []
        for slot in range(fetch_k):
            ci = int(corpus_idxs[qi, slot])
            if ci < 0:
                # Faiss returns -1 for unfilled slots when fetch_k > corpus.
                continue
            cosine = float(cosines[qi, slot])
            if cosine < min_cosine:
                continue
            c_name = extract_rows[ci].name
            name_score = _name_similarity(q_name, c_name)
            if name_score < min_name_score:
                continue
            combined = cosine_weight * cosine + name_weight * name_score
            local.append(
                MatchRow(
                    node_id=dkg_rows[qi].node_id,
                    extract_id=extract_rows[ci].extract_id,
                    extract_type=extract_rows[ci].type_,
                    extract_name=c_name,
                    cosine=cosine,
                    name_score=name_score,
                    combined=combined,
                )
            )
        # Sort the per-query candidates by combined desc and truncate.
        local.sort(key=lambda m: m.combined, reverse=True)
        out.extend(local[:top_k_per_query])

    return out
