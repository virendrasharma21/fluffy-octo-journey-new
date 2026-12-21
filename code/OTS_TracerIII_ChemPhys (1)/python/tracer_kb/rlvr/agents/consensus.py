"""Multi-model consensus over OpenRouter with optional Go fan-out batching."""

from __future__ import annotations

import os
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

import httpx

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
GO_FANOUT_URL = "http://localhost:8788/llm/batch"

MODELS: dict[str, str] = {
    "claude": "anthropic/claude-sonnet-4-6",
    "deepseek": "deepseek/deepseek-v3.2",
    "gemini": "google/gemini-2.5-flash",
    "kimi": "moonshotai/kimi-k2.5-0127:nitro",
}

TIEBREAKER_SYSTEM = """You arbitrate between two candidate answers to the same task.
Pick the answer that best satisfies the original instructions and is internally consistent.
Reply with exactly one of: ANSWER_A or ANSWER_B on the first line, then the full chosen
answer text (verbatim from that candidate) on the following lines."""


def _rough_cost_usd(tokens_in: int, tokens_out: int) -> float:
    """Heuristic USD estimate when the provider does not return precise cost."""
    return (tokens_in * 0.5 + tokens_out * 1.5) / 1_000_000


def _normalize_for_vote(text: str) -> str:
    return " ".join(text.strip().split())


class ConsensusResult:
    """Outcome of a multi-model consensus round."""

    def __init__(
        self,
        text: str,
        model: str,
        agreement: float,
        cost: float,
        all_responses: dict[str, str],
    ) -> None:
        self.text = text
        self.model = model
        self.agreement = agreement
        self.cost = cost
        self.all_responses = all_responses


def call_single_model(
    model_id: str,
    system: str,
    user: str,
    max_tokens: int = 2048,
    *,
    api_key: str | None = None,
) -> dict[str, Any]:
    """Call a single model via OpenRouter. Returns {text, tokens_in, tokens_out, cost}."""
    key = api_key if api_key is not None else os.environ.get("OPENROUTER_API_KEY", "")
    if not key:
        raise ValueError("OPENROUTER_API_KEY is not set")

    payload: dict[str, Any] = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "max_tokens": max_tokens,
        "temperature": 0.3,
    }

    with httpx.Client(timeout=60.0) as client:
        resp = client.post(
            OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
            },
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()

    if "error" in data:
        err = data["error"]
        msg = err.get("message", str(err)) if isinstance(err, dict) else str(err)
        raise ValueError(msg)

    choices = data.get("choices", [])
    text = ""
    if choices:
        msg0 = choices[0].get("message") or {}
        text = msg0.get("content") or ""

    usage = data.get("usage") or {}
    tokens_in = int(usage.get("prompt_tokens") or 0)
    tokens_out = int(usage.get("completion_tokens") or 0)
    cost = float(usage.get("total_cost") or _rough_cost_usd(tokens_in, tokens_out))

    return {
        "text": text,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "cost": cost,
    }


def call_go_fanout(jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Call the Go fan-out service for batch LLM jobs."""
    with httpx.Client(timeout=120.0) as client:
        resp = client.post(GO_FANOUT_URL, json={"jobs": jobs})
        resp.raise_for_status()
        data = resp.json()
    return list(data.get("results") or [])


def _quorum_threshold(n: int) -> int:
    """Minimum count of matching normalized answers to clear a 3/4 bar (ceil)."""
    if n <= 0:
        return 1
    return max(1, (3 * n + 3) // 4)


def _run_tiebreaker(
    system: str,
    user: str,
    candidate_a: str,
    candidate_b: str,
    max_tokens: int,
    api_key: str,
) -> tuple[str, float]:
    tie_user = (
        f"ORIGINAL USER TASK:\n{user}\n\n"
        f"ANSWER_A:\n{candidate_a}\n\n"
        f"ANSWER_B:\n{candidate_b}\n"
    )
    model_id = MODELS.get("claude", "anthropic/claude-sonnet-4-6")
    out = call_single_model(
        model_id,
        TIEBREAKER_SYSTEM,
        tie_user,
        max_tokens=max_tokens,
        api_key=api_key,
    )
    text = out["text"]
    lines = text.strip().splitlines()
    choice = lines[0].strip().upper() if lines else ""
    body = "\n".join(lines[1:]).strip() if len(lines) > 1 else text.strip()
    if choice.startswith("ANSWER_B"):
        picked = candidate_b if candidate_b in text or body in candidate_b else body
        return picked, float(out["cost"])
    if choice.startswith("ANSWER_A"):
        picked = candidate_a if candidate_a in text or body in candidate_a else body
        return picked, float(out["cost"])
    return (candidate_a if len(candidate_a) >= len(candidate_b) else candidate_b), float(
        out["cost"]
    )


def consensus(
    system: str,
    user: str,
    model_keys: list[str] | None = None,
    max_tokens: int = 2048,
) -> ConsensusResult:
    """Run multi-model consensus. Returns the best response.

    Protocol:
    1. Send to all models in parallel
    2. If >= 3/4 agree: accept majority
    3. If 2/4 agree: tiebreaker via additional reasoning prompt
    4. If < 2/4: reject and return best-effort with low agreement score
    """
    keys = model_keys or list(MODELS.keys())
    api_key = os.environ.get("OPENROUTER_API_KEY", "")

    responses: dict[str, str] = {k: "" for k in keys}
    total_cost = 0.0

    def _one(key: str) -> tuple[str, str, float]:
        model_id = MODELS.get(key, key)
        try:
            result = call_single_model(
                model_id, system, user, max_tokens, api_key=api_key or None
            )
            return key, result["text"], float(result["cost"])
        except Exception:
            return key, "", 0.0

    with ThreadPoolExecutor(max_workers=len(keys)) as pool:
        futures = {pool.submit(_one, k): k for k in keys}
        for fut in as_completed(futures):
            key, text, c = fut.result()
            responses[key] = text
            total_cost += c

    valid = {k: v for k, v in responses.items() if v.strip()}
    if not valid:
        return ConsensusResult("", "", 0.0, total_cost, responses)

    norm_map: dict[str, list[str]] = {}
    for k, v in valid.items():
        norm_map.setdefault(_normalize_for_vote(v), []).append(k)

    counts = Counter({n: len(ks) for n, ks in norm_map.items()})
    top_norm, top_count = counts.most_common(1)[0]
    n_valid = len(valid)
    quorum = _quorum_threshold(n_valid)

    chosen_text = ""
    chosen_model_key = ""
    agreement = 0.0

    if top_count >= quorum:
        chosen_text = next(v for v in valid.values() if _normalize_for_vote(v) == top_norm)
        chosen_model_key = norm_map[top_norm][0]
        agreement = top_count / len(keys)
    elif top_count >= 2 and n_valid >= 4:
        sorted_groups = sorted(norm_map.items(), key=lambda x: len(x[1]), reverse=True)
        if len(sorted_groups) >= 2 and len(sorted_groups[0][1]) == len(sorted_groups[1][1]) == 2:
            a_text = next(
                v for k, v in valid.items() if k in sorted_groups[0][1]
            )
            b_text = next(
                v for k, v in valid.items() if k in sorted_groups[1][1]
            )
            if api_key:
                chosen_text, extra = _run_tiebreaker(
                    system, user, a_text, b_text, max_tokens, api_key
                )
                total_cost += extra
                chosen_model_key = "claude"
                agreement = 0.5
            else:
                chosen_text = a_text if len(a_text) >= len(b_text) else b_text
                chosen_model_key = sorted_groups[0][1][0]
                agreement = 0.5
        else:
            chosen_text = next(v for v in valid.values() if _normalize_for_vote(v) == top_norm)
            chosen_model_key = norm_map[top_norm][0]
            agreement = top_count / len(keys)
    elif top_count >= 2:
        chosen_text = next(v for v in valid.values() if _normalize_for_vote(v) == top_norm)
        chosen_model_key = norm_map[top_norm][0]
        agreement = top_count / len(keys)
    else:
        best_key = max(valid, key=lambda k: len(valid[k]))
        chosen_text = valid[best_key]
        chosen_model_key = best_key
        agreement = top_count / len(keys)

    resolved_model = MODELS.get(chosen_model_key, chosen_model_key)
    return ConsensusResult(
        text=chosen_text,
        model=resolved_model,
        agreement=agreement,
        cost=total_cost,
        all_responses=responses,
    )


__all__ = [
    "MODELS",
    "ConsensusResult",
    "call_go_fanout",
    "call_single_model",
    "consensus",
]
