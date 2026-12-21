"""FX rate lookup for multi-currency RLVR scenarios.

Fetches historical exchange rates from the Frankfurter API (free, no key).
Falls back to a static table of approximate rates for common pairs when
the API is unavailable.
"""

from __future__ import annotations

import logging
from datetime import date

import httpx

__all__ = ["fetch_fx_rate"]

log = logging.getLogger(__name__)

_FRANKFURTER_URL = "https://api.frankfurter.app"
_TIMEOUT = 10.0

# Approximate mid-rates for fallback (vs USD, as of mid-2024).
# Used ONLY when the API is unreachable.
_FALLBACK_VS_USD: dict[str, float] = {
    "USD": 1.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "JPY": 155.0,
    "CHF": 0.88,
    "AUD": 1.53,
    "CAD": 1.37,
    "SGD": 1.35,
    "HKD": 7.82,
    "CNY": 7.25,
    "INR": 83.5,
    "BRL": 5.05,
    "KRW": 1370.0,
    "SEK": 10.65,
    "NOK": 10.85,
    "ZAR": 18.2,
    "MXN": 17.1,
}


def fetch_fx_rate(
    source: str,
    target: str,
    on_date: date | str,
) -> float:
    """Return the exchange rate ``1 source = ? target`` on *on_date*.

    Tries the Frankfurter API first. Falls back to a static cross-rate
    table if the API call fails.

    Parameters
    ----------
    source : str
        ISO 4217 currency code of the source (e.g. ``"GBP"``).
    target : str
        ISO 4217 currency code of the target (e.g. ``"EUR"``).
    on_date : date | str
        The historical date (``YYYY-MM-DD`` string or ``date`` object).

    Returns
    -------
    float
        The exchange rate such that ``amount_target = amount_source * rate``.
    """
    if source == target:
        return 1.0

    date_str = on_date if isinstance(on_date, str) else on_date.isoformat()

    # --- Try Frankfurter API ---
    rate = _try_frankfurter(source, target, date_str)
    if rate is not None:
        return rate

    # --- Fallback: static cross-rate via USD ---
    return _fallback_cross_rate(source, target)


def _try_frankfurter(source: str, target: str, date_str: str) -> float | None:
    """Call Frankfurter API. Returns None on any failure."""
    url = f"{_FRANKFURTER_URL}/{date_str}"
    try:
        with httpx.Client(timeout=_TIMEOUT, follow_redirects=True) as client:
            resp = client.get(url, params={"from": source, "to": target})
        if resp.status_code != 200:
            log.warning("Frankfurter API returned %d for %s/%s on %s",
                        resp.status_code, source, target, date_str)
            return None
        data = resp.json()
        rates = data.get("rates", {})
        if target in rates:
            rate = float(rates[target])
            log.info("FX %s/%s on %s = %.6f (Frankfurter)", source, target, date_str, rate)
            return rate
        log.warning("Frankfurter response missing %s in rates: %s", target, rates)
        return None
    except Exception as exc:
        log.warning("Frankfurter API call failed: %s", exc)
        return None


def _fallback_cross_rate(source: str, target: str) -> float:
    """Compute an approximate cross-rate via USD from the static table."""
    src_usd = _FALLBACK_VS_USD.get(source)
    tgt_usd = _FALLBACK_VS_USD.get(target)
    if src_usd is None or tgt_usd is None:
        log.warning("No fallback rate for %s/%s — returning 1.0", source, target)
        return 1.0
    # 1 source = (1/src_usd) USD = (1/src_usd) * tgt_usd target
    rate = tgt_usd / src_usd
    log.info("FX %s/%s = %.6f (fallback cross-rate via USD)", source, target, rate)
    return rate