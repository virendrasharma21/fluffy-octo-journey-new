# Factory Case: 3373073ee382

**Domain:** Accounting & financial statement analysis, Banking, consumer lending & project finance, Corporate finance & capital budgeting, Corporate finance, valuation & capital budgeting, Equity valuation & asset pricing, Private equity, venture capital & LBO

**Chain (22 steps):** Ebit → Ebitda → Operating Margin → Ev Over Ebit → Interest Coverage → Interest Coverage Ratio → Fcff → Altman Z Score → Return On Capital Employed Roce → Free Cash Flow To Firm Fcff → Financial Leverage → Equity Check Multiple Of Ebitda → Enterprise Value In Lbo → Cash Interest Coverage → Fixed Charge Coverage → Exit Enterprise Value → Ebitda Margin → Ev Over Ebitda → Combined Leverage → Equity Value At Exit → Sponsor Cash On Cash Return → Ebit From Base Values

| Metric | Value |
|--------|-------|
| Equation steps | 22 |
| Rubric items | 317 (formula: 98, extraction: 87, judge: 47, categorical: 85) |
| Hidden constraints | 76 |
| Exhibits | 6 |
| Adversarial traps | 46 |
| Difficulty | 0.0 |
| Regime | high_vol |
| Jurisdiction | US |
| Entity | bank |
| Currency | CHF |
| Factory verdict | PASS |

## Intent

Tests 24-step financial reasoning chain across Accounting & financial statement analysis, Banking, consumer lending & project finance, Corporate finance & capital budgeting, Corporate finance, valuation & capital budgeting, Equity valuation & asset pricing, Private equity, venture capital & LBO.

## Sanity Warnings

- return_on_capital_employed_roce: extreme ratio/margin value -87.7949 (>1000%)

## Equation Chain — 22 Steps

### Step 1: Ebit

`eq:ebit`

> Computes Earnings Before Interest and Taxes (EBIT) by subtracting total operating expenses from total revenue, yielding operating income as defined in Fabozzi's Encyclopedia of Financial Models (p. 536) where operating profit equals revenue minus cost of goods sold minus selling, general, and administrative expenses—the income from operations ignoring financing decisions and taxes. EBIT = Revenue - Operating Expenses. Operating expenses must exclude interest expense and income tax expense to correctly compute EBIT as operating income.

**Formula:** EBIT = Revenue - Operating Expenses

**Use case:** Applied in Accounting & financial statement analysis. Feeds into: ebit_from_base_values, altman_z_score, ebitda.

**Inputs:**

**`revenue`** = `6077934.0` — *var:total-revenue-2*

Definition: Total net sales or revenue for the period, representing the gross inflows from the firm's primary business activities. In the Altman Z-score, X5 = Revenue / Total Assets is the total asset turnover ratio, measuring the sales-generating ability of the firm's assets. Per the Encyclopedia of Financial Models (p. 558), total asset turnover indicates how many times during the year the value of total assets is generated in revenues.

How used: Total revenue (sales) for the period, representing the gross inflow of economic benefits from the sale of goods or services in the ordinary course of business. Per Fabozzi (Encyclopedia of Financial Models, p. 536), this is the top line of the income statement representing 'the amount of goods or services sold, in terms of price paid by customers.'

- IS NOT `Not gross profit (which is revenue minus COGS)`: Not gross profit (which is revenue minus COGS)
- IS NOT `Not net income (which is after all expenses)`: Not net income (which is after all expenses)
- IS NOT `Not EBIT (which is revenue minus operating expenses)`: Not EBIT (which is revenue minus operating expenses)
- IS NOT `Not gross profit (which deducts COGS from revenue)`: Not gross profit (which deducts COGS from revenue)
- IS NOT `Not operating income`: Not operating income
- IS NOT `Not cash receipts (revenue is accrual-based)`: Not cash receipts (revenue is accrual-based)
- IS NOT `Not net income (which is the bottom line after all expenses)`: Not net income (which is the bottom line after all expenses)
- IS NOT `Not COGS (which is the cost side, not the revenue side)`: Not COGS (which is the cost side, not the revenue side)
- IS NOT `Not operating income or EBIT`: Not operating income or EBIT
- IS NOT `Not gross profit (which is revenue minus cost of goods sold)`: Not gross profit (which is revenue minus cost of goods sold)
- IS NOT `Not operating income or EBIT (which deducts operating expenses)`: Not operating income or EBIT (which deducts operating expenses)
- IS NOT `Not net income (which is after all expenses and taxes)`: Not net income (which is after all expenses and taxes)
- IS NOT `Not cash receipts from customers (which is a cash flow measure)`: Not cash receipts from customers (which is a cash flow measure)
- IS NOT `Not cash receipts from customers (a cash flow statement line item that may differ from accrual revenue)`: Not cash receipts from customers (a cash flow statement line item that may differ from accrual revenue)
- IS NOT `Not gross profit`: Not gross profit
- IS NOT `Not total assets`: Not total assets
- IS NOT `not total assets`: not total assets
- IS NOT `not gross profit`: not gross profit
- IS NOT `not operating cash flow itself`: not operating cash flow itself
- IS NOT `not total cash receipts from customers (which may differ from accrual-based revenue)`: not total cash receipts from customers (which may differ from accrual-based revenue)
- IS NOT `Not net income or profit (which is after all costs)`: Not net income or profit (which is after all costs)
- IS NOT `Not gross profit (which deducts COGS, including some fixed manufacturing costs)`: Not gross profit (which deducts COGS, including some fixed manufacturing costs)
- IS NOT `Not contribution margin itself`: Not contribution margin itself
- IS NOT `Not revenue per unit — this is total revenue`: Not revenue per unit — this is total revenue
- IS NOT `not gross profit (which has already deducted cost of goods sold)`: not gross profit (which has already deducted cost of goods sold)
- IS NOT `not net income (which deducts all costs including fixed costs and taxes)`: not net income (which deducts all costs including fixed costs and taxes)
- IS NOT `not EBITDA or operating income`: not EBITDA or operating income
- IS NOT `not revenue per unit (this is total revenue, not unit price)`: not revenue per unit (this is total revenue, not unit price)
- IS NOT `Not net income`: Not net income
- IS NOT `Not contribution margin`: Not contribution margin
- IS NOT `Not revenue per unit`: Not revenue per unit
- IS NOT `Not a different period's revenue than that used to compute contribution_margin`: Not a different period's revenue than that used to compute contribution_margin
- IS NOT `not net income or profit`: not net income or profit
- IS NOT `not revenue per unit`: not revenue per unit
- IS NOT `not the contribution margin itself`: not the contribution margin itself
- IS NOT `Not gross revenue before returns and allowances (net revenue is the standard input)`: Not gross revenue before returns and allowances (net revenue is the standard input)
- IS NOT `Not COGS (which is the cost side, used in DIO and DPO calculations instead)`: Not COGS (which is the cost side, used in DIO and DPO calculations instead)
- IS NOT `Not operating income (which is revenue minus operating expenses)`: Not operating income (which is revenue minus operating expenses)
- IS NOT `Not credit sales only (which would be theoretically ideal but is rarely separately disclosed)`: Not credit sales only (which would be theoretically ideal but is rarely separately disclosed)
- IS NOT `Not cost of goods sold (which is the cost of production, not the sales revenue)`: Not cost of goods sold (which is the cost of production, not the sales revenue)
- IS NOT `Not EBIT (which is revenue minus COGS and operating expenses)`: Not EBIT (which is revenue minus COGS and operating expenses)
- IS NOT `Not accounts receivable (which is the balance sheet item, not the income statement flow)`: Not accounts receivable (which is the balance sheet item, not the income statement flow)
- IS NOT `Not gross revenue before returns and allowances (unless the firm reports net revenue as revenue)`: Not gross revenue before returns and allowances (unless the firm reports net revenue as revenue)
- IS NOT `Not cash receipts (revenue is accrual-based, not cash-based)`: Not cash receipts (revenue is accrual-based, not cash-based)
- IS NOT `not gross profit (which is revenue minus COGS only)`: not gross profit (which is revenue minus COGS only)
- IS NOT `not net income (which is the bottom line after all expenses)`: not net income (which is the bottom line after all expenses)
- IS NOT `not operating income or EBIT (which is revenue minus operating expenses)`: not operating income or EBIT (which is revenue minus operating expenses)
- IS NOT `not cash receipts (revenue is recognized on an accrual basis, not necessarily when cash is received)`: not cash receipts (revenue is recognized on an accrual basis, not necessarily when cash is received)
- IS NOT `Not cash receipts from customers (which is a cash flow statement item)`: Not cash receipts from customers (which is a cash flow statement item)
- IS NOT `not gross profit (which is revenue minus cost of goods sold)`: not gross profit (which is revenue minus cost of goods sold)
- IS NOT `not net income (which is revenue minus all expenses)`: not net income (which is revenue minus all expenses)
- IS NOT `not operating income or EBIT`: not operating income or EBIT
- IS NOT `not total assets (a balance sheet item)`: not total assets (a balance sheet item)
- IS NOT `not EBITDA (which deducts operating expenses excluding D&A)`: not EBITDA (which deducts operating expenses excluding D&A)
- IS NOT `not gross profit (which deducts cost of goods sold)`: not gross profit (which deducts cost of goods sold)
- IS NOT `not net income`: not net income
- IS NOT `not operating income`: not operating income
- IS NOT `Not EBITDA (which deducts cost of goods sold and operating expenses from revenue)`: Not EBITDA (which deducts cost of goods sold and operating expenses from revenue)
- IS NOT `Not gross profit (which deducts only cost of goods sold)`: Not gross profit (which deducts only cost of goods sold)
- IS NOT `Not free cash flow`: Not free cash flow
- IS NOT `Not gross profit (revenue minus COGS)`: Not gross profit (revenue minus COGS)
- IS NOT `Not COGS (which is the cost side)`: Not COGS (which is the cost side)
- IS NOT `Not COGS (which is used in inventory and payables turnover ratios)`: Not COGS (which is used in inventory and payables turnover ratios)
- IS NOT `Not cash receipts from customers`: Not cash receipts from customers
- IS NOT `not free cash flow itself`: not free cash flow itself
- IS NOT `not operating cash flow`: not operating cash flow
- IS NOT `Not Gross Profit (which is revenue minus COGS)`: Not Gross Profit (which is revenue minus COGS)
- IS NOT `Not Operating Revenue only (should include all primary business revenue)`: Not Operating Revenue only (should include all primary business revenue)
- IS NOT `Not Cash Receipts (accrual-based measure)`: Not Cash Receipts (accrual-based measure)
- IS NOT `Not Total Income including non-operating items`: Not Total Income including non-operating items
- IS NOT `Not gross profit (which is the numerator of this ratio)`: Not gross profit (which is the numerator of this ratio)
- IS NOT `Not total income including non-operating items`: Not total income including non-operating items
- IS NOT `Not cash receipts`: Not cash receipts
- IS NOT `Not cost of goods sold`: Not cost of goods sold
- IS NOT `Not Gross Revenue (which is before returns and allowances)`: Not Gross Revenue (which is before returns and allowances)
- IS NOT `Not Operating Income (which is after deducting operating expenses)`: Not Operating Income (which is after deducting operating expenses)
- IS NOT `Not Total Income (which may include non-operating income like investment gains)`: Not Total Income (which may include non-operating income like investment gains)
- IS NOT `Not Cash Receipts (revenue is accrual-based, not cash-based)`: Not Cash Receipts (revenue is accrual-based, not cash-based)
- IS NOT `Not gross revenue before returns and allowances (unless already netted)`: Not gross revenue before returns and allowances (unless already netted)
- IS NOT `Not operating income (which deducts operating expenses from gross profit)`: Not operating income (which deducts operating expenses from gross profit)
- IS NOT `Not total income (which may include non-operating income such as investment gains)`: Not total income (which may include non-operating income such as investment gains)
- IS NOT `Not Operating Income (which is after operating expenses)`: Not Operating Income (which is after operating expenses)
- IS NOT `Not Cash Receipts (revenue is accrual-based)`: Not Cash Receipts (revenue is accrual-based)
- IS NOT `Not Total Income including other comprehensive income`: Not Total Income including other comprehensive income
- IS NOT `Not gross profit (which already deducts COGS from revenue)`: Not gross profit (which already deducts COGS from revenue)
- IS NOT `Not total income including other comprehensive income`: Not total income including other comprehensive income
- IS NOT `Not operating cash flow`: Not operating cash flow
- IS NOT `Not total income (which may include non-operating income)`: Not total income (which may include non-operating income)
- IS NOT `not gross profit (revenue minus COGS)`: not gross profit (revenue minus COGS)
- IS NOT `not total assets (balance sheet item used in return on assets)`: not total assets (balance sheet item used in return on assets)
- IS NOT `not shareholders' equity`: not shareholders' equity
- IS NOT `Not EBIT or EBITDA`: Not EBIT or EBITDA
- IS NOT `not total assets (used in return on assets, a balance sheet item)`: not total assets (used in return on assets, a balance sheet item)
- IS NOT `Not net income (which is revenue minus all expenses)`: Not net income (which is revenue minus all expenses)
- IS NOT `Not EBITDA or EBIT (which are intermediate profitability measures)`: Not EBITDA or EBIT (which are intermediate profitability measures)
- IS NOT `Not revenue per share (this is total firm-level revenue)`: Not revenue per share (this is total firm-level revenue)
- IS NOT `Not EBITDA or EBIT`: Not EBITDA or EBIT
- IS NOT `Not cost of goods sold (which is used for inventory turnover, not receivables turnover)`: Not cost of goods sold (which is used for inventory turnover, not receivables turnover)
- IS NOT `Not credit sales only (ideally only credit sales should be used, but total revenue is the common proxy)`: Not credit sales only (ideally only credit sales should be used, but total revenue is the common proxy)
- IS NOT `Not gross sales (before returns and allowances)`: Not gross sales (before returns and allowances)
- IS NOT `Not cost of goods sold (which is used in inventory turnover, not receivables turnover)`: Not cost of goods sold (which is used in inventory turnover, not receivables turnover)
- IS NOT `Not cash collections (which is the actual cash received, not accrual-based revenue)`: Not cash collections (which is the actual cash received, not accrual-based revenue)
- IS NOT `Not operating income or net income`: Not operating income or net income

**`operating_expenses`** = `8734081.0` — *var:total-operating-expenses*

Definition: The total operating expenses for the property, including property taxes, insurance, maintenance, repairs, property management fees, utilities (if landlord-paid), and other recurring costs necessary to operate the property. Excludes debt service, capital expenditures, depreciation, and income taxes. Combined with debt service, this forms the total cash outflow in the BEO numerator.

How used: Total operating expenses for the period, encompassing all costs incurred in the normal course of business operations including cost of goods sold (COGS), selling expenses, general and administrative expenses (SG&A), depreciation, and amortization. Per Fabozzi (Encyclopedia of Financial Models, p. 536-537), these are all expenses deducted from revenue to arrive at operating profit (EBIT), excluding interest expense and income taxes.

- IS NOT `Not debt service (which is a financing cost, not an operating cost)`: Not debt service (which is a financing cost, not an operating cost)
- IS NOT `Not capital expenditures (which are non-recurring improvements)`: Not capital expenditures (which are non-recurring improvements)
- IS NOT `Not depreciation (which is a non-cash accounting charge)`: Not depreciation (which is a non-cash accounting charge)
- IS NOT `Not vacancy loss (which is a revenue reduction, not an expense)`: Not vacancy loss (which is a revenue reduction, not an expense)
- IS NOT `Not capital expenditures or replacement reserves (which are typically excluded)`: Not capital expenditures or replacement reserves (which are typically excluded)
- IS NOT `Not vacancy/credit losses (which are income adjustments, not expenses)`: Not vacancy/credit losses (which are income adjustments, not expenses)
- IS NOT `Not just COGS (which is only one component of operating expenses)`: Not just COGS (which is only one component of operating expenses)
- IS NOT `Not interest expense (which is a non-operating expense below the EBIT line)`: Not interest expense (which is a non-operating expense below the EBIT line)
- IS NOT `Not total expenses (which would include interest and taxes)`: Not total expenses (which would include interest and taxes)
- IS NOT `Not SG&A alone (which is only one component)`: Not SG&A alone (which is only one component)
- IS NOT `Not capital expenditures (which are balance sheet items, not income statement expenses)`: Not capital expenditures (which are balance sheet items, not income statement expenses)
- IS NOT `not interest expense (which is a financing cost, not an operating expense for EBIT purposes)`: not interest expense (which is a financing cost, not an operating expense for EBIT purposes)
- IS NOT `not income tax expense (which is deducted below the EBIT line)`: not income tax expense (which is deducted below the EBIT line)
- IS NOT `not cost of goods sold alone (COGS is only one component of total operating expenses)`: not cost of goods sold alone (COGS is only one component of total operating expenses)
- IS NOT `not capital expenditures (which are balance sheet items, not income statement expenses)`: not capital expenditures (which are balance sheet items, not income statement expenses)
- IS NOT `Not debt service or mortgage payments (which are below the NOI line)`: Not debt service or mortgage payments (which are below the NOI line)
- IS NOT `Not capital expenditures or tenant improvements`: Not capital expenditures or tenant improvements
- IS NOT `Not depreciation or amortization (non-cash accounting items)`: Not depreciation or amortization (non-cash accounting items)
- IS NOT `Not income tax expense`: Not income tax expense
- IS NOT `Not the operating expense ratio (which is a percentage)`: Not the operating expense ratio (which is a percentage)
- IS NOT `Not debt service or mortgage payments`: Not debt service or mortgage payments
- IS NOT `Not depreciation or amortization`: Not depreciation or amortization
- IS NOT `Not total expenses including financing costs`: Not total expenses including financing costs
- IS NOT `Not capital expenditures or replacement reserves`: Not capital expenditures or replacement reserves
- IS NOT `Not the operating expense ratio itself (which is a percentage)`: Not the operating expense ratio itself (which is a percentage)
- IS NOT `Not effective gross income`: Not effective gross income
- IS NOT `Not depreciation expense`: Not depreciation expense

**Output:** `-2656147.0`
EBIT = Revenue - Operating Expenses

**Constraints (3):**

- [NEVER_STATED | hard] EBIT = Revenue - Operating Expenses. Operating expenses must exclude interest expense and income tax expense to correctly compute EBIT as operating income.
- [NEVER_STATED | hard] Per the income statement structure in Fabozzi (p. 536), operating expenses include COGS, SG&A, depreciation, and amortization but exclude interest and taxes. If depreciation is included in operating_expenses, the result is EBIT (not EBITDA).
- [NEVER_STATED | hard] The output of this function (EBIT) must equal the output of ebit_from_base_values (net_income + interest + taxes) for the same firm and period, providing a consistency check between top-down and bottom-up EBIT computation.

**Edge Cases (3):**

- If operating_expenses exceed revenue, EBIT is negative, indicating an operating loss.
- If operating_expenses = 0, EBIT equals revenue (all revenue flows to operating income).
- If revenue = 0, EBIT equals the negative of operating_expenses (pure operating loss).

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:ebit:01`
   Identify required inputs: revenue, operating_expenses.
1. **[applicability_check]** `rs:ebit:02`
   Verify the following constraints before computing:
   - EBIT = Revenue - Operating Expenses. Operating expenses must exclude interest expense and income tax expense to correctly compute EBIT as operating income.
   - Per the income statement structure in Fabozzi (p. 536), operating expenses include COGS, SG&A, depreciation, and amortization but exclude interest and taxes. If depreciation is included in operating_expenses, the result is EBIT (not EBITDA).
   - The output of this function (EBIT) must equal the output of ebit_from_base_values (net_income + interest + taxes) for the same firm and period, providing a consistency check between top-down and bottom-up EBIT computation.
1. **[computation]** `rs:ebit:03`
   Apply the formula: EBIT = Revenue - Operating Expenses.
1. **[validation]** `rs:ebit:04`
   Validate the result against the following edge cases:
   - If operating_expenses exceed revenue, EBIT is negative, indicating an operating loss.
   - If operating_expenses = 0, EBIT equals revenue (all revenue flows to operating income).
   - If revenue = 0, EBIT equals the negative of operating_expenses (pure operating loss).
1. **[decision]** `rs:ebit:05`
   Return the computed result: EBIT = Revenue - Operating Expenses.

---

### Step 2: Ebitda

`eq:ebitda`

> Computes Earnings Before Interest, Taxes, Depreciation, and Amortization (EBITDA) by adding depreciation and amortization charges back to EBIT, providing a proxy for operating cash flow that removes the effects of non-cash depreciation/amortization, financing decisions, and tax policy, as referenced in Fabozzi's Encyclopedia of Financial Models. EBITDA = EBIT + Depreciation & Amortization. Since D&A is non-negative, EBITDA >= EBIT always holds.

**Formula:** EBITDA = EBIT + D&A

**Use case:** Applied in Accounting & financial statement analysis. Feeds into: ebitda_margin, ev_over_ebitda, enterprise_value_in_lbo. EBITDA is commonly used as a proxy for operating cash flow in valuation multiples (EV/EBITDA), leveraged buyout analysis, and credit analysis, but it does not account for working capital changes or capital expenditures.

**Inputs:**

**`ebit_val`** = `4009247.0` — *var:ebit*

Definition: Earnings Before Interest and Taxes (EBIT) for the period, also known as operating income or operating earnings. Per Fabozzi (Encyclopedia of Financial Models, p. 536), this is 'Income from operations (ignores effects of financing decisions and taxes).' This value is typically the output of the ebit() function (revenue minus total operating expenses including D&A).

How used: Earnings Before Interest and Taxes (EBIT) for the period, also known as operating income or operating earnings. Per Fabozzi (Encyclopedia of Financial Models, p. 536), this is 'Income from operations (ignores effects of financing decisions and taxes).' This value is typically the output of the ebit() function (revenue minus total operating expenses including D&A).

- IS NOT `Not EBITDA (which adds back D&A to EBIT)`: Not EBITDA (which adds back D&A to EBIT)
- IS NOT `Not net income (which is after interest and taxes)`: Not net income (which is after interest and taxes)
- IS NOT `Not gross profit (which is before SG&A and other operating expenses)`: Not gross profit (which is before SG&A and other operating expenses)
- IS NOT `Not pre-tax income (which is EBIT minus interest expense)`: Not pre-tax income (which is EBIT minus interest expense)
- IS NOT `Not free cash flow (which adjusts for capex and working capital)`: Not free cash flow (which adjusts for capex and working capital)
- IS NOT `not EBITDA (which adds back D&A to EBIT)`: not EBITDA (which adds back D&A to EBIT)
- IS NOT `not net income (which deducts interest and taxes from EBIT)`: not net income (which deducts interest and taxes from EBIT)
- IS NOT `not gross profit (which only deducts COGS from revenue)`: not gross profit (which only deducts COGS from revenue)
- IS NOT `not earnings available to common shareholders (which further deducts preferred dividends from net income)`: not earnings available to common shareholders (which further deducts preferred dividends from net income)
- IS NOT `Not EBITDA (which adds back both D&A)`: Not EBITDA (which adds back both D&A)
- IS NOT `Not EBITA itself (which is the output of this function)`: Not EBITA itself (which is the output of this function)
- IS NOT `Not gross profit (which is before SG&A)`: Not gross profit (which is before SG&A)
- IS NOT `Not pre-tax income (EBT, which is EBIT minus interest)`: Not pre-tax income (EBT, which is EBIT minus interest)
- IS NOT `not EBITDA (which adds back both depreciation and amortization)`: not EBITDA (which adds back both depreciation and amortization)
- IS NOT `not EBITA itself (which is the output, not the input)`: not EBITA itself (which is the output, not the input)
- IS NOT `Not EBITDA (which adds back depreciation and amortization to EBIT)`: Not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `Not EPS (which is net income divided by shares outstanding)`: Not EPS (which is net income divided by shares outstanding)
- IS NOT `Not free cash flow (which adjusts for capital expenditures and working capital)`: Not free cash flow (which adjusts for capital expenditures and working capital)
- IS NOT `Not EBIT per share (this is the total firm-level EBIT)`: Not EBIT per share (this is the total firm-level EBIT)
- IS NOT `Not free cash flow (which accounts for capital expenditures and working capital changes)`: Not free cash flow (which accounts for capital expenditures and working capital changes)

**`depreciation_amortization`** = `7858961.0` — *var:depreciation-and-amortization-2*

Definition: Total depreciation and amortization (D&A) expense for the period, representing the combined non-cash charges for the systematic allocation of the cost of tangible assets (depreciation) and intangible assets (amortization) over their useful lives. Per Fabozzi (Encyclopedia of Financial Models, pp. 534, 537-538), depreciation is the allocation of the cost of physical assets over their economic life, and amortization is the analogous treatment for intangible assets such as patents and trademarks.

How used: Total depreciation and amortization (D&A) expense for the period, representing the combined non-cash charges for the systematic allocation of the cost of tangible assets (depreciation) and intangible assets (amortization) over their useful lives. Per Fabozzi (Encyclopedia of Financial Models, pp. 534, 537-538), depreciation is the allocation of the cost of physical assets over their economic life, and amortization is the analogous treatment for intangible assets such as patents and trademarks.

- IS NOT `Not depreciation alone (this includes amortization of intangibles)`: Not depreciation alone (this includes amortization of intangibles)
- IS NOT `Not amortization alone (this includes depreciation of tangible assets)`: Not amortization alone (this includes depreciation of tangible assets)
- IS NOT `Not accumulated depreciation (which is a balance sheet contra-asset account)`: Not accumulated depreciation (which is a balance sheet contra-asset account)
- IS NOT `Not impairment charges (which are separate write-downs, not systematic allocation)`: Not impairment charges (which are separate write-downs, not systematic allocation)
- IS NOT `Not capital expenditures (which are cash outflows for asset acquisition)`: Not capital expenditures (which are cash outflows for asset acquisition)
- IS NOT `not accumulated depreciation (which is the cumulative balance sheet contra-asset account)`: not accumulated depreciation (which is the cumulative balance sheet contra-asset account)
- IS NOT `not capital expenditures (which are cash outflows for asset purchases)`: not capital expenditures (which are cash outflows for asset purchases)
- IS NOT `not impairment charges (which are separate write-downs, though sometimes grouped with D&A)`: not impairment charges (which are separate write-downs, though sometimes grouped with D&A)
- IS NOT `not depreciation alone without amortization`: not depreciation alone without amortization
- IS NOT `not capital expenditures (capex is the cash outflow; D&A is the non-cash accounting charge)`: not capital expenditures (capex is the cash outflow; D&A is the non-cash accounting charge)
- IS NOT `not impairment charges (unless included in the D&A line)`: not impairment charges (unless included in the D&A line)
- IS NOT `not depletion (unless combined)`: not depletion (unless combined)
- IS NOT `not accumulated depreciation (which is a balance sheet item)`: not accumulated depreciation (which is a balance sheet item)
- IS NOT `not capital expenditures`: not capital expenditures
- IS NOT `not impairment charges (though sometimes grouped together)`: not impairment charges (though sometimes grouped together)
- IS NOT `not capex (capex is the cash outflow; D&A is the accounting allocation)`: not capex (capex is the cash outflow; D&A is the accounting allocation)
- IS NOT `not amortization of debt (this is asset-related amortization)`: not amortization of debt (this is asset-related amortization)
- IS NOT `not accumulated depreciation`: not accumulated depreciation
- IS NOT `not amortization of debt (which is a financing activity)`: not amortization of debt (which is a financing activity)
- IS NOT `not capital expenditures (which is the actual cash outflow for assets)`: not capital expenditures (which is the actual cash outflow for assets)
- IS NOT `not impairment charges (which are separate non-cash write-downs)`: not impairment charges (which are separate non-cash write-downs)
- IS NOT `not depletion (though sometimes grouped together)`: not depletion (though sometimes grouped together)
- IS NOT `not accumulated depreciation (which is a balance sheet contra-asset)`: not accumulated depreciation (which is a balance sheet contra-asset)
- IS NOT `Not capital expenditures (which is the actual cash outflow for assets)`: Not capital expenditures (which is the actual cash outflow for assets)
- IS NOT `Not accumulated depreciation (which is the cumulative balance sheet amount)`: Not accumulated depreciation (which is the cumulative balance sheet amount)
- IS NOT `Not impairment charges (which are separate non-cash write-downs)`: Not impairment charges (which are separate non-cash write-downs)
- IS NOT `Not amortization of debt discount or premium`: Not amortization of debt discount or premium
- IS NOT `not capital expenditures (which is cash outflow for new assets)`: not capital expenditures (which is cash outflow for new assets)
- IS NOT `not accumulated depreciation (a balance sheet item)`: not accumulated depreciation (a balance sheet item)
- IS NOT `not capital expenditures (which are actual cash outflows for new assets)`: not capital expenditures (which are actual cash outflows for new assets)
- IS NOT `not accumulated depreciation (which is the cumulative balance sheet amount)`: not accumulated depreciation (which is the cumulative balance sheet amount)

**Output:** `11868208.0`
EBITDA = EBIT + D&A

**Constraints (3):**

- [NEVER_STATED | hard] EBITDA = EBIT + Depreciation & Amortization. Since D&A is non-negative, EBITDA >= EBIT always holds.
- [NEVER_STATED | hard] EBIT used here must already include the deduction of D&A from revenue (i.e., D&A is embedded in operating expenses). Adding D&A back to EBIT effectively removes the non-cash charge, yielding a cash-flow-like operating metric.
- [NEVER_STATED | soft] EBITDA is commonly used as a proxy for operating cash flow in valuation multiples (EV/EBITDA), leveraged buyout analysis, and credit analysis, but it does not account for working capital changes or capital expenditures.

**Edge Cases (3):**

- If depreciation_amortization = 0, EBITDA equals EBIT (asset-light firm or fully depreciated assets).
- If ebit_val is negative but depreciation_amortization is large enough, EBITDA can still be positive, indicating the firm generates positive cash-like operating earnings despite accounting losses.
- If both inputs are zero, EBITDA is zero.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:ebitda:01`
   Identify required inputs: ebit_val, depreciation_amortization.
1. **[applicability_check]** `rs:ebitda:02`
   Verify the following constraints before computing:
   - EBITDA = EBIT + Depreciation & Amortization. Since D&A is non-negative, EBITDA >= EBIT always holds.
   - EBIT used here must already include the deduction of D&A from revenue (i.e., D&A is embedded in operating expenses). Adding D&A back to EBIT effectively removes the non-cash charge, yielding a cash-flow-like operating metric.
   - EBITDA is commonly used as a proxy for operating cash flow in valuation multiples (EV/EBITDA), leveraged buyout analysis, and credit analysis, but it does not account for working capital changes or capital expenditures.
1. **[computation]** `rs:ebitda:03`
   Apply the formula: EBITDA = EBIT + D&A.
1. **[validation]** `rs:ebitda:04`
   Validate the result against the following edge cases:
   - If depreciation_amortization = 0, EBITDA equals EBIT (asset-light firm or fully depreciated assets).
   - If ebit_val is negative but depreciation_amortization is large enough, EBITDA can still be positive, indicating the firm generates positive cash-like operating earnings despite accounting losses.
   - If both inputs are zero, EBITDA is zero.
1. **[decision]** `rs:ebitda:05`
   Return the computed result: EBITDA = EBIT + D&A.

---

### Step 3: Operating Margin

`eq:operating-margin`

> Computes the operating profit margin, a profitability ratio (component percentage) defined as EBIT (earnings before interest and taxes) divided by revenue, measuring the proportion of revenue remaining after deducting cost of goods sold and operating expenses but before financing costs and taxes, as defined in the Encyclopedia of Financial Models. Revenue must be non-zero to avoid division by zero.

**Formula:** Operating margin as a decimal

**Use case:** Applied in Accounting & financial statement analysis.

**Inputs:**

**`ebit`** = `-2656147.0` — *var:ebit-2*

Definition: Earnings Before Interest and Taxes (EBIT), representing operating profit from core business activities before deducting interest expense and income taxes. In the Altman Z-score, X3 = EBIT / Total Assets is the most significant discriminator, measuring the true productivity of the firm's assets independent of tax and leverage factors. Per the Encyclopedia of Financial Models (p. 547), EBIT is also known as operating earnings.

How used: Earnings Before Interest and Taxes (EBIT), also referred to as operating profit or operating earnings. Per the Encyclopedia of Financial Models, EBIT = Revenue − Cost of Goods Sold − Operating Expenses. For Fictitious Corporation, EBIT = $2,000,000. This measure captures the profitability of core operations independent of capital structure and tax regime.

- IS NOT `Not EBITDA (which adds back depreciation and amortization)`: Not EBITDA (which adds back depreciation and amortization)
- IS NOT `Not net income (which is after interest and taxes)`: Not net income (which is after interest and taxes)
- IS NOT `Not revenue (which is the top line before any expense deductions)`: Not revenue (which is the top line before any expense deductions)
- IS NOT `Not gross profit (which only deducts COGS)`: Not gross profit (which only deducts COGS)
- IS NOT `Not earnings before taxes (EBT, which has already deducted interest)`: Not earnings before taxes (EBT, which has already deducted interest)
- IS NOT `not EBITDA (which excludes D&A)`: not EBITDA (which excludes D&A)
- IS NOT `not net income (which is after interest and taxes)`: not net income (which is after interest and taxes)
- IS NOT `not EBT (earnings before taxes, which is after interest)`: not EBT (earnings before taxes, which is after interest)
- IS NOT `not revenue`: not revenue
- IS NOT `not EBITDA (which adds back depreciation and amortization)`: not EBITDA (which adds back depreciation and amortization)
- IS NOT `not revenue/sales`: not revenue/sales
- IS NOT `not NOPAT (which is EBIT after taxes)`: not NOPAT (which is EBIT after taxes)
- IS NOT `not EBT (which is after interest but before taxes)`: not EBT (which is after interest but before taxes)
- IS NOT `not revenue (which is before any cost deductions)`: not revenue (which is before any cost deductions)
- IS NOT `Not EBITDA (which adds back depreciation and amortization to EBIT)`: Not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `Not gross profit (which is revenue minus COGS only, before operating expenses)`: Not gross profit (which is revenue minus COGS only, before operating expenses)
- IS NOT `Not free cash flow (which adjusts for capital expenditures and working capital changes)`: Not free cash flow (which adjusts for capital expenditures and working capital changes)
- IS NOT `Not gross profit (which only deducts COGS from revenue, not operating expenses)`: Not gross profit (which only deducts COGS from revenue, not operating expenses)
- IS NOT `Not earnings before taxes (EBT), which has already deducted interest`: Not earnings before taxes (EBT), which has already deducted interest
- IS NOT `Not free cash flow`: Not free cash flow
- IS NOT `Not revenue or gross profit`: Not revenue or gross profit
- IS NOT `Not free cash flow (which accounts for capital expenditures and working capital changes)`: Not free cash flow (which accounts for capital expenditures and working capital changes)
- IS NOT `not the absolute change in EBIT (this is a percentage)`: not the absolute change in EBIT (this is a percentage)
- IS NOT `not the percentage change in net income (which includes interest and taxes)`: not the percentage change in net income (which includes interest and taxes)
- IS NOT `not the percentage change in EBITDA`: not the percentage change in EBITDA
- IS NOT `not the absolute change in EBIT (which is in currency units)`: not the absolute change in EBIT (which is in currency units)
- IS NOT `not the percentage change in EBITDA (which excludes depreciation)`: not the percentage change in EBITDA (which excludes depreciation)
- IS NOT `Not operating cash flow (which adjusts for non-cash items and working capital changes)`: Not operating cash flow (which adjusts for non-cash items and working capital changes)
- IS NOT `not EBITDA (which adds back depreciation and amortization to EBIT)`: not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `not net income (which deducts interest and taxes from EBIT)`: not net income (which deducts interest and taxes from EBIT)
- IS NOT `not gross profit (which only deducts COGS from revenue, not operating expenses)`: not gross profit (which only deducts COGS from revenue, not operating expenses)
- IS NOT `not earnings available to common shareholders (which further deducts preferred dividends from net income)`: not earnings available to common shareholders (which further deducts preferred dividends from net income)
- IS NOT `Not EBITDA (which also adds back depreciation and amortization)`: Not EBITDA (which also adds back depreciation and amortization)
- IS NOT `Not Net Income (which is after interest and taxes)`: Not Net Income (which is after interest and taxes)
- IS NOT `Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., tax-adjusted)`: Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., tax-adjusted)
- IS NOT `Not Gross Profit (which only deducts COGS from revenue)`: Not Gross Profit (which only deducts COGS from revenue)
- IS NOT `Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., after-tax operating profit)`: Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., after-tax operating profit)
- IS NOT `Not earnings before tax (EBT), which deducts interest but not taxes`: Not earnings before tax (EBT), which deducts interest but not taxes
- CONFUSABLE WITH `var:net-operating-income-2`: %ΔEBIT and net operating income appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:contribution-margin`: %ΔEBIT and contribution margin appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:contribution-margin-ratio`: %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:gross-profit`: %ΔEBIT and Gross Profit appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:ni`: %ΔEBIT and NI appear as outputs of equations that share inputs

**`revenue`** = `6077934.0` — *var:total-revenue-2*

Definition: Total net sales or revenue for the period, representing the gross inflows from the firm's primary business activities. In the Altman Z-score, X5 = Revenue / Total Assets is the total asset turnover ratio, measuring the sales-generating ability of the firm's assets. Per the Encyclopedia of Financial Models (p. 558), total asset turnover indicates how many times during the year the value of total assets is generated in revenues.

How used: Total revenue (net sales) for the reporting period. Per the Encyclopedia of Financial Models, revenue is the benchmark denominator for profitability margin ratios. The operating profit margin for Fictitious Corporation = $2,000,000 / $10,000,000 = 0.20 or 20%.

- IS NOT `Not gross profit (which is revenue minus COGS)`: Not gross profit (which is revenue minus COGS)
- IS NOT `Not net income (which is after all expenses)`: Not net income (which is after all expenses)
- IS NOT `Not EBIT (which is revenue minus operating expenses)`: Not EBIT (which is revenue minus operating expenses)
- IS NOT `Not gross profit (which deducts COGS from revenue)`: Not gross profit (which deducts COGS from revenue)
- IS NOT `Not operating income`: Not operating income
- IS NOT `Not cash receipts (revenue is accrual-based)`: Not cash receipts (revenue is accrual-based)
- IS NOT `Not net income (which is the bottom line after all expenses)`: Not net income (which is the bottom line after all expenses)
- IS NOT `Not COGS (which is the cost side, not the revenue side)`: Not COGS (which is the cost side, not the revenue side)
- IS NOT `Not operating income or EBIT`: Not operating income or EBIT
- IS NOT `Not gross profit (which is revenue minus cost of goods sold)`: Not gross profit (which is revenue minus cost of goods sold)
- IS NOT `Not operating income or EBIT (which deducts operating expenses)`: Not operating income or EBIT (which deducts operating expenses)
- IS NOT `Not net income (which is after all expenses and taxes)`: Not net income (which is after all expenses and taxes)
- IS NOT `Not cash receipts from customers (which is a cash flow measure)`: Not cash receipts from customers (which is a cash flow measure)
- IS NOT `Not cash receipts from customers (a cash flow statement line item that may differ from accrual revenue)`: Not cash receipts from customers (a cash flow statement line item that may differ from accrual revenue)
- IS NOT `Not gross profit`: Not gross profit
- IS NOT `Not total assets`: Not total assets
- IS NOT `not total assets`: not total assets
- IS NOT `not gross profit`: not gross profit
- IS NOT `not operating cash flow itself`: not operating cash flow itself
- IS NOT `not total cash receipts from customers (which may differ from accrual-based revenue)`: not total cash receipts from customers (which may differ from accrual-based revenue)
- IS NOT `Not net income or profit (which is after all costs)`: Not net income or profit (which is after all costs)
- IS NOT `Not gross profit (which deducts COGS, including some fixed manufacturing costs)`: Not gross profit (which deducts COGS, including some fixed manufacturing costs)
- IS NOT `Not contribution margin itself`: Not contribution margin itself
- IS NOT `Not revenue per unit — this is total revenue`: Not revenue per unit — this is total revenue
- IS NOT `not gross profit (which has already deducted cost of goods sold)`: not gross profit (which has already deducted cost of goods sold)
- IS NOT `not net income (which deducts all costs including fixed costs and taxes)`: not net income (which deducts all costs including fixed costs and taxes)
- IS NOT `not EBITDA or operating income`: not EBITDA or operating income
- IS NOT `not revenue per unit (this is total revenue, not unit price)`: not revenue per unit (this is total revenue, not unit price)
- IS NOT `Not net income`: Not net income
- IS NOT `Not contribution margin`: Not contribution margin
- IS NOT `Not revenue per unit`: Not revenue per unit
- IS NOT `Not a different period's revenue than that used to compute contribution_margin`: Not a different period's revenue than that used to compute contribution_margin
- IS NOT `not net income or profit`: not net income or profit
- IS NOT `not revenue per unit`: not revenue per unit
- IS NOT `not the contribution margin itself`: not the contribution margin itself
- IS NOT `Not gross revenue before returns and allowances (net revenue is the standard input)`: Not gross revenue before returns and allowances (net revenue is the standard input)
- IS NOT `Not COGS (which is the cost side, used in DIO and DPO calculations instead)`: Not COGS (which is the cost side, used in DIO and DPO calculations instead)
- IS NOT `Not operating income (which is revenue minus operating expenses)`: Not operating income (which is revenue minus operating expenses)
- IS NOT `Not credit sales only (which would be theoretically ideal but is rarely separately disclosed)`: Not credit sales only (which would be theoretically ideal but is rarely separately disclosed)
- IS NOT `Not cost of goods sold (which is the cost of production, not the sales revenue)`: Not cost of goods sold (which is the cost of production, not the sales revenue)
- IS NOT `Not EBIT (which is revenue minus COGS and operating expenses)`: Not EBIT (which is revenue minus COGS and operating expenses)
- IS NOT `Not accounts receivable (which is the balance sheet item, not the income statement flow)`: Not accounts receivable (which is the balance sheet item, not the income statement flow)
- IS NOT `Not gross revenue before returns and allowances (unless the firm reports net revenue as revenue)`: Not gross revenue before returns and allowances (unless the firm reports net revenue as revenue)
- IS NOT `Not cash receipts (revenue is accrual-based, not cash-based)`: Not cash receipts (revenue is accrual-based, not cash-based)
- IS NOT `not gross profit (which is revenue minus COGS only)`: not gross profit (which is revenue minus COGS only)
- IS NOT `not net income (which is the bottom line after all expenses)`: not net income (which is the bottom line after all expenses)
- IS NOT `not operating income or EBIT (which is revenue minus operating expenses)`: not operating income or EBIT (which is revenue minus operating expenses)
- IS NOT `not cash receipts (revenue is recognized on an accrual basis, not necessarily when cash is received)`: not cash receipts (revenue is recognized on an accrual basis, not necessarily when cash is received)
- IS NOT `Not cash receipts from customers (which is a cash flow statement item)`: Not cash receipts from customers (which is a cash flow statement item)
- IS NOT `not gross profit (which is revenue minus cost of goods sold)`: not gross profit (which is revenue minus cost of goods sold)
- IS NOT `not net income (which is revenue minus all expenses)`: not net income (which is revenue minus all expenses)
- IS NOT `not operating income or EBIT`: not operating income or EBIT
- IS NOT `not total assets (a balance sheet item)`: not total assets (a balance sheet item)
- IS NOT `not EBITDA (which deducts operating expenses excluding D&A)`: not EBITDA (which deducts operating expenses excluding D&A)
- IS NOT `not gross profit (which deducts cost of goods sold)`: not gross profit (which deducts cost of goods sold)
- IS NOT `not net income`: not net income
- IS NOT `not operating income`: not operating income
- IS NOT `Not EBITDA (which deducts cost of goods sold and operating expenses from revenue)`: Not EBITDA (which deducts cost of goods sold and operating expenses from revenue)
- IS NOT `Not gross profit (which deducts only cost of goods sold)`: Not gross profit (which deducts only cost of goods sold)
- IS NOT `Not free cash flow`: Not free cash flow
- IS NOT `Not gross profit (revenue minus COGS)`: Not gross profit (revenue minus COGS)
- IS NOT `Not COGS (which is the cost side)`: Not COGS (which is the cost side)
- IS NOT `Not COGS (which is used in inventory and payables turnover ratios)`: Not COGS (which is used in inventory and payables turnover ratios)
- IS NOT `Not cash receipts from customers`: Not cash receipts from customers
- IS NOT `not free cash flow itself`: not free cash flow itself
- IS NOT `not operating cash flow`: not operating cash flow
- IS NOT `Not Gross Profit (which is revenue minus COGS)`: Not Gross Profit (which is revenue minus COGS)
- IS NOT `Not Operating Revenue only (should include all primary business revenue)`: Not Operating Revenue only (should include all primary business revenue)
- IS NOT `Not Cash Receipts (accrual-based measure)`: Not Cash Receipts (accrual-based measure)
- IS NOT `Not Total Income including non-operating items`: Not Total Income including non-operating items
- IS NOT `Not gross profit (which is the numerator of this ratio)`: Not gross profit (which is the numerator of this ratio)
- IS NOT `Not total income including non-operating items`: Not total income including non-operating items
- IS NOT `Not cash receipts`: Not cash receipts
- IS NOT `Not cost of goods sold`: Not cost of goods sold
- IS NOT `Not Gross Revenue (which is before returns and allowances)`: Not Gross Revenue (which is before returns and allowances)
- IS NOT `Not Operating Income (which is after deducting operating expenses)`: Not Operating Income (which is after deducting operating expenses)
- IS NOT `Not Total Income (which may include non-operating income like investment gains)`: Not Total Income (which may include non-operating income like investment gains)
- IS NOT `Not Cash Receipts (revenue is accrual-based, not cash-based)`: Not Cash Receipts (revenue is accrual-based, not cash-based)
- IS NOT `Not gross revenue before returns and allowances (unless already netted)`: Not gross revenue before returns and allowances (unless already netted)
- IS NOT `Not operating income (which deducts operating expenses from gross profit)`: Not operating income (which deducts operating expenses from gross profit)
- IS NOT `Not total income (which may include non-operating income such as investment gains)`: Not total income (which may include non-operating income such as investment gains)
- IS NOT `Not Operating Income (which is after operating expenses)`: Not Operating Income (which is after operating expenses)
- IS NOT `Not Cash Receipts (revenue is accrual-based)`: Not Cash Receipts (revenue is accrual-based)
- IS NOT `Not Total Income including other comprehensive income`: Not Total Income including other comprehensive income
- IS NOT `Not gross profit (which already deducts COGS from revenue)`: Not gross profit (which already deducts COGS from revenue)
- IS NOT `Not total income including other comprehensive income`: Not total income including other comprehensive income
- IS NOT `Not operating cash flow`: Not operating cash flow
- IS NOT `Not total income (which may include non-operating income)`: Not total income (which may include non-operating income)
- IS NOT `not gross profit (revenue minus COGS)`: not gross profit (revenue minus COGS)
- IS NOT `not total assets (balance sheet item used in return on assets)`: not total assets (balance sheet item used in return on assets)
- IS NOT `not shareholders' equity`: not shareholders' equity
- IS NOT `Not EBIT or EBITDA`: Not EBIT or EBITDA
- IS NOT `not total assets (used in return on assets, a balance sheet item)`: not total assets (used in return on assets, a balance sheet item)
- IS NOT `Not net income (which is revenue minus all expenses)`: Not net income (which is revenue minus all expenses)
- IS NOT `Not EBITDA or EBIT (which are intermediate profitability measures)`: Not EBITDA or EBIT (which are intermediate profitability measures)
- IS NOT `Not revenue per share (this is total firm-level revenue)`: Not revenue per share (this is total firm-level revenue)
- IS NOT `Not EBITDA or EBIT`: Not EBITDA or EBIT
- IS NOT `Not cost of goods sold (which is used for inventory turnover, not receivables turnover)`: Not cost of goods sold (which is used for inventory turnover, not receivables turnover)
- IS NOT `Not credit sales only (ideally only credit sales should be used, but total revenue is the common proxy)`: Not credit sales only (ideally only credit sales should be used, but total revenue is the common proxy)
- IS NOT `Not gross sales (before returns and allowances)`: Not gross sales (before returns and allowances)
- IS NOT `Not cost of goods sold (which is used in inventory turnover, not receivables turnover)`: Not cost of goods sold (which is used in inventory turnover, not receivables turnover)
- IS NOT `Not cash collections (which is the actual cash received, not accrual-based revenue)`: Not cash collections (which is the actual cash received, not accrual-based revenue)
- IS NOT `Not operating income or net income`: Not operating income or net income

**Output:** `-0.4370147816675864`
Operating margin as a decimal

**Constraints (4):**

- [NEVER_STATED | hard] Revenue must be non-zero to avoid division by zero.
- [NEVER_STATED | hard] Operating profit margin = EBIT / Revenue. Per the Encyclopedia of Financial Models, this ratio is affected by the same factors as gross profit margin plus operating expenses such as lease expense, administrative expense, and advertising. It does not consider how operations are financed.
- [NEVER_STATED | hard] EBIT and revenue must be measured over the same fiscal period.
- [NEVER_STATED | soft] Operating margin ≥ net margin for the same period (since net income = EBIT − interest − taxes, and interest and taxes are typically non-negative). Operating margin ≤ gross margin.

**Edge Cases (4):**

- If revenue is zero, division by zero occurs.
- If EBIT is negative, the margin is negative, indicating an operating loss.
- If EBIT equals revenue, margin is 1.0 (100%), implying zero COGS and zero operating expenses.
- If EBIT exceeds revenue (possible with significant other operating income), margin exceeds 1.0.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:operating_margin:01`
   Identify required inputs: ebit, revenue.
1. **[applicability_check]** `rs:operating_margin:02`
   Verify the following constraints before computing:
   - Revenue must be non-zero to avoid division by zero.
   - Operating profit margin = EBIT / Revenue. Per the Encyclopedia of Financial Models, this ratio is affected by the same factors as gross profit margin plus operating expenses such as lease expense, administrative expense, and advertising. It does not consider how operations are financed.
   - EBIT and revenue must be measured over the same fiscal period.
   - Operating margin ≥ net margin for the same period (since net income = EBIT − interest − taxes, and interest and taxes are typically non-negative). Operating margin ≤ gross margin.
1. **[computation]** `rs:operating_margin:03`
   Apply the formula: Operating margin as a decimal.
1. **[validation]** `rs:operating_margin:04`
   Validate the result against the following edge cases:
   - If revenue is zero, division by zero occurs.
   - If EBIT is negative, the margin is negative, indicating an operating loss.
   - If EBIT equals revenue, margin is 1.0 (100%), implying zero COGS and zero operating expenses.
   - If EBIT exceeds revenue (possible with significant other operating income), margin exceeds 1.0.
1. **[decision]** `rs:operating_margin:05`
   Return the computed result: Operating margin as a decimal.

---

### Step 4: Ev Over Ebit

`eq:ev-over-ebit`

> Computes the Enterprise Value to EBIT (EV/EBIT) valuation multiple, which measures how many times a firm's earnings before interest and taxes are reflected in its total enterprise value, commonly used in relative valuation to compare firms with different capital structures and tax regimes.

**Formula:** EV / EBIT

**Use case:** Applied in Equity valuation & asset pricing. EV/EBIT is a firm-level (not per-share) multiple. It is capital-structure neutral in the numerator (EV includes both debt and equity claims) and tax-regime neutral in the denominator (EBIT is pre-tax). This makes it useful for cross-firm comparisons as noted in relative valuation methodology (Encyclopedia of Financial Models).

**Inputs:**

**`enterprise_value_val`** = `5721.11` — *var:enterprise-value*

Definition: Enterprise value (EV) of the firm, representing the total value of the firm's operations. In the FCF valuation framework (Encyclopedia of Financial Models, Table 8), this corresponds to the value of operations plus non-operating assets, or equivalently the present value of all expected future free cash flows discounted at WACC plus non-operating asset value. This is the starting point from which senior claims are deducted to arrive at equity value.

How used: Enterprise value (EV) of the firm, defined as market capitalization of equity plus total debt (short-term and long-term) plus preferred equity plus minority interest minus cash and cash equivalents. EV represents the theoretical takeover price of the entire firm. This is the numerator of the EV/EBIT multiple.

- IS NOT `not equity value (which is the residual after deducting senior claims)`: not equity value (which is the residual after deducting senior claims)
- IS NOT `not total assets (an accounting concept)`: not total assets (an accounting concept)
- IS NOT `not market capitalization (which is equity value only)`: not market capitalization (which is equity value only)
- IS NOT `not value of operations alone (which excludes non-operating assets)`: not value of operations alone (which excludes non-operating assets)
- IS NOT `Not market capitalization alone (which only reflects equity value)`: Not market capitalization alone (which only reflects equity value)
- IS NOT `Not total assets (which is an accounting measure on the balance sheet)`: Not total assets (which is an accounting measure on the balance sheet)
- IS NOT `Not equity value (which excludes the claims of debt holders)`: Not equity value (which excludes the claims of debt holders)
- IS NOT `Not book value of equity (which is an accounting measure)`: Not book value of equity (which is an accounting measure)
- IS NOT `Not market capitalization alone (which excludes debt and cash adjustments)`: Not market capitalization alone (which excludes debt and cash adjustments)
- IS NOT `Not total assets (which is a balance sheet concept including all assets)`: Not total assets (which is a balance sheet concept including all assets)
- IS NOT `Not equity value (which is only the residual claim after debt)`: Not equity value (which is only the residual claim after debt)
- IS NOT `Not book value of the firm`: Not book value of the firm
- IS NOT `not market capitalization alone (which excludes debt claims)`: not market capitalization alone (which excludes debt claims)
- IS NOT `not equity value (which is only the residual claim)`: not equity value (which is only the residual claim)
- IS NOT `not total assets (which is a balance sheet concept)`: not total assets (which is a balance sheet concept)
- IS NOT `Not market capitalization alone (which excludes debt and other claims)`: Not market capitalization alone (which excludes debt and other claims)
- IS NOT `Not total assets (which is a balance sheet concept, not a market-based valuation)`: Not total assets (which is a balance sheet concept, not a market-based valuation)
- IS NOT `Not equity value per share`: Not equity value per share
- IS NOT `not equity value`: not equity value
- IS NOT `not total assets`: not total assets
- IS NOT `Not market capitalization alone (the Encyclopedia explicitly warns that price/sales ignores differences in leverage between firms)`: Not market capitalization alone (the Encyclopedia explicitly warns that price/sales ignores differences in leverage between firms)
- IS NOT `Not total assets from the balance sheet`: Not total assets from the balance sheet
- CONFUSABLE WITH `var:wacc`: Enterprise Value and WACC appear as outputs of equations that share inputs

**`ebit_val`** = `4009247.0` — *var:ebit*

Definition: Earnings Before Interest and Taxes (EBIT) for the period, also known as operating income or operating earnings. Per Fabozzi (Encyclopedia of Financial Models, p. 536), this is 'Income from operations (ignores effects of financing decisions and taxes).' This value is typically the output of the ebit() function (revenue minus total operating expenses including D&A).

How used: Earnings Before Interest and Taxes (EBIT) of the firm, representing operating income that is available to all capital providers (debt and equity) before the deduction of interest expense and income taxes. Typically sourced from the income statement. This is the denominator of the EV/EBIT multiple.

- IS NOT `Not EBITDA (which adds back D&A to EBIT)`: Not EBITDA (which adds back D&A to EBIT)
- IS NOT `Not net income (which is after interest and taxes)`: Not net income (which is after interest and taxes)
- IS NOT `Not gross profit (which is before SG&A and other operating expenses)`: Not gross profit (which is before SG&A and other operating expenses)
- IS NOT `Not pre-tax income (which is EBIT minus interest expense)`: Not pre-tax income (which is EBIT minus interest expense)
- IS NOT `Not free cash flow (which adjusts for capex and working capital)`: Not free cash flow (which adjusts for capex and working capital)
- IS NOT `not EBITDA (which adds back D&A to EBIT)`: not EBITDA (which adds back D&A to EBIT)
- IS NOT `not net income (which deducts interest and taxes from EBIT)`: not net income (which deducts interest and taxes from EBIT)
- IS NOT `not gross profit (which only deducts COGS from revenue)`: not gross profit (which only deducts COGS from revenue)
- IS NOT `not earnings available to common shareholders (which further deducts preferred dividends from net income)`: not earnings available to common shareholders (which further deducts preferred dividends from net income)
- IS NOT `Not EBITDA (which adds back both D&A)`: Not EBITDA (which adds back both D&A)
- IS NOT `Not EBITA itself (which is the output of this function)`: Not EBITA itself (which is the output of this function)
- IS NOT `Not gross profit (which is before SG&A)`: Not gross profit (which is before SG&A)
- IS NOT `Not pre-tax income (EBT, which is EBIT minus interest)`: Not pre-tax income (EBT, which is EBIT minus interest)
- IS NOT `not EBITDA (which adds back both depreciation and amortization)`: not EBITDA (which adds back both depreciation and amortization)
- IS NOT `not EBITA itself (which is the output, not the input)`: not EBITA itself (which is the output, not the input)
- IS NOT `Not EBITDA (which adds back depreciation and amortization to EBIT)`: Not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `Not EPS (which is net income divided by shares outstanding)`: Not EPS (which is net income divided by shares outstanding)
- IS NOT `Not free cash flow (which adjusts for capital expenditures and working capital)`: Not free cash flow (which adjusts for capital expenditures and working capital)
- IS NOT `Not EBIT per share (this is the total firm-level EBIT)`: Not EBIT per share (this is the total firm-level EBIT)
- IS NOT `Not free cash flow (which accounts for capital expenditures and working capital changes)`: Not free cash flow (which accounts for capital expenditures and working capital changes)

**Output:** `0.001426978682031813`
EV / EBIT

**Constraints (3):**

- [NEVER_STATED | hard] EV and EBIT must be measured in the same currency and for the same fiscal period. EV is typically a point-in-time measure while EBIT is a flow measure over a period (TTM or fiscal year).
- [NEVER_STATED | soft] EV/EBIT is a firm-level (not per-share) multiple. It is capital-structure neutral in the numerator (EV includes both debt and equity claims) and tax-regime neutral in the denominator (EBIT is pre-tax). This makes it useful for cross-firm comparisons as noted in relative valuation methodology (Encyclopedia of Financial Models).
- [NEVER_STATED | soft] The multiple is only economically meaningful when EBIT is positive. Negative EBIT produces a negative multiple that is not interpretable in the standard valuation framework.

**Edge Cases (4):**

- If ebit_val is zero, division by zero occurs.
- If ebit_val is negative, the resulting multiple is negative and typically not used for valuation comparisons.
- If enterprise_value_val is negative (cash exceeds market cap + debt), the multiple can be negative even with positive EBIT, indicating potential deep value or distress.
- Very small positive EBIT produces very large multiples, potentially indicating overvaluation or cyclically depressed earnings.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:ev_over_ebit:01`
   Identify required inputs: enterprise_value_val, ebit_val.
1. **[applicability_check]** `rs:ev_over_ebit:02`
   Verify the following constraints before computing:
   - EV and EBIT must be measured in the same currency and for the same fiscal period. EV is typically a point-in-time measure while EBIT is a flow measure over a period (TTM or fiscal year).
   - EV/EBIT is a firm-level (not per-share) multiple. It is capital-structure neutral in the numerator (EV includes both debt and equity claims) and tax-regime neutral in the denominator (EBIT is pre-tax). This makes it useful for cross-firm comparisons as noted in relative valuation methodology (Encyclopedia of Financial Models).
   - The multiple is only economically meaningful when EBIT is positive. Negative EBIT produces a negative multiple that is not interpretable in the standard valuation framework.
1. **[computation]** `rs:ev_over_ebit:03`
   Apply the formula: EV / EBIT.
1. **[validation]** `rs:ev_over_ebit:04`
   Validate the result against the following edge cases:
   - If ebit_val is zero, division by zero occurs.
   - If ebit_val is negative, the resulting multiple is negative and typically not used for valuation comparisons.
   - If enterprise_value_val is negative (cash exceeds market cap + debt), the multiple can be negative even with positive EBIT, indicating potential deep value or distress.
   - Very small positive EBIT produces very large multiples, potentially indicating overvaluation or cyclically depressed earnings.
1. **[decision]** `rs:ev_over_ebit:05`
   Return the computed result: EV / EBIT.

---

### Step 5: Interest Coverage

`eq:interest-coverage`

> Computes the interest coverage ratio (also called times interest covered) as EBIT divided by interest expense, measuring a firm's ability to meet its interest obligations from operating earnings, as defined in the Encyclopedia of Financial Models (p. 560). Interest coverage = EBIT / Interest Expense. A ratio of 1.0 means EBIT exactly covers interest; below 1.0 means the firm cannot cover interest from operating earnings.

**Formula:** Interest coverage ratio

**Use case:** Applied in Accounting & financial statement analysis. This ratio is most meaningful for firms with outstanding debt. For firms with no debt (zero interest expense), the ratio is undefined. The fixed-charge coverage ratio extends this concept to include lease payments.

**Inputs:**

**`ebit`** = `-2656147.0` — *var:ebit-2*

Definition: Earnings Before Interest and Taxes (EBIT), representing operating profit from core business activities before deducting interest expense and income taxes. In the Altman Z-score, X3 = EBIT / Total Assets is the most significant discriminator, measuring the true productivity of the firm's assets independent of tax and leverage factors. Per the Encyclopedia of Financial Models (p. 547), EBIT is also known as operating earnings.

How used: Earnings Before Interest and Taxes (EBIT), also known as operating earnings or operating profit. This is the profit from core business operations before deducting interest expense and income taxes. Per the Encyclopedia of Financial Models (p. 547, 560), EBIT represents the funds available to pay interest and is the numerator in the interest coverage ratio.

- IS NOT `Not EBITDA (which adds back depreciation and amortization)`: Not EBITDA (which adds back depreciation and amortization)
- IS NOT `Not net income (which is after interest and taxes)`: Not net income (which is after interest and taxes)
- IS NOT `Not revenue (which is the top line before any expense deductions)`: Not revenue (which is the top line before any expense deductions)
- IS NOT `Not gross profit (which only deducts COGS)`: Not gross profit (which only deducts COGS)
- IS NOT `Not earnings before taxes (EBT, which has already deducted interest)`: Not earnings before taxes (EBT, which has already deducted interest)
- IS NOT `not EBITDA (which excludes D&A)`: not EBITDA (which excludes D&A)
- IS NOT `not net income (which is after interest and taxes)`: not net income (which is after interest and taxes)
- IS NOT `not EBT (earnings before taxes, which is after interest)`: not EBT (earnings before taxes, which is after interest)
- IS NOT `not revenue`: not revenue
- IS NOT `not EBITDA (which adds back depreciation and amortization)`: not EBITDA (which adds back depreciation and amortization)
- IS NOT `not revenue/sales`: not revenue/sales
- IS NOT `not NOPAT (which is EBIT after taxes)`: not NOPAT (which is EBIT after taxes)
- IS NOT `not EBT (which is after interest but before taxes)`: not EBT (which is after interest but before taxes)
- IS NOT `not revenue (which is before any cost deductions)`: not revenue (which is before any cost deductions)
- IS NOT `Not EBITDA (which adds back depreciation and amortization to EBIT)`: Not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `Not gross profit (which is revenue minus COGS only, before operating expenses)`: Not gross profit (which is revenue minus COGS only, before operating expenses)
- IS NOT `Not free cash flow (which adjusts for capital expenditures and working capital changes)`: Not free cash flow (which adjusts for capital expenditures and working capital changes)
- IS NOT `Not gross profit (which only deducts COGS from revenue, not operating expenses)`: Not gross profit (which only deducts COGS from revenue, not operating expenses)
- IS NOT `Not earnings before taxes (EBT), which has already deducted interest`: Not earnings before taxes (EBT), which has already deducted interest
- IS NOT `Not free cash flow`: Not free cash flow
- IS NOT `Not revenue or gross profit`: Not revenue or gross profit
- IS NOT `Not free cash flow (which accounts for capital expenditures and working capital changes)`: Not free cash flow (which accounts for capital expenditures and working capital changes)
- IS NOT `not the absolute change in EBIT (this is a percentage)`: not the absolute change in EBIT (this is a percentage)
- IS NOT `not the percentage change in net income (which includes interest and taxes)`: not the percentage change in net income (which includes interest and taxes)
- IS NOT `not the percentage change in EBITDA`: not the percentage change in EBITDA
- IS NOT `not the absolute change in EBIT (which is in currency units)`: not the absolute change in EBIT (which is in currency units)
- IS NOT `not the percentage change in EBITDA (which excludes depreciation)`: not the percentage change in EBITDA (which excludes depreciation)
- IS NOT `Not operating cash flow (which adjusts for non-cash items and working capital changes)`: Not operating cash flow (which adjusts for non-cash items and working capital changes)
- IS NOT `not EBITDA (which adds back depreciation and amortization to EBIT)`: not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `not net income (which deducts interest and taxes from EBIT)`: not net income (which deducts interest and taxes from EBIT)
- IS NOT `not gross profit (which only deducts COGS from revenue, not operating expenses)`: not gross profit (which only deducts COGS from revenue, not operating expenses)
- IS NOT `not earnings available to common shareholders (which further deducts preferred dividends from net income)`: not earnings available to common shareholders (which further deducts preferred dividends from net income)
- IS NOT `Not EBITDA (which also adds back depreciation and amortization)`: Not EBITDA (which also adds back depreciation and amortization)
- IS NOT `Not Net Income (which is after interest and taxes)`: Not Net Income (which is after interest and taxes)
- IS NOT `Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., tax-adjusted)`: Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., tax-adjusted)
- IS NOT `Not Gross Profit (which only deducts COGS from revenue)`: Not Gross Profit (which only deducts COGS from revenue)
- IS NOT `Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., after-tax operating profit)`: Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., after-tax operating profit)
- IS NOT `Not earnings before tax (EBT), which deducts interest but not taxes`: Not earnings before tax (EBT), which deducts interest but not taxes
- CONFUSABLE WITH `var:net-operating-income-2`: %ΔEBIT and net operating income appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:contribution-margin`: %ΔEBIT and contribution margin appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:contribution-margin-ratio`: %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:gross-profit`: %ΔEBIT and Gross Profit appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:ni`: %ΔEBIT and NI appear as outputs of equations that share inputs

**`interest_expense`** = `5019779.0` — *var:interest-expense-3*

Definition: Total interest expense incurred during the period on all forms of debt financing, including short-term and long-term borrowings. Per the Encyclopedia of Financial Models (p. 560), this is the denominator in the interest coverage ratio, representing the fixed financial obligation the firm must cover from its operating earnings.

How used: Total interest expense incurred during the period on all forms of debt financing, including short-term and long-term borrowings. Per the Encyclopedia of Financial Models (p. 560), this is the denominator in the interest coverage ratio, representing the fixed financial obligation the firm must cover from its operating earnings.

- IS NOT `Not total debt service (which includes principal repayments in addition to interest)`: Not total debt service (which includes principal repayments in addition to interest)
- IS NOT `Not interest income (which is earned on investments, not paid on borrowings)`: Not interest income (which is earned on investments, not paid on borrowings)
- IS NOT `Not net interest expense (which nets interest income against interest expense)`: Not net interest expense (which nets interest income against interest expense)
- IS NOT `Not coupon rate (which is a percentage, not a dollar amount)`: Not coupon rate (which is a percentage, not a dollar amount)
- IS NOT `Not total fixed charges (which include lease payments and other fixed obligations)`: Not total fixed charges (which include lease payments and other fixed obligations)
- IS NOT `Not principal repayment (which is a balance sheet item, not an income statement expense)`: Not principal repayment (which is a balance sheet item, not an income statement expense)
- IS NOT `Not interest income (which is earned, not paid)`: Not interest income (which is earned, not paid)
- IS NOT `Not the coupon rate (which is a percentage, not a dollar amount)`: Not the coupon rate (which is a percentage, not a dollar amount)
- IS NOT `Not total debt service (which includes principal)`: Not total debt service (which includes principal)
- IS NOT `Not the interest rate (this is the dollar amount of interest)`: Not the interest rate (this is the dollar amount of interest)
- IS NOT `Not interest income`: Not interest income
- IS NOT `Not total debt service (which includes principal repayment)`: Not total debt service (which includes principal repayment)
- IS NOT `Not the interest rate itself (which is a rate, not a currency amount)`: Not the interest rate itself (which is a rate, not a currency amount)
- IS NOT `Not the interest rate on liabilities (this is a dollar amount, not a rate)`: Not the interest rate on liabilities (this is a dollar amount, not a rate)
- IS NOT `Not non-interest expense (such as salaries, occupancy costs)`: Not non-interest expense (such as salaries, occupancy costs)
- IS NOT `Not the present value of liability cash flows (this is a period flow, not a stock)`: Not the present value of liability cash flows (this is a period flow, not a stock)
- IS NOT `Not provision for loan losses`: Not provision for loan losses
- IS NOT `Not interest income (which is revenue from assets)`: Not interest income (which is revenue from assets)
- IS NOT `Not net interest income (which is income minus expense)`: Not net interest income (which is income minus expense)
- IS NOT `Not non-interest expense (operating costs, salaries, etc.)`: Not non-interest expense (operating costs, salaries, etc.)
- IS NOT `Not the FTP rate (which is an internal transfer price, not an actual expense)`: Not the FTP rate (which is an internal transfer price, not an actual expense)
- IS NOT `Not the coupon rate (which is a rate, not a dollar amount)`: Not the coupon rate (which is a rate, not a dollar amount)
- IS NOT `Not the cost of debt (k_d), which is a rate`: Not the cost of debt (k_d), which is a rate
- IS NOT `Not depreciation expense (a different tax-deductible item)`: Not depreciation expense (a different tax-deductible item)
- IS NOT `Not the total debt outstanding (principal amount)`: Not the total debt outstanding (principal amount)
- IS NOT `Not the total debt service (which includes principal repayment)`: Not the total debt service (which includes principal repayment)
- IS NOT `Not the interest income earned by the firm`: Not the interest income earned by the firm

**Output:** `-0.5291362428505318`
Interest coverage ratio

**Constraints (4):**

- [NEVER_STATED | hard] Interest coverage = EBIT / Interest Expense. A ratio of 1.0 means EBIT exactly covers interest; below 1.0 means the firm cannot cover interest from operating earnings.
- [NEVER_STATED | hard] Per the Encyclopedia of Financial Models (p. 560), the interest coverage ratio uses EBIT (not EBITDA or net income) as the measure of funds available to pay interest, because interest is paid before taxes and is itself a pre-interest expense.
- [NEVER_STATED | conditional_activation] This ratio is most meaningful for firms with outstanding debt. For firms with no debt (zero interest expense), the ratio is undefined. The fixed-charge coverage ratio extends this concept to include lease payments.
- [NEVER_STATED | soft] Credit rating agencies typically require minimum interest coverage ratios (e.g., >3x for investment grade). A ratio below 1.5x is generally considered distressed.

**Edge Cases (4):**

- If interest_expense is zero, division by zero occurs.
- If EBIT is negative, the ratio is negative, indicating the firm cannot cover interest from operations.
- If EBIT equals interest_expense, the ratio is exactly 1.0, meaning all operating earnings go to interest with nothing left for taxes or shareholders.
- Very small interest_expense with large EBIT produces extremely high ratios that may overstate creditworthiness if debt is being refinanced.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:interest_coverage:01`
   Identify required inputs: ebit, interest_expense.
1. **[applicability_check]** `rs:interest_coverage:02`
   Verify the following constraints before computing:
   - Interest coverage = EBIT / Interest Expense. A ratio of 1.0 means EBIT exactly covers interest; below 1.0 means the firm cannot cover interest from operating earnings.
   - Per the Encyclopedia of Financial Models (p. 560), the interest coverage ratio uses EBIT (not EBITDA or net income) as the measure of funds available to pay interest, because interest is paid before taxes and is itself a pre-interest expense.
   - This ratio is most meaningful for firms with outstanding debt. For firms with no debt (zero interest expense), the ratio is undefined. The fixed-charge coverage ratio extends this concept to include lease payments.
   - Credit rating agencies typically require minimum interest coverage ratios (e.g., >3x for investment grade). A ratio below 1.5x is generally considered distressed.
1. **[computation]** `rs:interest_coverage:03`
   Apply the formula: Interest coverage ratio.
1. **[validation]** `rs:interest_coverage:04`
   Validate the result against the following edge cases:
   - If interest_expense is zero, division by zero occurs.
   - If EBIT is negative, the ratio is negative, indicating the firm cannot cover interest from operations.
   - If EBIT equals interest_expense, the ratio is exactly 1.0, meaning all operating earnings go to interest with nothing left for taxes or shareholders.
   - Very small interest_expense with large EBIT produces extremely high ratios that may overstate creditworthiness if debt is being refinanced.
1. **[decision]** `rs:interest_coverage:05`
   Return the computed result: Interest coverage ratio.

---

### Step 6: Interest Coverage Ratio

`eq:interest-coverage-ratio`

> Computes the interest coverage ratio (ICR) as EBIT divided by interest expense, measuring a firm's or project's ability to meet its interest obligations from operating earnings, a key credit analysis and covenant metric in corporate and project finance.

**Formula:** Interest coverage ratio

**Use case:** Applied in Banking, consumer lending & project finance. This ratio applies to corporate entities or projects with debt financing. It is not applicable to equity-only financed entities. Some variants use EBITDA instead of EBIT in the numerator for a cash-flow-based coverage measure.

**Inputs:**

**`ebit`** = `-2656147.0` — *var:ebit-2*

Definition: Earnings Before Interest and Taxes (EBIT), representing operating profit from core business activities before deducting interest expense and income taxes. In the Altman Z-score, X3 = EBIT / Total Assets is the most significant discriminator, measuring the true productivity of the firm's assets independent of tax and leverage factors. Per the Encyclopedia of Financial Models (p. 547), EBIT is also known as operating earnings.

How used: Earnings Before Interest and Taxes, representing the firm's operating profit before deducting interest expense and income tax expense. EBIT is computed as revenue minus cost of goods sold minus operating expenses (excluding interest and taxes). It measures the cash flow available from operations to service debt interest. Per Fabozzi's profitability ratio framework, EBIT isolates operating performance from capital structure and tax effects.

- IS NOT `Not EBITDA (which adds back depreciation and amortization)`: Not EBITDA (which adds back depreciation and amortization)
- IS NOT `Not net income (which is after interest and taxes)`: Not net income (which is after interest and taxes)
- IS NOT `Not revenue (which is the top line before any expense deductions)`: Not revenue (which is the top line before any expense deductions)
- IS NOT `Not gross profit (which only deducts COGS)`: Not gross profit (which only deducts COGS)
- IS NOT `Not earnings before taxes (EBT, which has already deducted interest)`: Not earnings before taxes (EBT, which has already deducted interest)
- IS NOT `not EBITDA (which excludes D&A)`: not EBITDA (which excludes D&A)
- IS NOT `not net income (which is after interest and taxes)`: not net income (which is after interest and taxes)
- IS NOT `not EBT (earnings before taxes, which is after interest)`: not EBT (earnings before taxes, which is after interest)
- IS NOT `not revenue`: not revenue
- IS NOT `not EBITDA (which adds back depreciation and amortization)`: not EBITDA (which adds back depreciation and amortization)
- IS NOT `not revenue/sales`: not revenue/sales
- IS NOT `not NOPAT (which is EBIT after taxes)`: not NOPAT (which is EBIT after taxes)
- IS NOT `not EBT (which is after interest but before taxes)`: not EBT (which is after interest but before taxes)
- IS NOT `not revenue (which is before any cost deductions)`: not revenue (which is before any cost deductions)
- IS NOT `Not EBITDA (which adds back depreciation and amortization to EBIT)`: Not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `Not gross profit (which is revenue minus COGS only, before operating expenses)`: Not gross profit (which is revenue minus COGS only, before operating expenses)
- IS NOT `Not free cash flow (which adjusts for capital expenditures and working capital changes)`: Not free cash flow (which adjusts for capital expenditures and working capital changes)
- IS NOT `Not gross profit (which only deducts COGS from revenue, not operating expenses)`: Not gross profit (which only deducts COGS from revenue, not operating expenses)
- IS NOT `Not earnings before taxes (EBT), which has already deducted interest`: Not earnings before taxes (EBT), which has already deducted interest
- IS NOT `Not free cash flow`: Not free cash flow
- IS NOT `Not revenue or gross profit`: Not revenue or gross profit
- IS NOT `Not free cash flow (which accounts for capital expenditures and working capital changes)`: Not free cash flow (which accounts for capital expenditures and working capital changes)
- IS NOT `not the absolute change in EBIT (this is a percentage)`: not the absolute change in EBIT (this is a percentage)
- IS NOT `not the percentage change in net income (which includes interest and taxes)`: not the percentage change in net income (which includes interest and taxes)
- IS NOT `not the percentage change in EBITDA`: not the percentage change in EBITDA
- IS NOT `not the absolute change in EBIT (which is in currency units)`: not the absolute change in EBIT (which is in currency units)
- IS NOT `not the percentage change in EBITDA (which excludes depreciation)`: not the percentage change in EBITDA (which excludes depreciation)
- IS NOT `Not operating cash flow (which adjusts for non-cash items and working capital changes)`: Not operating cash flow (which adjusts for non-cash items and working capital changes)
- IS NOT `not EBITDA (which adds back depreciation and amortization to EBIT)`: not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `not net income (which deducts interest and taxes from EBIT)`: not net income (which deducts interest and taxes from EBIT)
- IS NOT `not gross profit (which only deducts COGS from revenue, not operating expenses)`: not gross profit (which only deducts COGS from revenue, not operating expenses)
- IS NOT `not earnings available to common shareholders (which further deducts preferred dividends from net income)`: not earnings available to common shareholders (which further deducts preferred dividends from net income)
- IS NOT `Not EBITDA (which also adds back depreciation and amortization)`: Not EBITDA (which also adds back depreciation and amortization)
- IS NOT `Not Net Income (which is after interest and taxes)`: Not Net Income (which is after interest and taxes)
- IS NOT `Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., tax-adjusted)`: Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., tax-adjusted)
- IS NOT `Not Gross Profit (which only deducts COGS from revenue)`: Not Gross Profit (which only deducts COGS from revenue)
- IS NOT `Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., after-tax operating profit)`: Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., after-tax operating profit)
- IS NOT `Not earnings before tax (EBT), which deducts interest but not taxes`: Not earnings before tax (EBT), which deducts interest but not taxes
- CONFUSABLE WITH `var:net-operating-income-2`: %ΔEBIT and net operating income appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:contribution-margin`: %ΔEBIT and contribution margin appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:contribution-margin-ratio`: %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:gross-profit`: %ΔEBIT and Gross Profit appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:ni`: %ΔEBIT and NI appear as outputs of equations that share inputs

**`interest_expense`** = `5019779.0` — *var:interest-expense-3*

Definition: Total interest expense incurred during the period on all forms of debt financing, including short-term and long-term borrowings. Per the Encyclopedia of Financial Models (p. 560), this is the denominator in the interest coverage ratio, representing the fixed financial obligation the firm must cover from its operating earnings.

How used: The total interest expense incurred by the firm during the period on all outstanding debt obligations, including bonds, term loans, revolving credit facilities, and any other interest-bearing liabilities. This is the periodic cost of borrowing reported on the income statement. It serves as the denominator in the ICR and must be strictly positive for a meaningful ratio.

- IS NOT `Not total debt service (which includes principal repayments in addition to interest)`: Not total debt service (which includes principal repayments in addition to interest)
- IS NOT `Not interest income (which is earned on investments, not paid on borrowings)`: Not interest income (which is earned on investments, not paid on borrowings)
- IS NOT `Not net interest expense (which nets interest income against interest expense)`: Not net interest expense (which nets interest income against interest expense)
- IS NOT `Not coupon rate (which is a percentage, not a dollar amount)`: Not coupon rate (which is a percentage, not a dollar amount)
- IS NOT `Not total fixed charges (which include lease payments and other fixed obligations)`: Not total fixed charges (which include lease payments and other fixed obligations)
- IS NOT `Not principal repayment (which is a balance sheet item, not an income statement expense)`: Not principal repayment (which is a balance sheet item, not an income statement expense)
- IS NOT `Not interest income (which is earned, not paid)`: Not interest income (which is earned, not paid)
- IS NOT `Not the coupon rate (which is a percentage, not a dollar amount)`: Not the coupon rate (which is a percentage, not a dollar amount)
- IS NOT `Not total debt service (which includes principal)`: Not total debt service (which includes principal)
- IS NOT `Not the interest rate (this is the dollar amount of interest)`: Not the interest rate (this is the dollar amount of interest)
- IS NOT `Not interest income`: Not interest income
- IS NOT `Not total debt service (which includes principal repayment)`: Not total debt service (which includes principal repayment)
- IS NOT `Not the interest rate itself (which is a rate, not a currency amount)`: Not the interest rate itself (which is a rate, not a currency amount)
- IS NOT `Not the interest rate on liabilities (this is a dollar amount, not a rate)`: Not the interest rate on liabilities (this is a dollar amount, not a rate)
- IS NOT `Not non-interest expense (such as salaries, occupancy costs)`: Not non-interest expense (such as salaries, occupancy costs)
- IS NOT `Not the present value of liability cash flows (this is a period flow, not a stock)`: Not the present value of liability cash flows (this is a period flow, not a stock)
- IS NOT `Not provision for loan losses`: Not provision for loan losses
- IS NOT `Not interest income (which is revenue from assets)`: Not interest income (which is revenue from assets)
- IS NOT `Not net interest income (which is income minus expense)`: Not net interest income (which is income minus expense)
- IS NOT `Not non-interest expense (operating costs, salaries, etc.)`: Not non-interest expense (operating costs, salaries, etc.)
- IS NOT `Not the FTP rate (which is an internal transfer price, not an actual expense)`: Not the FTP rate (which is an internal transfer price, not an actual expense)
- IS NOT `Not the coupon rate (which is a rate, not a dollar amount)`: Not the coupon rate (which is a rate, not a dollar amount)
- IS NOT `Not the cost of debt (k_d), which is a rate`: Not the cost of debt (k_d), which is a rate
- IS NOT `Not depreciation expense (a different tax-deductible item)`: Not depreciation expense (a different tax-deductible item)
- IS NOT `Not the total debt outstanding (principal amount)`: Not the total debt outstanding (principal amount)
- IS NOT `Not the total debt service (which includes principal repayment)`: Not the total debt service (which includes principal repayment)
- IS NOT `Not the interest income earned by the firm`: Not the interest income earned by the firm

**Output:** `-0.5291362428505318`
Interest coverage ratio

**Constraints (3):**

- [NEVER_STATED | soft] An ICR below 1.0 indicates the firm cannot cover its interest obligations from operating earnings. Lenders typically require ICR of at least 1.5x-3.0x as a loan covenant, depending on industry and credit quality.
- [NEVER_STATED | soft] This ratio applies to corporate entities or projects with debt financing. It is not applicable to equity-only financed entities. Some variants use EBITDA instead of EBIT in the numerator for a cash-flow-based coverage measure.
- [NEVER_STATED | hard] interest_expense must be strictly positive for a meaningful ratio. If the entity has no debt, the ratio is undefined.

**Edge Cases (4):**

- If interest_expense approaches zero, the ratio approaches positive or negative infinity depending on the sign of EBIT.
- If EBIT is zero, the ratio is zero, indicating no operating earnings to cover interest.
- If EBIT is negative, the ratio is negative, indicating operating losses that cannot cover any interest.
- If EBIT equals interest_expense, the ratio is exactly 1.0, indicating bare minimum coverage with no margin of safety.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:interest_coverage_ratio:01`
   Identify required inputs: ebit, interest_expense.
1. **[applicability_check]** `rs:interest_coverage_ratio:02`
   Verify the following constraints before computing:
   - An ICR below 1.0 indicates the firm cannot cover its interest obligations from operating earnings. Lenders typically require ICR of at least 1.5x-3.0x as a loan covenant, depending on industry and credit quality.
   - This ratio applies to corporate entities or projects with debt financing. It is not applicable to equity-only financed entities. Some variants use EBITDA instead of EBIT in the numerator for a cash-flow-based coverage measure.
   - interest_expense must be strictly positive for a meaningful ratio. If the entity has no debt, the ratio is undefined.
1. **[computation]** `rs:interest_coverage_ratio:03`
   Apply the formula: Interest coverage ratio.
1. **[validation]** `rs:interest_coverage_ratio:04`
   Validate the result against the following edge cases:
   - If interest_expense approaches zero, the ratio approaches positive or negative infinity depending on the sign of EBIT.
   - If EBIT is zero, the ratio is zero, indicating no operating earnings to cover interest.
   - If EBIT is negative, the ratio is negative, indicating operating losses that cannot cover any interest.
   - If EBIT equals interest_expense, the ratio is exactly 1.0, indicating bare minimum coverage with no margin of safety.
1. **[decision]** `rs:interest_coverage_ratio:05`
   Return the computed result: Interest coverage ratio.

---

### Step 7: Fcff

`eq:fcff`

> Computes Free Cash Flow to the Firm (FCFF), the cash flow available to all capital providers (debt and equity holders) after operating expenses, taxes, and reinvestment, using the formula FCFF = EBIT×(1−T) + D&A − Capex − ΔNWC, consistent with the Encyclopedia of Financial Models definition where OCF = NOPAT + Depreciation and FCF = OCF − Gross Investment in Operating Capital. FCFF = EBIT×(1−T) + D&A − Capex − ΔNWC. This is equivalent to NOPAT + D&A − Capex − ΔNWC = OCF − Gross Investment, per the Encyclopedia of Financial Models.

**Formula:** Free cash flow to firm

**Use case:** Applied in Corporate finance & capital budgeting. Feeds into: fcff_dcf_intrinsic_value. FCFF is the cash flow available to ALL capital providers (equity + debt). It is discounted at WACC to obtain firm value. This differs from FCFE which is available only to equity holders.

**Inputs:**

**`ebit`** = `-2656147.0` — *var:ebit-2*

Definition: Earnings Before Interest and Taxes (EBIT), representing operating profit from core business activities before deducting interest expense and income taxes. In the Altman Z-score, X3 = EBIT / Total Assets is the most significant discriminator, measuring the true productivity of the firm's assets independent of tax and leverage factors. Per the Encyclopedia of Financial Models (p. 547), EBIT is also known as operating earnings.

How used: Earnings Before Interest and Taxes — the firm's operating profit before deducting interest expense and income taxes. Per the Encyclopedia of Financial Models, NOPAT = EBIT × (1 − Tax rate), and EBIT is the starting point for computing operating cash flow. EBIT includes depreciation as an expense (i.e., it is after depreciation).

- IS NOT `Not EBITDA (which adds back depreciation and amortization)`: Not EBITDA (which adds back depreciation and amortization)
- IS NOT `Not net income (which is after interest and taxes)`: Not net income (which is after interest and taxes)
- IS NOT `Not revenue (which is the top line before any expense deductions)`: Not revenue (which is the top line before any expense deductions)
- IS NOT `Not gross profit (which only deducts COGS)`: Not gross profit (which only deducts COGS)
- IS NOT `Not earnings before taxes (EBT, which has already deducted interest)`: Not earnings before taxes (EBT, which has already deducted interest)
- IS NOT `not EBITDA (which excludes D&A)`: not EBITDA (which excludes D&A)
- IS NOT `not net income (which is after interest and taxes)`: not net income (which is after interest and taxes)
- IS NOT `not EBT (earnings before taxes, which is after interest)`: not EBT (earnings before taxes, which is after interest)
- IS NOT `not revenue`: not revenue
- IS NOT `not EBITDA (which adds back depreciation and amortization)`: not EBITDA (which adds back depreciation and amortization)
- IS NOT `not revenue/sales`: not revenue/sales
- IS NOT `not NOPAT (which is EBIT after taxes)`: not NOPAT (which is EBIT after taxes)
- IS NOT `not EBT (which is after interest but before taxes)`: not EBT (which is after interest but before taxes)
- IS NOT `not revenue (which is before any cost deductions)`: not revenue (which is before any cost deductions)
- IS NOT `Not EBITDA (which adds back depreciation and amortization to EBIT)`: Not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `Not gross profit (which is revenue minus COGS only, before operating expenses)`: Not gross profit (which is revenue minus COGS only, before operating expenses)
- IS NOT `Not free cash flow (which adjusts for capital expenditures and working capital changes)`: Not free cash flow (which adjusts for capital expenditures and working capital changes)
- IS NOT `Not gross profit (which only deducts COGS from revenue, not operating expenses)`: Not gross profit (which only deducts COGS from revenue, not operating expenses)
- IS NOT `Not earnings before taxes (EBT), which has already deducted interest`: Not earnings before taxes (EBT), which has already deducted interest
- IS NOT `Not free cash flow`: Not free cash flow
- IS NOT `Not revenue or gross profit`: Not revenue or gross profit
- IS NOT `Not free cash flow (which accounts for capital expenditures and working capital changes)`: Not free cash flow (which accounts for capital expenditures and working capital changes)
- IS NOT `not the absolute change in EBIT (this is a percentage)`: not the absolute change in EBIT (this is a percentage)
- IS NOT `not the percentage change in net income (which includes interest and taxes)`: not the percentage change in net income (which includes interest and taxes)
- IS NOT `not the percentage change in EBITDA`: not the percentage change in EBITDA
- IS NOT `not the absolute change in EBIT (which is in currency units)`: not the absolute change in EBIT (which is in currency units)
- IS NOT `not the percentage change in EBITDA (which excludes depreciation)`: not the percentage change in EBITDA (which excludes depreciation)
- IS NOT `Not operating cash flow (which adjusts for non-cash items and working capital changes)`: Not operating cash flow (which adjusts for non-cash items and working capital changes)
- IS NOT `not EBITDA (which adds back depreciation and amortization to EBIT)`: not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `not net income (which deducts interest and taxes from EBIT)`: not net income (which deducts interest and taxes from EBIT)
- IS NOT `not gross profit (which only deducts COGS from revenue, not operating expenses)`: not gross profit (which only deducts COGS from revenue, not operating expenses)
- IS NOT `not earnings available to common shareholders (which further deducts preferred dividends from net income)`: not earnings available to common shareholders (which further deducts preferred dividends from net income)
- IS NOT `Not EBITDA (which also adds back depreciation and amortization)`: Not EBITDA (which also adds back depreciation and amortization)
- IS NOT `Not Net Income (which is after interest and taxes)`: Not Net Income (which is after interest and taxes)
- IS NOT `Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., tax-adjusted)`: Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., tax-adjusted)
- IS NOT `Not Gross Profit (which only deducts COGS from revenue)`: Not Gross Profit (which only deducts COGS from revenue)
- IS NOT `Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., after-tax operating profit)`: Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., after-tax operating profit)
- IS NOT `Not earnings before tax (EBT), which deducts interest but not taxes`: Not earnings before tax (EBT), which deducts interest but not taxes
- CONFUSABLE WITH `var:net-operating-income-2`: %ΔEBIT and net operating income appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:contribution-margin`: %ΔEBIT and contribution margin appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:contribution-margin-ratio`: %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:gross-profit`: %ΔEBIT and Gross Profit appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:ni`: %ΔEBIT and NI appear as outputs of equations that share inputs

**`tax_rate`** = `0.4513` — *var:corporate-tax-rate-2*

Definition: Marginal corporate tax rate (T) applied to interest expense, reflecting the proportion of interest payments that are offset by tax savings. The after-tax cost of debt is lower than the pre-tax cost because interest is tax-deductible. This should be the marginal rate applicable to the next dollar of interest expense, not the average effective tax rate.

How used: The corporate marginal tax rate applied to EBIT to compute NOPAT (Net Operating Profit After Tax). Expressed as a decimal (e.g., 0.21 for 21%). Per the Encyclopedia of Financial Models, NOPAT = EBIT × (1 − Tax rate). This is the effective or marginal tax rate on operating income, not the statutory rate unless they coincide.

- IS NOT `not the effective tax rate (which may differ from marginal)`: not the effective tax rate (which may differ from marginal)
- IS NOT `not the personal tax rate of investors`: not the personal tax rate of investors
- IS NOT `not the tax rate on capital gains or dividends`: not the tax rate on capital gains or dividends
- IS NOT `not the effective tax rate on total income (which may differ from the marginal rate)`: not the effective tax rate on total income (which may differ from the marginal rate)
- IS NOT `not the personal income tax rate of bondholders`: not the personal income tax rate of bondholders
- IS NOT `not the tax rate on equity income or capital gains`: not the tax rate on equity income or capital gains
- IS NOT `not the personal income tax rate`: not the personal income tax rate
- IS NOT `not the effective tax rate on total income (which may differ due to interest deductibility)`: not the effective tax rate on total income (which may differ due to interest deductibility)
- IS NOT `not a tax credit or tax shield amount (it is a rate, not a dollar amount)`: not a tax credit or tax shield amount (it is a rate, not a dollar amount)
- IS NOT `not the effective tax rate on total income (which includes non-operating items)`: not the effective tax rate on total income (which includes non-operating items)
- IS NOT `not the tax shield from interest (which is interest × tax_rate)`: not the tax shield from interest (which is interest × tax_rate)
- IS NOT `not the tax shield on interest (that is excluded from FCFF by design)`: not the tax shield on interest (that is excluded from FCFF by design)
- IS NOT `not the effective tax rate on net income (which reflects interest tax shields)`: not the effective tax rate on net income (which reflects interest tax shields)
- IS NOT `not the capital gains tax rate`: not the capital gains tax rate
- IS NOT `not the personal tax rate`: not the personal tax rate
- IS NOT `not the effective tax rate on total income`: not the effective tax rate on total income
- IS NOT `not the tax rate on capital gains`: not the tax rate on capital gains
- IS NOT `not the effective tax rate on equity income`: not the effective tax rate on equity income
- IS NOT `Not the effective (average) tax rate, which may differ from the marginal rate`: Not the effective (average) tax rate, which may differ from the marginal rate
- IS NOT `Not the personal income tax rate of investors`: Not the personal income tax rate of investors
- IS NOT `Not the capital gains tax rate`: Not the capital gains tax rate
- IS NOT `Not the statutory tax rate if the firm faces a different marginal rate due to tax loss carryforwards`: Not the statutory tax rate if the firm faces a different marginal rate due to tax loss carryforwards
- IS NOT `Not the effective tax rate (which may differ due to deductions, credits, and timing differences)`: Not the effective tax rate (which may differ due to deductions, credits, and timing differences)
- IS NOT `Not the personal income tax rate of shareholders`: Not the personal income tax rate of shareholders
- IS NOT `Not the average tax rate`: Not the average tax rate
- IS NOT `Not the effective (average) tax rate`: Not the effective (average) tax rate
- IS NOT `Not the personal tax rate of equity investors`: Not the personal tax rate of equity investors
- IS NOT `Not the tax shield amount (which is Interest × T)`: Not the tax shield amount (which is Interest × T)
- IS NOT `Not the effective tax rate`: Not the effective tax rate
- IS NOT `Not the personal tax rate of investors`: Not the personal tax rate of investors
- IS NOT `Not the effective average tax rate (total taxes paid / pre-tax income), though it may approximate the marginal rate`: Not the effective average tax rate (total taxes paid / pre-tax income), though it may approximate the marginal rate
- IS NOT `Not the tax shield amount itself (which is R_d·D·T)`: Not the tax shield amount itself (which is R_d·D·T)
- IS NOT `Not the effective (average) tax rate (which may differ from the marginal rate due to deductions, credits, and loss carryforwards)`: Not the effective (average) tax rate (which may differ from the marginal rate due to deductions, credits, and loss carryforwards)
- IS NOT `Not the value-added tax (VAT) or sales tax rate`: Not the value-added tax (VAT) or sales tax rate

**`depreciation_amortization`** = `7858961.0` — *var:depreciation-and-amortization-2*

Definition: Total depreciation and amortization (D&A) expense for the period, representing the combined non-cash charges for the systematic allocation of the cost of tangible assets (depreciation) and intangible assets (amortization) over their useful lives. Per Fabozzi (Encyclopedia of Financial Models, pp. 534, 537-538), depreciation is the allocation of the cost of physical assets over their economic life, and amortization is the analogous treatment for intangible assets such as patents and trademarks.

How used: Total depreciation and amortization expense for the period, a non-cash charge added back because it was implicitly deducted in computing NOPAT (via EBIT) but does not represent a cash outflow. Per the Encyclopedia of Financial Models, 'depreciation is not a cash expense' and OCF = NOPAT + Depreciation.

- IS NOT `Not depreciation alone (this includes amortization of intangibles)`: Not depreciation alone (this includes amortization of intangibles)
- IS NOT `Not amortization alone (this includes depreciation of tangible assets)`: Not amortization alone (this includes depreciation of tangible assets)
- IS NOT `Not accumulated depreciation (which is a balance sheet contra-asset account)`: Not accumulated depreciation (which is a balance sheet contra-asset account)
- IS NOT `Not impairment charges (which are separate write-downs, not systematic allocation)`: Not impairment charges (which are separate write-downs, not systematic allocation)
- IS NOT `Not capital expenditures (which are cash outflows for asset acquisition)`: Not capital expenditures (which are cash outflows for asset acquisition)
- IS NOT `not accumulated depreciation (which is the cumulative balance sheet contra-asset account)`: not accumulated depreciation (which is the cumulative balance sheet contra-asset account)
- IS NOT `not capital expenditures (which are cash outflows for asset purchases)`: not capital expenditures (which are cash outflows for asset purchases)
- IS NOT `not impairment charges (which are separate write-downs, though sometimes grouped with D&A)`: not impairment charges (which are separate write-downs, though sometimes grouped with D&A)
- IS NOT `not depreciation alone without amortization`: not depreciation alone without amortization
- IS NOT `not capital expenditures (capex is the cash outflow; D&A is the non-cash accounting charge)`: not capital expenditures (capex is the cash outflow; D&A is the non-cash accounting charge)
- IS NOT `not impairment charges (unless included in the D&A line)`: not impairment charges (unless included in the D&A line)
- IS NOT `not depletion (unless combined)`: not depletion (unless combined)
- IS NOT `not accumulated depreciation (which is a balance sheet item)`: not accumulated depreciation (which is a balance sheet item)
- IS NOT `not capital expenditures`: not capital expenditures
- IS NOT `not impairment charges (though sometimes grouped together)`: not impairment charges (though sometimes grouped together)
- IS NOT `not capex (capex is the cash outflow; D&A is the accounting allocation)`: not capex (capex is the cash outflow; D&A is the accounting allocation)
- IS NOT `not amortization of debt (this is asset-related amortization)`: not amortization of debt (this is asset-related amortization)
- IS NOT `not accumulated depreciation`: not accumulated depreciation
- IS NOT `not amortization of debt (which is a financing activity)`: not amortization of debt (which is a financing activity)
- IS NOT `not capital expenditures (which is the actual cash outflow for assets)`: not capital expenditures (which is the actual cash outflow for assets)
- IS NOT `not impairment charges (which are separate non-cash write-downs)`: not impairment charges (which are separate non-cash write-downs)
- IS NOT `not depletion (though sometimes grouped together)`: not depletion (though sometimes grouped together)
- IS NOT `not accumulated depreciation (which is a balance sheet contra-asset)`: not accumulated depreciation (which is a balance sheet contra-asset)
- IS NOT `Not capital expenditures (which is the actual cash outflow for assets)`: Not capital expenditures (which is the actual cash outflow for assets)
- IS NOT `Not accumulated depreciation (which is the cumulative balance sheet amount)`: Not accumulated depreciation (which is the cumulative balance sheet amount)
- IS NOT `Not impairment charges (which are separate non-cash write-downs)`: Not impairment charges (which are separate non-cash write-downs)
- IS NOT `Not amortization of debt discount or premium`: Not amortization of debt discount or premium
- IS NOT `not capital expenditures (which is cash outflow for new assets)`: not capital expenditures (which is cash outflow for new assets)
- IS NOT `not accumulated depreciation (a balance sheet item)`: not accumulated depreciation (a balance sheet item)
- IS NOT `not capital expenditures (which are actual cash outflows for new assets)`: not capital expenditures (which are actual cash outflows for new assets)
- IS NOT `not accumulated depreciation (which is the cumulative balance sheet amount)`: not accumulated depreciation (which is the cumulative balance sheet amount)

**`capex`** = `7966510.0` — *var:capex*

Definition: Capital expenditures for the relevant period, representing cash spent on property, plant, equipment, and other long-lived assets. In credit analysis, this may be maintenance capex only or total capex depending on the covenant definition. Deducted from EBITDA to approximate cash flow available for debt service.

How used: Capital expenditures — the gross cash outflow for purchases of property, plant, and equipment (PP&E) and other long-lived operating assets during the period. Per the Encyclopedia of Financial Models, this is 'gross investment in property, plant, and equipment at cost' deducted from OCF to arrive at FCF because it represents cash reinvested in the business, not available for distribution to capital providers.

- IS NOT `not depreciation (which is a non-cash charge)`: not depreciation (which is a non-cash charge)
- IS NOT `not operating expenses (which are already deducted in EBITDA)`: not operating expenses (which are already deducted in EBITDA)
- IS NOT `not debt repayment`: not debt repayment
- IS NOT `not working capital investment`: not working capital investment
- IS NOT `Not depreciation (which is a non-cash charge)`: Not depreciation (which is a non-cash charge)
- IS NOT `Not working capital investment`: Not working capital investment
- IS NOT `Not debt repayment`: Not debt repayment
- IS NOT `Not acquisition spending (which is typically excluded)`: Not acquisition spending (which is typically excluded)
- IS NOT `not depreciation (which is a non-cash charge added back)`: not depreciation (which is a non-cash charge added back)
- IS NOT `not maintenance capex alone (includes growth capex unless separately specified)`: not maintenance capex alone (includes growth capex unless separately specified)
- IS NOT `not operating expenses (which are already deducted in net income)`: not operating expenses (which are already deducted in net income)
- IS NOT `not net capex (which is capex minus depreciation)`: not net capex (which is capex minus depreciation)
- IS NOT `not maintenance capex alone (includes growth capex)`: not maintenance capex alone (includes growth capex)
- IS NOT `not operating expenses (which are on the income statement)`: not operating expenses (which are on the income statement)
- IS NOT `not depreciation (D&A is the non-cash charge; capex is the actual cash outflow)`: not depreciation (D&A is the non-cash charge; capex is the actual cash outflow)
- IS NOT `not operating expenses (already reflected in EBIT)`: not operating expenses (already reflected in EBIT)
- IS NOT `not net capex (gross capex minus proceeds from asset sales, unless defined that way)`: not net capex (gross capex minus proceeds from asset sales, unless defined that way)
- IS NOT `not net capex (capex minus depreciation)`: not net capex (capex minus depreciation)
- IS NOT `not maintenance capex alone`: not maintenance capex alone
- IS NOT `not operating expenses on the income statement`: not operating expenses on the income statement
- IS NOT `not depreciation (which is a non-cash accounting charge)`: not depreciation (which is a non-cash accounting charge)
- IS NOT `not total investment (which may include acquisitions)`: not total investment (which may include acquisitions)
- IS NOT `not growth capex alone (typically includes maintenance capex)`: not growth capex alone (typically includes maintenance capex)
- IS NOT `not depreciation expense (which is a non-cash accounting charge)`: not depreciation expense (which is a non-cash accounting charge)
- IS NOT `not total investment including acquisitions`: not total investment including acquisitions
- IS NOT `not amortization of intangible assets`: not amortization of intangible assets
- IS NOT `Not Operating Expenses (which are period costs on the income statement)`: Not Operating Expenses (which are period costs on the income statement)
- IS NOT `Not Depreciation (which is the non-cash allocation of past capex over useful life)`: Not Depreciation (which is the non-cash allocation of past capex over useful life)
- IS NOT `Not Total Investing Cash Flows (which includes acquisitions, asset sales, and investment purchases)`: Not Total Investing Cash Flows (which includes acquisitions, asset sales, and investment purchases)
- IS NOT `Not Maintenance Capex alone (total capex includes both maintenance and growth capex)`: Not Maintenance Capex alone (total capex includes both maintenance and growth capex)
- IS NOT `Not depreciation (which is a non-cash expense reflecting past capital expenditures)`: Not depreciation (which is a non-cash expense reflecting past capital expenditures)
- IS NOT `Not net investment in operating capital (which is capex minus depreciation)`: Not net investment in operating capital (which is capex minus depreciation)
- IS NOT `Not total investing cash flows (which may include acquisitions, divestitures, and financial investments)`: Not total investing cash flows (which may include acquisitions, divestitures, and financial investments)
- IS NOT `Not maintenance capex alone (total capex includes both maintenance and growth capex)`: Not maintenance capex alone (total capex includes both maintenance and growth capex)
- IS NOT `Not changes in working capital (which are operating, not investing, cash flows)`: Not changes in working capital (which are operating, not investing, cash flows)
- IS NOT `not maintenance capex alone (includes both maintenance and growth capex)`: not maintenance capex alone (includes both maintenance and growth capex)
- IS NOT `not operating expenses (which are period costs)`: not operating expenses (which are period costs)
- IS NOT `not total investing cash flows (which may include acquisitions and asset sales)`: not total investing cash flows (which may include acquisitions and asset sales)
- IS NOT `Not depreciation (which is a non-cash allocation of past capex)`: Not depreciation (which is a non-cash allocation of past capex)
- IS NOT `Not maintenance capex alone (this includes both maintenance and growth capex)`: Not maintenance capex alone (this includes both maintenance and growth capex)
- IS NOT `Not operating expenses (which are period costs on the income statement)`: Not operating expenses (which are period costs on the income statement)
- IS NOT `Not total assets`: Not total assets
- IS NOT `not depreciation (which is the non-cash allocation of past capex)`: not depreciation (which is the non-cash allocation of past capex)
- IS NOT `not maintenance capex only (this is total capex including growth capex)`: not maintenance capex only (this is total capex including growth capex)
- IS NOT `not depreciation (which is a non-cash accounting allocation)`: not depreciation (which is a non-cash accounting allocation)
- IS NOT `not net investment (which is capex minus depreciation)`: not net investment (which is capex minus depreciation)
- IS NOT `not change in net operating assets (which also includes working capital changes)`: not change in net operating assets (which also includes working capital changes)

**`delta_nwc`** = `912741.0` — *var:change-in-net-working-capital*

Definition: The change in net working capital (NWC) over the period, defined as the increase in operating current assets (accounts receivable, inventory) minus the increase in operating current liabilities (accounts payable, accrued expenses). Per the Encyclopedia of Financial Models, this excludes cash, marketable securities, and notes payable/short-term borrowing. A positive value means the firm invested additional cash in working capital.

How used: The change in net working capital over the period, defined as the increase in operating current assets (A/R, inventory) minus the increase in operating current liabilities (A/P, accrued expenses). Per the Encyclopedia of Financial Models, this excludes cash, marketable securities, and notes payable. A positive value represents additional cash tied up in operations.

- IS NOT `not the level of net working capital (it is the change)`: not the level of net working capital (it is the change)
- IS NOT `not the change in total assets`: not the change in total assets
- IS NOT `not the change in cash (cash is typically excluded from NWC in this context)`: not the change in cash (cash is typically excluded from NWC in this context)
- IS NOT `not inclusive of cash and short-term debt (those are financing items)`: not inclusive of cash and short-term debt (those are financing items)
- IS NOT `not the change in total current assets minus total current liabilities`: not the change in total current assets minus total current liabilities
- IS NOT `not the absolute level of NWC`: not the absolute level of NWC
- IS NOT `not the change in total current assets alone`: not the change in total current assets alone
- IS NOT `not the change in cash balances`: not the change in cash balances
- IS NOT `not the level of NWC`: not the level of NWC
- IS NOT `not inclusive of cash and short-term debt`: not inclusive of cash and short-term debt
- IS NOT `not the level of net working capital (which is a balance sheet stock)`: not the level of net working capital (which is a balance sheet stock)
- IS NOT `not the change in cash (which is excluded from operating NWC)`: not the change in cash (which is excluded from operating NWC)
- IS NOT `not capex (which is a long-term investment)`: not capex (which is a long-term investment)
- IS NOT `Not the level of net working capital (which is the stock, not the flow)`: Not the level of net working capital (which is the stock, not the flow)
- IS NOT `Not the change in total assets`: Not the change in total assets
- IS NOT `Not the change in cash (which is excluded from operating NWC)`: Not the change in cash (which is excluded from operating NWC)
- IS NOT `Not capex (which is investment in long-term assets)`: Not capex (which is investment in long-term assets)
- IS NOT `not the level of net working capital (which is a balance sheet snapshot)`: not the level of net working capital (which is a balance sheet snapshot)
- IS NOT `not change in total current assets (must net out current liabilities)`: not change in total current assets (must net out current liabilities)
- IS NOT `not change in cash (cash is typically excluded from operating NWC)`: not change in cash (cash is typically excluded from operating NWC)
- IS NOT `not the level of net working capital (which is the balance, not the change)`: not the level of net working capital (which is the balance, not the change)
- IS NOT `not change in total current assets minus total current liabilities (which includes financial items)`: not change in total current assets minus total current liabilities (which includes financial items)
- IS NOT `not change in cash (which is excluded from operating NWC)`: not change in cash (which is excluded from operating NWC)

**Output:** `-2477717.8588999994`
Free cash flow to firm

**Constraints (4):**

- [NEVER_STATED | hard] FCFF = EBIT×(1−T) + D&A − Capex − ΔNWC. This is equivalent to NOPAT + D&A − Capex − ΔNWC = OCF − Gross Investment, per the Encyclopedia of Financial Models.
- [NEVER_STATED | hard] FCFF is the cash flow available to ALL capital providers (equity + debt). It is discounted at WACC to obtain firm value. This differs from FCFE which is available only to equity holders.
- [NEVER_STATED | hard] Interest expense is NOT deducted in FCFF because FCFF represents cash flows before financing decisions. The tax computation uses EBIT×(1−T), not (EBIT−Interest)×(1−T).
- [NEVER_STATED | hard] All inputs must be for the same fiscal period and on a consistent accounting basis.

**Edge Cases (4):**

- If capex = depreciation_amortization and delta_nwc = 0, FCFF = NOPAT = EBIT×(1−T), representing a steady-state firm with no net investment.
- If tax_rate = 0, FCFF = EBIT + D&A − Capex − ΔNWC (no tax effect).
- Negative FCFF indicates the firm requires external capital to fund operations and investment, which is common for high-growth firms per the Encyclopedia of Financial Models.
- If EBIT is negative and tax_rate > 0, the formula computes EBIT×(1−T) which increases the loss (makes it less negative), implicitly assuming the tax loss generates a tax benefit.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:fcff:01`
   Identify required inputs: ebit, tax_rate, depreciation_amortization, capex, delta_nwc.
1. **[applicability_check]** `rs:fcff:02`
   Verify the following constraints before computing:
   - FCFF = EBIT×(1−T) + D&A − Capex − ΔNWC. This is equivalent to NOPAT + D&A − Capex − ΔNWC = OCF − Gross Investment, per the Encyclopedia of Financial Models.
   - FCFF is the cash flow available to ALL capital providers (equity + debt). It is discounted at WACC to obtain firm value. This differs from FCFE which is available only to equity holders.
   - Interest expense is NOT deducted in FCFF because FCFF represents cash flows before financing decisions. The tax computation uses EBIT×(1−T), not (EBIT−Interest)×(1−T).
   - All inputs must be for the same fiscal period and on a consistent accounting basis.
1. **[computation]** `rs:fcff:03`
   Apply the formula: Free cash flow to firm.
1. **[validation]** `rs:fcff:04`
   Validate the result against the following edge cases:
   - If capex = depreciation_amortization and delta_nwc = 0, FCFF = NOPAT = EBIT×(1−T), representing a steady-state firm with no net investment.
   - If tax_rate = 0, FCFF = EBIT + D&A − Capex − ΔNWC (no tax effect).
   - Negative FCFF indicates the firm requires external capital to fund operations and investment, which is common for high-growth firms per the Encyclopedia of Financial Models.
   - If EBIT is negative and tax_rate > 0, the formula computes EBIT×(1−T) which increases the loss (makes it less negative), implicitly assuming the tax loss generates a tax benefit.
1. **[decision]** `rs:fcff:05`
   Return the computed result: Free cash flow to firm.

---

### Step 8: Altman Z Score

`eq:altman-z-score`

> Computes the Altman Z-score for predicting corporate bankruptcy using the original 1968 five-factor discriminant model: Z = 1.2×(Working Capital/Total Assets) + 1.4×(Retained Earnings/Total Assets) + 3.3×(EBIT/Total Assets) + 0.6×(Market Cap/Total Liabilities) + 1.0×(Revenue/Total Assets), applicable to publicly traded manufacturing firms. Z = 1.2*(Working Capital/Total Assets) + 1.4*(Retained Earnings/Total Assets) + 3.3*(EBIT/Total Assets) + 0.6*(Market Cap/Total Liabilities) + 1.0*(Revenue/Total Assets). The coefficients are derived from Altman's 1968 multiple discriminant analysis.

**Formula:** Altman Z-score: >2.99 safe zone, 1.81-2.99 grey zone, <1.81 distress zone

**Use case:** Applied in Accounting & financial statement analysis. The original Altman Z-score model was developed for publicly traded manufacturing companies. For private firms, the Z'-score replaces market cap with book value of equity. For non-manufacturing firms, the Z''-score omits the X5 (asset turnover) variable.

**Inputs:**

**`working_capital`** = `6362925.0` — *var:net-working-capital*

Definition: Net working capital, defined as current assets minus current liabilities. Per the Encyclopedia of Financial Models (p. 551), this represents the excess of short-term assets over short-term obligations. In the Altman Z-score, the ratio X1 = Working Capital / Total Assets measures the net liquid assets of the firm relative to total capitalization, serving as a proxy for short-term liquidity.

How used: Net working capital, defined as current assets minus current liabilities. Per the Encyclopedia of Financial Models (p. 551), this represents the excess of short-term assets over short-term obligations. In the Altman Z-score, the ratio X1 = Working Capital / Total Assets measures the net liquid assets of the firm relative to total capitalization, serving as a proxy for short-term liquidity.

- IS NOT `Not current assets alone (which does not subtract current liabilities)`: Not current assets alone (which does not subtract current liabilities)
- IS NOT `Not operating working capital (which excludes cash and short-term debt)`: Not operating working capital (which excludes cash and short-term debt)
- IS NOT `Not total assets (which is the denominator, not the numerator)`: Not total assets (which is the denominator, not the numerator)
- IS NOT `Not gross working capital (which is just current assets)`: Not gross working capital (which is just current assets)
- IS NOT `Not operating working capital (which may exclude cash and short-term debt)`: Not operating working capital (which may exclude cash and short-term debt)
- IS NOT `Not the current ratio (which is a ratio, not a dollar amount)`: Not the current ratio (which is a ratio, not a dollar amount)

**`total_assets`** = `3066121.0` — *var:total-assets-2*

Definition: Total assets as reported on the balance sheet, representing the sum of all current and non-current assets (both tangible and intangible) owned by the firm. This is the denominator for ratios X1, X2, X3, and X5 in the Altman Z-score, serving as the normalization factor for firm size. Per the Encyclopedia of Financial Models (p. 546-547), total assets appear on the balance sheet and include cash, receivables, inventory, property, plant, equipment, and intangible assets.

How used: Total assets as reported on the balance sheet, representing the sum of all current and non-current assets (both tangible and intangible) owned by the firm. This is the denominator for ratios X1, X2, X3, and X5 in the Altman Z-score, serving as the normalization factor for firm size. Per the Encyclopedia of Financial Models (p. 546-547), total assets appear on the balance sheet and include cash, receivables, inventory, property, plant, equipment, and intangible assets.

- IS NOT `Not total equity (which is assets minus liabilities)`: Not total equity (which is assets minus liabilities)
- IS NOT `Not total liabilities (which is the other side of the balance sheet equation)`: Not total liabilities (which is the other side of the balance sheet equation)
- IS NOT `Not net assets (which typically equals equity)`: Not net assets (which typically equals equity)
- IS NOT `Not average assets (this is a point-in-time balance sheet figure)`: Not average assets (this is a point-in-time balance sheet figure)
- IS NOT `Not net assets (total assets minus total liabilities, which equals equity)`: Not net assets (total assets minus total liabilities, which equals equity)
- IS NOT `Not total current assets only`: Not total current assets only
- IS NOT `Not fixed assets only (net plant and equipment)`: Not fixed assets only (net plant and equipment)
- IS NOT `Not average total assets (this is a point-in-time balance sheet figure)`: Not average total assets (this is a point-in-time balance sheet figure)
- IS NOT `Not risk-weighted assets (RWA), which apply risk weights to exposures`: Not risk-weighted assets (RWA), which apply risk weights to exposures
- IS NOT `Not total exposure measure used in the leverage ratio`: Not total exposure measure used in the leverage ratio
- IS NOT `Not net assets (total assets minus total liabilities)`: Not net assets (total assets minus total liabilities)
- IS NOT `Not unencumbered assets alone`: Not unencumbered assets alone
- IS NOT `Not risk-weighted assets (which apply regulatory risk weights to asset classes)`: Not risk-weighted assets (which apply regulatory risk weights to asset classes)
- IS NOT `Not total equity or total capital`: Not total equity or total capital
- IS NOT `Not off-balance-sheet exposure amounts`: Not off-balance-sheet exposure amounts
- IS NOT `Not net assets (which equals total assets minus total liabilities, i.e., equity)`: Not net assets (which equals total assets minus total liabilities, i.e., equity)
- IS NOT `Not total equity (which is the numerator in this ratio)`: Not total equity (which is the numerator in this ratio)
- IS NOT `Not tangible assets only (includes intangible assets and goodwill)`: Not tangible assets only (includes intangible assets and goodwill)
- IS NOT `Not current assets only (includes both current and non-current assets)`: Not current assets only (includes both current and non-current assets)
- IS NOT `Not total equity (which is the numerator, representing only the equity-financed portion of assets)`: Not total equity (which is the numerator, representing only the equity-financed portion of assets)
- IS NOT `Not fixed assets alone (which excludes current assets and intangibles)`: Not fixed assets alone (which excludes current assets and intangibles)
- IS NOT `Not total liabilities (which represents the debt-financed portion of assets)`: Not total liabilities (which represents the debt-financed portion of assets)
- IS NOT `not net asset value itself (NAV is the output)`: not net asset value itself (NAV is the output)
- IS NOT `not only unrealized investments (includes cash and other assets)`: not only unrealized investments (includes cash and other assets)
- IS NOT `not enterprise value`: not enterprise value
- IS NOT `not residual value alone`: not residual value alone
- IS NOT `Not the net asset value itself (NAV is the output of this function)`: Not the net asset value itself (NAV is the output of this function)
- IS NOT `Not just the unrealized portfolio value — includes cash and other assets`: Not just the unrealized portfolio value — includes cash and other assets
- IS NOT `Not the enterprise value of the fund's portfolio companies`: Not the enterprise value of the fund's portfolio companies
- IS NOT `Not cumulative distributions to LPs`: Not cumulative distributions to LPs

**`retained_earnings`** = `2537965.0` — *var:retained-earnings*

Definition: Cumulative retained earnings as reported on the balance sheet, representing the total accumulated net income that has been reinvested in the business rather than distributed as dividends since the firm's inception. In the Altman Z-score, X2 = Retained Earnings / Total Assets captures the cumulative profitability and age of the firm; younger firms tend to have lower retained earnings.

How used: Cumulative retained earnings as reported on the balance sheet, representing the total accumulated net income that has been reinvested in the business rather than distributed as dividends since the firm's inception. In the Altman Z-score, X2 = Retained Earnings / Total Assets captures the cumulative profitability and age of the firm; younger firms tend to have lower retained earnings.

- IS NOT `Not net income for the current period (which is a single-period flow, not cumulative)`: Not net income for the current period (which is a single-period flow, not cumulative)
- IS NOT `Not total shareholders' equity (which includes paid-in capital and other components)`: Not total shareholders' equity (which includes paid-in capital and other components)
- IS NOT `Not dividends paid (which reduces retained earnings)`: Not dividends paid (which reduces retained earnings)
- IS NOT `Not net income for the current period (which is a single-period flow measure)`: Not net income for the current period (which is a single-period flow measure)
- IS NOT `Not cash reserves (retained earnings are an equity account, not a cash balance)`: Not cash reserves (retained earnings are an equity account, not a cash balance)
- IS NOT `Not additional paid-in capital`: Not additional paid-in capital

**`ebit`** = `-2656147.0` — *var:ebit-2*

Definition: Earnings Before Interest and Taxes (EBIT), representing operating profit from core business activities before deducting interest expense and income taxes. In the Altman Z-score, X3 = EBIT / Total Assets is the most significant discriminator, measuring the true productivity of the firm's assets independent of tax and leverage factors. Per the Encyclopedia of Financial Models (p. 547), EBIT is also known as operating earnings.

How used: Earnings Before Interest and Taxes (EBIT), representing operating profit from core business activities before deducting interest expense and income taxes. In the Altman Z-score, X3 = EBIT / Total Assets is the most significant discriminator, measuring the true productivity of the firm's assets independent of tax and leverage factors. Per the Encyclopedia of Financial Models (p. 547), EBIT is also known as operating earnings.

- IS NOT `Not EBITDA (which adds back depreciation and amortization)`: Not EBITDA (which adds back depreciation and amortization)
- IS NOT `Not net income (which is after interest and taxes)`: Not net income (which is after interest and taxes)
- IS NOT `Not revenue (which is the top line before any expense deductions)`: Not revenue (which is the top line before any expense deductions)
- IS NOT `Not gross profit (which only deducts COGS)`: Not gross profit (which only deducts COGS)
- IS NOT `Not earnings before taxes (EBT, which has already deducted interest)`: Not earnings before taxes (EBT, which has already deducted interest)
- IS NOT `not EBITDA (which excludes D&A)`: not EBITDA (which excludes D&A)
- IS NOT `not net income (which is after interest and taxes)`: not net income (which is after interest and taxes)
- IS NOT `not EBT (earnings before taxes, which is after interest)`: not EBT (earnings before taxes, which is after interest)
- IS NOT `not revenue`: not revenue
- IS NOT `not EBITDA (which adds back depreciation and amortization)`: not EBITDA (which adds back depreciation and amortization)
- IS NOT `not revenue/sales`: not revenue/sales
- IS NOT `not NOPAT (which is EBIT after taxes)`: not NOPAT (which is EBIT after taxes)
- IS NOT `not EBT (which is after interest but before taxes)`: not EBT (which is after interest but before taxes)
- IS NOT `not revenue (which is before any cost deductions)`: not revenue (which is before any cost deductions)
- IS NOT `Not EBITDA (which adds back depreciation and amortization to EBIT)`: Not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `Not gross profit (which is revenue minus COGS only, before operating expenses)`: Not gross profit (which is revenue minus COGS only, before operating expenses)
- IS NOT `Not free cash flow (which adjusts for capital expenditures and working capital changes)`: Not free cash flow (which adjusts for capital expenditures and working capital changes)
- IS NOT `Not gross profit (which only deducts COGS from revenue, not operating expenses)`: Not gross profit (which only deducts COGS from revenue, not operating expenses)
- IS NOT `Not earnings before taxes (EBT), which has already deducted interest`: Not earnings before taxes (EBT), which has already deducted interest
- IS NOT `Not free cash flow`: Not free cash flow
- IS NOT `Not revenue or gross profit`: Not revenue or gross profit
- IS NOT `Not free cash flow (which accounts for capital expenditures and working capital changes)`: Not free cash flow (which accounts for capital expenditures and working capital changes)
- IS NOT `not the absolute change in EBIT (this is a percentage)`: not the absolute change in EBIT (this is a percentage)
- IS NOT `not the percentage change in net income (which includes interest and taxes)`: not the percentage change in net income (which includes interest and taxes)
- IS NOT `not the percentage change in EBITDA`: not the percentage change in EBITDA
- IS NOT `not the absolute change in EBIT (which is in currency units)`: not the absolute change in EBIT (which is in currency units)
- IS NOT `not the percentage change in EBITDA (which excludes depreciation)`: not the percentage change in EBITDA (which excludes depreciation)
- IS NOT `Not operating cash flow (which adjusts for non-cash items and working capital changes)`: Not operating cash flow (which adjusts for non-cash items and working capital changes)
- IS NOT `not EBITDA (which adds back depreciation and amortization to EBIT)`: not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `not net income (which deducts interest and taxes from EBIT)`: not net income (which deducts interest and taxes from EBIT)
- IS NOT `not gross profit (which only deducts COGS from revenue, not operating expenses)`: not gross profit (which only deducts COGS from revenue, not operating expenses)
- IS NOT `not earnings available to common shareholders (which further deducts preferred dividends from net income)`: not earnings available to common shareholders (which further deducts preferred dividends from net income)
- IS NOT `Not EBITDA (which also adds back depreciation and amortization)`: Not EBITDA (which also adds back depreciation and amortization)
- IS NOT `Not Net Income (which is after interest and taxes)`: Not Net Income (which is after interest and taxes)
- IS NOT `Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., tax-adjusted)`: Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., tax-adjusted)
- IS NOT `Not Gross Profit (which only deducts COGS from revenue)`: Not Gross Profit (which only deducts COGS from revenue)
- IS NOT `Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., after-tax operating profit)`: Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., after-tax operating profit)
- IS NOT `Not earnings before tax (EBT), which deducts interest but not taxes`: Not earnings before tax (EBT), which deducts interest but not taxes
- CONFUSABLE WITH `var:net-operating-income-2`: %ΔEBIT and net operating income appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:contribution-margin`: %ΔEBIT and contribution margin appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:contribution-margin-ratio`: %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:gross-profit`: %ΔEBIT and Gross Profit appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:ni`: %ΔEBIT and NI appear as outputs of equations that share inputs

**`market_cap`** = `189.93` — *var:market-capitalization-2*

Definition: Market capitalization, computed as the market price per share multiplied by the total number of shares outstanding. In the Altman Z-score, X4 = Market Cap / Total Liabilities uses the market value of equity (not book value) relative to total liabilities as a measure of how much the firm's assets can decline in value before liabilities exceed assets. This is the only market-based variable in the original Z-score model.

How used: Market capitalization, computed as the market price per share multiplied by the total number of shares outstanding. In the Altman Z-score, X4 = Market Cap / Total Liabilities uses the market value of equity (not book value) relative to total liabilities as a measure of how much the firm's assets can decline in value before liabilities exceed assets. This is the only market-based variable in the original Z-score model.

- IS NOT `Not book value of equity (which is the accounting value on the balance sheet)`: Not book value of equity (which is the accounting value on the balance sheet)
- IS NOT `Not enterprise value (which adds debt and subtracts cash from market cap)`: Not enterprise value (which adds debt and subtracts cash from market cap)
- IS NOT `Not total assets (which includes both equity and debt-financed assets)`: Not total assets (which includes both equity and debt-financed assets)
- IS NOT `Not book value of shareholders' equity (which is an accounting measure, not market-based)`: Not book value of shareholders' equity (which is an accounting measure, not market-based)
- IS NOT `Not total assets`: Not total assets
- IS NOT `Not market value of total capital (equity + debt)`: Not market value of total capital (equity + debt)
- IS NOT `Not enterprise value (which adds debt and subtracts cash)`: Not enterprise value (which adds debt and subtracts cash)
- IS NOT `Not book value of equity`: Not book value of equity
- IS NOT `Not share price alone (market cap = price × shares outstanding)`: Not share price alone (market cap = price × shares outstanding)
- IS NOT `Not free float market cap (unless specifically adjusted)`: Not free float market cap (unless specifically adjusted)
- IS NOT `not enterprise value (which adds debt and subtracts cash)`: not enterprise value (which adds debt and subtracts cash)
- IS NOT `not book value of equity`: not book value of equity
- IS NOT `not share price alone (must be multiplied by shares outstanding)`: not share price alone (must be multiplied by shares outstanding)
- IS NOT `not market value of total assets`: not market value of total assets
- IS NOT `Not revenue or sales`: Not revenue or sales
- IS NOT `Not share price alone (must be total market value)`: Not share price alone (must be total market value)
- IS NOT `not total assets`: not total assets
- IS NOT `not revenue`: not revenue
- IS NOT `not free cash flow itself`: not free cash flow itself
- IS NOT `Not price per share (which is market cap divided by shares outstanding)`: Not price per share (which is market cap divided by shares outstanding)
- IS NOT `Not book value of equity (which is an accounting measure)`: Not book value of equity (which is an accounting measure)

**`total_liabilities`** = `354822.0` — *var:total-liabilities-2*

Definition: Total liabilities as reported on the balance sheet, representing the sum of all current liabilities and long-term liabilities (debt and other obligations). In the Altman Z-score, total liabilities is the denominator of X4 = Market Cap / Total Liabilities, measuring the market value cushion of equity relative to total obligations. Per the Encyclopedia of Financial Models (p. 559), total liabilities include both short-term and long-term debt.

How used: Total liabilities as reported on the balance sheet, representing the sum of all current liabilities and long-term liabilities (debt and other obligations). In the Altman Z-score, total liabilities is the denominator of X4 = Market Cap / Total Liabilities, measuring the market value cushion of equity relative to total obligations. Per the Encyclopedia of Financial Models (p. 559), total liabilities include both short-term and long-term debt.

- IS NOT `Not total debt only (which excludes non-interest-bearing liabilities like accounts payable)`: Not total debt only (which excludes non-interest-bearing liabilities like accounts payable)
- IS NOT `Not current liabilities only (which excludes long-term obligations)`: Not current liabilities only (which excludes long-term obligations)
- IS NOT `Not total assets (which is assets, not liabilities)`: Not total assets (which is assets, not liabilities)
- IS NOT `Not total debt only (which may exclude non-debt liabilities like accounts payable and accrued expenses)`: Not total debt only (which may exclude non-debt liabilities like accounts payable and accrued expenses)
- IS NOT `Not current liabilities only`: Not current liabilities only
- IS NOT `Not long-term debt only`: Not long-term debt only
- IS NOT `Not total assets (which is assets, not obligations)`: Not total assets (which is assets, not obligations)

**`revenue`** = `6077934.0` — *var:total-revenue-2*

Definition: Total net sales or revenue for the period, representing the gross inflows from the firm's primary business activities. In the Altman Z-score, X5 = Revenue / Total Assets is the total asset turnover ratio, measuring the sales-generating ability of the firm's assets. Per the Encyclopedia of Financial Models (p. 558), total asset turnover indicates how many times during the year the value of total assets is generated in revenues.

How used: Total net sales or revenue for the period, representing the gross inflows from the firm's primary business activities. In the Altman Z-score, X5 = Revenue / Total Assets is the total asset turnover ratio, measuring the sales-generating ability of the firm's assets. Per the Encyclopedia of Financial Models (p. 558), total asset turnover indicates how many times during the year the value of total assets is generated in revenues.

- IS NOT `Not gross profit (which is revenue minus COGS)`: Not gross profit (which is revenue minus COGS)
- IS NOT `Not net income (which is after all expenses)`: Not net income (which is after all expenses)
- IS NOT `Not EBIT (which is revenue minus operating expenses)`: Not EBIT (which is revenue minus operating expenses)
- IS NOT `Not gross profit (which deducts COGS from revenue)`: Not gross profit (which deducts COGS from revenue)
- IS NOT `Not operating income`: Not operating income
- IS NOT `Not cash receipts (revenue is accrual-based)`: Not cash receipts (revenue is accrual-based)
- IS NOT `Not net income (which is the bottom line after all expenses)`: Not net income (which is the bottom line after all expenses)
- IS NOT `Not COGS (which is the cost side, not the revenue side)`: Not COGS (which is the cost side, not the revenue side)
- IS NOT `Not operating income or EBIT`: Not operating income or EBIT
- IS NOT `Not gross profit (which is revenue minus cost of goods sold)`: Not gross profit (which is revenue minus cost of goods sold)
- IS NOT `Not operating income or EBIT (which deducts operating expenses)`: Not operating income or EBIT (which deducts operating expenses)
- IS NOT `Not net income (which is after all expenses and taxes)`: Not net income (which is after all expenses and taxes)
- IS NOT `Not cash receipts from customers (which is a cash flow measure)`: Not cash receipts from customers (which is a cash flow measure)
- IS NOT `Not cash receipts from customers (a cash flow statement line item that may differ from accrual revenue)`: Not cash receipts from customers (a cash flow statement line item that may differ from accrual revenue)
- IS NOT `Not gross profit`: Not gross profit
- IS NOT `Not total assets`: Not total assets
- IS NOT `not total assets`: not total assets
- IS NOT `not gross profit`: not gross profit
- IS NOT `not operating cash flow itself`: not operating cash flow itself
- IS NOT `not total cash receipts from customers (which may differ from accrual-based revenue)`: not total cash receipts from customers (which may differ from accrual-based revenue)
- IS NOT `Not net income or profit (which is after all costs)`: Not net income or profit (which is after all costs)
- IS NOT `Not gross profit (which deducts COGS, including some fixed manufacturing costs)`: Not gross profit (which deducts COGS, including some fixed manufacturing costs)
- IS NOT `Not contribution margin itself`: Not contribution margin itself
- IS NOT `Not revenue per unit — this is total revenue`: Not revenue per unit — this is total revenue
- IS NOT `not gross profit (which has already deducted cost of goods sold)`: not gross profit (which has already deducted cost of goods sold)
- IS NOT `not net income (which deducts all costs including fixed costs and taxes)`: not net income (which deducts all costs including fixed costs and taxes)
- IS NOT `not EBITDA or operating income`: not EBITDA or operating income
- IS NOT `not revenue per unit (this is total revenue, not unit price)`: not revenue per unit (this is total revenue, not unit price)
- IS NOT `Not net income`: Not net income
- IS NOT `Not contribution margin`: Not contribution margin
- IS NOT `Not revenue per unit`: Not revenue per unit
- IS NOT `Not a different period's revenue than that used to compute contribution_margin`: Not a different period's revenue than that used to compute contribution_margin
- IS NOT `not net income or profit`: not net income or profit
- IS NOT `not revenue per unit`: not revenue per unit
- IS NOT `not the contribution margin itself`: not the contribution margin itself
- IS NOT `Not gross revenue before returns and allowances (net revenue is the standard input)`: Not gross revenue before returns and allowances (net revenue is the standard input)
- IS NOT `Not COGS (which is the cost side, used in DIO and DPO calculations instead)`: Not COGS (which is the cost side, used in DIO and DPO calculations instead)
- IS NOT `Not operating income (which is revenue minus operating expenses)`: Not operating income (which is revenue minus operating expenses)
- IS NOT `Not credit sales only (which would be theoretically ideal but is rarely separately disclosed)`: Not credit sales only (which would be theoretically ideal but is rarely separately disclosed)
- IS NOT `Not cost of goods sold (which is the cost of production, not the sales revenue)`: Not cost of goods sold (which is the cost of production, not the sales revenue)
- IS NOT `Not EBIT (which is revenue minus COGS and operating expenses)`: Not EBIT (which is revenue minus COGS and operating expenses)
- IS NOT `Not accounts receivable (which is the balance sheet item, not the income statement flow)`: Not accounts receivable (which is the balance sheet item, not the income statement flow)
- IS NOT `Not gross revenue before returns and allowances (unless the firm reports net revenue as revenue)`: Not gross revenue before returns and allowances (unless the firm reports net revenue as revenue)
- IS NOT `Not cash receipts (revenue is accrual-based, not cash-based)`: Not cash receipts (revenue is accrual-based, not cash-based)
- IS NOT `not gross profit (which is revenue minus COGS only)`: not gross profit (which is revenue minus COGS only)
- IS NOT `not net income (which is the bottom line after all expenses)`: not net income (which is the bottom line after all expenses)
- IS NOT `not operating income or EBIT (which is revenue minus operating expenses)`: not operating income or EBIT (which is revenue minus operating expenses)
- IS NOT `not cash receipts (revenue is recognized on an accrual basis, not necessarily when cash is received)`: not cash receipts (revenue is recognized on an accrual basis, not necessarily when cash is received)
- IS NOT `Not cash receipts from customers (which is a cash flow statement item)`: Not cash receipts from customers (which is a cash flow statement item)
- IS NOT `not gross profit (which is revenue minus cost of goods sold)`: not gross profit (which is revenue minus cost of goods sold)
- IS NOT `not net income (which is revenue minus all expenses)`: not net income (which is revenue minus all expenses)
- IS NOT `not operating income or EBIT`: not operating income or EBIT
- IS NOT `not total assets (a balance sheet item)`: not total assets (a balance sheet item)
- IS NOT `not EBITDA (which deducts operating expenses excluding D&A)`: not EBITDA (which deducts operating expenses excluding D&A)
- IS NOT `not gross profit (which deducts cost of goods sold)`: not gross profit (which deducts cost of goods sold)
- IS NOT `not net income`: not net income
- IS NOT `not operating income`: not operating income
- IS NOT `Not EBITDA (which deducts cost of goods sold and operating expenses from revenue)`: Not EBITDA (which deducts cost of goods sold and operating expenses from revenue)
- IS NOT `Not gross profit (which deducts only cost of goods sold)`: Not gross profit (which deducts only cost of goods sold)
- IS NOT `Not free cash flow`: Not free cash flow
- IS NOT `Not gross profit (revenue minus COGS)`: Not gross profit (revenue minus COGS)
- IS NOT `Not COGS (which is the cost side)`: Not COGS (which is the cost side)
- IS NOT `Not COGS (which is used in inventory and payables turnover ratios)`: Not COGS (which is used in inventory and payables turnover ratios)
- IS NOT `Not cash receipts from customers`: Not cash receipts from customers
- IS NOT `not free cash flow itself`: not free cash flow itself
- IS NOT `not operating cash flow`: not operating cash flow
- IS NOT `Not Gross Profit (which is revenue minus COGS)`: Not Gross Profit (which is revenue minus COGS)
- IS NOT `Not Operating Revenue only (should include all primary business revenue)`: Not Operating Revenue only (should include all primary business revenue)
- IS NOT `Not Cash Receipts (accrual-based measure)`: Not Cash Receipts (accrual-based measure)
- IS NOT `Not Total Income including non-operating items`: Not Total Income including non-operating items
- IS NOT `Not gross profit (which is the numerator of this ratio)`: Not gross profit (which is the numerator of this ratio)
- IS NOT `Not total income including non-operating items`: Not total income including non-operating items
- IS NOT `Not cash receipts`: Not cash receipts
- IS NOT `Not cost of goods sold`: Not cost of goods sold
- IS NOT `Not Gross Revenue (which is before returns and allowances)`: Not Gross Revenue (which is before returns and allowances)
- IS NOT `Not Operating Income (which is after deducting operating expenses)`: Not Operating Income (which is after deducting operating expenses)
- IS NOT `Not Total Income (which may include non-operating income like investment gains)`: Not Total Income (which may include non-operating income like investment gains)
- IS NOT `Not Cash Receipts (revenue is accrual-based, not cash-based)`: Not Cash Receipts (revenue is accrual-based, not cash-based)
- IS NOT `Not gross revenue before returns and allowances (unless already netted)`: Not gross revenue before returns and allowances (unless already netted)
- IS NOT `Not operating income (which deducts operating expenses from gross profit)`: Not operating income (which deducts operating expenses from gross profit)
- IS NOT `Not total income (which may include non-operating income such as investment gains)`: Not total income (which may include non-operating income such as investment gains)
- IS NOT `Not Operating Income (which is after operating expenses)`: Not Operating Income (which is after operating expenses)
- IS NOT `Not Cash Receipts (revenue is accrual-based)`: Not Cash Receipts (revenue is accrual-based)
- IS NOT `Not Total Income including other comprehensive income`: Not Total Income including other comprehensive income
- IS NOT `Not gross profit (which already deducts COGS from revenue)`: Not gross profit (which already deducts COGS from revenue)
- IS NOT `Not total income including other comprehensive income`: Not total income including other comprehensive income
- IS NOT `Not operating cash flow`: Not operating cash flow
- IS NOT `Not total income (which may include non-operating income)`: Not total income (which may include non-operating income)
- IS NOT `not gross profit (revenue minus COGS)`: not gross profit (revenue minus COGS)
- IS NOT `not total assets (balance sheet item used in return on assets)`: not total assets (balance sheet item used in return on assets)
- IS NOT `not shareholders' equity`: not shareholders' equity
- IS NOT `Not EBIT or EBITDA`: Not EBIT or EBITDA
- IS NOT `not total assets (used in return on assets, a balance sheet item)`: not total assets (used in return on assets, a balance sheet item)
- IS NOT `Not net income (which is revenue minus all expenses)`: Not net income (which is revenue minus all expenses)
- IS NOT `Not EBITDA or EBIT (which are intermediate profitability measures)`: Not EBITDA or EBIT (which are intermediate profitability measures)
- IS NOT `Not revenue per share (this is total firm-level revenue)`: Not revenue per share (this is total firm-level revenue)
- IS NOT `Not EBITDA or EBIT`: Not EBITDA or EBIT
- IS NOT `Not cost of goods sold (which is used for inventory turnover, not receivables turnover)`: Not cost of goods sold (which is used for inventory turnover, not receivables turnover)
- IS NOT `Not credit sales only (ideally only credit sales should be used, but total revenue is the common proxy)`: Not credit sales only (ideally only credit sales should be used, but total revenue is the common proxy)
- IS NOT `Not gross sales (before returns and allowances)`: Not gross sales (before returns and allowances)
- IS NOT `Not cost of goods sold (which is used in inventory turnover, not receivables turnover)`: Not cost of goods sold (which is used in inventory turnover, not receivables turnover)
- IS NOT `Not cash collections (which is the actual cash received, not accrual-based revenue)`: Not cash collections (which is the actual cash received, not accrual-based revenue)
- IS NOT `Not operating income or net income`: Not operating income or net income

**Output:** `2.7729807938144324`
Altman Z-score: >2.99 safe zone, 1.81-2.99 grey zone, <1.81 distress zone

**Constraints (4):**

- [NEVER_STATED | hard] Z = 1.2*(Working Capital/Total Assets) + 1.4*(Retained Earnings/Total Assets) + 3.3*(EBIT/Total Assets) + 0.6*(Market Cap/Total Liabilities) + 1.0*(Revenue/Total Assets). The coefficients are derived from Altman's 1968 multiple discriminant analysis.
- [NEVER_STATED | soft] The original Altman Z-score model was developed for publicly traded manufacturing companies. For private firms, the Z'-score replaces market cap with book value of equity. For non-manufacturing firms, the Z''-score omits the X5 (asset turnover) variable.
- [NEVER_STATED | soft] Z > 2.99 indicates the 'safe zone' (low bankruptcy probability); 1.81 ≤ Z ≤ 2.99 is the 'grey zone' (uncertain); Z < 1.81 is the 'distress zone' (high bankruptcy probability). These thresholds are from Altman's original 1968 study.
- [NEVER_STATED | hard] Total assets must equal total liabilities plus total shareholders' equity (accounting identity). Working capital = current assets − current liabilities. These balance sheet identities constrain the relationships among inputs.

**Edge Cases (5):**

- If total_assets is zero, division by zero occurs in X1, X2, X3, and X5.
- If total_liabilities is zero, division by zero occurs in X4.
- Negative working capital, negative retained earnings, and negative EBIT all reduce the Z-score toward the distress zone.
- Very high market_cap relative to total_liabilities can produce very high X4, potentially pushing Z above 2.99 even if other factors are weak.
- The X3 term (EBIT/Total Assets) has the largest coefficient (3.3), so operating losses have the most significant negative impact on the Z-score.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:altman_z_score:01`
   Identify required inputs: working_capital, total_assets, retained_earnings, ebit, market_cap, total_liabilities, revenue.
1. **[applicability_check]** `rs:altman_z_score:02`
   Verify the following constraints before computing:
   - Z = 1.2*(Working Capital/Total Assets) + 1.4*(Retained Earnings/Total Assets) + 3.3*(EBIT/Total Assets) + 0.6*(Market Cap/Total Liabilities) + 1.0*(Revenue/Total Assets). The coefficients are derived from Altman's 1968 multiple discriminant analysis.
   - The original Altman Z-score model was developed for publicly traded manufacturing companies. For private firms, the Z'-score replaces market cap with book value of equity. For non-manufacturing firms, the Z''-score omits the X5 (asset turnover) variable.
   - Z > 2.99 indicates the 'safe zone' (low bankruptcy probability); 1.81 ≤ Z ≤ 2.99 is the 'grey zone' (uncertain); Z < 1.81 is the 'distress zone' (high bankruptcy probability). These thresholds are from Altman's original 1968 study.
   - Total assets must equal total liabilities plus total shareholders' equity (accounting identity). Working capital = current assets − current liabilities. These balance sheet identities constrain the relationships among inputs.
1. **[computation]** `rs:altman_z_score:03`
   Apply the formula: Altman Z-score: >2.99 safe zone, 1.81-2.99 grey zone, <1.81 distress zone.
1. **[validation]** `rs:altman_z_score:04`
   Validate the result against the following edge cases:
   - If total_assets is zero, division by zero occurs in X1, X2, X3, and X5.
   - If total_liabilities is zero, division by zero occurs in X4.
   - Negative working capital, negative retained earnings, and negative EBIT all reduce the Z-score toward the distress zone.
   - Very high market_cap relative to total_liabilities can produce very high X4, potentially pushing Z above 2.99 even if other factors are weak.
   - The X3 term (EBIT/Total Assets) has the largest coefficient (3.3), so operating losses have the most significant negative impact on the Z-score.
1. **[decision]** `rs:altman_z_score:05`
   Return the computed result: Altman Z-score: >2.99 safe zone, 1.81-2.99 grey zone, <1.81 distress zone.

---

### Step 9: Return On Capital Employed Roce

`eq:return-on-capital-employed-roce`

> Computes Return on Capital Employed (ROCE) as EBIT divided by capital employed, measuring the pre-tax, pre-interest profitability per unit of long-term capital deployed, consistent with the CFA and Encyclopedia of Financial Models definition of return-on-investment ratios that use operating earnings relative to total capital base. Capital employed must be strictly positive for the ratio to be defined and economically meaningful.

**Formula:** Computed ROCE = EBIT / Capital Employed

**Use case:** Applied in Accounting & financial statement analysis. ROCE is most meaningful for non-financial companies; for banks and insurance companies, the concept of capital employed differs significantly as discussed in Copeland, Koller, and Murrin.

**Inputs:**

**`ebit`** = `-2656147.0` — *var:ebit-2*

Definition: Earnings Before Interest and Taxes (EBIT), representing operating profit from core business activities before deducting interest expense and income taxes. In the Altman Z-score, X3 = EBIT / Total Assets is the most significant discriminator, measuring the true productivity of the firm's assets independent of tax and leverage factors. Per the Encyclopedia of Financial Models (p. 547), EBIT is also known as operating earnings.

How used: Earnings Before Interest and Taxes (EBIT), also known as operating earnings or operating income. This is the profit generated from core business operations before deducting interest expense and income taxes. As defined in the Encyclopedia of Financial Models, EBIT is used in the basic earning power ratio (EBIT / Total Assets) and is the income statement line item that separates returns generated on total capital from returns attributable solely to equity capital.

- IS NOT `Not EBITDA (which adds back depreciation and amortization)`: Not EBITDA (which adds back depreciation and amortization)
- IS NOT `Not net income (which is after interest and taxes)`: Not net income (which is after interest and taxes)
- IS NOT `Not revenue (which is the top line before any expense deductions)`: Not revenue (which is the top line before any expense deductions)
- IS NOT `Not gross profit (which only deducts COGS)`: Not gross profit (which only deducts COGS)
- IS NOT `Not earnings before taxes (EBT, which has already deducted interest)`: Not earnings before taxes (EBT, which has already deducted interest)
- IS NOT `not EBITDA (which excludes D&A)`: not EBITDA (which excludes D&A)
- IS NOT `not net income (which is after interest and taxes)`: not net income (which is after interest and taxes)
- IS NOT `not EBT (earnings before taxes, which is after interest)`: not EBT (earnings before taxes, which is after interest)
- IS NOT `not revenue`: not revenue
- IS NOT `not EBITDA (which adds back depreciation and amortization)`: not EBITDA (which adds back depreciation and amortization)
- IS NOT `not revenue/sales`: not revenue/sales
- IS NOT `not NOPAT (which is EBIT after taxes)`: not NOPAT (which is EBIT after taxes)
- IS NOT `not EBT (which is after interest but before taxes)`: not EBT (which is after interest but before taxes)
- IS NOT `not revenue (which is before any cost deductions)`: not revenue (which is before any cost deductions)
- IS NOT `Not EBITDA (which adds back depreciation and amortization to EBIT)`: Not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `Not gross profit (which is revenue minus COGS only, before operating expenses)`: Not gross profit (which is revenue minus COGS only, before operating expenses)
- IS NOT `Not free cash flow (which adjusts for capital expenditures and working capital changes)`: Not free cash flow (which adjusts for capital expenditures and working capital changes)
- IS NOT `Not gross profit (which only deducts COGS from revenue, not operating expenses)`: Not gross profit (which only deducts COGS from revenue, not operating expenses)
- IS NOT `Not earnings before taxes (EBT), which has already deducted interest`: Not earnings before taxes (EBT), which has already deducted interest
- IS NOT `Not free cash flow`: Not free cash flow
- IS NOT `Not revenue or gross profit`: Not revenue or gross profit
- IS NOT `Not free cash flow (which accounts for capital expenditures and working capital changes)`: Not free cash flow (which accounts for capital expenditures and working capital changes)
- IS NOT `not the absolute change in EBIT (this is a percentage)`: not the absolute change in EBIT (this is a percentage)
- IS NOT `not the percentage change in net income (which includes interest and taxes)`: not the percentage change in net income (which includes interest and taxes)
- IS NOT `not the percentage change in EBITDA`: not the percentage change in EBITDA
- IS NOT `not the absolute change in EBIT (which is in currency units)`: not the absolute change in EBIT (which is in currency units)
- IS NOT `not the percentage change in EBITDA (which excludes depreciation)`: not the percentage change in EBITDA (which excludes depreciation)
- IS NOT `Not operating cash flow (which adjusts for non-cash items and working capital changes)`: Not operating cash flow (which adjusts for non-cash items and working capital changes)
- IS NOT `not EBITDA (which adds back depreciation and amortization to EBIT)`: not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `not net income (which deducts interest and taxes from EBIT)`: not net income (which deducts interest and taxes from EBIT)
- IS NOT `not gross profit (which only deducts COGS from revenue, not operating expenses)`: not gross profit (which only deducts COGS from revenue, not operating expenses)
- IS NOT `not earnings available to common shareholders (which further deducts preferred dividends from net income)`: not earnings available to common shareholders (which further deducts preferred dividends from net income)
- IS NOT `Not EBITDA (which also adds back depreciation and amortization)`: Not EBITDA (which also adds back depreciation and amortization)
- IS NOT `Not Net Income (which is after interest and taxes)`: Not Net Income (which is after interest and taxes)
- IS NOT `Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., tax-adjusted)`: Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., tax-adjusted)
- IS NOT `Not Gross Profit (which only deducts COGS from revenue)`: Not Gross Profit (which only deducts COGS from revenue)
- IS NOT `Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., after-tax operating profit)`: Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., after-tax operating profit)
- IS NOT `Not earnings before tax (EBT), which deducts interest but not taxes`: Not earnings before tax (EBT), which deducts interest but not taxes
- CONFUSABLE WITH `var:net-operating-income-2`: %ΔEBIT and net operating income appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:contribution-margin`: %ΔEBIT and contribution margin appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:contribution-margin-ratio`: %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:gross-profit`: %ΔEBIT and Gross Profit appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:ni`: %ΔEBIT and NI appear as outputs of equations that share inputs

**`capital_employed`** = `30254.0` — *var:capital-employed*

Definition: Capital Employed represents the total long-term capital invested in the business, typically computed as Total Assets minus Current Liabilities, or equivalently as Equity plus Long-term Debt. As referenced in the CFA curriculum's segment analysis (Exhibit 2 in the Bickchip example), capital employed equals total assets less non-interest-bearing liabilities, and is the denominator used to assess returns on capital by segment.

How used: Capital Employed represents the total long-term capital invested in the business, typically computed as Total Assets minus Current Liabilities, or equivalently as Equity plus Long-term Debt. As referenced in the CFA curriculum's segment analysis (Exhibit 2 in the Bickchip example), capital employed equals total assets less non-interest-bearing liabilities, and is the denominator used to assess returns on capital by segment.

- IS NOT `Not Total Assets (which includes assets funded by current liabilities)`: Not Total Assets (which includes assets funded by current liabilities)
- IS NOT `Not Invested Capital used in ROIC (which typically deducts excess cash and uses average values)`: Not Invested Capital used in ROIC (which typically deducts excess cash and uses average values)
- IS NOT `Not Total Equity alone (which excludes long-term debt)`: Not Total Equity alone (which excludes long-term debt)
- IS NOT `Not Enterprise Value (which is a market-based measure)`: Not Enterprise Value (which is a market-based measure)
- IS NOT `Not total assets (which includes current liabilities-funded assets)`: Not total assets (which includes current liabilities-funded assets)
- IS NOT `Not shareholders' equity alone (which excludes debt capital)`: Not shareholders' equity alone (which excludes debt capital)
- IS NOT `Not average invested capital (which is a period-average measure used in ROIC)`: Not average invested capital (which is a period-average measure used in ROIC)
- IS NOT `Not enterprise value (which uses market capitalization rather than book equity)`: Not enterprise value (which uses market capitalization rather than book equity)

**Output:** `-87.79490315330204`
Computed ROCE = EBIT / Capital Employed

**Constraints (4):**

- [NEVER_STATED | hard] EBIT is used rather than net income to provide a capital-structure-neutral and tax-neutral measure of operating profitability, enabling comparison across firms with different leverage and tax situations, as noted in the Encyclopedia of Financial Models discussion of basic earning power.
- [NEVER_STATED | hard] Capital employed must be strictly positive for the ratio to be defined and economically meaningful.
- [NEVER_STATED | soft] Capital employed is typically a point-in-time balance sheet figure or an average of beginning and ending period values; the function uses a single value, implying either a point-in-time or pre-averaged input.
- [NEVER_STATED | soft] ROCE is most meaningful for non-financial companies; for banks and insurance companies, the concept of capital employed differs significantly as discussed in Copeland, Koller, and Murrin.

**Edge Cases (4):**

- If capital_employed approaches zero from the positive side, ROCE approaches positive or negative infinity depending on the sign of EBIT.
- If EBIT is zero, ROCE is exactly zero regardless of capital employed.
- If EBIT is negative (operating loss), ROCE is negative, indicating the firm is destroying value on its capital base.
- If capital_employed is negative (current liabilities exceed total assets), the ratio is mathematically defined but economically misleading.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:return_on_capital_employed_roce:01`
   Identify required inputs: ebit, capital_employed.
1. **[applicability_check]** `rs:return_on_capital_employed_roce:02`
   Verify the following constraints before computing:
   - EBIT is used rather than net income to provide a capital-structure-neutral and tax-neutral measure of operating profitability, enabling comparison across firms with different leverage and tax situations, as noted in the Encyclopedia of Financial Models discussion of basic earning power.
   - Capital employed must be strictly positive for the ratio to be defined and economically meaningful.
   - Capital employed is typically a point-in-time balance sheet figure or an average of beginning and ending period values; the function uses a single value, implying either a point-in-time or pre-averaged input.
   - ROCE is most meaningful for non-financial companies; for banks and insurance companies, the concept of capital employed differs significantly as discussed in Copeland, Koller, and Murrin.
1. **[computation]** `rs:return_on_capital_employed_roce:03`
   Apply the formula: Computed ROCE = EBIT / Capital Employed.
1. **[validation]** `rs:return_on_capital_employed_roce:04`
   Validate the result against the following edge cases:
   - If capital_employed approaches zero from the positive side, ROCE approaches positive or negative infinity depending on the sign of EBIT.
   - If EBIT is zero, ROCE is exactly zero regardless of capital employed.
   - If EBIT is negative (operating loss), ROCE is negative, indicating the firm is destroying value on its capital base.
   - If capital_employed is negative (current liabilities exceed total assets), the ratio is mathematically defined but economically misleading.
1. **[decision]** `rs:return_on_capital_employed_roce:05`
   Return the computed result: Computed ROCE = EBIT / Capital Employed.

---

### Step 10: Free Cash Flow To Firm Fcff

`eq:free-cash-flow-to-firm-fcff`

> Computes free cash flow to the firm (FCFF), the cash flow available to all capital providers (debt, equity, preferred) after taxes, reinvestment in working capital, and capital expenditures, using the formula FCFF = EBIT×(1−T) + D&A − Capex − ΔNWC, consistent with the FCF definition in the Encyclopedia of Financial Models where FCF = NOPAT + Depreciation − Gross Investment in Operating Capital.

**Formula:** Free cash flow to firm

**Use case:** Applied in Corporate finance, valuation & capital budgeting. FCFF is the cash flow available to ALL capital providers (debt, equity, preferred). It is computed before any financing cash flows (interest, dividends, principal repayment). This distinguishes it from FCFE (free cash flow to equity).

**Inputs:**

**`ebit`** = `-2656147.0` — *var:ebit-2*

Definition: Earnings Before Interest and Taxes (EBIT), representing operating profit from core business activities before deducting interest expense and income taxes. In the Altman Z-score, X3 = EBIT / Total Assets is the most significant discriminator, measuring the true productivity of the firm's assets independent of tax and leverage factors. Per the Encyclopedia of Financial Models (p. 547), EBIT is also known as operating earnings.

How used: Earnings before interest and taxes (EBIT), representing the firm's operating profit before deducting interest expense and income taxes. Per the Encyclopedia of Financial Models (Table 4), EBIT is total operating revenue minus total operating costs including depreciation. NOPAT is derived as EBIT × (1 − Tax rate). This is the starting point for computing cash flows available to all capital providers.

- IS NOT `Not EBITDA (which adds back depreciation and amortization)`: Not EBITDA (which adds back depreciation and amortization)
- IS NOT `Not net income (which is after interest and taxes)`: Not net income (which is after interest and taxes)
- IS NOT `Not revenue (which is the top line before any expense deductions)`: Not revenue (which is the top line before any expense deductions)
- IS NOT `Not gross profit (which only deducts COGS)`: Not gross profit (which only deducts COGS)
- IS NOT `Not earnings before taxes (EBT, which has already deducted interest)`: Not earnings before taxes (EBT, which has already deducted interest)
- IS NOT `not EBITDA (which excludes D&A)`: not EBITDA (which excludes D&A)
- IS NOT `not net income (which is after interest and taxes)`: not net income (which is after interest and taxes)
- IS NOT `not EBT (earnings before taxes, which is after interest)`: not EBT (earnings before taxes, which is after interest)
- IS NOT `not revenue`: not revenue
- IS NOT `not EBITDA (which adds back depreciation and amortization)`: not EBITDA (which adds back depreciation and amortization)
- IS NOT `not revenue/sales`: not revenue/sales
- IS NOT `not NOPAT (which is EBIT after taxes)`: not NOPAT (which is EBIT after taxes)
- IS NOT `not EBT (which is after interest but before taxes)`: not EBT (which is after interest but before taxes)
- IS NOT `not revenue (which is before any cost deductions)`: not revenue (which is before any cost deductions)
- IS NOT `Not EBITDA (which adds back depreciation and amortization to EBIT)`: Not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `Not gross profit (which is revenue minus COGS only, before operating expenses)`: Not gross profit (which is revenue minus COGS only, before operating expenses)
- IS NOT `Not free cash flow (which adjusts for capital expenditures and working capital changes)`: Not free cash flow (which adjusts for capital expenditures and working capital changes)
- IS NOT `Not gross profit (which only deducts COGS from revenue, not operating expenses)`: Not gross profit (which only deducts COGS from revenue, not operating expenses)
- IS NOT `Not earnings before taxes (EBT), which has already deducted interest`: Not earnings before taxes (EBT), which has already deducted interest
- IS NOT `Not free cash flow`: Not free cash flow
- IS NOT `Not revenue or gross profit`: Not revenue or gross profit
- IS NOT `Not free cash flow (which accounts for capital expenditures and working capital changes)`: Not free cash flow (which accounts for capital expenditures and working capital changes)
- IS NOT `not the absolute change in EBIT (this is a percentage)`: not the absolute change in EBIT (this is a percentage)
- IS NOT `not the percentage change in net income (which includes interest and taxes)`: not the percentage change in net income (which includes interest and taxes)
- IS NOT `not the percentage change in EBITDA`: not the percentage change in EBITDA
- IS NOT `not the absolute change in EBIT (which is in currency units)`: not the absolute change in EBIT (which is in currency units)
- IS NOT `not the percentage change in EBITDA (which excludes depreciation)`: not the percentage change in EBITDA (which excludes depreciation)
- IS NOT `Not operating cash flow (which adjusts for non-cash items and working capital changes)`: Not operating cash flow (which adjusts for non-cash items and working capital changes)
- IS NOT `not EBITDA (which adds back depreciation and amortization to EBIT)`: not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `not net income (which deducts interest and taxes from EBIT)`: not net income (which deducts interest and taxes from EBIT)
- IS NOT `not gross profit (which only deducts COGS from revenue, not operating expenses)`: not gross profit (which only deducts COGS from revenue, not operating expenses)
- IS NOT `not earnings available to common shareholders (which further deducts preferred dividends from net income)`: not earnings available to common shareholders (which further deducts preferred dividends from net income)
- IS NOT `Not EBITDA (which also adds back depreciation and amortization)`: Not EBITDA (which also adds back depreciation and amortization)
- IS NOT `Not Net Income (which is after interest and taxes)`: Not Net Income (which is after interest and taxes)
- IS NOT `Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., tax-adjusted)`: Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., tax-adjusted)
- IS NOT `Not Gross Profit (which only deducts COGS from revenue)`: Not Gross Profit (which only deducts COGS from revenue)
- IS NOT `Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., after-tax operating profit)`: Not NOPAT (which is EBIT × (1 - Tax Rate), i.e., after-tax operating profit)
- IS NOT `Not earnings before tax (EBT), which deducts interest but not taxes`: Not earnings before tax (EBT), which deducts interest but not taxes
- CONFUSABLE WITH `var:net-operating-income-2`: %ΔEBIT and net operating income appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:contribution-margin`: %ΔEBIT and contribution margin appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:contribution-margin-ratio`: %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:gross-profit`: %ΔEBIT and Gross Profit appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:ni`: %ΔEBIT and NI appear as outputs of equations that share inputs

**`tax_rate`** = `0.4513` — *var:corporate-tax-rate-2*

Definition: Marginal corporate tax rate (T) applied to interest expense, reflecting the proportion of interest payments that are offset by tax savings. The after-tax cost of debt is lower than the pre-tax cost because interest is tax-deductible. This should be the marginal rate applicable to the next dollar of interest expense, not the average effective tax rate.

How used: Corporate marginal tax rate applied to EBIT to compute NOPAT (net operating profit after taxes). In the XYZ example (Encyclopedia of Financial Models, Table 4), a 40% tax rate was used: NOPAT = EBIT × (1 − 0.40). This rate represents the statutory or effective tax rate on operating income, not the tax rate on equity income.

- IS NOT `not the effective tax rate (which may differ from marginal)`: not the effective tax rate (which may differ from marginal)
- IS NOT `not the personal tax rate of investors`: not the personal tax rate of investors
- IS NOT `not the tax rate on capital gains or dividends`: not the tax rate on capital gains or dividends
- IS NOT `not the effective tax rate on total income (which may differ from the marginal rate)`: not the effective tax rate on total income (which may differ from the marginal rate)
- IS NOT `not the personal income tax rate of bondholders`: not the personal income tax rate of bondholders
- IS NOT `not the tax rate on equity income or capital gains`: not the tax rate on equity income or capital gains
- IS NOT `not the personal income tax rate`: not the personal income tax rate
- IS NOT `not the effective tax rate on total income (which may differ due to interest deductibility)`: not the effective tax rate on total income (which may differ due to interest deductibility)
- IS NOT `not a tax credit or tax shield amount (it is a rate, not a dollar amount)`: not a tax credit or tax shield amount (it is a rate, not a dollar amount)
- IS NOT `not the effective tax rate on total income (which includes non-operating items)`: not the effective tax rate on total income (which includes non-operating items)
- IS NOT `not the tax shield from interest (which is interest × tax_rate)`: not the tax shield from interest (which is interest × tax_rate)
- IS NOT `not the tax shield on interest (that is excluded from FCFF by design)`: not the tax shield on interest (that is excluded from FCFF by design)
- IS NOT `not the effective tax rate on net income (which reflects interest tax shields)`: not the effective tax rate on net income (which reflects interest tax shields)
- IS NOT `not the capital gains tax rate`: not the capital gains tax rate
- IS NOT `not the personal tax rate`: not the personal tax rate
- IS NOT `not the effective tax rate on total income`: not the effective tax rate on total income
- IS NOT `not the tax rate on capital gains`: not the tax rate on capital gains
- IS NOT `not the effective tax rate on equity income`: not the effective tax rate on equity income
- IS NOT `Not the effective (average) tax rate, which may differ from the marginal rate`: Not the effective (average) tax rate, which may differ from the marginal rate
- IS NOT `Not the personal income tax rate of investors`: Not the personal income tax rate of investors
- IS NOT `Not the capital gains tax rate`: Not the capital gains tax rate
- IS NOT `Not the statutory tax rate if the firm faces a different marginal rate due to tax loss carryforwards`: Not the statutory tax rate if the firm faces a different marginal rate due to tax loss carryforwards
- IS NOT `Not the effective tax rate (which may differ due to deductions, credits, and timing differences)`: Not the effective tax rate (which may differ due to deductions, credits, and timing differences)
- IS NOT `Not the personal income tax rate of shareholders`: Not the personal income tax rate of shareholders
- IS NOT `Not the average tax rate`: Not the average tax rate
- IS NOT `Not the effective (average) tax rate`: Not the effective (average) tax rate
- IS NOT `Not the personal tax rate of equity investors`: Not the personal tax rate of equity investors
- IS NOT `Not the tax shield amount (which is Interest × T)`: Not the tax shield amount (which is Interest × T)
- IS NOT `Not the effective tax rate`: Not the effective tax rate
- IS NOT `Not the personal tax rate of investors`: Not the personal tax rate of investors
- IS NOT `Not the effective average tax rate (total taxes paid / pre-tax income), though it may approximate the marginal rate`: Not the effective average tax rate (total taxes paid / pre-tax income), though it may approximate the marginal rate
- IS NOT `Not the tax shield amount itself (which is R_d·D·T)`: Not the tax shield amount itself (which is R_d·D·T)
- IS NOT `Not the effective (average) tax rate (which may differ from the marginal rate due to deductions, credits, and loss carryforwards)`: Not the effective (average) tax rate (which may differ from the marginal rate due to deductions, credits, and loss carryforwards)
- IS NOT `Not the value-added tax (VAT) or sales tax rate`: Not the value-added tax (VAT) or sales tax rate

**`depreciation_amortization`** = `7858961.0` — *var:depreciation-and-amortization-2*

Definition: Total depreciation and amortization (D&A) expense for the period, representing the combined non-cash charges for the systematic allocation of the cost of tangible assets (depreciation) and intangible assets (amortization) over their useful lives. Per Fabozzi (Encyclopedia of Financial Models, pp. 534, 537-538), depreciation is the allocation of the cost of physical assets over their economic life, and amortization is the analogous treatment for intangible assets such as patents and trademarks.

How used: Total depreciation and amortization expense for the period, a non-cash charge that was deducted in computing EBIT but must be added back to arrive at operating cash flow. Per the Encyclopedia of Financial Models (Table 1), 'Depreciation is a noncash expense, and therefore is added back to calculate cash flows.' This represents the accounting allocation of fixed and intangible asset costs over their useful lives.

- IS NOT `Not depreciation alone (this includes amortization of intangibles)`: Not depreciation alone (this includes amortization of intangibles)
- IS NOT `Not amortization alone (this includes depreciation of tangible assets)`: Not amortization alone (this includes depreciation of tangible assets)
- IS NOT `Not accumulated depreciation (which is a balance sheet contra-asset account)`: Not accumulated depreciation (which is a balance sheet contra-asset account)
- IS NOT `Not impairment charges (which are separate write-downs, not systematic allocation)`: Not impairment charges (which are separate write-downs, not systematic allocation)
- IS NOT `Not capital expenditures (which are cash outflows for asset acquisition)`: Not capital expenditures (which are cash outflows for asset acquisition)
- IS NOT `not accumulated depreciation (which is the cumulative balance sheet contra-asset account)`: not accumulated depreciation (which is the cumulative balance sheet contra-asset account)
- IS NOT `not capital expenditures (which are cash outflows for asset purchases)`: not capital expenditures (which are cash outflows for asset purchases)
- IS NOT `not impairment charges (which are separate write-downs, though sometimes grouped with D&A)`: not impairment charges (which are separate write-downs, though sometimes grouped with D&A)
- IS NOT `not depreciation alone without amortization`: not depreciation alone without amortization
- IS NOT `not capital expenditures (capex is the cash outflow; D&A is the non-cash accounting charge)`: not capital expenditures (capex is the cash outflow; D&A is the non-cash accounting charge)
- IS NOT `not impairment charges (unless included in the D&A line)`: not impairment charges (unless included in the D&A line)
- IS NOT `not depletion (unless combined)`: not depletion (unless combined)
- IS NOT `not accumulated depreciation (which is a balance sheet item)`: not accumulated depreciation (which is a balance sheet item)
- IS NOT `not capital expenditures`: not capital expenditures
- IS NOT `not impairment charges (though sometimes grouped together)`: not impairment charges (though sometimes grouped together)
- IS NOT `not capex (capex is the cash outflow; D&A is the accounting allocation)`: not capex (capex is the cash outflow; D&A is the accounting allocation)
- IS NOT `not amortization of debt (this is asset-related amortization)`: not amortization of debt (this is asset-related amortization)
- IS NOT `not accumulated depreciation`: not accumulated depreciation
- IS NOT `not amortization of debt (which is a financing activity)`: not amortization of debt (which is a financing activity)
- IS NOT `not capital expenditures (which is the actual cash outflow for assets)`: not capital expenditures (which is the actual cash outflow for assets)
- IS NOT `not impairment charges (which are separate non-cash write-downs)`: not impairment charges (which are separate non-cash write-downs)
- IS NOT `not depletion (though sometimes grouped together)`: not depletion (though sometimes grouped together)
- IS NOT `not accumulated depreciation (which is a balance sheet contra-asset)`: not accumulated depreciation (which is a balance sheet contra-asset)
- IS NOT `Not capital expenditures (which is the actual cash outflow for assets)`: Not capital expenditures (which is the actual cash outflow for assets)
- IS NOT `Not accumulated depreciation (which is the cumulative balance sheet amount)`: Not accumulated depreciation (which is the cumulative balance sheet amount)
- IS NOT `Not impairment charges (which are separate non-cash write-downs)`: Not impairment charges (which are separate non-cash write-downs)
- IS NOT `Not amortization of debt discount or premium`: Not amortization of debt discount or premium
- IS NOT `not capital expenditures (which is cash outflow for new assets)`: not capital expenditures (which is cash outflow for new assets)
- IS NOT `not accumulated depreciation (a balance sheet item)`: not accumulated depreciation (a balance sheet item)
- IS NOT `not capital expenditures (which are actual cash outflows for new assets)`: not capital expenditures (which are actual cash outflows for new assets)
- IS NOT `not accumulated depreciation (which is the cumulative balance sheet amount)`: not accumulated depreciation (which is the cumulative balance sheet amount)

**`capex`** = `7966510.0` — *var:capex*

Definition: Capital expenditures for the relevant period, representing cash spent on property, plant, equipment, and other long-lived assets. In credit analysis, this may be maintenance capex only or total capex depending on the covenant definition. Deducted from EBITDA to approximate cash flow available for debt service.

How used: Capital expenditures for the period, representing gross cash investment in property, plant, equipment, and other long-lived operating assets. Per the Encyclopedia of Financial Models (Table 1), this is 'Gross investment in property, plant, and equipment (PP&E), at cost' and represents cash that cannot be freely distributed to investors. This is the actual cash outflow for asset purchases, not the net investment figure.

- IS NOT `not depreciation (which is a non-cash charge)`: not depreciation (which is a non-cash charge)
- IS NOT `not operating expenses (which are already deducted in EBITDA)`: not operating expenses (which are already deducted in EBITDA)
- IS NOT `not debt repayment`: not debt repayment
- IS NOT `not working capital investment`: not working capital investment
- IS NOT `Not depreciation (which is a non-cash charge)`: Not depreciation (which is a non-cash charge)
- IS NOT `Not working capital investment`: Not working capital investment
- IS NOT `Not debt repayment`: Not debt repayment
- IS NOT `Not acquisition spending (which is typically excluded)`: Not acquisition spending (which is typically excluded)
- IS NOT `not depreciation (which is a non-cash charge added back)`: not depreciation (which is a non-cash charge added back)
- IS NOT `not maintenance capex alone (includes growth capex unless separately specified)`: not maintenance capex alone (includes growth capex unless separately specified)
- IS NOT `not operating expenses (which are already deducted in net income)`: not operating expenses (which are already deducted in net income)
- IS NOT `not net capex (which is capex minus depreciation)`: not net capex (which is capex minus depreciation)
- IS NOT `not maintenance capex alone (includes growth capex)`: not maintenance capex alone (includes growth capex)
- IS NOT `not operating expenses (which are on the income statement)`: not operating expenses (which are on the income statement)
- IS NOT `not depreciation (D&A is the non-cash charge; capex is the actual cash outflow)`: not depreciation (D&A is the non-cash charge; capex is the actual cash outflow)
- IS NOT `not operating expenses (already reflected in EBIT)`: not operating expenses (already reflected in EBIT)
- IS NOT `not net capex (gross capex minus proceeds from asset sales, unless defined that way)`: not net capex (gross capex minus proceeds from asset sales, unless defined that way)
- IS NOT `not net capex (capex minus depreciation)`: not net capex (capex minus depreciation)
- IS NOT `not maintenance capex alone`: not maintenance capex alone
- IS NOT `not operating expenses on the income statement`: not operating expenses on the income statement
- IS NOT `not depreciation (which is a non-cash accounting charge)`: not depreciation (which is a non-cash accounting charge)
- IS NOT `not total investment (which may include acquisitions)`: not total investment (which may include acquisitions)
- IS NOT `not growth capex alone (typically includes maintenance capex)`: not growth capex alone (typically includes maintenance capex)
- IS NOT `not depreciation expense (which is a non-cash accounting charge)`: not depreciation expense (which is a non-cash accounting charge)
- IS NOT `not total investment including acquisitions`: not total investment including acquisitions
- IS NOT `not amortization of intangible assets`: not amortization of intangible assets
- IS NOT `Not Operating Expenses (which are period costs on the income statement)`: Not Operating Expenses (which are period costs on the income statement)
- IS NOT `Not Depreciation (which is the non-cash allocation of past capex over useful life)`: Not Depreciation (which is the non-cash allocation of past capex over useful life)
- IS NOT `Not Total Investing Cash Flows (which includes acquisitions, asset sales, and investment purchases)`: Not Total Investing Cash Flows (which includes acquisitions, asset sales, and investment purchases)
- IS NOT `Not Maintenance Capex alone (total capex includes both maintenance and growth capex)`: Not Maintenance Capex alone (total capex includes both maintenance and growth capex)
- IS NOT `Not depreciation (which is a non-cash expense reflecting past capital expenditures)`: Not depreciation (which is a non-cash expense reflecting past capital expenditures)
- IS NOT `Not net investment in operating capital (which is capex minus depreciation)`: Not net investment in operating capital (which is capex minus depreciation)
- IS NOT `Not total investing cash flows (which may include acquisitions, divestitures, and financial investments)`: Not total investing cash flows (which may include acquisitions, divestitures, and financial investments)
- IS NOT `Not maintenance capex alone (total capex includes both maintenance and growth capex)`: Not maintenance capex alone (total capex includes both maintenance and growth capex)
- IS NOT `Not changes in working capital (which are operating, not investing, cash flows)`: Not changes in working capital (which are operating, not investing, cash flows)
- IS NOT `not maintenance capex alone (includes both maintenance and growth capex)`: not maintenance capex alone (includes both maintenance and growth capex)
- IS NOT `not operating expenses (which are period costs)`: not operating expenses (which are period costs)
- IS NOT `not total investing cash flows (which may include acquisitions and asset sales)`: not total investing cash flows (which may include acquisitions and asset sales)
- IS NOT `Not depreciation (which is a non-cash allocation of past capex)`: Not depreciation (which is a non-cash allocation of past capex)
- IS NOT `Not maintenance capex alone (this includes both maintenance and growth capex)`: Not maintenance capex alone (this includes both maintenance and growth capex)
- IS NOT `Not operating expenses (which are period costs on the income statement)`: Not operating expenses (which are period costs on the income statement)
- IS NOT `Not total assets`: Not total assets
- IS NOT `not depreciation (which is the non-cash allocation of past capex)`: not depreciation (which is the non-cash allocation of past capex)
- IS NOT `not maintenance capex only (this is total capex including growth capex)`: not maintenance capex only (this is total capex including growth capex)
- IS NOT `not depreciation (which is a non-cash accounting allocation)`: not depreciation (which is a non-cash accounting allocation)
- IS NOT `not net investment (which is capex minus depreciation)`: not net investment (which is capex minus depreciation)
- IS NOT `not change in net operating assets (which also includes working capital changes)`: not change in net operating assets (which also includes working capital changes)

**`delta_nwc`** = `912741.0` — *var:change-in-net-working-capital*

Definition: The change in net working capital (NWC) over the period, defined as the increase in operating current assets (accounts receivable, inventory) minus the increase in operating current liabilities (accounts payable, accrued expenses). Per the Encyclopedia of Financial Models, this excludes cash, marketable securities, and notes payable/short-term borrowing. A positive value means the firm invested additional cash in working capital.

How used: Change in net working capital over the period, defined as the increase in operating current assets (accounts receivable, inventories) minus the increase in operating current liabilities (accounts payable, accruals). Per the Encyclopedia of Financial Models, cash, marketable securities, and notes payable are excluded from NWC because they are financial rather than operating items. A positive delta_nwc represents a cash outflow (use of cash) that reduces free cash flow.

- IS NOT `not the level of net working capital (it is the change)`: not the level of net working capital (it is the change)
- IS NOT `not the change in total assets`: not the change in total assets
- IS NOT `not the change in cash (cash is typically excluded from NWC in this context)`: not the change in cash (cash is typically excluded from NWC in this context)
- IS NOT `not inclusive of cash and short-term debt (those are financing items)`: not inclusive of cash and short-term debt (those are financing items)
- IS NOT `not the change in total current assets minus total current liabilities`: not the change in total current assets minus total current liabilities
- IS NOT `not the absolute level of NWC`: not the absolute level of NWC
- IS NOT `not the change in total current assets alone`: not the change in total current assets alone
- IS NOT `not the change in cash balances`: not the change in cash balances
- IS NOT `not the level of NWC`: not the level of NWC
- IS NOT `not inclusive of cash and short-term debt`: not inclusive of cash and short-term debt
- IS NOT `not the level of net working capital (which is a balance sheet stock)`: not the level of net working capital (which is a balance sheet stock)
- IS NOT `not the change in cash (which is excluded from operating NWC)`: not the change in cash (which is excluded from operating NWC)
- IS NOT `not capex (which is a long-term investment)`: not capex (which is a long-term investment)
- IS NOT `Not the level of net working capital (which is the stock, not the flow)`: Not the level of net working capital (which is the stock, not the flow)
- IS NOT `Not the change in total assets`: Not the change in total assets
- IS NOT `Not the change in cash (which is excluded from operating NWC)`: Not the change in cash (which is excluded from operating NWC)
- IS NOT `Not capex (which is investment in long-term assets)`: Not capex (which is investment in long-term assets)
- IS NOT `not the level of net working capital (which is a balance sheet snapshot)`: not the level of net working capital (which is a balance sheet snapshot)
- IS NOT `not change in total current assets (must net out current liabilities)`: not change in total current assets (must net out current liabilities)
- IS NOT `not change in cash (cash is typically excluded from operating NWC)`: not change in cash (cash is typically excluded from operating NWC)
- IS NOT `not the level of net working capital (which is the balance, not the change)`: not the level of net working capital (which is the balance, not the change)
- IS NOT `not change in total current assets minus total current liabilities (which includes financial items)`: not change in total current assets minus total current liabilities (which includes financial items)
- IS NOT `not change in cash (which is excluded from operating NWC)`: not change in cash (which is excluded from operating NWC)

**Output:** `-2477717.8588999994`
Free cash flow to firm

**Constraints (4):**

- [NEVER_STATED | hard] The formula EBIT×(1−T) + D&A − Capex − ΔNWC is equivalent to NOPAT + D&A − Capex − ΔNWC, which equals OCF − Gross Investment. This matches the Encyclopedia of Financial Models definition: FCF = OCF − Gross investment in operating capital.
- [NEVER_STATED | hard] EBIT should be computed after depreciation (i.e., EBIT already reflects D&A as an expense). Adding D&A back converts NOPAT to an EBITDA-based cash flow before subtracting actual capital spending.
- [NEVER_STATED | hard] FCFF is the cash flow available to ALL capital providers (debt, equity, preferred). It is computed before any financing cash flows (interest, dividends, principal repayment). This distinguishes it from FCFE (free cash flow to equity).
- [NEVER_STATED | hard] Net working capital excludes cash, marketable securities, and notes payable per the Encyclopedia of Financial Models, as these are financial rather than operating items.

**Edge Cases (4):**

- FCFF can be negative when large capex or working capital investments exceed NOPAT + D&A, typical for high-growth firms (as in the XYZ example where FCF was -$18M in 20X9).
- If tax_rate is 0, NOPAT equals EBIT (no tax shield on debt either).
- If capex equals depreciation_amortization and delta_nwc is 0, FCFF equals NOPAT (maintenance capex only, no growth).
- If EBIT is negative and tax_rate > 0, the formula assumes the tax benefit of losses is realized (EBIT×(1−T) is less negative than EBIT).

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:free_cash_flow_to_firm_fcff:01`
   Identify required inputs: ebit, tax_rate, depreciation_amortization, capex, delta_nwc.
1. **[applicability_check]** `rs:free_cash_flow_to_firm_fcff:02`
   Verify the following constraints before computing:
   - The formula EBIT×(1−T) + D&A − Capex − ΔNWC is equivalent to NOPAT + D&A − Capex − ΔNWC, which equals OCF − Gross Investment. This matches the Encyclopedia of Financial Models definition: FCF = OCF − Gross investment in operating capital.
   - EBIT should be computed after depreciation (i.e., EBIT already reflects D&A as an expense). Adding D&A back converts NOPAT to an EBITDA-based cash flow before subtracting actual capital spending.
   - FCFF is the cash flow available to ALL capital providers (debt, equity, preferred). It is computed before any financing cash flows (interest, dividends, principal repayment). This distinguishes it from FCFE (free cash flow to equity).
   - Net working capital excludes cash, marketable securities, and notes payable per the Encyclopedia of Financial Models, as these are financial rather than operating items.
1. **[computation]** `rs:free_cash_flow_to_firm_fcff:03`
   Apply the formula: Free cash flow to firm.
1. **[validation]** `rs:free_cash_flow_to_firm_fcff:04`
   Validate the result against the following edge cases:
   - FCFF can be negative when large capex or working capital investments exceed NOPAT + D&A, typical for high-growth firms (as in the XYZ example where FCF was -$18M in 20X9).
   - If tax_rate is 0, NOPAT equals EBIT (no tax shield on debt either).
   - If capex equals depreciation_amortization and delta_nwc is 0, FCFF equals NOPAT (maintenance capex only, no growth).
   - If EBIT is negative and tax_rate > 0, the formula assumes the tax benefit of losses is realized (EBIT×(1−T) is less negative than EBIT).
1. **[decision]** `rs:free_cash_flow_to_firm_fcff:05`
   Return the computed result: Free cash flow to firm.

---

### Step 11: Financial Leverage

`eq:financial-leverage`

> Computes the Degree of Financial Leverage (DFL) as the ratio of the percentage change in earnings per share (EPS) to the percentage change in earnings before interest and taxes (EBIT), measuring the sensitivity of EPS to changes in operating income due to the firm's fixed financial obligations. DFL > 1 when the firm has debt (fixed interest charges amplify EBIT changes into larger EPS changes). DFL = 1 for an all-equity firm with no fixed financial charges.

**Formula:** Degree of financial leverage

**Use case:** Applied in Corporate finance, valuation & capital budgeting. Feeds into: combined_leverage.

**Inputs:**

**`pct_delta_eps`** = `0.4315` — *var:percentage-change-in-eps*

Definition: The percentage change in Earnings Per Share (EPS) over the same period as pct_delta_ebit, expressed as a decimal (e.g., 0.20 for a 20% increase). EPS is net income available to common shareholders divided by the number of common shares outstanding. This is the numerator in the DFL formula and captures the amplified effect of operating income changes on shareholder earnings due to fixed financial charges (interest).

How used: The percentage change in Earnings Per Share (EPS) over the same period as pct_delta_ebit, expressed as a decimal (e.g., 0.20 for a 20% increase). EPS is net income available to common shareholders divided by the number of common shares outstanding. This is the numerator in the DFL formula and captures the amplified effect of operating income changes on shareholder earnings due to fixed financial charges (interest).

- IS NOT `not the absolute change in EPS`: not the absolute change in EPS
- IS NOT `not the percentage change in net income (unless shares outstanding are constant)`: not the percentage change in net income (unless shares outstanding are constant)
- IS NOT `not the percentage change in EBIT`: not the percentage change in EBIT
- IS NOT `not EPS itself`: not EPS itself
- IS NOT `Not the absolute change in EPS (which is in currency per share)`: Not the absolute change in EPS (which is in currency per share)
- IS NOT `Not the percentage change in net income (unless share count is constant)`: Not the percentage change in net income (unless share count is constant)
- IS NOT `Not the percentage change in dividends per share`: Not the percentage change in dividends per share
- IS NOT `Not the percentage change in EBIT`: Not the percentage change in EBIT

**`pct_delta_ebit`** = `0.0657` — *var:percentage-change-in-ebit*

Definition: The percentage change in Earnings Before Interest and Taxes (EBIT) over a given period, expressed as a decimal (e.g., 0.10 for a 10% increase). EBIT is the firm's operating income before deducting interest expense and income taxes, as defined in the Encyclopedia of Financial Models. This is the denominator in the DFL formula and represents the change in operating earnings that drives the leveraged change in EPS.

How used: The percentage change in Earnings Before Interest and Taxes (EBIT) over a given period, expressed as a decimal (e.g., 0.10 for a 10% increase). EBIT is the firm's operating income before deducting interest expense and income taxes, as defined in the Encyclopedia of Financial Models. This is the denominator in the DFL formula and represents the change in operating earnings that drives the leveraged change in EPS.

- IS NOT `not the absolute change in EBIT (which is a currency amount)`: not the absolute change in EBIT (which is a currency amount)
- IS NOT `not the percentage change in revenue (which is the input to operating leverage)`: not the percentage change in revenue (which is the input to operating leverage)
- IS NOT `not the percentage change in net income (which reflects both operating and financial leverage)`: not the percentage change in net income (which reflects both operating and financial leverage)
- IS NOT `not EBIT itself`: not EBIT itself
- IS NOT `Not the absolute change in EBIT (which is in currency units)`: Not the absolute change in EBIT (which is in currency units)
- IS NOT `Not the percentage change in revenue/sales`: Not the percentage change in revenue/sales
- IS NOT `Not the percentage change in EBITDA (which adds back depreciation and amortization)`: Not the percentage change in EBITDA (which adds back depreciation and amortization)
- IS NOT `Not the percentage change in net income`: Not the percentage change in net income

**Output:** `6.567732115677321`
Degree of financial leverage

**Constraints (4):**

- [NEVER_STATED | soft] DFL > 1 when the firm has debt (fixed interest charges amplify EBIT changes into larger EPS changes). DFL = 1 for an all-equity firm with no fixed financial charges.
- [NEVER_STATED | hard] Both percentage changes must be measured over the same time period and from the same base level for the ratio to be meaningful.
- [NEVER_STATED | soft] The DFL formula assumes the firm has positive EBIT and positive EPS in the base period; otherwise the percentage changes and their ratio may be economically meaningless.
- [NEVER_STATED | soft] An alternative point-estimate DFL formula is EBIT / (EBIT - Interest), which avoids needing actual percentage changes. This function uses the empirical ratio approach instead.

**Edge Cases (4):**

- If pct_delta_ebit = 0, division by zero occurs.
- If pct_delta_eps = 0 while pct_delta_ebit ≠ 0, DFL = 0, which is unusual and may indicate offsetting effects.
- If both are negative, DFL is positive (leverage amplifies declines symmetrically).
- If signs differ, DFL is negative, which can occur near the financial break-even point where EBIT barely covers interest.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:financial_leverage:01`
   Identify required inputs: pct_delta_eps, pct_delta_ebit.
1. **[applicability_check]** `rs:financial_leverage:02`
   Verify the following constraints before computing:
   - DFL > 1 when the firm has debt (fixed interest charges amplify EBIT changes into larger EPS changes). DFL = 1 for an all-equity firm with no fixed financial charges.
   - Both percentage changes must be measured over the same time period and from the same base level for the ratio to be meaningful.
   - The DFL formula assumes the firm has positive EBIT and positive EPS in the base period; otherwise the percentage changes and their ratio may be economically meaningless.
   - An alternative point-estimate DFL formula is EBIT / (EBIT - Interest), which avoids needing actual percentage changes. This function uses the empirical ratio approach instead.
1. **[computation]** `rs:financial_leverage:03`
   Apply the formula: Degree of financial leverage.
1. **[validation]** `rs:financial_leverage:04`
   Validate the result against the following edge cases:
   - If pct_delta_ebit = 0, division by zero occurs.
   - If pct_delta_eps = 0 while pct_delta_ebit ≠ 0, DFL = 0, which is unusual and may indicate offsetting effects.
   - If both are negative, DFL is positive (leverage amplifies declines symmetrically).
   - If signs differ, DFL is negative, which can occur near the financial break-even point where EBIT barely covers interest.
1. **[decision]** `rs:financial_leverage:05`
   Return the computed result: Degree of financial leverage.

---

### Step 12: Equity Check Multiple Of Ebitda

`eq:equity-check-multiple-of-ebitda`

> Computes the equity check as a multiple of EBITDA in an LBO transaction, measuring how many turns of EBITDA the financial sponsor must contribute as equity to fund the acquisition, which is a key metric for assessing the sponsor's capital at risk relative to the target's earnings power. Equity Check Multiple = Equity / EBITDA. This is related to the entry multiple and leverage: Equity/EBITDA = Entry Multiple − Net Debt/EBITDA (approximately).

**Formula:** Equity / EBITDA

**Use case:** Applied in Private equity, venture capital & LBO. This metric is specific to leveraged buyout transactions and is used by PE sponsors and lenders to assess the equity cushion in the capital structure.

**Inputs:**

**`equity`** = `6490263.0` — *var:e*

Definition: Total shareholders' equity (also called stockholders' equity or book value of equity) of the firm, representing the residual interest in the assets after deducting all liabilities. Per Fabozzi (Encyclopedia of Financial Models, p. 535), shareholders' equity comprises par value, additional paid-in capital, retained earnings, less treasury stock, plus/minus accumulated other comprehensive income.

How used: The total equity investment (equity check) contributed by the financial sponsor to fund the LBO acquisition, representing the portion of the purchase price not financed by debt. This includes the sponsor's cash equity and may include management rollover equity. It is the numerator in the equity check / EBITDA ratio.

- IS NOT `Not market capitalization (which is share price times shares outstanding)`: Not market capitalization (which is share price times shares outstanding)
- IS NOT `Not retained earnings alone (which is one component of equity)`: Not retained earnings alone (which is one component of equity)
- IS NOT `Not common equity only if preferred equity exists (should include all equity)`: Not common equity only if preferred equity exists (should include all equity)
- IS NOT `Not total liabilities (which is the other side of the identity)`: Not total liabilities (which is the other side of the identity)
- IS NOT `Not book value per share (which divides equity by shares outstanding)`: Not book value per share (which divides equity by shares outstanding)
- IS NOT `not market capitalization (which is share price times shares outstanding, a market value)`: not market capitalization (which is share price times shares outstanding, a market value)
- IS NOT `not retained earnings alone (which is only one component of shareholders' equity)`: not retained earnings alone (which is only one component of shareholders' equity)
- IS NOT `not total assets (which equals liabilities plus equity)`: not total assets (which equals liabilities plus equity)
- IS NOT `not minority interest (which per Fabozzi is presented between liabilities and equity and is neither)`: not minority interest (which per Fabozzi is presented between liabilities and equity and is neither)
- IS NOT `Not market capitalization (market value of equity)`: Not market capitalization (market value of equity)
- IS NOT `Not retained earnings alone (one component of equity)`: Not retained earnings alone (one component of equity)
- IS NOT `Not total liabilities (the other component of the identity)`: Not total liabilities (the other component of the identity)
- IS NOT `Not tangible book value (which excludes intangible assets from equity)`: Not tangible book value (which excludes intangible assets from equity)
- IS NOT `Not enterprise value (which combines equity and debt market values)`: Not enterprise value (which combines equity and debt market values)
- IS NOT `not market capitalization (which is share price times shares outstanding)`: not market capitalization (which is share price times shares outstanding)
- IS NOT `not total assets (which is the output of this function)`: not total assets (which is the output of this function)
- IS NOT `not minority interest (which is classified separately per Fabozzi)`: not minority interest (which is classified separately per Fabozzi)
- IS NOT `Not market capitalization (which is share price × shares outstanding)`: Not market capitalization (which is share price × shares outstanding)
- IS NOT `Not total assets (equity is the residual after subtracting liabilities from assets)`: Not total assets (equity is the residual after subtracting liabilities from assets)
- IS NOT `Not retained earnings alone (which is only one component of total equity)`: Not retained earnings alone (which is only one component of total equity)
- IS NOT `Not debt (which is the numerator in this ratio)`: Not debt (which is the numerator in this ratio)
- IS NOT `Not market value of equity (market capitalization, which reflects investor perception rather than accounting book value)`: Not market value of equity (market capitalization, which reflects investor perception rather than accounting book value)
- IS NOT `Not total assets (which includes both debt-financed and equity-financed portions)`: Not total assets (which includes both debt-financed and equity-financed portions)
- IS NOT `Not debt (which represents obligations, not the residual ownership claim)`: Not debt (which represents obligations, not the residual ownership claim)
- IS NOT `not total enterprise value (which includes debt)`: not total enterprise value (which includes debt)
- IS NOT `not EBITDA (which is an earnings measure)`: not EBITDA (which is an earnings measure)
- IS NOT `not equity value at exit (which is the exit proceeds)`: not equity value at exit (which is the exit proceeds)
- IS NOT `not the leverage amount (debt portion of the capital structure)`: not the leverage amount (debt portion of the capital structure)
- IS NOT `Not the enterprise value (which is the total acquisition price)`: Not the enterprise value (which is the total acquisition price)
- IS NOT `Not the total debt used to finance the LBO`: Not the total debt used to finance the LBO
- IS NOT `Not the equity value at exit (which is the sponsor's proceeds upon sale)`: Not the equity value at exit (which is the sponsor's proceeds upon sale)
- IS NOT `Not the EBITDA of the target company`: Not the EBITDA of the target company
- IS NOT `Not the book value of equity on the target's balance sheet`: Not the book value of equity on the target's balance sheet
- IS NOT `not book value of equity`: not book value of equity
- IS NOT `not total equity including preferred stock`: not total equity including preferred stock
- IS NOT `not enterprise value`: not enterprise value
- IS NOT `not shareholders' equity on the balance sheet`: not shareholders' equity on the balance sheet
- IS NOT `not book value of equity (which is an accounting measure)`: not book value of equity (which is an accounting measure)
- IS NOT `not enterprise value (which includes debt)`: not enterprise value (which includes debt)
- IS NOT `not equity value per share (this is total equity)`: not equity value per share (this is total equity)
- IS NOT `not retained earnings`: not retained earnings
- IS NOT `Not the total property value or purchase price (which includes both debt and equity)`: Not the total property value or purchase price (which includes both debt and equity)
- IS NOT `Not the current equity (market value minus outstanding loan balance), which changes over time`: Not the current equity (market value minus outstanding loan balance), which changes over time
- IS NOT `Not book equity or accounting equity`: Not book equity or accounting equity
- IS NOT `Not the mortgage balance`: Not the mortgage balance
- IS NOT `Not the current market equity (which would reflect appreciation/depreciation)`: Not the current market equity (which would reflect appreciation/depreciation)
- IS NOT `Not book equity on a balance sheet (which may differ from cash invested)`: Not book equity on a balance sheet (which may differ from cash invested)
- IS NOT `Not the mortgage balance (which is the debt portion)`: Not the mortgage balance (which is the debt portion)
- IS NOT `not book equity or shareholders' equity from the balance sheet`: not book equity or shareholders' equity from the balance sheet
- IS NOT `not the equity volatility`: not the equity volatility
- IS NOT `not the asset value minus debt (though related in equilibrium)`: not the asset value minus debt (though related in equilibrium)
- IS NOT `not the equity tranche in a CDO`: not the equity tranche in a CDO
- IS NOT `not the book value of equity from the balance sheet`: not the book value of equity from the balance sheet
- IS NOT `not the firm's total asset value`: not the firm's total asset value
- IS NOT `not the share price alone (it is price × shares outstanding)`: not the share price alone (it is price × shares outstanding)
- IS NOT `Not book value of equity (shareholders' equity on the balance sheet)`: Not book value of equity (shareholders' equity on the balance sheet)
- IS NOT `Not the market value of debt`: Not the market value of debt
- IS NOT `Not total firm value (equity + debt)`: Not total firm value (equity + debt)
- IS NOT `Not the equity beta (levered_beta)`: Not the equity beta (levered_beta)
- IS NOT `Not the book value of equity (shareholders' equity on the balance sheet)`: Not the book value of equity (shareholders' equity on the balance sheet)
- IS NOT `Not the enterprise value (which includes debt)`: Not the enterprise value (which includes debt)
- IS NOT `Not the par value of shares`: Not the par value of shares
- IS NOT `Not retained earnings`: Not retained earnings

**`ebitda_val`** = `11868208.0` — *var:ebitda*

Definition: Earnings Before Interest, Taxes, Depreciation, and Amortization for the relevant period. This is the primary measure of operating cash generation capacity used in leveraged finance credit analysis. It should be the cash EBITDA figure, potentially adjusted for non-recurring items per the credit agreement definition.

How used: The EBITDA (Earnings Before Interest, Taxes, Depreciation, and Amortization) of the target company, typically the LTM or entry EBITDA used in the LBO transaction. This serves as the denominator to express the sponsor's equity contribution as a multiple of the target's earnings, providing a standardized measure of equity intensity.

- IS NOT `not EBIT (which deducts depreciation and amortization)`: not EBIT (which deducts depreciation and amortization)
- IS NOT `not net income`: not net income
- IS NOT `not free cash flow (which deducts capex and other items)`: not free cash flow (which deducts capex and other items)
- IS NOT `not revenue`: not revenue
- IS NOT `Not EBIT (which deducts D&A)`: Not EBIT (which deducts D&A)
- IS NOT `Not net income`: Not net income
- IS NOT `Not free cash flow (which deducts capex and interest)`: Not free cash flow (which deducts capex and interest)
- IS NOT `Not revenue`: Not revenue
- IS NOT `Not EBIT (which does not add back depreciation and amortization)`: Not EBIT (which does not add back depreciation and amortization)
- IS NOT `Not operating cash flow (which includes working capital changes)`: Not operating cash flow (which includes working capital changes)
- IS NOT `Not net income (which is after interest, taxes, depreciation, and amortization)`: Not net income (which is after interest, taxes, depreciation, and amortization)
- IS NOT `Not gross profit (which only deducts cost of goods sold from revenue)`: Not gross profit (which only deducts cost of goods sold from revenue)
- IS NOT `not EBIT (which does not add back depreciation and amortization)`: not EBIT (which does not add back depreciation and amortization)
- IS NOT `not net income (which is after interest, taxes, depreciation, and amortization)`: not net income (which is after interest, taxes, depreciation, and amortization)
- IS NOT `not cash flow from operations (which includes working capital changes)`: not cash flow from operations (which includes working capital changes)
- IS NOT `not free cash flow (which deducts capital expenditures)`: not free cash flow (which deducts capital expenditures)
- IS NOT `not the equity investment amount (which is the numerator)`: not the equity investment amount (which is the numerator)
- IS NOT `not EBIT (which excludes D&A addback)`: not EBIT (which excludes D&A addback)
- IS NOT `not free cash flow`: not free cash flow
- IS NOT `not enterprise value`: not enterprise value
- IS NOT `Not the equity contribution (which is the numerator)`: Not the equity contribution (which is the numerator)
- IS NOT `Not the enterprise value (which is EBITDA × entry multiple)`: Not the enterprise value (which is EBITDA × entry multiple)
- IS NOT `Not EBIT (which excludes D&A)`: Not EBIT (which excludes D&A)
- IS NOT `Not free cash flow or net income`: Not free cash flow or net income
- IS NOT `not EBIT (which subtracts depreciation and amortization)`: not EBIT (which subtracts depreciation and amortization)
- IS NOT `not net income (which is after interest, taxes, D&A)`: not net income (which is after interest, taxes, D&A)
- IS NOT `not operating cash flow (which includes working capital changes)`: not operating cash flow (which includes working capital changes)
- IS NOT `not revenue/sales`: not revenue/sales
- IS NOT `Not EBIT (which subtracts depreciation and amortization from EBITDA)`: Not EBIT (which subtracts depreciation and amortization from EBITDA)
- IS NOT `Not net income (which is after interest, taxes, and all non-cash charges)`: Not net income (which is after interest, taxes, and all non-cash charges)
- IS NOT `Not free cash flow (which deducts capital expenditures and changes in working capital)`: Not free cash flow (which deducts capital expenditures and changes in working capital)
- IS NOT `Not revenue/sales (which is the top line before any expenses)`: Not revenue/sales (which is the top line before any expenses)
- IS NOT `not net income (which is after interest and taxes)`: not net income (which is after interest and taxes)
- IS NOT `not free cash flow (which already deducts capex and taxes)`: not free cash flow (which already deducts capex and taxes)
- IS NOT `not adjusted EBITDA (which may include add-backs for non-recurring items)`: not adjusted EBITDA (which may include add-backs for non-recurring items)
- IS NOT `not net income (which is after interest, taxes, and all charges)`: not net income (which is after interest, taxes, and all charges)
- CONFUSABLE WITH `var:fcff`: EBITDA and FCFF appear as outputs of equations that share inputs

**Output:** `0.5468612447641632`
Equity / EBITDA

**Constraints (4):**

- [NEVER_STATED | hard] Equity Check Multiple = Equity / EBITDA. This is related to the entry multiple and leverage: Equity/EBITDA = Entry Multiple − Net Debt/EBITDA (approximately).
- [NEVER_STATED | soft] A lower equity check multiple (e.g., 3x–4x EBITDA) indicates higher leverage and potentially higher equity returns but also higher risk. A higher equity check multiple (e.g., 6x–8x EBITDA) indicates a more conservatively financed deal.
- [NEVER_STATED | hard] ebitda_val must be strictly positive to avoid division by zero and to produce a meaningful ratio.
- [NEVER_STATED | soft] This metric is specific to leveraged buyout transactions and is used by PE sponsors and lenders to assess the equity cushion in the capital structure.

**Edge Cases (4):**

- If ebitda_val is zero, a ZeroDivisionError will be raised.
- If equity is zero, the result is 0.0x, indicating a fully debt-financed transaction (practically impossible).
- If equity equals the full enterprise value (no debt), the equity check multiple equals the entry EV/EBITDA multiple.
- Very small ebitda_val produces a very large equity check multiple, which may indicate an overvalued or unprofitable target.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:equity_check_multiple_of_ebitda:01`
   Identify required inputs: equity, ebitda_val.
1. **[applicability_check]** `rs:equity_check_multiple_of_ebitda:02`
   Verify the following constraints before computing:
   - Equity Check Multiple = Equity / EBITDA. This is related to the entry multiple and leverage: Equity/EBITDA = Entry Multiple − Net Debt/EBITDA (approximately).
   - A lower equity check multiple (e.g., 3x–4x EBITDA) indicates higher leverage and potentially higher equity returns but also higher risk. A higher equity check multiple (e.g., 6x–8x EBITDA) indicates a more conservatively financed deal.
   - ebitda_val must be strictly positive to avoid division by zero and to produce a meaningful ratio.
   - This metric is specific to leveraged buyout transactions and is used by PE sponsors and lenders to assess the equity cushion in the capital structure.
1. **[computation]** `rs:equity_check_multiple_of_ebitda:03`
   Apply the formula: Equity / EBITDA.
1. **[validation]** `rs:equity_check_multiple_of_ebitda:04`
   Validate the result against the following edge cases:
   - If ebitda_val is zero, a ZeroDivisionError will be raised.
   - If equity is zero, the result is 0.0x, indicating a fully debt-financed transaction (practically impossible).
   - If equity equals the full enterprise value (no debt), the equity check multiple equals the entry EV/EBITDA multiple.
   - Very small ebitda_val produces a very large equity check multiple, which may indicate an overvalued or unprofitable target.
1. **[decision]** `rs:equity_check_multiple_of_ebitda:05`
   Return the computed result: Equity / EBITDA.

---

### Step 13: Enterprise Value In Lbo

`eq:enterprise-value-in-lbo`

> Computes the enterprise value at entry in a leveraged buyout transaction by multiplying the entry EBITDA by the acquisition EV/EBITDA multiple, determining the total purchase price for the target company's operations. Entry Enterprise Value = Entry EBITDA × Entry Multiple. This determines the total acquisition price for the target's operations.

**Formula:** EV = Entry EBITDA * Entry Multiple

**Use case:** Applied in Private equity, venture capital & LBO.

**Inputs:**

**`entry_ebitda`** = `6077931.0` — *var:entry-ebitda*

Definition: The EBITDA (Earnings Before Interest, Taxes, Depreciation, and Amortization) of the target company at the time of the LBO acquisition, typically the last twelve months (LTM) EBITDA or a pro forma adjusted EBITDA that reflects normalized earnings. This is the base earnings metric to which the entry multiple is applied to determine the acquisition enterprise value.

How used: The EBITDA (Earnings Before Interest, Taxes, Depreciation, and Amortization) of the target company at the time of the LBO acquisition, typically the last twelve months (LTM) EBITDA or a pro forma adjusted EBITDA that reflects normalized earnings. This is the base earnings metric to which the entry multiple is applied to determine the acquisition enterprise value.

- IS NOT `not exit EBITDA (which is the projected EBITDA at the time of sale)`: not exit EBITDA (which is the projected EBITDA at the time of sale)
- IS NOT `not EBIT (which does not add back D&A)`: not EBIT (which does not add back D&A)
- IS NOT `not revenue or gross profit`: not revenue or gross profit
- IS NOT `not free cash flow`: not free cash flow
- IS NOT `Not the exit EBITDA (which is the projected EBITDA at the time of sale)`: Not the exit EBITDA (which is the projected EBITDA at the time of sale)
- IS NOT `Not EBIT (which excludes depreciation and amortization)`: Not EBIT (which excludes depreciation and amortization)
- IS NOT `Not net income (which is after interest, taxes, D&A)`: Not net income (which is after interest, taxes, D&A)
- IS NOT `Not revenue or sales`: Not revenue or sales

**`entry_multiple`** = `3.86` — *var:entry-ev-ebitda-multiple*

Definition: The EV/EBITDA multiple used to price the acquisition in the leveraged buyout, reflecting the purchase price as a multiple of the target's earnings. This is determined by market conditions, comparable transactions, competitive bidding dynamics, and the target's growth profile. It is the entry-level multiple, distinct from the exit multiple used to value the company at sale.

How used: The EV/EBITDA multiple used to price the acquisition in the leveraged buyout, reflecting the purchase price as a multiple of the target's earnings. This is determined by market conditions, comparable transactions, competitive bidding dynamics, and the target's growth profile. It is the entry-level multiple, distinct from the exit multiple used to value the company at sale.

- IS NOT `not the exit multiple (which is the assumed sale multiple)`: not the exit multiple (which is the assumed sale multiple)
- IS NOT `not a P/E ratio (price-to-earnings, an equity multiple)`: not a P/E ratio (price-to-earnings, an equity multiple)
- IS NOT `not a leverage multiple (debt/EBITDA)`: not a leverage multiple (debt/EBITDA)
- IS NOT `not a revenue multiple (EV/Revenue)`: not a revenue multiple (EV/Revenue)
- IS NOT `Not the exit multiple (which is applied at the time of sale)`: Not the exit multiple (which is applied at the time of sale)
- IS NOT `Not a P/E ratio (which uses equity value and net income)`: Not a P/E ratio (which uses equity value and net income)
- IS NOT `Not a revenue multiple (EV/Revenue)`: Not a revenue multiple (EV/Revenue)
- IS NOT `Not the equity check multiple (equity/EBITDA)`: Not the equity check multiple (equity/EBITDA)

**Output:** `23460813.66`
EV = Entry EBITDA * Entry Multiple

**Constraints (3):**

- [NEVER_STATED | hard] Entry Enterprise Value = Entry EBITDA × Entry Multiple. This determines the total acquisition price for the target's operations.
- [NEVER_STATED | soft] The entry enterprise value is the starting point for the LBO sources and uses analysis. Sources = Debt + Equity; Uses = Enterprise Value + Transaction Fees + Financing Fees.
- [NEVER_STATED | soft] Per the Encyclopedia of Financial Models, enterprise value should use a denominator (EBITDA) that reflects total capital, ensuring consistency between the numerator (EV, which includes both equity and debt claims) and the denominator.

**Edge Cases (4):**

- If entry_ebitda is zero, enterprise value is zero regardless of the multiple.
- If entry_multiple is zero, enterprise value is zero.
- If entry_ebitda is negative and entry_multiple is positive, the result is a negative enterprise value, which is economically problematic for an acquisition.
- Very high entry multiples indicate an expensive acquisition, reducing potential equity returns.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:enterprise_value_in_lbo:01`
   Identify required inputs: entry_ebitda, entry_multiple.
1. **[applicability_check]** `rs:enterprise_value_in_lbo:02`
   Verify the following constraints before computing:
   - Entry Enterprise Value = Entry EBITDA × Entry Multiple. This determines the total acquisition price for the target's operations.
   - The entry enterprise value is the starting point for the LBO sources and uses analysis. Sources = Debt + Equity; Uses = Enterprise Value + Transaction Fees + Financing Fees.
   - Per the Encyclopedia of Financial Models, enterprise value should use a denominator (EBITDA) that reflects total capital, ensuring consistency between the numerator (EV, which includes both equity and debt claims) and the denominator.
1. **[computation]** `rs:enterprise_value_in_lbo:03`
   Apply the formula: EV = Entry EBITDA * Entry Multiple.
1. **[validation]** `rs:enterprise_value_in_lbo:04`
   Validate the result against the following edge cases:
   - If entry_ebitda is zero, enterprise value is zero regardless of the multiple.
   - If entry_multiple is zero, enterprise value is zero.
   - If entry_ebitda is negative and entry_multiple is positive, the result is a negative enterprise value, which is economically problematic for an acquisition.
   - Very high entry multiples indicate an expensive acquisition, reducing potential equity returns.
1. **[decision]** `rs:enterprise_value_in_lbo:05`
   Return the computed result: EV = Entry EBITDA * Entry Multiple.

---

### Step 14: Cash Interest Coverage

`eq:cash-interest-coverage`

> Computes the cash interest coverage ratio as (EBITDA minus capital expenditures) divided by cash interest expense, measuring the borrower's ability to service debt interest obligations from operating cash flow after maintenance or growth capital spending, commonly used in LBO credit analysis. Cash Interest Coverage = (EBITDA - Capex) / Cash Interest. The numerator approximates unlevered free cash flow before taxes, and the ratio measures how many times the company can cover its cash interest obligations.

**Formula:** Cash interest coverage: (EBITDA - Capex) / Cash Interest

**Use case:** Applied in Private equity, venture capital & LBO. This metric is specific to credit analysis in leveraged finance. It differs from the standard interest coverage ratio (EBITDA/Interest) by deducting capex, providing a more conservative measure of debt service capacity.

**Inputs:**

**`ebitda`** = `11868208.0` — *var:ebitda*

Definition: Earnings Before Interest, Taxes, Depreciation, and Amortization for the relevant period. This is the primary measure of operating cash generation capacity used in leveraged finance credit analysis. It should be the cash EBITDA figure, potentially adjusted for non-recurring items per the credit agreement definition.

How used: Earnings Before Interest, Taxes, Depreciation, and Amortization for the relevant period. This is the primary measure of operating cash generation capacity used in leveraged finance credit analysis. It should be the cash EBITDA figure, potentially adjusted for non-recurring items per the credit agreement definition.

- IS NOT `not EBIT (which deducts depreciation and amortization)`: not EBIT (which deducts depreciation and amortization)
- IS NOT `not net income`: not net income
- IS NOT `not free cash flow (which deducts capex and other items)`: not free cash flow (which deducts capex and other items)
- IS NOT `not revenue`: not revenue
- IS NOT `Not EBIT (which deducts D&A)`: Not EBIT (which deducts D&A)
- IS NOT `Not net income`: Not net income
- IS NOT `Not free cash flow (which deducts capex and interest)`: Not free cash flow (which deducts capex and interest)
- IS NOT `Not revenue`: Not revenue
- IS NOT `Not EBIT (which does not add back depreciation and amortization)`: Not EBIT (which does not add back depreciation and amortization)
- IS NOT `Not operating cash flow (which includes working capital changes)`: Not operating cash flow (which includes working capital changes)
- IS NOT `Not net income (which is after interest, taxes, depreciation, and amortization)`: Not net income (which is after interest, taxes, depreciation, and amortization)
- IS NOT `Not gross profit (which only deducts cost of goods sold from revenue)`: Not gross profit (which only deducts cost of goods sold from revenue)
- IS NOT `not EBIT (which does not add back depreciation and amortization)`: not EBIT (which does not add back depreciation and amortization)
- IS NOT `not net income (which is after interest, taxes, depreciation, and amortization)`: not net income (which is after interest, taxes, depreciation, and amortization)
- IS NOT `not cash flow from operations (which includes working capital changes)`: not cash flow from operations (which includes working capital changes)
- IS NOT `not free cash flow (which deducts capital expenditures)`: not free cash flow (which deducts capital expenditures)
- IS NOT `not the equity investment amount (which is the numerator)`: not the equity investment amount (which is the numerator)
- IS NOT `not EBIT (which excludes D&A addback)`: not EBIT (which excludes D&A addback)
- IS NOT `not free cash flow`: not free cash flow
- IS NOT `not enterprise value`: not enterprise value
- IS NOT `Not the equity contribution (which is the numerator)`: Not the equity contribution (which is the numerator)
- IS NOT `Not the enterprise value (which is EBITDA × entry multiple)`: Not the enterprise value (which is EBITDA × entry multiple)
- IS NOT `Not EBIT (which excludes D&A)`: Not EBIT (which excludes D&A)
- IS NOT `Not free cash flow or net income`: Not free cash flow or net income
- IS NOT `not EBIT (which subtracts depreciation and amortization)`: not EBIT (which subtracts depreciation and amortization)
- IS NOT `not net income (which is after interest, taxes, D&A)`: not net income (which is after interest, taxes, D&A)
- IS NOT `not operating cash flow (which includes working capital changes)`: not operating cash flow (which includes working capital changes)
- IS NOT `not revenue/sales`: not revenue/sales
- IS NOT `Not EBIT (which subtracts depreciation and amortization from EBITDA)`: Not EBIT (which subtracts depreciation and amortization from EBITDA)
- IS NOT `Not net income (which is after interest, taxes, and all non-cash charges)`: Not net income (which is after interest, taxes, and all non-cash charges)
- IS NOT `Not free cash flow (which deducts capital expenditures and changes in working capital)`: Not free cash flow (which deducts capital expenditures and changes in working capital)
- IS NOT `Not revenue/sales (which is the top line before any expenses)`: Not revenue/sales (which is the top line before any expenses)
- IS NOT `not net income (which is after interest and taxes)`: not net income (which is after interest and taxes)
- IS NOT `not free cash flow (which already deducts capex and taxes)`: not free cash flow (which already deducts capex and taxes)
- IS NOT `not adjusted EBITDA (which may include add-backs for non-recurring items)`: not adjusted EBITDA (which may include add-backs for non-recurring items)
- IS NOT `not net income (which is after interest, taxes, and all charges)`: not net income (which is after interest, taxes, and all charges)
- CONFUSABLE WITH `var:fcff`: EBITDA and FCFF appear as outputs of equations that share inputs

**`capex`** = `7966510.0` — *var:capex*

Definition: Capital expenditures for the relevant period, representing cash spent on property, plant, equipment, and other long-lived assets. In credit analysis, this may be maintenance capex only or total capex depending on the covenant definition. Deducted from EBITDA to approximate cash flow available for debt service.

How used: Capital expenditures for the relevant period, representing cash spent on property, plant, equipment, and other long-lived assets. In credit analysis, this may be maintenance capex only or total capex depending on the covenant definition. Deducted from EBITDA to approximate cash flow available for debt service.

- IS NOT `not depreciation (which is a non-cash charge)`: not depreciation (which is a non-cash charge)
- IS NOT `not operating expenses (which are already deducted in EBITDA)`: not operating expenses (which are already deducted in EBITDA)
- IS NOT `not debt repayment`: not debt repayment
- IS NOT `not working capital investment`: not working capital investment
- IS NOT `Not depreciation (which is a non-cash charge)`: Not depreciation (which is a non-cash charge)
- IS NOT `Not working capital investment`: Not working capital investment
- IS NOT `Not debt repayment`: Not debt repayment
- IS NOT `Not acquisition spending (which is typically excluded)`: Not acquisition spending (which is typically excluded)
- IS NOT `not depreciation (which is a non-cash charge added back)`: not depreciation (which is a non-cash charge added back)
- IS NOT `not maintenance capex alone (includes growth capex unless separately specified)`: not maintenance capex alone (includes growth capex unless separately specified)
- IS NOT `not operating expenses (which are already deducted in net income)`: not operating expenses (which are already deducted in net income)
- IS NOT `not net capex (which is capex minus depreciation)`: not net capex (which is capex minus depreciation)
- IS NOT `not maintenance capex alone (includes growth capex)`: not maintenance capex alone (includes growth capex)
- IS NOT `not operating expenses (which are on the income statement)`: not operating expenses (which are on the income statement)
- IS NOT `not depreciation (D&A is the non-cash charge; capex is the actual cash outflow)`: not depreciation (D&A is the non-cash charge; capex is the actual cash outflow)
- IS NOT `not operating expenses (already reflected in EBIT)`: not operating expenses (already reflected in EBIT)
- IS NOT `not net capex (gross capex minus proceeds from asset sales, unless defined that way)`: not net capex (gross capex minus proceeds from asset sales, unless defined that way)
- IS NOT `not net capex (capex minus depreciation)`: not net capex (capex minus depreciation)
- IS NOT `not maintenance capex alone`: not maintenance capex alone
- IS NOT `not operating expenses on the income statement`: not operating expenses on the income statement
- IS NOT `not depreciation (which is a non-cash accounting charge)`: not depreciation (which is a non-cash accounting charge)
- IS NOT `not total investment (which may include acquisitions)`: not total investment (which may include acquisitions)
- IS NOT `not growth capex alone (typically includes maintenance capex)`: not growth capex alone (typically includes maintenance capex)
- IS NOT `not depreciation expense (which is a non-cash accounting charge)`: not depreciation expense (which is a non-cash accounting charge)
- IS NOT `not total investment including acquisitions`: not total investment including acquisitions
- IS NOT `not amortization of intangible assets`: not amortization of intangible assets
- IS NOT `Not Operating Expenses (which are period costs on the income statement)`: Not Operating Expenses (which are period costs on the income statement)
- IS NOT `Not Depreciation (which is the non-cash allocation of past capex over useful life)`: Not Depreciation (which is the non-cash allocation of past capex over useful life)
- IS NOT `Not Total Investing Cash Flows (which includes acquisitions, asset sales, and investment purchases)`: Not Total Investing Cash Flows (which includes acquisitions, asset sales, and investment purchases)
- IS NOT `Not Maintenance Capex alone (total capex includes both maintenance and growth capex)`: Not Maintenance Capex alone (total capex includes both maintenance and growth capex)
- IS NOT `Not depreciation (which is a non-cash expense reflecting past capital expenditures)`: Not depreciation (which is a non-cash expense reflecting past capital expenditures)
- IS NOT `Not net investment in operating capital (which is capex minus depreciation)`: Not net investment in operating capital (which is capex minus depreciation)
- IS NOT `Not total investing cash flows (which may include acquisitions, divestitures, and financial investments)`: Not total investing cash flows (which may include acquisitions, divestitures, and financial investments)
- IS NOT `Not maintenance capex alone (total capex includes both maintenance and growth capex)`: Not maintenance capex alone (total capex includes both maintenance and growth capex)
- IS NOT `Not changes in working capital (which are operating, not investing, cash flows)`: Not changes in working capital (which are operating, not investing, cash flows)
- IS NOT `not maintenance capex alone (includes both maintenance and growth capex)`: not maintenance capex alone (includes both maintenance and growth capex)
- IS NOT `not operating expenses (which are period costs)`: not operating expenses (which are period costs)
- IS NOT `not total investing cash flows (which may include acquisitions and asset sales)`: not total investing cash flows (which may include acquisitions and asset sales)
- IS NOT `Not depreciation (which is a non-cash allocation of past capex)`: Not depreciation (which is a non-cash allocation of past capex)
- IS NOT `Not maintenance capex alone (this includes both maintenance and growth capex)`: Not maintenance capex alone (this includes both maintenance and growth capex)
- IS NOT `Not operating expenses (which are period costs on the income statement)`: Not operating expenses (which are period costs on the income statement)
- IS NOT `Not total assets`: Not total assets
- IS NOT `not depreciation (which is the non-cash allocation of past capex)`: not depreciation (which is the non-cash allocation of past capex)
- IS NOT `not maintenance capex only (this is total capex including growth capex)`: not maintenance capex only (this is total capex including growth capex)
- IS NOT `not depreciation (which is a non-cash accounting allocation)`: not depreciation (which is a non-cash accounting allocation)
- IS NOT `not net investment (which is capex minus depreciation)`: not net investment (which is capex minus depreciation)
- IS NOT `not change in net operating assets (which also includes working capital changes)`: not change in net operating assets (which also includes working capital changes)

**`cash_interest`** = `7602398.0` — *var:cash-interest-expense*

Definition: Total cash interest expense for the relevant period, representing the actual cash paid to service debt obligations. This excludes non-cash interest items such as PIK (payment-in-kind) interest, OID amortization, or deferred interest. It is the denominator of the coverage ratio and represents the fixed charge being tested.

How used: Total cash interest expense for the relevant period, representing the actual cash paid to service debt obligations. This excludes non-cash interest items such as PIK (payment-in-kind) interest, OID amortization, or deferred interest. It is the denominator of the coverage ratio and represents the fixed charge being tested.

- IS NOT `not total interest expense (which may include PIK and non-cash components)`: not total interest expense (which may include PIK and non-cash components)
- IS NOT `not the coupon rate (which is a percentage)`: not the coupon rate (which is a percentage)
- IS NOT `not debt service (which includes principal repayment)`: not debt service (which includes principal repayment)
- IS NOT `not the weighted average cost of debt`: not the weighted average cost of debt
- IS NOT `Not total interest expense (which may include PIK and non-cash components)`: Not total interest expense (which may include PIK and non-cash components)
- IS NOT `Not total debt service (which includes principal repayment)`: Not total debt service (which includes principal repayment)
- IS NOT `Not the interest rate (which is a percentage)`: Not the interest rate (which is a percentage)
- IS NOT `Not the coupon rate`: Not the coupon rate

**Output:** `0.5132193815688155`
Cash interest coverage: (EBITDA - Capex) / Cash Interest

**Constraints (3):**

- [NEVER_STATED | hard] Cash Interest Coverage = (EBITDA - Capex) / Cash Interest. The numerator approximates unlevered free cash flow before taxes, and the ratio measures how many times the company can cover its cash interest obligations.
- [NEVER_STATED | soft] In leveraged finance, a cash interest coverage ratio below 1.0x indicates the company cannot cover interest from operating cash flow after capex, signaling potential distress. Typical LBO credit agreements require minimum coverage ratios of 1.5x-2.5x.
- [NEVER_STATED | soft] This metric is specific to credit analysis in leveraged finance. It differs from the standard interest coverage ratio (EBITDA/Interest) by deducting capex, providing a more conservative measure of debt service capacity.

**Edge Cases (4):**

- If EBITDA equals capex, the ratio is 0 (no cash available for interest).
- If EBITDA < capex, the ratio is negative, indicating the company must fund both capex shortfall and interest from external sources.
- If cash_interest approaches 0, the ratio approaches positive or negative infinity.
- Division by zero occurs if cash_interest is exactly 0.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:cash_interest_coverage:01`
   Identify required inputs: ebitda, capex, cash_interest.
1. **[applicability_check]** `rs:cash_interest_coverage:02`
   Verify the following constraints before computing:
   - Cash Interest Coverage = (EBITDA - Capex) / Cash Interest. The numerator approximates unlevered free cash flow before taxes, and the ratio measures how many times the company can cover its cash interest obligations.
   - In leveraged finance, a cash interest coverage ratio below 1.0x indicates the company cannot cover interest from operating cash flow after capex, signaling potential distress. Typical LBO credit agreements require minimum coverage ratios of 1.5x-2.5x.
   - This metric is specific to credit analysis in leveraged finance. It differs from the standard interest coverage ratio (EBITDA/Interest) by deducting capex, providing a more conservative measure of debt service capacity.
1. **[computation]** `rs:cash_interest_coverage:03`
   Apply the formula: Cash interest coverage: (EBITDA - Capex) / Cash Interest.
1. **[validation]** `rs:cash_interest_coverage:04`
   Validate the result against the following edge cases:
   - If EBITDA equals capex, the ratio is 0 (no cash available for interest).
   - If EBITDA < capex, the ratio is negative, indicating the company must fund both capex shortfall and interest from external sources.
   - If cash_interest approaches 0, the ratio approaches positive or negative infinity.
   - Division by zero occurs if cash_interest is exactly 0.
1. **[decision]** `rs:cash_interest_coverage:05`
   Return the computed result: Cash interest coverage: (EBITDA - Capex) / Cash Interest.

---

### Step 15: Fixed Charge Coverage

`eq:fixed-charge-coverage`

> Computes the fixed-charge coverage ratio (FCCR) as (EBITDA - Capex - Cash Taxes) / (Interest + Scheduled Amortization + Lease Payments), measuring a leveraged company's ability to service all fixed financial obligations from operating cash flow, commonly used in LBO credit analysis and debt covenant monitoring. The denominator (interest + scheduled_amortization + lease_payments) must be strictly positive to avoid division by zero. A company with zero fixed charges would have an undefined FCCR.

**Formula:** Fixed-charge coverage ratio

**Use case:** Applied in Private equity, venture capital & LBO. This ratio is primarily used in leveraged finance and LBO contexts for covenant compliance testing. Lenders typically require FCCR above 1.0x to 1.2x as a minimum threshold.

**Inputs:**

**`ebitda`** = `11868208.0` — *var:ebitda*

Definition: Earnings Before Interest, Taxes, Depreciation, and Amortization for the relevant period. This is the primary measure of operating cash generation capacity used in leveraged finance credit analysis. It should be the cash EBITDA figure, potentially adjusted for non-recurring items per the credit agreement definition.

How used: Earnings before interest, taxes, depreciation, and amortization, representing the company's operating cash earnings before capital structure and tax effects. In LBO contexts, this is typically the target company's adjusted EBITDA used as the starting point for cash flow available to service debt. Per the Encyclopedia of Financial Models, EBIT is the starting point for coverage ratios; EBITDA adds back non-cash depreciation and amortization charges.

- IS NOT `not EBIT (which deducts depreciation and amortization)`: not EBIT (which deducts depreciation and amortization)
- IS NOT `not net income`: not net income
- IS NOT `not free cash flow (which deducts capex and other items)`: not free cash flow (which deducts capex and other items)
- IS NOT `not revenue`: not revenue
- IS NOT `Not EBIT (which deducts D&A)`: Not EBIT (which deducts D&A)
- IS NOT `Not net income`: Not net income
- IS NOT `Not free cash flow (which deducts capex and interest)`: Not free cash flow (which deducts capex and interest)
- IS NOT `Not revenue`: Not revenue
- IS NOT `Not EBIT (which does not add back depreciation and amortization)`: Not EBIT (which does not add back depreciation and amortization)
- IS NOT `Not operating cash flow (which includes working capital changes)`: Not operating cash flow (which includes working capital changes)
- IS NOT `Not net income (which is after interest, taxes, depreciation, and amortization)`: Not net income (which is after interest, taxes, depreciation, and amortization)
- IS NOT `Not gross profit (which only deducts cost of goods sold from revenue)`: Not gross profit (which only deducts cost of goods sold from revenue)
- IS NOT `not EBIT (which does not add back depreciation and amortization)`: not EBIT (which does not add back depreciation and amortization)
- IS NOT `not net income (which is after interest, taxes, depreciation, and amortization)`: not net income (which is after interest, taxes, depreciation, and amortization)
- IS NOT `not cash flow from operations (which includes working capital changes)`: not cash flow from operations (which includes working capital changes)
- IS NOT `not free cash flow (which deducts capital expenditures)`: not free cash flow (which deducts capital expenditures)
- IS NOT `not the equity investment amount (which is the numerator)`: not the equity investment amount (which is the numerator)
- IS NOT `not EBIT (which excludes D&A addback)`: not EBIT (which excludes D&A addback)
- IS NOT `not free cash flow`: not free cash flow
- IS NOT `not enterprise value`: not enterprise value
- IS NOT `Not the equity contribution (which is the numerator)`: Not the equity contribution (which is the numerator)
- IS NOT `Not the enterprise value (which is EBITDA × entry multiple)`: Not the enterprise value (which is EBITDA × entry multiple)
- IS NOT `Not EBIT (which excludes D&A)`: Not EBIT (which excludes D&A)
- IS NOT `Not free cash flow or net income`: Not free cash flow or net income
- IS NOT `not EBIT (which subtracts depreciation and amortization)`: not EBIT (which subtracts depreciation and amortization)
- IS NOT `not net income (which is after interest, taxes, D&A)`: not net income (which is after interest, taxes, D&A)
- IS NOT `not operating cash flow (which includes working capital changes)`: not operating cash flow (which includes working capital changes)
- IS NOT `not revenue/sales`: not revenue/sales
- IS NOT `Not EBIT (which subtracts depreciation and amortization from EBITDA)`: Not EBIT (which subtracts depreciation and amortization from EBITDA)
- IS NOT `Not net income (which is after interest, taxes, and all non-cash charges)`: Not net income (which is after interest, taxes, and all non-cash charges)
- IS NOT `Not free cash flow (which deducts capital expenditures and changes in working capital)`: Not free cash flow (which deducts capital expenditures and changes in working capital)
- IS NOT `Not revenue/sales (which is the top line before any expenses)`: Not revenue/sales (which is the top line before any expenses)
- IS NOT `not net income (which is after interest and taxes)`: not net income (which is after interest and taxes)
- IS NOT `not free cash flow (which already deducts capex and taxes)`: not free cash flow (which already deducts capex and taxes)
- IS NOT `not adjusted EBITDA (which may include add-backs for non-recurring items)`: not adjusted EBITDA (which may include add-backs for non-recurring items)
- IS NOT `not net income (which is after interest, taxes, and all charges)`: not net income (which is after interest, taxes, and all charges)
- CONFUSABLE WITH `var:fcff`: EBITDA and FCFF appear as outputs of equations that share inputs

**`capex`** = `7966510.0` — *var:capex*

Definition: Capital expenditures for the relevant period, representing cash spent on property, plant, equipment, and other long-lived assets. In credit analysis, this may be maintenance capex only or total capex depending on the covenant definition. Deducted from EBITDA to approximate cash flow available for debt service.

How used: Capital expenditures representing cash spent on acquiring or maintaining physical assets (property, plant, equipment). In the FCCR context, capex is deducted from EBITDA to approximate maintenance-level cash flow available for debt service. This is typically maintenance capex rather than growth capex in covenant calculations.

- IS NOT `not depreciation (which is a non-cash charge)`: not depreciation (which is a non-cash charge)
- IS NOT `not operating expenses (which are already deducted in EBITDA)`: not operating expenses (which are already deducted in EBITDA)
- IS NOT `not debt repayment`: not debt repayment
- IS NOT `not working capital investment`: not working capital investment
- IS NOT `Not depreciation (which is a non-cash charge)`: Not depreciation (which is a non-cash charge)
- IS NOT `Not working capital investment`: Not working capital investment
- IS NOT `Not debt repayment`: Not debt repayment
- IS NOT `Not acquisition spending (which is typically excluded)`: Not acquisition spending (which is typically excluded)
- IS NOT `not depreciation (which is a non-cash charge added back)`: not depreciation (which is a non-cash charge added back)
- IS NOT `not maintenance capex alone (includes growth capex unless separately specified)`: not maintenance capex alone (includes growth capex unless separately specified)
- IS NOT `not operating expenses (which are already deducted in net income)`: not operating expenses (which are already deducted in net income)
- IS NOT `not net capex (which is capex minus depreciation)`: not net capex (which is capex minus depreciation)
- IS NOT `not maintenance capex alone (includes growth capex)`: not maintenance capex alone (includes growth capex)
- IS NOT `not operating expenses (which are on the income statement)`: not operating expenses (which are on the income statement)
- IS NOT `not depreciation (D&A is the non-cash charge; capex is the actual cash outflow)`: not depreciation (D&A is the non-cash charge; capex is the actual cash outflow)
- IS NOT `not operating expenses (already reflected in EBIT)`: not operating expenses (already reflected in EBIT)
- IS NOT `not net capex (gross capex minus proceeds from asset sales, unless defined that way)`: not net capex (gross capex minus proceeds from asset sales, unless defined that way)
- IS NOT `not net capex (capex minus depreciation)`: not net capex (capex minus depreciation)
- IS NOT `not maintenance capex alone`: not maintenance capex alone
- IS NOT `not operating expenses on the income statement`: not operating expenses on the income statement
- IS NOT `not depreciation (which is a non-cash accounting charge)`: not depreciation (which is a non-cash accounting charge)
- IS NOT `not total investment (which may include acquisitions)`: not total investment (which may include acquisitions)
- IS NOT `not growth capex alone (typically includes maintenance capex)`: not growth capex alone (typically includes maintenance capex)
- IS NOT `not depreciation expense (which is a non-cash accounting charge)`: not depreciation expense (which is a non-cash accounting charge)
- IS NOT `not total investment including acquisitions`: not total investment including acquisitions
- IS NOT `not amortization of intangible assets`: not amortization of intangible assets
- IS NOT `Not Operating Expenses (which are period costs on the income statement)`: Not Operating Expenses (which are period costs on the income statement)
- IS NOT `Not Depreciation (which is the non-cash allocation of past capex over useful life)`: Not Depreciation (which is the non-cash allocation of past capex over useful life)
- IS NOT `Not Total Investing Cash Flows (which includes acquisitions, asset sales, and investment purchases)`: Not Total Investing Cash Flows (which includes acquisitions, asset sales, and investment purchases)
- IS NOT `Not Maintenance Capex alone (total capex includes both maintenance and growth capex)`: Not Maintenance Capex alone (total capex includes both maintenance and growth capex)
- IS NOT `Not depreciation (which is a non-cash expense reflecting past capital expenditures)`: Not depreciation (which is a non-cash expense reflecting past capital expenditures)
- IS NOT `Not net investment in operating capital (which is capex minus depreciation)`: Not net investment in operating capital (which is capex minus depreciation)
- IS NOT `Not total investing cash flows (which may include acquisitions, divestitures, and financial investments)`: Not total investing cash flows (which may include acquisitions, divestitures, and financial investments)
- IS NOT `Not maintenance capex alone (total capex includes both maintenance and growth capex)`: Not maintenance capex alone (total capex includes both maintenance and growth capex)
- IS NOT `Not changes in working capital (which are operating, not investing, cash flows)`: Not changes in working capital (which are operating, not investing, cash flows)
- IS NOT `not maintenance capex alone (includes both maintenance and growth capex)`: not maintenance capex alone (includes both maintenance and growth capex)
- IS NOT `not operating expenses (which are period costs)`: not operating expenses (which are period costs)
- IS NOT `not total investing cash flows (which may include acquisitions and asset sales)`: not total investing cash flows (which may include acquisitions and asset sales)
- IS NOT `Not depreciation (which is a non-cash allocation of past capex)`: Not depreciation (which is a non-cash allocation of past capex)
- IS NOT `Not maintenance capex alone (this includes both maintenance and growth capex)`: Not maintenance capex alone (this includes both maintenance and growth capex)
- IS NOT `Not operating expenses (which are period costs on the income statement)`: Not operating expenses (which are period costs on the income statement)
- IS NOT `Not total assets`: Not total assets
- IS NOT `not depreciation (which is the non-cash allocation of past capex)`: not depreciation (which is the non-cash allocation of past capex)
- IS NOT `not maintenance capex only (this is total capex including growth capex)`: not maintenance capex only (this is total capex including growth capex)
- IS NOT `not depreciation (which is a non-cash accounting allocation)`: not depreciation (which is a non-cash accounting allocation)
- IS NOT `not net investment (which is capex minus depreciation)`: not net investment (which is capex minus depreciation)
- IS NOT `not change in net operating assets (which also includes working capital changes)`: not change in net operating assets (which also includes working capital changes)

**`cash_taxes`** = `8627038.0` — *var:cash-taxes-paid*

Definition: Actual cash taxes paid during the period, as opposed to the income tax expense recorded on the income statement. Cash taxes differ from book tax expense due to deferred tax items, tax shields, and timing differences. In LBO FCCR calculations, cash taxes are deducted to reflect actual cash outflows reducing funds available for debt service.

How used: Actual cash taxes paid during the period, as opposed to the income tax expense recorded on the income statement. Cash taxes differ from book tax expense due to deferred tax items, tax shields, and timing differences. In LBO FCCR calculations, cash taxes are deducted to reflect actual cash outflows reducing funds available for debt service.

- IS NOT `not the income tax provision on the income statement (which includes deferred taxes)`: not the income tax provision on the income statement (which includes deferred taxes)
- IS NOT `not the effective tax rate (which is a percentage)`: not the effective tax rate (which is a percentage)
- IS NOT `not tax shield from interest deductions (which is a separate concept)`: not tax shield from interest deductions (which is a separate concept)
- IS NOT `not income tax expense on the income statement (which includes deferred tax provisions)`: not income tax expense on the income statement (which includes deferred tax provisions)
- IS NOT `not the statutory tax rate applied to pre-tax income`: not the statutory tax rate applied to pre-tax income
- IS NOT `not tax shield from interest deductions (which is already embedded in the cash tax figure)`: not tax shield from interest deductions (which is already embedded in the cash tax figure)

**`interest`** = `1875423.0` — *var:interest-expense-2*

Definition: The periodic interest payment obligation on outstanding debt for the given period. This is the contractual interest expense computed as the applicable interest rate times the outstanding principal balance for the period. Per the Encyclopedia of Financial Models, interest expense is the cost associated with debt financing that must be covered by available funds.

How used: Total cash interest payments on all outstanding debt during the period, representing the primary fixed financial charge in the denominator of the FCCR. Per the Encyclopedia of Financial Models, the interest coverage ratio uses interest expense in the denominator; the FCCR extends this to include other fixed charges. This includes interest on senior debt, subordinated debt, revolving credit facilities, and any other interest-bearing obligations.

- IS NOT `Not the interest rate itself (this is a currency amount, not a percentage)`: Not the interest rate itself (this is a currency amount, not a percentage)
- IS NOT `Not total interest over the life of the loan (this is a single-period amount)`: Not total interest over the life of the loan (this is a single-period amount)
- IS NOT `Not net interest (no netting against interest income)`: Not net interest (no netting against interest income)
- IS NOT `Not the coupon rate (which is a rate, not a payment amount)`: Not the coupon rate (which is a rate, not a payment amount)
- IS NOT `not the interest rate itself (which is a rate, not a currency amount)`: not the interest rate itself (which is a rate, not a currency amount)
- IS NOT `not EBIT or earnings before interest (which is an income measure)`: not EBIT or earnings before interest (which is an income measure)
- IS NOT `not total debt service (which also includes principal and lease payments)`: not total debt service (which also includes principal and lease payments)
- IS NOT `not accrued interest (which may differ from the cash payment)`: not accrued interest (which may differ from the cash payment)
- IS NOT `Not interest income (which is revenue from lending or investments)`: Not interest income (which is revenue from lending or investments)
- IS NOT `Not net interest (interest expense minus interest income)`: Not net interest (interest expense minus interest income)
- IS NOT `Not the interest rate on debt (which is a rate, not a currency amount)`: Not the interest rate on debt (which is a rate, not a currency amount)
- IS NOT `Not interest coverage ratio (which is EBIT divided by interest expense)`: Not interest coverage ratio (which is EBIT divided by interest expense)
- IS NOT `not interest income (which would be added to operating profit)`: not interest income (which would be added to operating profit)
- IS NOT `not the interest rate or coupon rate on debt instruments`: not the interest rate or coupon rate on debt instruments
- IS NOT `not net interest (interest expense minus interest income)`: not net interest (interest expense minus interest income)
- IS NOT `not imputed interest or opportunity cost of equity`: not imputed interest or opportunity cost of equity
- IS NOT `not the coupon rate (which is a percentage)`: not the coupon rate (which is a percentage)
- IS NOT `not PIK interest (which is non-cash)`: not PIK interest (which is non-cash)
- IS NOT `not total debt service (which also includes principal repayment)`: not total debt service (which also includes principal repayment)
- IS NOT `not interest income`: not interest income
- IS NOT `not the coupon rate (which is a percentage, not a dollar amount)`: not the coupon rate (which is a percentage, not a dollar amount)
- IS NOT `not total debt service (which includes principal repayment)`: not total debt service (which includes principal repayment)
- IS NOT `not PIK (payment-in-kind) interest that is accrued but not paid in cash`: not PIK (payment-in-kind) interest that is accrued but not paid in cash
- IS NOT `not the interest coverage ratio itself`: not the interest coverage ratio itself

**`scheduled_amortization`** = `5928590.0` — *var:scheduled-debt-amortization*

Definition: Mandatory scheduled principal repayments on term debt during the period, representing contractually required debt reduction payments. In LBO structures, this typically refers to amortization on Term Loan A or other amortizing tranches. This is distinct from optional prepayments or bullet maturities and represents a fixed cash obligation that must be met from operating cash flow.

How used: Mandatory scheduled principal repayments on term debt during the period, representing contractually required debt reduction payments. In LBO structures, this typically refers to amortization on Term Loan A or other amortizing tranches. This is distinct from optional prepayments or bullet maturities and represents a fixed cash obligation that must be met from operating cash flow.

- IS NOT `not depreciation or amortization of intangible assets (which are non-cash accounting entries)`: not depreciation or amortization of intangible assets (which are non-cash accounting entries)
- IS NOT `not optional debt prepayments or sweeps`: not optional debt prepayments or sweeps
- IS NOT `not total debt outstanding`: not total debt outstanding
- IS NOT `not bullet maturity repayment`: not bullet maturity repayment
- IS NOT `not depreciation or amortization of intangible assets (which are non-cash accounting charges)`: not depreciation or amortization of intangible assets (which are non-cash accounting charges)
- IS NOT `not total debt repayment including optional prepayments`: not total debt repayment including optional prepayments
- IS NOT `not the entire principal balance of the debt`: not the entire principal balance of the debt
- IS NOT `not a sinking fund payment on bonds (though conceptually similar)`: not a sinking fund payment on bonds (though conceptually similar)

**`lease_payments`** = `9263583.0` — *var:lease-expense-2*

Definition: Total lease payments (operating and/or finance lease obligations) during the period, treated as a fixed financial charge in the FCCR denominator. Per the Encyclopedia of Financial Models, lease payments are fixed costs incurred in financing operations and, like interest payments, represent legal obligations. The fixed-charge coverage ratio adds lease expense to both numerator and denominator; this implementation treats lease payments as a denominator-only fixed charge since EBITDA already includes lease expense add-back.

How used: Total lease payments (operating and/or finance lease obligations) during the period, treated as a fixed financial charge in the FCCR denominator. Per the Encyclopedia of Financial Models, lease payments are fixed costs incurred in financing operations and, like interest payments, represent legal obligations. The fixed-charge coverage ratio adds lease expense to both numerator and denominator; this implementation treats lease payments as a denominator-only fixed charge since EBITDA already includes lease expense add-back.

- IS NOT `not the right-of-use asset value`: not the right-of-use asset value
- IS NOT `not the lease liability on the balance sheet`: not the lease liability on the balance sheet
- IS NOT `not only capital/finance lease payments (includes operating leases)`: not only capital/finance lease payments (includes operating leases)
- IS NOT `not depreciation of right-of-use assets`: not depreciation of right-of-use assets
- IS NOT `not the present value of future lease obligations (which is a balance sheet item)`: not the present value of future lease obligations (which is a balance sheet item)
- IS NOT `not only finance/capital lease payments (includes operating leases)`: not only finance/capital lease payments (includes operating leases)
- IS NOT `not interest expense on lease liabilities alone`: not interest expense on lease liabilities alone

**Output:** `-0.27686031471567524`
Fixed-charge coverage ratio

**Constraints (4):**

- [NEVER_STATED | hard] The denominator (interest + scheduled_amortization + lease_payments) must be strictly positive to avoid division by zero. A company with zero fixed charges would have an undefined FCCR.
- [NEVER_STATED | hard] Unlike the textbook fixed-charge coverage ratio which adds lease expense to both numerator and denominator (EBIT + Lease)/(Interest + Lease), this LBO variant uses (EBITDA - Capex - Cash Taxes) as the numerator, reflecting a cash-flow-based approach more common in leveraged finance covenant analysis.
- [NEVER_STATED | soft] This ratio is primarily used in leveraged finance and LBO contexts for covenant compliance testing. Lenders typically require FCCR above 1.0x to 1.2x as a minimum threshold.
- [NEVER_STATED | soft] Scheduled amortization and preferred dividends are after-tax obligations. Per the Encyclopedia of Financial Models, since debt principal repayment is paid on an after-tax basis, the fixed charge should ideally be converted to before-tax dollars. This implementation does not perform that gross-up, implying the numerator is already on a comparable after-tax cash flow basis.

**Edge Cases (4):**

- If denominator (interest + scheduled_amortization + lease_payments) equals zero, division by zero occurs.
- If EBITDA - capex - cash_taxes is negative, the ratio will be negative, indicating the company cannot cover its fixed charges from operating cash flow.
- If EBITDA - capex - cash_taxes equals zero, the ratio is zero, indicating no coverage.
- A ratio of exactly 1.0 means the company can just barely cover its fixed charges with no margin of safety.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:fixed_charge_coverage:01`
   Identify required inputs: ebitda, capex, cash_taxes, interest, scheduled_amortization, lease_payments.
1. **[applicability_check]** `rs:fixed_charge_coverage:02`
   Verify the following constraints before computing:
   - The denominator (interest + scheduled_amortization + lease_payments) must be strictly positive to avoid division by zero. A company with zero fixed charges would have an undefined FCCR.
   - Unlike the textbook fixed-charge coverage ratio which adds lease expense to both numerator and denominator (EBIT + Lease)/(Interest + Lease), this LBO variant uses (EBITDA - Capex - Cash Taxes) as the numerator, reflecting a cash-flow-based approach more common in leveraged finance covenant analysis.
   - This ratio is primarily used in leveraged finance and LBO contexts for covenant compliance testing. Lenders typically require FCCR above 1.0x to 1.2x as a minimum threshold.
   - Scheduled amortization and preferred dividends are after-tax obligations. Per the Encyclopedia of Financial Models, since debt principal repayment is paid on an after-tax basis, the fixed charge should ideally be converted to before-tax dollars. This implementation does not perform that gross-up, implying the numerator is already on a comparable after-tax cash flow basis.
1. **[computation]** `rs:fixed_charge_coverage:03`
   Apply the formula: Fixed-charge coverage ratio.
1. **[validation]** `rs:fixed_charge_coverage:04`
   Validate the result against the following edge cases:
   - If denominator (interest + scheduled_amortization + lease_payments) equals zero, division by zero occurs.
   - If EBITDA - capex - cash_taxes is negative, the ratio will be negative, indicating the company cannot cover its fixed charges from operating cash flow.
   - If EBITDA - capex - cash_taxes equals zero, the ratio is zero, indicating no coverage.
   - A ratio of exactly 1.0 means the company can just barely cover its fixed charges with no margin of safety.
1. **[decision]** `rs:fixed_charge_coverage:05`
   Return the computed result: Fixed-charge coverage ratio.

---

### Step 16: Exit Enterprise Value

`eq:exit-enterprise-value`

> Computes the enterprise value at exit in a leveraged buyout by multiplying the projected EBITDA at exit by an assumed EV/EBITDA exit multiple, a standard LBO exit valuation approach based on relative valuation methodology. Exit Enterprise Value = Exit EBITDA × Exit Multiple. This is a direct application of relative valuation where firm value is estimated by applying a market-derived multiple to an earnings metric.

**Formula:** Exit EV = Exit EBITDA * Exit Multiple

**Use case:** Applied in Private equity, venture capital & LBO. Feeds into: equity_value_at_exit.

**Inputs:**

**`exit_ebitda`** = `7370880.0` — *var:exit-ebitda*

Definition: The projected or forecasted EBITDA (Earnings Before Interest, Taxes, Depreciation, and Amortization) of the target company at the time of the planned exit event. This is typically the last twelve months (LTM) or next twelve months (NTM) EBITDA at the exit date, reflecting operational improvements, revenue growth, and margin expansion achieved during the holding period.

How used: The projected or forecasted EBITDA (Earnings Before Interest, Taxes, Depreciation, and Amortization) of the target company at the time of the planned exit event. This is typically the last twelve months (LTM) or next twelve months (NTM) EBITDA at the exit date, reflecting operational improvements, revenue growth, and margin expansion achieved during the holding period.

- IS NOT `not entry EBITDA (which is EBITDA at the time of acquisition)`: not entry EBITDA (which is EBITDA at the time of acquisition)
- IS NOT `not EBIT (which does not add back depreciation and amortization)`: not EBIT (which does not add back depreciation and amortization)
- IS NOT `not free cash flow (which deducts capex and working capital changes)`: not free cash flow (which deducts capex and working capital changes)
- IS NOT `not net income (which is after interest and taxes)`: not net income (which is after interest and taxes)
- IS NOT `Not the entry EBITDA at the time of acquisition (which is the starting EBITDA for the LBO)`: Not the entry EBITDA at the time of acquisition (which is the starting EBITDA for the LBO)
- IS NOT `Not EBIT (which excludes depreciation and amortization)`: Not EBIT (which excludes depreciation and amortization)
- IS NOT `Not net income (which is after interest, taxes, D&A)`: Not net income (which is after interest, taxes, D&A)
- IS NOT `Not free cash flow (which accounts for capex and working capital changes)`: Not free cash flow (which accounts for capex and working capital changes)

**`exit_multiple`** = `27.74` — *var:exit-multiple*

Definition: The assumed EV/EBITDA multiple applied at exit to determine the enterprise value at which the sponsor sells the company. This is a key assumption in LBO modeling, often benchmarked against entry multiples, comparable company trading multiples, and precedent transaction multiples. Per relative valuation methodology, the numerator (EV) and denominator (EBITDA) should be consistent — EV captures value to all capital providers, and EBITDA is a pre-interest metric.

How used: The assumed EV/EBITDA multiple applied at exit to determine the enterprise value at which the sponsor sells the company. This is a key assumption in LBO modeling, often benchmarked against entry multiples, comparable company trading multiples, and precedent transaction multiples. Per relative valuation methodology, the numerator (EV) and denominator (EBITDA) should be consistent — EV captures value to all capital providers, and EBITDA is a pre-interest metric.

- IS NOT `not the entry multiple (which is the acquisition valuation multiple)`: not the entry multiple (which is the acquisition valuation multiple)
- IS NOT `not a P/E ratio (which is price-to-earnings, an equity multiple)`: not a P/E ratio (which is price-to-earnings, an equity multiple)
- IS NOT `not a leverage multiple (debt/EBITDA)`: not a leverage multiple (debt/EBITDA)
- IS NOT `not a cap rate (used in real estate)`: not a cap rate (used in real estate)
- IS NOT `Not the entry multiple (which is the acquisition EV/EBITDA multiple)`: Not the entry multiple (which is the acquisition EV/EBITDA multiple)
- IS NOT `Not a P/E ratio (which uses equity value and net income)`: Not a P/E ratio (which uses equity value and net income)
- IS NOT `Not a revenue multiple (EV/Revenue)`: Not a revenue multiple (EV/Revenue)
- IS NOT `Not the equity check multiple (equity/EBITDA)`: Not the equity check multiple (equity/EBITDA)
- IS NOT `Not a discount rate or cost of capital`: Not a discount rate or cost of capital
- IS NOT `Not the Gordon growth model perpetuity factor 1/(WACC-g)`: Not the Gordon growth model perpetuity factor 1/(WACC-g)
- IS NOT `Not a price-to-earnings ratio unless specifically applied to earnings`: Not a price-to-earnings ratio unless specifically applied to earnings
- IS NOT `Not a leverage ratio or debt multiple`: Not a leverage ratio or debt multiple
- IS NOT `not the P/E ratio applied to earnings per share (which values equity, not enterprise value)`: not the P/E ratio applied to earnings per share (which values equity, not enterprise value)
- IS NOT `not the perpetual growth rate used in the Gordon growth terminal value method`: not the perpetual growth rate used in the Gordon growth terminal value method
- IS NOT `not the discount rate or WACC used to present-value future cash flows`: not the discount rate or WACC used to present-value future cash flows
- IS NOT `not a leverage ratio such as debt-to-equity`: not a leverage ratio such as debt-to-equity

**Output:** `204468211.2`
Exit EV = Exit EBITDA * Exit Multiple

**Constraints (3):**

- [NEVER_STATED | soft] In LBO modeling, the exit multiple is often assumed equal to the entry multiple (no multiple expansion or contraction) as a base case, with sensitivity analysis around this assumption.
- [NEVER_STATED | hard] Exit Enterprise Value = Exit EBITDA × Exit Multiple. This is a direct application of relative valuation where firm value is estimated by applying a market-derived multiple to an earnings metric.
- [NEVER_STATED | soft] Per the Encyclopedia of Financial Models, when using firm value (enterprise value) as the numerator, the denominator should be a metric generated from total capital (like EBITDA), ensuring consistency between numerator and denominator.

**Edge Cases (4):**

- If exit_ebitda is zero, exit enterprise value is zero regardless of the multiple.
- If exit_multiple is zero, exit enterprise value is zero.
- If exit_ebitda is negative and exit_multiple is positive, the result is a negative enterprise value, which is economically problematic.
- Very high exit multiples combined with high EBITDA can produce unrealistically large enterprise values.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:exit_enterprise_value:01`
   Identify required inputs: exit_ebitda, exit_multiple.
1. **[applicability_check]** `rs:exit_enterprise_value:02`
   Verify the following constraints before computing:
   - In LBO modeling, the exit multiple is often assumed equal to the entry multiple (no multiple expansion or contraction) as a base case, with sensitivity analysis around this assumption.
   - Exit Enterprise Value = Exit EBITDA × Exit Multiple. This is a direct application of relative valuation where firm value is estimated by applying a market-derived multiple to an earnings metric.
   - Per the Encyclopedia of Financial Models, when using firm value (enterprise value) as the numerator, the denominator should be a metric generated from total capital (like EBITDA), ensuring consistency between numerator and denominator.
1. **[computation]** `rs:exit_enterprise_value:03`
   Apply the formula: Exit EV = Exit EBITDA * Exit Multiple.
1. **[validation]** `rs:exit_enterprise_value:04`
   Validate the result against the following edge cases:
   - If exit_ebitda is zero, exit enterprise value is zero regardless of the multiple.
   - If exit_multiple is zero, exit enterprise value is zero.
   - If exit_ebitda is negative and exit_multiple is positive, the result is a negative enterprise value, which is economically problematic.
   - Very high exit multiples combined with high EBITDA can produce unrealistically large enterprise values.
1. **[decision]** `rs:exit_enterprise_value:05`
   Return the computed result: Exit EV = Exit EBITDA * Exit Multiple.

---

### Step 17: Ebitda Margin

`eq:ebitda-margin`

> Computes the EBITDA margin, a profitability ratio (component percentage) that expresses Earnings Before Interest, Taxes, Depreciation, and Amortization as a proportion of total revenue, measuring operating profitability before non-cash charges and financing/tax effects. Revenue must be non-zero to avoid division by zero.

**Formula:** EBITDA Margin = EBITDA / Revenue

**Use case:** Applied in Accounting & financial statement analysis. EBITDA margin is most meaningful for non-financial operating companies. For financial institutions (banks, insurers), EBITDA is less relevant because interest is an operating expense.

**Inputs:**

**`ebitda_val`** = `11868208.0` — *var:ebitda*

Definition: Earnings Before Interest, Taxes, Depreciation, and Amortization for the relevant period. This is the primary measure of operating cash generation capacity used in leveraged finance credit analysis. It should be the cash EBITDA figure, potentially adjusted for non-recurring items per the credit agreement definition.

How used: Earnings Before Interest, Taxes, Depreciation, and Amortization (EBITDA), a measure of operating cash earnings that adds back depreciation and amortization to EBIT (operating earnings). Per the Encyclopedia of Financial Models, EBITDA is commonly used as a proxy for operating cash flow, though it ignores changes in working capital and capital expenditures. This is the absolute monetary amount for the reporting period.

- IS NOT `not EBIT (which deducts depreciation and amortization)`: not EBIT (which deducts depreciation and amortization)
- IS NOT `not net income`: not net income
- IS NOT `not free cash flow (which deducts capex and other items)`: not free cash flow (which deducts capex and other items)
- IS NOT `not revenue`: not revenue
- IS NOT `Not EBIT (which deducts D&A)`: Not EBIT (which deducts D&A)
- IS NOT `Not net income`: Not net income
- IS NOT `Not free cash flow (which deducts capex and interest)`: Not free cash flow (which deducts capex and interest)
- IS NOT `Not revenue`: Not revenue
- IS NOT `Not EBIT (which does not add back depreciation and amortization)`: Not EBIT (which does not add back depreciation and amortization)
- IS NOT `Not operating cash flow (which includes working capital changes)`: Not operating cash flow (which includes working capital changes)
- IS NOT `Not net income (which is after interest, taxes, depreciation, and amortization)`: Not net income (which is after interest, taxes, depreciation, and amortization)
- IS NOT `Not gross profit (which only deducts cost of goods sold from revenue)`: Not gross profit (which only deducts cost of goods sold from revenue)
- IS NOT `not EBIT (which does not add back depreciation and amortization)`: not EBIT (which does not add back depreciation and amortization)
- IS NOT `not net income (which is after interest, taxes, depreciation, and amortization)`: not net income (which is after interest, taxes, depreciation, and amortization)
- IS NOT `not cash flow from operations (which includes working capital changes)`: not cash flow from operations (which includes working capital changes)
- IS NOT `not free cash flow (which deducts capital expenditures)`: not free cash flow (which deducts capital expenditures)
- IS NOT `not the equity investment amount (which is the numerator)`: not the equity investment amount (which is the numerator)
- IS NOT `not EBIT (which excludes D&A addback)`: not EBIT (which excludes D&A addback)
- IS NOT `not free cash flow`: not free cash flow
- IS NOT `not enterprise value`: not enterprise value
- IS NOT `Not the equity contribution (which is the numerator)`: Not the equity contribution (which is the numerator)
- IS NOT `Not the enterprise value (which is EBITDA × entry multiple)`: Not the enterprise value (which is EBITDA × entry multiple)
- IS NOT `Not EBIT (which excludes D&A)`: Not EBIT (which excludes D&A)
- IS NOT `Not free cash flow or net income`: Not free cash flow or net income
- IS NOT `not EBIT (which subtracts depreciation and amortization)`: not EBIT (which subtracts depreciation and amortization)
- IS NOT `not net income (which is after interest, taxes, D&A)`: not net income (which is after interest, taxes, D&A)
- IS NOT `not operating cash flow (which includes working capital changes)`: not operating cash flow (which includes working capital changes)
- IS NOT `not revenue/sales`: not revenue/sales
- IS NOT `Not EBIT (which subtracts depreciation and amortization from EBITDA)`: Not EBIT (which subtracts depreciation and amortization from EBITDA)
- IS NOT `Not net income (which is after interest, taxes, and all non-cash charges)`: Not net income (which is after interest, taxes, and all non-cash charges)
- IS NOT `Not free cash flow (which deducts capital expenditures and changes in working capital)`: Not free cash flow (which deducts capital expenditures and changes in working capital)
- IS NOT `Not revenue/sales (which is the top line before any expenses)`: Not revenue/sales (which is the top line before any expenses)
- IS NOT `not net income (which is after interest and taxes)`: not net income (which is after interest and taxes)
- IS NOT `not free cash flow (which already deducts capex and taxes)`: not free cash flow (which already deducts capex and taxes)
- IS NOT `not adjusted EBITDA (which may include add-backs for non-recurring items)`: not adjusted EBITDA (which may include add-backs for non-recurring items)
- IS NOT `not net income (which is after interest, taxes, and all charges)`: not net income (which is after interest, taxes, and all charges)
- CONFUSABLE WITH `var:fcff`: EBITDA and FCFF appear as outputs of equations that share inputs

**`revenue`** = `6077934.0` — *var:total-revenue-2*

Definition: Total net sales or revenue for the period, representing the gross inflows from the firm's primary business activities. In the Altman Z-score, X5 = Revenue / Total Assets is the total asset turnover ratio, measuring the sales-generating ability of the firm's assets. Per the Encyclopedia of Financial Models (p. 558), total asset turnover indicates how many times during the year the value of total assets is generated in revenues.

How used: Total revenue (net sales) for the reporting period, representing the gross inflow of economic benefits from the firm's ordinary business activities. Per the Encyclopedia of Financial Models, revenue is the benchmark denominator in common-size income statement analysis and profitability margin calculations.

- IS NOT `Not gross profit (which is revenue minus COGS)`: Not gross profit (which is revenue minus COGS)
- IS NOT `Not net income (which is after all expenses)`: Not net income (which is after all expenses)
- IS NOT `Not EBIT (which is revenue minus operating expenses)`: Not EBIT (which is revenue minus operating expenses)
- IS NOT `Not gross profit (which deducts COGS from revenue)`: Not gross profit (which deducts COGS from revenue)
- IS NOT `Not operating income`: Not operating income
- IS NOT `Not cash receipts (revenue is accrual-based)`: Not cash receipts (revenue is accrual-based)
- IS NOT `Not net income (which is the bottom line after all expenses)`: Not net income (which is the bottom line after all expenses)
- IS NOT `Not COGS (which is the cost side, not the revenue side)`: Not COGS (which is the cost side, not the revenue side)
- IS NOT `Not operating income or EBIT`: Not operating income or EBIT
- IS NOT `Not gross profit (which is revenue minus cost of goods sold)`: Not gross profit (which is revenue minus cost of goods sold)
- IS NOT `Not operating income or EBIT (which deducts operating expenses)`: Not operating income or EBIT (which deducts operating expenses)
- IS NOT `Not net income (which is after all expenses and taxes)`: Not net income (which is after all expenses and taxes)
- IS NOT `Not cash receipts from customers (which is a cash flow measure)`: Not cash receipts from customers (which is a cash flow measure)
- IS NOT `Not cash receipts from customers (a cash flow statement line item that may differ from accrual revenue)`: Not cash receipts from customers (a cash flow statement line item that may differ from accrual revenue)
- IS NOT `Not gross profit`: Not gross profit
- IS NOT `Not total assets`: Not total assets
- IS NOT `not total assets`: not total assets
- IS NOT `not gross profit`: not gross profit
- IS NOT `not operating cash flow itself`: not operating cash flow itself
- IS NOT `not total cash receipts from customers (which may differ from accrual-based revenue)`: not total cash receipts from customers (which may differ from accrual-based revenue)
- IS NOT `Not net income or profit (which is after all costs)`: Not net income or profit (which is after all costs)
- IS NOT `Not gross profit (which deducts COGS, including some fixed manufacturing costs)`: Not gross profit (which deducts COGS, including some fixed manufacturing costs)
- IS NOT `Not contribution margin itself`: Not contribution margin itself
- IS NOT `Not revenue per unit — this is total revenue`: Not revenue per unit — this is total revenue
- IS NOT `not gross profit (which has already deducted cost of goods sold)`: not gross profit (which has already deducted cost of goods sold)
- IS NOT `not net income (which deducts all costs including fixed costs and taxes)`: not net income (which deducts all costs including fixed costs and taxes)
- IS NOT `not EBITDA or operating income`: not EBITDA or operating income
- IS NOT `not revenue per unit (this is total revenue, not unit price)`: not revenue per unit (this is total revenue, not unit price)
- IS NOT `Not net income`: Not net income
- IS NOT `Not contribution margin`: Not contribution margin
- IS NOT `Not revenue per unit`: Not revenue per unit
- IS NOT `Not a different period's revenue than that used to compute contribution_margin`: Not a different period's revenue than that used to compute contribution_margin
- IS NOT `not net income or profit`: not net income or profit
- IS NOT `not revenue per unit`: not revenue per unit
- IS NOT `not the contribution margin itself`: not the contribution margin itself
- IS NOT `Not gross revenue before returns and allowances (net revenue is the standard input)`: Not gross revenue before returns and allowances (net revenue is the standard input)
- IS NOT `Not COGS (which is the cost side, used in DIO and DPO calculations instead)`: Not COGS (which is the cost side, used in DIO and DPO calculations instead)
- IS NOT `Not operating income (which is revenue minus operating expenses)`: Not operating income (which is revenue minus operating expenses)
- IS NOT `Not credit sales only (which would be theoretically ideal but is rarely separately disclosed)`: Not credit sales only (which would be theoretically ideal but is rarely separately disclosed)
- IS NOT `Not cost of goods sold (which is the cost of production, not the sales revenue)`: Not cost of goods sold (which is the cost of production, not the sales revenue)
- IS NOT `Not EBIT (which is revenue minus COGS and operating expenses)`: Not EBIT (which is revenue minus COGS and operating expenses)
- IS NOT `Not accounts receivable (which is the balance sheet item, not the income statement flow)`: Not accounts receivable (which is the balance sheet item, not the income statement flow)
- IS NOT `Not gross revenue before returns and allowances (unless the firm reports net revenue as revenue)`: Not gross revenue before returns and allowances (unless the firm reports net revenue as revenue)
- IS NOT `Not cash receipts (revenue is accrual-based, not cash-based)`: Not cash receipts (revenue is accrual-based, not cash-based)
- IS NOT `not gross profit (which is revenue minus COGS only)`: not gross profit (which is revenue minus COGS only)
- IS NOT `not net income (which is the bottom line after all expenses)`: not net income (which is the bottom line after all expenses)
- IS NOT `not operating income or EBIT (which is revenue minus operating expenses)`: not operating income or EBIT (which is revenue minus operating expenses)
- IS NOT `not cash receipts (revenue is recognized on an accrual basis, not necessarily when cash is received)`: not cash receipts (revenue is recognized on an accrual basis, not necessarily when cash is received)
- IS NOT `Not cash receipts from customers (which is a cash flow statement item)`: Not cash receipts from customers (which is a cash flow statement item)
- IS NOT `not gross profit (which is revenue minus cost of goods sold)`: not gross profit (which is revenue minus cost of goods sold)
- IS NOT `not net income (which is revenue minus all expenses)`: not net income (which is revenue minus all expenses)
- IS NOT `not operating income or EBIT`: not operating income or EBIT
- IS NOT `not total assets (a balance sheet item)`: not total assets (a balance sheet item)
- IS NOT `not EBITDA (which deducts operating expenses excluding D&A)`: not EBITDA (which deducts operating expenses excluding D&A)
- IS NOT `not gross profit (which deducts cost of goods sold)`: not gross profit (which deducts cost of goods sold)
- IS NOT `not net income`: not net income
- IS NOT `not operating income`: not operating income
- IS NOT `Not EBITDA (which deducts cost of goods sold and operating expenses from revenue)`: Not EBITDA (which deducts cost of goods sold and operating expenses from revenue)
- IS NOT `Not gross profit (which deducts only cost of goods sold)`: Not gross profit (which deducts only cost of goods sold)
- IS NOT `Not free cash flow`: Not free cash flow
- IS NOT `Not gross profit (revenue minus COGS)`: Not gross profit (revenue minus COGS)
- IS NOT `Not COGS (which is the cost side)`: Not COGS (which is the cost side)
- IS NOT `Not COGS (which is used in inventory and payables turnover ratios)`: Not COGS (which is used in inventory and payables turnover ratios)
- IS NOT `Not cash receipts from customers`: Not cash receipts from customers
- IS NOT `not free cash flow itself`: not free cash flow itself
- IS NOT `not operating cash flow`: not operating cash flow
- IS NOT `Not Gross Profit (which is revenue minus COGS)`: Not Gross Profit (which is revenue minus COGS)
- IS NOT `Not Operating Revenue only (should include all primary business revenue)`: Not Operating Revenue only (should include all primary business revenue)
- IS NOT `Not Cash Receipts (accrual-based measure)`: Not Cash Receipts (accrual-based measure)
- IS NOT `Not Total Income including non-operating items`: Not Total Income including non-operating items
- IS NOT `Not gross profit (which is the numerator of this ratio)`: Not gross profit (which is the numerator of this ratio)
- IS NOT `Not total income including non-operating items`: Not total income including non-operating items
- IS NOT `Not cash receipts`: Not cash receipts
- IS NOT `Not cost of goods sold`: Not cost of goods sold
- IS NOT `Not Gross Revenue (which is before returns and allowances)`: Not Gross Revenue (which is before returns and allowances)
- IS NOT `Not Operating Income (which is after deducting operating expenses)`: Not Operating Income (which is after deducting operating expenses)
- IS NOT `Not Total Income (which may include non-operating income like investment gains)`: Not Total Income (which may include non-operating income like investment gains)
- IS NOT `Not Cash Receipts (revenue is accrual-based, not cash-based)`: Not Cash Receipts (revenue is accrual-based, not cash-based)
- IS NOT `Not gross revenue before returns and allowances (unless already netted)`: Not gross revenue before returns and allowances (unless already netted)
- IS NOT `Not operating income (which deducts operating expenses from gross profit)`: Not operating income (which deducts operating expenses from gross profit)
- IS NOT `Not total income (which may include non-operating income such as investment gains)`: Not total income (which may include non-operating income such as investment gains)
- IS NOT `Not Operating Income (which is after operating expenses)`: Not Operating Income (which is after operating expenses)
- IS NOT `Not Cash Receipts (revenue is accrual-based)`: Not Cash Receipts (revenue is accrual-based)
- IS NOT `Not Total Income including other comprehensive income`: Not Total Income including other comprehensive income
- IS NOT `Not gross profit (which already deducts COGS from revenue)`: Not gross profit (which already deducts COGS from revenue)
- IS NOT `Not total income including other comprehensive income`: Not total income including other comprehensive income
- IS NOT `Not operating cash flow`: Not operating cash flow
- IS NOT `Not total income (which may include non-operating income)`: Not total income (which may include non-operating income)
- IS NOT `not gross profit (revenue minus COGS)`: not gross profit (revenue minus COGS)
- IS NOT `not total assets (balance sheet item used in return on assets)`: not total assets (balance sheet item used in return on assets)
- IS NOT `not shareholders' equity`: not shareholders' equity
- IS NOT `Not EBIT or EBITDA`: Not EBIT or EBITDA
- IS NOT `not total assets (used in return on assets, a balance sheet item)`: not total assets (used in return on assets, a balance sheet item)
- IS NOT `Not net income (which is revenue minus all expenses)`: Not net income (which is revenue minus all expenses)
- IS NOT `Not EBITDA or EBIT (which are intermediate profitability measures)`: Not EBITDA or EBIT (which are intermediate profitability measures)
- IS NOT `Not revenue per share (this is total firm-level revenue)`: Not revenue per share (this is total firm-level revenue)
- IS NOT `Not EBITDA or EBIT`: Not EBITDA or EBIT
- IS NOT `Not cost of goods sold (which is used for inventory turnover, not receivables turnover)`: Not cost of goods sold (which is used for inventory turnover, not receivables turnover)
- IS NOT `Not credit sales only (ideally only credit sales should be used, but total revenue is the common proxy)`: Not credit sales only (ideally only credit sales should be used, but total revenue is the common proxy)
- IS NOT `Not gross sales (before returns and allowances)`: Not gross sales (before returns and allowances)
- IS NOT `Not cost of goods sold (which is used in inventory turnover, not receivables turnover)`: Not cost of goods sold (which is used in inventory turnover, not receivables turnover)
- IS NOT `Not cash collections (which is the actual cash received, not accrual-based revenue)`: Not cash collections (which is the actual cash received, not accrual-based revenue)
- IS NOT `Not operating income or net income`: Not operating income or net income

**Output:** `1.9526714176231594`
EBITDA Margin = EBITDA / Revenue

**Constraints (4):**

- [NEVER_STATED | hard] Revenue must be non-zero to avoid division by zero.
- [NEVER_STATED | soft] EBITDA margin is typically expressed as a decimal (e.g., 0.20 for 20%). The function returns a raw ratio, not a percentage.
- [NEVER_STATED | soft] EBITDA margin is most meaningful for non-financial operating companies. For financial institutions (banks, insurers), EBITDA is less relevant because interest is an operating expense.
- [NEVER_STATED | hard] EBITDA = EBIT + Depreciation + Amortization. Both ebitda_val and revenue should be measured over the same fiscal period.

**Edge Cases (4):**

- If revenue is zero, division by zero occurs (returns inf or raises error).
- If EBITDA is negative, the margin is negative, indicating the firm cannot cover operating costs before non-cash charges.
- If EBITDA equals revenue, margin is 1.0 (100%), implying zero COGS and operating expenses before D&A.
- If EBITDA exceeds revenue, margin exceeds 1.0, which is unusual but possible with significant other operating income.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:ebitda_margin:01`
   Identify required inputs: ebitda_val, revenue.
1. **[applicability_check]** `rs:ebitda_margin:02`
   Verify the following constraints before computing:
   - Revenue must be non-zero to avoid division by zero.
   - EBITDA margin is typically expressed as a decimal (e.g., 0.20 for 20%). The function returns a raw ratio, not a percentage.
   - EBITDA margin is most meaningful for non-financial operating companies. For financial institutions (banks, insurers), EBITDA is less relevant because interest is an operating expense.
   - EBITDA = EBIT + Depreciation + Amortization. Both ebitda_val and revenue should be measured over the same fiscal period.
1. **[computation]** `rs:ebitda_margin:03`
   Apply the formula: EBITDA Margin = EBITDA / Revenue.
1. **[validation]** `rs:ebitda_margin:04`
   Validate the result against the following edge cases:
   - If revenue is zero, division by zero occurs (returns inf or raises error).
   - If EBITDA is negative, the margin is negative, indicating the firm cannot cover operating costs before non-cash charges.
   - If EBITDA equals revenue, margin is 1.0 (100%), implying zero COGS and operating expenses before D&A.
   - If EBITDA exceeds revenue, margin exceeds 1.0, which is unusual but possible with significant other operating income.
1. **[decision]** `rs:ebitda_margin:05`
   Return the computed result: EBITDA Margin = EBITDA / Revenue.

---

### Step 18: Ev Over Ebitda

`eq:ev-over-ebitda`

> Computes the EV/EBITDA valuation multiple, which divides enterprise value by earnings before interest, taxes, depreciation, and amortization, widely used to compare firms across different capital structures and tax regimes because EBITDA is a pre-interest, pre-tax, pre-depreciation metric available to all capital providers.

**Formula:** Enterprise Value / EBITDA

**Use case:** Applied in Corporate finance, valuation & capital budgeting. EV/EBITDA is most meaningful for non-financial firms. Banks and insurance companies have interest as an operating item, making EBITDA less meaningful, as noted in Copeland, Koller, and Murrin (2000).

**Inputs:**

**`enterprise_value_val`** = `5721.11` — *var:enterprise-value*

Definition: Enterprise value (EV) of the firm, representing the total value of the firm's operations. In the FCF valuation framework (Encyclopedia of Financial Models, Table 8), this corresponds to the value of operations plus non-operating assets, or equivalently the present value of all expected future free cash flows discounted at WACC plus non-operating asset value. This is the starting point from which senior claims are deducted to arrive at equity value.

How used: Enterprise value of the firm, computed as market capitalization plus net debt plus preferred stock plus minority interest. This is the total value of the firm available to all capital providers, as defined in the enterprise_value function and consistent with the Encyclopedia of Financial Models definition.

- IS NOT `not equity value (which is the residual after deducting senior claims)`: not equity value (which is the residual after deducting senior claims)
- IS NOT `not total assets (an accounting concept)`: not total assets (an accounting concept)
- IS NOT `not market capitalization (which is equity value only)`: not market capitalization (which is equity value only)
- IS NOT `not value of operations alone (which excludes non-operating assets)`: not value of operations alone (which excludes non-operating assets)
- IS NOT `Not market capitalization alone (which only reflects equity value)`: Not market capitalization alone (which only reflects equity value)
- IS NOT `Not total assets (which is an accounting measure on the balance sheet)`: Not total assets (which is an accounting measure on the balance sheet)
- IS NOT `Not equity value (which excludes the claims of debt holders)`: Not equity value (which excludes the claims of debt holders)
- IS NOT `Not book value of equity (which is an accounting measure)`: Not book value of equity (which is an accounting measure)
- IS NOT `Not market capitalization alone (which excludes debt and cash adjustments)`: Not market capitalization alone (which excludes debt and cash adjustments)
- IS NOT `Not total assets (which is a balance sheet concept including all assets)`: Not total assets (which is a balance sheet concept including all assets)
- IS NOT `Not equity value (which is only the residual claim after debt)`: Not equity value (which is only the residual claim after debt)
- IS NOT `Not book value of the firm`: Not book value of the firm
- IS NOT `not market capitalization alone (which excludes debt claims)`: not market capitalization alone (which excludes debt claims)
- IS NOT `not equity value (which is only the residual claim)`: not equity value (which is only the residual claim)
- IS NOT `not total assets (which is a balance sheet concept)`: not total assets (which is a balance sheet concept)
- IS NOT `Not market capitalization alone (which excludes debt and other claims)`: Not market capitalization alone (which excludes debt and other claims)
- IS NOT `Not total assets (which is a balance sheet concept, not a market-based valuation)`: Not total assets (which is a balance sheet concept, not a market-based valuation)
- IS NOT `Not equity value per share`: Not equity value per share
- IS NOT `not equity value`: not equity value
- IS NOT `not total assets`: not total assets
- IS NOT `Not market capitalization alone (the Encyclopedia explicitly warns that price/sales ignores differences in leverage between firms)`: Not market capitalization alone (the Encyclopedia explicitly warns that price/sales ignores differences in leverage between firms)
- IS NOT `Not total assets from the balance sheet`: Not total assets from the balance sheet
- CONFUSABLE WITH `var:wacc`: Enterprise Value and WACC appear as outputs of equations that share inputs

**`ebitda_val`** = `11868208.0` — *var:ebitda*

Definition: Earnings Before Interest, Taxes, Depreciation, and Amortization for the relevant period. This is the primary measure of operating cash generation capacity used in leveraged finance credit analysis. It should be the cash EBITDA figure, potentially adjusted for non-recurring items per the credit agreement definition.

How used: Earnings Before Interest, Taxes, Depreciation, and Amortization (EBITDA) for the relevant period (typically trailing twelve months or projected fiscal year). EBITDA is a pre-capital-structure earnings measure that approximates operating cash flow before capital expenditures, making it consistent with enterprise value in the numerator per the consistency principle cited in Damodaran (2006).

- IS NOT `not EBIT (which deducts depreciation and amortization)`: not EBIT (which deducts depreciation and amortization)
- IS NOT `not net income`: not net income
- IS NOT `not free cash flow (which deducts capex and other items)`: not free cash flow (which deducts capex and other items)
- IS NOT `not revenue`: not revenue
- IS NOT `Not EBIT (which deducts D&A)`: Not EBIT (which deducts D&A)
- IS NOT `Not net income`: Not net income
- IS NOT `Not free cash flow (which deducts capex and interest)`: Not free cash flow (which deducts capex and interest)
- IS NOT `Not revenue`: Not revenue
- IS NOT `Not EBIT (which does not add back depreciation and amortization)`: Not EBIT (which does not add back depreciation and amortization)
- IS NOT `Not operating cash flow (which includes working capital changes)`: Not operating cash flow (which includes working capital changes)
- IS NOT `Not net income (which is after interest, taxes, depreciation, and amortization)`: Not net income (which is after interest, taxes, depreciation, and amortization)
- IS NOT `Not gross profit (which only deducts cost of goods sold from revenue)`: Not gross profit (which only deducts cost of goods sold from revenue)
- IS NOT `not EBIT (which does not add back depreciation and amortization)`: not EBIT (which does not add back depreciation and amortization)
- IS NOT `not net income (which is after interest, taxes, depreciation, and amortization)`: not net income (which is after interest, taxes, depreciation, and amortization)
- IS NOT `not cash flow from operations (which includes working capital changes)`: not cash flow from operations (which includes working capital changes)
- IS NOT `not free cash flow (which deducts capital expenditures)`: not free cash flow (which deducts capital expenditures)
- IS NOT `not the equity investment amount (which is the numerator)`: not the equity investment amount (which is the numerator)
- IS NOT `not EBIT (which excludes D&A addback)`: not EBIT (which excludes D&A addback)
- IS NOT `not free cash flow`: not free cash flow
- IS NOT `not enterprise value`: not enterprise value
- IS NOT `Not the equity contribution (which is the numerator)`: Not the equity contribution (which is the numerator)
- IS NOT `Not the enterprise value (which is EBITDA × entry multiple)`: Not the enterprise value (which is EBITDA × entry multiple)
- IS NOT `Not EBIT (which excludes D&A)`: Not EBIT (which excludes D&A)
- IS NOT `Not free cash flow or net income`: Not free cash flow or net income
- IS NOT `not EBIT (which subtracts depreciation and amortization)`: not EBIT (which subtracts depreciation and amortization)
- IS NOT `not net income (which is after interest, taxes, D&A)`: not net income (which is after interest, taxes, D&A)
- IS NOT `not operating cash flow (which includes working capital changes)`: not operating cash flow (which includes working capital changes)
- IS NOT `not revenue/sales`: not revenue/sales
- IS NOT `Not EBIT (which subtracts depreciation and amortization from EBITDA)`: Not EBIT (which subtracts depreciation and amortization from EBITDA)
- IS NOT `Not net income (which is after interest, taxes, and all non-cash charges)`: Not net income (which is after interest, taxes, and all non-cash charges)
- IS NOT `Not free cash flow (which deducts capital expenditures and changes in working capital)`: Not free cash flow (which deducts capital expenditures and changes in working capital)
- IS NOT `Not revenue/sales (which is the top line before any expenses)`: Not revenue/sales (which is the top line before any expenses)
- IS NOT `not net income (which is after interest and taxes)`: not net income (which is after interest and taxes)
- IS NOT `not free cash flow (which already deducts capex and taxes)`: not free cash flow (which already deducts capex and taxes)
- IS NOT `not adjusted EBITDA (which may include add-backs for non-recurring items)`: not adjusted EBITDA (which may include add-backs for non-recurring items)
- IS NOT `not net income (which is after interest, taxes, and all charges)`: not net income (which is after interest, taxes, and all charges)
- CONFUSABLE WITH `var:fcff`: EBITDA and FCFF appear as outputs of equations that share inputs

**Output:** `0.00048205339845745873`
Enterprise Value / EBITDA

**Constraints (3):**

- [NEVER_STATED | hard] EV/EBITDA is capital-structure neutral: the numerator (EV) includes all claims, and the denominator (EBITDA) is before interest expense, ensuring consistency per Damodaran's principle that numerator and denominator should reflect the same set of claimants.
- [NEVER_STATED | soft] EV/EBITDA is most meaningful for non-financial firms. Banks and insurance companies have interest as an operating item, making EBITDA less meaningful, as noted in Copeland, Koller, and Murrin (2000).
- [NEVER_STATED | hard] EBITDA should correspond to the same fiscal period (FY0 or FY1) as the enterprise value measurement date for temporal consistency.

**Edge Cases (3):**

- If ebitda_val is zero, division by zero occurs and the function will raise an error or return infinity.
- If ebitda_val is negative (loss-making firm), the resulting negative multiple is not economically meaningful for standard relative valuation.
- If enterprise_value_val is negative (net cash exceeds market cap), the multiple is negative even with positive EBITDA, suggesting the market values operating assets below zero.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:ev_over_ebitda:01`
   Identify required inputs: enterprise_value_val, ebitda_val.
1. **[applicability_check]** `rs:ev_over_ebitda:02`
   Verify the following constraints before computing:
   - EV/EBITDA is capital-structure neutral: the numerator (EV) includes all claims, and the denominator (EBITDA) is before interest expense, ensuring consistency per Damodaran's principle that numerator and denominator should reflect the same set of claimants.
   - EV/EBITDA is most meaningful for non-financial firms. Banks and insurance companies have interest as an operating item, making EBITDA less meaningful, as noted in Copeland, Koller, and Murrin (2000).
   - EBITDA should correspond to the same fiscal period (FY0 or FY1) as the enterprise value measurement date for temporal consistency.
1. **[computation]** `rs:ev_over_ebitda:03`
   Apply the formula: Enterprise Value / EBITDA.
1. **[validation]** `rs:ev_over_ebitda:04`
   Validate the result against the following edge cases:
   - If ebitda_val is zero, division by zero occurs and the function will raise an error or return infinity.
   - If ebitda_val is negative (loss-making firm), the resulting negative multiple is not economically meaningful for standard relative valuation.
   - If enterprise_value_val is negative (net cash exceeds market cap), the multiple is negative even with positive EBITDA, suggesting the market values operating assets below zero.
1. **[decision]** `rs:ev_over_ebitda:05`
   Return the computed result: Enterprise Value / EBITDA.

---

### Step 19: Combined Leverage

`eq:combined-leverage`

> Computes the Degree of Combined Leverage (DCL), which measures the total sensitivity of earnings per share (EPS) to a percentage change in sales, by multiplying the Degree of Operating Leverage (DOL) by the Degree of Financial Leverage (DFL): DCL = DOL × DFL. DCL = DOL × DFL, which equivalently equals %ΔEPS / %ΔSales. This is a point estimate valid at a specific level of sales and EBIT.

**Formula:** Combined leverage: DCL = DOL x DFL

**Use case:** Applied in Corporate finance, valuation & capital budgeting. The combined leverage framework assumes a linear cost structure (fixed costs are truly fixed, variable costs are proportional to sales) and that interest expense is fixed. It does not account for nonlinear cost behavior or variable-rate debt.

**Inputs:**

**`degree_of_operating_leverage`** = `4.37` — *var:dol*

Definition: The Degree of Operating Leverage (DOL), defined as the percentage change in EBIT for a given percentage change in sales revenue. DOL = %ΔEBIT / %ΔSales. At a given level of sales, DOL = (Sales − Variable Costs) / (Sales − Variable Costs − Fixed Costs) = Contribution Margin / EBIT. It captures the amplification of sales variability caused by fixed operating costs.

How used: The Degree of Operating Leverage (DOL), defined as the percentage change in EBIT for a given percentage change in sales revenue. DOL = %ΔEBIT / %ΔSales. At a given level of sales, DOL = (Sales − Variable Costs) / (Sales − Variable Costs − Fixed Costs) = Contribution Margin / EBIT. It captures the amplification of sales variability caused by fixed operating costs.

- IS NOT `Not the Degree of Financial Leverage (DFL)`: Not the Degree of Financial Leverage (DFL)
- IS NOT `Not the operating margin (EBIT/Sales)`: Not the operating margin (EBIT/Sales)
- IS NOT `Not the fixed cost ratio`: Not the fixed cost ratio
- IS NOT `Not the contribution margin ratio`: Not the contribution margin ratio
- IS NOT `Not the fixed-to-variable cost ratio`: Not the fixed-to-variable cost ratio

**`degree_of_financial_leverage`** = `4.66` — *var:dfl*

Definition: The Degree of Financial Leverage (DFL), defined as the percentage change in EPS for a given percentage change in EBIT (earnings before interest and taxes). DFL = %ΔEPS / %ΔEBIT. At a given level of EBIT, DFL = EBIT / (EBIT − Interest Expense). It captures the amplification of operating income variability caused by fixed financial charges (interest on debt).

How used: The Degree of Financial Leverage (DFL), defined as the percentage change in EPS for a given percentage change in EBIT (earnings before interest and taxes). DFL = %ΔEPS / %ΔEBIT. At a given level of EBIT, DFL = EBIT / (EBIT − Interest Expense). It captures the amplification of operating income variability caused by fixed financial charges (interest on debt).

- IS NOT `Not the debt-to-equity ratio (D/E), which is a balance sheet leverage measure`: Not the debt-to-equity ratio (D/E), which is a balance sheet leverage measure
- IS NOT `Not the Degree of Operating Leverage (DOL)`: Not the Degree of Operating Leverage (DOL)
- IS NOT `Not the financial leverage ratio (Assets/Equity)`: Not the financial leverage ratio (Assets/Equity)
- IS NOT `Not the interest coverage ratio`: Not the interest coverage ratio
- IS NOT `Not the debt-to-equity ratio (which is a balance sheet leverage measure)`: Not the debt-to-equity ratio (which is a balance sheet leverage measure)
- IS NOT `Not the equity multiplier (Total Assets / Equity)`: Not the equity multiplier (Total Assets / Equity)
- IS NOT `Not the interest coverage ratio (though related, ICR = EBIT/Interest)`: Not the interest coverage ratio (though related, ICR = EBIT/Interest)

**Output:** `20.3642`
Combined leverage: DCL = DOL x DFL

**Constraints (3):**

- [NEVER_STATED | hard] DCL = DOL × DFL, which equivalently equals %ΔEPS / %ΔSales. This is a point estimate valid at a specific level of sales and EBIT.
- [NEVER_STATED | soft] Both DOL and DFL are typically computed at a specific base level of output/sales. They are not constant across all levels of output — they change as the firm moves along its cost structure.
- [NEVER_STATED | soft] The combined leverage framework assumes a linear cost structure (fixed costs are truly fixed, variable costs are proportional to sales) and that interest expense is fixed. It does not account for nonlinear cost behavior or variable-rate debt.

**Edge Cases (4):**

- If either DOL or DFL is 1.0, the combined leverage equals the other factor, meaning one type of leverage has no amplifying effect.
- If both DOL and DFL are 1.0, DCL = 1.0, meaning EPS changes proportionally with sales (no leverage effect).
- If DOL or DFL is negative (firm operating below breakeven or EBIT below interest), DCL can be negative, indicating an inverse relationship between sales changes and EPS changes.
- If either factor is zero, DCL is zero.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:combined_leverage:01`
   Identify required inputs: degree_of_operating_leverage, degree_of_financial_leverage.
1. **[applicability_check]** `rs:combined_leverage:02`
   Verify the following constraints before computing:
   - DCL = DOL × DFL, which equivalently equals %ΔEPS / %ΔSales. This is a point estimate valid at a specific level of sales and EBIT.
   - Both DOL and DFL are typically computed at a specific base level of output/sales. They are not constant across all levels of output — they change as the firm moves along its cost structure.
   - The combined leverage framework assumes a linear cost structure (fixed costs are truly fixed, variable costs are proportional to sales) and that interest expense is fixed. It does not account for nonlinear cost behavior or variable-rate debt.
1. **[computation]** `rs:combined_leverage:03`
   Apply the formula: Combined leverage: DCL = DOL x DFL.
1. **[validation]** `rs:combined_leverage:04`
   Validate the result against the following edge cases:
   - If either DOL or DFL is 1.0, the combined leverage equals the other factor, meaning one type of leverage has no amplifying effect.
   - If both DOL and DFL are 1.0, DCL = 1.0, meaning EPS changes proportionally with sales (no leverage effect).
   - If DOL or DFL is negative (firm operating below breakeven or EBIT below interest), DCL can be negative, indicating an inverse relationship between sales changes and EPS changes.
   - If either factor is zero, DCL is zero.
1. **[decision]** `rs:combined_leverage:05`
   Return the computed result: Combined leverage: DCL = DOL x DFL.

---

### Step 20: Equity Value At Exit

`eq:equity-value-at-exit`

> Computes the equity value available to the sponsor at exit in a leveraged buyout by subtracting the net debt remaining at exit from the exit enterprise value, representing the residual claim on the firm's value after satisfying all debt obligations. Equity Value at Exit = Enterprise Value at Exit − Net Debt at Exit. This is the fundamental enterprise-value-to-equity bridge used in LBO analysis.

**Formula:** Equity_exit = EV_exit - Net Debt_exit

**Use case:** Applied in Private equity, venture capital & LBO. Feeds into: lbo_equity_irr, sponsor_cash_on_cash_return. This equity value represents the total equity claim, which may need to be further allocated between sponsor equity, management equity (rollover), and any co-investors.

**Inputs:**

**`ev_exit`** = `204468211.2` — *var:exit-enterprise-value*

Definition: The enterprise value of the target company at the time of exit (sale, IPO, or recapitalization), typically computed as exit EBITDA multiplied by an assumed exit EV/EBITDA multiple. Enterprise value represents the total value of the firm's operations to all capital providers (equity + net debt). This is the output of the exit_enterprise_value function.

How used: The enterprise value of the target company at the time of exit (sale, IPO, or recapitalization), typically computed as exit EBITDA multiplied by an assumed exit EV/EBITDA multiple. Enterprise value represents the total value of the firm's operations to all capital providers (equity + net debt). This is the output of the exit_enterprise_value function.

- IS NOT `not entry enterprise value (which is the acquisition EV)`: not entry enterprise value (which is the acquisition EV)
- IS NOT `not equity value at exit (which is the output of this function)`: not equity value at exit (which is the output of this function)
- IS NOT `not exit EBITDA (which is an earnings measure, not a valuation)`: not exit EBITDA (which is an earnings measure, not a valuation)
- IS NOT `not market capitalization (which excludes debt)`: not market capitalization (which excludes debt)
- IS NOT `Not the entry enterprise value (which is the acquisition price at LBO inception)`: Not the entry enterprise value (which is the acquisition price at LBO inception)
- IS NOT `Not the equity value at exit (which is the output of this function)`: Not the equity value at exit (which is the output of this function)
- IS NOT `Not the exit EBITDA alone (EV = EBITDA × multiple)`: Not the exit EBITDA alone (EV = EBITDA × multiple)
- IS NOT `Not the market capitalization (which excludes net debt)`: Not the market capitalization (which excludes net debt)

**`net_debt_exit`** = `8777315.0` — *var:net-debt-at-exit*

Definition: The net debt outstanding at the time of exit, defined as total debt (senior, subordinated, mezzanine, and any other interest-bearing obligations) minus cash and cash equivalents on the balance sheet at exit. In an LBO context, this reflects the remaining leverage after debt paydown during the holding period. Per the Encyclopedia of Financial Models, net debt = total short-term debt + total long-term debt + minority interest + unfunded pension liabilities − cash and equivalents.

How used: The net debt outstanding at the time of exit, defined as total debt (senior, subordinated, mezzanine, and any other interest-bearing obligations) minus cash and cash equivalents on the balance sheet at exit. In an LBO context, this reflects the remaining leverage after debt paydown during the holding period. Per the Encyclopedia of Financial Models, net debt = total short-term debt + total long-term debt + minority interest + unfunded pension liabilities − cash and equivalents.

- IS NOT `not gross debt (which does not net out cash)`: not gross debt (which does not net out cash)
- IS NOT `not entry net debt (which is the debt at acquisition)`: not entry net debt (which is the debt at acquisition)
- IS NOT `not total liabilities (which includes non-financial obligations)`: not total liabilities (which includes non-financial obligations)
- IS NOT `not debt service or interest expense (which are income statement items)`: not debt service or interest expense (which are income statement items)
- IS NOT `Not the initial debt used to finance the LBO (which is the entry-level debt)`: Not the initial debt used to finance the LBO (which is the entry-level debt)
- IS NOT `Not the total enterprise value at exit`: Not the total enterprise value at exit
- IS NOT `Not the equity value at exit (which is EV minus net debt)`: Not the equity value at exit (which is EV minus net debt)
- IS NOT `Not gross debt (net debt subtracts cash and equivalents)`: Not gross debt (net debt subtracts cash and equivalents)

**Output:** `195690896.2`
Equity_exit = EV_exit - Net Debt_exit

**Constraints (3):**

- [NEVER_STATED | hard] Equity Value at Exit = Enterprise Value at Exit − Net Debt at Exit. This is the fundamental enterprise-value-to-equity bridge used in LBO analysis.
- [NEVER_STATED | soft] In LBO modeling, net debt at exit reflects cumulative debt repayment during the holding period from free cash flow. The difference between entry net debt and exit net debt represents the debt paydown, a key source of equity returns in LBOs.
- [NEVER_STATED | soft] This equity value represents the total equity claim, which may need to be further allocated between sponsor equity, management equity (rollover), and any co-investors.

**Edge Cases (4):**

- If net_debt_exit equals zero, equity value at exit equals the full enterprise value.
- If net_debt_exit is negative (net cash position), equity value exceeds enterprise value.
- If net_debt_exit exceeds ev_exit, equity value is negative, indicating the firm is insolvent and equity is wiped out.
- If ev_exit is zero, equity value equals the negative of net_debt_exit.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:equity_value_at_exit:01`
   Identify required inputs: ev_exit, net_debt_exit.
1. **[applicability_check]** `rs:equity_value_at_exit:02`
   Verify the following constraints before computing:
   - Equity Value at Exit = Enterprise Value at Exit − Net Debt at Exit. This is the fundamental enterprise-value-to-equity bridge used in LBO analysis.
   - In LBO modeling, net debt at exit reflects cumulative debt repayment during the holding period from free cash flow. The difference between entry net debt and exit net debt represents the debt paydown, a key source of equity returns in LBOs.
   - This equity value represents the total equity claim, which may need to be further allocated between sponsor equity, management equity (rollover), and any co-investors.
1. **[computation]** `rs:equity_value_at_exit:03`
   Apply the formula: Equity_exit = EV_exit - Net Debt_exit.
1. **[validation]** `rs:equity_value_at_exit:04`
   Validate the result against the following edge cases:
   - If net_debt_exit equals zero, equity value at exit equals the full enterprise value.
   - If net_debt_exit is negative (net cash position), equity value exceeds enterprise value.
   - If net_debt_exit exceeds ev_exit, equity value is negative, indicating the firm is insolvent and equity is wiped out.
   - If ev_exit is zero, equity value equals the negative of net_debt_exit.
1. **[decision]** `rs:equity_value_at_exit:05`
   Return the computed result: Equity_exit = EV_exit - Net Debt_exit.

---

### Step 21: Sponsor Cash On Cash Return

`eq:sponsor-cash-on-cash-return`

> Computes the private equity sponsor's cash-on-cash return (also known as the multiple of invested capital or MOIC), which is the ratio of total cumulative cash distributions received by the sponsor to the total equity capital the sponsor invested, without adjusting for the time value of money.

**Formula:** Computed Cash-on-Cash = Cumulative Cash to Sponsor / Sponsor Equity Invested

**Use case:** Applied in Private equity, venture capital & LBO. This metric is specific to the equity sponsor's perspective in a leveraged buyout or private equity transaction, not the perspective of the fund's LPs (who have additional fee layers) or the lenders.

**Inputs:**

**`cumulative_cash_to_sponsor`** = `1661440.0` — *var:total-cash-distributions-to-sponsor*

Definition: The total cumulative cash distributions received by the private equity sponsor over the life of the investment, including all sources of cash return such as dividend recapitalizations, management fee offsets, interim distributions, and final exit proceeds. This is the numerator in the cash-on-cash multiple and represents the total cash inflows to the sponsor from the deal.

How used: The total cumulative cash distributions received by the private equity sponsor over the life of the investment, including all sources of cash return such as dividend recapitalizations, management fee offsets, interim distributions, and final exit proceeds. This is the numerator in the cash-on-cash multiple and represents the total cash inflows to the sponsor from the deal.

- IS NOT `not the equity value at exit alone (it includes all interim distributions as well)`: not the equity value at exit alone (it includes all interim distributions as well)
- IS NOT `not net of the initial equity investment (it is the gross cash received)`: not net of the initial equity investment (it is the gross cash received)
- IS NOT `not LP-level distributions (this is sponsor/GP-level before any LP allocation)`: not LP-level distributions (this is sponsor/GP-level before any LP allocation)
- IS NOT `not unrealized value or NAV (only actual cash distributions)`: not unrealized value or NAV (only actual cash distributions)
- IS NOT `not the unrealized value of remaining equity (this is realized cash only)`: not the unrealized value of remaining equity (this is realized cash only)
- IS NOT `not the total enterprise value at exit`: not the total enterprise value at exit
- IS NOT `not distributions to LPs (this is sponsor-level, which may differ)`: not distributions to LPs (this is sponsor-level, which may differ)
- IS NOT `not net of the sponsor's equity investment`: not net of the sponsor's equity investment

**`sponsor_equity_invested`** = `752822.0` — *var:sponsor-equity*

Definition: The total equity capital invested by the private equity sponsor in the deal, including the initial equity check at closing and any subsequent equity injections (e.g., for add-on acquisitions or to cure covenant breaches). This is the denominator in the cash-on-cash multiple and represents the sponsor's total cash outlay. In an LBO context, this is the equity portion of the sources of funds, distinct from the debt financing.

How used: The total equity capital invested by the private equity sponsor in the deal, including the initial equity check at closing and any subsequent equity injections (e.g., for add-on acquisitions or to cure covenant breaches). This is the denominator in the cash-on-cash multiple and represents the sponsor's total cash outlay. In an LBO context, this is the equity portion of the sources of funds, distinct from the debt financing.

- IS NOT `not total enterprise value or purchase price (which includes debt)`: not total enterprise value or purchase price (which includes debt)
- IS NOT `not committed but uncalled capital`: not committed but uncalled capital
- IS NOT `not LP capital invested (this is the sponsor's direct equity check)`: not LP capital invested (this is the sponsor's direct equity check)
- IS NOT `not cumulative cash to sponsor (which is the return, not the investment)`: not cumulative cash to sponsor (which is the return, not the investment)
- IS NOT `not the total enterprise value or purchase price (which includes debt)`: not the total enterprise value or purchase price (which includes debt)
- IS NOT `not the fund's total committed capital`: not the fund's total committed capital
- IS NOT `not the LP capital calls (sponsor equity is the GP/fund's equity in the deal)`: not the LP capital calls (sponsor equity is the GP/fund's equity in the deal)
- IS NOT `not the debt portion of the capital structure`: not the debt portion of the capital structure

**Output:** `2.20694931869685`
Computed Cash-on-Cash = Cumulative Cash to Sponsor / Sponsor Equity Invested

**Constraints (3):**

- [NEVER_STATED | hard] Cash-on-cash return (MOIC) does not account for the time value of money. A 3.0x return over 3 years is very different from 3.0x over 10 years, but this metric treats them identically. IRR is the complementary metric that captures timing.
- [NEVER_STATED | soft] A cash-on-cash return of 1.0x means the sponsor received exactly its invested capital back (breakeven before time value). Values below 1.0x indicate a loss of principal; values above 1.0x indicate a profit.
- [NEVER_STATED | hard] This metric is specific to the equity sponsor's perspective in a leveraged buyout or private equity transaction, not the perspective of the fund's LPs (who have additional fee layers) or the lenders.

**Edge Cases (4):**

- If cumulative_cash_to_sponsor = 0, the return is 0.0x (total loss).
- If cumulative_cash_to_sponsor = sponsor_equity_invested, the return is 1.0x (breakeven).
- If sponsor_equity_invested approaches zero, the return approaches infinity (infinite leverage scenario).
- If sponsor_equity_invested is exactly zero, division by zero error occurs.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:sponsor_cash_on_cash_return:01`
   Identify required inputs: cumulative_cash_to_sponsor, sponsor_equity_invested.
1. **[applicability_check]** `rs:sponsor_cash_on_cash_return:02`
   Verify the following constraints before computing:
   - Cash-on-cash return (MOIC) does not account for the time value of money. A 3.0x return over 3 years is very different from 3.0x over 10 years, but this metric treats them identically. IRR is the complementary metric that captures timing.
   - A cash-on-cash return of 1.0x means the sponsor received exactly its invested capital back (breakeven before time value). Values below 1.0x indicate a loss of principal; values above 1.0x indicate a profit.
   - This metric is specific to the equity sponsor's perspective in a leveraged buyout or private equity transaction, not the perspective of the fund's LPs (who have additional fee layers) or the lenders.
1. **[computation]** `rs:sponsor_cash_on_cash_return:03`
   Apply the formula: Computed Cash-on-Cash = Cumulative Cash to Sponsor / Sponsor Equity Invested.
1. **[validation]** `rs:sponsor_cash_on_cash_return:04`
   Validate the result against the following edge cases:
   - If cumulative_cash_to_sponsor = 0, the return is 0.0x (total loss).
   - If cumulative_cash_to_sponsor = sponsor_equity_invested, the return is 1.0x (breakeven).
   - If sponsor_equity_invested approaches zero, the return approaches infinity (infinite leverage scenario).
   - If sponsor_equity_invested is exactly zero, division by zero error occurs.
1. **[decision]** `rs:sponsor_cash_on_cash_return:05`
   Return the computed result: Computed Cash-on-Cash = Cumulative Cash to Sponsor / Sponsor Equity Invested.

---

### Step 22: Ebit From Base Values

`eq:ebit-from-base-values`

> Computes Earnings Before Interest and Taxes (EBIT) by adding back interest expense and tax expense to net income, reconstructing operating earnings from the bottom of the income statement upward, per the standard income statement structure described in Fabozzi's Encyclopedia of Financial Models where EBIT = Net Income + Interest + Taxes. EBIT = Net Income + Interest Expense + Tax Expense. This is the algebraic rearrangement of the income statement identity: Net Income = EBIT - Interest - Taxes.

**Formula:** EBIT = Revenue - Operating Expenses

**Use case:** Applied in Accounting & financial statement analysis. Feeds into: ebit. This reconstruction assumes a standard corporate income statement structure per GAAP/IFRS where EBIT is defined as operating earnings before the deduction of interest and taxes, as described in Fabozzi's income statement framework.

**Inputs:**

**`net_income`** = `4066347.0` — *var:ni*

Definition: The borrower's net income for the period, typically gross income minus payroll deductions or, depending on the underwriting convention, take-home pay. This is the starting income figure from which taxes, housing costs, and other debt payments are subtracted to arrive at residual income. It is distinct from net operating income (a property-level metric) and from corporate net income.

How used: Net income (the 'bottom line') for the period, defined per Fabozzi (Encyclopedia of Financial Models, p. 536) as operating profit less financing expenses (e.g., interest) and taxes. This is the residual earnings after all expenses, interest, and taxes have been deducted from revenue.

- IS NOT `Not gross income (which is before any deductions)`: Not gross income (which is before any deductions)
- IS NOT `Not net operating income (which is a property-level metric)`: Not net operating income (which is a property-level metric)
- IS NOT `Not disposable income (residual income is what this function computes)`: Not disposable income (residual income is what this function computes)
- IS NOT `Not residual income itself (that is the output)`: Not residual income itself (that is the output)
- IS NOT `not gross income (which is before any deductions)`: not gross income (which is before any deductions)
- IS NOT `not net operating income (NOI, which is a property/project-level measure)`: not net operating income (NOI, which is a property/project-level measure)
- IS NOT `not corporate net income (which is after all corporate expenses and taxes)`: not corporate net income (which is after all corporate expenses and taxes)
- IS NOT `not disposable income (which may have a different definition depending on jurisdiction)`: not disposable income (which may have a different definition depending on jurisdiction)
- IS NOT `Not EBIT (which is before interest and taxes)`: Not EBIT (which is before interest and taxes)
- IS NOT `Not Operating Income (which excludes non-operating items)`: Not Operating Income (which excludes non-operating items)
- IS NOT `Not Comprehensive Income (which includes other comprehensive income items)`: Not Comprehensive Income (which includes other comprehensive income items)
- IS NOT `Not Cash Flow from Operations (which is cash-based, not accrual-based)`: Not Cash Flow from Operations (which is cash-based, not accrual-based)
- IS NOT `Not EBIT or operating income (which is before interest and taxes)`: Not EBIT or operating income (which is before interest and taxes)
- IS NOT `Not comprehensive income (which includes other comprehensive income items)`: Not comprehensive income (which includes other comprehensive income items)
- IS NOT `Not operating cash flow (which is a cash-basis measure)`: Not operating cash flow (which is a cash-basis measure)
- IS NOT `Not earnings per share (which is net income divided by shares outstanding)`: Not earnings per share (which is net income divided by shares outstanding)
- IS NOT `Not EBIT (which excludes interest and taxes)`: Not EBIT (which excludes interest and taxes)
- IS NOT `Not EBITDA (which also excludes depreciation and amortization)`: Not EBITDA (which also excludes depreciation and amortization)
- IS NOT `Not operating income (which is before interest and taxes)`: Not operating income (which is before interest and taxes)
- IS NOT `Not gross profit (which is revenue minus cost of goods sold only)`: Not gross profit (which is revenue minus cost of goods sold only)
- IS NOT `not operating income or EBIT (which excludes interest and taxes)`: not operating income or EBIT (which excludes interest and taxes)
- IS NOT `not earnings available to common shareholders (which further deducts preferred dividends)`: not earnings available to common shareholders (which further deducts preferred dividends)
- IS NOT `not EBITDA (which adds back depreciation and amortization to EBIT)`: not EBITDA (which adds back depreciation and amortization to EBIT)
- IS NOT `not gross profit (which only deducts cost of goods sold from revenue)`: not gross profit (which only deducts cost of goods sold from revenue)
- IS NOT `Not total net income before preferred dividends (unless there are no preferred shares)`: Not total net income before preferred dividends (unless there are no preferred shares)
- IS NOT `Not diluted net income (which adjusts for convertible securities)`: Not diluted net income (which adjusts for convertible securities)
- IS NOT `Not EBIT or EBITDA`: Not EBIT or EBITDA
- IS NOT `Not comprehensive income`: Not comprehensive income
- IS NOT `Not operating cash flow`: Not operating cash flow
- IS NOT `not total net income before preferred dividends (which overstates earnings attributable to common shareholders)`: not total net income before preferred dividends (which overstates earnings attributable to common shareholders)
- IS NOT `not EBIT or operating income (which excludes interest and taxes)`: not EBIT or operating income (which excludes interest and taxes)
- IS NOT `not diluted net income (which may be adjusted for convertible securities)`: not diluted net income (which may be adjusted for convertible securities)
- IS NOT `not retained earnings (which is net income minus all dividends accumulated over time)`: not retained earnings (which is net income minus all dividends accumulated over time)
- IS NOT `not EBIT (which is before interest and taxes)`: not EBIT (which is before interest and taxes)
- IS NOT `not EBITDA (which is before interest, taxes, depreciation, and amortization)`: not EBITDA (which is before interest, taxes, depreciation, and amortization)
- IS NOT `not operating income`: not operating income
- IS NOT `not comprehensive income`: not comprehensive income
- IS NOT `not NOPAT (which is EBIT×(1−T))`: not NOPAT (which is EBIT×(1−T))
- IS NOT `not EBITDA`: not EBITDA
- IS NOT `not NOPAT (which excludes interest expense effects)`: not NOPAT (which excludes interest expense effects)
- IS NOT `not EBITDA (which adds back D&A to EBIT)`: not EBITDA (which adds back D&A to EBIT)
- IS NOT `not comprehensive income (which includes other comprehensive income items)`: not comprehensive income (which includes other comprehensive income items)
- IS NOT `Not EBITDA (which is before interest, taxes, depreciation, and amortization)`: Not EBITDA (which is before interest, taxes, depreciation, and amortization)
- IS NOT `Not NOPAT (which is after-tax operating income before interest)`: Not NOPAT (which is after-tax operating income before interest)
- IS NOT `Not operating income (which excludes non-operating items)`: Not operating income (which excludes non-operating items)
- IS NOT `Not net income available to common shareholders (which deducts preferred dividends)`: Not net income available to common shareholders (which deducts preferred dividends)
- IS NOT `not EBITDA (which also adds back depreciation and amortization)`: not EBITDA (which also adds back depreciation and amortization)
- IS NOT `not cash flow from operations (which adjusts for non-cash items and working capital changes)`: not cash flow from operations (which adjusts for non-cash items and working capital changes)
- IS NOT `Not operating income (EBIT), which excludes interest and taxes`: Not operating income (EBIT), which excludes interest and taxes
- IS NOT `Not NOPAT (net operating profit after tax), which is used in EVA calculations with total capital`: Not NOPAT (net operating profit after tax), which is used in EVA calculations with total capital
- IS NOT `Not free cash flow, which adjusts for capital expenditures and working capital changes`: Not free cash flow, which adjusts for capital expenditures and working capital changes
- IS NOT `Not comprehensive income, which includes other comprehensive income items`: Not comprehensive income, which includes other comprehensive income items
- IS NOT `Not operating income or EBIT (which excludes interest and taxes)`: Not operating income or EBIT (which excludes interest and taxes)
- IS NOT `Not NOPAT (net operating profit after tax, which excludes the effect of financial leverage)`: Not NOPAT (net operating profit after tax, which excludes the effect of financial leverage)
- IS NOT `Not free cash flow (which adjusts for capital expenditures and working capital changes)`: Not free cash flow (which adjusts for capital expenditures and working capital changes)
- IS NOT `Not EBITDA, which adds back depreciation and amortization`: Not EBITDA, which adds back depreciation and amortization
- IS NOT `Not NOPAT (Net Operating Profit After Tax), which removes the effect of leverage from the tax calculation`: Not NOPAT (Net Operating Profit After Tax), which removes the effect of leverage from the tax calculation
- IS NOT `Not comprehensive income, which includes OCI items`: Not comprehensive income, which includes OCI items
- IS NOT `Not EBIT (earnings before interest and taxes), which is used in the 'basic earning power' version of ROA`: Not EBIT (earnings before interest and taxes), which is used in the 'basic earning power' version of ROA
- IS NOT `Not operating income or operating profit`: Not operating income or operating profit
- IS NOT `Not EBITDA`: Not EBITDA
- IS NOT `Not cash flow from operations`: Not cash flow from operations
- IS NOT `Not EBITDA, which adds back depreciation and amortization to operating income`: Not EBITDA, which adds back depreciation and amortization to operating income
- IS NOT `Not net income attributable to common shareholders only (which would subtract preferred dividends)`: Not net income attributable to common shareholders only (which would subtract preferred dividends)
- IS NOT `Not EBIT (earnings before interest and taxes), which excludes financing costs and taxes`: Not EBIT (earnings before interest and taxes), which excludes financing costs and taxes
- IS NOT `Not operating income, which excludes interest and tax effects`: Not operating income, which excludes interest and tax effects
- IS NOT `Not earnings available to common shareholders (which deducts preferred dividends from net income)`: Not earnings available to common shareholders (which deducts preferred dividends from net income)
- CONFUSABLE WITH `var:contribution-margin`: NI and contribution margin appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:contribution-margin-ratio`: NI and Contribution Margin Ratio appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:ebit-2`: NI and %ΔEBIT appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:gross-profit`: NI and Gross Profit appear as outputs of equations that share inputs

**`interest`** = `1875423.0` — *var:interest-expense-2*

Definition: The periodic interest payment obligation on outstanding debt for the given period. This is the contractual interest expense computed as the applicable interest rate times the outstanding principal balance for the period. Per the Encyclopedia of Financial Models, interest expense is the cost associated with debt financing that must be covered by available funds.

How used: Interest expense for the period, representing the cost of debt financing deducted from operating profit (EBIT) to arrive at earnings before taxes on the income statement. Per Fabozzi (Encyclopedia of Financial Models, p. 536), this is 'Interest paid on debt' that appears between operating profit and net income before taxes.

- IS NOT `Not the interest rate itself (this is a currency amount, not a percentage)`: Not the interest rate itself (this is a currency amount, not a percentage)
- IS NOT `Not total interest over the life of the loan (this is a single-period amount)`: Not total interest over the life of the loan (this is a single-period amount)
- IS NOT `Not net interest (no netting against interest income)`: Not net interest (no netting against interest income)
- IS NOT `Not the coupon rate (which is a rate, not a payment amount)`: Not the coupon rate (which is a rate, not a payment amount)
- IS NOT `not the interest rate itself (which is a rate, not a currency amount)`: not the interest rate itself (which is a rate, not a currency amount)
- IS NOT `not EBIT or earnings before interest (which is an income measure)`: not EBIT or earnings before interest (which is an income measure)
- IS NOT `not total debt service (which also includes principal and lease payments)`: not total debt service (which also includes principal and lease payments)
- IS NOT `not accrued interest (which may differ from the cash payment)`: not accrued interest (which may differ from the cash payment)
- IS NOT `Not interest income (which is revenue from lending or investments)`: Not interest income (which is revenue from lending or investments)
- IS NOT `Not net interest (interest expense minus interest income)`: Not net interest (interest expense minus interest income)
- IS NOT `Not the interest rate on debt (which is a rate, not a currency amount)`: Not the interest rate on debt (which is a rate, not a currency amount)
- IS NOT `Not interest coverage ratio (which is EBIT divided by interest expense)`: Not interest coverage ratio (which is EBIT divided by interest expense)
- IS NOT `not interest income (which would be added to operating profit)`: not interest income (which would be added to operating profit)
- IS NOT `not the interest rate or coupon rate on debt instruments`: not the interest rate or coupon rate on debt instruments
- IS NOT `not net interest (interest expense minus interest income)`: not net interest (interest expense minus interest income)
- IS NOT `not imputed interest or opportunity cost of equity`: not imputed interest or opportunity cost of equity
- IS NOT `not the coupon rate (which is a percentage)`: not the coupon rate (which is a percentage)
- IS NOT `not PIK interest (which is non-cash)`: not PIK interest (which is non-cash)
- IS NOT `not total debt service (which also includes principal repayment)`: not total debt service (which also includes principal repayment)
- IS NOT `not interest income`: not interest income
- IS NOT `not the coupon rate (which is a percentage, not a dollar amount)`: not the coupon rate (which is a percentage, not a dollar amount)
- IS NOT `not total debt service (which includes principal repayment)`: not total debt service (which includes principal repayment)
- IS NOT `not PIK (payment-in-kind) interest that is accrued but not paid in cash`: not PIK (payment-in-kind) interest that is accrued but not paid in cash
- IS NOT `not the interest coverage ratio itself`: not the interest coverage ratio itself

**`taxes`** = `6557725.0` — *var:income-tax-expense-2*

Definition: The borrower's income tax obligation for the period, representing federal, state, and local income taxes deducted from income. This is the tax amount subtracted from net income in the residual income calculation. If net_income is already after-tax, this should be set to 0 to avoid double-counting.

How used: Income tax expense for the period, representing the total tax charge (current and deferred) reported on the income statement. Per Fabozzi (Encyclopedia of Financial Models, p. 536), this is the 'Taxes expense for the current period' deducted from earnings before taxes to arrive at net income.

- IS NOT `Not property taxes (those would be part of housing_costs)`: Not property taxes (those would be part of housing_costs)
- IS NOT `Not sales tax or VAT`: Not sales tax or VAT
- IS NOT `Not the tax rate (this is a currency amount)`: Not the tax rate (this is a currency amount)
- IS NOT `Not a tax refund or credit`: Not a tax refund or credit
- IS NOT `not property taxes (which are part of housing_costs)`: not property taxes (which are part of housing_costs)
- IS NOT `not corporate tax expense`: not corporate tax expense
- IS NOT `not the tax rate (which is a percentage, not a currency amount)`: not the tax rate (which is a percentage, not a currency amount)
- IS NOT `not sales tax or VAT`: not sales tax or VAT
- IS NOT `Not the tax rate (which is a percentage, not a currency amount)`: Not the tax rate (which is a percentage, not a currency amount)
- IS NOT `Not deferred tax liability (which is a balance sheet item)`: Not deferred tax liability (which is a balance sheet item)
- IS NOT `Not sales tax or VAT (which are indirect taxes, not income taxes)`: Not sales tax or VAT (which are indirect taxes, not income taxes)
- IS NOT `Not taxes payable (which is the balance sheet liability for taxes owed)`: Not taxes payable (which is the balance sheet liability for taxes owed)
- IS NOT `not the tax rate (which is a percentage, not a monetary amount)`: not the tax rate (which is a percentage, not a monetary amount)
- IS NOT `not sales tax or value-added tax collected from customers`: not sales tax or value-added tax collected from customers
- IS NOT `not deferred tax liability (which is a balance sheet item)`: not deferred tax liability (which is a balance sheet item)
- IS NOT `not cash taxes paid (which may differ from the income statement tax expense)`: not cash taxes paid (which may differ from the income statement tax expense)
- IS NOT `Not the Tax Rate (which is a percentage, not a currency amount)`: Not the Tax Rate (which is a percentage, not a currency amount)
- IS NOT `Not Sales Tax or VAT (which are typically netted against revenue or included in COGS)`: Not Sales Tax or VAT (which are typically netted against revenue or included in COGS)
- IS NOT `Not Deferred Tax Liability (which is a balance sheet item; tax expense includes the change in DTL)`: Not Deferred Tax Liability (which is a balance sheet item; tax expense includes the change in DTL)
- IS NOT `Not Cash Taxes Paid (which differs from accrual-based tax expense)`: Not Cash Taxes Paid (which differs from accrual-based tax expense)
- IS NOT `Not cash taxes paid (which may differ from the accrual-based tax expense due to deferred taxes)`: Not cash taxes paid (which may differ from the accrual-based tax expense due to deferred taxes)
- IS NOT `Not included in the 'expenses' parameter of this function (taxes are a separate input)`: Not included in the 'expenses' parameter of this function (taxes are a separate input)

**Output:** `12499495.0`
EBIT = Revenue - Operating Expenses

**Constraints (3):**

- [NEVER_STATED | hard] EBIT = Net Income + Interest Expense + Tax Expense. This is the algebraic rearrangement of the income statement identity: Net Income = EBIT - Interest - Taxes.
- [NEVER_STATED | soft] Interest and taxes must be stated as positive amounts representing expenses. If interest income exceeds interest expense, the net figure should still represent the gross interest expense for this reconstruction to yield true EBIT.
- [NEVER_STATED | hard] This reconstruction assumes a standard corporate income statement structure per GAAP/IFRS where EBIT is defined as operating earnings before the deduction of interest and taxes, as described in Fabozzi's income statement framework.

**Edge Cases (3):**

- If interest = 0 and taxes = 0, EBIT equals net income (e.g., a tax-exempt entity with no debt).
- If net_income is negative (net loss) but interest and taxes are positive, EBIT may still be positive if operating earnings were sufficient before financing and tax costs.
- If taxes are negative (tax benefit), EBIT will be lower than net_income + interest, reflecting the tax benefit reducing the add-back.

**Reasoning Trace (5 steps):**

1. **[precondition]** `rs:ebit_from_base_values:01`
   Identify required inputs: net_income, interest, taxes.
1. **[applicability_check]** `rs:ebit_from_base_values:02`
   Verify the following constraints before computing:
   - EBIT = Net Income + Interest Expense + Tax Expense. This is the algebraic rearrangement of the income statement identity: Net Income = EBIT - Interest - Taxes.
   - Interest and taxes must be stated as positive amounts representing expenses. If interest income exceeds interest expense, the net figure should still represent the gross interest expense for this reconstruction to yield true EBIT.
   - This reconstruction assumes a standard corporate income statement structure per GAAP/IFRS where EBIT is defined as operating earnings before the deduction of interest and taxes, as described in Fabozzi's income statement framework.
1. **[computation]** `rs:ebit_from_base_values:03`
   Apply the formula: EBIT = Revenue - Operating Expenses.
1. **[validation]** `rs:ebit_from_base_values:04`
   Validate the result against the following edge cases:
   - If interest = 0 and taxes = 0, EBIT equals net income (e.g., a tax-exempt entity with no debt).
   - If net_income is negative (net loss) but interest and taxes are positive, EBIT may still be positive if operating earnings were sufficient before financing and tax costs.
   - If taxes are negative (tax benefit), EBIT will be lower than net_income + interest, reflecting the tax benefit reducing the add-back.
1. **[decision]** `rs:ebit_from_base_values:05`
   Return the computed result: EBIT = Revenue - Operating Expenses.

---

## Hidden Constraints (76)

1. EBIT = Revenue - Operating Expenses. Operating expenses must exclude interest expense and income tax expense to correctly compute EBIT as operating income.

2. Per the income statement structure in Fabozzi (p. 536), operating expenses include COGS, SG&A, depreciation, and amortization but exclude interest and taxes. If depreciation is included in operating_expenses, the result is EBIT (not EBITDA).

3. The output of this function (EBIT) must equal the output of ebit_from_base_values (net_income + interest + taxes) for the same firm and period, providing a consistency check between top-down and bottom-up EBIT computation.

4. EBITDA = EBIT + Depreciation & Amortization. Since D&A is non-negative, EBITDA >= EBIT always holds.

5. EBIT used here must already include the deduction of D&A from revenue (i.e., D&A is embedded in operating expenses). Adding D&A back to EBIT effectively removes the non-cash charge, yielding a cash-flow-like operating metric.

6. EBITDA is commonly used as a proxy for operating cash flow in valuation multiples (EV/EBITDA), leveraged buyout analysis, and credit analysis, but it does not account for working capital changes or capital expenditures.

7. Revenue must be non-zero to avoid division by zero.

8. Operating profit margin = EBIT / Revenue. Per the Encyclopedia of Financial Models, this ratio is affected by the same factors as gross profit margin plus operating expenses such as lease expense, administrative expense, and advertising. It does not consider how operations are financed.

9. EBIT and revenue must be measured over the same fiscal period.

10. Operating margin ≥ net margin for the same period (since net income = EBIT − interest − taxes, and interest and taxes are typically non-negative). Operating margin ≤ gross margin.

11. EV and EBIT must be measured in the same currency and for the same fiscal period. EV is typically a point-in-time measure while EBIT is a flow measure over a period (TTM or fiscal year).

12. EV/EBIT is a firm-level (not per-share) multiple. It is capital-structure neutral in the numerator (EV includes both debt and equity claims) and tax-regime neutral in the denominator (EBIT is pre-tax). This makes it useful for cross-firm comparisons as noted in relative valuation methodology (Encyclopedia of Financial Models).

13. The multiple is only economically meaningful when EBIT is positive. Negative EBIT produces a negative multiple that is not interpretable in the standard valuation framework.

14. Interest coverage = EBIT / Interest Expense. A ratio of 1.0 means EBIT exactly covers interest; below 1.0 means the firm cannot cover interest from operating earnings.

15. Per the Encyclopedia of Financial Models (p. 560), the interest coverage ratio uses EBIT (not EBITDA or net income) as the measure of funds available to pay interest, because interest is paid before taxes and is itself a pre-interest expense.

16. This ratio is most meaningful for firms with outstanding debt. For firms with no debt (zero interest expense), the ratio is undefined. The fixed-charge coverage ratio extends this concept to include lease payments.

17. Credit rating agencies typically require minimum interest coverage ratios (e.g., >3x for investment grade). A ratio below 1.5x is generally considered distressed.

18. An ICR below 1.0 indicates the firm cannot cover its interest obligations from operating earnings. Lenders typically require ICR of at least 1.5x-3.0x as a loan covenant, depending on industry and credit quality.

19. This ratio applies to corporate entities or projects with debt financing. It is not applicable to equity-only financed entities. Some variants use EBITDA instead of EBIT in the numerator for a cash-flow-based coverage measure.

20. interest_expense must be strictly positive for a meaningful ratio. If the entity has no debt, the ratio is undefined.

21. FCFF = EBIT×(1−T) + D&A − Capex − ΔNWC. This is equivalent to NOPAT + D&A − Capex − ΔNWC = OCF − Gross Investment, per the Encyclopedia of Financial Models.

22. FCFF is the cash flow available to ALL capital providers (equity + debt). It is discounted at WACC to obtain firm value. This differs from FCFE which is available only to equity holders.

23. Interest expense is NOT deducted in FCFF because FCFF represents cash flows before financing decisions. The tax computation uses EBIT×(1−T), not (EBIT−Interest)×(1−T).

24. All inputs must be for the same fiscal period and on a consistent accounting basis.

25. Z = 1.2*(Working Capital/Total Assets) + 1.4*(Retained Earnings/Total Assets) + 3.3*(EBIT/Total Assets) + 0.6*(Market Cap/Total Liabilities) + 1.0*(Revenue/Total Assets). The coefficients are derived from Altman's 1968 multiple discriminant analysis.

26. The original Altman Z-score model was developed for publicly traded manufacturing companies. For private firms, the Z'-score replaces market cap with book value of equity. For non-manufacturing firms, the Z''-score omits the X5 (asset turnover) variable.

27. Z > 2.99 indicates the 'safe zone' (low bankruptcy probability); 1.81 ≤ Z ≤ 2.99 is the 'grey zone' (uncertain); Z < 1.81 is the 'distress zone' (high bankruptcy probability). These thresholds are from Altman's original 1968 study.

28. Total assets must equal total liabilities plus total shareholders' equity (accounting identity). Working capital = current assets − current liabilities. These balance sheet identities constrain the relationships among inputs.

29. EBIT is used rather than net income to provide a capital-structure-neutral and tax-neutral measure of operating profitability, enabling comparison across firms with different leverage and tax situations, as noted in the Encyclopedia of Financial Models discussion of basic earning power.

30. Capital employed must be strictly positive for the ratio to be defined and economically meaningful.

31. Capital employed is typically a point-in-time balance sheet figure or an average of beginning and ending period values; the function uses a single value, implying either a point-in-time or pre-averaged input.

32. ROCE is most meaningful for non-financial companies; for banks and insurance companies, the concept of capital employed differs significantly as discussed in Copeland, Koller, and Murrin.

33. The formula EBIT×(1−T) + D&A − Capex − ΔNWC is equivalent to NOPAT + D&A − Capex − ΔNWC, which equals OCF − Gross Investment. This matches the Encyclopedia of Financial Models definition: FCF = OCF − Gross investment in operating capital.

34. EBIT should be computed after depreciation (i.e., EBIT already reflects D&A as an expense). Adding D&A back converts NOPAT to an EBITDA-based cash flow before subtracting actual capital spending.

35. FCFF is the cash flow available to ALL capital providers (debt, equity, preferred). It is computed before any financing cash flows (interest, dividends, principal repayment). This distinguishes it from FCFE (free cash flow to equity).

36. Net working capital excludes cash, marketable securities, and notes payable per the Encyclopedia of Financial Models, as these are financial rather than operating items.

37. DFL > 1 when the firm has debt (fixed interest charges amplify EBIT changes into larger EPS changes). DFL = 1 for an all-equity firm with no fixed financial charges.

38. Both percentage changes must be measured over the same time period and from the same base level for the ratio to be meaningful.

39. The DFL formula assumes the firm has positive EBIT and positive EPS in the base period; otherwise the percentage changes and their ratio may be economically meaningless.

40. An alternative point-estimate DFL formula is EBIT / (EBIT - Interest), which avoids needing actual percentage changes. This function uses the empirical ratio approach instead.

41. Equity Check Multiple = Equity / EBITDA. This is related to the entry multiple and leverage: Equity/EBITDA = Entry Multiple − Net Debt/EBITDA (approximately).

42. A lower equity check multiple (e.g., 3x–4x EBITDA) indicates higher leverage and potentially higher equity returns but also higher risk. A higher equity check multiple (e.g., 6x–8x EBITDA) indicates a more conservatively financed deal.

43. ebitda_val must be strictly positive to avoid division by zero and to produce a meaningful ratio.

44. This metric is specific to leveraged buyout transactions and is used by PE sponsors and lenders to assess the equity cushion in the capital structure.

45. Entry Enterprise Value = Entry EBITDA × Entry Multiple. This determines the total acquisition price for the target's operations.

46. The entry enterprise value is the starting point for the LBO sources and uses analysis. Sources = Debt + Equity; Uses = Enterprise Value + Transaction Fees + Financing Fees.

47. Per the Encyclopedia of Financial Models, enterprise value should use a denominator (EBITDA) that reflects total capital, ensuring consistency between the numerator (EV, which includes both equity and debt claims) and the denominator.

48. Cash Interest Coverage = (EBITDA - Capex) / Cash Interest. The numerator approximates unlevered free cash flow before taxes, and the ratio measures how many times the company can cover its cash interest obligations.

49. In leveraged finance, a cash interest coverage ratio below 1.0x indicates the company cannot cover interest from operating cash flow after capex, signaling potential distress. Typical LBO credit agreements require minimum coverage ratios of 1.5x-2.5x.

50. This metric is specific to credit analysis in leveraged finance. It differs from the standard interest coverage ratio (EBITDA/Interest) by deducting capex, providing a more conservative measure of debt service capacity.

51. The denominator (interest + scheduled_amortization + lease_payments) must be strictly positive to avoid division by zero. A company with zero fixed charges would have an undefined FCCR.

52. Unlike the textbook fixed-charge coverage ratio which adds lease expense to both numerator and denominator (EBIT + Lease)/(Interest + Lease), this LBO variant uses (EBITDA - Capex - Cash Taxes) as the numerator, reflecting a cash-flow-based approach more common in leveraged finance covenant analysis.

53. This ratio is primarily used in leveraged finance and LBO contexts for covenant compliance testing. Lenders typically require FCCR above 1.0x to 1.2x as a minimum threshold.

54. Scheduled amortization and preferred dividends are after-tax obligations. Per the Encyclopedia of Financial Models, since debt principal repayment is paid on an after-tax basis, the fixed charge should ideally be converted to before-tax dollars. This implementation does not perform that gross-up, implying the numerator is already on a comparable after-tax cash flow basis.

55. In LBO modeling, the exit multiple is often assumed equal to the entry multiple (no multiple expansion or contraction) as a base case, with sensitivity analysis around this assumption.

56. Exit Enterprise Value = Exit EBITDA × Exit Multiple. This is a direct application of relative valuation where firm value is estimated by applying a market-derived multiple to an earnings metric.

57. Per the Encyclopedia of Financial Models, when using firm value (enterprise value) as the numerator, the denominator should be a metric generated from total capital (like EBITDA), ensuring consistency between numerator and denominator.

58. Revenue must be non-zero to avoid division by zero.

59. EBITDA margin is typically expressed as a decimal (e.g., 0.20 for 20%). The function returns a raw ratio, not a percentage.

60. EBITDA margin is most meaningful for non-financial operating companies. For financial institutions (banks, insurers), EBITDA is less relevant because interest is an operating expense.

61. EBITDA = EBIT + Depreciation + Amortization. Both ebitda_val and revenue should be measured over the same fiscal period.

62. EV/EBITDA is capital-structure neutral: the numerator (EV) includes all claims, and the denominator (EBITDA) is before interest expense, ensuring consistency per Damodaran's principle that numerator and denominator should reflect the same set of claimants.

63. EV/EBITDA is most meaningful for non-financial firms. Banks and insurance companies have interest as an operating item, making EBITDA less meaningful, as noted in Copeland, Koller, and Murrin (2000).

64. EBITDA should correspond to the same fiscal period (FY0 or FY1) as the enterprise value measurement date for temporal consistency.

65. DCL = DOL × DFL, which equivalently equals %ΔEPS / %ΔSales. This is a point estimate valid at a specific level of sales and EBIT.

66. Both DOL and DFL are typically computed at a specific base level of output/sales. They are not constant across all levels of output — they change as the firm moves along its cost structure.

67. The combined leverage framework assumes a linear cost structure (fixed costs are truly fixed, variable costs are proportional to sales) and that interest expense is fixed. It does not account for nonlinear cost behavior or variable-rate debt.

68. Equity Value at Exit = Enterprise Value at Exit − Net Debt at Exit. This is the fundamental enterprise-value-to-equity bridge used in LBO analysis.

69. In LBO modeling, net debt at exit reflects cumulative debt repayment during the holding period from free cash flow. The difference between entry net debt and exit net debt represents the debt paydown, a key source of equity returns in LBOs.

70. This equity value represents the total equity claim, which may need to be further allocated between sponsor equity, management equity (rollover), and any co-investors.

71. Cash-on-cash return (MOIC) does not account for the time value of money. A 3.0x return over 3 years is very different from 3.0x over 10 years, but this metric treats them identically. IRR is the complementary metric that captures timing.

72. A cash-on-cash return of 1.0x means the sponsor received exactly its invested capital back (breakeven before time value). Values below 1.0x indicate a loss of principal; values above 1.0x indicate a profit.

73. This metric is specific to the equity sponsor's perspective in a leveraged buyout or private equity transaction, not the perspective of the fund's LPs (who have additional fee layers) or the lenders.

74. EBIT = Net Income + Interest Expense + Tax Expense. This is the algebraic rearrangement of the income statement identity: Net Income = EBIT - Interest - Taxes.

75. Interest and taxes must be stated as positive amounts representing expenses. If interest income exceeds interest expense, the net figure should still represent the gross interest expense for this reconstruction to yield true EBIT.

76. This reconstruction assumes a standard corporate income statement structure per GAAP/IFRS where EBIT is defined as operating earnings before the deduction of interest and taxes, as described in Fabozzi's income statement framework.

## Exhibits (6)

### Exhibit A — Modeling Assumptions & Key Inputs

Type: assumptions_memo | Embedded: 2 | Noise: 2

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                 Modeling Assumptions & Key Inputs                  │
│                         Northstar Bancorp                          │
│                   For the quarter ended Q1, 2025                   │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤

  Parameter                                                  Value
  ─────────────────────────────────────────────  ──────────────────
  entry EV/EBITDA multiple                                  3.8600
  exit multiple                                            27.7400

  Terminal Growth Rate                                      10.82%
  Marginal Tax Rate                                          2.55%

  Source: Northstar Bancorp internal modeling, For the quarter ended Q1, 2025

└────────────────────────────────────────────────────────────────────┘

```

### Exhibit B — Financial Statements (Audited)

Type: financial_statement | Embedded: 28 | Noise: 6

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                   Financial Statements (Audited)                   │
│                         Northstar Bancorp                          │
│                   For the quarter ended Q1, 2025                   │
│                        Prepared under GAAP                         │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤

  Item                                                      Amount
  ─────────────────────────────────────────────  ──────────────────
  Capex                                                   CHF 8.0M
  Capital Employed                                   CHF 30,254.00
  Cash Interest Expense                                   CHF 7.6M
  Cash Taxes Paid                                         CHF 8.6M
  Change in Net Working Capital                     CHF 912,741.00
  Depreciation and Amortization                           CHF 7.9M
  DFL                                                       4.6600
  DOL                                                       4.3700
  E                                                       CHF 6.5M
  EBIT                                                    CHF 4.0M
  Enterprise Value                                    CHF 5,721.11
  Wacc                                                CHF 6,213.12
    Note: Enterprise Value and WACC appear as outputs of equations that share inputs
  entry EBITDA                                            CHF 6.1M
  exit EBITDA                                             CHF 7.4M
  Exit Equity Value                                       CHF 7.1M
  Income Tax Expense                                      CHF 6.6M
  Interim Equity Distributions                         CHF 895,030
  net debt at exit                                        CHF 8.8M
  Net Working Capital                                     CHF 6.4M
  Percentage Change in EBIT                                  6.57%
  Percentage Change in EPS                                  43.15%
  Retained Earnings                                       CHF 2.5M
  Terminal Value                                          CHF 5.6M
  total assets                                            CHF 3.1M
  total cash distributions to sponsor                     CHF 1.7M
  Total Liabilities                                 CHF 354,822.00
  total operating expenses                                CHF 8.7M
  Total Revenue                                           CHF 6.1M
  WACC                                                       1.16%
  Enterprise Value                                           1.39%
    Note: WACC and Enterprise Value appear as outputs of equations that share inputs

  Goodwill & Intangible Assets                           CHF 11.2M
  Minority Interest                                       CHF 7.4M
  Accumulated Other Comprehensive Income                  CHF 2.1M
  Pension Obligation                                      CHF 7.2M

  The accompanying notes are an integral part of these statements.
  Auditor: Deloitte LLP

└────────────────────────────────────────────────────────────────────┘

```

### Exhibit C — Market Data Summary

Type: market_data | Embedded: 2 | Noise: 6

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                        Market Data Summary                         │
│                         Northstar Bancorp                          │
│                   For the quarter ended Q1, 2025                   │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤

  Metric                                                     Value
  ─────────────────────────────────────────────  ──────────────────
  market capitalization                                 CHF 189.93
  NI                                                      CHF 4.1M
  Contribution Margin                                     CHF 4.9M
    Note: NI and contribution margin appear as outputs of equations that share inputs

  Dividend Yield (TTM)                                       5.90%
  52-Week High                                           CHF 44.2M
  P/E (TTM)                                              CHF 46.5M
  52-Week Low                                             CHF 5.3M
  Beta (5Y)                                                 10.97%

  Source: FactSet
  Data as of close, 2025.

└────────────────────────────────────────────────────────────────────┘

```

### Exhibit D — Regulatory Filing Extract

Type: regulatory_filing | Embedded: 1 | Noise: 4

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                     Regulatory Filing Extract                      │
│                         Northstar Bancorp                          │
│                   For the quarter ended Q1, 2025                   │
│                            Filed in US                             │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤

  Parameter                                                  Value
  ─────────────────────────────────────────────  ──────────────────
  corporate tax rate                                        45.13%

  Accumulated Other Comprehensive Income                 CHF 38.5M
  Treasury Stock                                         CHF 16.2M
  Accrued Liabilities                                    CHF 20.6M
  Long-term Debt (non-current)                           CHF 42.8M

  Source: Northstar Bancorp internal modeling, For the quarter ended Q1, 2025

└────────────────────────────────────────────────────────────────────┘

```

### Exhibit E — Transaction Term Sheet

Type: term_sheet | Embedded: 7 | Noise: 4

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                       Transaction Term Sheet                       │
│                         Northstar Bancorp                          │
│                   For the quarter ended Q1, 2025                   │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤

  Term                                                      Detail
  ─────────────────────────────────────────────  ──────────────────
  Holding Period                                                86
  Initial Equity Investment                               CHF 7.4M
  Interest Expense                                        CHF 1.9M
  Interest expense                                        CHF 5.0M
  Lease Expense                                           CHF 9.3M
  Scheduled Debt Amortization                             CHF 5.9M
  sponsor equity                                    CHF 752,822.00

  Financial Covenants                                   Pari passu
  Lead Arranger                                         Pari passu
  Commitment Fee                                         CHF 12.1M
  Facility Size                                           CHF 7.3M

  This term sheet is indicative only and does not constitute a binding offer.
  Arranging Bank: J.P. Morgan

└────────────────────────────────────────────────────────────────────┘

```

### Exhibit F — Historical Data Table

Type: time_series | Embedded: 1 | Noise: 3

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                       Historical Data Table                        │
│                         Northstar Bancorp                          │
│                   For the quarter ended Q1, 2025                   │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤

  Parameter                                                  Value
  ─────────────────────────────────────────────  ──────────────────
  time period                                           3.93 years

  Accrued Liabilities                                    CHF 22.6M
  Accumulated Other Comprehensive Income                 CHF 33.6M
  Long-term Debt (non-current)                           CHF 24.6M

  Source: Northstar Bancorp internal modeling, For the quarter ended Q1, 2025

└────────────────────────────────────────────────────────────────────┘

```

## Ideal Response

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


## Adversarial Traps (46)

1. Trap: var:ebit-2 vs var:net-operating-income-2 — %ΔEBIT and net operating income appear as outputs of equations that share inputs

2. Trap: var:ebit-2 vs var:contribution-margin — %ΔEBIT and contribution margin appear as outputs of equations that share inputs

3. Trap: var:ebit-2 vs var:contribution-margin-ratio — %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs

4. Trap: var:ebit-2 vs var:gross-profit — %ΔEBIT and Gross Profit appear as outputs of equations that share inputs

5. Trap: var:ebit-2 vs var:ni — %ΔEBIT and NI appear as outputs of equations that share inputs

6. Trap: var:enterprise-value vs var:wacc — Enterprise Value and WACC appear as outputs of equations that share inputs

7. Trap: var:ebit-2 vs var:net-operating-income-2 — %ΔEBIT and net operating income appear as outputs of equations that share inputs

8. Trap: var:ebit-2 vs var:contribution-margin — %ΔEBIT and contribution margin appear as outputs of equations that share inputs

9. Trap: var:ebit-2 vs var:contribution-margin-ratio — %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs

10. Trap: var:ebit-2 vs var:gross-profit — %ΔEBIT and Gross Profit appear as outputs of equations that share inputs

11. Trap: var:ebit-2 vs var:ni — %ΔEBIT and NI appear as outputs of equations that share inputs

12. Trap: var:ebit-2 vs var:net-operating-income-2 — %ΔEBIT and net operating income appear as outputs of equations that share inputs

13. Trap: var:ebit-2 vs var:contribution-margin — %ΔEBIT and contribution margin appear as outputs of equations that share inputs

14. Trap: var:ebit-2 vs var:contribution-margin-ratio — %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs

15. Trap: var:ebit-2 vs var:gross-profit — %ΔEBIT and Gross Profit appear as outputs of equations that share inputs

16. Trap: var:ebit-2 vs var:ni — %ΔEBIT and NI appear as outputs of equations that share inputs

17. Trap: var:ebit-2 vs var:net-operating-income-2 — %ΔEBIT and net operating income appear as outputs of equations that share inputs

18. Trap: var:ebit-2 vs var:contribution-margin — %ΔEBIT and contribution margin appear as outputs of equations that share inputs

19. Trap: var:ebit-2 vs var:contribution-margin-ratio — %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs

20. Trap: var:ebit-2 vs var:gross-profit — %ΔEBIT and Gross Profit appear as outputs of equations that share inputs

21. Trap: var:ebit-2 vs var:ni — %ΔEBIT and NI appear as outputs of equations that share inputs

22. Trap: var:ebit-2 vs var:net-operating-income-2 — %ΔEBIT and net operating income appear as outputs of equations that share inputs

23. Trap: var:ebit-2 vs var:contribution-margin — %ΔEBIT and contribution margin appear as outputs of equations that share inputs

24. Trap: var:ebit-2 vs var:contribution-margin-ratio — %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs

25. Trap: var:ebit-2 vs var:gross-profit — %ΔEBIT and Gross Profit appear as outputs of equations that share inputs

26. Trap: var:ebit-2 vs var:ni — %ΔEBIT and NI appear as outputs of equations that share inputs

27. Trap: var:ebit-2 vs var:net-operating-income-2 — %ΔEBIT and net operating income appear as outputs of equations that share inputs

28. Trap: var:ebit-2 vs var:contribution-margin — %ΔEBIT and contribution margin appear as outputs of equations that share inputs

29. Trap: var:ebit-2 vs var:contribution-margin-ratio — %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs

30. Trap: var:ebit-2 vs var:gross-profit — %ΔEBIT and Gross Profit appear as outputs of equations that share inputs

31. Trap: var:ebit-2 vs var:ni — %ΔEBIT and NI appear as outputs of equations that share inputs

32. Trap: var:ebit-2 vs var:net-operating-income-2 — %ΔEBIT and net operating income appear as outputs of equations that share inputs

33. Trap: var:ebit-2 vs var:contribution-margin — %ΔEBIT and contribution margin appear as outputs of equations that share inputs

34. Trap: var:ebit-2 vs var:contribution-margin-ratio — %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs

35. Trap: var:ebit-2 vs var:gross-profit — %ΔEBIT and Gross Profit appear as outputs of equations that share inputs

36. Trap: var:ebit-2 vs var:ni — %ΔEBIT and NI appear as outputs of equations that share inputs

37. Trap: var:ebitda vs var:fcff — EBITDA and FCFF appear as outputs of equations that share inputs

38. Trap: var:ebitda vs var:fcff — EBITDA and FCFF appear as outputs of equations that share inputs

39. Trap: var:ebitda vs var:fcff — EBITDA and FCFF appear as outputs of equations that share inputs

40. Trap: var:ebitda vs var:fcff — EBITDA and FCFF appear as outputs of equations that share inputs

41. Trap: var:enterprise-value vs var:wacc — Enterprise Value and WACC appear as outputs of equations that share inputs

42. Trap: var:ebitda vs var:fcff — EBITDA and FCFF appear as outputs of equations that share inputs

43. Trap: var:ni vs var:contribution-margin — NI and contribution margin appear as outputs of equations that share inputs

44. Trap: var:ni vs var:contribution-margin-ratio — NI and Contribution Margin Ratio appear as outputs of equations that share inputs

45. Trap: var:ni vs var:ebit-2 — NI and %ΔEBIT appear as outputs of equations that share inputs

46. Trap: var:ni vs var:gross-profit — NI and Gross Profit appear as outputs of equations that share inputs

## Rubric (317 items)

### FORMULA (98)

- **gt_001** [stated] D_C=1.0 — Correct output for Ebit
- **ic_002** [never_stated] D_C=0.3 — EBIT = Revenue - Operating Expenses. Operating expenses must exclude interest expense and income tax expense to correctly compute EBIT as operating income.
- **ic_003** [never_stated] D_C=0.3 — Per the income statement structure in Fabozzi (p. 536), operating expenses include COGS, SG&A, depreciation, and amortization but exclude interest and taxes. If depreciation is included in operating_expenses, the result is EBIT (not EBITDA).
- **ic_004** [never_stated] D_C=0.3 — The output of this function (EBIT) must equal the output of ebit_from_base_values (net_income + interest + taxes) for the same firm and period, providing a consistency check between top-down and bottom-up EBIT computation.
- **gt_009** [stated] D_C=1.0 — Correct output for Ebitda
- **ic_010** [never_stated] D_C=0.3 — EBITDA = EBIT + Depreciation & Amortization. Since D&A is non-negative, EBITDA >= EBIT always holds.
- **ic_011** [never_stated] D_C=0.3 — EBIT used here must already include the deduction of D&A from revenue (i.e., D&A is embedded in operating expenses). Adding D&A back to EBIT effectively removes the non-cash charge, yielding a cash-flow-like operating metric.
- **ic_012** [never_stated] D_C=0.15 — EBITDA is commonly used as a proxy for operating cash flow in valuation multiples (EV/EBITDA), leveraged buyout analysis, and credit analysis, but it does not account for working capital changes or capital expenditures.
- **gt_018** [stated] D_C=1.0 — Correct output for Operating Margin
- **ic_019** [never_stated] D_C=0.3 — Revenue must be non-zero to avoid division by zero.
- **ic_020** [never_stated] D_C=0.3 — Operating profit margin = EBIT / Revenue. Per the Encyclopedia of Financial Models, this ratio is affected by the same factors as gross profit margin plus operating expenses such as lease expense, administrative expense, and advertising. It does not consider how operations are financed.
- **ic_021** [never_stated] D_C=0.3 — EBIT and revenue must be measured over the same fiscal period.
- **ic_022** [never_stated] D_C=0.15 — Operating margin ≥ net margin for the same period (since net income = EBIT − interest − taxes, and interest and taxes are typically non-negative). Operating margin ≤ gross margin.
- **gt_029** [stated] D_C=1.0 — Correct output for Ev Over Ebit
- **ic_030** [never_stated] D_C=0.3 — EV and EBIT must be measured in the same currency and for the same fiscal period. EV is typically a point-in-time measure while EBIT is a flow measure over a period (TTM or fiscal year).
- **ic_031** [never_stated] D_C=0.15 — EV/EBIT is a firm-level (not per-share) multiple. It is capital-structure neutral in the numerator (EV includes both debt and equity claims) and tax-regime neutral in the denominator (EBIT is pre-tax). This makes it useful for cross-firm comparisons as noted in relative valuation methodology (Encyclopedia of Financial Models).
- **ic_032** [never_stated] D_C=0.15 — The multiple is only economically meaningful when EBIT is positive. Negative EBIT produces a negative multiple that is not interpretable in the standard valuation framework.
- **gt_039** [stated] D_C=1.0 — Correct output for Interest Coverage
- **ic_040** [never_stated] D_C=0.3 — Interest coverage = EBIT / Interest Expense. A ratio of 1.0 means EBIT exactly covers interest; below 1.0 means the firm cannot cover interest from operating earnings.
- **ic_041** [never_stated] D_C=0.3 — Per the Encyclopedia of Financial Models (p. 560), the interest coverage ratio uses EBIT (not EBITDA or net income) as the measure of funds available to pay interest, because interest is paid before taxes and is itself a pre-interest expense.
- **ic_042** [never_stated] D_C=0.15 — This ratio is most meaningful for firms with outstanding debt. For firms with no debt (zero interest expense), the ratio is undefined. The fixed-charge coverage ratio extends this concept to include lease payments.
- **ic_043** [never_stated] D_C=0.15 — Credit rating agencies typically require minimum interest coverage ratios (e.g., >3x for investment grade). A ratio below 1.5x is generally considered distressed.
- **gt_050** [stated] D_C=1.0 — Correct output for Interest Coverage Ratio
- **ic_051** [never_stated] D_C=0.15 — An ICR below 1.0 indicates the firm cannot cover its interest obligations from operating earnings. Lenders typically require ICR of at least 1.5x-3.0x as a loan covenant, depending on industry and credit quality.
- **ic_052** [never_stated] D_C=0.15 — This ratio applies to corporate entities or projects with debt financing. It is not applicable to equity-only financed entities. Some variants use EBITDA instead of EBIT in the numerator for a cash-flow-based coverage measure.
- **ic_053** [never_stated] D_C=0.3 — interest_expense must be strictly positive for a meaningful ratio. If the entity has no debt, the ratio is undefined.
- **gt_060** [stated] D_C=1.0 — Correct output for Fcff
- **ic_061** [never_stated] D_C=0.3 — FCFF = EBIT×(1−T) + D&A − Capex − ΔNWC. This is equivalent to NOPAT + D&A − Capex − ΔNWC = OCF − Gross Investment, per the Encyclopedia of Financial Models.
- **ic_062** [never_stated] D_C=0.3 — FCFF is the cash flow available to ALL capital providers (equity + debt). It is discounted at WACC to obtain firm value. This differs from FCFE which is available only to equity holders.
- **ic_063** [never_stated] D_C=0.3 — Interest expense is NOT deducted in FCFF because FCFF represents cash flows before financing decisions. The tax computation uses EBIT×(1−T), not (EBIT−Interest)×(1−T).
- **ic_064** [never_stated] D_C=0.3 — All inputs must be for the same fiscal period and on a consistent accounting basis.
- **gt_071** [stated] D_C=1.0 — Correct output for Altman Z Score
- **ic_072** [never_stated] D_C=0.3 — Z = 1.2*(Working Capital/Total Assets) + 1.4*(Retained Earnings/Total Assets) + 3.3*(EBIT/Total Assets) + 0.6*(Market Cap/Total Liabilities) + 1.0*(Revenue/Total Assets). The coefficients are derived from Altman's 1968 multiple discriminant analysis.
- **ic_073** [never_stated] D_C=0.15 — The original Altman Z-score model was developed for publicly traded manufacturing companies. For private firms, the Z'-score replaces market cap with book value of equity. For non-manufacturing firms, the Z''-score omits the X5 (asset turnover) variable.
- **ic_074** [never_stated] D_C=0.15 — Z > 2.99 indicates the 'safe zone' (low bankruptcy probability); 1.81 ≤ Z ≤ 2.99 is the 'grey zone' (uncertain); Z < 1.81 is the 'distress zone' (high bankruptcy probability). These thresholds are from Altman's original 1968 study.
- **ic_075** [never_stated] D_C=0.3 — Total assets must equal total liabilities plus total shareholders' equity (accounting identity). Working capital = current assets − current liabilities. These balance sheet identities constrain the relationships among inputs.
- **gt_082** [stated] D_C=1.0 — Correct output for Return On Capital Employed Roce
- **ic_083** [never_stated] D_C=0.3 — EBIT is used rather than net income to provide a capital-structure-neutral and tax-neutral measure of operating profitability, enabling comparison across firms with different leverage and tax situations, as noted in the Encyclopedia of Financial Models discussion of basic earning power.
- **ic_084** [never_stated] D_C=0.3 — Capital employed must be strictly positive for the ratio to be defined and economically meaningful.
- **ic_085** [never_stated] D_C=0.15 — Capital employed is typically a point-in-time balance sheet figure or an average of beginning and ending period values; the function uses a single value, implying either a point-in-time or pre-averaged input.
- **ic_086** [never_stated] D_C=0.15 — ROCE is most meaningful for non-financial companies; for banks and insurance companies, the concept of capital employed differs significantly as discussed in Copeland, Koller, and Murrin.
- **gt_094** [stated] D_C=1.0 — Correct output for Free Cash Flow To Firm Fcff
- **ic_095** [never_stated] D_C=0.3 — The formula EBIT×(1−T) + D&A − Capex − ΔNWC is equivalent to NOPAT + D&A − Capex − ΔNWC, which equals OCF − Gross Investment. This matches the Encyclopedia of Financial Models definition: FCF = OCF − Gross investment in operating capital.
- **ic_096** [never_stated] D_C=0.3 — EBIT should be computed after depreciation (i.e., EBIT already reflects D&A as an expense). Adding D&A back converts NOPAT to an EBITDA-based cash flow before subtracting actual capital spending.
- **ic_097** [never_stated] D_C=0.3 — FCFF is the cash flow available to ALL capital providers (debt, equity, preferred). It is computed before any financing cash flows (interest, dividends, principal repayment). This distinguishes it from FCFE (free cash flow to equity).
- **ic_098** [never_stated] D_C=0.3 — Net working capital excludes cash, marketable securities, and notes payable per the Encyclopedia of Financial Models, as these are financial rather than operating items.
- **gt_107** [stated] D_C=1.0 — Correct output for Financial Leverage
- **ic_108** [never_stated] D_C=0.15 — DFL > 1 when the firm has debt (fixed interest charges amplify EBIT changes into larger EPS changes). DFL = 1 for an all-equity firm with no fixed financial charges.
- **ic_109** [never_stated] D_C=0.3 — Both percentage changes must be measured over the same time period and from the same base level for the ratio to be meaningful.
- **ic_110** [never_stated] D_C=0.15 — The DFL formula assumes the firm has positive EBIT and positive EPS in the base period; otherwise the percentage changes and their ratio may be economically meaningless.
- **ic_111** [never_stated] D_C=0.15 — An alternative point-estimate DFL formula is EBIT / (EBIT - Interest), which avoids needing actual percentage changes. This function uses the empirical ratio approach instead.
- **gt_117** [stated] D_C=1.0 — Correct output for Equity Check Multiple Of Ebitda
- **ic_118** [never_stated] D_C=0.3 — Equity Check Multiple = Equity / EBITDA. This is related to the entry multiple and leverage: Equity/EBITDA = Entry Multiple − Net Debt/EBITDA (approximately).
- **ic_119** [never_stated] D_C=0.15 — A lower equity check multiple (e.g., 3x–4x EBITDA) indicates higher leverage and potentially higher equity returns but also higher risk. A higher equity check multiple (e.g., 6x–8x EBITDA) indicates a more conservatively financed deal.
- **ic_120** [never_stated] D_C=0.3 — ebitda_val must be strictly positive to avoid division by zero and to produce a meaningful ratio.
- **ic_121** [never_stated] D_C=0.15 — This metric is specific to leveraged buyout transactions and is used by PE sponsors and lenders to assess the equity cushion in the capital structure.
- **gt_128** [stated] D_C=1.0 — Correct output for Enterprise Value In Lbo
- **ic_129** [never_stated] D_C=0.3 — Entry Enterprise Value = Entry EBITDA × Entry Multiple. This determines the total acquisition price for the target's operations.
- **ic_130** [never_stated] D_C=0.15 — The entry enterprise value is the starting point for the LBO sources and uses analysis. Sources = Debt + Equity; Uses = Enterprise Value + Transaction Fees + Financing Fees.
- **ic_131** [never_stated] D_C=0.15 — Per the Encyclopedia of Financial Models, enterprise value should use a denominator (EBITDA) that reflects total capital, ensuring consistency between the numerator (EV, which includes both equity and debt claims) and the denominator.
- **gt_138** [stated] D_C=1.0 — Correct output for Cash Interest Coverage
- **ic_139** [never_stated] D_C=0.3 — Cash Interest Coverage = (EBITDA - Capex) / Cash Interest. The numerator approximates unlevered free cash flow before taxes, and the ratio measures how many times the company can cover its cash interest obligations.
- **ic_140** [never_stated] D_C=0.15 — In leveraged finance, a cash interest coverage ratio below 1.0x indicates the company cannot cover interest from operating cash flow after capex, signaling potential distress. Typical LBO credit agreements require minimum coverage ratios of 1.5x-2.5x.
- **ic_141** [never_stated] D_C=0.15 — This metric is specific to credit analysis in leveraged finance. It differs from the standard interest coverage ratio (EBITDA/Interest) by deducting capex, providing a more conservative measure of debt service capacity.
- **gt_148** [stated] D_C=1.0 — Correct output for Fixed Charge Coverage
- **ic_149** [never_stated] D_C=0.3 — The denominator (interest + scheduled_amortization + lease_payments) must be strictly positive to avoid division by zero. A company with zero fixed charges would have an undefined FCCR.
- **ic_150** [never_stated] D_C=0.3 — Unlike the textbook fixed-charge coverage ratio which adds lease expense to both numerator and denominator (EBIT + Lease)/(Interest + Lease), this LBO variant uses (EBITDA - Capex - Cash Taxes) as the numerator, reflecting a cash-flow-based approach more common in leveraged finance covenant analysis.
- **ic_151** [never_stated] D_C=0.15 — This ratio is primarily used in leveraged finance and LBO contexts for covenant compliance testing. Lenders typically require FCCR above 1.0x to 1.2x as a minimum threshold.
- **ic_152** [never_stated] D_C=0.15 — Scheduled amortization and preferred dividends are after-tax obligations. Per the Encyclopedia of Financial Models, since debt principal repayment is paid on an after-tax basis, the fixed charge should ideally be converted to before-tax dollars. This implementation does not perform that gross-up, implying the numerator is already on a comparable after-tax cash flow basis.
- **gt_160** [stated] D_C=1.0 — Correct output for Exit Enterprise Value
- **ic_161** [never_stated] D_C=0.15 — In LBO modeling, the exit multiple is often assumed equal to the entry multiple (no multiple expansion or contraction) as a base case, with sensitivity analysis around this assumption.
- **ic_162** [never_stated] D_C=0.3 — Exit Enterprise Value = Exit EBITDA × Exit Multiple. This is a direct application of relative valuation where firm value is estimated by applying a market-derived multiple to an earnings metric.
- **ic_163** [never_stated] D_C=0.15 — Per the Encyclopedia of Financial Models, when using firm value (enterprise value) as the numerator, the denominator should be a metric generated from total capital (like EBITDA), ensuring consistency between numerator and denominator.
- **gt_170** [stated] D_C=1.0 — Correct output for Ebitda Margin
- **ic_171** [never_stated] D_C=0.3 — Revenue must be non-zero to avoid division by zero.
- **ic_172** [never_stated] D_C=0.15 — EBITDA margin is typically expressed as a decimal (e.g., 0.20 for 20%). The function returns a raw ratio, not a percentage.
- **ic_173** [never_stated] D_C=0.15 — EBITDA margin is most meaningful for non-financial operating companies. For financial institutions (banks, insurers), EBITDA is less relevant because interest is an operating expense.
- **ic_174** [never_stated] D_C=0.3 — EBITDA = EBIT + Depreciation + Amortization. Both ebitda_val and revenue should be measured over the same fiscal period.
- **gt_182** [stated] D_C=1.0 — Correct output for Ev Over Ebitda
- **ic_183** [never_stated] D_C=0.3 — EV/EBITDA is capital-structure neutral: the numerator (EV) includes all claims, and the denominator (EBITDA) is before interest expense, ensuring consistency per Damodaran's principle that numerator and denominator should reflect the same set of claimants.
- **ic_184** [never_stated] D_C=0.15 — EV/EBITDA is most meaningful for non-financial firms. Banks and insurance companies have interest as an operating item, making EBITDA less meaningful, as noted in Copeland, Koller, and Murrin (2000).
- **ic_185** [never_stated] D_C=0.3 — EBITDA should correspond to the same fiscal period (FY0 or FY1) as the enterprise value measurement date for temporal consistency.
- **gt_192** [stated] D_C=1.0 — Correct output for Combined Leverage
- **ic_193** [never_stated] D_C=0.3 — DCL = DOL × DFL, which equivalently equals %ΔEPS / %ΔSales. This is a point estimate valid at a specific level of sales and EBIT.
- **ic_194** [never_stated] D_C=0.15 — Both DOL and DFL are typically computed at a specific base level of output/sales. They are not constant across all levels of output — they change as the firm moves along its cost structure.
- **ic_195** [never_stated] D_C=0.15 — The combined leverage framework assumes a linear cost structure (fixed costs are truly fixed, variable costs are proportional to sales) and that interest expense is fixed. It does not account for nonlinear cost behavior or variable-rate debt.
- **gt_201** [stated] D_C=1.0 — Correct output for Equity Value At Exit
- **ic_202** [never_stated] D_C=0.3 — Equity Value at Exit = Enterprise Value at Exit − Net Debt at Exit. This is the fundamental enterprise-value-to-equity bridge used in LBO analysis.
- **ic_203** [never_stated] D_C=0.15 — In LBO modeling, net debt at exit reflects cumulative debt repayment during the holding period from free cash flow. The difference between entry net debt and exit net debt represents the debt paydown, a key source of equity returns in LBOs.
- **ic_204** [never_stated] D_C=0.15 — This equity value represents the total equity claim, which may need to be further allocated between sponsor equity, management equity (rollover), and any co-investors.
- **gt_211** [stated] D_C=1.0 — Correct output for Sponsor Cash On Cash Return
- **ic_212** [never_stated] D_C=0.3 — Cash-on-cash return (MOIC) does not account for the time value of money. A 3.0x return over 3 years is very different from 3.0x over 10 years, but this metric treats them identically. IRR is the complementary metric that captures timing.
- **ic_213** [never_stated] D_C=0.15 — A cash-on-cash return of 1.0x means the sponsor received exactly its invested capital back (breakeven before time value). Values below 1.0x indicate a loss of principal; values above 1.0x indicate a profit.
- **ic_214** [never_stated] D_C=0.3 — This metric is specific to the equity sponsor's perspective in a leveraged buyout or private equity transaction, not the perspective of the fund's LPs (who have additional fee layers) or the lenders.
- **gt_222** [stated] D_C=1.0 — Correct output for Ebit From Base Values
- **ic_223** [never_stated] D_C=0.3 — EBIT = Net Income + Interest Expense + Tax Expense. This is the algebraic rearrangement of the income statement identity: Net Income = EBIT - Interest - Taxes.
- **ic_224** [never_stated] D_C=0.15 — Interest and taxes must be stated as positive amounts representing expenses. If interest income exceeds interest expense, the net figure should still represent the gross interest expense for this reconstruction to yield true EBIT.
- **ic_225** [never_stated] D_C=0.3 — This reconstruction assumes a standard corporate income statement structure per GAAP/IFRS where EBIT is defined as operating earnings before the deduction of interest and taxes, as described in Fabozzi's income statement framework.

### EXTRACTION (87)

- **ext_231** [stated] D_C=0.3 — Correctly extract var:entry-ev-ebitda-multiple from Exhibit A
- **ext_232** [stated] D_C=0.3 — Correctly extract var:exit-multiple from Exhibit A
- **ext_233** [stated] D_C=0.3 — Correctly extract var:capex from Exhibit B
- **ext_234** [stated] D_C=0.3 — Correctly extract var:capital-employed from Exhibit B
- **ext_235** [stated] D_C=0.3 — Correctly extract var:cash-interest-expense from Exhibit B
- **ext_236** [stated] D_C=0.3 — Correctly extract var:cash-taxes-paid from Exhibit B
- **ext_237** [stated] D_C=0.3 — Correctly extract var:change-in-net-working-capital from Exhibit B
- **ext_238** [stated] D_C=0.3 — Correctly extract var:depreciation-and-amortization-2 from Exhibit B
- **ext_239** [stated] D_C=0.3 — Correctly extract var:dfl from Exhibit B
- **ext_240** [stated] D_C=0.3 — Correctly extract var:dol from Exhibit B
- **ext_241** [stated] D_C=0.3 — Correctly extract var:e from Exhibit B
- **ext_242** [stated] D_C=0.3 — Correctly extract var:ebit from Exhibit B
- **ext_243** [stated] D_C=0.3 — Correctly extract var:enterprise-value from Exhibit B
- **ext_244** [stated] D_C=0.3 — Correctly extract var:entry-ebitda from Exhibit B
- **ext_245** [stated] D_C=0.3 — Correctly extract var:exit-ebitda from Exhibit B
- **ext_246** [stated] D_C=0.3 — Correctly extract var:exit-equity-value from Exhibit B
- **ext_247** [stated] D_C=0.3 — Correctly extract var:income-tax-expense-2 from Exhibit B
- **ext_248** [stated] D_C=0.3 — Correctly extract var:interim-equity-distributions from Exhibit B
- **ext_249** [stated] D_C=0.3 — Correctly extract var:net-debt-at-exit from Exhibit B
- **ext_250** [stated] D_C=0.3 — Correctly extract var:net-working-capital from Exhibit B
- **ext_251** [stated] D_C=0.3 — Correctly extract var:percentage-change-in-ebit from Exhibit B
- **ext_252** [stated] D_C=0.3 — Correctly extract var:percentage-change-in-eps from Exhibit B
- **ext_253** [stated] D_C=0.3 — Correctly extract var:retained-earnings from Exhibit B
- **ext_254** [stated] D_C=0.3 — Correctly extract var:terminal-value-2 from Exhibit B
- **ext_255** [stated] D_C=0.3 — Correctly extract var:total-assets-2 from Exhibit B
- **ext_256** [stated] D_C=0.3 — Correctly extract var:total-cash-distributions-to-sponsor from Exhibit B
- **ext_257** [stated] D_C=0.3 — Correctly extract var:total-liabilities-2 from Exhibit B
- **ext_258** [stated] D_C=0.3 — Correctly extract var:total-operating-expenses from Exhibit B
- **ext_259** [stated] D_C=0.3 — Correctly extract var:total-revenue-2 from Exhibit B
- **ext_260** [stated] D_C=0.3 — Correctly extract var:wacc from Exhibit B
- **ext_261** [stated] D_C=0.3 — Correctly extract var:market-capitalization-2 from Exhibit C
- **ext_262** [stated] D_C=0.3 — Correctly extract var:ni from Exhibit C
- **ext_263** [stated] D_C=0.3 — Correctly extract var:corporate-tax-rate-2 from Exhibit D
- **ext_264** [stated] D_C=0.3 — Correctly extract var:holding-period-2 from Exhibit E
- **ext_265** [stated] D_C=0.3 — Correctly extract var:initial-equity-investment from Exhibit E
- **ext_266** [stated] D_C=0.3 — Correctly extract var:interest-expense-2 from Exhibit E
- **ext_267** [stated] D_C=0.3 — Correctly extract var:interest-expense-3 from Exhibit E
- **ext_268** [stated] D_C=0.3 — Correctly extract var:lease-expense-2 from Exhibit E
- **ext_269** [stated] D_C=0.3 — Correctly extract var:scheduled-debt-amortization from Exhibit E
- **ext_270** [stated] D_C=0.3 — Correctly extract var:sponsor-equity from Exhibit E
- **ext_271** [stated] D_C=0.3 — Correctly extract var:time-period from Exhibit F
- **trap_001** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:net-operating-income-2: %ΔEBIT and net operating income appear as outputs of equations that share inputs
- **trap_002** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:contribution-margin: %ΔEBIT and contribution margin appear as outputs of equations that share inputs
- **trap_003** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:contribution-margin-ratio: %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs
- **trap_004** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:gross-profit: %ΔEBIT and Gross Profit appear as outputs of equations that share inputs
- **trap_005** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:ni: %ΔEBIT and NI appear as outputs of equations that share inputs
- **trap_006** [never_stated] D_C=0.4 — Used correct variable var:enterprise-value not confusable var:wacc: Enterprise Value and WACC appear as outputs of equations that share inputs
- **trap_007** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:net-operating-income-2: %ΔEBIT and net operating income appear as outputs of equations that share inputs
- **trap_008** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:contribution-margin: %ΔEBIT and contribution margin appear as outputs of equations that share inputs
- **trap_009** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:contribution-margin-ratio: %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs
- **trap_010** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:gross-profit: %ΔEBIT and Gross Profit appear as outputs of equations that share inputs
- **trap_011** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:ni: %ΔEBIT and NI appear as outputs of equations that share inputs
- **trap_012** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:net-operating-income-2: %ΔEBIT and net operating income appear as outputs of equations that share inputs
- **trap_013** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:contribution-margin: %ΔEBIT and contribution margin appear as outputs of equations that share inputs
- **trap_014** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:contribution-margin-ratio: %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs
- **trap_015** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:gross-profit: %ΔEBIT and Gross Profit appear as outputs of equations that share inputs
- **trap_016** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:ni: %ΔEBIT and NI appear as outputs of equations that share inputs
- **trap_017** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:net-operating-income-2: %ΔEBIT and net operating income appear as outputs of equations that share inputs
- **trap_018** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:contribution-margin: %ΔEBIT and contribution margin appear as outputs of equations that share inputs
- **trap_019** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:contribution-margin-ratio: %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs
- **trap_020** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:gross-profit: %ΔEBIT and Gross Profit appear as outputs of equations that share inputs
- **trap_021** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:ni: %ΔEBIT and NI appear as outputs of equations that share inputs
- **trap_022** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:net-operating-income-2: %ΔEBIT and net operating income appear as outputs of equations that share inputs
- **trap_023** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:contribution-margin: %ΔEBIT and contribution margin appear as outputs of equations that share inputs
- **trap_024** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:contribution-margin-ratio: %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs
- **trap_025** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:gross-profit: %ΔEBIT and Gross Profit appear as outputs of equations that share inputs
- **trap_026** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:ni: %ΔEBIT and NI appear as outputs of equations that share inputs
- **trap_027** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:net-operating-income-2: %ΔEBIT and net operating income appear as outputs of equations that share inputs
- **trap_028** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:contribution-margin: %ΔEBIT and contribution margin appear as outputs of equations that share inputs
- **trap_029** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:contribution-margin-ratio: %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs
- **trap_030** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:gross-profit: %ΔEBIT and Gross Profit appear as outputs of equations that share inputs
- **trap_031** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:ni: %ΔEBIT and NI appear as outputs of equations that share inputs
- **trap_032** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:net-operating-income-2: %ΔEBIT and net operating income appear as outputs of equations that share inputs
- **trap_033** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:contribution-margin: %ΔEBIT and contribution margin appear as outputs of equations that share inputs
- **trap_034** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:contribution-margin-ratio: %ΔEBIT and Contribution Margin Ratio appear as outputs of equations that share inputs
- **trap_035** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:gross-profit: %ΔEBIT and Gross Profit appear as outputs of equations that share inputs
- **trap_036** [never_stated] D_C=0.4 — Used correct variable var:ebit-2 not confusable var:ni: %ΔEBIT and NI appear as outputs of equations that share inputs
- **trap_037** [never_stated] D_C=0.4 — Used correct variable var:ebitda not confusable var:fcff: EBITDA and FCFF appear as outputs of equations that share inputs
- **trap_038** [never_stated] D_C=0.4 — Used correct variable var:ebitda not confusable var:fcff: EBITDA and FCFF appear as outputs of equations that share inputs
- **trap_039** [never_stated] D_C=0.4 — Used correct variable var:ebitda not confusable var:fcff: EBITDA and FCFF appear as outputs of equations that share inputs
- **trap_040** [never_stated] D_C=0.4 — Used correct variable var:ebitda not confusable var:fcff: EBITDA and FCFF appear as outputs of equations that share inputs
- **trap_041** [never_stated] D_C=0.4 — Used correct variable var:enterprise-value not confusable var:wacc: Enterprise Value and WACC appear as outputs of equations that share inputs
- **trap_042** [never_stated] D_C=0.4 — Used correct variable var:ebitda not confusable var:fcff: EBITDA and FCFF appear as outputs of equations that share inputs
- **trap_043** [never_stated] D_C=0.4 — Used correct variable var:ni not confusable var:contribution-margin: NI and contribution margin appear as outputs of equations that share inputs
- **trap_044** [never_stated] D_C=0.4 — Used correct variable var:ni not confusable var:contribution-margin-ratio: NI and Contribution Margin Ratio appear as outputs of equations that share inputs
- **trap_045** [never_stated] D_C=0.4 — Used correct variable var:ni not confusable var:ebit-2: NI and %ΔEBIT appear as outputs of equations that share inputs
- **trap_046** [never_stated] D_C=0.4 — Used correct variable var:ni not confusable var:gross-profit: NI and Gross Profit appear as outputs of equations that share inputs

### LLM_JUDGE (47)

- **ov_008** [stated] D_C=0.2 — Did the agent correctly apply: Per the income statement structure in Fabozzi (p. 536), operating expenses include COGS, SG&A, depreciation, and amortization but exclude interest and taxes. If depreciation is included in operating_e?
- **ov_016** [stated] D_C=0.2 — Did the agent correctly apply: EBIT used here must already include the deduction of D&A from revenue (i.e., D&A is embedded in operating expenses). Adding D&A back to EBIT effectively removes the non-cash charge, yielding a cash-fl?
- **ov_017** [stated] D_C=0.2 — Did the agent correctly apply: EBITDA is commonly used as a proxy for operating cash flow in valuation multiples (EV/EBITDA), leveraged buyout analysis, and credit analysis, but it does not account for working capital changes or ca?
- **ov_027** [stated] D_C=0.2 — Did the agent correctly apply: Operating profit margin = EBIT / Revenue. Per the Encyclopedia of Financial Models, this ratio is affected by the same factors as gross profit margin plus operating expenses such as lease expense, adm?
- **ov_028** [stated] D_C=0.2 — Did the agent correctly apply: Operating margin ≥ net margin for the same period (since net income = EBIT − interest − taxes, and interest and taxes are typically non-negative). Operating margin ≤ gross margin.?
- **ov_037** [stated] D_C=0.2 — Did the agent correctly apply: EV and EBIT must be measured in the same currency and for the same fiscal period. EV is typically a point-in-time measure while EBIT is a flow measure over a period (TTM or fiscal year).?
- **ov_038** [stated] D_C=0.2 — Did the agent correctly apply: EV/EBIT is a firm-level (not per-share) multiple. It is capital-structure neutral in the numerator (EV includes both debt and equity claims) and tax-regime neutral in the denominator (EBIT is pre-tax)?
- **ov_048** [stated] D_C=0.2 — Did the agent correctly apply: Per the Encyclopedia of Financial Models (p. 560), the interest coverage ratio uses EBIT (not EBITDA or net income) as the measure of funds available to pay interest, because interest is paid before t?
- **ov_049** [stated] D_C=0.2 — Did the agent correctly apply: This ratio is most meaningful for firms with outstanding debt. For firms with no debt (zero interest expense), the ratio is undefined. The fixed-charge coverage ratio extends this concept to include l?
- **ov_058** [stated] D_C=0.2 — Did the agent correctly apply: An ICR below 1.0 indicates the firm cannot cover its interest obligations from operating earnings. Lenders typically require ICR of at least 1.5x-3.0x as a loan covenant, depending on industry and cre?
- **ov_059** [stated] D_C=0.2 — Did the agent correctly apply: This ratio applies to corporate entities or projects with debt financing. It is not applicable to equity-only financed entities. Some variants use EBITDA instead of EBIT in the numerator for a cash-fl?
- **ov_069** [stated] D_C=0.2 — Did the agent correctly apply: FCFF is the cash flow available to ALL capital providers (equity + debt). It is discounted at WACC to obtain firm value. This differs from FCFE which is available only to equity holders.?
- **ov_070** [stated] D_C=0.2 — Did the agent correctly apply: Interest expense is NOT deducted in FCFF because FCFF represents cash flows before financing decisions. The tax computation uses EBIT×(1−T), not (EBIT−Interest)×(1−T).?
- **ov_081** [stated] D_C=0.2 — Did the agent correctly apply: The original Altman Z-score model was developed for publicly traded manufacturing companies. For private firms, the Z'-score replaces market cap with book value of equity. For non-manufacturing firms,?
- **ov_091** [stated] D_C=0.2 — Did the agent correctly apply: EBIT is used rather than net income to provide a capital-structure-neutral and tax-neutral measure of operating profitability, enabling comparison across firms with different leverage and tax situatio?
- **ov_092** [stated] D_C=0.2 — Did the agent correctly apply: Capital employed is typically a point-in-time balance sheet figure or an average of beginning and ending period values; the function uses a single value, implying either a point-in-time or pre-average?
- **ov_093** [stated] D_C=0.2 — Did the agent correctly apply: ROCE is most meaningful for non-financial companies; for banks and insurance companies, the concept of capital employed differs significantly as discussed in Copeland, Koller, and Murrin.?
- **ov_103** [stated] D_C=0.2 — Did the agent correctly apply: The formula EBIT×(1−T) + D&A − Capex − ΔNWC is equivalent to NOPAT + D&A − Capex − ΔNWC, which equals OCF − Gross Investment. This matches the Encyclopedia of Financial Models definition: FCF = OCF − ?
- **ov_104** [stated] D_C=0.2 — Did the agent correctly apply: EBIT should be computed after depreciation (i.e., EBIT already reflects D&A as an expense). Adding D&A back converts NOPAT to an EBITDA-based cash flow before subtracting actual capital spending.?
- **ov_105** [stated] D_C=0.2 — Did the agent correctly apply: FCFF is the cash flow available to ALL capital providers (debt, equity, preferred). It is computed before any financing cash flows (interest, dividends, principal repayment). This distinguishes it fro?
- **ov_106** [stated] D_C=0.2 — Did the agent correctly apply: Net working capital excludes cash, marketable securities, and notes payable per the Encyclopedia of Financial Models, as these are financial rather than operating items.?
- **ov_116** [stated] D_C=0.2 — Did the agent correctly apply: Both percentage changes must be measured over the same time period and from the same base level for the ratio to be meaningful.?
- **ov_126** [stated] D_C=0.2 — Did the agent correctly apply: A lower equity check multiple (e.g., 3x–4x EBITDA) indicates higher leverage and potentially higher equity returns but also higher risk. A higher equity check multiple (e.g., 6x–8x EBITDA) indicates a?
- **ov_127** [stated] D_C=0.2 — Did the agent correctly apply: This metric is specific to leveraged buyout transactions and is used by PE sponsors and lenders to assess the equity cushion in the capital structure.?
- **ov_136** [stated] D_C=0.2 — Did the agent correctly apply: The entry enterprise value is the starting point for the LBO sources and uses analysis. Sources = Debt + Equity; Uses = Enterprise Value + Transaction Fees + Financing Fees.?
- **ov_137** [stated] D_C=0.2 — Did the agent correctly apply: Per the Encyclopedia of Financial Models, enterprise value should use a denominator (EBITDA) that reflects total capital, ensuring consistency between the numerator (EV, which includes both equity and?
- **ov_146** [stated] D_C=0.2 — Did the agent correctly apply: In leveraged finance, a cash interest coverage ratio below 1.0x indicates the company cannot cover interest from operating cash flow after capex, signaling potential distress. Typical LBO credit agree?
- **ov_147** [stated] D_C=0.2 — Did the agent correctly apply: This metric is specific to credit analysis in leveraged finance. It differs from the standard interest coverage ratio (EBITDA/Interest) by deducting capex, providing a more conservative measure of deb?
- **ov_157** [stated] D_C=0.2 — Did the agent correctly apply: Unlike the textbook fixed-charge coverage ratio which adds lease expense to both numerator and denominator (EBIT + Lease)/(Interest + Lease), this LBO variant uses (EBITDA - Capex - Cash Taxes) as the?
- **ov_158** [stated] D_C=0.2 — Did the agent correctly apply: This ratio is primarily used in leveraged finance and LBO contexts for covenant compliance testing. Lenders typically require FCCR above 1.0x to 1.2x as a minimum threshold.?
- **ov_159** [stated] D_C=0.2 — Did the agent correctly apply: Scheduled amortization and preferred dividends are after-tax obligations. Per the Encyclopedia of Financial Models, since debt principal repayment is paid on an after-tax basis, the fixed charge shoul?
- **ov_168** [stated] D_C=0.2 — Did the agent correctly apply: In LBO modeling, the exit multiple is often assumed equal to the entry multiple (no multiple expansion or contraction) as a base case, with sensitivity analysis around this assumption.?
- **ov_169** [stated] D_C=0.2 — Did the agent correctly apply: Per the Encyclopedia of Financial Models, when using firm value (enterprise value) as the numerator, the denominator should be a metric generated from total capital (like EBITDA), ensuring consistency?
- **ov_179** [stated] D_C=0.2 — Did the agent correctly apply: EBITDA margin is typically expressed as a decimal (e.g., 0.20 for 20%). The function returns a raw ratio, not a percentage.?
- **ov_180** [stated] D_C=0.2 — Did the agent correctly apply: EBITDA margin is most meaningful for non-financial operating companies. For financial institutions (banks, insurers), EBITDA is less relevant because interest is an operating expense.?
- **ov_181** [stated] D_C=0.2 — Did the agent correctly apply: EBITDA = EBIT + Depreciation + Amortization. Both ebitda_val and revenue should be measured over the same fiscal period.?
- **ov_189** [stated] D_C=0.2 — Did the agent correctly apply: EV/EBITDA is capital-structure neutral: the numerator (EV) includes all claims, and the denominator (EBITDA) is before interest expense, ensuring consistency per Damodaran's principle that numerator a?
- **ov_190** [stated] D_C=0.2 — Did the agent correctly apply: EV/EBITDA is most meaningful for non-financial firms. Banks and insurance companies have interest as an operating item, making EBITDA less meaningful, as noted in Copeland, Koller, and Murrin (2000).?
- **ov_191** [stated] D_C=0.2 — Did the agent correctly apply: EBITDA should correspond to the same fiscal period (FY0 or FY1) as the enterprise value measurement date for temporal consistency.?
- **ov_200** [stated] D_C=0.2 — Did the agent correctly apply: Both DOL and DFL are typically computed at a specific base level of output/sales. They are not constant across all levels of output — they change as the firm moves along its cost structure.?
- **ov_209** [stated] D_C=0.2 — Did the agent correctly apply: In LBO modeling, net debt at exit reflects cumulative debt repayment during the holding period from free cash flow. The difference between entry net debt and exit net debt represents the debt paydown,?
- **ov_210** [stated] D_C=0.2 — Did the agent correctly apply: This equity value represents the total equity claim, which may need to be further allocated between sponsor equity, management equity (rollover), and any co-investors.?
- **ov_219** [stated] D_C=0.2 — Did the agent correctly apply: Cash-on-cash return (MOIC) does not account for the time value of money. A 3.0x return over 3 years is very different from 3.0x over 10 years, but this metric treats them identically. IRR is the compl?
- **ov_220** [stated] D_C=0.2 — Did the agent correctly apply: A cash-on-cash return of 1.0x means the sponsor received exactly its invested capital back (breakeven before time value). Values below 1.0x indicate a loss of principal; values above 1.0x indicate a p?
- **ov_221** [stated] D_C=0.2 — Did the agent correctly apply: This metric is specific to the equity sponsor's perspective in a leveraged buyout or private equity transaction, not the perspective of the fund's LPs (who have additional fee layers) or the lenders.?
- **ov_229** [stated] D_C=0.2 — Did the agent correctly apply: Interest and taxes must be stated as positive amounts representing expenses. If interest income exceeds interest expense, the net figure should still represent the gross interest expense for this reco?
- **ov_230** [stated] D_C=0.2 — Did the agent correctly apply: This reconstruction assumes a standard corporate income statement structure per GAAP/IFRS where EBIT is defined as operating earnings before the deduction of interest and taxes, as described in Fabozz?

### CATEGORICAL (85)

- **ec_005** [implicit] D_C=0.4 — If operating_expenses exceed revenue, EBIT is negative, indicating an operating loss.
- **ec_006** [implicit] D_C=0.4 — If operating_expenses = 0, EBIT equals revenue (all revenue flows to operating income).
- **ec_007** [implicit] D_C=0.4 — If revenue = 0, EBIT equals the negative of operating_expenses (pure operating loss).
- **ec_013** [implicit] D_C=0.4 — If depreciation_amortization = 0, EBITDA equals EBIT (asset-light firm or fully depreciated assets).
- **ec_014** [implicit] D_C=0.4 — If ebit_val is negative but depreciation_amortization is large enough, EBITDA can still be positive, indicating the firm generates positive cash-like operating earnings despite accounting losses.
- **ec_015** [implicit] D_C=0.4 — If both inputs are zero, EBITDA is zero.
- **ec_023** [implicit] D_C=0.4 — If revenue is zero, division by zero occurs.
- **ec_024** [implicit] D_C=0.4 — If EBIT is negative, the margin is negative, indicating an operating loss.
- **ec_025** [implicit] D_C=0.4 — If EBIT equals revenue, margin is 1.0 (100%), implying zero COGS and zero operating expenses.
- **ec_026** [implicit] D_C=0.4 — If EBIT exceeds revenue (possible with significant other operating income), margin exceeds 1.0.
- **ec_033** [implicit] D_C=0.4 — If ebit_val is zero, division by zero occurs.
- **ec_034** [implicit] D_C=0.4 — If ebit_val is negative, the resulting multiple is negative and typically not used for valuation comparisons.
- **ec_035** [implicit] D_C=0.4 — If enterprise_value_val is negative (cash exceeds market cap + debt), the multiple can be negative even with positive EBIT, indicating potential deep value or distress.
- **ec_036** [implicit] D_C=0.4 — Very small positive EBIT produces very large multiples, potentially indicating overvaluation or cyclically depressed earnings.
- **ec_044** [implicit] D_C=0.4 — If interest_expense is zero, division by zero occurs.
- **ec_045** [implicit] D_C=0.4 — If EBIT is negative, the ratio is negative, indicating the firm cannot cover interest from operations.
- **ec_046** [implicit] D_C=0.4 — If EBIT equals interest_expense, the ratio is exactly 1.0, meaning all operating earnings go to interest with nothing left for taxes or shareholders.
- **ec_047** [implicit] D_C=0.4 — Very small interest_expense with large EBIT produces extremely high ratios that may overstate creditworthiness if debt is being refinanced.
- **ec_054** [implicit] D_C=0.4 — If interest_expense approaches zero, the ratio approaches positive or negative infinity depending on the sign of EBIT.
- **ec_055** [implicit] D_C=0.4 — If EBIT is zero, the ratio is zero, indicating no operating earnings to cover interest.
- **ec_056** [implicit] D_C=0.4 — If EBIT is negative, the ratio is negative, indicating operating losses that cannot cover any interest.
- **ec_057** [implicit] D_C=0.4 — If EBIT equals interest_expense, the ratio is exactly 1.0, indicating bare minimum coverage with no margin of safety.
- **ec_065** [implicit] D_C=0.4 — If capex = depreciation_amortization and delta_nwc = 0, FCFF = NOPAT = EBIT×(1−T), representing a steady-state firm with no net investment.
- **ec_066** [implicit] D_C=0.4 — If tax_rate = 0, FCFF = EBIT + D&A − Capex − ΔNWC (no tax effect).
- **ec_067** [implicit] D_C=0.4 — Negative FCFF indicates the firm requires external capital to fund operations and investment, which is common for high-growth firms per the Encyclopedia of Financial Models.
- **ec_068** [implicit] D_C=0.4 — If EBIT is negative and tax_rate > 0, the formula computes EBIT×(1−T) which increases the loss (makes it less negative), implicitly assuming the tax loss generates a tax benefit.
- **ec_076** [implicit] D_C=0.4 — If total_assets is zero, division by zero occurs in X1, X2, X3, and X5.
- **ec_077** [implicit] D_C=0.4 — If total_liabilities is zero, division by zero occurs in X4.
- **ec_078** [implicit] D_C=0.4 — Negative working capital, negative retained earnings, and negative EBIT all reduce the Z-score toward the distress zone.
- **ec_079** [implicit] D_C=0.4 — Very high market_cap relative to total_liabilities can produce very high X4, potentially pushing Z above 2.99 even if other factors are weak.
- **ec_080** [implicit] D_C=0.4 — The X3 term (EBIT/Total Assets) has the largest coefficient (3.3), so operating losses have the most significant negative impact on the Z-score.
- **ec_087** [implicit] D_C=0.4 — If capital_employed approaches zero from the positive side, ROCE approaches positive or negative infinity depending on the sign of EBIT.
- **ec_088** [implicit] D_C=0.4 — If EBIT is zero, ROCE is exactly zero regardless of capital employed.
- **ec_089** [implicit] D_C=0.4 — If EBIT is negative (operating loss), ROCE is negative, indicating the firm is destroying value on its capital base.
- **ec_090** [implicit] D_C=0.4 — If capital_employed is negative (current liabilities exceed total assets), the ratio is mathematically defined but economically misleading.
- **ec_099** [implicit] D_C=0.4 — FCFF can be negative when large capex or working capital investments exceed NOPAT + D&A, typical for high-growth firms (as in the XYZ example where FCF was -$18M in 20X9).
- **ec_100** [implicit] D_C=0.4 — If tax_rate is 0, NOPAT equals EBIT (no tax shield on debt either).
- **ec_101** [implicit] D_C=0.4 — If capex equals depreciation_amortization and delta_nwc is 0, FCFF equals NOPAT (maintenance capex only, no growth).
- **ec_102** [implicit] D_C=0.4 — If EBIT is negative and tax_rate > 0, the formula assumes the tax benefit of losses is realized (EBIT×(1−T) is less negative than EBIT).
- **ec_112** [implicit] D_C=0.4 — If pct_delta_ebit = 0, division by zero occurs.
- **ec_113** [implicit] D_C=0.4 — If pct_delta_eps = 0 while pct_delta_ebit ≠ 0, DFL = 0, which is unusual and may indicate offsetting effects.
- **ec_114** [implicit] D_C=0.4 — If both are negative, DFL is positive (leverage amplifies declines symmetrically).
- **ec_115** [implicit] D_C=0.4 — If signs differ, DFL is negative, which can occur near the financial break-even point where EBIT barely covers interest.
- **ec_122** [implicit] D_C=0.4 — If ebitda_val is zero, a ZeroDivisionError will be raised.
- **ec_123** [implicit] D_C=0.4 — If equity is zero, the result is 0.0x, indicating a fully debt-financed transaction (practically impossible).
- **ec_124** [implicit] D_C=0.4 — If equity equals the full enterprise value (no debt), the equity check multiple equals the entry EV/EBITDA multiple.
- **ec_125** [implicit] D_C=0.4 — Very small ebitda_val produces a very large equity check multiple, which may indicate an overvalued or unprofitable target.
- **ec_132** [implicit] D_C=0.4 — If entry_ebitda is zero, enterprise value is zero regardless of the multiple.
- **ec_133** [implicit] D_C=0.4 — If entry_multiple is zero, enterprise value is zero.
- **ec_134** [implicit] D_C=0.4 — If entry_ebitda is negative and entry_multiple is positive, the result is a negative enterprise value, which is economically problematic for an acquisition.
- **ec_135** [implicit] D_C=0.4 — Very high entry multiples indicate an expensive acquisition, reducing potential equity returns.
- **ec_142** [implicit] D_C=0.4 — If EBITDA equals capex, the ratio is 0 (no cash available for interest).
- **ec_143** [implicit] D_C=0.4 — If EBITDA < capex, the ratio is negative, indicating the company must fund both capex shortfall and interest from external sources.
- **ec_144** [implicit] D_C=0.4 — If cash_interest approaches 0, the ratio approaches positive or negative infinity.
- **ec_145** [implicit] D_C=0.4 — Division by zero occurs if cash_interest is exactly 0.
- **ec_153** [implicit] D_C=0.4 — If denominator (interest + scheduled_amortization + lease_payments) equals zero, division by zero occurs.
- **ec_154** [implicit] D_C=0.4 — If EBITDA - capex - cash_taxes is negative, the ratio will be negative, indicating the company cannot cover its fixed charges from operating cash flow.
- **ec_155** [implicit] D_C=0.4 — If EBITDA - capex - cash_taxes equals zero, the ratio is zero, indicating no coverage.
- **ec_156** [implicit] D_C=0.4 — A ratio of exactly 1.0 means the company can just barely cover its fixed charges with no margin of safety.
- **ec_164** [implicit] D_C=0.4 — If exit_ebitda is zero, exit enterprise value is zero regardless of the multiple.
- **ec_165** [implicit] D_C=0.4 — If exit_multiple is zero, exit enterprise value is zero.
- **ec_166** [implicit] D_C=0.4 — If exit_ebitda is negative and exit_multiple is positive, the result is a negative enterprise value, which is economically problematic.
- **ec_167** [implicit] D_C=0.4 — Very high exit multiples combined with high EBITDA can produce unrealistically large enterprise values.
- **ec_175** [implicit] D_C=0.4 — If revenue is zero, division by zero occurs (returns inf or raises error).
- **ec_176** [implicit] D_C=0.4 — If EBITDA is negative, the margin is negative, indicating the firm cannot cover operating costs before non-cash charges.
- **ec_177** [implicit] D_C=0.4 — If EBITDA equals revenue, margin is 1.0 (100%), implying zero COGS and operating expenses before D&A.
- **ec_178** [implicit] D_C=0.4 — If EBITDA exceeds revenue, margin exceeds 1.0, which is unusual but possible with significant other operating income.
- **ec_186** [implicit] D_C=0.4 — If ebitda_val is zero, division by zero occurs and the function will raise an error or return infinity.
- **ec_187** [implicit] D_C=0.4 — If ebitda_val is negative (loss-making firm), the resulting negative multiple is not economically meaningful for standard relative valuation.
- **ec_188** [implicit] D_C=0.4 — If enterprise_value_val is negative (net cash exceeds market cap), the multiple is negative even with positive EBITDA, suggesting the market values operating assets below zero.
- **ec_196** [implicit] D_C=0.4 — If either DOL or DFL is 1.0, the combined leverage equals the other factor, meaning one type of leverage has no amplifying effect.
- **ec_197** [implicit] D_C=0.4 — If both DOL and DFL are 1.0, DCL = 1.0, meaning EPS changes proportionally with sales (no leverage effect).
- **ec_198** [implicit] D_C=0.4 — If DOL or DFL is negative (firm operating below breakeven or EBIT below interest), DCL can be negative, indicating an inverse relationship between sales changes and EPS changes.
- **ec_199** [implicit] D_C=0.4 — If either factor is zero, DCL is zero.
- **ec_205** [implicit] D_C=0.4 — If net_debt_exit equals zero, equity value at exit equals the full enterprise value.
- **ec_206** [implicit] D_C=0.4 — If net_debt_exit is negative (net cash position), equity value exceeds enterprise value.
- **ec_207** [implicit] D_C=0.4 — If net_debt_exit exceeds ev_exit, equity value is negative, indicating the firm is insolvent and equity is wiped out.
- **ec_208** [implicit] D_C=0.4 — If ev_exit is zero, equity value equals the negative of net_debt_exit.
- **ec_215** [implicit] D_C=0.4 — If cumulative_cash_to_sponsor = 0, the return is 0.0x (total loss).
- **ec_216** [implicit] D_C=0.4 — If cumulative_cash_to_sponsor = sponsor_equity_invested, the return is 1.0x (breakeven).
- **ec_217** [implicit] D_C=0.4 — If sponsor_equity_invested approaches zero, the return approaches infinity (infinite leverage scenario).
- **ec_218** [implicit] D_C=0.4 — If sponsor_equity_invested is exactly zero, division by zero error occurs.
- **ec_226** [implicit] D_C=0.4 — If interest = 0 and taxes = 0, EBIT equals net income (e.g., a tax-exempt entity with no debt).
- **ec_227** [implicit] D_C=0.4 — If net_income is negative (net loss) but interest and taxes are positive, EBIT may still be positive if operating earnings were sufficient before financing and tax costs.
- **ec_228** [implicit] D_C=0.4 — If taxes are negative (tax benefit), EBIT will be lower than net_income + interest, reflecting the tax benefit reducing the add-back.

## Reproduction

```bash
python scripts/run_case_factory.py \
    --seed-eq eq:ebit \
    --max-depth 6 --min-steps 10 \
    --noise-level 0.8 \
    --output data/rlvr/factory/case_ebit.json
```