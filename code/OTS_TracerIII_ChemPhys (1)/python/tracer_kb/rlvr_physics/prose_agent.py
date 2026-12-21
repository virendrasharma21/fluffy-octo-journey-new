"""Multi-agent prose generation for RLVR factory cases.

Three agents operate in sequence:

  Agent 1 — AUTHOR
    Input : ground_truth JSON + rubric JSON + world metadata + authoring spec
    Output: prompt.md + ideal_response.md + hidden_constraints.md
    Model : claude-3-5-haiku-20241022 (fast; structured generation)

  Agent 2 — AUDITOR
    Input : all three outputs of Agent 1 + ground_truth + rubric
    Output: structured JSON audit report (PASS/FAIL per check + fix list)
    Model : claude-3-5-haiku-20241022

  Agent 3 — PATCHER (optional, only on AUDIT FAIL)
    Input : Agent 1 outputs + Agent 2 fix list
    Output: revised prompt.md (+ optionally ideal_response.md)
    Model : claude-3-5-haiku-20241022

All three communicate through the ProseBundle dataclass.  The caller
passes a frozen GroundTruth + Rubric + WorldState and receives a
finalized ProseBundle ready to write to the factory folder.
"""

from __future__ import annotations

import json
import os
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx

__all__ = ["ProseAgent", "ProseBundle", "AuditReport"]

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

_DEFAULT_MODEL = "claude-3-5-haiku-20241022"
_FAST_MODEL = "google/gemini-2.5-flash"       # cheaper for audit pass
_OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
_ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
_TIMEOUT = 120.0
_MAX_PATCH_ROUNDS = 2


# ---------------------------------------------------------------------------
# Output types
# ---------------------------------------------------------------------------

@dataclass
class AuditReport:
    passed: bool
    checks: list[dict[str, Any]] = field(default_factory=list)
    fix_list: list[str] = field(default_factory=list)
    raw_response: str = ""


@dataclass
class ProseBundle:
    prompt_md: str
    ideal_response_md: str
    hidden_constraints_md: str
    audit: AuditReport
    author_cost_usd: float = 0.0
    audit_cost_usd: float = 0.0
    patch_cost_usd: float = 0.0
    patch_rounds: int = 0


# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------

_SPEC_PATH = Path(__file__).resolve().parents[4] / "docs/spec/rlvr-prompt-author-system.md"


def _load_spec() -> str:
    try:
        return _SPEC_PATH.read_text(encoding="utf-8")
    except FileNotFoundError:
        return "(spec not found — follow RLVR authoring conventions)"


_AUTHOR_SYSTEM = """\
You are the AUTHOR agent in an RLVR test-case factory.

RLVR Authoring Spec (follow exactly):
{spec}

Your task: produce THREE markdown files given the frozen ground truth below.
Return ONLY valid JSON with keys "prompt_md", "ideal_response_md", "hidden_constraints_md".
Do not wrap in code fences; the outer structure is raw JSON.

Hard rules from the spec:
1. prompt.md: scenario line → Exhibits A..{n_exhibits} (ASCII tables, all inputs visible) →
   Conventions & Constraints (numbered, definitions only, NO solution values) →
   Reference Materials (optional, ≤6 bullets) → QUESTIONS Q1..Q{n_steps} with exhibit
   pointers and "Show your work." Chain deps explicitly ("Using your Q{{k}} result...").
2. ideal_response.md: for each Qk restate formula, show exact inputs from ground truth,
   show arithmetic, state exact numeric result.
3. hidden_constraints.md: 5–10 evaluator-only constraints (never_stated).
   Each must be checkable as yes/no or numeric. No verbatim overlap with Conventions.

CRITICAL: Do NOT embed any ground truth output values in prompt.md.
CRITICAL: Question order must match execution_order exactly.
"""

_AUDIT_SYSTEM = """\
You are the AUDITOR agent in an RLVR test-case factory.

Read the draft files and the ground truth / rubric, then run every check
from section 6 of the authoring spec:

1. Every formula rubric item — is its expected value elicitable from some Qk?
2. Every question — traceable to a specific exhibit row or convention?
3. Any hidden constraint text appearing verbatim in prompt.md?
4. Any exhibit inconsistencies (currency, period, conflicting values)?
5. Question order matches GT execution_order?
6. Any GT output values leaked into prompt.md or Conventions?

Return ONLY valid JSON:
{{
  "passed": true | false,
  "checks": [
    {{"id": "check_1", "description": "...", "result": "PASS" | "FAIL", "detail": "..."}}
  ],
  "fix_list": ["...", "..."]
}}
"""

_PATCH_SYSTEM = """\
You are the PATCHER agent in an RLVR test-case factory.

The AUDITOR found these issues with prompt.md:
{fix_list}

Return ONLY valid JSON with key "prompt_md" containing the corrected version.
Do NOT change ideal_response.md or hidden_constraints.md.
Preserve all exhibit numbers and convention numbering.
"""


# ---------------------------------------------------------------------------
# LLM client (OpenRouter by default; Anthropic native if key present)
# ---------------------------------------------------------------------------

class _LLMClient:
    def __init__(self) -> None:
        self._anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "")
        self._openrouter_key = os.environ.get("OPENROUTER_API_KEY", "")
        if not self._anthropic_key and not self._openrouter_key:
            _load_dotenv()
            self._anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "")
            self._openrouter_key = os.environ.get("OPENROUTER_API_KEY", "")
        self._http = httpx.Client(timeout=_TIMEOUT)

    def call(
        self,
        system: str,
        user: str,
        model: str = _DEFAULT_MODEL,
        max_tokens: int = 8192,
        temperature: float = 0.2,
    ) -> tuple[str, float]:
        """Returns (text, cost_usd)."""
        if self._anthropic_key and "claude" in model:
            return self._call_anthropic(system, user, model, max_tokens, temperature)
        return self._call_openrouter(system, user, model, max_tokens, temperature)

    def _call_anthropic(
        self, system: str, user: str, model: str, max_tokens: int, temperature: float
    ) -> tuple[str, float]:
        resp = self._http.post(
            _ANTHROPIC_URL,
            headers={
                "x-api-key": self._anthropic_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": model,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "system": system,
                "messages": [{"role": "user", "content": user}],
            },
        )
        data = resp.json()
        if "error" in data:
            raise ValueError(data["error"].get("message", str(data["error"])))
        text = data["content"][0]["text"]
        usage = data.get("usage", {})
        cost = _estimate_anthropic_cost(model, usage)
        return text, cost

    def _call_openrouter(
        self, system: str, user: str, model: str, max_tokens: int, temperature: float
    ) -> tuple[str, float]:
        resp = self._http.post(
            _OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {self._openrouter_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://tracer-iii.local",
                "X-Title": "Tracer III RLVR Factory",
            },
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "max_tokens": max_tokens,
                "temperature": temperature,
            },
        )
        data = resp.json()
        if "error" in data:
            raise ValueError(data["error"].get("message", str(data["error"])))
        choices = data.get("choices", [])
        text = choices[0]["message"]["content"] if choices else ""
        usage = data.get("usage", {})
        cost = _estimate_openrouter_cost(model, usage)
        return text, cost

    def close(self) -> None:
        self._http.close()


def _load_dotenv() -> None:
    for candidate in [".env", Path(__file__).resolve().parents[4] / ".env"]:
        try:
            for line in Path(candidate).read_text().splitlines():
                if "=" in line and not line.startswith("#"):
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip())
        except FileNotFoundError:
            pass


def _estimate_anthropic_cost(model: str, usage: dict) -> float:
    rates = {
        "claude-3-5-haiku-20241022": (0.80, 4.00),
        "claude-3-5-sonnet-20241022": (3.00, 15.00),
        "claude-opus-4-5": (15.00, 75.00),
    }
    in_r, out_r = rates.get(model, (3.00, 15.00))
    return (usage.get("input_tokens", 0) * in_r + usage.get("output_tokens", 0) * out_r) / 1_000_000


def _estimate_openrouter_cost(model: str, usage: dict) -> float:
    rates = {
        "google/gemini-2.5-flash": (0.075, 0.30),
        "deepseek/deepseek-v3.2": (0.26, 0.38),
        "qwen/qwen3-235b-a22b": (0.14, 0.14),
    }
    in_r, out_r = rates.get(model, (1.0, 3.0))
    return (usage.get("prompt_tokens", 0) * in_r + usage.get("completion_tokens", 0) * out_r) / 1_000_000


def _parse_json_response(raw: str) -> dict:
    """Strip markdown fences then parse JSON."""
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
    cleaned = re.sub(r"```\s*$", "", cleaned.strip(), flags=re.MULTILINE)
    return json.loads(cleaned.strip())


# ---------------------------------------------------------------------------
# Core agent
# ---------------------------------------------------------------------------

class ProseAgent:
    """Orchestrates Author → Auditor → (Patcher) for one factory case.

    Args:
        model: primary LLM model identifier (Anthropic or OpenRouter slug).
        audit_model: model for the auditor pass (default: same as primary).
        max_patch_rounds: how many patcher iterations before giving up.
        verbose: print step-by-step progress.
    """

    def __init__(
        self,
        model: str = _DEFAULT_MODEL,
        audit_model: str | None = None,
        max_patch_rounds: int = _MAX_PATCH_ROUNDS,
        verbose: bool = True,
    ) -> None:
        self.model = model
        self.audit_model = audit_model or model
        self.max_patch_rounds = max_patch_rounds
        self.verbose = verbose
        self._client = _LLMClient()
        self._spec = _load_spec()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def run(
        self,
        ground_truth: dict,
        rubric: dict,
        world: dict,
        case_id: str,
    ) -> ProseBundle:
        """Generate and audit prose for one case.

        Args:
            ground_truth: serialisable ground_truth.json dict.
            rubric: serialisable rubric.json dict.
            world: world metadata dict (entity, jurisdiction, regime, …).
            case_id: case identifier for logging.

        Returns:
            ProseBundle with all three documents and audit results.
        """
        n_steps = len(ground_truth.get("steps", []))
        n_exhibits = max(3, min(6, 2 + n_steps // 5))

        # ── Agent 1: AUTHOR ────────────────────────────────────────────
        self._log(f"[{case_id}] Author agent → {n_steps} steps / {n_exhibits} exhibits")
        author_user = self._build_author_user(ground_truth, rubric, world, n_steps, n_exhibits)
        author_system = _AUTHOR_SYSTEM.format(
            spec=self._spec, n_exhibits=chr(64 + n_exhibits), n_steps=n_steps
        )
        raw_author, author_cost = self._client.call(
            system=author_system,
            user=author_user,
            model=self.model,
            max_tokens=8192,
        )
        authored = _parse_json_response(raw_author)
        prompt_md = authored.get("prompt_md", "")
        ideal_md = authored.get("ideal_response_md", "")
        hidden_md = authored.get("hidden_constraints_md", "")
        self._log(f"[{case_id}] Author done. prompt={len(prompt_md)}c ideal={len(ideal_md)}c hidden={len(hidden_md)}c cost=${author_cost:.4f}")

        # ── Agent 2: AUDITOR ───────────────────────────────────────────
        self._log(f"[{case_id}] Auditor agent")
        audit_user = self._build_audit_user(ground_truth, rubric, prompt_md, ideal_md, hidden_md)
        raw_audit, audit_cost = self._client.call(
            system=_AUDIT_SYSTEM,
            user=audit_user,
            model=self.audit_model,
            max_tokens=2048,
        )
        audit_data = _parse_json_response(raw_audit)
        audit = AuditReport(
            passed=bool(audit_data.get("passed", False)),
            checks=audit_data.get("checks", []),
            fix_list=audit_data.get("fix_list", []),
            raw_response=raw_audit,
        )
        n_fail = sum(1 for c in audit.checks if c.get("result") == "FAIL")
        self._log(f"[{case_id}] Audit {'PASS' if audit.passed else 'FAIL'} ({n_fail} failures) cost=${audit_cost:.4f}")

        # ── Agent 3: PATCHER (loop) ────────────────────────────────────
        patch_cost = 0.0
        patch_rounds = 0
        while not audit.passed and patch_rounds < self.max_patch_rounds:
            patch_rounds += 1
            self._log(f"[{case_id}] Patcher round {patch_rounds}/{self.max_patch_rounds}")
            fix_text = "\n".join(f"- {f}" for f in audit.fix_list)
            patch_system = _PATCH_SYSTEM.format(fix_list=fix_text)
            patch_user = (
                f"## Current prompt.md\n\n{prompt_md}\n\n"
                f"## Ground truth (for reference)\n\n{json.dumps(ground_truth, indent=2)}"
            )
            raw_patch, pc = self._client.call(
                system=patch_system,
                user=patch_user,
                model=self.model,
                max_tokens=6144,
            )
            patch_cost += pc
            try:
                patched = _parse_json_response(raw_patch)
                prompt_md = patched.get("prompt_md", prompt_md)
            except json.JSONDecodeError:
                self._log(f"[{case_id}] Patcher returned non-JSON; keeping previous version")
                break

            # Re-audit
            audit_user = self._build_audit_user(ground_truth, rubric, prompt_md, ideal_md, hidden_md)
            raw_audit2, ac2 = self._client.call(
                system=_AUDIT_SYSTEM,
                user=audit_user,
                model=self.audit_model,
                max_tokens=2048,
            )
            audit_cost += ac2
            try:
                audit_data2 = _parse_json_response(raw_audit2)
                audit = AuditReport(
                    passed=bool(audit_data2.get("passed", False)),
                    checks=audit_data2.get("checks", []),
                    fix_list=audit_data2.get("fix_list", []),
                    raw_response=raw_audit2,
                )
                n_fail2 = sum(1 for c in audit.checks if c.get("result") == "FAIL")
                self._log(f"[{case_id}] Re-audit round {patch_rounds}: {'PASS' if audit.passed else 'FAIL'} ({n_fail2} failures) cost=${ac2:.4f}")
            except json.JSONDecodeError:
                break

        return ProseBundle(
            prompt_md=prompt_md,
            ideal_response_md=ideal_md,
            hidden_constraints_md=hidden_md,
            audit=audit,
            author_cost_usd=author_cost,
            audit_cost_usd=audit_cost,
            patch_cost_usd=patch_cost,
            patch_rounds=patch_rounds,
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "ProseAgent":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _log(self, msg: str) -> None:
        if self.verbose:
            ts = time.strftime("%H:%M:%S")
            print(f"  [{ts}] {msg}")

    @staticmethod
    def _build_author_user(
        gt: dict,
        rubric: dict,
        world: dict,
        n_steps: int,
        n_exhibits: int,
    ) -> str:
        return (
            f"## World metadata\n\n{json.dumps(world, indent=2)}\n\n"
            f"## Ground truth ({n_steps} steps)\n\n{json.dumps(gt, indent=2)}\n\n"
            f"## Rubric ({len(rubric.get('items', []))} items)\n\n{json.dumps(rubric, indent=2)}\n\n"
            f"Target: {n_exhibits} exhibits, {n_steps} questions.\n"
            "Return JSON with keys prompt_md, ideal_response_md, hidden_constraints_md."
        )

    @staticmethod
    def _build_audit_user(
        gt: dict,
        rubric: dict,
        prompt_md: str,
        ideal_md: str,
        hidden_md: str,
    ) -> str:
        return (
            f"## Draft prompt.md\n\n{prompt_md}\n\n"
            f"## Draft ideal_response.md\n\n{ideal_md}\n\n"
            f"## Draft hidden_constraints.md\n\n{hidden_md}\n\n"
            f"## Ground truth\n\n{json.dumps(gt, indent=2)}\n\n"
            f"## Rubric\n\n{json.dumps(rubric, indent=2)}\n\n"
            "Run every check and return JSON."
        )
