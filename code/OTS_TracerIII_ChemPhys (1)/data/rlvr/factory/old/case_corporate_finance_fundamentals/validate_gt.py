#!/usr/bin/env python3
"""Independent validation of all 10 ground truth values for case_corporate_finance_fundamentals.

No imports from the GT calculator. All values recomputed from raw inputs.
"""
from __future__ import annotations

import sys

PASS = 0
FAIL = 0


def check(step: int, name: str, computed: float, expected: float, tol: float) -> None:
    global PASS, FAIL
    diff = abs(computed - expected)
    ok = diff <= tol
    tag = "PASS" if ok else "FAIL"
    if not ok:
        FAIL += 1
    else:
        PASS += 1
    print(f"  [{tag}] step {step:>2}: {name:<30s}  computed={computed:<20.10f}  expected={expected:<20.10f}  diff={diff:.2e}  tol={tol}")


# ── Raw Inputs (copied from scenario, NOT from GT calculator) ────────────

revenue = 420_000_000
cogs = 273_000_000
ebit = 58_800_000
retained_earnings = 112_000_000

total_assets = 310_000_000
total_liabilities = 186_000_000
total_equity = 124_000_000
working_capital = 47_000_000
shares_outstanding = 18_500_000
ar_avg = 52_500_000

ocf = 51_200_000
capex = 19_800_000

market_cap = 259_000_000
share_price = 14.00
mkt_equity = 259_000_000
required_cash = 12_000_000

# ── Step-by-step recomputation ───────────────────────────────────────────

print("Validating 10 GT steps for case_corporate_finance_fundamentals\n")

# 1. Gross Profit
gross_profit = revenue - cogs
check(1, "gross_profit", gross_profit, 147_000_000, 100_000)

# 2. Cash Flow Margin
cfm = ocf / revenue
check(2, "cash_flow_margin", cfm, 0.1219047619, 0.001)

# 3. Free Cash Flow
fcf = ocf - capex
check(3, "free_cash_flow", fcf, 31_400_000, 100_000)

# 4. Cash Sweep
cs = max(fcf - required_cash, 0)
check(4, "cash_sweep", cs, 19_400_000, 100_000)

# 5. Book Value Per Share
bvps = total_equity / shares_outstanding
check(5, "book_value_per_share", bvps, 6.7027027027, 0.05)

# 6. Book-to-Market
btm = total_equity / market_cap
check(6, "book_to_market_ratio", btm, 0.4787644788, 0.005)

# 7. Price-to-Book
pb = share_price / bvps
check(7, "price_to_book", pb, 2.0887096774, 0.01)

# 8. Receivables Turnover
rt = revenue / ar_avg
check(8, "receivables_turnover", rt, 8.0, 0.05)

# 9. Days Sales Outstanding
dso = 365 * ar_avg / revenue
check(9, "days_sales_outstanding", dso, 45.625, 0.5)

# 10. Altman Z-Score
x1 = working_capital / total_assets
x2 = retained_earnings / total_assets
x3 = ebit / total_assets
x4 = mkt_equity / total_liabilities
x5 = revenue / total_assets
z = 1.2 * x1 + 1.4 * x2 + 3.3 * x3 + 0.6 * x4 + 1.0 * x5
check(10, "altman_z_score", z, 3.504, 0.02)

# Zone check
zone = "safe" if z > 2.99 else ("grey" if z >= 1.81 else "distress")
assert zone == "safe", f"Zone mismatch: {zone} != safe"
print(f"\n  Altman zone: {zone} (confirmed)")

# ── Summary ──────────────────────────────────────────────────────────────
print(f"\n{'='*60}")
print(f"  PASSED: {PASS}/{PASS+FAIL}    FAILED: {FAIL}/{PASS+FAIL}")
if FAIL > 0:
    sys.exit(1)
else:
    print("  All ground truth values validated.")
