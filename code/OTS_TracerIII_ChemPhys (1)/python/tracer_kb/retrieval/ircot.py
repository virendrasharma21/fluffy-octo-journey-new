from __future__ import annotations

import asyncio
import os
import re
import sys
from dataclasses import dataclass, field
from typing import Any

from .retriever import Retriever, ChunkHit

# --- LLM Configuration ---
GEMINI_API_KEY = os.environ.get("GOOGLE_GEMINI_API_KEY", "")
GEMINI_MODEL   = "gemini-2.5-flash"

try:
    from google import genai as _genai
    _genai_client = _genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None
except ImportError:
    _genai_client = None

def _call_gemini(prompt: str) -> str:
    if _genai_client is None:
        return ""
    try:
        resp = _genai_client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        return resp.text or ""
    except Exception as e:
        print(f"Gemini call failed: {e}", file=sys.stderr)
        return ""

@dataclass
class IRCoTResult:
    query: str
    final_answer: str
    steps: list[dict[str, Any]]
    citations: list[str]

class IRCoTAgent:
    """Interleaved Retrieval + Chain-of-Thought agent.

    Generates reasoning step-by-step via Gemini 2.5 Flash. When a step
    references an unknown fact, it issues [RETRIEVE: query] which triggers
    hybrid retrieval; the results are appended as context before the next step.
    Bounded at max_iterations to prevent runaway loops.
    """

    def __init__(self, retriever: Retriever, max_iterations: int = 6) -> None:
        self.retriever = retriever
        self.max_iterations = max_iterations

    async def run(self, query: str) -> IRCoTResult:
        system_prompt = (
            "You are a financial analysis expert. Solve the question step-by-step.\n"
            "When you need a specific fact, formula, or regulatory detail, output "
            "[RETRIEVE: <search query>] and I will provide the relevant textbook passage.\n"
            "When you have sufficient information, output 'FINAL ANSWER: <your answer>'.\n\n"
            f"Question: {query}"
        )

        context = system_prompt
        steps: list[dict[str, Any]] = []
        citations: set[str] = set()

        for i in range(self.max_iterations):
            prompt = context + f"\n\nReasoning Step {i + 1}:"
            step_text = await asyncio.to_thread(_call_gemini, prompt)

            if not step_text:
                break

            step: dict[str, Any] = {"iteration": i + 1, "thought": step_text}

            # Interleaved retrieval
            retrieve_match = re.search(r"\[RETRIEVE:\s*(.*?)\]", step_text)
            if retrieve_match:
                retrieve_query = retrieve_match.group(1).strip()
                hits = await self.retriever.hybrid_search(retrieve_query, top_k=3)
                retrieved = "\n".join(f"[{h.citation}]\n{h.text}" for h in hits)
                for h in hits:
                    citations.add(h.citation)
                step["retrieval"] = {"query": retrieve_query, "context": retrieved}
                context += f"\nStep {i + 1}: {step_text}\n[RETRIEVED CONTEXT]:\n{retrieved}"
            else:
                context += f"\nStep {i + 1}: {step_text}"

            steps.append(step)

            # Check for final answer
            final_match = re.search(r"FINAL ANSWER:\s*(.*)", step_text, re.DOTALL)
            if final_match:
                return IRCoTResult(
                    query=query,
                    final_answer=final_match.group(1).strip(),
                    steps=steps,
                    citations=sorted(citations),
                )

        return IRCoTResult(
            query=query,
            final_answer="(max iterations reached — partial reasoning above)",
            steps=steps,
            citations=sorted(citations),
        )
