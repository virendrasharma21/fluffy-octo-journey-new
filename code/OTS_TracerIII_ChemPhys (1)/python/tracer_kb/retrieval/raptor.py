from __future__ import annotations

import asyncio
import json
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

import hdbscan
import httpx
import lancedb
import numpy as np
import umap
from tqdm.asyncio import tqdm as async_tqdm

from google import genai as _genai

# --- Constants from the plan (Layer 3: Unified Retriever) ---
EMBED_MODEL  = "qwen/qwen3-embedding-8b"   # via OpenRouter
EMBED_DIM    = 4096
DOC_PREFIX   = "Instruct: Represent this financial textbook passage for retrieval\nDocument: "

# --- Paths ---
REPO_ROOT   = Path(__file__).resolve().parent.parent.parent.parent # Tracer III root
LANCEDB_DIR = REPO_ROOT / "lancedb"
RAG_INDEX   = REPO_ROOT / "rag_index.json"

# --- LLM and Embedding API Configuration ---
OPENROUTER_EMBED_URL = "https://openrouter.ai/api/v1/embeddings"
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
GEMINI_API_KEY = os.environ.get("GOOGLE_GEMINI_API_KEY", "")

if not OPENROUTER_API_KEY:
    print("FATAL: OPENROUTER_API_KEY not set", file=sys.stderr)


if not GEMINI_API_KEY:
    print("WARNING: GOOGLE_GEMINI_API_KEY not set", file=sys.stderr)


_genai_client = _genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None


# --- Data Models ---
@dataclass(frozen=True)
class RaptorNode:
    node_id: str
    level: int  # 1 for section summary, 2 for document summary
    cluster_id: int | str # HDBSCAN cluster ID or parent doc ID
    source: str
    summary: str
    vector: list[float]
    child_chunk_ids: list[str] = None # For level 1 nodes, refers to level 0 chunks
    child_node_ids: list[str] = None  # For level 2 nodes, refers to level 1 nodes

# --- Embedding Helpers ---
async def _embed_batch_async(texts: list[str], retries: int = 3) -> list[list[float]]:
    headers = {"Authorization": f"Bearer {OPENROUTER_API_KEY}", "Content-Type": "application/json"}
    for attempt in range(retries):
        try:
            async with httpx.AsyncClient(timeout=120.0) as h:
                r = await h.post(OPENROUTER_EMBED_URL, headers=headers,
                                 json={"model": EMBED_MODEL, "input": texts})
                r.raise_for_status()
            items = sorted(r.json().get("data", []), key=lambda x: x.get("index", 0))
            return [item["embedding"] for item in items]
        except httpx.HTTPStatusError as e: # Handle HTTP errors specifically
            if e.response.status_code == 429:
                print(f"Rate limit hit. Retrying after backoff ({attempt+1}/{retries})...")
                await asyncio.sleep(min(2 ** (attempt + 1), 16))
            elif attempt < retries - 1:
                print(f"HTTP error {e.response.status_code}. Retrying after backoff ({attempt+1}/{retries})...")
                await asyncio.sleep(min(2 ** (attempt + 1), 16))
            else:
                raise RuntimeError(f"Embed failed after retries: {e}") from e
        except Exception as exc:
            if attempt < retries - 1:
                print(f"Embedding error: {exc}. Retrying ({attempt+1}/{retries})...")
                await asyncio.sleep(min(2 ** (attempt + 1), 16))
            else:
                raise RuntimeError(f"Embed failed: {exc}") from exc
    return [] # Unreachable

async def _embed_all_async(texts: list[str], batch_size: int = 32) -> list[list[float]]:
    embeddings: list[list[float]] = []
    n_batches = (len(texts) + batch_size - 1) // batch_size
    
    tasks = []
    for bi in range(n_batches):
        batch = texts[bi * batch_size : (bi + 1) * batch_size]
        tasks.append(_embed_batch_async(batch))
    
    results = await async_tqdm.gather(*tasks, desc="Embedding summaries")
    for res in results:
        embeddings.extend(res)
    return embeddings

# --- RAPTOR Core Logic ---
class Raptor:
    def __init__(self):
        self.db = lancedb.connect(str(LANCEDB_DIR))

    async def _summarize_cluster(self, texts: list[str], source: str, level: int) -> str:
        # Ensure summary is concise, as per plan (200 words)
        prompt = f"""Summarize the key themes and most important information from the following financial textbook passages. The summary should be concise (around 200 words) and capture the core concepts, definitions, and relationships discussed. Mention the source document '{source}' if relevant. This summary will be used as a higher-level representation for retrieval. Focus on financial domain knowledge.

Passages:
{'\n---\n'.join(texts)}

Concise Summary (around 200 words):
"""
        try:
            def _do_generate():
                if _genai_client is None:
                    return ""
                resp = _genai_client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
                return resp.text or ""

            text = await asyncio.to_thread(_do_generate)
            return text
        except Exception as e:
            print(f"Error summarizing cluster for source {source}, level {level}: {e}", file=sys.stderr)
            return f"[SUMMARY ERROR: {e}]"

    async def build_raptor_index(self, rebuild: bool = False):
        print("\n--- Building RAPTOR Hierarchical Index ---")
        
        if "raptor_nodes" in self.db.list_tables() and not rebuild:
            print("Raptor nodes table already exists. Use --rebuild to force a rebuild.")
            return
        
        # 1. Load existing child chunks (Level 0)
        print("Loading existing child chunks (Level 0)...")
        try:
            chunks_table = self.db.open_table("chunks")
        except Exception:
            raise RuntimeError("LanceDB 'chunks' table not found. Please run build_lancedb.py first.")
        # Filter out chunks that don't have embeddings (e.g., from initial ingestion without embedding)
        level0_chunks = chunks_table.to_pandas() # Assuming pandas for ease; for very large datasets, use batches
        if level0_chunks.empty:
            print("No chunks found in LanceDB 'chunks' table. Cannot build RAPTOR index.")
            return
        
        # Ensure all chunks have embeddings, if not, re-embed or filter them out.
        if "vector" not in level0_chunks.columns or level0_chunks["vector"].isnull().any():
            print("WARNING: Some chunks do not have embeddings. Consider re-running build_lancedb.py --rebuild.")
            level0_chunks = level0_chunks.dropna(subset=["vector"])
            if level0_chunks.empty:
                print("No chunks with embeddings found. Cannot build RAPTOR index.")
                return

        # Ensure vectors are numpy arrays for UMAP
        level0_embeddings = np.array(level0_chunks["vector"].tolist())
        level0_chunk_ids = level0_chunks["chunk_id"].tolist()
        level0_texts = level0_chunks["text"].tolist()
        level0_sources = level0_chunks["source"].tolist()

        # --- Level 1: Section Clusters ---
        print("Building Level 1: Section Clusters...")
        reducer = umap.UMAP(n_components=5, random_state=42)
        reduced_embeddings = reducer.fit_transform(level0_embeddings)

        clusterer = hdbscan.HDBSCAN(min_cluster_size=15, metric='euclidean', prediction_data=True)
        clusterer.fit(reduced_embeddings)

        labels = clusterer.labels_ # -1 indicates noise points
        num_clusters = len(set(labels)) - (1 if -1 in labels else 0)
        print(f"Found {num_clusters} Level 1 clusters.")

        level1_nodes_data = []
        level1_summaries_to_embed = []
        for cluster_id in sorted(set(labels)):
            if cluster_id == -1: # Skip noise points for now, or handle specifically if needed
                continue
            
            cluster_indices = np.where(labels == cluster_id)[0]
            cluster_chunk_ids = [level0_chunk_ids[i] for i in cluster_indices]
            cluster_texts = [level0_texts[i] for i in cluster_indices]
            cluster_sources = [level0_sources[i] for i in cluster_indices]
            
            # For simplicity, assign the source of the first chunk in the cluster as the cluster's source
            # A more robust approach might be to determine the dominant source or combine sources
            cluster_source = cluster_sources[0] if cluster_sources else ""
            
            summary = await self._summarize_cluster(cluster_texts, cluster_source, 1)
            level1_summaries_to_embed.append(DOC_PREFIX + summary) # Prepare for embedding
            
            # Store temporary data for Level 1 nodes
            level1_nodes_data.append({
                "cluster_id": cluster_id,
                "source": cluster_source,
                "summary": summary,
                "child_chunk_ids": cluster_chunk_ids,
            })
        
        # Embed Level 1 summaries
        print("Embedding Level 1 summaries...")
        level1_embeddings = await _embed_all_async(level1_summaries_to_embed)

        # Create RaptorNode objects for Level 1
        raptor_nodes_to_write = []
        for i, data in enumerate(level1_nodes_data):
            node_id = f"raptor-L1-{data['cluster_id']}"
            raptor_nodes_to_write.append(
                RaptorNode(
                    node_id=node_id,
                    level=1,
                    cluster_id=data['cluster_id'],
                    source=data['source'],
                    summary=data['summary'],
                    vector=level1_embeddings[i],
                    child_chunk_ids=data['child_chunk_ids'],
                )
            )
        
        # --- Level 2: Document Summaries ---
        print("Building Level 2: Document Summaries...")
        # Group Level 1 nodes by their original PDF source
        grouped_by_source = {}
        for node in raptor_nodes_to_write:
            grouped_by_source.setdefault(node.source, []).append(node)

        level2_nodes_data = []
        level2_summaries_to_embed = []

        for source, nodes in grouped_by_source.items():
            if not nodes:
                continue
            
            doc_texts = [node.summary for node in nodes]
            doc_summary = await self._summarize_cluster(doc_texts, source, 2)
            level2_summaries_to_embed.append(DOC_PREFIX + doc_summary)
            
            level2_nodes_data.append({
                "source": source,
                "summary": doc_summary,
                "child_node_ids": [node.node_id for node in nodes],
            })
        
        # Embed Level 2 summaries
        print("Embedding Level 2 summaries...")
        level2_embeddings = await _embed_all_async(level2_summaries_to_embed)

        # Create RaptorNode objects for Level 2
        for i, data in enumerate(level2_nodes_data):
            node_id = f"raptor-L2-{data['source'].replace('.', '-')}" # Simple ID for doc summaries
            raptor_nodes_to_write.append(
                RaptorNode(
                    node_id=node_id,
                    level=2,
                    cluster_id=data['source'], # Using source as cluster ID for L2
                    source=data['source'],
                    summary=data['summary'],
                    vector=level2_embeddings[i],
                    child_node_ids=data['child_node_ids'],
                )
            )
        
        # Write all RaptorNodes to LanceDB
        print("Writing Raptor nodes to LanceDB...")
        try:
            self.db.drop_table("raptor_nodes")
        except Exception:
            pass
            
        # Convert RaptorNode dataclasses to dicts for LanceDB insertion
        data_to_write = []
        for node in raptor_nodes_to_write:
            node_dict = node.__dict__.copy()
            # Ensure child_chunk_ids and child_node_ids are JSON serializable lists or None
            if node_dict["child_chunk_ids"] is None:
                node_dict["child_chunk_ids"] = []
            if node_dict["child_node_ids"] is None:
                node_dict["child_node_ids"] = []
            data_to_write.append(node_dict)
            
        self.db.create_table("raptor_nodes", data_to_write)
        print(f"Successfully built RAPTOR index with {len(raptor_nodes_to_write)} nodes.")

async def main():
    raptor_builder = Raptor()
    await raptor_builder.build_raptor_index(rebuild=True) # or pass False to only build if not exists

if __name__ == "__main__":
    # Example usage for direct script execution
    # To run this, ensure LanceDB and other dependencies are installed
    # and OPENROUTER_API_KEY and GOOGLE_GEMINI_API_KEY are set in your environment
    asyncio.run(main())
