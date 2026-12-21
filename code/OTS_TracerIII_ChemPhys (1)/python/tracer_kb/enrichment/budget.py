"""Budget enforcer for the DKG enrichment loop.

Reads config/enrichment_budget.toml and tracks spend across three scopes:
  - per_pass:   halts the current pass when exceeded
  - per_session: halts the current session when exceeded
  - absolute:   halts everything; must be manually reset in the TOML

Per-session and per-pass state is in-memory only.
Absolute state is persisted to data/graph/enrichment_budget_ledger.json so
it survives across sessions.

Cost estimation uses the rates table in [cost_tracking] of the TOML.
Usage:

    budget = BudgetEnforcer.from_toml(REPO_ROOT / "config" / "enrichment_budget.toml")
    # after every LLM call:
    budget.charge(input_tokens=512, output_tokens=128, model="anthropic/claude-opus-4-6")
    # start a new pass:
    budget.reset_pass()
"""

from __future__ import annotations

import json
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

if sys.version_info >= (3, 11):
    import tomllib
else:
    try:
        import tomllib  # type: ignore[no-redef]
    except ImportError:
        import tomli as tomllib  # type: ignore[no-redef]


_REPO_ROOT = Path(__file__).resolve().parents[4]
_LEDGER_PATH = _REPO_ROOT / "data" / "graph" / "enrichment_budget_ledger.json"


class BudgetExceededError(Exception):
    """Raised when a budget cap is breached."""

    def __init__(self, scope: str, spent: float, cap: float) -> None:
        self.scope = scope
        self.spent = spent
        self.cap = cap
        super().__init__(
            f"Budget exceeded [{scope}]: spent ${spent:.4f} / cap ${cap:.4f}"
        )


@dataclass
class _CostRate:
    model_prefix: str
    input_per_1m_usd: float
    output_per_1m_usd: float

    def estimate(self, input_tokens: int, output_tokens: int) -> float:
        return (
            input_tokens * self.input_per_1m_usd / 1_000_000
            + output_tokens * self.output_per_1m_usd / 1_000_000
        )


class BudgetEnforcer:
    def __init__(
        self,
        per_pass_usd: float,
        per_session_usd: float,
        absolute_usd: float,
        rates: list[_CostRate],
        ledger_path: Path = _LEDGER_PATH,
    ) -> None:
        self.per_pass_usd = per_pass_usd
        self.per_session_usd = per_session_usd
        self.absolute_usd = absolute_usd
        self._rates = rates
        self._ledger_path = ledger_path

        self._pass_spent: float = 0.0
        self._session_spent: float = 0.0
        self._absolute_spent: float = self._load_ledger()

        self.total_calls: int = 0
        self.total_input_tokens: int = 0
        self.total_output_tokens: int = 0

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @classmethod
    def from_toml(cls, toml_path: Path, ledger_path: Path = _LEDGER_PATH) -> "BudgetEnforcer":
        with open(toml_path, "rb") as f:
            cfg = tomllib.load(f)

        budget = cfg.get("budget", {})
        rates_raw = cfg.get("cost_tracking", {}).get("rates", [])
        rates = [
            _CostRate(
                model_prefix=r["model_prefix"],
                input_per_1m_usd=float(r["input_per_1m_usd"]),
                output_per_1m_usd=float(r["output_per_1m_usd"]),
            )
            for r in rates_raw
        ]
        return cls(
            per_pass_usd=float(budget.get("per_pass_usd", 5.0)),
            per_session_usd=float(budget.get("per_session_usd", 20.0)),
            absolute_usd=float(budget.get("absolute_usd", 100.0)),
            rates=rates,
            ledger_path=ledger_path,
        )

    def estimate_cost(self, input_tokens: int, output_tokens: int, model: str) -> float:
        for rate in self._rates:
            if model.startswith(rate.model_prefix):
                return rate.estimate(input_tokens, output_tokens)
        # Unknown model: assume Opus pricing (conservative)
        return _CostRate("", 15.0, 75.0).estimate(input_tokens, output_tokens)

    def charge(self, input_tokens: int, output_tokens: int, model: str) -> float:
        """Charge a cost and check all three budget caps.

        Returns the USD amount charged.
        Raises BudgetExceededError if any cap is breached.
        """
        usd = self.estimate_cost(input_tokens, output_tokens, model)
        self._pass_spent += usd
        self._session_spent += usd
        self._absolute_spent += usd
        self.total_calls += 1
        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens

        # Check caps in order of narrowest → widest
        if self._pass_spent > self.per_pass_usd:
            raise BudgetExceededError("pass", self._pass_spent, self.per_pass_usd)
        if self._session_spent > self.per_session_usd:
            raise BudgetExceededError("session", self._session_spent, self.per_session_usd)
        if self._absolute_spent > self.absolute_usd:
            self._flush_ledger()
            raise BudgetExceededError("absolute", self._absolute_spent, self.absolute_usd)

        self._flush_ledger()
        return usd

    def reset_pass(self) -> None:
        """Call at the start of each pass to reset the per-pass counter."""
        self._pass_spent = 0.0

    @property
    def pass_spent(self) -> float:
        return self._pass_spent

    @property
    def session_spent(self) -> float:
        return self._session_spent

    @property
    def absolute_spent(self) -> float:
        return self._absolute_spent

    def stats(self) -> dict[str, Any]:
        return {
            "pass_spent_usd": round(self._pass_spent, 6),
            "session_spent_usd": round(self._session_spent, 6),
            "absolute_spent_usd": round(self._absolute_spent, 6),
            "total_calls": self.total_calls,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
        }

    # ------------------------------------------------------------------
    # Ledger persistence
    # ------------------------------------------------------------------

    def _load_ledger(self) -> float:
        if not self._ledger_path.exists():
            return 0.0
        try:
            with open(self._ledger_path) as f:
                data = json.load(f)
            return float(data.get("absolute_spent_usd", 0.0))
        except Exception:
            return 0.0

    def _flush_ledger(self) -> None:
        self._ledger_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self._ledger_path.with_suffix(".tmp")
        try:
            with open(tmp, "w") as f:
                json.dump(
                    {
                        "absolute_spent_usd": round(self._absolute_spent, 8),
                        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    },
                    f,
                    indent=2,
                )
            tmp.replace(self._ledger_path)
        except Exception:
            pass  # Never let ledger write crash the enrichment loop
