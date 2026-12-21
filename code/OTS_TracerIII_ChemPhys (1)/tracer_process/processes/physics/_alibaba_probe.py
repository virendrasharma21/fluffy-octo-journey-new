"""Probe the Alibaba aiarena Qwen endpoint and PRINT THE RAW RESPONSE, so the response parsing in
``orchestrate_evaluation_physics._alibaba_complete`` can be matched to exactly what the gateway
returns. Use this when trials come back as ``_(no response)_`` (empty) to see whether the answer
arrives as SSE vs plain JSON, and in ``content`` vs ``reasoning_content``.

No secrets are written anywhere; the key is read from the environment.

    set ALIBABA_API_KEY=...                         (your aiarena key)
    set ALIBABA_PROBE_MODEL=qwen3-max               (optional: the exact model id to test)
    python tracer_process/processes/physics/_alibaba_probe.py

Paste the printed RAW RESPONSE back and the parser can be fixed precisely.
"""
import json
import os
import urllib.error
import urllib.request

BASE = os.environ.get("ALIBABA_BASE_URL", "https://aiarena.alibaba-inc.com/api/openai/v1/chat/completions").rstrip("/")
KEY = os.environ.get("ALIBABA_API_KEY", "")
MODEL = os.environ.get("ALIBABA_PROBE_MODEL", "qwen3.7-max-thinking")

body = {
    "model": MODEL,
    "messages": [{"role": "user", "content": "What is 2+2? Reply with just the final number."}],
    "temperature": 0.9,
    "max_tokens": 2000,
    "stream": True,
    "reasoning": {"enabled": True},
    "reasoning_effort": "high",
}
URL = BASE if BASE.endswith("/chat/completions") else BASE + "/chat/completions"
req = urllib.request.Request(
    URL,
    data=json.dumps(body).encode("utf-8"),
    headers={
        "Authorization": f"Bearer {KEY}",
        "Content-Type": "application/json",
        "Accept": "text/event-stream",
    },
    method="POST",
)
print(f"POST {URL}")
print(f"model={MODEL} | key={'set' if KEY else 'MISSING'} | stream=True reasoning.enabled=True reasoning_effort=high")
print("=" * 78)
try:
    with urllib.request.urlopen(req, timeout=120) as r:
        print("HTTP", getattr(r, "status", "?"))
        raw = r.read().decode("utf-8", errors="replace")
        print(f"is-SSE: {'data:' in raw} | length: {len(raw)} chars")
        print("---- RAW RESPONSE (first 6000 chars) ----")
        print(raw[:6000])
except urllib.error.HTTPError as e:
    print("HTTP", e.code)
    print(e.read().decode("utf-8", errors="replace")[:3000])
except Exception as e:  # noqa: BLE001
    print("ERROR:", repr(e))
