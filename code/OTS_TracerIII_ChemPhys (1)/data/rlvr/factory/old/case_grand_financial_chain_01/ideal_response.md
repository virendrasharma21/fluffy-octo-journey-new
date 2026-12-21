# Ideal Response — Case grand_financial_chain_01

Gold-standard step-by-step solution (same numeric chain as legacy seed `3373073ee382`, authored under `docs/spec/rlvr-prompt-author-system.md`).

---

**Step 1: Ebit**
Inputs: revenue = 6077934.0, operating_expenses = 8734081.0
Result: -2656147.0

**Step 2: Ebitda**
Inputs: ebit_val = 4009247.0, depreciation_amortization = 7858961.0
Result: 11868208.0

**Step 3: Operating Margin**
Inputs: ebit = -2656147.0, revenue = 6077934.0
Result: -0.4370147816675864

**Step 4: Ev Over Ebit**
Inputs: enterprise_value_val = 5721.11, ebit_val = 4009247.0
Result: 0.001426978682031813

**Step 5: Interest Coverage**
Inputs: ebit = -2656147.0, interest_expense = 5019779.0
Result: -0.5291362428505318

**Step 6: Interest Coverage Ratio**
Inputs: ebit = -2656147.0, interest_expense = 5019779.0
Result: -0.5291362428505318

**Step 7: Fcff**
Inputs: ebit = -2656147.0, tax_rate = 0.4513, depreciation_amortization = 7858961.0, capex = 7966510.0, delta_nwc = 912741.0
Result: -2477717.8588999994

**Step 8: Altman Z Score**
Inputs: working_capital = 6362925.0, total_assets = 3066121.0, retained_earnings = 2537965.0, ebit = -2656147.0, market_cap = 189.93, total_liabilities = 354822.0, revenue = 6077934.0
Result: 2.7729807938144324

**Step 9: Return On Capital Employed Roce**
Inputs: ebit = -2656147.0, capital_employed = 30254.0
Result: -87.79490315330204

**Step 10: Free Cash Flow To Firm Fcff**
Inputs: ebit = -2656147.0, tax_rate = 0.4513, depreciation_amortization = 7858961.0, capex = 7966510.0, delta_nwc = 912741.0
Result: -2477717.8588999994

**Step 11: Financial Leverage**
Inputs: pct_delta_eps = 0.4315, pct_delta_ebit = 0.0657
Result: 6.567732115677321

**Step 12: Equity Check Multiple Of Ebitda**
Inputs: equity = 6490263.0, ebitda_val = 11868208.0
Result: 0.5468612447641632

**Step 13: Enterprise Value In Lbo**
Inputs: entry_ebitda = 6077931.0, entry_multiple = 3.86
Result: 23460813.66

**Step 14: Cash Interest Coverage**
Inputs: ebitda = 11868208.0, capex = 7966510.0, cash_interest = 7602398.0
Result: 0.5132193815688155

**Step 15: Fixed Charge Coverage**
Inputs: ebitda = 11868208.0, capex = 7966510.0, cash_taxes = 8627038.0, interest = 1875423.0, scheduled_amortization = 5928590.0, lease_payments = 9263583.0
Result: -0.27686031471567524

**Step 16: Exit Enterprise Value**
Inputs: exit_ebitda = 7370880.0, exit_multiple = 27.74
Result: 204468211.2

**Step 17: Ebitda Margin**
Inputs: ebitda_val = 11868208.0, revenue = 6077934.0
Result: 1.9526714176231594

**Step 18: Ev Over Ebitda**
Inputs: enterprise_value_val = 5721.11, ebitda_val = 11868208.0
Result: 0.00048205339845745873

**Step 19: Combined Leverage**
Inputs: degree_of_operating_leverage = 4.37, degree_of_financial_leverage = 4.66
Result: 20.3642

**Step 20: Equity Value At Exit**
Inputs: ev_exit = 204468211.2, net_debt_exit = 8777315.0
Result: 195690896.2

**Step 21: Sponsor Cash On Cash Return**
Inputs: cumulative_cash_to_sponsor = 1661440.0, sponsor_equity_invested = 752822.0
Result: 2.20694931869685

**Step 22: Ebit From Base Values**
Inputs: net_income = 4066347.0, interest = 1875423.0, taxes = 6557725.0
Result: 12499495.0


---

## Step-by-Step Ground Truth

### Step 1: Ebit

**Equation:** `eq:ebit`

**Inputs:** revenue = 6077934.0, operating_expenses = 8734081.0

**Result:** `-2656147.0`

**Formula:** EBIT = Revenue - Operating Expenses

---

### Step 2: Ebitda

**Equation:** `eq:ebitda`

**Inputs:** ebit_val = 4009247.0, depreciation_amortization = 7858961.0

**Result:** `11868208.0`

**Formula:** EBITDA = EBIT + D&A

---

### Step 3: Operating Margin

**Equation:** `eq:operating-margin`

**Inputs:** ebit = -2656147.0, revenue = 6077934.0

**Result:** `-0.4370147816675864`

**Formula:** Operating margin as a decimal

---

### Step 4: Ev Over Ebit

**Equation:** `eq:ev-over-ebit`

**Inputs:** enterprise_value_val = 5721.11, ebit_val = 4009247.0

**Result:** `0.001426978682031813`

**Formula:** EV / EBIT

---

### Step 5: Interest Coverage

**Equation:** `eq:interest-coverage`

**Inputs:** ebit = -2656147.0, interest_expense = 5019779.0

**Result:** `-0.5291362428505318`

**Formula:** Interest coverage ratio

---

### Step 6: Interest Coverage Ratio

**Equation:** `eq:interest-coverage-ratio`

**Inputs:** ebit = -2656147.0, interest_expense = 5019779.0

**Result:** `-0.5291362428505318`

**Formula:** Interest coverage ratio

---

### Step 7: Fcff

**Equation:** `eq:fcff`

**Inputs:** ebit = -2656147.0, tax_rate = 0.4513, depreciation_amortization = 7858961.0, capex = 7966510.0, delta_nwc = 912741.0

**Result:** `-2477717.8588999994`

**Formula:** Free cash flow to firm

---

### Step 8: Altman Z Score

**Equation:** `eq:altman-z-score`

**Inputs:** working_capital = 6362925.0, total_assets = 3066121.0, retained_earnings = 2537965.0, ebit = -2656147.0, market_cap = 189.93, total_liabilities = 354822.0, revenue = 6077934.0

**Result:** `2.7729807938144324`

**Formula:** Altman Z-score: >2.99 safe zone, 1.81-2.99 grey zone, <1.81 distress zone

---

### Step 9: Return On Capital Employed Roce

**Equation:** `eq:return-on-capital-employed-roce`

**Inputs:** ebit = -2656147.0, capital_employed = 30254.0

**Result:** `-87.79490315330204`

**Formula:** Computed ROCE = EBIT / Capital Employed

---

### Step 10: Free Cash Flow To Firm Fcff

**Equation:** `eq:free-cash-flow-to-firm-fcff`

**Inputs:** ebit = -2656147.0, tax_rate = 0.4513, depreciation_amortization = 7858961.0, capex = 7966510.0, delta_nwc = 912741.0

**Result:** `-2477717.8588999994`

**Formula:** Free cash flow to firm

---

### Step 11: Financial Leverage

**Equation:** `eq:financial-leverage`

**Inputs:** pct_delta_eps = 0.4315, pct_delta_ebit = 0.0657

**Result:** `6.567732115677321`

**Formula:** Degree of financial leverage

---

### Step 12: Equity Check Multiple Of Ebitda

**Equation:** `eq:equity-check-multiple-of-ebitda`

**Inputs:** equity = 6490263.0, ebitda_val = 11868208.0

**Result:** `0.5468612447641632`

**Formula:** Equity / EBITDA

---

### Step 13: Enterprise Value In Lbo

**Equation:** `eq:enterprise-value-in-lbo`

**Inputs:** entry_ebitda = 6077931.0, entry_multiple = 3.86

**Result:** `23460813.66`

**Formula:** EV = Entry EBITDA * Entry Multiple

---

### Step 14: Cash Interest Coverage

**Equation:** `eq:cash-interest-coverage`

**Inputs:** ebitda = 11868208.0, capex = 7966510.0, cash_interest = 7602398.0

**Result:** `0.5132193815688155`

**Formula:** Cash interest coverage: (EBITDA - Capex) / Cash Interest

---

### Step 15: Fixed Charge Coverage

**Equation:** `eq:fixed-charge-coverage`

**Inputs:** ebitda = 11868208.0, capex = 7966510.0, cash_taxes = 8627038.0, interest = 1875423.0, scheduled_amortization = 5928590.0, lease_payments = 9263583.0

**Result:** `-0.27686031471567524`

**Formula:** Fixed-charge coverage ratio

---

### Step 16: Exit Enterprise Value

**Equation:** `eq:exit-enterprise-value`

**Inputs:** exit_ebitda = 7370880.0, exit_multiple = 27.74

**Result:** `204468211.2`

**Formula:** Exit EV = Exit EBITDA * Exit Multiple

---

### Step 17: Ebitda Margin

**Equation:** `eq:ebitda-margin`

**Inputs:** ebitda_val = 11868208.0, revenue = 6077934.0

**Result:** `1.9526714176231594`

**Formula:** EBITDA Margin = EBITDA / Revenue

---

### Step 18: Ev Over Ebitda

**Equation:** `eq:ev-over-ebitda`

**Inputs:** enterprise_value_val = 5721.11, ebitda_val = 11868208.0

**Result:** `0.00048205339845745873`

**Formula:** Enterprise Value / EBITDA

---

### Step 19: Combined Leverage

**Equation:** `eq:combined-leverage`

**Inputs:** degree_of_operating_leverage = 4.37, degree_of_financial_leverage = 4.66

**Result:** `20.3642`

**Formula:** Combined leverage: DCL = DOL x DFL

---

### Step 20: Equity Value At Exit

**Equation:** `eq:equity-value-at-exit`

**Inputs:** ev_exit = 204468211.2, net_debt_exit = 8777315.0

**Result:** `195690896.2`

**Formula:** Equity_exit = EV_exit - Net Debt_exit

---

### Step 21: Sponsor Cash On Cash Return

**Equation:** `eq:sponsor-cash-on-cash-return`

**Inputs:** cumulative_cash_to_sponsor = 1661440.0, sponsor_equity_invested = 752822.0

**Result:** `2.20694931869685`

**Formula:** Computed Cash-on-Cash = Cumulative Cash to Sponsor / Sponsor Equity Invested

---

### Step 22: Ebit From Base Values

**Equation:** `eq:ebit-from-base-values`

**Inputs:** net_income = 4066347.0, interest = 1875423.0, taxes = 6557725.0

**Result:** `12499495.0`

**Formula:** EBIT = Revenue - Operating Expenses

---

