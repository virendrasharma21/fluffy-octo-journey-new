"""Offline tests for OpenRouter request-payload construction.

No network and no API key required — these exercise ``build_payload`` /
``build_reasoning`` (the request body that mirrors the step-1b path).
"""

from __future__ import annotations

from alibaba_physics import load_config
from alibaba_physics.openrouter import build_payload, build_reasoning


def test_payload_qwen_mirrors_step1b() -> None:
    cfg = load_config()
    msgs = [{"role": "user", "content": "ping"}]
    p = build_payload(cfg, "qwen", msgs, seed=1003)

    # Same shape as orchestrate's OpenRouter branch: model/messages/temperature/max_tokens.
    assert p["model"] == cfg.roles["qwen"].slug == "qwen/qwen3.7-max"
    assert p["messages"] == msgs
    assert p["max_tokens"] == cfg.roles["qwen"].max_tokens
    # Trials must be independent samples -> temperature strictly > 0.
    assert p["temperature"] == cfg.roles["qwen"].temperature > 0.0
    assert p["seed"] == 1003
    # Extended thinking via the unified reasoning field.
    assert p["reasoning"]["effort"] == "high"
    assert p["reasoning"]["enabled"] is True


def test_payload_overrides_and_authoring_reasoning() -> None:
    cfg = load_config()
    msgs = [{"role": "user", "content": "x"}]
    # Explicit per-call overrides win over the role defaults.
    p = build_payload(cfg, "gemini", msgs, temperature=0.0, max_tokens=123)
    assert p["temperature"] == 0.0
    assert p["max_tokens"] == 123
    assert "seed" not in p  # omitted when None

    # Authoring: effort present, thinking OFF -> no "enabled" key.
    ra = build_reasoning(cfg.roles["authoring"])
    assert ra is not None and ra.get("effort") == "medium"
    assert "enabled" not in ra


def test_examiner_slugs_and_base_url() -> None:
    cfg = load_config()
    assert cfg.base_url == "https://openrouter.ai/api/v1"
    assert cfg.roles["gemini"].slug == "google/gemini-3.1-pro-preview"
    assert cfg.roles["chatgpt"].slug == "openai/gpt-5.5"
    # Every examiner enables thinking.
    for role in ("qwen", "gemini", "chatgpt"):
        assert cfg.roles[role].thinking is True
