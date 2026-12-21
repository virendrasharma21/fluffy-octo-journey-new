"""Latent scenario state sampling."""

from __future__ import annotations

import datetime
import random
import time

from .types import GenerationRequest, WorldState

__all__ = ["DKGWorldSampler", "SimpleDistributionDesigner"]

_REGIMES = ("normal", "bull", "bear", "crisis", "recovery", "low_vol", "high_vol",
            "stagflation", "bubble","tightening", "easing", "range_bound", "deleveraging")
_JURISDICTIONS = ("US", "UK", "EU", "Japan", "Switzerland", "Global","China", "India",
                "Australia", "Canada", "Singapore", "Hong_Kong", "Brazil", "South_Korea", "UAE", "South_Africa")
_ENTITY_TYPES = ("corporation", "bank", "insurance_co", "fund", "sovereign", "sme","hedge_fund",
                "pension_fund", "family_office", "reit","fintech", "broker_dealer","central_bank", "endowment",
                 "private_equity")
_ACCOUNTING_BASES = ("GAAP", "IFRS","US_GAAP", "HGB", "CAS", "Ind_AS", "AASB")
_CURRENCIES = ("USD", "EUR", "GBP", "JPY", "CHF","AUD", "CAD", "SGD",
               "HKD", "CNY", "INR", "BRL", "KRW", "SEK", "NOK", "ZAR", "MXN")
_TIME_HORIZONS = ("intraday", "daily", "weekly", "monthly", "quarterly", "semiannual", "ytd", "annual", "multi_year",
                  "rolling_3m","rolling_6m","rolling_12m","rolling_24m")
_NOTATION_CONVENTIONS = ("decimal", "percentage", "basis_points", "mixed")
_VISIBILITY_REGIMES = ("transparent", "mixed", "opaque","redacted", "partial_disclosure", "delayed")
_CHAIN_DISCLOSURES = ("explicit", "implicit")


class DKGWorldSampler:
    """Sample latent world state from the DKG for scenario generation."""

    def sample(self, graph: object, seed: int | None = None) -> WorldState:
        rng = random.Random(seed or int(time.time() * 1000) % (2**31))
        # Randomize scenario date: past 1–5 years, not always "today"
        days_back = rng.randint(30, 5 * 365)
        scenario_date = datetime.date.today() - datetime.timedelta(days=days_back)
        # Avoid weekends (financial scenarios should be business days)
        while scenario_date.weekday() >= 5:
            scenario_date -= datetime.timedelta(days=1)
        return WorldState(
            seed=seed or rng.randint(0, 2**31),
            regime=rng.choice(_REGIMES),
            jurisdiction=rng.choice(_JURISDICTIONS),
            entity_type=rng.choice(_ENTITY_TYPES),
            accounting_basis=rng.choice(_ACCOUNTING_BASES),
            currency=(ccy := rng.choice(_CURRENCIES)),
            fx_source_currency=rng.choice([c for c in _CURRENCIES if c != ccy]),
            time_horizon=rng.choice(_TIME_HORIZONS),
            notation_convention=rng.choice(_NOTATION_CONVENTIONS),
            visibility_regime=rng.choice(_VISIBILITY_REGIMES),
            stressor_budget=round(rng.uniform(0.0, 1.0), 2),
            timestamp=scenario_date.strftime("%Y%m%dT000000"),
            chain_disclosure=rng.choice(_CHAIN_DISCLOSURES),
        )


class SimpleDistributionDesigner:
    """Always returns a generic generation request.

    Extend for quota-based curriculum.
    """

    def __init__(self) -> None:
        self._seen_domains: dict[str, int] = {}

    def next_request(self, world: WorldState, split: str = "train") -> GenerationRequest:
        return GenerationRequest(
            target_difficulty=(2.0, 5.0),
            target_capabilities=(),
            target_topology="chain",
            target_doc_types=None,
            split=split,
        )

    def record(self, case: object) -> None:
        domain = getattr(case, "domain", None)
        if domain is not None:
            self._seen_domains[domain] = self._seen_domains.get(domain, 0) + 1
