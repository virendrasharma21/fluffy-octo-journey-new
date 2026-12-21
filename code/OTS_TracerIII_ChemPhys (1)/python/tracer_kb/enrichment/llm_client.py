"""LLM client for the DKG enrichment loop.

Supports two backends selected automatically by available API keys:
  1. Anthropic SDK (ANTHROPIC_API_KEY) — direct, preferred
  2. OpenRouter HTTP (OPENROUTER_API_KEY) — fallback

Model name mapping: config uses "anthropic/claude-*" prefixes (OpenRouter
convention). When using the Anthropic SDK directly, the prefix is stripped:
  "anthropic/claude-opus-4-6"  →  "claude-opus-4-6"
  "anthropic/claude-sonnet-4-6" →  "claude-sonnet-4-6"

Returns (response_text, input_tokens, output_tokens).
Budget + cost tracking is the caller's responsibility (BudgetEnforcer).

Retry policy:
  - Network/timeout: retry up to max_network_retries with exponential backoff
  - Invalid JSON (json_mode=True): retry up to max_json_retries with repair hint
  - 4xx: raise immediately (LlmError)
  - 5xx: retry
"""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

_REPO_ROOT = Path(__file__).resolve().parents[4]
_DOTENV = _REPO_ROOT / ".env"
if _DOTENV.exists():
    load_dotenv(_DOTENV, override=False)

_OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
_DEFAULT_TIMEOUT = 120.0


class LlmError(Exception):
    """Non-retriable LLM error (bad request, auth failure, etc.)."""


class LlmClient:
    def __init__(
        self,
        api_key: str | None = None,
        timeout: float = _DEFAULT_TIMEOUT,
        max_network_retries: int = 3,
        max_json_retries: int = 2,
    ) -> None:
        self._api_key_arg = api_key
        self.timeout = timeout
        self.max_network_retries = max_network_retries
        self.max_json_retries = max_json_retries
        self._backend: str | None = None  # "anthropic" | "openrouter" — resolved on first call

    def _resolve_backend(self) -> tuple[str, str]:
        """Return (backend, api_key). Prefers Anthropic SDK over OpenRouter."""
        anthropic_key = self._api_key_arg or os.environ.get("ANTHROPIC_API_KEY", "")
        openrouter_key = os.environ.get("OPENROUTER_API_KEY", "")
        if anthropic_key:
            return "anthropic", anthropic_key
        if openrouter_key:
            return "openrouter", openrouter_key
        raise RuntimeError(
            "No LLM API key found. Set ANTHROPIC_API_KEY or OPENROUTER_API_KEY "
            "(or pass api_key= to LlmClient())."
        )

    @staticmethod
    def _anthropic_model(model: str) -> str:
        """Strip 'anthropic/' prefix for the Anthropic SDK."""
        return model.removeprefix("anthropic/")

    async def complete(
        self,
        messages: list[dict[str, str]],
        model: str,
        temperature: float = 0.0,
        max_tokens: int = 2048,
        *,
        json_mode: bool = False,
        system: str | None = None,
    ) -> tuple[str, int, int]:
        """Return (response_text, input_tokens, output_tokens)."""
        backend, api_key = self._resolve_backend()

        json_attempt = 0
        current_messages = list(messages)
        while True:
            if backend == "anthropic":
                text, in_tok, out_tok = await self._call_anthropic(
                    api_key, model, current_messages, temperature, max_tokens,
                    json_mode=json_mode, system=system,
                )
            else:
                text, in_tok, out_tok = await self._call_openrouter(
                    api_key, model, current_messages, temperature, max_tokens,
                    json_mode=json_mode, system=system,
                )

            if not json_mode:
                return text, in_tok, out_tok

            try:
                json.loads(self.extract_json_raw(text))
                return text, in_tok, out_tok
            except (json.JSONDecodeError, ValueError) as exc:
                json_attempt += 1
                if json_attempt > self.max_json_retries:
                    raise LlmError(
                        f"Model returned invalid JSON after {json_attempt} attempts: {exc}\n"
                        f"Raw: {text[:300]}"
                    ) from exc
                current_messages = list(messages) + [
                    {"role": "assistant", "content": text},
                    {
                        "role": "user",
                        "content": (
                            "Your previous response was not valid JSON. "
                            f"Error: {exc}. "
                            "Respond with ONLY valid JSON, no markdown fences."
                        ),
                    },
                ]

    # ------------------------------------------------------------------
    # Anthropic SDK backend
    # ------------------------------------------------------------------

    async def _call_anthropic(
        self,
        api_key: str,
        model: str,
        messages: list[dict[str, str]],
        temperature: float,
        max_tokens: int,
        *,
        json_mode: bool = False,
        system: str | None = None,
    ) -> tuple[str, int, int]:
        import anthropic

        sdk_model = self._anthropic_model(model)
        # Add JSON instruction to system prompt when json_mode is True
        sys_parts: list[str] = []
        if system:
            sys_parts.append(system)
        if json_mode:
            sys_parts.append("Respond ONLY with valid JSON. No markdown fences, no prose outside the JSON object.")

        sdk_system = "\n\n".join(sys_parts) if sys_parts else anthropic.NOT_GIVEN

        client = anthropic.AsyncAnthropic(api_key=api_key)
        last_exc: Exception | None = None
        for attempt in range(self.max_network_retries):
            try:
                resp = await client.messages.create(
                    model=sdk_model,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    system=sdk_system,
                    messages=messages,  # type: ignore[arg-type]
                )
                text = "".join(
                    block.text for block in resp.content if hasattr(block, "text")
                )
                in_tok = resp.usage.input_tokens
                out_tok = resp.usage.output_tokens
                return text, in_tok, out_tok
            except anthropic.APIStatusError as exc:
                if exc.status_code and 400 <= exc.status_code < 500:
                    raise LlmError(f"Anthropic {exc.status_code}: {exc.message}") from exc
                last_exc = exc
            except Exception as exc:
                last_exc = exc
            if attempt < self.max_network_retries - 1:
                await asyncio.sleep(min(2 ** (attempt + 1), 16))
        raise RuntimeError(
            f"Anthropic call failed after {self.max_network_retries} retries: {last_exc}"
        )

    # ------------------------------------------------------------------
    # OpenRouter HTTP backend
    # ------------------------------------------------------------------

    async def _call_openrouter(
        self,
        api_key: str,
        model: str,
        messages: list[dict[str, str]],
        temperature: float,
        max_tokens: int,
        *,
        json_mode: bool = False,
        system: str | None = None,
    ) -> tuple[str, int, int]:
        import httpx

        full_messages: list[dict[str, str]] = []
        if system:
            full_messages.append({"role": "system", "content": system})
        full_messages.extend(messages)

        body: dict[str, Any] = {
            "model": model,
            "messages": full_messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if json_mode:
            body["response_format"] = {"type": "json_object"}

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/tracer-iii",
            "X-Title": "Tracer III DKG Enrichment",
        }

        last_exc: Exception | None = None
        async with httpx.AsyncClient(timeout=self.timeout) as http:
            for attempt in range(self.max_network_retries):
                try:
                    resp = await http.post(_OPENROUTER_URL, headers=headers, json=body)
                    if resp.status_code == 200:
                        data = resp.json()
                        choices = data.get("choices", [])
                        if not choices:
                            raise LlmError(f"No choices in OpenRouter response: {data}")
                        text = choices[0].get("message", {}).get("content", "")
                        usage = data.get("usage", {})
                        return text, int(usage.get("prompt_tokens", 0)), int(usage.get("completion_tokens", 0))
                    if 400 <= resp.status_code < 500:
                        raise LlmError(f"OpenRouter HTTP {resp.status_code}: {resp.text[:400]}")
                    last_exc = RuntimeError(f"OpenRouter HTTP {resp.status_code}: {resp.text[:200]}")
                except (httpx.TimeoutException, httpx.ConnectError) as exc:
                    last_exc = exc
                if attempt < self.max_network_retries - 1:
                    await asyncio.sleep(min(2 ** (attempt + 1), 16))
        raise RuntimeError(
            f"OpenRouter call failed after {self.max_network_retries} retries: {last_exc}"
        )

    # ------------------------------------------------------------------
    # JSON extraction helpers
    # ------------------------------------------------------------------

    @staticmethod
    def extract_json_raw(text: str) -> str:
        """Return the raw JSON string from text, stripping markdown fences."""
        stripped = text.strip()
        if stripped.startswith("```"):
            lines = stripped.split("\n")
            inner = lines[1:-1] if lines[-1].strip() == "```" else lines[1:]
            stripped = "\n".join(inner).strip()
        return stripped

    @classmethod
    def extract_json(cls, text: str) -> Any:
        """Parse JSON from text, stripping markdown fences."""
        return json.loads(cls.extract_json_raw(text))
