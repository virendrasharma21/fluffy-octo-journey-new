"""Shared OpenRouter async client for TRACER RLVR distractor generation.

All distractor-generation scripts import call_model() from here so the
HTTP/retry/logging logic lives in one place.
"""
from __future__ import annotations

import asyncio
import os
import time
from pathlib import Path

import httpx

OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY", "")
API_URL = "https://openrouter.ai/api/v1/chat/completions"

HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {OPENROUTER_KEY}",
    "HTTP-Referer": "https://github.com/tracer-iii",
    "X-Title": "TRACER RLVR Distractor Generation",
}

MODELS = {
    "deepseek": "deepseek/deepseek-chat-v3-0324",
    "gemma": "google/gemma-3-27b-it",
    "kimi": "moonshotai/kimi-k2.5",
    "claude": "anthropic/claude-sonnet-4",
}


async def call_model(
    client: httpx.AsyncClient,
    job_id: str,
    model: str,
    system: str,
    user: str,
    max_tokens: int = 6000,
    temperature: float = 0.6,
) -> dict:
    """Call a single model via OpenRouter. Returns dict with job_id, model, text, usage, elapsed."""
    body = {
        "model": model,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    t0 = time.time()
    try:
        resp = await client.post(API_URL, json=body, headers=HEADERS, timeout=300)
        data = resp.json()
        if "error" in data:
            return {"job_id": job_id, "model": model, "text": "", "error": data["error"], "elapsed": time.time() - t0}
        text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        usage = data.get("usage", {})
        return {
            "job_id": job_id,
            "model": model,
            "text": text or "",
            "input_tokens": usage.get("prompt_tokens", 0),
            "output_tokens": usage.get("completion_tokens", 0),
            "elapsed": time.time() - t0,
        }
    except Exception as e:
        return {"job_id": job_id, "model": model, "text": "", "error": str(e), "elapsed": time.time() - t0}


async def call_batch(
    jobs: list[tuple[str, str, str, str]],
    max_tokens: int = 6000,
    temperature: float = 0.6,
) -> list[dict]:
    """Run multiple (job_id, model, system, user) tuples concurrently."""
    async with httpx.AsyncClient() as client:
        tasks = [
            call_model(client, jid, model, sys, usr, max_tokens, temperature)
            for jid, model, sys, usr in jobs
        ]
        return await asyncio.gather(*tasks)
