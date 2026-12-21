"""Configuration: model ROLES -> OpenRouter slugs, reasoning, thresholds, paths.

Resolution order for a role's slug (highest priority first):
    1. Environment override: ``ALIBABA_<ROLE>_MODEL``
       (e.g. ``ALIBABA_QWEN_MODEL``, ``ALIBABA_AUTHORING_MODEL``).
    2. ``models_config.toml`` ``[roles.<role>]`` ``slug``.
    3. A hard-coded best-guess default.

The OpenRouter API key always comes from ``OPENROUTER_API_KEY``.
"""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# python-dotenv: load a .env if present (no-op if missing).
try:
    from dotenv import load_dotenv

    load_dotenv(override=False)
except Exception:  # pragma: no cover - dotenv always present in target env
    pass


REPO_ROOT = Path(__file__).resolve().parents[1]
PACKAGE_DIR = Path(__file__).resolve().parent
DEFAULT_CONFIG_PATH = PACKAGE_DIR / "models_config.toml"

ROLE_ENV = {
    "authoring": "ALIBABA_AUTHORING_MODEL",
    "qwen": "ALIBABA_QWEN_MODEL",
    "gemini": "ALIBABA_GEMINI_MODEL",
    "chatgpt": "ALIBABA_CHATGPT_MODEL",
}

# Default slugs (verified against the OpenRouter /models catalog; see
# models_config.toml for VERIFY/EDIT notes). These map the guideline names
# "Qwen 3.7 Max Thinking" / "gemini-3.1-pro" / "ChatGPT 5.5 High Thinking" to
# the corresponding available OpenRouter slugs.
DEFAULT_SLUGS = {
    "authoring": "google/gemini-3.1-pro-preview",
    "qwen": "qwen/qwen3.7-max",
    "gemini": "google/gemini-3.1-pro-preview",
    "chatgpt": "openai/gpt-5.5",
}

DEFAULT_REASONING = {
    "authoring": {"reasoning_effort": "medium", "thinking": False},
    "qwen": {"reasoning_effort": "high", "thinking": True},
    "gemini": {"reasoning_effort": "high", "thinking": True},
    "chatgpt": {"reasoning_effort": "high", "thinking": True},
}


@dataclass(slots=True)
class RoleConfig:
    """Per-role model settings."""

    role: str
    slug: str
    reasoning_effort: str = "high"
    thinking: bool = False
    temperature: float = 0.7
    max_tokens: int = 64000


@dataclass(slots=True)
class Thresholds:
    """Grading + stumping thresholds (from one_percent_error_rule.md)."""

    tol_pct: float = 1.0
    int_eps: float = 1e-6
    # When True (default), an integer-kind GT is graded STRICTLY (nearest integer must equal the
    # GT integer; off-by-one fails even within tol_pct). When False, integer GTs are graded by the
    # SAME tol_pct percentage rule as decimals (no exact-integer requirement).
    integer_grading: bool = True
    trials: int = 5
    qwen_stump_min: int = 3
    frontier_pass_min: int = 3
    qwen_max_acc_pct: float = 60.0
    frontier_min_acc_pct: float = 59.0
    # Early-stop for the SUBJECT trials: after the first ``early_stop_after`` trials, if the subject
    # was stumped in <= ``early_stop_max_stumps`` of them, ABANDON the case and do NOT launch the
    # remaining trials (they are never run, so their API cost is saved). Only meaningful because the
    # trials are otherwise launched all-at-once and an in-flight LLM call cannot be cancelled -- so
    # the skipped trials must simply not be started. Disabled (all trials run) when not enabled or
    # ``early_stop_after`` is <= 0 or >= trials. Applies to the subject role ONLY, never the judges.
    early_stop_enabled: bool = False
    early_stop_after: int = 2
    early_stop_max_stumps: int = 0


@dataclass(slots=True)
class AppConfig:
    """Top-level application configuration."""

    base_url: str = "https://openrouter.ai/api/v1"
    http_referer: str = ""
    app_title: str = "alibaba_physics"
    roles: dict[str, RoleConfig] = field(default_factory=dict)
    thresholds: Thresholds = field(default_factory=Thresholds)
    default_case_dir: str = ""
    out_dir: str = "alibaba_physics/out"

    @property
    def api_key(self) -> str:
        return os.environ.get("OPENROUTER_API_KEY", "")

    def has_api_key(self) -> bool:
        return bool(self.api_key.strip())

    def role(self, name: str) -> RoleConfig:
        if name not in self.roles:
            raise KeyError(f"Unknown role '{name}'. Known: {sorted(self.roles)}")
        return self.roles[name]


def _coerce_path(value: str) -> str:
    """Resolve a possibly-relative path against the repo root."""
    if not value:
        return value
    p = Path(value)
    if not p.is_absolute():
        p = REPO_ROOT / value
    return str(p)


def load_config(
    config_path: str | Path | None = None,
    *,
    role_overrides: dict[str, str] | None = None,
) -> AppConfig:
    """Load configuration from ``models_config.toml`` + environment.

    Args:
        config_path: Path to a TOML file (defaults to the packaged
            ``models_config.toml``).
        role_overrides: Explicit ``role -> slug`` overrides (e.g. from a
            ``--authoring-model`` CLI flag); these win over env + TOML.
    """
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH
    data: dict[str, Any] = {}
    if path.exists():
        with path.open("rb") as fh:
            data = tomllib.load(fh)

    orouter = data.get("openrouter", {})
    thr_raw = data.get("thresholds", {})
    samp = data.get("sampling", {})
    paths = data.get("paths", {})
    roles_raw = data.get("roles", {})

    thresholds = Thresholds(
        tol_pct=float(thr_raw.get("tol_pct", 1.0)),
        int_eps=float(thr_raw.get("int_eps", 1e-6)),
        integer_grading=bool(thr_raw.get("integer_grading", True)),
        trials=int(thr_raw.get("trials", 5)),
        qwen_stump_min=int(thr_raw.get("qwen_stump_min", 3)),
        frontier_pass_min=int(thr_raw.get("frontier_pass_min", 3)),
        qwen_max_acc_pct=float(thr_raw.get("qwen_max_acc_pct", 60.0)),
        frontier_min_acc_pct=float(thr_raw.get("frontier_min_acc_pct", 59.0)),
        early_stop_enabled=bool(thr_raw.get("early_stop_enabled", False)),
        early_stop_after=int(thr_raw.get("early_stop_after", 2)),
        early_stop_max_stumps=int(thr_raw.get("early_stop_max_stumps", 0)),
    )

    overrides = role_overrides or {}
    roles: dict[str, RoleConfig] = {}
    for role in ("authoring", "qwen", "gemini", "chatgpt"):
        rcfg = roles_raw.get(role, {})
        # slug resolution: explicit override > env > toml > default
        slug = (
            overrides.get(role)
            or os.environ.get(ROLE_ENV[role], "").strip()
            or rcfg.get("slug")
            or DEFAULT_SLUGS[role]
        )
        defaults = DEFAULT_REASONING[role]
        if role == "authoring":
            temp = float(samp.get("authoring_temperature", 0.2))
            max_tok = int(samp.get("authoring_max_tokens", 64000))
        elif role == "qwen":
            temp = float(samp.get("qwen_temperature", 0.7))
            max_tok = int(samp.get("max_tokens", 64000))
        else:
            temp = float(samp.get("frontier_temperature", 0.7))
            max_tok = int(samp.get("max_tokens", 64000))
        roles[role] = RoleConfig(
            role=role,
            slug=slug,
            reasoning_effort=str(rcfg.get("reasoning_effort", defaults["reasoning_effort"])),
            thinking=bool(rcfg.get("thinking", defaults["thinking"])),
            temperature=temp,
            max_tokens=max_tok,
        )

    return AppConfig(
        base_url=str(orouter.get("base_url", "https://openrouter.ai/api/v1")),
        http_referer=str(orouter.get("http_referer", "")),
        app_title=str(orouter.get("app_title", "alibaba_physics")),
        roles=roles,
        thresholds=thresholds,
        default_case_dir=_coerce_path(str(paths.get("default_case_dir", ""))),
        out_dir=_coerce_path(str(paths.get("out_dir", "alibaba_physics/out"))),
    )


# --------------------------------------------------------------------------- #
# OpenRouter /models fuzzy resolver
# --------------------------------------------------------------------------- #


def resolve_models(
    cfg: AppConfig,
    *,
    timeout: float = 30.0,
) -> dict[str, dict[str, Any]]:
    """Fuzzy-resolve each role's configured slug against OpenRouter ``/models``.

    Returns ``role -> {configured, best_match, score, exists}``. Uses
    ``rapidfuzz`` to map friendly names to available slugs. Requires
    ``OPENROUTER_API_KEY``; on any network error returns an empty mapping with
    a recorded ``error``.
    """
    import httpx
    from rapidfuzz import fuzz, process

    result: dict[str, dict[str, Any]] = {}
    try:
        headers = {"Authorization": f"Bearer {cfg.api_key}"} if cfg.has_api_key() else {}
        with httpx.Client(timeout=timeout) as client:
            resp = client.get(f"{cfg.base_url}/models", headers=headers)
            payload = resp.json()
        available = [m.get("id", "") for m in payload.get("data", []) if m.get("id")]
    except Exception as exc:  # pragma: no cover - network
        return {"_error": {"error": str(exc)}}

    avail_set = set(available)
    for role, rcfg in cfg.roles.items():
        configured = rcfg.slug
        exists = configured in avail_set
        match = process.extractOne(configured, available, scorer=fuzz.WRatio)
        best, score = (match[0], match[1]) if match else (None, 0.0)
        result[role] = {
            "configured": configured,
            "exists": exists,
            "best_match": best,
            "score": round(float(score), 1),
        }
    return result
