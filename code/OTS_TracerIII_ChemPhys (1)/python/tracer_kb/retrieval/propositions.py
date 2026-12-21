from __future__ import annotations

import asyncio
import hashlib
import json
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx
import lancedb
from tqdm.asyncio import tqdm as async_tqdm

from google import genai as _genai

# --- Constants from the plan (Layer 3: Unified Retriever) ---
EMBED_MODEL  = "qwen/qwen3-embedding-8b"   # via OpenRouter
EMBED_DIM    = 4096
PROP_PREFIX  = "Instruct: Represent this financial factual claim for retrieval\nDocument: "

# --- Paths ---
REPO_ROOT   = Path(__file__).resolve().parent.parent.parent.parent # Tracer III root
LANCEDB_DIR = REPO_ROOT / "lancedb"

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
class Proposition:
    prop_id: str
    chunk_id: str      # ID of the parent chunk it was extracted from
    source: str
    pages: list[int]
    text: str          # The atomic factual claim
    vector: list[float]
    citation: str

# --- Embedding Helpers (copied from raptor.py for now, can be refactored to a common util) ---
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
        except httpx.HTTPStatusError as e: 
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
    return []

async def _embed_all_async(texts: list[str], batch_size: int = 32) -> list[list[float]]:
    embeddings: list[list[float]] = []
    n_batches = (len(texts) + batch_size - 1) // batch_size
    
    tasks = []
    for bi in range(n_batches):
        batch = texts[bi * batch_size : (bi + 1) * batch_size]
        tasks.append(_embed_batch_async(batch))
    
    results = await async_tqdm.gather(*tasks, desc="Embedding propositions")
    for res in results:
        embeddings.extend(res)
    return embeddings

# --- Proposition Extraction Logic ---
PROP_PROMPT = """Break this financial text into atomic factual propositions.
Each proposition must be:
- 1–3 sentences
- Self-contained (contains its own subject, no pronouns referring outside)
- A verifiable claim (not an instruction or opinion)
Output as a JSON array of strings.

Text: {chunk_text}
"""

class PropositionExtractor:
    def __init__(self):
        self.db = lancedb.connect(str(LANCEDB_DIR))

    async def _extract_propositions_from_text(self, text: str) -> list[str]:
        prompt = PROP_PROMPT.format(chunk_text=text)
        raw_json = ""
        try:
            def _do_generate():
                if _genai_client is None:
                    return ""
                resp = _genai_client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
                return resp.text or ""

            raw_json = await asyncio.to_thread(_do_generate)
            if not raw_json:
                return []

            # Clean markdown fences
            if raw_json.strip().startswith("```json") and raw_json.strip().endswith("```"):
                raw_json = raw_json.strip()[len("```json"):-len("```")].strip()
            elif raw_json.strip().startswith("```") and raw_json.strip().endswith("```"):
                raw_json = raw_json.strip()[len("```"):-len("```")].strip()

            return json.loads(raw_json)
        except json.JSONDecodeError as e:
            print(f"JSON decode error from Gemini: {e}\nRaw response: {raw_json}", file=sys.stderr)
            return []
        except Exception as e:
            print(f"Error extracting propositions: {e}", file=sys.stderr)
            return []

    async def build_propositions_table(self, rebuild: bool = False):
        print("\n--- Building Proposition Table ---")

        if "propositions" in self.db.list_tables() and not rebuild:
            print("Propositions table already exists. Use --rebuild to force a rebuild.")
            return
        
        print("Loading parent chunks...")
        try:
            self.db.open_table("chunks")
        except Exception:
            raise RuntimeError("LanceDB 'chunks' table not found. Please run build_lancedb.py first.")
        
        chunks_table = self.db.open_table("chunks")
        # Retrieve only parent chunks (or all chunks if parent_id is not explicitly marked)
        # For now, let's assume the 'chunks' table contains all chunks, and we extract propositions from 'parent_text' if available
        all_chunks_data = chunks_table.to_pandas()
        if all_chunks_data.empty:
            print("No chunks found in LanceDB 'chunks' table. Cannot extract propositions.")
            return

        propositions_to_embed = []
        proposition_metadata = []
        
        # Process parent chunks. If `parent_text` exists, use that. Otherwise, use `text`.
        parent_texts_iter = async_tqdm(all_chunks_data.iterrows(), total=len(all_chunks_data), desc="Extracting propositions")
        
        for _, row in parent_texts_iter:
            chunk_text_for_extraction = row["parent_text"] if "parent_text" in row and row["parent_text"] else row["text"]
            if not chunk_text_for_extraction:
                continue

            propositions = await self._extract_propositions_from_text(chunk_text_for_extraction)
            
            for prop_text in propositions:
                # Generate a unique ID for each proposition
                prop_id = hashlib.sha256(f"{row["chunk_id"]}-{prop_text}".encode()).hexdigest()
                propositions_to_embed.append(PROP_PREFIX + prop_text)
                proposition_metadata.append({
                    "prop_id": prop_id,
                    "chunk_id": row["chunk_id"],
                    "source": row["source"],
                    "pages": row["pages"],
                    "text": prop_text,
                    "citation": row["citation"], # Inherit citation from parent chunk
                })
        
        print(f"Extracted {len(propositions_to_embed)} propositions. Embedding them...")
        if not propositions_to_embed:
            print("No propositions to embed.")
            return

        embedded_propositions = await _embed_all_async(propositions_to_embed)

        propositions_to_write = []
        for i, meta in enumerate(proposition_metadata):
            propositions_to_write.append(
                Proposition(
                    prop_id=meta["prop_id"],
                    chunk_id=meta["chunk_id"],
                    source=meta["source"],
                    pages=meta["pages"],
                    text=meta["text"],
                    vector=embedded_propositions[i],
                    citation=meta["citation"],
                )
            )
        
        print("Writing propositions to LanceDB...")
        try:
            self.db.drop_table("propositions")
        except Exception:
            pass
            
        # Convert Proposition dataclasses to dicts for LanceDB insertion
        data_to_write = [prop.__dict__ for prop in propositions_to_write]
        self.db.create_table("propositions", data_to_write)
        print(f"Successfully built propositions table with {len(propositions_to_write)} entries.")

async def main():
    extractor = PropositionExtractor()
    await extractor.build_propositions_table(rebuild=True) # or pass False to only build if not exists

if __name__ == "__main__":
    asyncio.run(main())
