from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from typing import Any, Literal

import tiktoken

@dataclass(frozen=True)
class Chunk:
    chunk_id: str          # sha256(source + page + offset)
    parent_id: str         # parent chunk id (for context window expansion)
    source: str            # PDF filename
    pages: list[int]       # page numbers (citation)
    text: str              # child chunk text (256t)
    parent_text: str       # parent chunk text (1024t) — stored, not indexed
    chunk_type: str        # text / table / formula / definition
    has_formula: bool
    formula_density: float
    citation: str          # f"{source}, pp.{pages[0]}–{pages[-1]}"
    section: str | None    # section heading extracted from Gemini output

class Chunker:
    def __init__(self, 
                 chunk_size: int = 256,
                 chunk_overlap: int = 20,
                 parent_chunk_size: int = 1024,
                 encoding_name: str = "cl100k_base") -> None:
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.parent_chunk_size = parent_chunk_size
        self.tokenizer = tiktoken.get_encoding(encoding_name)

    def _get_tokens(self, text: str) -> list[int]:
        return self.tokenizer.encode(text)

    def _get_text_from_tokens(self, tokens: list[int]) -> str:
        return self.tokenizer.decode(tokens)

    def _create_chunk_id(self, source: str, page: int, offset: int) -> str:
        # Using SHA256 to create a unique ID for the chunk
        unique_str = f"{source}-{page}-{offset}"
        return hashlib.sha256(unique_str.encode()).hexdigest()

    def chunk_document(self, 
                       extracted_blocks: list[dict[str, Any]], 
                       source: str) -> list[Chunk]:
        all_chunks: list[Chunk] = []
        document_text_tokens: list[int] = []
        document_page_map: list[int] = [] # Maps token index to page number
        
        # First, concatenate all text and build a token-to-page map
        for block in extracted_blocks:
            block_tokens = self._get_tokens(block["text"])
            document_text_tokens.extend(block_tokens)
            document_page_map.extend([block["page_num"]] * len(block_tokens))

        # Generate parent chunks
        parent_chunks_data: list[dict[str, Any]] = []
        for i in range(0, len(document_text_tokens), self.parent_chunk_size):
            parent_tokens = document_text_tokens[i : i + self.parent_chunk_size]
            parent_text = self._get_text_from_tokens(parent_tokens)
            
            # Determine the pages covered by this parent chunk
            start_token_idx = i
            end_token_idx = min(i + self.parent_chunk_size, len(document_text_tokens))
            pages_covered = sorted(list(set(document_page_map[start_token_idx:end_token_idx])))

            parent_id = self._create_chunk_id(source, pages_covered[0] if pages_covered else 0, i)
            parent_chunks_data.append({
                "parent_id": parent_id,
                "parent_text": parent_text,
                "parent_pages": pages_covered,
            })

        # Generate child chunks and associate with parent chunks
        parent_idx = 0
        for i in range(0, len(document_text_tokens), self.chunk_size - self.chunk_overlap):
            chunk_tokens = document_text_tokens[i : i + self.chunk_size]
            if not chunk_tokens: # handle case where chunk_size - chunk_overlap is very large
                continue

            chunk_text = self._get_text_from_tokens(chunk_tokens)
            
            # Determine the pages covered by this child chunk
            start_token_idx = i
            end_token_idx = min(i + self.chunk_size, len(document_text_tokens))
            pages_covered = sorted(list(set(document_page_map[start_token_idx:end_token_idx])))

            chunk_id = self._create_chunk_id(source, pages_covered[0] if pages_covered else 0, i)

            # Find the most relevant parent chunk for this child chunk
            # This is a simplified approach, a more robust solution might use token overlap or embedding similarity
            # For now, we assume parent chunks are generated sequentially and cover overlapping token ranges
            while parent_idx < len(parent_chunks_data) - 1 and \
                  i >= (self.parent_chunk_size * (parent_idx + 1)):
                parent_idx += 1
            
            current_parent_data = parent_chunks_data[parent_idx]
            
            # Inherit chunk_type, has_formula, formula_density from the extracted blocks that form this chunk
            # This is a simplification; a more accurate approach would involve aggregating these from all blocks contributing to the chunk
            # For now, we take the dominant type or the type of the first block.
            # This part needs to be refined when integrating with extract_documents.py output
            
            # Simplified logic for demonstration - will be properly integrated with Layer 0 output
            chunk_type = "text"
            has_formula = False
            formula_density = 0.0
            section = None
            
            for block in extracted_blocks:
                if block["page_num"] in pages_covered and block["text"] in chunk_text:
                    chunk_type = block.get("chunk_type", "text")
                    has_formula = block.get("has_formula", False)
                    formula_density = block.get("formula_density", 0.0)
                    section = block.get("section", None)
                    break

            all_chunks.append(
                Chunk(
                    chunk_id=chunk_id,
                    parent_id=current_parent_data["parent_id"],
                    source=source,
                    pages=pages_covered,
                    text=chunk_text,
                    parent_text=current_parent_data["parent_text"],
                    chunk_type=chunk_type,
                    has_formula=has_formula,
                    formula_density=formula_density,
                    citation=f"{source}, pp.{pages_covered[0] + 1}–{pages_covered[-1] + 1}",
                    section=section,
                )
            )
        return all_chunks
