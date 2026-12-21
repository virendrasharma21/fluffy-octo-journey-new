"""Unified LLM provider routing -- the SINGLE source of truth for how a model slug
maps to a provider, its ``.env`` key(s), an endpoint, and the request/response shape.

Imported by every LLM-dispatch surface the chemistry general-case pipeline touches, so
the key GATE, the connectivity PREFLIGHT, and the actual CALL never diverge:

  * ``tracer_process/evaluation_cases_creation/orchestrate_evaluation_chemistry.py``
    -- ``_provider_env_var`` / ``required_env_vars`` / ``_preflight_api`` /
      ``_get_response_from_prompt`` (drives the examine subject + judges via
      ``Step1bRoutineClient`` and the generation key-gate/preflight).
  * ``scripts/generate_rlvr_cases_chemistry.py`` -- ``_call_llm`` (the generation
    subprocess: author + audit + coherence judge + the generation key pool).
  * ``alibaba_chemistry/template_export.py`` -- ``_call_opus`` (grading / unit-rescue /
    rephrase / ideal-strip / examine-judge), which delegates to the two functions above.

Routing table (FIRST match wins). Native 1st-party lanes use DISTINCT prefixes so
OpenRouter stays the universal catch-all -- NOTHING that worked before changes:

    bedrock/<model-id>            -> AWS Bedrock (Converse API, boto3)
    azure/<deployment>           -> Azure OpenAI / Microsoft Copilot
    copilot/<deployment>         ->   (alias of azure/)
    google/<id> | gemini*        -> Google Gemini (generateContent)
    *claude* | anthropic/<id>    -> Anthropic Messages
    alibaba/<id> | dashscope/<id>-> Alibaba DashScope (Qwen, streaming + thinking)
    xai/<id> | grok*             -> xAI direct
    deepseek1p/<id>              -> DeepSeek 1st-party (api.deepseek.com)
    openai1p/<id>                -> OpenAI 1st-party (api.openai.com)
    moonshot/<id> | kimi*        -> Moonshot / Kimi (api.moonshot.ai)
    ling1p/<id>                  -> Ling (Ant inclusionAI) via $LING_BASE_URL
    <vendor>/<slug> (any other)  -> OpenRouter   (deepseek/, openai/, qwen/, x-ai/,
                                                   moonshotai/, inclusionai/, meta-llama/, ...)
    <bare-name>                  -> OpenRouter   (legacy fallback)

Every provider therefore has BOTH a native lane (its own key) AND a zero-config
OpenRouter lane (one OPENROUTER_API_KEY, using the vendor's OpenRouter slug). Keys are
read from the process environment (the pipeline loads the repo ``.env`` into
``os.environ`` at startup). See ``.env.example`` for the full key list.

The module is dependency-light: ``httpx`` and ``boto3`` are imported LAZILY, only inside
the functions that actually make a network / AWS call, so importing the router costs
nothing and never fails for want of an SDK.
"""

from __future__ import annotations

import os
import re
import time
from dataclasses import dataclass, field

# --------------------------------------------------------------------------- #
# Endpoints (native lanes). Bases are overridable via env where a provider has
# regional / gateway variants.
# --------------------------------------------------------------------------- #
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
XAI_URL = "https://api.x.ai/v1/chat/completions"                     # Grok via xAI DIRECT
DEEPSEEK_URL = "https://api.deepseek.com/v1/chat/completions"        # DeepSeek 1st-party
GEMINI_MODELS_BASE = "https://generativelanguage.googleapis.com/v1alpha/models"
OPENAI_DEFAULT_BASE = "https://api.openai.com/v1"                    # override: OPENAI_BASE_URL
MOONSHOT_DEFAULT_BASE = "https://api.moonshot.ai/v1"                 # override: MOONSHOT_BASE_URL (.cn for China)
ALIBABA_DEFAULT_BASE = "https://aiarena.alibaba-inc.com/api/openai/v1/chat/completions"  # override: ALIBABA_BASE_URL
AZURE_DEFAULT_API_VERSION = "2024-10-21"                             # override: AZURE_OPENAI_API_VERSION

USER_AGENT = "tracer-iii-chemistry/1.0 (+https://github.com/tracer-iii)"


# --------------------------------------------------------------------------- #
# Route descriptor
# --------------------------------------------------------------------------- #
@dataclass(slots=True)
class ProviderRoute:
    """How ONE model slug is dispatched.

    ``family`` selects the request/response adapter:
      * ``"anthropic"`` -- Anthropic Messages API (``x-api-key`` header).
      * ``"gemini"``    -- Google ``generateContent`` (``?key=`` query auth).
      * ``"alibaba"``   -- Alibaba DashScope OpenAI-compatible STREAMING gateway.
      * ``"openai"``    -- any OpenAI-compatible ``/chat/completions`` (OpenAI, Azure,
                          xAI, DeepSeek, Moonshot, Ling, OpenRouter).
      * ``"bedrock"``   -- AWS Bedrock Converse API (boto3).
    """

    provider: str                       # human name: "openai", "azure", "bedrock", "openrouter", ...
    family: str                         # adapter: anthropic | gemini | alibaba | openai | bedrock
    key_env: str                        # PRIMARY api-key env var ("" for bedrock's ambient creds)
    required_env: tuple[str, ...]       # env vars that MUST be present (the hard gate)
    endpoint: str                       # full chat/completions URL (openai/anthropic families)
    model_id: str                       # provider-visible model id (prefix stripped as needed)
    auth: str = "bearer"                # bearer | api-key | x-api-key | query | aws
    extra_headers: dict[str, str] = field(default_factory=dict)
    region: str = ""                    # AWS region (bedrock only)


def _base(env: str, default: str) -> str:
    return (os.environ.get(env) or default).rstrip("/")


def resolve(model: str) -> ProviderRoute:
    """Map a model slug to its :class:`ProviderRoute` (see the module docstring table)."""
    m = (model or "").strip()
    ml = m.lower()

    # 1. AWS Bedrock -------------------------------------------------------- #
    if ml.startswith("bedrock/"):
        region = os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION") or ""
        return ProviderRoute(
            provider="bedrock", family="bedrock",
            key_env="AWS_REGION",
            required_env=() if region else ("AWS_REGION",),
            endpoint="", model_id=m[len("bedrock/"):], auth="aws", region=region,
        )

    # 2. Azure OpenAI / Microsoft Copilot ----------------------------------- #
    if ml.startswith("azure/") or ml.startswith("copilot/"):
        endpoint_base = _base("AZURE_OPENAI_ENDPOINT", "")
        api_version = os.environ.get("AZURE_OPENAI_API_VERSION") or AZURE_DEFAULT_API_VERSION
        slug = m.split("/", 1)[1] if "/" in m else m
        deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT") or slug
        url = (
            f"{endpoint_base}/openai/deployments/{deployment}/chat/completions?api-version={api_version}"
            if endpoint_base else ""
        )
        return ProviderRoute(
            provider="azure", family="openai", key_env="AZURE_OPENAI_API_KEY",
            required_env=("AZURE_OPENAI_API_KEY", "AZURE_OPENAI_ENDPOINT"),
            endpoint=url, model_id=deployment, auth="api-key",
        )

    # 3. Google Gemini (direct) --------------------------------------------- #
    if ml.startswith("google/") or ml.startswith("gemini"):
        model_id = m[len("google/"):] if ml.startswith("google/") else m
        return ProviderRoute(
            provider="gemini", family="gemini", key_env="GEMINI_API_KEY",
            required_env=("GEMINI_API_KEY",), endpoint=GEMINI_MODELS_BASE,
            model_id=model_id, auth="query",
        )

    # 4. Anthropic (direct) -- bare ``claude*`` or ``anthropic/...`` ----------- #
    if "claude" in ml or ml.startswith("anthropic"):
        model_id = m[len("anthropic/"):] if ml.startswith("anthropic/") else m
        return ProviderRoute(
            provider="anthropic", family="anthropic", key_env="ANTHROPIC_API_KEY",
            required_env=("ANTHROPIC_API_KEY",), endpoint=ANTHROPIC_URL,
            model_id=model_id, auth="x-api-key",
        )

    # 5. Alibaba DashScope / Qwen (direct, streaming + thinking) ------------ #
    if ml.startswith("alibaba/") or ml.startswith("dashscope/"):
        model_id = m.split("/", 1)[1] if "/" in m else m
        return ProviderRoute(
            provider="alibaba", family="alibaba", key_env="ALIBABA_API_KEY",
            required_env=("ALIBABA_API_KEY",),
            endpoint=_alibaba_endpoint(), model_id=model_id, auth="bearer",
        )

    # 6. xAI Grok (direct) -------------------------------------------------- #
    if ml.startswith("xai/") or ml.startswith("grok"):
        model_id = m[len("xai/"):] if ml.startswith("xai/") else m
        return ProviderRoute(
            provider="xai", family="openai", key_env="GROK_API_KEY",
            required_env=("GROK_API_KEY",), endpoint=XAI_URL, model_id=model_id, auth="bearer",
        )

    # 7. DeepSeek 1st-party (direct) ---------------------------------------- #
    if ml.startswith("deepseek1p/"):
        return ProviderRoute(
            provider="deepseek", family="openai", key_env="DEEPSEEK_API_KEY",
            required_env=("DEEPSEEK_API_KEY",), endpoint=DEEPSEEK_URL,
            model_id=m[len("deepseek1p/"):], auth="bearer",
        )

    # 8. OpenAI 1st-party (direct) ------------------------------------------ #
    if ml.startswith("openai1p/"):
        return ProviderRoute(
            provider="openai", family="openai", key_env="OPENAI_API_KEY",
            required_env=("OPENAI_API_KEY",),
            endpoint=_base("OPENAI_BASE_URL", OPENAI_DEFAULT_BASE) + "/chat/completions",
            model_id=m[len("openai1p/"):], auth="bearer",
        )

    # 9. Moonshot / Kimi (direct) ------------------------------------------- #
    if ml.startswith("moonshot/") or ml.startswith("kimi"):
        model_id = m[len("moonshot/"):] if ml.startswith("moonshot/") else m
        return ProviderRoute(
            provider="moonshot", family="openai", key_env="MOONSHOT_API_KEY",
            required_env=("MOONSHOT_API_KEY",),
            endpoint=_base("MOONSHOT_BASE_URL", MOONSHOT_DEFAULT_BASE) + "/chat/completions",
            model_id=model_id, auth="bearer",
        )

    # 10. Ling (Ant inclusionAI) 1st-party -- needs a base URL --------------- #
    if ml.startswith("ling1p/"):
        base = _base("LING_BASE_URL", "")
        return ProviderRoute(
            provider="ling", family="openai", key_env="LING_API_KEY",
            required_env=("LING_API_KEY", "LING_BASE_URL"),
            endpoint=(base + "/chat/completions") if base else "",
            model_id=m[len("ling1p/"):], auth="bearer",
        )

    # 11. OpenRouter -- any other ``<vendor>/<slug>`` (the universal catch-all) #
    #     Also the fallback for a bare name with no native prefix.
    return ProviderRoute(
        provider="openrouter", family="openai", key_env="OPENROUTER_API_KEY",
        required_env=("OPENROUTER_API_KEY",), endpoint=OPENROUTER_URL,
        model_id=m, auth="bearer",
        extra_headers={"HTTP-Referer": "https://tracer-iii.local", "X-Title": "Tracer III"},
    )


def _alibaba_endpoint() -> str:
    """The DashScope /chat/completions URL from ``$ALIBABA_BASE_URL`` (or the default gateway),
    tolerating a base that already includes the ``/chat/completions`` suffix."""
    b = _base("ALIBABA_BASE_URL", ALIBABA_DEFAULT_BASE)
    return b if b.endswith("/chat/completions") else b + "/chat/completions"


# --------------------------------------------------------------------------- #
# Env-var helpers (the key GATE -- must mirror the dispatch above exactly)
# --------------------------------------------------------------------------- #
def provider_env_var(model: str) -> str:
    """The PRIMARY api-key env var for *model*'s provider (for logs + the single-key gate)."""
    return resolve(model).key_env


def required_env_vars(model: str) -> list[str]:
    """Every env var that MUST be present for *model* to run (the hard preflight gate).

    Most providers need just their one key; Azure additionally needs its endpoint; Bedrock
    needs a region (unless ``AWS_REGION`` is already exported) while its credentials may come
    from the ambient AWS chain (env, ``~/.aws``, or an instance/SSO profile)."""
    return list(resolve(model).required_env)


# --------------------------------------------------------------------------- #
# OpenAI-compatible request builder (OpenAI / Azure / xAI / DeepSeek / Moonshot /
# Ling / OpenRouter). Callers own the transport (urllib or httpx) + response parse.
# --------------------------------------------------------------------------- #
_OPENAI_REASONING_RE = re.compile(r"^(o[1-9]|gpt-5)", re.IGNORECASE)


def openai_request(
    route: ProviderRoute,
    messages: list[dict],
    *,
    api_key: str,
    max_tokens: int,
    temperature: float,
    seed: int | None = None,
) -> tuple[str, dict, dict]:
    """Build ``(url, headers, body)`` for an OpenAI-compatible ``/chat/completions`` call.

    *messages* are already OpenAI-style (a leading ``{"role":"system",...}`` is fine, and
    multipart image ``content`` arrays pass through untouched). Auth style, the Azure
    ``api-key`` header + api-version URL, the OpenRouter attribution headers, and the
    provider-visible model id all come from *route*. ``api_key`` is supplied by the caller
    (so a generation key-pool override flows straight through)."""
    if not route.endpoint:
        raise RuntimeError(
            f"LLM call failed (HTTP 400): provider {route.provider!r} has no endpoint -- "
            f"set its base-URL env var (e.g. AZURE_OPENAI_ENDPOINT / LING_BASE_URL)."
        )
    body: dict = {
        "model": route.model_id,
        "messages": messages,
        "max_tokens": int(max_tokens),
        "temperature": float(temperature),
    }
    # OpenAI 1st-party reasoning models (o-series / gpt-5*) reject `temperature` != default and
    # require `max_completion_tokens` instead of `max_tokens`. Only DIRECT OpenAI needs this;
    # OpenRouter normalizes these itself, so the accommodation is scoped to provider == "openai".
    if route.provider == "openai" and _OPENAI_REASONING_RE.match(route.model_id or ""):
        body.pop("temperature", None)
        body["max_completion_tokens"] = body.pop("max_tokens")
    if seed is not None:
        body["seed"] = seed
    headers = {"Content-Type": "application/json", "User-Agent": USER_AGENT}
    if route.auth == "api-key":          # Azure OpenAI / Copilot
        headers["api-key"] = api_key or ""
    else:                                # bearer (everyone else)
        headers["Authorization"] = f"Bearer {api_key or ''}"
    headers.update(route.extra_headers or {})
    return route.endpoint, headers, body


def parse_openai_response(data: dict) -> tuple[str, int, int, str]:
    """Extract ``(text, input_tokens, output_tokens, finish_reason)`` from an OpenAI-compatible
    JSON response, tolerating missing fields."""
    choices = data.get("choices") or []
    text = ""
    finish = "unknown"
    if choices:
        text = (choices[0].get("message", {}) or {}).get("content", "") or ""
        finish = choices[0].get("finish_reason", "unknown") or "unknown"
    usage = data.get("usage") or {}
    return (
        text,
        int(usage.get("prompt_tokens", 0) or 0),
        int(usage.get("completion_tokens", 0) or 0),
        finish,
    )


# --------------------------------------------------------------------------- #
# AWS Bedrock (Converse API -- uniform across Anthropic / Llama / Mistral / ... on
# Bedrock). Self-contained: builds the client, converts messages, parses output.
# --------------------------------------------------------------------------- #
def _bedrock_content(raw) -> list[dict]:
    """Convert one message's ``content`` (str OR Anthropic multipart) to Bedrock Converse blocks."""
    import base64 as _b64
    if isinstance(raw, str):
        return [{"text": raw}]
    blocks: list[dict] = []
    for block in raw or []:
        if not isinstance(block, dict):
            continue
        if block.get("type") == "text":
            blocks.append({"text": block.get("text", "")})
        elif block.get("type") == "image":
            src = block.get("source", {}) or {}
            media = str(src.get("media_type", "image/png"))
            fmt = media.split("/", 1)[1] if "/" in media else "png"
            try:
                data_bytes = _b64.b64decode(src.get("data", ""))
            except Exception:  # noqa: BLE001 - skip an undecodable image rather than crash
                continue
            blocks.append({"image": {"format": fmt, "source": {"bytes": data_bytes}}})
    return blocks or [{"text": ""}]


def bedrock_complete(
    route: ProviderRoute,
    *,
    messages: list[dict],
    system_prompt: str = "",
    max_tokens: int = 4096,
    temperature: float = 0.0,
) -> dict:
    """Call AWS Bedrock via the Converse API and return the same dict shape as the HTTP
    families: ``{text, input_tokens, output_tokens, wall_ms, finish_reason}``.

    Credentials come from the ambient boto3 chain (``AWS_ACCESS_KEY_ID`` /
    ``AWS_SECRET_ACCESS_KEY`` [+ ``AWS_SESSION_TOKEN``], or ``~/.aws``, or an instance /
    SSO profile; a Bedrock bearer token via ``AWS_BEARER_TOKEN_BEDROCK`` also works).
    Errors are raised as ``RuntimeError("LLM call failed (HTTP <status>): <Code>: <msg>")``
    so the key-abort detector trips on 401/403/429 / AccessDenied / Throttling."""
    region = route.region or os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION")
    if not region:
        raise RuntimeError(
            "LLM call failed (HTTP 400): AWS_REGION is not set (required for a 'bedrock/' model)."
        )
    try:
        import boto3  # lazy: only when a bedrock/ model is actually used
        from botocore.exceptions import BotoCoreError, ClientError
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(f"LLM call failed: boto3 is required for 'bedrock/' models ({exc}).") from exc

    conv: list[dict] = []
    for msg in messages:
        role = "assistant" if msg.get("role") == "assistant" else "user"
        conv.append({"role": role, "content": _bedrock_content(msg.get("content"))})

    kwargs: dict = {
        "modelId": route.model_id,
        "messages": conv,
        "inferenceConfig": {"maxTokens": int(max_tokens), "temperature": float(temperature)},
    }
    if system_prompt:
        kwargs["system"] = [{"text": system_prompt}]

    client = boto3.client("bedrock-runtime", region_name=region)
    t0 = time.time()
    try:
        resp = client.converse(**kwargs)
    except ClientError as exc:
        err = exc.response.get("Error", {}) or {}
        code = err.get("Code", "ClientError")
        msg = err.get("Message", str(exc))
        status = (exc.response.get("ResponseMetadata", {}) or {}).get("HTTPStatusCode", 500)
        raise RuntimeError(f"LLM call failed (HTTP {status}): {code}: {msg}") from exc
    except BotoCoreError as exc:
        raise RuntimeError(f"LLM call failed: {type(exc).__name__}: {exc}") from exc

    out_msg = (resp.get("output") or {}).get("message") or {}
    text = "".join(
        b.get("text", "") for b in (out_msg.get("content") or []) if isinstance(b, dict) and "text" in b
    )
    usage = resp.get("usage") or {}
    return {
        "text": text,
        "input_tokens": int(usage.get("inputTokens", 0) or 0),
        "output_tokens": int(usage.get("outputTokens", 0) or 0),
        "wall_ms": round((time.time() - t0) * 1000, 1),
        "finish_reason": resp.get("stopReason", "stop") or "stop",
    }


# --------------------------------------------------------------------------- #
# Connectivity preflight (one minimal call per family; raises on failure).
# --------------------------------------------------------------------------- #
def preflight(model: str, *, api_key: str | None = None) -> None:
    """Send a minimal request to verify *model*'s key + routing. Raises ``RuntimeError`` on any
    failure (bad key, unroutable slug, missing endpoint/region). Returns ``None`` on success."""
    route = resolve(model)

    if route.family == "bedrock":
        bedrock_complete(route, messages=[{"role": "user", "content": "ping"}], max_tokens=8)
        return

    key = api_key if api_key is not None else os.environ.get(route.key_env, "")

    import httpx  # lazy

    def _post(url: str, headers: dict, body: dict) -> None:
        last = None
        for attempt in range(3):
            try:
                r = httpx.post(url, headers=headers, json=body, timeout=httpx.Timeout(180.0, connect=30.0))
            except Exception as exc:  # noqa: BLE001 - transport error
                raise RuntimeError(f"API preflight failed: {exc}") from exc
            if r.status_code == 429 and attempt < 2:
                time.sleep(2 ** (attempt + 1))
                last = r
                continue
            if r.status_code >= 400:
                raise RuntimeError(f"API preflight failed (HTTP {r.status_code}): {r.text[:400]}")
            return
        if last is not None:
            raise RuntimeError(f"API preflight failed (HTTP {last.status_code}): {last.text[:400]}")

    if route.family == "anthropic":
        _post(
            route.endpoint,
            {"x-api-key": key, "anthropic-version": "2023-06-01",
             "content-type": "application/json", "User-Agent": USER_AGENT},
            {"model": route.model_id, "max_tokens": 8,
             "messages": [{"role": "user", "content": "ping"}]},
        )
    elif route.family == "gemini":
        url = f"{route.endpoint}/{route.model_id}:generateContent?key={key}"
        _post(
            url,
            {"Content-Type": "application/json", "User-Agent": USER_AGENT},
            {"contents": [{"role": "user", "parts": [{"text": "ping"}]}],
             "generationConfig": {"maxOutputTokens": 8}},
        )
    elif route.family == "alibaba":
        _post(
            route.endpoint,
            {"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": USER_AGENT},
            {"model": route.model_id, "max_tokens": 8,
             "messages": [{"role": "user", "content": "ping"}]},
        )
    else:  # openai-compatible
        url, headers, body = openai_request(
            route, [{"role": "user", "content": "ping"}],
            api_key=key, max_tokens=8, temperature=0.0,
        )
        _post(url, headers, body)
