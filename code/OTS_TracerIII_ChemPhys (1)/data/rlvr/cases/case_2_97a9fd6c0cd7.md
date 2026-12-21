# Case 2: 97a9fd6c0cd7

**Domain:** Accounting & financial statement analysis, Banking, consumer lending & project finance, Corporate finance & capital budgeting, Corporate finance, valuation & capital budgeting, Equity valuation & asset pricing

**Chain (21 steps):** Net Income → Dividend Payout Ratio → Eps → Free Cash Flow To Equity Fcfe → Return On Equity Roe → Net Margin → Return On Assets Roa → Fcfe → Debt To Income Residual → Retention Ratio → Dividend Coverage → P Over E Ratio → Forward P Over E → Financial Leverage → Abnormal Earnings Growth → Price To Earnings Ratio → Residual Income → Sustainable Growth Rate → Combined Leverage → Earnings Yield → Peg Ratio

| Metric | Value |
|--------|-------|
| Equation steps | 21 |
| Rubric items | 241 |
| Hidden constraints | 74 |
| Exhibits | 3 |
| Difficulty | 0.165 |
| Regime | bear |
| Jurisdiction | Global |
| Entity | fund |
| Currency | GBP |

## Equation Chain — 21 Steps

### Step 1: Net Income

`eq:net-income`

> Computes net income as revenue minus total expenses minus taxes, representing the bottom-line profit attributable to the firm's shareholders after all operating costs, non-operating costs, and income taxes, consistent with the income statement structure in the Encyclopedia of Financial Models where NI = Revenue - Expenses - Taxes. Net Income = Revenue - Expenses - Taxes. This is a simplified income statement identity where 'expenses' aggregates all non-tax costs.

**Formula:** Net income

**Use case:** Applied in Accounting & financial statement analysis. Feeds into: net_margin, eps, return_on_assets_roa.

**Context:** Computes net income as revenue minus total expenses minus taxes, representing the bottom-line profit attributable to the firm's shareholders after all operating costs, non-operating costs, and income taxes, consistent with the income statement structure in the Encyclopedia of Financial Models where NI = Revenue - Expenses - Taxes.

#### Inputs

**`revenue`** = `8516611.0` — *var:total-revenue-2*

Definition: Total net sales or revenue for the period, representing the gross inflows from the firm's primary business activities. In the Altman Z-score, X5 = Revenue / Total Assets is the total asset turnover ratio, measuring the sales-generating ability of the firm's assets. Per the Encyclopedia of Financial Models (p. 558), total asset turnover indicates how many times during the year the value of total assets is generated in revenues.

How used: Total revenue recognized during the period, representing the top line of the income statement. This is the gross inflow from the sale of goods or services in the ordinary course of business. In this function, revenue is the starting point from which all expenses and taxes are deducted to arrive at net income.

Type: currency | Unit: None | Source: derived_from_model
Valid range: [0, 1000000000000]
Edge range: [0, 0]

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
- RAG: "о The dollar has been revalued against all world currencies.revenue /'rvanjju/ noun 1." — Dictionary of Banking and Finance (Bloomsbury, 2015), p.614

**`expenses`** = `370068.0` — *var:total-expenses*

Definition: Total expenses for the period, encompassing all operating and non-operating costs excluding income taxes. This includes cost of goods sold, selling/general/administrative expenses, depreciation, amortization, interest expense, and any other non-tax expenses. In this function's formula (NI = Revenue - Expenses - Taxes), expenses represent everything deducted from revenue except the tax line item.

How used: Total expenses for the period, encompassing all operating and non-operating costs excluding income taxes. This includes cost of goods sold, selling/general/administrative expenses, depreciation, amortization, interest expense, and any other non-tax expenses. In this function's formula (NI = Revenue - Expenses - Taxes), expenses represent everything deducted from revenue except the tax line item.

Type: currency | Unit: None | Source: derived_from_model
Valid range: [0, None]
Edge range: [0, None]

- IS NOT `Not COGS alone (which is only the direct cost of goods sold)`: Not COGS alone (which is only the direct cost of goods sold)
- IS NOT `Not Operating Expenses alone (which excludes interest and non-operating items)`: Not Operating Expenses alone (which excludes interest and non-operating items)
- IS NOT `Not Tax Expense (which is a separate parameter in this function)`: Not Tax Expense (which is a separate parameter in this function)
- IS NOT `Not Capital Expenditures (which are balance sheet items, not income statement expenses)`: Not Capital Expenditures (which are balance sheet items, not income statement expenses)
- IS NOT `Not COGS alone (which is only the direct production cost component)`: Not COGS alone (which is only the direct production cost component)
- IS NOT `Not operating expenses alone (which excludes interest and non-operating items)`: Not operating expenses alone (which excludes interest and non-operating items)
- IS NOT `Not taxes (which are separated as a distinct parameter in this function)`: Not taxes (which are separated as a distinct parameter in this function)
- IS NOT `Not capital expenditures (which are balance sheet investments, not income statement expenses)`: Not capital expenditures (which are balance sheet investments, not income statement expenses)
- RAG: "at great expense having spent a lot of money he furnished the office regardless of expense without thinking how much it costexpense account /Ik'spens e,kaunt/ noun an allowance of money which a business pays for an employee to spend on travelling and entertaining clients in connection with that busi" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.269

**`taxes`** = `235884.0` — *var:income-tax-expense-2*

Definition: The borrower's income tax obligation for the period, representing federal, state, and local income taxes deducted from income. This is the tax amount subtracted from net income in the residual income calculation. If net_income is already after-tax, this should be set to 0 to avoid double-counting.

How used: Total income tax expense for the period as reported on the income statement. This is the provision for income taxes (both current and deferred) that reduces earnings before tax to net income. In the Fictitious Corporation example, taxes of $400,000 are deducted from earnings before taxes of $1,600,000 to arrive at net income of $1,200,000.

Type: currency | Unit: None | Source: derived_from_convention
Valid range: [0, 1000000000]
Edge range: [0, 1000000000]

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
- RAG: "possibletax bill/'tæks bIl/ noun an amount of tax (to be) paidtax bracket /'ækks ,bææktt/ noun the section of people paying a particular level of income taxtax break/ttæks breIk/ noun an allowance whi" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.704

#### Output

**Result:** `7910659.0`
  Net income

#### Implicit Constraints (3)

1. **[NEVER_STATED | hard]** Net Income = Revenue - Expenses - Taxes. This is a simplified income statement identity where 'expenses' aggregates all non-tax costs.
1. **[NEVER_STATED | hard]** The 'expenses' parameter must not include income taxes, as taxes are provided separately. Double-counting taxes would understate net income.
1. **[NEVER_STATED | hard]** This function's output feeds into multiple downstream functions including net_margin, EPS, ROA, ROE, dividend_payout_ratio, residual_income, and FCFE calculations.

#### Edge Cases (4)

- **If revenue equals expenses plus taxes, net income is zero (breakeven).**
  Visibility: implicit | D_C: 0.4
- **If expenses plus taxes exceed revenue, net income is negative (net loss).**
  Visibility: implicit | D_C: 0.4
- **If taxes are negative (tax benefit), net income is higher than pre-tax income.**
  Visibility: implicit | D_C: 0.4
- **If all inputs are zero, net income is zero.**
  Visibility: implicit | D_C: 0.4

#### Overlays (1)

- The 'expenses' parameter must not include income taxes, as taxes are provided separately. Double-counting taxes would understate net income.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: The 'expenses' parameter must not include income taxes, as taxes are provided separately. Double-counting taxes would understate net income.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:net_income:01`

Identify required inputs: revenue, expenses, taxes.
Action: gather_inputs
Refs: `var:total-revenue-2`, `var:total-expenses`, `var:income-tax-expense-2`

**[applicability_check]** `rs:net_income:02`

Verify the following constraints before computing:
- Net Income = Revenue - Expenses - Taxes. This is a simplified income statement identity where 'expenses' aggregates all non-tax costs.
- The 'expenses' parameter must not include income taxes, as taxes are provided separately. Double-counting taxes would understate net income.
- This function's output feeds into multiple downstream functions including net_margin, EPS, ROA, ROE, dividend_payout_ratio, residual_income, and FCFE calculations.
Action: check_constraints

**[computation]** `rs:net_income:03`

Apply the formula: Net income.
Action: compute
Refs: `var:ni`

**[validation]** `rs:net_income:04`

Validate the result against the following edge cases:
- If revenue equals expenses plus taxes, net income is zero (breakeven).
- If expenses plus taxes exceed revenue, net income is negative (net loss).
- If taxes are negative (tax benefit), net income is higher than pre-tax income.
- If all inputs are zero, net income is zero.
Action: validate

**[decision]** `rs:net_income:05`

Return the computed result: Net income.
Action: return
Refs: `var:ni`

#### Test Vectors (3)

- `revenue=9317753.0, expenses=77750.0, taxes=3458801.0` → **5781202.0** base case with typical values
- `revenue=5767412.0, expenses=253926.0, taxes=845061.0` → **4668425.0** variation with different seed
- `revenue=5470432.0, expenses=256128.0, taxes=3519526.0` → **1694778.0** variation 2

#### Textbook References (3)

> "Iny// plural noun the total earnings of a business after tax and other deductionsnet income 'InkAm/ noun a person's or organisation's income which is left after taking away tax and other deductionsnet interest margin /net 'Intrest ma:d3In/ noun the difference between what a bank receives in interest"
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.472

> "Also called net working capitalnet dividend per Share/pnet ,IvIdend pe 'fee/ noun the dividend per share after deduction of personal income taxnet carnings/nne '3:nIny// plural noun the total earnings of a business after tax and other deductionsnet income 'In"
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.472

> "National Insurance contributionsnet sales /net 'seIlz/ plural noun the total amount of sales less damaged or returned items and discounts to retailersnet weight/nnet 'weIt/ noun the weight of goods after deducting the packing material and containernet working capital /,net ,w3:kin 'kæpIt(e))/ noun s"
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.473

---

### Step 2: Dividend Payout Ratio

`eq:dividend-payout-ratio`

> Computes the dividend payout ratio as total dividends divided by net income, indicating the proportion of earnings distributed to shareholders as dividends rather than retained for reinvestment, as defined in standard financial statement analysis (Encyclopedia of Financial Models, Fictitious Corporation example where common dividends are $500,000 on earnings available to common shareholders of $1,100,000). Payout Ratio = Dividends / Net Income. The retention ratio (or plowback ratio) = 1 - Payout Ratio, representing the fraction of earnings retained.

**Formula:** Payout = Dividends / Net Income

**Use case:** Applied in Accounting & financial statement analysis. Feeds into: retention_ratio, sustainable_growth_rate.

**Context:** Computes the dividend payout ratio as total dividends divided by net income, indicating the proportion of earnings distributed to shareholders as dividends rather than retained for reinvestment, as defined in standard financial statement analysis (Encyclopedia of Financial Models, Fictitious Corporation example where common dividends are $500,000 on earnings available to common shareholders of $1,100,000).

#### Inputs

**`dividends`** = `927961.44` — *var:d1-d2-dt*

Definition: An ordered array (list) of expected future dividends [D_1, D_2, ..., D_T], where D_t is the expected dividend payment at the end of period t. The implementation iterates over this array starting at t=1, discounting each dividend by (1 + r)^t. This is a finite-horizon DDM; if the investor expects to sell the stock, the terminal selling price should be included as the last element. Per Williams (1938) and the Encyclopedia of Financial Models, the DDM values a stock as the present value of all expected future dividends.

How used: Total cash dividends paid to shareholders during the period. This includes common stock dividends and may or may not include preferred dividends depending on whether net_income has already been adjusted for preferred dividends. In the Fictitious Corporation example, common dividends were $500,000 and preferred dividends were $100,000, reported separately on the income statement.

Type: array | Unit: None | Source: derived_from_model
Valid range: [0, 1000000]
Edge range: [0, 1000000]

- IS NOT `Not a single dividend amount (it is an array of multiple periods)`: Not a single dividend amount (it is an array of multiple periods)
- IS NOT `Not free cash flow to the firm (FCFF) — dividends are cash paid to equity holders only`: Not free cash flow to the firm (FCFF) — dividends are cash paid to equity holders only
- IS NOT `Not dividend per share unless all values are on a per-share basis`: Not dividend per share unless all values are on a per-share basis
- IS NOT `Not a perpetuity — this is a finite sequence with no terminal value`: Not a perpetuity — this is a finite sequence with no terminal value
- IS NOT `not a single dividend amount (it is an array of multiple periods' dividends)`: not a single dividend amount (it is an array of multiple periods' dividends)
- IS NOT `not free cash flows to the firm (FCFF) or free cash flows to equity (FCFE)`: not free cash flows to the firm (FCFF) or free cash flows to equity (FCFE)
- IS NOT `not earnings per share (dividends are the portion of earnings actually distributed)`: not earnings per share (dividends are the portion of earnings actually distributed)
- IS NOT `not the dividend growth rate (these are the actual projected dollar amounts)`: not the dividend growth rate (these are the actual projected dollar amounts)
- IS NOT `Not Dividend Per Share (which is dividends divided by shares outstanding)`: Not Dividend Per Share (which is dividends divided by shares outstanding)
- IS NOT `Not Dividend Yield (which is DPS divided by share price)`: Not Dividend Yield (which is DPS divided by share price)
- IS NOT `Not Stock Dividends or Stock Splits (which are non-cash distributions)`: Not Stock Dividends or Stock Splits (which are non-cash distributions)
- IS NOT `Not Share Buybacks/Repurchases (which are a different form of shareholder return)`: Not Share Buybacks/Repurchases (which are a different form of shareholder return)
- IS NOT `Not dividend yield (which is dividends per share divided by share price)`: Not dividend yield (which is dividends per share divided by share price)
- IS NOT `Not retained earnings (which is net income minus dividends)`: Not retained earnings (which is net income minus dividends)
- IS NOT `Not stock dividends or stock splits (which are non-cash distributions)`: Not stock dividends or stock splits (which are non-cash distributions)
- IS NOT `Not share buybacks or repurchases (which are a different form of capital return)`: Not share buybacks or repurchases (which are a different form of capital return)
- IS NOT `Not a single constant dividend (this is an array of potentially varying dividends)`: Not a single constant dividend (this is an array of potentially varying dividends)
- IS NOT `Not free cash flow to the firm (FCFF) — these are equity dividends`: Not free cash flow to the firm (FCFF) — these are equity dividends
- IS NOT `Not cumulative dividends — each element is a single-period dividend`: Not cumulative dividends — each element is a single-period dividend
- IS NOT `Not the terminal value dividend (which is embedded in terminal_value)`: Not the terminal value dividend (which is embedded in terminal_value)
- IS NOT `not a single constant dividend (that would be the zero-growth DDM)`: not a single constant dividend (that would be the zero-growth DDM)
- IS NOT `not free cash flows to the firm (FCFF)`: not free cash flows to the firm (FCFF)
- IS NOT `not earnings per share`: not earnings per share
- IS NOT `not the terminal value dividend stream`: not the terminal value dividend stream
- RAG: "Large companies usually pay dividends twice year, once after the half-year results have been declared (called the 'interim dividend') and gain when the final results are published.COMMENT:dividend check /ddvidend tfek/ noun US same as dividend warrantdividend cover /dxvidend kAve/ noun the ratio of " — Dictionary of Banking and Finance (Bloomsbury, 2015), p.221

**`net_income`** = `7910659.0` — *var:ni*

Definition: The borrower's net income for the period, typically gross income minus payroll deductions or, depending on the underwriting convention, take-home pay. This is the starting income figure from which taxes, housing costs, and other debt payments are subtracted to arrive at residual income. It is distinct from net operating income (a property-level metric) and from corporate net income.

How used: Net income for the period, representing the bottom-line profit after all expenses and taxes. This is the output of the net_income function in this system (Revenue - Expenses - Taxes). When computing the payout ratio for common shareholders, net income should ideally be 'earnings available to common shareholders' (net income minus preferred dividends), though the function uses net income directly.

Type: currency | Unit: None | Source: market_observable
Valid range: [0, 1000000000]
Edge range: [0, 1000000000]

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
- RAG: "Iny// plural noun the total earnings of a business after tax and other deductionsnet income 'InkAm/ noun a person's or organisation's income which is left after taking away tax and other deductionsnet interest margin /net 'Intrest ma:d3In/ noun the difference between what a bank receives in interest" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.472

#### Output

**Result:** `0.11730520048961786`
  Payout = Dividends / Net Income

#### Implicit Constraints (4)

2. **[NEVER_STATED | hard]** Payout Ratio = Dividends / Net Income. The retention ratio (or plowback ratio) = 1 - Payout Ratio, representing the fraction of earnings retained.
2. **[NEVER_STATED | soft]** A payout ratio greater than 1.0 (100%) indicates the firm is paying dividends in excess of current-period earnings, drawing on accumulated retained earnings or reserves. This is unsustainable long-term.
2. **[NEVER_STATED | hard]** Dividends and net income must correspond to the same fiscal period for the ratio to be meaningful.
2. **[NEVER_STATED | hard]** This function feeds into the retention_ratio and sustainable_growth_rate functions, where sustainable growth = ROE × (1 - payout ratio).

#### Edge Cases (5)

- **If net_income is zero, division by zero occurs.**
  Visibility: implicit | D_C: 0.4
- **If dividends are zero, payout ratio is zero (full retention).**
  Visibility: implicit | D_C: 0.4
- **If dividends equal net_income, payout ratio is 1.0 (no retention).**
  Visibility: implicit | D_C: 0.4
- **If dividends exceed net_income, payout ratio exceeds 1.0, indicating unsustainable dividend policy.**
  Visibility: implicit | D_C: 0.4
- **If net_income is negative and dividends are positive, the ratio is negative, which is economically anomalous but mathematically defined.**
  Visibility: implicit | D_C: 0.4

#### Overlays (1)

- A payout ratio greater than 1.0 (100%) indicates the firm is paying dividends in excess of current-period earnings, drawing on accumulated retained earnings or reserves. This is unsustainable long-term.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: A payout ratio greater than 1.0 (100%) indicates the firm is paying dividends in excess of current-period earnings, drawing on accumulated retained earnings or reserves. This is unsustainable long-ter?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:dividend_payout_ratio:01`

Identify required inputs: dividends, net_income.
Action: gather_inputs
Refs: `var:d1-d2-dt`, `var:ni`

**[applicability_check]** `rs:dividend_payout_ratio:02`

Verify the following constraints before computing:
- Payout Ratio = Dividends / Net Income. The retention ratio (or plowback ratio) = 1 - Payout Ratio, representing the fraction of earnings retained.
- A payout ratio greater than 1.0 (100%) indicates the firm is paying dividends in excess of current-period earnings, drawing on accumulated retained earnings or reserves. This is unsustainable long-term.
- Dividends and net income must correspond to the same fiscal period for the ratio to be meaningful.
- This function feeds into the retention_ratio and sustainable_growth_rate functions, where sustainable growth = ROE × (1 - payout ratio).
Action: check_constraints

**[computation]** `rs:dividend_payout_ratio:03`

Apply the formula: Payout = Dividends / Net Income.
Action: compute
Refs: `var:dividend-payout-ratio`

**[validation]** `rs:dividend_payout_ratio:04`

Validate the result against the following edge cases:
- If net_income is zero, division by zero occurs.
- If dividends are zero, payout ratio is zero (full retention).
- If dividends equal net_income, payout ratio is 1.0 (no retention).
- If dividends exceed net_income, payout ratio exceeds 1.0, indicating unsustainable dividend policy.
- If net_income is negative and dividends are positive, the ratio is negative, which is economically anomalous but mathematically defined.
Action: validate

**[decision]** `rs:dividend_payout_ratio:05`

Return the computed result: Payout = Dividends / Net Income.
Action: return
Refs: `var:dividend-payout-ratio`

#### Test Vectors (3)

- `dividends=790284.1, net_income=1935665.0` → **0.40827524** base case with typical values
- `dividends=354002.89, net_income=49291.0` → **7.1818971** variation with different seed
- `dividends=453304.93, net_income=2878202.0` → **0.15749587** variation 2

#### Textbook References (3)

> "Dividends are discretionary cash outlays, and factor- ing them into the combined ratio presents fuller description of total cash requirements.Exhibit 29 displays the calculation of these ratios for a group of property and casualty insurers based on their 2016 financial reports. 100 is considered efficient.Dividends to policyholders (shareholders) ratio Dividends to policyholders (shareholders)/Net premiums earned."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.266

> "or savings so as to spread the risk of lossdivest /dar' vest/ verb to divest oneself of something to get rid of something о The company had divested itself of its US interests.divestiture vdattesttif noun the sale of an assetlividend//drvidend noun a percentage of profits paid to shareholders to rai"
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.221

> "Ag/ noun a drug which is made by a particular company and marketed under a brand namepro rata /prre 'ra:te/ adjective, adverb at a rate which varies according to the size or importance of something о When part of the shipment was destroyed we received a pro rata payment."
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.562

---

### Step 3: Eps

`eq:eps`

> Computes basic earnings per share (Basic EPS), a per-share earnings metric that allocates net income available to common shareholders across the weighted average number of common shares outstanding during the period, as described in the Encyclopedia of Financial Models as a measure used to evaluate operating performance on a per-share basis. Weighted average shares must be non-zero to avoid division by zero.

**Formula:** EPS = Net Income / Weighted Avg Shares

**Use case:** Applied in Accounting & financial statement analysis. Feeds into: abnormal_earnings_growth, p_over_e_ratio, price_to_earnings_ratio.

**Context:** Computes basic earnings per share (Basic EPS), a per-share earnings metric that allocates net income available to common shareholders across the weighted average number of common shares outstanding during the period, as described in the Encyclopedia of Financial Models as a measure used to evaluate operating performance on a per-share basis.

#### Inputs

**`net_income`** = `7910659.0` — *var:ni*

Definition: The borrower's net income for the period, typically gross income minus payroll deductions or, depending on the underwriting convention, take-home pay. This is the starting income figure from which taxes, housing costs, and other debt payments are subtracted to arrive at residual income. It is distinct from net operating income (a property-level metric) and from corporate net income.

How used: Net income available to common shareholders for the reporting period. Per the Encyclopedia of Financial Models (Fictitious Corporation example), this is net income after deducting preferred dividends: Earnings available to common shareholders = Net income − Preferred dividends. For Fictitious Corporation: $1,200,000 − $100,000 = $1,100,000. This is the numerator in the basic EPS calculation.

Type: currency | Unit: None | Source: market_observable
Valid range: [0, 1000000000]
Edge range: [0, 1000000000]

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
- RAG: "Iny// plural noun the total earnings of a business after tax and other deductionsnet income 'InkAm/ noun a person's or organisation's income which is left after taking away tax and other deductionsnet interest margin /net 'Intrest ma:d3In/ noun the difference between what a bank receives in interest" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.472

**`weighted_avg_shares`** = `9.0` — *var:weighted-average-shares-outstanding*

Definition: Weighted average number of common shares outstanding during the reporting period, computed by weighting the number of shares outstanding by the fraction of the period they were outstanding. This accounts for share issuances, repurchases, and stock splits that occur during the period. For Fictitious Corporation, 1,500,000 shares were issued in the current year (up from 1,200,000 in the prior year), and the weighted average would reflect the timing of the new issuance.

How used: Weighted average number of common shares outstanding during the reporting period, computed by weighting the number of shares outstanding by the fraction of the period they were outstanding. This accounts for share issuances, repurchases, and stock splits that occur during the period. For Fictitious Corporation, 1,500,000 shares were issued in the current year (up from 1,200,000 in the prior year), and the weighted average would reflect the timing of the new issuance.

Type: count | Unit: None | Source: derived_from_convention
Valid range: [1, None]
Edge range: [1, 1000000000000]

- IS NOT `Not diluted weighted average shares (which includes potentially dilutive securities)`: Not diluted weighted average shares (which includes potentially dilutive securities)
- IS NOT `Not shares outstanding at period end (a point-in-time snapshot)`: Not shares outstanding at period end (a point-in-time snapshot)
- IS NOT `Not shares authorized or shares issued (which may include treasury shares)`: Not shares authorized or shares issued (which may include treasury shares)
- IS NOT `Not fully diluted shares`: Not fully diluted shares
- IS NOT `not diluted weighted average shares (which includes potentially dilutive securities)`: not diluted weighted average shares (which includes potentially dilutive securities)
- IS NOT `not shares outstanding at period end (a point-in-time snapshot, not time-weighted)`: not shares outstanding at period end (a point-in-time snapshot, not time-weighted)
- IS NOT `not shares authorized (maximum shares the company can issue)`: not shares authorized (maximum shares the company can issue)
- IS NOT `not shares issued (total shares ever issued including treasury shares)`: not shares issued (total shares ever issued including treasury shares)
- RAG: "the fruit to give short weight to give less than you should verb to give an extra value to a factorweighted /oraage/wwette 'æv(0))Id3/ noun an average which is calculated taking several factors into a" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.758

#### Output

**Result:** `878962.1111111111`
  EPS = Net Income / Weighted Avg Shares

#### Implicit Constraints (4)

3. **[NEVER_STATED | hard]** Weighted average shares must be non-zero to avoid division by zero.
3. **[NEVER_STATED | hard]** Net income in the EPS formula should be net income available to common shareholders (i.e., after deducting preferred dividends), per the Encyclopedia of Financial Models. If preferred dividends are not deducted, EPS will be overstated for companies with preferred stock.
3. **[NEVER_STATED | soft]** Basic EPS ≥ Diluted EPS when net income is positive, because diluted shares ≥ basic shares.
3. **[NEVER_STATED | hard]** Net income and weighted average shares must correspond to the same fiscal period (quarter or year).

#### Edge Cases (4)

- **If weighted_avg_shares is zero, division by zero occurs.**
  Visibility: implicit | D_C: 0.4
- **If net_income is negative, EPS is negative (loss per share).**
  Visibility: implicit | D_C: 0.4
- **If net_income is zero, EPS is zero regardless of share count.**
  Visibility: implicit | D_C: 0.4
- **If weighted_avg_shares is very small (e.g., 1), EPS equals net_income, which may be misleadingly large.**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- Net income in the EPS formula should be net income available to common shareholders (i.e., after deducting preferred dividends), per the Encyclopedia of Financial Models. If preferred dividends are not deducted, EPS will be overstated for companies with preferred stock.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: Net income in the EPS formula should be net income available to common shareholders (i.e., after deducting preferred dividends), per the Encyclopedia of Financial Models. If preferred dividends are no?*
- Basic EPS ≥ Diluted EPS when net income is positive, because diluted shares ≥ basic shares.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: Basic EPS ≥ Diluted EPS when net income is positive, because diluted shares ≥ basic shares.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:eps:01`

Identify required inputs: net_income, weighted_avg_shares.
Action: gather_inputs
Refs: `var:ni`, `var:weighted-average-shares-outstanding`

**[applicability_check]** `rs:eps:02`

Verify the following constraints before computing:
- Weighted average shares must be non-zero to avoid division by zero.
- Net income in the EPS formula should be net income available to common shareholders (i.e., after deducting preferred dividends), per the Encyclopedia of Financial Models. If preferred dividends are not deducted, EPS will be overstated for companies with preferred stock.
- Basic EPS ≥ Diluted EPS when net income is positive, because diluted shares ≥ basic shares.
- Net income and weighted average shares must correspond to the same fiscal period (quarter or year).
Action: check_constraints

**[computation]** `rs:eps:03`

Apply the formula: EPS = Net Income / Weighted Avg Shares.
Action: compute
Refs: `var:earnings-per-share-2`

**[validation]** `rs:eps:04`

Validate the result against the following edge cases:
- If weighted_avg_shares is zero, division by zero occurs.
- If net_income is negative, EPS is negative (loss per share).
- If net_income is zero, EPS is zero regardless of share count.
- If weighted_avg_shares is very small (e.g., 1), EPS equals net_income, which may be misleadingly large.
Action: validate

**[decision]** `rs:eps:05`

Return the computed result: EPS = Net Income / Weighted Avg Shares.
Action: return
Refs: `var:earnings-per-share-2`

#### Test Vectors (3)

- `net_income=7797442.0, weighted_avg_shares=19.0` → **410391.68421053** base case with typical values
- `net_income=5752233.0, weighted_avg_shares=8.0` → **719029.125** variation with different seed
- `net_income=779946.0, weighted_avg_shares=41.0` → **19023.07317073** variation 2

#### Textbook References (2)

> ", EPoS abbreviation electronic point of sale EPS abbreviation earnings per share e-purse /i: p3is/ noun same as digital walletequal /iikwel// adjective exactly the same Male and female employees have equal pay. verb to be the same as о Production this month has equalled our best month ever."
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.252

> "10 for each hour worked the earnings per share the dividend received for each share the average sales per representative the average sales achieved by one representative'...a 100,000 square-foot warehouse generates $600 in sales per square foot of space' [Duns Business Month]PER abbreviation price/earnings ratioper annum /'per 'ænem/ adverb in a year о What is their turnover per annum?"
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.525

---

### Step 4: Free Cash Flow To Equity Fcfe

`eq:free-cash-flow-to-equity-fcfe`

> Computes Free Cash Flow to Equity (FCFE), the residual cash flow available to common equity holders after all operating expenses, taxes, capital expenditures, working capital needs, and debt service obligations have been met, following the standard FCFE identity: FCFE = Net Income + D&A - Capex - ΔNWC + Net Borrowing. FCFE can be negative, indicating the firm needs to raise equity capital or reduce dividends/buybacks to fund its operations and investments.

**Formula:** Free cash flow to equity

**Use case:** Applied in Corporate finance, valuation & capital budgeting.

**Context:** Computes Free Cash Flow to Equity (FCFE), the residual cash flow available to common equity holders after all operating expenses, taxes, capital expenditures, working capital needs, and debt service obligations have been met, following the standard FCFE identity: FCFE = Net Income + D&A - Capex - ΔNWC + Net Borrowing.

#### Inputs

**`net_income`** = `7910659.0` — *var:ni*

Definition: The borrower's net income for the period, typically gross income minus payroll deductions or, depending on the underwriting convention, take-home pay. This is the starting income figure from which taxes, housing costs, and other debt payments are subtracted to arrive at residual income. It is distinct from net operating income (a property-level metric) and from corporate net income.

How used: Net income after all expenses including interest, taxes, depreciation, and amortization—the bottom-line profit attributable to common equity holders. This is the starting point of the FCFE calculation, from which non-cash charges are added back and cash investments are subtracted.

Type: currency | Unit: None | Source: market_observable
Valid range: [0, 1000000000]
Edge range: [0, 1000000000]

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
- RAG: "Iny// plural noun the total earnings of a business after tax and other deductionsnet income 'InkAm/ noun a person's or organisation's income which is left after taking away tax and other deductionsnet interest margin /net 'Intrest ma:d3In/ noun the difference between what a bank receives in interest" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.472

**`depreciation_amortization`** = `4758401.0` — *var:depreciation-and-amortization-2*

Definition: Total depreciation and amortization (D&A) expense for the period, representing the combined non-cash charges for the systematic allocation of the cost of tangible assets (depreciation) and intangible assets (amortization) over their useful lives. Per Fabozzi (Encyclopedia of Financial Models, pp. 534, 537-538), depreciation is the allocation of the cost of physical assets over their economic life, and amortization is the analogous treatment for intangible assets such as patents and trademarks.

How used: Depreciation and amortization expense for the period, representing the non-cash allocation of the cost of tangible (depreciation) and intangible (amortization) assets over their useful lives. This is added back to net income in the FCFE formula because it was deducted as an expense in computing net income but does not represent an actual cash outflow.

Type: currency | Unit: None | Source: derived_from_convention
Valid range: [0, 100000000000]
Edge range: [0, 0]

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
- RAG: "5% against the dollar.Various methods of depreciating assets are used, such as the 'straight line method', where the asset is depreciated at a constant percentage of its cost each year and the 'reduci" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.208

**`capex`** = `2829774.0` — *var:capex*

Definition: Capital expenditures for the relevant period, representing cash spent on property, plant, equipment, and other long-lived assets. In credit analysis, this may be maintenance capex only or total capex depending on the covenant definition. Deducted from EBITDA to approximate cash flow available for debt service.

How used: Capital expenditures, representing the cash outflows for acquiring or upgrading long-term physical assets such as property, plant, and equipment. This is subtracted in the FCFE formula because it represents a cash use that is not reflected in net income (which only includes depreciation, not the full capital outlay).

Type: currency | Unit: None | Source: derived_from_model
Valid range: [0, 1000000000000]
Edge range: [0, 1000000000000]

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
- RAG: "needs a large amount of capital investment in plant to make it workcapital investment //kæpit(()) In 'vestment/ noun same as capital expenditurecapitalisation /kkapt({))larzzza{(e)))),, capitalization" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.111

**`delta_nwc`** = `6766687.0` — *var:change-in-net-working-capital*

Definition: The change in net working capital (NWC) over the period, defined as the increase in operating current assets (accounts receivable, inventory) minus the increase in operating current liabilities (accounts payable, accrued expenses). Per the Encyclopedia of Financial Models, this excludes cash, marketable securities, and notes payable/short-term borrowing. A positive value means the firm invested additional cash in working capital.

How used: The change in net working capital (ΔNWC) over the period, computed as the increase in current operating assets minus the increase in current operating liabilities. A positive value represents a cash use (more capital tied up in working capital), while a negative value represents a cash source (release of working capital).

Type: currency | Unit: None | Source: derived_from_model
Valid range: [-1000000000000, 1000000000000]
Edge range: [-1000000000000000, 1000000000000000]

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
- RAG: "buk vælju:/ noun the historical cost of an asset less any accumulated depreciation or other provision for diminution in value, e.g., reduction to net realisable value, or asset value which has been re" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.472

**`net_borrowing`** = `1795220.0` — *var:net-borrowing-2*

Definition: Net new borrowing during the period, calculated as new debt issued minus debt principal repaid. This represents the net cash inflow from debt financing activities that is available to equity holders. A positive value means the firm raised more debt than it repaid, increasing cash available to equity.

How used: Net new debt issuance minus debt repayment during the period. A positive value indicates the firm raised more debt than it repaid (cash inflow to equity holders), while a negative value indicates net debt repayment (cash outflow from equity holders' perspective). This adjusts FCFE for the financing flows that affect cash available to equity holders.

Type: currency | Unit: None | Source: derived_from_model
Valid range: [-1000000000000, 1000000000000]
Edge range: [-1000000000000000, 1000000000000000]

- IS NOT `not total debt outstanding (it is the net change in debt)`: not total debt outstanding (it is the net change in debt)
- IS NOT `not interest expense (which is already deducted in net income)`: not interest expense (which is already deducted in net income)
- IS NOT `not the tax shield from debt`: not the tax shield from debt
- IS NOT `not total debt outstanding (it is the change)`: not total debt outstanding (it is the change)
- IS NOT `not interest expense (which is an income statement item)`: not interest expense (which is an income statement item)
- IS NOT `not the change in net working capital`: not the change in net working capital
- IS NOT `not total debt outstanding (which is a balance sheet stock)`: not total debt outstanding (which is a balance sheet stock)
- IS NOT `not interest expense (which is the cost of debt, not the principal flow)`: not interest expense (which is the cost of debt, not the principal flow)
- IS NOT `not gross debt issuance (which does not net out repayments)`: not gross debt issuance (which does not net out repayments)
- IS NOT `not change in total liabilities (which includes non-debt items)`: not change in total liabilities (which includes non-debt items)
- IS NOT `Not total debt outstanding (which is the stock, not the flow)`: Not total debt outstanding (which is the stock, not the flow)
- IS NOT `Not interest expense (which is the cost of debt, not the principal flow)`: Not interest expense (which is the cost of debt, not the principal flow)
- IS NOT `Not equity issuance (which is a separate financing activity)`: Not equity issuance (which is a separate financing activity)
- IS NOT `Not the change in total liabilities (which includes non-debt items)`: Not the change in total liabilities (which includes non-debt items)
- RAG: "by bank borrowing."...we tend to think of building societies as having the best borrowing rates and indeed many do offer excellent terms' [Financial Times]borrowing costs /'brreuin kDsts/ plural noun " — Dictionary of Banking and Finance (Bloomsbury, 2015), p.90

#### Output

**Result:** `4867819.0`
  Free cash flow to equity

#### Implicit Constraints (3)

4. **[NEVER_STATED | hard]** All inputs must be for the same fiscal period (e.g., annual, quarterly) and in the same currency.
4. **[NEVER_STATED | soft]** FCFE can be negative, indicating the firm needs to raise equity capital or reduce dividends/buybacks to fund its operations and investments.
4. **[NEVER_STATED | soft]** This FCFE formula starts from net income (which already deducts interest expense), so the net_borrowing term adjusts for the principal component of debt flows. An alternative FCFE derivation starts from FCFF and subtracts interest(1-t) + debt repayment.

#### Edge Cases (4)

- **If all inputs are zero, FCFE = 0.**
  Visibility: implicit | D_C: 0.4
- **If depreciation_amortization exactly equals capex and delta_nwc = 0 and net_borrowing = 0, FCFE equals net_income.**
  Visibility: implicit | D_C: 0.4
- **Negative FCFE is valid and indicates the firm is consuming more cash than it generates for equity holders.**
  Visibility: implicit | D_C: 0.4
- **Very large net_borrowing can make FCFE positive even with negative net_income.**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- All inputs must be for the same fiscal period (e.g., annual, quarterly) and in the same currency.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: All inputs must be for the same fiscal period (e.g., annual, quarterly) and in the same currency.?*
- This FCFE formula starts from net income (which already deducts interest expense), so the net_borrowing term adjusts for the principal component of debt flows. An alternative FCFE derivation starts from FCFF and subtracts interest(1-t) + debt repayment.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: This FCFE formula starts from net income (which already deducts interest expense), so the net_borrowing term adjusts for the principal component of debt flows. An alternative FCFE derivation starts fr?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:free_cash_flow_to_equity_fcfe:01`

Identify required inputs: net_income, depreciation_amortization, capex, delta_nwc, net_borrowing.
Action: gather_inputs
Refs: `var:ni`, `var:depreciation-and-amortization-2`, `var:capex`, `var:change-in-net-working-capital`, `var:net-borrowing-2`

**[applicability_check]** `rs:free_cash_flow_to_equity_fcfe:02`

Verify the following constraints before computing:
- All inputs must be for the same fiscal period (e.g., annual, quarterly) and in the same currency.
- FCFE can be negative, indicating the firm needs to raise equity capital or reduce dividends/buybacks to fund its operations and investments.
- This FCFE formula starts from net income (which already deducts interest expense), so the net_borrowing term adjusts for the principal component of debt flows. An alternative FCFE derivation starts from FCFF and subtracts interest(1-t) + debt repayment.
Action: check_constraints

**[computation]** `rs:free_cash_flow_to_equity_fcfe:03`

Apply the formula: Free cash flow to equity.
Action: compute
Refs: `var:free-cash-flow-to-equity-fcfe`

**[validation]** `rs:free_cash_flow_to_equity_fcfe:04`

Validate the result against the following edge cases:
- If all inputs are zero, FCFE = 0.
- If depreciation_amortization exactly equals capex and delta_nwc = 0 and net_borrowing = 0, FCFE equals net_income.
- Negative FCFE is valid and indicates the firm is consuming more cash than it generates for equity holders.
- Very large net_borrowing can make FCFE positive even with negative net_income.
Action: validate

**[decision]** `rs:free_cash_flow_to_equity_fcfe:05`

Return the computed result: Free cash flow to equity.
Action: return
Refs: `var:free-cash-flow-to-equity-fcfe`

#### Test Vectors (3)

- `net_income=58050.0, depreciation_amortization=58281.0, capex=50483.0, delta_nwc=72039.0, net_borrowing=59480.0` → **53289.0** base case with typical values
- `net_income=2351346.0, depreciation_amortization=1469814.0, capex=3535729.0, delta_nwc=6058776.0, net_borrowing=841371.0` → **-4931974.0** variation with different seed
- `net_income=48510.0, depreciation_amortization=48496.0, capex=25058.0, delta_nwc=59007.0, net_borrowing=17982.0` → **30923.0** variation 2

#### Textbook References (3)

> "Not for distribution.Types of Employee Compensation65DB plans require the sponsor to recognize service cost, interest cost, and remeasurements on the income statement, the plans' funded sta- tus as a liability or asset on the balance sheet, and plan contributions on the statement of cash flows.DB plans are no longer common in the corporate sector in most coun- tries, though they remain common in the public sector."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.73

> "abili- ties and equity by the same amount as share-based compensation expense, even though share-based compensation is correctly added back in the reconciliation of net income to cash flow from operating activities on the statement of cash flow. The subject company reported net loss on its income statement in the most recent fiscal period but reported positive free cash flow. As an alternative to expensing stock-based compensation in free cash flow in@ CFA Institute."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.118

> "over- and understate profitability and valuation, respectively."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.97

---

### Step 5: Return On Equity Roe

`eq:return-on-equity-roe`

> Computes Return on Equity (ROE) as the ratio of net income to average shareholders' equity, measuring the profitability generated per unit of equity capital as defined in the DuPont system decomposition (Encyclopedia of Financial Models, p. 548-550). ROE = Net Profit Margin × Total Asset Turnover × Equity Multiplier (DuPont three-factor decomposition), per Encyclopedia of Financial Models p. 550.

**Formula:** Computed ROE = Net Income / Average Equity

**Use case:** Applied in Accounting & financial statement analysis. Feeds into: sustainable_growth_rate, residual_income. Applicable to all corporate entities with shareholders' equity. For firms with preferred equity, net income may need adjustment (subtract preferred dividends) to compute return on common equity specifically.

**Context:** Computes Return on Equity (ROE) as the ratio of net income to average shareholders' equity, measuring the profitability generated per unit of equity capital as defined in the DuPont system decomposition (Encyclopedia of Financial Models, p. 548-550).

#### Inputs

**`net_income`** = `7910659.0` — *var:ni*

Definition: The borrower's net income for the period, typically gross income minus payroll deductions or, depending on the underwriting convention, take-home pay. This is the starting income figure from which taxes, housing costs, and other debt payments are subtracted to arrive at residual income. It is distinct from net operating income (a property-level metric) and from corporate net income.

How used: Net income (bottom-line profit) after deducting all expenses including cost of goods sold, operating expenses, interest expense, and income taxes from total revenues. Per the Encyclopedia of Financial Models (p. 548), this is the earnings figure used in the return on equity calculation, representing the residual profit available to all shareholders (common and preferred combined, unless preferred dividends are separately deducted).

Type: currency | Unit: None | Source: market_observable
Valid range: [0, 1000000000]
Edge range: [0, 1000000000]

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
- RAG: "Iny// plural noun the total earnings of a business after tax and other deductionsnet income 'InkAm/ noun a person's or organisation's income which is left after taking away tax and other deductionsnet interest margin /net 'Intrest ma:d3In/ noun the difference between what a bank receives in interest" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.472

**`average_equity`** = `2913738.0` — *var:average-shareholders-equity*

Definition: The average total shareholders' equity over the reporting period, typically computed as (beginning shareholders' equity + ending shareholders' equity) / 2. Shareholders' equity includes common stock, additional paid-in capital, retained earnings, and other equity components (e.g., accumulated other comprehensive income). Per the Encyclopedia of Financial Models (p. 548), the book value of shareholders' equity is used as the denominator in the return on equity ratio.

How used: The average total shareholders' equity over the reporting period, typically computed as (beginning shareholders' equity + ending shareholders' equity) / 2. Shareholders' equity includes common stock, additional paid-in capital, retained earnings, and other equity components (e.g., accumulated other comprehensive income). Per the Encyclopedia of Financial Models (p. 548), the book value of shareholders' equity is used as the denominator in the return on equity ratio.

Type: currency | Unit: None | Source: derived_from_convention
Valid range: [1, 1000000000000]
Edge range: [-1000000000000, 0]

- IS NOT `Not ending equity alone (which would ignore changes during the period)`: Not ending equity alone (which would ignore changes during the period)
- IS NOT `Not total assets (which is the denominator for ROA)`: Not total assets (which is the denominator for ROA)
- IS NOT `Not market capitalization (which is market value of equity, not book value)`: Not market capitalization (which is market value of equity, not book value)
- IS NOT `Not equity attributable to common shareholders only (which would exclude preferred equity)`: Not equity attributable to common shareholders only (which would exclude preferred equity)
- IS NOT `Not total capital (equity + debt)`: Not total capital (equity + debt)
- IS NOT `Not ending (point-in-time) shareholders' equity, which does not average over the period`: Not ending (point-in-time) shareholders' equity, which does not average over the period
- IS NOT `Not market capitalization (market value of equity), which reflects market prices rather than book values`: Not market capitalization (market value of equity), which reflects market prices rather than book values
- IS NOT `Not total assets, which includes both debt-financed and equity-financed portions`: Not total assets, which includes both debt-financed and equity-financed portions
- IS NOT `Not common equity alone if preferred equity is included in total shareholders' equity`: Not common equity alone if preferred equity is included in total shareholders' equity
- RAG: "issue.COMMENT:equity accounting /ekwIti e kkunttr// noun a method of accounting which puts part of the profits of a subsidiary into the parent company's booksequity capital /'ekwiti kæpIt((θ)/ noun th" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.253

#### Output

**Result:** `2.7149520650106496`
  Computed ROE = Net Income / Average Equity

#### Implicit Constraints (4)

5. **[NEVER_STATED | soft]** Average equity is typically computed as (beginning equity + ending equity) / 2 to smooth the denominator over the income measurement period, matching the flow numerator (net income) with a representative stock measure.
5. **[NEVER_STATED | hard]** ROE = Net Profit Margin × Total Asset Turnover × Equity Multiplier (DuPont three-factor decomposition), per Encyclopedia of Financial Models p. 550.
5. **[NEVER_STATED | hard]** Average equity must be non-zero; negative equity renders the ratio's sign interpretation ambiguous (a positive ROE with negative equity indicates losses, not profitability).
5. **[NEVER_STATED | conditional_activation]** Applicable to all corporate entities with shareholders' equity. For firms with preferred equity, net income may need adjustment (subtract preferred dividends) to compute return on common equity specifically.

#### Edge Cases (4)

- **If average_equity is zero, division by zero occurs, returning infinity or error.**
  Visibility: implicit | D_C: 0.4
- **If average_equity is negative and net_income is negative, ROE is positive, which is misleading—it does not indicate profitability.**
  Visibility: implicit | D_C: 0.4
- **If net_income is zero, ROE is zero regardless of equity level.**
  Visibility: implicit | D_C: 0.4
- **Very small positive average_equity produces extremely large ROE values that may not be economically meaningful.**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- Average equity is typically computed as (beginning equity + ending equity) / 2 to smooth the denominator over the income measurement period, matching the flow numerator (net income) with a representative stock measure.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: Average equity is typically computed as (beginning equity + ending equity) / 2 to smooth the denominator over the income measurement period, matching the flow numerator (net income) with a representat?*
- Applicable to all corporate entities with shareholders' equity. For firms with preferred equity, net income may need adjustment (subtract preferred dividends) to compute return on common equity specifically.
  Type: instrument_scope | Binding: conditional_activation | Verification: llm_judge
  Judge: *Did the agent correctly apply: Applicable to all corporate entities with shareholders' equity. For firms with preferred equity, net income may need adjustment (subtract preferred dividends) to compute return on common equity specif?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:return_on_equity_roe:01`

Identify required inputs: net_income, average_equity.
Action: gather_inputs
Refs: `var:ni`, `var:average-shareholders-equity`

**[applicability_check]** `rs:return_on_equity_roe:02`

Verify the following constraints before computing:
- Average equity is typically computed as (beginning equity + ending equity) / 2 to smooth the denominator over the income measurement period, matching the flow numerator (net income) with a representative stock measure.
- ROE = Net Profit Margin × Total Asset Turnover × Equity Multiplier (DuPont three-factor decomposition), per Encyclopedia of Financial Models p. 550.
- Average equity must be non-zero; negative equity renders the ratio's sign interpretation ambiguous (a positive ROE with negative equity indicates losses, not profitability).
- Applicable to all corporate entities with shareholders' equity. For firms with preferred equity, net income may need adjustment (subtract preferred dividends) to compute return on common equity specifically.
Action: check_constraints

**[computation]** `rs:return_on_equity_roe:03`

Apply the formula: Computed ROE = Net Income / Average Equity.
Action: compute
Refs: `var:return-on-equity`

**[validation]** `rs:return_on_equity_roe:04`

Validate the result against the following edge cases:
- If average_equity is zero, division by zero occurs, returning infinity or error.
- If average_equity is negative and net_income is negative, ROE is positive, which is misleading—it does not indicate profitability.
- If net_income is zero, ROE is zero regardless of equity level.
- Very small positive average_equity produces extremely large ROE values that may not be economically meaningful.
Action: validate

**[decision]** `rs:return_on_equity_roe:05`

Return the computed result: Computed ROE = Net Income / Average Equity.
Action: return
Refs: `var:return-on-equity`

#### Test Vectors (3)

- `net_income=2307069.0, average_equity=2396770.0` → **0.96257421** base case with typical values
- `net_income=3663340.0, average_equity=8274182.0` → **0.44274346** variation with different seed
- `net_income=7779199.0, average_equity=8377866.0` → **0.92854183** variation 2

#### Textbook References (3)

> "associates)0.7870.8290.825Effect of associates' investments on turnover(0.065)(0.081)(0.075)Total asset turnover0.7220.7480.750Return on assets11.75%8.47%8.93%Leverage1.871.941.98Return on equity (ROE)21.97%16.44%17.67%Traditional ROE calculation (CHF millions):Net income14,90410,44510,677Average total equity68,01263,40260,503ROE21.91%16.47%17.65%Note: Differences in ROF calculations because of rounding.CFA Institute."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.389

> "The analyst assumes that there will be no change in the Nestlé capital structure and that a similar blend of debt and equity in the company's capital structure finances the investment in associates' assets and the Nestlé-only assets.From Exhibit 6, multiplying the three conventionally calculated components of ROE (net profit margin, total asset turnover, and leverage) yields the ROE when the effect of associates is included (top row of Exhibit 8)."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.391

> "Over the three-year period presented in Exhibit 1, Bickchip's return on equity is best described as:A. Bickchip's flsh-flow-based accruals ratio in 2020 is closest to:A. The clow-flow-based accruals ratios from 2018 to 2020 indicate:A. The ratio of operating cash flow before interest and taxes to operating income for@ CFA Institute. Not for distribution.408Learning Module 6Integration of Financial Statement Analysis TechniquesBickchip for 202"
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.416

---

### Step 6: Net Margin

`eq:net-margin`

> Computes the net profit margin, a profitability ratio (component percentage) defined as net income divided by revenue, measuring the proportion of each dollar of revenue that translates into bottom-line profit after all expenses including interest and taxes, as described in the Encyclopedia of Financial Models. Revenue must be non-zero to avoid division by zero.

**Formula:** Net margin as a decimal

**Use case:** Applied in Accounting & financial statement analysis.

**Context:** Computes the net profit margin, a profitability ratio (component percentage) defined as net income divided by revenue, measuring the proportion of each dollar of revenue that translates into bottom-line profit after all expenses including interest and taxes, as described in the Encyclopedia of Financial Models.

#### Inputs

**`net_income`** = `7910659.0` — *var:ni*

Definition: The borrower's net income for the period, typically gross income minus payroll deductions or, depending on the underwriting convention, take-home pay. This is the starting income figure from which taxes, housing costs, and other debt payments are subtracted to arrive at residual income. It is distinct from net operating income (a property-level metric) and from corporate net income.

How used: Net income (net profit) for the reporting period, representing earnings after deducting all expenses including cost of goods sold, operating expenses, interest, and taxes from revenue. Per the Encyclopedia of Financial Models (Fictitious Corporation example), net income = earnings before taxes minus taxes. This is the bottom-line earnings figure from the income statement.

Type: currency | Unit: None | Source: market_observable
Valid range: [0, 1000000000]
Edge range: [0, 1000000000]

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
- RAG: "Iny// plural noun the total earnings of a business after tax and other deductionsnet income 'InkAm/ noun a person's or organisation's income which is left after taking away tax and other deductionsnet interest margin /net 'Intrest ma:d3In/ noun the difference between what a bank receives in interest" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.472

**`revenue`** = `8516611.0` — *var:total-revenue-2*

Definition: Total net sales or revenue for the period, representing the gross inflows from the firm's primary business activities. In the Altman Z-score, X5 = Revenue / Total Assets is the total asset turnover ratio, measuring the sales-generating ability of the firm's assets. Per the Encyclopedia of Financial Models (p. 558), total asset turnover indicates how many times during the year the value of total assets is generated in revenues.

How used: Total revenue (net sales) for the reporting period, the top-line figure from the income statement representing gross inflows from ordinary business activities. Per the Encyclopedia of Financial Models, revenue serves as the denominator in all profitability margin calculations (gross, operating, and net profit margins).

Type: currency | Unit: None | Source: derived_from_model
Valid range: [0, 1000000000000]
Edge range: [0, 0]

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
- RAG: "о The dollar has been revalued against all world currencies.revenue /'rvanjju/ noun 1." — Dictionary of Banking and Finance (Bloomsbury, 2015), p.614

#### Output

**Result:** `0.928850572134855`
  Net margin as a decimal

#### Implicit Constraints (4)

6. **[NEVER_STATED | hard]** Revenue must be non-zero to avoid division by zero.
6. **[NEVER_STATED | hard]** Net profit margin = Net income / Revenue. Per the Encyclopedia of Financial Models, this ratio considers financing costs (interest) and taxes that the operating profit margin does not. For Fictitious Corporation: $1,200,000 / $10,000,000 = 0.12 or 12%.
6. **[NEVER_STATED | hard]** Net income and revenue must be measured over the same fiscal period (quarter, year) for the ratio to be meaningful.
6. **[NEVER_STATED | soft]** Net margin is always less than or equal to operating margin and gross margin for the same period, since net income deducts additional expenses (interest, taxes) from operating income.

#### Edge Cases (4)

- **If revenue is zero, division by zero occurs.**
  Visibility: implicit | D_C: 0.4
- **If net income is negative, the margin is negative, indicating a net loss.**
  Visibility: implicit | D_C: 0.4
- **If net income equals revenue, margin is 1.0 (100%), which is theoretically possible but practically unrealistic for operating companies.**
  Visibility: implicit | D_C: 0.4
- **If net income exceeds revenue (e.g., due to large non-operating gains), margin exceeds 1.0.**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- Net profit margin = Net income / Revenue. Per the Encyclopedia of Financial Models, this ratio considers financing costs (interest) and taxes that the operating profit margin does not. For Fictitious Corporation: $1,200,000 / $10,000,000 = 0.12 or 12%.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: Net profit margin = Net income / Revenue. Per the Encyclopedia of Financial Models, this ratio considers financing costs (interest) and taxes that the operating profit margin does not. For Fictitious ?*
- Net margin is always less than or equal to operating margin and gross margin for the same period, since net income deducts additional expenses (interest, taxes) from operating income.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: Net margin is always less than or equal to operating margin and gross margin for the same period, since net income deducts additional expenses (interest, taxes) from operating income.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:net_margin:01`

Identify required inputs: net_income, revenue.
Action: gather_inputs
Refs: `var:ni`, `var:total-revenue-2`

**[applicability_check]** `rs:net_margin:02`

Verify the following constraints before computing:
- Revenue must be non-zero to avoid division by zero.
- Net profit margin = Net income / Revenue. Per the Encyclopedia of Financial Models, this ratio considers financing costs (interest) and taxes that the operating profit margin does not. For Fictitious Corporation: $1,200,000 / $10,000,000 = 0.12 or 12%.
- Net income and revenue must be measured over the same fiscal period (quarter, year) for the ratio to be meaningful.
- Net margin is always less than or equal to operating margin and gross margin for the same period, since net income deducts additional expenses (interest, taxes) from operating income.
Action: check_constraints

**[computation]** `rs:net_margin:03`

Apply the formula: Net margin as a decimal.
Action: compute
Refs: `var:net-margin`

**[validation]** `rs:net_margin:04`

Validate the result against the following edge cases:
- If revenue is zero, division by zero occurs.
- If net income is negative, the margin is negative, indicating a net loss.
- If net income equals revenue, margin is 1.0 (100%), which is theoretically possible but practically unrealistic for operating companies.
- If net income exceeds revenue (e.g., due to large non-operating gains), margin exceeds 1.0.
Action: validate

**[decision]** `rs:net_margin:05`

Return the computed result: Net margin as a decimal.
Action: return
Refs: `var:net-margin`

#### Test Vectors (3)

- `net_income=6395911.0, revenue=8561260.0` → **0.7470759** base case with typical values
- `net_income=9287282.0, revenue=6039115.0` → **1.5378548** variation with different seed
- `net_income=6927547.0, revenue=4607457.0` → **1.50355109** variation 2

#### Textbook References (3)

> "Calculating the net profit margin without excluding income from associates gives 16.27% (= Net income/ Revenue Profit for the year/Sales 14,904/91,612), which is not representative of the Nestlé-only operations. For 2014, the tax burden was 67.21% 6,901/10,2266) The interest burden is calculated by dividing the profit before taxes, associates, and joint ventures (EBT) by operating profit (EBIT)."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.389

> "Iny// plural noun the total earnings of a business after tax and other deductionsnet income 'InkAm/ noun a person's or organisation's income which is left after taking away tax and other deductionsnet interest margin /net 'Intrest ma:d3In/ noun the difference between what a bank receives in interest"
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.472

> ",904/91,612), which is not representative of the Nestlé-only operations. A 16.27% level of profitability is not representative of what Nestlé's core operations can generate.Exhibit 6: Expanded DuPont Analysis201420132012Tax burden (excl. Dividing the net profit margin by the net profit margin without the associates' income (16.27%/7753%%) 216.07%) quantifies the magnifying effect of the associates' income on Nestlé's own margins."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.389

---

### Step 7: Return On Assets Roa

`eq:return-on-assets-roa`

> Computes Return on Assets (ROA) as net income divided by average total assets, measuring how efficiently a company uses its total asset base to generate after-tax profit, as defined in the Encyclopedia of Financial Models (p. 547-548) where ROA = Net Income / Total Assets. ROA = Net Income / Average Total Assets. This can be decomposed via DuPont as ROA = Net Profit Margin × Total Asset Turnover = (Net Income / Revenue) × (Revenue / Total Assets).

**Formula:** Computed ROA = Net Income / Average Assets

**Use case:** Applied in Accounting & financial statement analysis. Feeds into: piotroski_f_score.

**Context:** Computes Return on Assets (ROA) as net income divided by average total assets, measuring how efficiently a company uses its total asset base to generate after-tax profit, as defined in the Encyclopedia of Financial Models (p. 547-548) where ROA = Net Income / Total Assets.

#### Inputs

**`net_income`** = `7910659.0` — *var:ni*

Definition: The borrower's net income for the period, typically gross income minus payroll deductions or, depending on the underwriting convention, take-home pay. This is the starting income figure from which taxes, housing costs, and other debt payments are subtracted to arrive at residual income. It is distinct from net operating income (a property-level metric) and from corporate net income.

How used: Net income (bottom-line profit) after deducting all expenses including cost of goods sold, operating expenses, interest expense, and income taxes from total revenues. Per the Encyclopedia of Financial Models (p. 547-548), this version of ROA uses net income rather than EBIT, meaning it reflects the impact of both financing decisions (interest) and tax effects. This distinguishes it from the 'basic earning power' ratio which uses EBIT.

Type: currency | Unit: None | Source: market_observable
Valid range: [0, 1000000000]
Edge range: [0, 1000000000]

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
- RAG: "Iny// plural noun the total earnings of a business after tax and other deductionsnet income 'InkAm/ noun a person's or organisation's income which is left after taking away tax and other deductionsnet interest margin /net 'Intrest ma:d3In/ noun the difference between what a bank receives in interest" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.472

**`average_assets`** = `4441209.0` — *var:average-total-assets*

Definition: The average of total assets over the reporting period, typically computed as (beginning total assets + ending total assets) / 2. Total assets include all current and non-current assets on the balance sheet. Using the average mitigates the timing mismatch between the income statement (a flow over the period) and the balance sheet (a point-in-time stock). This is the denominator in the DuPont system's asset turnover component.

How used: Average total assets during the period, typically computed as (beginning total assets + ending total assets) / 2. Total assets include all current assets (cash, receivables, inventory) and non-current assets (property, plant, equipment, intangibles). Using average assets matches the flow measure (net income over a period) with a representative stock measure (assets available during that period), rather than a single point-in-time balance.

Type: currency | Unit: None | Source: derived_from_convention
Valid range: [0.01, 10000000000000]
Edge range: [0.001, 100000000000000]

- IS NOT `Not ending total assets alone (which is a point-in-time measure)`: Not ending total assets alone (which is a point-in-time measure)
- IS NOT `Not average net fixed assets or PP&E (which is used in fixed asset turnover)`: Not average net fixed assets or PP&E (which is used in fixed asset turnover)
- IS NOT `Not total equity or net assets`: Not total equity or net assets
- IS NOT `Not current assets only`: Not current assets only
- IS NOT `Not ending total assets alone (which is a single point-in-time measure)`: Not ending total assets alone (which is a single point-in-time measure)
- IS NOT `Not average net fixed assets or average net PP&E (which excludes current and intangible assets)`: Not average net fixed assets or average net PP&E (which excludes current and intangible assets)
- IS NOT `Not total equity (which is assets minus liabilities)`: Not total equity (which is assets minus liabilities)
- IS NOT `Not average current assets (which excludes non-current assets)`: Not average current assets (which excludes non-current assets)
- IS NOT `Not ending total assets alone (which ignores changes during the period)`: Not ending total assets alone (which ignores changes during the period)
- IS NOT `Not average equity (which is the denominator for ROE, not ROA)`: Not average equity (which is the denominator for ROE, not ROA)
- IS NOT `Not net assets (which typically equals equity)`: Not net assets (which typically equals equity)
- IS NOT `Not average operating assets (which excludes non-operating assets)`: Not average operating assets (which excludes non-operating assets)
- IS NOT `Not ending total assets alone (a point-in-time figure)`: Not ending total assets alone (a point-in-time figure)
- IS NOT `Not average shareholders' equity (which is the denominator for ROE, not ROA)`: Not average shareholders' equity (which is the denominator for ROE, not ROA)
- IS NOT `Not net assets (total assets minus total liabilities)`: Not net assets (total assets minus total liabilities)
- IS NOT `Not average fixed assets or average current assets alone`: Not average fixed assets or average current assets alone
- RAG: "assetsasset management account /ææset 'mænidzment aakann// noun an account with a stockbroker which also acts as a bank account, and has credit card facilities as well." — Dictionary of Banking and Finance (Bloomsbury, 2015), p.45

#### Output

**Result:** `1.781194940386728`
  Computed ROA = Net Income / Average Assets

#### Implicit Constraints (4)

7. **[NEVER_STATED | hard]** ROA = Net Income / Average Total Assets. This can be decomposed via DuPont as ROA = Net Profit Margin × Total Asset Turnover = (Net Income / Revenue) × (Revenue / Total Assets).
7. **[NEVER_STATED | hard]** This ROA uses net income (after interest and taxes), not EBIT. The Encyclopedia of Financial Models (p. 547-548) distinguishes this from 'basic earning power' (EBIT / Total Assets). The net income version reflects financing structure, while the EBIT version does not.
7. **[NEVER_STATED | soft]** Average assets is used to match the period-based income measure with a representative asset base. Some implementations use ending assets, but averaging is the standard convention.
7. **[NEVER_STATED | hard]** ROE = ROA × Equity Multiplier, where Equity Multiplier = Total Assets / Shareholders' Equity. This links ROA to ROE in the DuPont framework.

#### Edge Cases (4)

- **If average_assets is zero, division by zero occurs.**
  Visibility: implicit | D_C: 0.4
- **If net_income is zero, ROA is zero regardless of asset level.**
  Visibility: implicit | D_C: 0.4
- **Negative net_income produces negative ROA, indicating the firm is destroying value relative to its asset base.**
  Visibility: implicit | D_C: 0.4
- **Very small average_assets with positive net_income produces extremely high ROA that may not be economically meaningful (e.g., asset-light business models).**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- This ROA uses net income (after interest and taxes), not EBIT. The Encyclopedia of Financial Models (p. 547-548) distinguishes this from 'basic earning power' (EBIT / Total Assets). The net income version reflects financing structure, while the EBIT version does not.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: This ROA uses net income (after interest and taxes), not EBIT. The Encyclopedia of Financial Models (p. 547-548) distinguishes this from 'basic earning power' (EBIT / Total Assets). The net income ver?*
- Average assets is used to match the period-based income measure with a representative asset base. Some implementations use ending assets, but averaging is the standard convention.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: Average assets is used to match the period-based income measure with a representative asset base. Some implementations use ending assets, but averaging is the standard convention.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:return_on_assets_roa:01`

Identify required inputs: net_income, average_assets.
Action: gather_inputs
Refs: `var:ni`, `var:average-total-assets`

**[applicability_check]** `rs:return_on_assets_roa:02`

Verify the following constraints before computing:
- ROA = Net Income / Average Total Assets. This can be decomposed via DuPont as ROA = Net Profit Margin × Total Asset Turnover = (Net Income / Revenue) × (Revenue / Total Assets).
- This ROA uses net income (after interest and taxes), not EBIT. The Encyclopedia of Financial Models (p. 547-548) distinguishes this from 'basic earning power' (EBIT / Total Assets). The net income version reflects financing structure, while the EBIT version does not.
- Average assets is used to match the period-based income measure with a representative asset base. Some implementations use ending assets, but averaging is the standard convention.
- ROE = ROA × Equity Multiplier, where Equity Multiplier = Total Assets / Shareholders' Equity. This links ROA to ROE in the DuPont framework.
Action: check_constraints

**[computation]** `rs:return_on_assets_roa:03`

Apply the formula: Computed ROA = Net Income / Average Assets.
Action: compute
Refs: `var:return-on-assets-roa`

**[validation]** `rs:return_on_assets_roa:04`

Validate the result against the following edge cases:
- If average_assets is zero, division by zero occurs.
- If net_income is zero, ROA is zero regardless of asset level.
- Negative net_income produces negative ROA, indicating the firm is destroying value relative to its asset base.
- Very small average_assets with positive net_income produces extremely high ROA that may not be economically meaningful (e.g., asset-light business models).
Action: validate

**[decision]** `rs:return_on_assets_roa:05`

Return the computed result: Computed ROA = Net Income / Average Assets.
Action: return
Refs: `var:return-on-assets-roa`

#### Test Vectors (3)

- `net_income=8929853.0, average_assets=9200625.0` → **0.97057026** base case with typical values
- `net_income=3955382.0, average_assets=722637.0` → **5.47353927** variation with different seed
- `net_income=74267.0, average_assets=67965.0` → **1.0927242** variation 2

#### Textbook References (3)

> "associates)0.7870.8290.825Effect of associates' investments on turnover(0.065)(0.081)(0.075)Total asset turnover0.7220.7480.750Return on assets11.75%8.47%8.93%Leverage1.871.941.98Return on equity (ROE)21.97%16.44%17.67%Traditional ROE calculation (CHF millions):Net income14,90410,44510,677Average total equity68,01263,40260,503ROE21.91%16.47%17.65%Note: Differences in ROF calculations because of rounding.CFA Institute."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.389

> "Not for distribution.380Learning Module 6Integration of Financial Statement Analysis Techniques to arrive at the assets used by the core Nestlé company. Sales divided by the average of the beginning and ending assets (excluding investment in associates) gives the Nestlé-only asset turnover."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.388

> "The analyst assumes that there will be no change in the Nestlé capital structure and that a similar blend of debt and equity in the company's capital structure finances the investment in associates' assets and the Nestlé-only assets.From Exhibit 6, multiplying the three conventionally calculated components of ROE (net profit margin, total asset turnover, and leverage) yields the ROE when the effect of associates is included (top row of Exhibit 8)."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.391

---

### Step 8: Fcfe

`eq:fcfe`

> Computes Free Cash Flow to Equity (FCFE), the residual cash flow available to common equity holders after all operating expenses, reinvestment needs, and net debt transactions, using the formula FCFE = Net Income + D&A − Capex − ΔNWC + Net Borrowing.

**Formula:** Free cash flow to equity

**Use case:** Applied in Corporate finance & capital budgeting. Feeds into: fcfe_dcf_intrinsic_value. FCFE is the cash flow available specifically to equity holders, after servicing debt obligations. It differs from FCFF which is available to all capital providers. FCFE = FCFF − Interest×(1−T) + Net Borrowing.

#### Inputs

**`net_income`** = `7910659.0` — *var:ni*

Definition: The borrower's net income for the period, typically gross income minus payroll deductions or, depending on the underwriting convention, take-home pay. This is the starting income figure from which taxes, housing costs, and other debt payments are subtracted to arrive at residual income. It is distinct from net operating income (a property-level metric) and from corporate net income.

How used: Net income after all taxes, interest, and other expenses — the bottom line of the income statement attributable to common equity holders. This is the starting point for the FCFE calculation because FCFE measures cash available to equity holders, and net income already reflects interest expense (the cost of debt).

Type: currency | Unit: None | Source: market_observable
Valid range: [0, 1000000000]
Edge range: [0, 1000000000]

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
- RAG: "Iny// plural noun the total earnings of a business after tax and other deductionsnet income 'InkAm/ noun a person's or organisation's income which is left after taking away tax and other deductionsnet interest margin /net 'Intrest ma:d3In/ noun the difference between what a bank receives in interest" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.472

**`depreciation_amortization`** = `4758401.0` — *var:depreciation-and-amortization-2*

Definition: Total depreciation and amortization (D&A) expense for the period, representing the combined non-cash charges for the systematic allocation of the cost of tangible assets (depreciation) and intangible assets (amortization) over their useful lives. Per Fabozzi (Encyclopedia of Financial Models, pp. 534, 537-538), depreciation is the allocation of the cost of physical assets over their economic life, and amortization is the analogous treatment for intangible assets such as patents and trademarks.

How used: Total depreciation and amortization expense for the period. This is a non-cash charge that was deducted in computing net income and must be added back to arrive at cash flow. Per the Encyclopedia of Financial Models, 'depreciation is not a cash expense' and is added back in the FCF statement.

Type: currency | Unit: None | Source: derived_from_convention
Valid range: [0, 100000000000]
Edge range: [0, 0]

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
- RAG: "5% against the dollar.Various methods of depreciating assets are used, such as the 'straight line method', where the asset is depreciated at a constant percentage of its cost each year and the 'reduci" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.208

**`capex`** = `2829774.0` — *var:capex*

Definition: Capital expenditures for the relevant period, representing cash spent on property, plant, equipment, and other long-lived assets. In credit analysis, this may be maintenance capex only or total capex depending on the covenant definition. Deducted from EBITDA to approximate cash flow available for debt service.

How used: Capital expenditures — the gross cash outflow for purchases of property, plant, and equipment (PP&E) and other long-lived operating assets during the period. Per the Encyclopedia of Financial Models, this represents 'gross investment in property, plant, and equipment at cost' that must be deducted because it is cash used for asset replacement and growth, not available for distribution.

Type: currency | Unit: None | Source: derived_from_model
Valid range: [0, 1000000000000]
Edge range: [0, 1000000000000]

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
- RAG: "needs a large amount of capital investment in plant to make it workcapital investment //kæpit(()) In 'vestment/ noun same as capital expenditurecapitalisation /kkapt({))larzzza{(e)))),, capitalization" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.111

**`delta_nwc`** = `6766687.0` — *var:change-in-net-working-capital*

Definition: The change in net working capital (NWC) over the period, defined as the increase in operating current assets (accounts receivable, inventory) minus the increase in operating current liabilities (accounts payable, accrued expenses). Per the Encyclopedia of Financial Models, this excludes cash, marketable securities, and notes payable/short-term borrowing. A positive value means the firm invested additional cash in working capital.

How used: The change in net working capital (NWC) over the period, defined as the increase in operating current assets (accounts receivable, inventory) minus the increase in operating current liabilities (accounts payable, accrued expenses). Per the Encyclopedia of Financial Models, this excludes cash, marketable securities, and notes payable/short-term borrowing. A positive value means the firm invested additional cash in working capital.

Type: currency | Unit: None | Source: derived_from_model
Valid range: [-1000000000000, 1000000000000]
Edge range: [-1000000000000000, 1000000000000000]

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
- RAG: "buk vælju:/ noun the historical cost of an asset less any accumulated depreciation or other provision for diminution in value, e.g., reduction to net realisable value, or asset value which has been re" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.472

**`net_borrowing`** = `1795220.0` — *var:net-borrowing-2*

Definition: Net new borrowing during the period, calculated as new debt issued minus debt principal repaid. This represents the net cash inflow from debt financing activities that is available to equity holders. A positive value means the firm raised more debt than it repaid, increasing cash available to equity.

How used: Net new borrowing during the period, calculated as new debt issued minus debt principal repaid. This represents the net cash inflow from debt financing activities that is available to equity holders. A positive value means the firm raised more debt than it repaid, increasing cash available to equity.

Type: currency | Unit: None | Source: derived_from_model
Valid range: [-1000000000000, 1000000000000]
Edge range: [-1000000000000000, 1000000000000000]

- IS NOT `not total debt outstanding (it is the net change in debt)`: not total debt outstanding (it is the net change in debt)
- IS NOT `not interest expense (which is already deducted in net income)`: not interest expense (which is already deducted in net income)
- IS NOT `not the tax shield from debt`: not the tax shield from debt
- IS NOT `not total debt outstanding (it is the change)`: not total debt outstanding (it is the change)
- IS NOT `not interest expense (which is an income statement item)`: not interest expense (which is an income statement item)
- IS NOT `not the change in net working capital`: not the change in net working capital
- IS NOT `not total debt outstanding (which is a balance sheet stock)`: not total debt outstanding (which is a balance sheet stock)
- IS NOT `not interest expense (which is the cost of debt, not the principal flow)`: not interest expense (which is the cost of debt, not the principal flow)
- IS NOT `not gross debt issuance (which does not net out repayments)`: not gross debt issuance (which does not net out repayments)
- IS NOT `not change in total liabilities (which includes non-debt items)`: not change in total liabilities (which includes non-debt items)
- IS NOT `Not total debt outstanding (which is the stock, not the flow)`: Not total debt outstanding (which is the stock, not the flow)
- IS NOT `Not interest expense (which is the cost of debt, not the principal flow)`: Not interest expense (which is the cost of debt, not the principal flow)
- IS NOT `Not equity issuance (which is a separate financing activity)`: Not equity issuance (which is a separate financing activity)
- IS NOT `Not the change in total liabilities (which includes non-debt items)`: Not the change in total liabilities (which includes non-debt items)
- RAG: "by bank borrowing."...we tend to think of building societies as having the best borrowing rates and indeed many do offer excellent terms' [Financial Times]borrowing costs /'brreuin kDsts/ plural noun " — Dictionary of Banking and Finance (Bloomsbury, 2015), p.90

#### Output

**Result:** `4867819.0`
  Free cash flow to equity

#### Implicit Constraints (3)

8. **[NEVER_STATED | hard]** FCFE is the cash flow available specifically to equity holders, after servicing debt obligations. It differs from FCFF which is available to all capital providers. FCFE = FCFF − Interest×(1−T) + Net Borrowing.
8. **[NEVER_STATED | hard]** Net income already includes the deduction of interest expense (after-tax), so FCFE starts from the equity holder's perspective. Adding net borrowing accounts for the debt financing component.
8. **[NEVER_STATED | hard]** All inputs should be for the same fiscal period and on a consistent accounting basis (same firm, same reporting period).

#### Edge Cases (4)

- **If capex equals depreciation_amortization and delta_nwc and net_borrowing are both zero, FCFE equals net_income.**
  Visibility: implicit | D_C: 0.4
- **Negative FCFE indicates the firm needs to raise additional equity capital or reduce distributions.**
  Visibility: implicit | D_C: 0.4
- **If net_borrowing is large and positive, FCFE can exceed net_income, meaning equity holders benefit from leverage.**
  Visibility: implicit | D_C: 0.4
- **All parameters at zero yields FCFE = 0.**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- FCFE is the cash flow available specifically to equity holders, after servicing debt obligations. It differs from FCFF which is available to all capital providers. FCFE = FCFF − Interest×(1−T) + Net Borrowing.
  Type: instrument_scope | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: FCFE is the cash flow available specifically to equity holders, after servicing debt obligations. It differs from FCFF which is available to all capital providers. FCFE = FCFF − Interest×(1−T) + Net B?*
- Net income already includes the deduction of interest expense (after-tax), so FCFE starts from the equity holder's perspective. Adding net borrowing accounts for the debt financing component.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: Net income already includes the deduction of interest expense (after-tax), so FCFE starts from the equity holder's perspective. Adding net borrowing accounts for the debt financing component.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:fcfe:01`

Identify required inputs: net_income, depreciation_amortization, capex, delta_nwc, net_borrowing.
Action: gather_inputs
Refs: `var:ni`, `var:depreciation-and-amortization-2`, `var:capex`, `var:change-in-net-working-capital`, `var:net-borrowing-2`

**[applicability_check]** `rs:fcfe:02`

Verify the following constraints before computing:
- FCFE is the cash flow available specifically to equity holders, after servicing debt obligations. It differs from FCFF which is available to all capital providers. FCFE = FCFF − Interest×(1−T) + Net Borrowing.
- Net income already includes the deduction of interest expense (after-tax), so FCFE starts from the equity holder's perspective. Adding net borrowing accounts for the debt financing component.
- All inputs should be for the same fiscal period and on a consistent accounting basis (same firm, same reporting period).
Action: check_constraints

**[computation]** `rs:fcfe:03`

Apply the formula: Free cash flow to equity.
Action: compute
Refs: `var:fcfe`

**[validation]** `rs:fcfe:04`

Validate the result against the following edge cases:
- If capex equals depreciation_amortization and delta_nwc and net_borrowing are both zero, FCFE equals net_income.
- Negative FCFE indicates the firm needs to raise additional equity capital or reduce distributions.
- If net_borrowing is large and positive, FCFE can exceed net_income, meaning equity holders benefit from leverage.
- All parameters at zero yields FCFE = 0.
Action: validate

**[decision]** `rs:fcfe:05`

Return the computed result: Free cash flow to equity.
Action: return
Refs: `var:fcfe`

#### Test Vectors (3)

- `net_income=1572942.0, depreciation_amortization=2866530.0, capex=9767635.0, delta_nwc=6815121.0, net_borrowing=5247522.0` → **-6895762.0** base case with typical values
- `net_income=7726.11, depreciation_amortization=36550.0, capex=26240.0, delta_nwc=109226.0, net_borrowing=130178.0` → **38988.11** variation with different seed
- `net_income=3661203.0, depreciation_amortization=5005290.0, capex=1016827.0, delta_nwc=7783837.0, net_borrowing=6532690.0` → **6398519.0** variation 2

#### Textbook References (3)

> "In this case, the above formulas"
> — *Exotic Derivatives and Risk*, p.572

> "Peren, Financial Math for Business and Economics,1446 Investment CalculationAmount of Capital CnThe amount of capital is the profit or loss caused by an investment."
> — *Financial Math for Business and Economics*, p.151

> "Following the market convention, we define FVA as the expectation of the present value of realized funding cost under the risk-neutral measure.Definition 15.2.1. The FVA to party B is the expected value of excess cost due to the funding spreads for various funding transactions under the risk- neutral measure:(1) FVAB Eo e fo Pods *ra18n(()+((()))((() TB IB(t"
> — *Interest Rate Modeling: Theory and Practice*, p.410

---

### Step 9: Debt To Income Residual

`eq:debt-to-income-residual`

> Computes residual income, the amount of a borrower's net income remaining after deducting taxes, housing costs, and other debt payments, used in consumer lending (notably VA loan underwriting) to assess whether a borrower has sufficient income to cover living expenses beyond fixed obligations. Residual Income = Net Income - Taxes - Housing Costs - Other Debt Payments. All components must be in the same currency and same period (typically monthly).

**Formula:** Residual Income = Net Income - Taxes - Housing Costs - Other Debt Payments

**Use case:** Applied in Banking, consumer lending & project finance. Residual income analysis is particularly associated with VA (Veterans Affairs) loan underwriting in the US, where minimum residual income thresholds vary by region and family size.

**Context:** Computes residual income, the amount of a borrower's net income remaining after deducting taxes, housing costs, and other debt payments, used in consumer lending (notably VA loan underwriting) to assess whether a borrower has sufficient income to cover living expenses beyond fixed obligations.

#### Inputs

**`net_income`** = `7910659.0` — *var:ni*

Definition: The borrower's net income for the period, typically gross income minus payroll deductions or, depending on the underwriting convention, take-home pay. This is the starting income figure from which taxes, housing costs, and other debt payments are subtracted to arrive at residual income. It is distinct from net operating income (a property-level metric) and from corporate net income.

How used: The borrower's net income for the period, typically gross income minus payroll deductions or, depending on the underwriting convention, take-home pay. This is the starting income figure from which taxes, housing costs, and other debt payments are subtracted to arrive at residual income. It is distinct from net operating income (a property-level metric) and from corporate net income.

Type: currency | Unit: None | Source: market_observable
Valid range: [0, 1000000000]
Edge range: [0, 1000000000]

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
- RAG: "Iny// plural noun the total earnings of a business after tax and other deductionsnet income 'InkAm/ noun a person's or organisation's income which is left after taking away tax and other deductionsnet interest margin /net 'Intrest ma:d3In/ noun the difference between what a bank receives in interest" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.472

**`taxes`** = `235884.0` — *var:income-tax-expense-2*

Definition: The borrower's income tax obligation for the period, representing federal, state, and local income taxes deducted from income. This is the tax amount subtracted from net income in the residual income calculation. If net_income is already after-tax, this should be set to 0 to avoid double-counting.

How used: The borrower's income tax obligation for the period, representing federal, state, and local income taxes deducted from income. This is the tax amount subtracted from net income in the residual income calculation. If net_income is already after-tax, this should be set to 0 to avoid double-counting.

Type: currency | Unit: None | Source: derived_from_convention
Valid range: [0, 1000000000]
Edge range: [0, 1000000000]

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
- RAG: "possibletax bill/'tæks bIl/ noun an amount of tax (to be) paidtax bracket /'ækks ,bææktt/ noun the section of people paying a particular level of income taxtax break/ttæks breIk/ noun an allowance whi" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.704

**`housing_costs`** = `6860745.0` — *var:housing-expense*

Definition: The borrower's total monthly housing costs, typically including mortgage principal and interest (or rent), property taxes, homeowner's insurance, and possibly HOA fees or mortgage insurance. This is the PITI (Principal, Interest, Taxes, Insurance) concept used in mortgage underwriting, representing the borrower's primary shelter expense.

How used: The borrower's total monthly housing costs, typically including mortgage principal and interest (or rent), property taxes, homeowner's insurance, and possibly HOA fees or mortgage insurance. This is the PITI (Principal, Interest, Taxes, Insurance) concept used in mortgage underwriting, representing the borrower's primary shelter expense.

Type: currency | Unit: None | Source: contractual
Valid range: [0, 100000000]
Edge range: [0, 100000000]

- IS NOT `Not just the mortgage payment alone (includes insurance and property taxes)`: Not just the mortgage payment alone (includes insurance and property taxes)
- IS NOT `Not total debt service (which includes non-housing debts)`: Not total debt service (which includes non-housing debts)
- IS NOT `Not the home purchase price or property value`: Not the home purchase price or property value
- IS NOT `Not HOA fees unless explicitly included by the lender`: Not HOA fees unless explicitly included by the lender
- IS NOT `not just the mortgage payment alone (it includes insurance and property taxes)`: not just the mortgage payment alone (it includes insurance and property taxes)
- IS NOT `not total debt service (which includes non-housing debts)`: not total debt service (which includes non-housing debts)
- IS NOT `not rent expense in a commercial/project finance context`: not rent expense in a commercial/project finance context
- IS NOT `not the property value or loan amount`: not the property value or loan amount
- RAG: "ezzinn/ noun a magazine produced for the employees or shareholders in a company to give them news about the companyhouse property /'haus propetti/ noun private houses or flats, not shops, offices, or " — Dictionary of Banking and Finance (Bloomsbury, 2015), p.354

**`other_debt_payments`** = `4102102.0` — *var:other-debt-obligations*

Definition: All other monthly debt payment obligations beyond housing costs, including auto loan payments, student loan payments, credit card minimum payments, personal loan payments, child support, alimony, and any other recurring contractual debt obligations. This captures the non-housing portion of the borrower's total debt burden.

How used: All other monthly debt payment obligations beyond housing costs, including auto loan payments, student loan payments, credit card minimum payments, personal loan payments, child support, alimony, and any other recurring contractual debt obligations. This captures the non-housing portion of the borrower's total debt burden.

Type: currency | Unit: None | Source: contractual
Valid range: [0, 100000000]
Edge range: [0, 100000000]

- IS NOT `Not housing costs (those are captured separately)`: Not housing costs (those are captured separately)
- IS NOT `Not total debt service (which includes housing)`: Not total debt service (which includes housing)
- IS NOT `Not outstanding debt balances (this is a periodic payment flow)`: Not outstanding debt balances (this is a periodic payment flow)
- IS NOT `Not discretionary spending`: Not discretionary spending
- IS NOT `not housing costs (which are captured separately)`: not housing costs (which are captured separately)
- IS NOT `not total debt service (which includes housing costs)`: not total debt service (which includes housing costs)
- IS NOT `not discretionary spending (only contractual obligations)`: not discretionary spending (only contractual obligations)
- IS NOT `not the outstanding balance of other debts (it is the periodic payment amount)`: not the outstanding balance of other debts (it is the periodic payment amount)
- RAG: "/ noun money owed for goods or services The company stopped trading with debts of over fl million." — Dictionary of Banking and Finance (Bloomsbury, 2015), p.196

#### Output

**Result:** `-3288072.0`
  Residual Income = Net Income - Taxes - Housing Costs - Other Debt Payments

#### Implicit Constraints (4)

9. **[NEVER_STATED | hard]** Residual Income = Net Income - Taxes - Housing Costs - Other Debt Payments. All components must be in the same currency and same period (typically monthly).
9. **[NEVER_STATED | hard]** If net_income is already after-tax (take-home pay), then taxes should be 0 to avoid double-counting the tax deduction.
9. **[NEVER_STATED | soft]** Residual income analysis is particularly associated with VA (Veterans Affairs) loan underwriting in the US, where minimum residual income thresholds vary by region and family size.
9. **[NEVER_STATED | soft]** A negative residual income indicates the borrower's fixed obligations exceed their net income, which would typically disqualify the borrower from loan approval.

#### Edge Cases (3)

- **If taxes, housing_costs, and other_debt_payments are all 0, residual income equals net_income.**
  Visibility: implicit | D_C: 0.4
- **If the sum of deductions exceeds net_income, residual income is negative, indicating the borrower cannot cover obligations from income alone.**
  Visibility: implicit | D_C: 0.4
- **If net_income is 0, residual income is negative (equal to the negative sum of all deductions), indicating no income to cover any obligations.**
  Visibility: implicit | D_C: 0.4

#### Overlays (3)

- If net_income is already after-tax (take-home pay), then taxes should be 0 to avoid double-counting the tax deduction.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: If net_income is already after-tax (take-home pay), then taxes should be 0 to avoid double-counting the tax deduction.?*
- Residual income analysis is particularly associated with VA (Veterans Affairs) loan underwriting in the US, where minimum residual income thresholds vary by region and family size.
  Type: instrument_scope | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: Residual income analysis is particularly associated with VA (Veterans Affairs) loan underwriting in the US, where minimum residual income thresholds vary by region and family size.?*
- A negative residual income indicates the borrower's fixed obligations exceed their net income, which would typically disqualify the borrower from loan approval.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: A negative residual income indicates the borrower's fixed obligations exceed their net income, which would typically disqualify the borrower from loan approval.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:debt_to_income_residual:01`

Identify required inputs: net_income, taxes, housing_costs, other_debt_payments.
Action: gather_inputs
Refs: `var:ni`, `var:income-tax-expense-2`, `var:housing-expense`, `var:other-debt-obligations`

**[applicability_check]** `rs:debt_to_income_residual:02`

Verify the following constraints before computing:
- Residual Income = Net Income - Taxes - Housing Costs - Other Debt Payments. All components must be in the same currency and same period (typically monthly).
- If net_income is already after-tax (take-home pay), then taxes should be 0 to avoid double-counting the tax deduction.
- Residual income analysis is particularly associated with VA (Veterans Affairs) loan underwriting in the US, where minimum residual income thresholds vary by region and family size.
- A negative residual income indicates the borrower's fixed obligations exceed their net income, which would typically disqualify the borrower from loan approval.
Action: check_constraints

**[computation]** `rs:debt_to_income_residual:03`

Apply the formula: Residual Income = Net Income - Taxes - Housing Costs - Other Debt Payments.
Action: compute
Refs: `var:debt-to-income-residual`

**[validation]** `rs:debt_to_income_residual:04`

Validate the result against the following edge cases:
- If taxes, housing_costs, and other_debt_payments are all 0, residual income equals net_income.
- If the sum of deductions exceeds net_income, residual income is negative, indicating the borrower cannot cover obligations from income alone.
- If net_income is 0, residual income is negative (equal to the negative sum of all deductions), indicating no income to cover any obligations.
Action: validate

**[decision]** `rs:debt_to_income_residual:05`

Return the computed result: Residual Income = Net Income - Taxes - Housing Costs - Other Debt Payments.
Action: return
Refs: `var:debt-to-income-residual`

#### Test Vectors (3)

- `net_income=91058.0, taxes=84630.0, housing_costs=59730.0, other_debt_payments=77035.0` → **-130337.0** base case with typical values
- `net_income=11848.0, taxes=33304.0, housing_costs=23579.0, other_debt_payments=50701.0` → **-95736.0** variation with different seed
- `net_income=8948719.0, taxes=5909681.0, housing_costs=7242511.0, other_debt_payments=9539928.0` → **-13743401.0** variation 2

#### Textbook References (3)

> "5 Sinking Fund CalculationInitial Debt CoEquivalent to the original loan amount.If n is the total number of all repay- ment periods, the initial debt Co is equal to the total of all repayment instalments Tk-Co Ti + T2 Tn-1 T, Σ Tk k=1Residual Debt CkEquivalent to the remaining amount after k periods"
> — *Financial Math for Business and Economics*, p.108

> ",000-11 1.0312 $$2,0000 1.0312--1.030.03$810.56kResidual Amount at the Beginning of the YearInterest AmountRepayment InstalmentAnnuity1120,000.003,600.008,400.0012,000.002111,600.003,348.008,652.0012,000.003102,948.003,088.448,911.5612,000.00494,036.442,821.099,178.9112,000.00584,857.532,545.739,454.2712,000.00675,403.262,262.109,737.9012,000.00765,665.361,969.9610,030.0412,000.00855,635.321,669.0610,330.9412,000.00945,304.381,359.1310,640.8712,000.001034,663.511,039.9110,960.09"
> — *Financial Math for Business and Economics*, p.130

> "408.93 $1,500Ci Co Ti 9q-1.015 $80,591.07$100,000 $19,408.9331.015 1alternatively: C₁ Co q AA q -1q$100,0001.015 $20, 928.991.0151.015$80,591.07aı Ti o $19.408.933-000 $970.45Aa A + a w $21,879.38kResidual Amount at the Beginning of the YearInterest AmountRepayment InstalmentAnnuityPremiumAnnuity in"
> — *Financial Math for Business and Economics*, p.116

---

### Step 10: Retention Ratio

`eq:retention-ratio`

> Computes the retention ratio (plowback ratio), which is the fraction of net income not distributed as dividends and instead retained in the business, calculated as 1 minus the dividend payout ratio. Retention Ratio = 1 - Dividend Payout Ratio, so the two ratios must sum to 1.0 by definition.

**Formula:** Computed Retention Ratio = 1 - Dividend Payout Ratio

**Use case:** Applied in Accounting & financial statement analysis. Feeds into: sustainable_growth_rate.

**Context:** Computes the retention ratio (plowback ratio), which is the fraction of net income not distributed as dividends and instead retained in the business, calculated as 1 minus the dividend payout ratio.

#### Inputs

**`dividend_payout_ratio`** = `0.11730520048961786` — *var:dividend-payout-ratio*

Definition: The dividend payout ratio is the proportion of net income distributed to shareholders as dividends, expressed as a decimal fraction. It is computed as total dividends paid divided by net income (or equivalently, dividends per share divided by earnings per share). This is the complement of the retention ratio in the identity: Payout Ratio + Retention Ratio = 1.

How used: The dividend payout ratio is the proportion of net income distributed to shareholders as dividends, expressed as a decimal fraction. It is computed as total dividends paid divided by net income (or equivalently, dividends per share divided by earnings per share). This is the complement of the retention ratio in the identity: Payout Ratio + Retention Ratio = 1.

Type: ratio | Unit: None | Source: derived_from_model
Valid range: [0, 1]
Edge range: [-1, 5]

- IS NOT `Not the dividend yield (which is dividends per share divided by market price per share)`: Not the dividend yield (which is dividends per share divided by market price per share)
- IS NOT `Not the retention ratio itself (which is 1 minus this value)`: Not the retention ratio itself (which is 1 minus this value)
- IS NOT `Not the total dollar amount of dividends paid`: Not the total dollar amount of dividends paid
- IS NOT `Not the dividend per share figure`: Not the dividend per share figure
- IS NOT `Not the earnings yield (which is EPS divided by price)`: Not the earnings yield (which is EPS divided by price)
- CONFUSABLE WITH `var:earnings-per-share-2`: Dividend Payout Ratio and earnings per share appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:residual-income`: Dividend Payout Ratio and residual income appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:return-on-equity`: Dividend Payout Ratio and Return on Equity appear as outputs of equations that share inputs
- RAG: "or savings so as to spread the risk of lossdivest /dar' vest/ verb to divest oneself of something to get rid of something о The company had divested itself of its US interests.divestiture vdattesttif " — Dictionary of Banking and Finance (Bloomsbury, 2015), p.221

#### Output

**Result:** `0.8826947995103821`
  Computed Retention Ratio = 1 - Dividend Payout Ratio

#### Implicit Constraints (3)

10. **[NEVER_STATED | hard]** Retention Ratio = 1 - Dividend Payout Ratio, so the two ratios must sum to 1.0 by definition.
10. **[NEVER_STATED | soft]** The payout ratio is typically computed using common dividends and net income available to common shareholders, excluding preferred dividends.
10. **[NEVER_STATED | soft]** For the retention ratio to be economically meaningful as an input to the sustainable growth rate formula (g = ROE × b), the firm must have positive net income.

#### Edge Cases (4)

- **When dividend_payout_ratio = 0, retention ratio = 1.0, meaning all earnings are retained (no dividends paid).**
  Visibility: implicit | D_C: 0.4
- **When dividend_payout_ratio = 1.0, retention ratio = 0, meaning all earnings are distributed and no internal growth is funded from retained earnings.**
  Visibility: implicit | D_C: 0.4
- **When dividend_payout_ratio > 1.0, retention ratio becomes negative, indicating the firm is paying dividends in excess of current earnings (drawing on reserves or borrowing).**
  Visibility: implicit | D_C: 0.4
- **When dividend_payout_ratio < 0 (negative earnings with positive dividends), retention ratio exceeds 1.0, which is economically anomalous.**
  Visibility: implicit | D_C: 0.4

#### Overlays (1)

- The payout ratio is typically computed using common dividends and net income available to common shareholders, excluding preferred dividends.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: The payout ratio is typically computed using common dividends and net income available to common shareholders, excluding preferred dividends.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:retention_ratio:01`

Identify required inputs: dividend_payout_ratio.
Action: gather_inputs
Refs: `var:dividend-payout-ratio`

**[applicability_check]** `rs:retention_ratio:02`

Verify the following constraints before computing:
- Retention Ratio = 1 - Dividend Payout Ratio, so the two ratios must sum to 1.0 by definition.
- The payout ratio is typically computed using common dividends and net income available to common shareholders, excluding preferred dividends.
- For the retention ratio to be economically meaningful as an input to the sustainable growth rate formula (g = ROE × b), the firm must have positive net income.
Action: check_constraints

**[computation]** `rs:retention_ratio:03`

Apply the formula: Computed Retention Ratio = 1 - Dividend Payout Ratio.
Action: compute
Refs: `var:retention-ratio`

**[validation]** `rs:retention_ratio:04`

Validate the result against the following edge cases:
- When dividend_payout_ratio = 0, retention ratio = 1.0, meaning all earnings are retained (no dividends paid).
- When dividend_payout_ratio = 1.0, retention ratio = 0, meaning all earnings are distributed and no internal growth is funded from retained earnings.
- When dividend_payout_ratio > 1.0, retention ratio becomes negative, indicating the firm is paying dividends in excess of current earnings (drawing on reserves or borrowing).
- When dividend_payout_ratio < 0 (negative earnings with positive dividends), retention ratio exceeds 1.0, which is economically anomalous.
Action: validate

**[decision]** `rs:retention_ratio:05`

Return the computed result: Computed Retention Ratio = 1 - Dividend Payout Ratio.
Action: return
Refs: `var:retention-ratio`

#### Test Vectors (3)

- `dividend_payout_ratio=0.83` → **0.17** base case with typical values
- `dividend_payout_ratio=0.8` → **0.2** variation with different seed
- `dividend_payout_ratio=0.46` → **0.54** variation 2

#### Textbook References (3)

> "Both can be aims of advertising campaigns.'...a systematic approach to human resource planning can play a significant part in reducing recruitment and retention problems' [Personnel Management]retentions/rrieennnnz plural noun same as retained earningsretiral/II'tarrrrl noun same as retirementretire/nT'tar>/ verb 1."
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.612

> "The difference required to maintain equality between (a) total assets and (b) total liabilities and shareholder's equity is then recorded as retained earnings."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.204

> "Dividends are discretionary cash outlays, and factor- ing them into the combined ratio presents fuller description of total cash requirements.Exhibit 29 displays the calculation of these ratios for a group of property and casualty insurers based on their 2016 financial reports. 100 is considered efficient.Dividends to policyholders (shareholders) ratio Dividends to policyholders (shareholders)/Net premiums earned."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.266

---

### Step 11: Dividend Coverage

`eq:dividend-coverage`

> Computes the dividend coverage ratio, which measures how many times a company's earnings per share can cover its dividends per share, indicating the sustainability and safety margin of dividend payments. The dividend coverage ratio is the reciprocal of the dividend payout ratio: Coverage = EPS/DPS = 1 / (DPS/EPS) = 1 / Payout Ratio.

**Formula:** Coverage = EPS / DPS

**Use case:** Applied in Equity valuation & asset pricing.

**Context:** Computes the dividend coverage ratio, which measures how many times a company's earnings per share can cover its dividends per share, indicating the sustainability and safety margin of dividend payments.

#### Inputs

**`eps_val`** = `862.07` — *var:earnings-per-share*

Definition: Earnings per share (EPS), the net income attributable to common shareholders divided by the weighted average number of common shares outstanding over the measurement period. This is the numerator of the coverage ratio and represents the firm's per-share earning power available to cover dividends.

How used: Earnings per share (EPS), the net income attributable to common shareholders divided by the weighted average number of common shares outstanding over the measurement period. This is the numerator of the coverage ratio and represents the firm's per-share earning power available to cover dividends.

Type: currency | Unit: None | Source: derived_from_convention
Valid range: [-100, 1000]
Edge range: [-1000, -0.01]

- IS NOT `Not dividends per share (DPS)`: Not dividends per share (DPS)
- IS NOT `Not operating income per share or EBITDA per share`: Not operating income per share or EBITDA per share
- IS NOT `Not free cash flow per share`: Not free cash flow per share
- IS NOT `Not forward/estimated EPS (unless specified; typically trailing)`: Not forward/estimated EPS (unless specified; typically trailing)
- IS NOT `not dividends per share`: not dividends per share
- IS NOT `not free cash flow per share`: not free cash flow per share
- IS NOT `not EBITDA per share`: not EBITDA per share
- IS NOT `not diluted EPS (unless specified)`: not diluted EPS (unless specified)
- IS NOT `Not EBIT or EBITDA per share (which exclude different expense categories)`: Not EBIT or EBITDA per share (which exclude different expense categories)
- IS NOT `Not operating earnings per share (which excludes non-operating items)`: Not operating earnings per share (which excludes non-operating items)
- IS NOT `Not dividends per share (which is the cash distribution, not total earnings)`: Not dividends per share (which is the cash distribution, not total earnings)
- IS NOT `Not book value per share (which is a balance sheet measure of equity)`: Not book value per share (which is a balance sheet measure of equity)
- IS NOT `Not operating earnings per share (which may exclude non-recurring items differently)`: Not operating earnings per share (which may exclude non-recurring items differently)
- IS NOT `Not dividends per share (which is the portion of earnings actually distributed)`: Not dividends per share (which is the portion of earnings actually distributed)
- RAG: ", EPoS abbreviation electronic point of sale EPS abbreviation earnings per share e-purse /i: p3is/ noun same as digital walletequal /iikwel// adjective exactly the same Male and female employees have " — Dictionary of Banking and Finance (Bloomsbury, 2015), p.252

**`dps`** = `301.82` — *var:dps*

Definition: Dividends per share (DPS), the total dividends declared and paid per common share over the measurement period (typically one fiscal year or trailing twelve months). This is the denominator of the coverage ratio and represents the cash obligation to shareholders.

How used: Dividends per share (DPS), the total dividends declared and paid per common share over the measurement period (typically one fiscal year or trailing twelve months). This is the denominator of the coverage ratio and represents the cash obligation to shareholders.

Type: currency | Unit: None | Source: contractual
Valid range: [0.01, 500]
Edge range: [0.001, 0.01]

- IS NOT `Not the dividend yield (which is DPS/Price)`: Not the dividend yield (which is DPS/Price)
- IS NOT `Not total dividends paid (this is per share)`: Not total dividends paid (this is per share)
- IS NOT `Not earnings per share`: Not earnings per share
- IS NOT `Not the dividend payout ratio (which is DPS/EPS, the inverse of this function's output)`: Not the dividend payout ratio (which is DPS/EPS, the inverse of this function's output)
- IS NOT `not the dividend yield (which is DPS/Price)`: not the dividend yield (which is DPS/Price)
- IS NOT `not the total dividends paid by the firm`: not the total dividends paid by the firm
- IS NOT `not the dividend payout ratio (which is DPS/EPS, the inverse of this ratio)`: not the dividend payout ratio (which is DPS/EPS, the inverse of this ratio)
- IS NOT `not the expected next-period dividend D1`: not the expected next-period dividend D1
- RAG: "vIdend pe 'fea/ noun an amount of money paid as dividend for each share helddividend warrant /dIvIdend ,wrrent/ noun a cheque which makes payment of a dividend (NOTE: The US term is dividend check.)di" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.222

#### Output

**Result:** `2.856238817838447`
  Coverage = EPS / DPS

#### Implicit Constraints (3)

11. **[NEVER_STATED | hard]** The dividend coverage ratio is the reciprocal of the dividend payout ratio: Coverage = EPS/DPS = 1 / (DPS/EPS) = 1 / Payout Ratio.
11. **[NEVER_STATED | soft]** A coverage ratio above 1.0 indicates earnings exceed dividends (sustainable payout). A ratio below 1.0 indicates the firm is paying out more than it earns, which may be unsustainable unless supported by reserves or debt.
11. **[NEVER_STATED | hard]** Both EPS and DPS should be measured over the same time period (e.g., both trailing twelve months or both for the same fiscal year) for the ratio to be meaningful.

#### Edge Cases (3)

- **If DPS approaches zero, the coverage ratio approaches infinity, indicating trivially high coverage.**
  Visibility: implicit | D_C: 0.4
- **If EPS is negative, the coverage ratio is negative, indicating the firm has a net loss and dividends are entirely uncovered by earnings.**
  Visibility: implicit | D_C: 0.4
- **If EPS equals DPS, coverage equals 1.0, meaning the firm pays out all earnings as dividends with no retained earnings.**
  Visibility: implicit | D_C: 0.4

#### Overlays (1)

- A coverage ratio above 1.0 indicates earnings exceed dividends (sustainable payout). A ratio below 1.0 indicates the firm is paying out more than it earns, which may be unsustainable unless supported by reserves or debt.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: A coverage ratio above 1.0 indicates earnings exceed dividends (sustainable payout). A ratio below 1.0 indicates the firm is paying out more than it earns, which may be unsustainable unless supported ?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:dividend_coverage:01`

Identify required inputs: eps_val, dps.
Action: gather_inputs
Refs: `var:earnings-per-share`, `var:dps`

**[applicability_check]** `rs:dividend_coverage:02`

Verify the following constraints before computing:
- The dividend coverage ratio is the reciprocal of the dividend payout ratio: Coverage = EPS/DPS = 1 / (DPS/EPS) = 1 / Payout Ratio.
- A coverage ratio above 1.0 indicates earnings exceed dividends (sustainable payout). A ratio below 1.0 indicates the firm is paying out more than it earns, which may be unsustainable unless supported by reserves or debt.
- Both EPS and DPS should be measured over the same time period (e.g., both trailing twelve months or both for the same fiscal year) for the ratio to be meaningful.
Action: check_constraints

**[computation]** `rs:dividend_coverage:03`

Apply the formula: Coverage = EPS / DPS.
Action: compute
Refs: `var:dividend-coverage`

**[validation]** `rs:dividend_coverage:04`

Validate the result against the following edge cases:
- If DPS approaches zero, the coverage ratio approaches infinity, indicating trivially high coverage.
- If EPS is negative, the coverage ratio is negative, indicating the firm has a net loss and dividends are entirely uncovered by earnings.
- If EPS equals DPS, coverage equals 1.0, meaning the firm pays out all earnings as dividends with no retained earnings.
Action: validate

**[decision]** `rs:dividend_coverage:05`

Return the computed result: Coverage = EPS / DPS.
Action: return
Refs: `var:dividend-coverage`

#### Test Vectors (3)

- `eps_val=21.97, dps=324.66` → **0.06767079** base case with typical values
- `eps_val=685.45, dps=11.56` → **59.2949827** variation with different seed
- `eps_val=821.53, dps=183.7` → **4.47212847** variation 2

#### Textbook References (3)

> "or savings so as to spread the risk of lossdivest /dar' vest/ verb to divest oneself of something to get rid of something о The company had divested itself of its US interests.divestiture vdattesttif noun the sale of an assetlividend//drvidend noun a percentage of profits paid to shareholders to rai"
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.221

> "Dividends are discretionary cash outlays, and factor- ing them into the combined ratio presents fuller description of total cash requirements.Exhibit 29 displays the calculation of these ratios for a group of property and casualty insurers based on their 2016 financial reports. 100 is considered efficient.Dividends to policyholders (shareholders) ratio Dividends to policyholders (shareholders)/Net premiums earned."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.266

> "reinvestment spending4,4235,3305,598Ratio of cash flow to reinvestment3.893.423.31Cash flow to total debt:Cash generated from operations17,19918,20618,525Current debt (short-term financial liabilities)8,81011,38018,408Current derivative liabilities757381423Long-term debt (long- term financial liabilities)12,39610,3639,008Total debt21,96322,12427,839Ratio of cash flow to total debt78.3%82.3%66.5%Cash flow interest coverage:Cash generated from operations17,19918,20618,525@ CFA Institute."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.409

---

### Step 12: P Over E Ratio

`eq:p-over-e-ratio`

> Computes the Price-to-Earnings (P/E) ratio by dividing the current market price per share by earnings per share, the most widely used relative valuation multiple, reflecting how much investors are willing to pay per dollar of earnings, as extensively discussed in the Encyclopedia of Financial Models. P/E = Price per Share / EPS. The inverse (EPS / Price) is the earnings yield. Per the Encyclopedia of Financial Models, the earnings yield is analogous to the dividend yield and reflects the return investors demand.

**Formula:** P/E ratio

**Use case:** Applied in Corporate finance, valuation & capital budgeting. Feeds into: peg_ratio. During economic recessions, many firms may have low or negative earnings, making P/E ratios unreliable. The Encyclopedia of Financial Models recommends using metrics 'from higher up the income statement' (e.g., price/revenue) under such circumstances.

**Context:** Computes the Price-to-Earnings (P/E) ratio by dividing the current market price per share by earnings per share, the most widely used relative valuation multiple, reflecting how much investors are willing to pay per dollar of earnings, as extensively discussed in the Encyclopedia of Financial Models.

#### Inputs

**`price_per_share`** = `9908.0` — *var:market-price-per-share-2*

Definition: The current market price per share of the common stock, used as the denominator to express the annual dividend as a yield. This is the observed trading price in the secondary market at the time of calculation.

How used: The current market price per share of the common stock, used as the numerator in the P/E ratio. This is the observed secondary market trading price, reflecting the market's collective assessment of the firm's future earnings power, growth prospects, and risk.

Type: price | Unit: None | Source: market_observable
Valid range: [0.01, 1000000]
Edge range: [0.001, 1000000]

- IS NOT `Not book value per share (which is an accounting measure)`: Not book value per share (which is an accounting measure)
- IS NOT `Not intrinsic value per share (which is a model-derived estimate)`: Not intrinsic value per share (which is a model-derived estimate)
- IS NOT `Not the par value or face value of the stock`: Not the par value or face value of the stock
- IS NOT `Not the price at a future date`: Not the price at a future date
- IS NOT `not the intrinsic or fair value per share (which is a model output, not a market observation)`: not the intrinsic or fair value per share (which is a model output, not a market observation)
- IS NOT `not the book value per share (which is an accounting measure)`: not the book value per share (which is an accounting measure)
- IS NOT `not the par value of the stock`: not the par value of the stock
- IS NOT `not the IPO or offering price`: not the IPO or offering price
- IS NOT `Not book value per share (which is the denominator)`: Not book value per share (which is the denominator)
- IS NOT `Not intrinsic value`: Not intrinsic value
- IS NOT `Not enterprise value per share`: Not enterprise value per share
- IS NOT `Not the offering price or IPO price`: Not the offering price or IPO price
- IS NOT `not the intrinsic value per share from a DCF model`: not the intrinsic value per share from a DCF model
- IS NOT `not the book value per share (which is the denominator)`: not the book value per share (which is the denominator)
- IS NOT `not the offering or IPO price`: not the offering or IPO price
- IS NOT `not the enterprise value per share`: not the enterprise value per share
- IS NOT `Not book value per share`: Not book value per share
- IS NOT `Not intrinsic value per share`: Not intrinsic value per share
- IS NOT `Not the earnings figure (which is the denominator)`: Not the earnings figure (which is the denominator)
- IS NOT `not the book value per share`: not the book value per share
- IS NOT `not earnings per share (which is the denominator)`: not earnings per share (which is the denominator)
- IS NOT `Not intrinsic value or fair value per share`: Not intrinsic value or fair value per share
- IS NOT `Not enterprise value`: Not enterprise value
- IS NOT `Not market capitalization (which is price times total shares outstanding)`: Not market capitalization (which is price times total shares outstanding)
- IS NOT `Not intrinsic value or target price`: Not intrinsic value or target price
- IS NOT `Not market capitalization (total equity value)`: Not market capitalization (total equity value)
- RAG: "'3:nIry reIfieu/ noun a ratio between the current market price of a share of stock and the earnings per share (the current dividend it produces), calculated by dividing the market price by the earning" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.547

**`eps`** = `878962.1111111111` — *var:earnings-per-share-2*

Definition: Earnings per share (EPS), computed as net income available to common shareholders divided by the number of common shares outstanding. This may be trailing (last twelve months' actual earnings) or forward (next twelve months' expected earnings). Per the Encyclopedia of Financial Models, the P/E ratio is the inverse of the earnings yield, and 'good stocks having higher P/Es and bad stocks generally having lower P/Es' reflects differences in growth prospects and risk.

How used: Earnings per share (EPS), computed as net income available to common shareholders divided by the number of common shares outstanding. This may be trailing (last twelve months' actual earnings) or forward (next twelve months' expected earnings). Per the Encyclopedia of Financial Models, the P/E ratio is the inverse of the earnings yield, and 'good stocks having higher P/Es and bad stocks generally having lower P/Es' reflects differences in growth prospects and risk.

Type: currency | Unit: None | Source: derived_from_model
Valid range: [0.01, 1000]
Edge range: [-1000, 1000]

- IS NOT `Not revenue per share`: Not revenue per share
- IS NOT `Not EBITDA per share`: Not EBITDA per share
- IS NOT `Not cash flow per share`: Not cash flow per share
- IS NOT `Not book value per share (which is used in P/B ratio)`: Not book value per share (which is used in P/B ratio)
- IS NOT `Not dividend per share (which is used in dividend yield)`: Not dividend per share (which is used in dividend yield)
- IS NOT `not dividends per share (EPS includes retained earnings not distributed)`: not dividends per share (EPS includes retained earnings not distributed)
- IS NOT `not EBITDA per share`: not EBITDA per share
- IS NOT `not free cash flow per share`: not free cash flow per share
- IS NOT `not book value per share (EPS is a flow measure; BVPS is a stock measure)`: not book value per share (EPS is a flow measure; BVPS is a stock measure)
- IS NOT `not operating earnings per share (unless specifically using operating EPS)`: not operating earnings per share (unless specifically using operating EPS)
- IS NOT `Not dividends per share (which is the cash payout, not total earnings)`: Not dividends per share (which is the cash payout, not total earnings)
- IS NOT `Not EBIT or EBITDA per share`: Not EBIT or EBITDA per share
- IS NOT `Not book value per share (which is a balance sheet measure)`: Not book value per share (which is a balance sheet measure)
- IS NOT `Not EBIT or EBITDA per share (which are pre-interest/pre-tax measures)`: Not EBIT or EBITDA per share (which are pre-interest/pre-tax measures)
- IS NOT `Not dividends per share (which is the distributed portion of earnings)`: Not dividends per share (which is the distributed portion of earnings)
- IS NOT `Not operating EPS (which may exclude certain items)`: Not operating EPS (which may exclude certain items)
- CONFUSABLE WITH `var:dividend-payout-ratio`: earnings per share and Dividend Payout Ratio appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:residual-income`: earnings per share and residual income appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:return-on-equity`: earnings per share and Return on Equity appear as outputs of equations that share inputs
- RAG: "Abbreviation EPSearnings projection /'::ΙInz pre ,dzekfen noun a forecast of earnings per shareearnings-related contributions /,3:nIry ri,lettid konttr'bju:[(eenz plural noun contributions to social security which rise as the employee's earnings riseearnings-related pension /,3:nInz r1,lerddd 'penfe" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.235

#### Output

**Result:** `0.011272385777215274`
  P/E ratio

#### Implicit Constraints (4)

12. **[NEVER_STATED | hard]** P/E = Price per Share / EPS. The inverse (EPS / Price) is the earnings yield. Per the Encyclopedia of Financial Models, the earnings yield is analogous to the dividend yield and reflects the return investors demand.
12. **[NEVER_STATED | soft]** P/E ratios are conventionally not reported or are reported as N/A when EPS is zero or negative, because negative P/E ratios are not meaningful for relative valuation comparisons. Per the Encyclopedia of Financial Models: 'If the denominator is close to zero, or negative, then the valuation multiple may be very large or negative.'
12. **[NEVER_STATED | soft]** The P/E ratio can be trailing (using last 12 months' actual EPS) or forward (using next 12 months' consensus expected EPS). The distinction is critical for comparability across firms, especially when calendarization is needed for firms with different fiscal year ends.
12. **[NEVER_STATED | soft]** During economic recessions, many firms may have low or negative earnings, making P/E ratios unreliable. The Encyclopedia of Financial Models recommends using metrics 'from higher up the income statement' (e.g., price/revenue) under such circumstances.

#### Edge Cases (4)

- **If EPS is zero, division by zero occurs.**
  Visibility: implicit | D_C: 0.4
- **If EPS is very small but positive (e.g., $0.01), the P/E ratio becomes extremely large (e.g., 1000x for a $10 stock), which may be misleading.**
  Visibility: implicit | D_C: 0.4
- **If EPS is negative, the P/E ratio is negative, which is conventionally not meaningful and typically excluded from peer comparisons.**
  Visibility: implicit | D_C: 0.4
- **High P/E ratios (e.g., >50) may indicate high growth expectations or speculative pricing; low P/E ratios (e.g., <10) may indicate value stocks or firms with declining prospects.**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- P/E ratios are conventionally not reported or are reported as N/A when EPS is zero or negative, because negative P/E ratios are not meaningful for relative valuation comparisons. Per the Encyclopedia of Financial Models: 'If the denominator is close to zero, or negative, then the valuation multiple may be very large or negative.'
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: P/E ratios are conventionally not reported or are reported as N/A when EPS is zero or negative, because negative P/E ratios are not meaningful for relative valuation comparisons. Per the Encyclopedia ?*
- The P/E ratio can be trailing (using last 12 months' actual EPS) or forward (using next 12 months' consensus expected EPS). The distinction is critical for comparability across firms, especially when calendarization is needed for firms with different fiscal year ends.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: The P/E ratio can be trailing (using last 12 months' actual EPS) or forward (using next 12 months' consensus expected EPS). The distinction is critical for comparability across firms, especially when ?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:p_over_e_ratio:01`

Identify required inputs: price_per_share, eps.
Action: gather_inputs
Refs: `var:market-price-per-share-2`, `var:earnings-per-share-2`

**[applicability_check]** `rs:p_over_e_ratio:02`

Verify the following constraints before computing:
- P/E = Price per Share / EPS. The inverse (EPS / Price) is the earnings yield. Per the Encyclopedia of Financial Models, the earnings yield is analogous to the dividend yield and reflects the return investors demand.
- P/E ratios are conventionally not reported or are reported as N/A when EPS is zero or negative, because negative P/E ratios are not meaningful for relative valuation comparisons. Per the Encyclopedia of Financial Models: 'If the denominator is close to zero, or negative, then the valuation multiple may be very large or negative.'
- The P/E ratio can be trailing (using last 12 months' actual EPS) or forward (using next 12 months' consensus expected EPS). The distinction is critical for comparability across firms, especially when calendarization is needed for firms with different fiscal year ends.
- During economic recessions, many firms may have low or negative earnings, making P/E ratios unreliable. The Encyclopedia of Financial Models recommends using metrics 'from higher up the income statement' (e.g., price/revenue) under such circumstances.
Action: check_constraints

**[computation]** `rs:p_over_e_ratio:03`

Apply the formula: P/E ratio.
Action: compute
Refs: `var:p-e-ratio`

**[validation]** `rs:p_over_e_ratio:04`

Validate the result against the following edge cases:
- If EPS is zero, division by zero occurs.
- If EPS is very small but positive (e.g., $0.01), the P/E ratio becomes extremely large (e.g., 1000x for a $10 stock), which may be misleading.
- If EPS is negative, the P/E ratio is negative, which is conventionally not meaningful and typically excluded from peer comparisons.
- High P/E ratios (e.g., >50) may indicate high growth expectations or speculative pricing; low P/E ratios (e.g., <10) may indicate value stocks or firms with declining prospects.
Action: validate

**[decision]** `rs:p_over_e_ratio:05`

Return the computed result: P/E ratio.
Action: return
Refs: `var:p-e-ratio`

#### Test Vectors (3)

- `price_per_share=4880.29, eps=272.6` → **17.90275128** base case with typical values
- `price_per_share=6762.67, eps=919.72` → **7.35296612** variation with different seed
- `price_per_share=4191.68, eps=899.74` → **4.65876809** variation 2

#### Textbook References (3)

> "'3:nIry reIfieu/ noun a ratio between the current market price of a share of stock and the earnings per share (the current dividend it produces), calculated by dividing the market price by the earnings per share о These shares sell at a P/E ratio of 7 Also called P/E ratio."
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.547

> "10 for each hour worked the earnings per share the dividend received for each share the average sales per representative the average sales achieved by one representative'...a 100,000 square-foot warehouse generates $600 in sales per square foot of space' [Duns Business Month]PER abbreviation price/earnings ratioper annum /'per 'ænem/ adverb in a year о What is their turnover per annum?"
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.525

> "The ratios over 1.0 and the trend indicate that earnings are supported by cash flow."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.418

---

### Step 13: Forward P Over E

`eq:forward-p-over-e`

> Computes the forward price-to-earnings ratio by dividing the current stock price by the estimated next-12-month earnings per share, a widely used relative valuation metric that reflects market expectations of future profitability as described in the CFA curriculum's discussion of P/E ratios and their relationship to the Gordon Growth Model. Per CFA curriculum Equation 24, the forward P/E can be decomposed as: P/E(t+1) = (D(t+1)/E(t+1)) / (r - g), linking it to the dividend payout ratio, required return, and growth rate under the Gordon Growth Model.

**Formula:** Forward P/E ratio

**Use case:** Applied in Equity valuation & asset pricing.

**Context:** Computes the forward price-to-earnings ratio by dividing the current stock price by the estimated next-12-month earnings per share, a widely used relative valuation metric that reflects market expectations of future profitability as described in the CFA curriculum's discussion of P/E ratios and their relationship to the Gordon Growth Model.

#### Inputs

**`price`** = `4430.26` — *var:market-price*

Definition: The selling price per unit of the product or service. This is the revenue received for each unit sold and forms part of the contribution margin per unit (price minus variable cost per unit) in the denominator of the break-even formula.

How used: The current observed market price per share of the stock (P0). This is the numerator of the forward P/E ratio and represents the market's current valuation of one share of the company's equity.

Type: price | Unit: None | Source: market_observable
Valid range: [0.01, 1000000000]
Edge range: [0.001, 1000000000000]

- IS NOT `not total revenue (which is price × quantity)`: not total revenue (which is price × quantity)
- IS NOT `not contribution margin per unit (which is price minus variable cost)`: not contribution margin per unit (which is price minus variable cost)
- IS NOT `not average revenue (unless the firm is a price taker)`: not average revenue (unless the firm is a price taker)
- IS NOT `not marginal revenue in imperfect competition`: not marginal revenue in imperfect competition
- IS NOT `Not the total revenue (which is price times quantity)`: Not the total revenue (which is price times quantity)
- IS NOT `Not the variable cost per unit`: Not the variable cost per unit
- IS NOT `Not the contribution margin per unit (which is price minus variable cost)`: Not the contribution margin per unit (which is price minus variable cost)
- IS NOT `Not the average revenue across multiple products`: Not the average revenue across multiple products
- IS NOT `not the face value (which is the maturity payment)`: not the face value (which is the maturity payment)
- IS NOT `not the dirty price of a coupon bond (T-bills have no coupons)`: not the dirty price of a coupon bond (T-bills have no coupons)
- IS NOT `not the discount yield itself`: not the discount yield itself
- IS NOT `not the dollar discount (which is F - P)`: not the dollar discount (which is F - P)
- IS NOT `not the face value (which is the maturity redemption amount)`: not the face value (which is the maturity redemption amount)
- IS NOT `not the discount yield itself (which is the output)`: not the discount yield itself (which is the output)
- IS NOT `not the money market yield price basis (which uses price in the denominator)`: not the money market yield price basis (which uses price in the denominator)
- IS NOT `not the clean price of a coupon bond`: not the clean price of a coupon bond
- IS NOT `Not the face/par value of the bond (which is the notional amount, typically 100 or 1000)`: Not the face/par value of the bond (which is the notional amount, typically 100 or 1000)
- IS NOT `Not the yield to maturity (which is the discount rate equating price to cash flows)`: Not the yield to maturity (which is the discount rate equating price to cash flows)
- IS NOT `Not the accrued interest alone`: Not the accrued interest alone
- IS NOT `Not the par value or face value of the bond`: Not the par value or face value of the bond
- IS NOT `Not the yield to maturity`: Not the yield to maturity
- IS NOT `Not the present value of a single cash flow`: Not the present value of a single cash flow
- IS NOT `Not a discount factor`: Not a discount factor
- IS NOT `not the bid or ask price specifically (it is a representative price for the period)`: not the bid or ask price specifically (it is a representative price for the period)
- IS NOT `not the market capitalization (which is price × total shares outstanding)`: not the market capitalization (which is price × total shares outstanding)
- IS NOT `not the notional value of a derivative contract`: not the notional value of a derivative contract
- IS NOT `not the arrival price or execution price in TCA context`: not the arrival price or execution price in TCA context
- IS NOT `not the bid-ask midpoint specifically (though it could be used as such)`: not the bid-ask midpoint specifically (though it could be used as such)
- IS NOT `not the dollar volume itself (which is the output of this function)`: not the dollar volume itself (which is the output of this function)
- IS NOT `Not book value per share (which is the accounting equity value per share)`: Not book value per share (which is the accounting equity value per share)
- IS NOT `Not intrinsic value per share (which is a model-derived fair value)`: Not intrinsic value per share (which is a model-derived fair value)
- IS NOT `Not enterprise value (which includes debt and excludes cash at the firm level)`: Not enterprise value (which includes debt and excludes cash at the firm level)
- IS NOT `Not market capitalization (which is price times total shares outstanding)`: Not market capitalization (which is price times total shares outstanding)
- IS NOT `Not book value per share (which is an accounting measure from the balance sheet)`: Not book value per share (which is an accounting measure from the balance sheet)
- IS NOT `Not intrinsic value or fair value (which are model-derived estimates)`: Not intrinsic value or fair value (which are model-derived estimates)
- IS NOT `Not enterprise value (which includes debt and excludes cash)`: Not enterprise value (which includes debt and excludes cash)
- IS NOT `Not the book value per share`: Not the book value per share
- IS NOT `Not the intrinsic or fair value`: Not the intrinsic or fair value
- IS NOT `Not the enterprise value per share`: Not the enterprise value per share
- IS NOT `Not a historical or average price`: Not a historical or average price
- IS NOT `not the intrinsic value or fair value from a model`: not the intrinsic value or fair value from a model
- IS NOT `not the book value per share`: not the book value per share
- IS NOT `not the enterprise value per share`: not the enterprise value per share
- IS NOT `not a historical price`: not a historical price
- IS NOT `not the face/par value`: not the face/par value
- IS NOT `not the clean price (unless accrued interest is zero)`: not the clean price (unless accrued interest is zero)
- IS NOT `not a yield or rate`: not a yield or rate
- IS NOT `not a discount factor`: not a discount factor
- IS NOT `not the par value or face value`: not the par value or face value
- IS NOT `not the present value computed from the model (which is what we're solving to match)`: not the present value computed from the model (which is what we're solving to match)
- IS NOT `not the clean price if accrued interest is excluded`: not the clean price if accrued interest is excluded
- IS NOT `not the discount margin itself`: not the discount margin itself
- IS NOT `Not the intrinsic or fair value (this is the market price used to back out the implied cost of equity)`: Not the intrinsic or fair value (this is the market price used to back out the implied cost of equity)
- IS NOT `Not the enterprise value or total market capitalization`: Not the enterprise value or total market capitalization
- IS NOT `Not a future expected price`: Not a future expected price
- IS NOT `not the intrinsic or fair value derived from a DDM`: not the intrinsic or fair value derived from a DDM
- IS NOT `not the terminal value or future expected price`: not the terminal value or future expected price
- IS NOT `not the enterprise value`: not the enterprise value
- IS NOT `Not enterprise value per share`: Not enterprise value per share
- IS NOT `Not the offer/ask price specifically (typically the last traded or mid price)`: Not the offer/ask price specifically (typically the last traded or mid price)
- IS NOT `Not market capitalization (which is price times shares outstanding)`: Not market capitalization (which is price times shares outstanding)
- IS NOT `Not book value per share (which is the accounting-based denominator)`: Not book value per share (which is the accounting-based denominator)
- IS NOT `Not intrinsic or fair value per share`: Not intrinsic or fair value per share
- IS NOT `Not market capitalization (which is total equity market value)`: Not market capitalization (which is total equity market value)
- IS NOT `not the call price (which is the redemption amount at the call date)`: not the call price (which is the redemption amount at the call date)
- IS NOT `not the face value`: not the face value
- IS NOT `not the price as a percentage of par (unless face_value is 100)`: not the price as a percentage of par (unless face_value is 100)
- IS NOT `not the clean price if accrued interest is significant and not accounted for separately`: not the clean price if accrued interest is significant and not accounted for separately
- IS NOT `not the face value (par value) of the bond`: not the face value (par value) of the bond
- IS NOT `not the call price`: not the call price
- IS NOT `not the present value of coupons alone`: not the present value of coupons alone
- IS NOT `not the accrued interest`: not the accrued interest
- IS NOT `not the face value (which is the redemption amount at maturity)`: not the face value (which is the redemption amount at maturity)
- IS NOT `not a percentage of par unless face_value is 100`: not a percentage of par unless face_value is 100
- IS NOT `not the clean price if accrued interest is material`: not the clean price if accrued interest is material
- IS NOT `not the face value (par value)`: not the face value (par value)
- IS NOT `not the clean price if accrued interest is excluded (implementation does not adjust for accrued interest)`: not the clean price if accrued interest is excluded (implementation does not adjust for accrued interest)
- RAG: "lower prices, to reduce prices to make items cheaper verb to give a price to a product о We have two used cars for sale, both competitively priced sold at a low price whichpriced at ξ5,000." — Dictionary of Banking and Finance (Bloomsbury, 2015), p.547

**`forward_eps`** = `3249.18` — *var:forward-eps-2*

Definition: The estimated (consensus or analyst-projected) earnings per share for the next 12 months (E(t+1)). This is a forward-looking measure, distinguishing it from trailing EPS. Per the CFA curriculum (Equation 24), the forward P/E ratio uses next-period earnings in the denominator: PV_t / E(t+1).

How used: The estimated (consensus or analyst-projected) earnings per share for the next 12 months (E(t+1)). This is a forward-looking measure, distinguishing it from trailing EPS. Per the CFA curriculum (Equation 24), the forward P/E ratio uses next-period earnings in the denominator: PV_t / E(t+1).

Type: currency | Unit: None | Source: derived_from_model
Valid range: [0.01, 5000]
Edge range: [0.001, 0.01]

- IS NOT `Not trailing twelve-month (TTM) EPS (which is historical)`: Not trailing twelve-month (TTM) EPS (which is historical)
- IS NOT `Not diluted EPS unless specified (though analysts often forecast diluted)`: Not diluted EPS unless specified (though analysts often forecast diluted)
- IS NOT `Not operating earnings or adjusted EPS unless the estimate is on that basis`: Not operating earnings or adjusted EPS unless the estimate is on that basis
- IS NOT `Not dividends per share`: Not dividends per share
- IS NOT `not trailing twelve-month (TTM) EPS`: not trailing twelve-month (TTM) EPS
- IS NOT `not diluted EPS unless specified`: not diluted EPS unless specified
- IS NOT `not dividends per share`: not dividends per share
- IS NOT `not free cash flow per share`: not free cash flow per share
- IS NOT `not EBITDA per share`: not EBITDA per share
- RAG: "500 /ffo:tfu:n faIv 'handred/ plural noun (the 500 largest companies in the USA) the 500 largest companies in the US, as listed annually in Fortune magazineforward /'fowwdd/ adjective in advance or to" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.302

#### Output

**Result:** `1.3635009448537787`
  Forward P/E ratio

#### Implicit Constraints (3)

13. **[NEVER_STATED | hard]** The forward P/E ratio is the reciprocal of the forward earnings yield (E/P). Per the Encyclopedia of Financial Models, the earnings yield is the modern substitute for dividend yield in valuation, and P/E is its inverse.
13. **[NEVER_STATED | soft]** Per CFA curriculum Equation 24, the forward P/E can be decomposed as: P/E(t+1) = (D(t+1)/E(t+1)) / (r - g), linking it to the dividend payout ratio, required return, and growth rate under the Gordon Growth Model.
13. **[NEVER_STATED | hard]** Forward EPS must be a positive estimate for the ratio to be economically interpretable. Firms with negative expected earnings are typically excluded from P/E-based analysis.

#### Edge Cases (3)

- **If forward_eps approaches zero from above, the P/E ratio approaches infinity, indicating the market is paying an extremely high multiple for negligible earnings.**
  Visibility: implicit | D_C: 0.4
- **Very high P/E ratios (e.g., >100) may indicate high growth expectations or near-zero earnings rather than overvaluation.**
  Visibility: implicit | D_C: 0.4
- **If price is very low relative to forward_eps, the P/E ratio is low, potentially indicating a value stock or market pessimism.**
  Visibility: implicit | D_C: 0.4

#### Overlays (1)

- The forward P/E ratio is the reciprocal of the forward earnings yield (E/P). Per the Encyclopedia of Financial Models, the earnings yield is the modern substitute for dividend yield in valuation, and P/E is its inverse.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: The forward P/E ratio is the reciprocal of the forward earnings yield (E/P). Per the Encyclopedia of Financial Models, the earnings yield is the modern substitute for dividend yield in valuation, and ?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:forward_p_over_e:01`

Identify required inputs: price, forward_eps.
Action: gather_inputs
Refs: `var:market-price`, `var:forward-eps-2`

**[applicability_check]** `rs:forward_p_over_e:02`

Verify the following constraints before computing:
- The forward P/E ratio is the reciprocal of the forward earnings yield (E/P). Per the Encyclopedia of Financial Models, the earnings yield is the modern substitute for dividend yield in valuation, and P/E is its inverse.
- Per CFA curriculum Equation 24, the forward P/E can be decomposed as: P/E(t+1) = (D(t+1)/E(t+1)) / (r - g), linking it to the dividend payout ratio, required return, and growth rate under the Gordon Growth Model.
- Forward EPS must be a positive estimate for the ratio to be economically interpretable. Firms with negative expected earnings are typically excluded from P/E-based analysis.
Action: check_constraints

**[computation]** `rs:forward_p_over_e:03`

Apply the formula: Forward P/E ratio.
Action: compute
Refs: `var:forward-p-over-e`

**[validation]** `rs:forward_p_over_e:04`

Validate the result against the following edge cases:
- If forward_eps approaches zero from above, the P/E ratio approaches infinity, indicating the market is paying an extremely high multiple for negligible earnings.
- Very high P/E ratios (e.g., >100) may indicate high growth expectations or near-zero earnings rather than overvaluation.
- If price is very low relative to forward_eps, the P/E ratio is low, potentially indicating a value stock or market pessimism.
Action: validate

**[decision]** `rs:forward_p_over_e:05`

Return the computed result: Forward P/E ratio.
Action: return
Refs: `var:forward-p-over-e`

#### Test Vectors (3)

- `price=8595.69, forward_eps=1811.57` → **4.74488427** base case with typical values
- `price=3880.29, forward_eps=922.39` → **4.20677804** variation with different seed
- `price=2078.86, forward_eps=454.54` → **4.57354688** variation 2

#### Textbook References (3)

> "'3:nIry reIfieu/ noun a ratio between the current market price of a share of stock and the earnings per share (the current dividend it produces), calculated by dividing the market price by the earnings per share о These shares sell at a P/E ratio of 7 Also called P/E ratio."
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.547

> "Not for distribution.Forward Rate Calculations263As should be clear from this expression, the absolute number of swap points will be closely related to the term of the forward contract (i.e,, approximately proportional to r actual/360). This can also be calculated using the previous formula for swappoints:Fna-Sya (pa(7/ 1.6555 (0.0300-0.0200 [3 [360 0.0014.0.0200@ CFA Institute."
> — *2025 CFA© Program Curriculum Level I Volume 2 - ECONOMICS*, p.269

> "Continuing the previous example, the three-month forward rate for USD/EUR can be represented as follows:1.15885 0,00809(1.16694)+0.698%.1.15885This shows that either the forward rate or the forward points can be used to calculate the percentage discount (or premium) in the forward market-in this case, +0.698 percent rounding to three decimal places."
> — *2025 CFA© Program Curriculum Level I Volume 2 - ECONOMICS*, p.266

---

### Step 14: Financial Leverage

`eq:financial-leverage`

> Computes the Degree of Financial Leverage (DFL) as the ratio of the percentage change in earnings per share (EPS) to the percentage change in earnings before interest and taxes (EBIT), measuring the sensitivity of EPS to changes in operating income due to the firm's fixed financial obligations. DFL > 1 when the firm has debt (fixed interest charges amplify EBIT changes into larger EPS changes). DFL = 1 for an all-equity firm with no fixed financial charges.

**Formula:** Degree of financial leverage

**Use case:** Applied in Corporate finance, valuation & capital budgeting. Feeds into: combined_leverage.

**Context:** Computes the Degree of Financial Leverage (DFL) as the ratio of the percentage change in earnings per share (EPS) to the percentage change in earnings before interest and taxes (EBIT), measuring the sensitivity of EPS to changes in operating income due to the firm's fixed financial obligations.

#### Inputs

**`pct_delta_eps`** = `0.2261` — *var:percentage-change-in-eps*

Definition: The percentage change in Earnings Per Share (EPS) over the same period as pct_delta_ebit, expressed as a decimal (e.g., 0.20 for a 20% increase). EPS is net income available to common shareholders divided by the number of common shares outstanding. This is the numerator in the DFL formula and captures the amplified effect of operating income changes on shareholder earnings due to fixed financial charges (interest).

How used: The percentage change in Earnings Per Share (EPS) over the same period as pct_delta_ebit, expressed as a decimal (e.g., 0.20 for a 20% increase). EPS is net income available to common shareholders divided by the number of common shares outstanding. This is the numerator in the DFL formula and captures the amplified effect of operating income changes on shareholder earnings due to fixed financial charges (interest).

Type: rate | Unit: None | Source: derived_from_model
Valid range: [-10, 50]
Edge range: [-100, 100]

- IS NOT `not the absolute change in EPS`: not the absolute change in EPS
- IS NOT `not the percentage change in net income (unless shares outstanding are constant)`: not the percentage change in net income (unless shares outstanding are constant)
- IS NOT `not the percentage change in EBIT`: not the percentage change in EBIT
- IS NOT `not EPS itself`: not EPS itself
- IS NOT `Not the absolute change in EPS (which is in currency per share)`: Not the absolute change in EPS (which is in currency per share)
- IS NOT `Not the percentage change in net income (unless share count is constant)`: Not the percentage change in net income (unless share count is constant)
- IS NOT `Not the percentage change in dividends per share`: Not the percentage change in dividends per share
- IS NOT `Not the percentage change in EBIT`: Not the percentage change in EBIT
- RAG: "asset.When the underlying asset price rises by unit, from 18 to 19, the option price rises from 3.3659 to approximately (3.3659+0.997)) or 4.3629." — Exotic Derivatives and Risk, p.109

**`pct_delta_ebit`** = `0.4687` — *var:percentage-change-in-ebit*

Definition: The percentage change in Earnings Before Interest and Taxes (EBIT) over a given period, expressed as a decimal (e.g., 0.10 for a 10% increase). EBIT is the firm's operating income before deducting interest expense and income taxes, as defined in the Encyclopedia of Financial Models. This is the denominator in the DFL formula and represents the change in operating earnings that drives the leveraged change in EPS.

How used: The percentage change in Earnings Before Interest and Taxes (EBIT) over a given period, expressed as a decimal (e.g., 0.10 for a 10% increase). EBIT is the firm's operating income before deducting interest expense and income taxes, as defined in the Encyclopedia of Financial Models. This is the denominator in the DFL formula and represents the change in operating earnings that drives the leveraged change in EPS.

Type: rate | Unit: None | Source: derived_from_model
Valid range: [-0.99, 10]
Edge range: [-0.999, 50]

- IS NOT `not the absolute change in EBIT (which is a currency amount)`: not the absolute change in EBIT (which is a currency amount)
- IS NOT `not the percentage change in revenue (which is the input to operating leverage)`: not the percentage change in revenue (which is the input to operating leverage)
- IS NOT `not the percentage change in net income (which reflects both operating and financial leverage)`: not the percentage change in net income (which reflects both operating and financial leverage)
- IS NOT `not EBIT itself`: not EBIT itself
- IS NOT `Not the absolute change in EBIT (which is in currency units)`: Not the absolute change in EBIT (which is in currency units)
- IS NOT `Not the percentage change in revenue/sales`: Not the percentage change in revenue/sales
- IS NOT `Not the percentage change in EBITDA (which adds back depreciation and amortization)`: Not the percentage change in EBITDA (which adds back depreciation and amortization)
- IS NOT `Not the percentage change in net income`: Not the percentage change in net income
- RAG: ".n337 bI fo: introst tæksiz dI ppr::fee((e)) end a,mo:tateer((e)n/ plural noun the earnings generated by a business's fundamental operating performance, frequently used in accounting ratios for compar" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.234

#### Output

**Result:** `0.4823981224663964`
  Degree of financial leverage

#### Implicit Constraints (4)

14. **[NEVER_STATED | soft]** DFL > 1 when the firm has debt (fixed interest charges amplify EBIT changes into larger EPS changes). DFL = 1 for an all-equity firm with no fixed financial charges.
14. **[NEVER_STATED | hard]** Both percentage changes must be measured over the same time period and from the same base level for the ratio to be meaningful.
14. **[NEVER_STATED | soft]** The DFL formula assumes the firm has positive EBIT and positive EPS in the base period; otherwise the percentage changes and their ratio may be economically meaningless.
14. **[NEVER_STATED | soft]** An alternative point-estimate DFL formula is EBIT / (EBIT - Interest), which avoids needing actual percentage changes. This function uses the empirical ratio approach instead.

#### Edge Cases (4)

- **If pct_delta_ebit = 0, division by zero occurs.**
  Visibility: implicit | D_C: 0.4
- **If pct_delta_eps = 0 while pct_delta_ebit ≠ 0, DFL = 0, which is unusual and may indicate offsetting effects.**
  Visibility: implicit | D_C: 0.4
- **If both are negative, DFL is positive (leverage amplifies declines symmetrically).**
  Visibility: implicit | D_C: 0.4
- **If signs differ, DFL is negative, which can occur near the financial break-even point where EBIT barely covers interest.**
  Visibility: implicit | D_C: 0.4

#### Overlays (1)

- Both percentage changes must be measured over the same time period and from the same base level for the ratio to be meaningful.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: Both percentage changes must be measured over the same time period and from the same base level for the ratio to be meaningful.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:financial_leverage:01`

Identify required inputs: pct_delta_eps, pct_delta_ebit.
Action: gather_inputs
Refs: `var:percentage-change-in-eps`, `var:percentage-change-in-ebit`

**[applicability_check]** `rs:financial_leverage:02`

Verify the following constraints before computing:
- DFL > 1 when the firm has debt (fixed interest charges amplify EBIT changes into larger EPS changes). DFL = 1 for an all-equity firm with no fixed financial charges.
- Both percentage changes must be measured over the same time period and from the same base level for the ratio to be meaningful.
- The DFL formula assumes the firm has positive EBIT and positive EPS in the base period; otherwise the percentage changes and their ratio may be economically meaningless.
- An alternative point-estimate DFL formula is EBIT / (EBIT - Interest), which avoids needing actual percentage changes. This function uses the empirical ratio approach instead.
Action: check_constraints

**[computation]** `rs:financial_leverage:03`

Apply the formula: Degree of financial leverage.
Action: compute
Refs: `var:financial-leverage`

**[validation]** `rs:financial_leverage:04`

Validate the result against the following edge cases:
- If pct_delta_ebit = 0, division by zero occurs.
- If pct_delta_eps = 0 while pct_delta_ebit ≠ 0, DFL = 0, which is unusual and may indicate offsetting effects.
- If both are negative, DFL is positive (leverage amplifies declines symmetrically).
- If signs differ, DFL is negative, which can occur near the financial break-even point where EBIT barely covers interest.
Action: validate

**[decision]** `rs:financial_leverage:05`

Return the computed result: Degree of financial leverage.
Action: return
Refs: `var:financial-leverage`

#### Test Vectors (3)

- `pct_delta_eps=0.2014, pct_delta_ebit=0.3645` → **0.55253772** base case with typical values
- `pct_delta_eps=0.2343, pct_delta_ebit=0.086` → **2.7244186** variation with different seed
- `pct_delta_eps=0.0103, pct_delta_ebit=0.3387` → **0.03041039** variation 2

#### Textbook References (3)

> "He knows that one short- coming of financial leverage as capital structure metric is that it says nothing about the nature, or riskiness, of the different financing instruments used by company. financial leverage was rather stable over the last three years, which does not completely satisfy the analyst's curiosity regarding Nestlé's financing strategies."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.394

> "; if the company's trading slows down, the effect of high fixed-interest charges is to increase the rale of slowdown.leveraged /'li:vrrd3/ adjective borrowing relatively large sums of money in order to finance assetsleveraged buyout //liveerddd 'baraut/, leveraged takeover //li:veridd 'teikauve/ noun an act of buying all the shares in a company by borrowing money against the security of the shares to be bought."
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.414

> "All rights are solely and exclusively licensed by the Publisher, whether the whole or part of the material is concerned, specifically the rights of translation, reprinting, reuse of illustrations, recitation, broadcasting, reproduction on microfilms or in any other physical way, and transmission or information storage and retrieval, electronic adaptation, computer software, or by similar or dissimilar methodology now known or hereafter developed."
> — *Financial Math for Business and Economics*, p.3

---

### Step 15: Abnormal Earnings Growth

`eq:abnormal-earnings-growth`

> Computes the intrinsic stock price using the Ohlson-Juettner abnormal earnings growth model, where the price equals the capitalized value of next-period expected earnings (EPS₁/r) plus the present value of all future abnormal earnings growth beyond the normal earnings trajectory. required_return must be strictly positive to avoid division by zero in eps_next / required_return.

**Formula:** Intrinsic price P_0 = capitalized next earnings + PV abnormal earnings growth

**Use case:** Applied in Equity valuation & asset pricing. If eps_next is negative, the capitalized earnings term is negative, and the model may produce a negative intrinsic price unless abnormal_growth_pv is sufficiently large and positive. This is economically questionable for equity with limited liability.

**Context:** Computes the intrinsic stock price using the Ohlson-Juettner abnormal earnings growth model, where the price equals the capitalized value of next-period expected earnings (EPS₁/r) plus the present value of all future abnormal earnings growth beyond the normal earnings trajectory.

#### Inputs

**`eps_next`** = `473.75` — *var:forward-eps*

Definition: The expected earnings per share for the next period (EPS₁), representing the consensus or analyst forecast of the firm's net income per share one period ahead. This is the numerator in the capitalized earnings component (EPS₁/r) of the Ohlson-Juettner model. It should reflect fully diluted EPS on a forward-looking basis.

How used: The expected earnings per share for the next period (EPS₁), representing the consensus or analyst forecast of the firm's net income per share one period ahead. This is the numerator in the capitalized earnings component (EPS₁/r) of the Ohlson-Juettner model. It should reflect fully diluted EPS on a forward-looking basis.

Type: price | Unit: None | Source: derived_from_model
Valid range: [-50, 500]
Edge range: [-200, 2000]

- IS NOT `Not trailing (historical) EPS (this is a forward-looking forecast)`: Not trailing (historical) EPS (this is a forward-looking forecast)
- IS NOT `Not diluted EPS unless specifically computed on a diluted basis`: Not diluted EPS unless specifically computed on a diluted basis
- IS NOT `Not operating earnings or EBITDA per share`: Not operating earnings or EBITDA per share
- IS NOT `Not dividends per share`: Not dividends per share
- IS NOT `not trailing (historical) EPS`: not trailing (historical) EPS
- IS NOT `not dividends per share`: not dividends per share
- IS NOT `not free cash flow per share`: not free cash flow per share
- IS NOT `not operating earnings (EBIT) per share`: not operating earnings (EBIT) per share
- IS NOT `not book value per share`: not book value per share
- RAG: ", EPoS abbreviation electronic point of sale EPS abbreviation earnings per share e-purse /i: p3is/ noun same as digital walletequal /iikwel// adjective exactly the same Male and female employees have " — Dictionary of Banking and Finance (Bloomsbury, 2015), p.252

**`required_return`** = `0.2873` — *var:minimum-acceptable-return*

Definition: The required rate of return on equity (cost of equity), used both to capitalize next-period earnings into a no-growth perpetuity value (EPS₁/r) and as the benchmark against which abnormal earnings growth is measured. This is the investors' opportunity cost for bearing the equity risk of this particular firm.

How used: The required rate of return on equity (cost of equity), used both to capitalize next-period earnings into a no-growth perpetuity value (EPS₁/r) and as the benchmark against which abnormal earnings growth is measured. This is the investors' opportunity cost for bearing the equity risk of this particular firm.

Type: rate | Unit: None | Source: derived_from_model
Valid range: [0.01, 0.3]
Edge range: [0.001, 0.5]

- IS NOT `Not WACC (this is equity-only)`: Not WACC (this is equity-only)
- IS NOT `Not the earnings growth rate`: Not the earnings growth rate
- IS NOT `Not the dividend yield`: Not the dividend yield
- IS NOT `Not a risk-free rate (it includes a risk premium)`: Not a risk-free rate (it includes a risk premium)
- IS NOT `not the earnings growth rate`: not the earnings growth rate
- IS NOT `not the dividend yield`: not the dividend yield
- IS NOT `not WACC`: not WACC
- IS NOT `not the risk-free rate alone`: not the risk-free rate alone
- IS NOT `not the expected return implied by the Gordon model (D1/P + g)`: not the expected return implied by the Gordon model (D1/P + g)
- IS NOT `not the mean return of the series (downside deviation uses a fixed threshold, not the sample mean)`: not the mean return of the series (downside deviation uses a fixed threshold, not the sample mean)
- IS NOT `not the risk-free rate unless explicitly set to that value`: not the risk-free rate unless explicitly set to that value
- IS NOT `not the maximum drawdown threshold`: not the maximum drawdown threshold
- IS NOT `not a VaR confidence level`: not a VaR confidence level
- IS NOT `not the risk-free rate (though it could be set equal to it)`: not the risk-free rate (though it could be set equal to it)
- IS NOT `not the mean return of the portfolio`: not the mean return of the portfolio
- IS NOT `not the VaR threshold`: not the VaR threshold
- IS NOT `not the standard deviation or total volatility`: not the standard deviation or total volatility
- IS NOT `not the risk-free rate per se (though it is passed as risk_free to empyrical, it serves as the threshold, not a discounting rate)`: not the risk-free rate per se (though it is passed as risk_free to empyrical, it serves as the threshold, not a discounting rate)
- IS NOT `not an annualized return (must match the periodicity of the returns array)`: not an annualized return (must match the periodicity of the returns array)
- IS NOT `not the expected return of the portfolio`: not the expected return of the portfolio
- IS NOT `not the Sharpe ratio's risk-free rate unless intentionally set equal`: not the Sharpe ratio's risk-free rate unless intentionally set equal
- IS NOT `not the risk-free rate per se (though it can be set equal to the risk-free rate)`: not the risk-free rate per se (though it can be set equal to the risk-free rate)
- IS NOT `not an annualized return unless the input returns are annualized`: not an annualized return unless the input returns are annualized
- IS NOT `not the benchmark return used in information ratio calculations`: not the benchmark return used in information ratio calculations
- IS NOT `not the mean of the return series (unless explicitly set to be)`: not the mean of the return series (unless explicitly set to be)
- IS NOT `not the risk-free rate unless chosen as such`: not the risk-free rate unless chosen as such
- IS NOT `not a confidence level or probability`: not a confidence level or probability
- IS NOT `not a loss threshold in VaR sense`: not a loss threshold in VaR sense
- IS NOT `Not the mean of the returns (unless explicitly set to the mean)`: Not the mean of the returns (unless explicitly set to the mean)
- IS NOT `Not the VaR threshold`: Not the VaR threshold
- IS NOT `Not a confidence level or probability`: Not a confidence level or probability
- IS NOT `Not the risk-free rate unless specifically chosen as such`: Not the risk-free rate unless specifically chosen as such
- IS NOT `Not the risk-free rate used in the Sharpe ratio (though it can coincide numerically)`: Not the risk-free rate used in the Sharpe ratio (though it can coincide numerically)
- IS NOT `Not an annualized return — it must match the periodicity of the returns array`: Not an annualized return — it must match the periodicity of the returns array
- IS NOT `Not the expected return of the portfolio`: Not the expected return of the portfolio
- IS NOT `Not a hurdle rate for project evaluation (IRR context)`: Not a hurdle rate for project evaluation (IRR context)
- IS NOT `not the risk-free rate used in the Sharpe ratio (though it may coincidentally equal it)`: not the risk-free rate used in the Sharpe ratio (though it may coincidentally equal it)
- IS NOT `not the expected portfolio return`: not the expected portfolio return
- IS NOT `not an annualized rate unless the returns series is annualized`: not an annualized rate unless the returns series is annualized
- IS NOT `Not the risk-free rate (though it may coincide)`: Not the risk-free rate (though it may coincide)
- IS NOT `Not an annualized rate — must match the return frequency`: Not an annualized rate — must match the return frequency
- IS NOT `Not the mean return of the portfolio`: Not the mean return of the portfolio
- IS NOT `Not the required_return parameter in the Sortino ratio function (same concept, different parameter name)`: Not the required_return parameter in the Sortino ratio function (same concept, different parameter name)
- IS NOT `not the risk-free rate (though it could be set to that value)`: not the risk-free rate (though it could be set to that value)
- IS NOT `not the mean portfolio return`: not the mean portfolio return
- IS NOT `not a confidence level or probability threshold`: not a confidence level or probability threshold
- RAG: "r+ portfolio.This shows that the required return must cover at least the costs necessary for constructing the replicating portfolio plus the risk-free rate." — Exotic Derivatives and Risk, p.119

**`abnormal_growth_pv`** = `76.47` — *var:present-value-of-abnormal-earnings-growth*

Definition: The present value (as of time 0) of all future abnormal earnings growth, where abnormal earnings growth is the increment in earnings beyond what would be expected if earnings grew at the required rate of return. In the Ohlson-Juettner framework, this captures the value created by earnings growth that exceeds the cost of equity. This is a pre-computed aggregate present value, not a per-period figure.

How used: The present value (as of time 0) of all future abnormal earnings growth, where abnormal earnings growth is the increment in earnings beyond what would be expected if earnings grew at the required rate of return. In the Ohlson-Juettner framework, this captures the value created by earnings growth that exceeds the cost of equity. This is a pre-computed aggregate present value, not a per-period figure.

Type: price | Unit: None | Source: derived_from_model
Valid range: [-500, 5000]
Edge range: [-2000, 50000]

- IS NOT `Not the residual income (which is earnings minus equity charge on book value, not an earnings growth concept)`: Not the residual income (which is earnings minus equity charge on book value, not an earnings growth concept)
- IS NOT `Not the raw abnormal earnings growth for a single period (this is the discounted sum)`: Not the raw abnormal earnings growth for a single period (this is the discounted sum)
- IS NOT `Not the P/E ratio or earnings yield`: Not the P/E ratio or earnings yield
- IS NOT `Not the present value of dividends`: Not the present value of dividends
- IS NOT `not the residual income (which is earnings minus equity charge on book value)`: not the residual income (which is earnings minus equity charge on book value)
- IS NOT `not the total present value of future earnings`: not the total present value of future earnings
- IS NOT `not the earnings growth rate itself`: not the earnings growth rate itself
- IS NOT `not the P/E expansion component`: not the P/E expansion component
- RAG: "s and then to determine outliers." — 2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS, p.319

#### Output

**Result:** `1725.4431987469545`
  Intrinsic price P_0 = capitalized next earnings + PV abnormal earnings growth

#### Implicit Constraints (4)

15. **[NEVER_STATED | hard]** required_return must be strictly positive to avoid division by zero in eps_next / required_return.
15. **[NEVER_STATED | hard]** The model assumes that the capitalized earnings component (EPS₁/r) represents the no-growth perpetuity value of the firm, analogous to a zero-growth P/E of 1/r. The abnormal_growth_pv captures all value from growth above this baseline.
15. **[NEVER_STATED | soft]** If eps_next is negative, the capitalized earnings term is negative, and the model may produce a negative intrinsic price unless abnormal_growth_pv is sufficiently large and positive. This is economically questionable for equity with limited liability.
15. **[NEVER_STATED | soft]** The Ohlson-Juettner model applies to equity valuation and assumes earnings are a meaningful measure of value creation. It is most appropriate for firms with positive, stable earnings.

#### Edge Cases (4)

- **If abnormal_growth_pv = 0, the intrinsic price equals eps_next / required_return, i.e., a no-growth perpetuity valuation.**
  Visibility: implicit | D_C: 0.4
- **If eps_next = 0, the capitalized earnings component is zero and the price equals abnormal_growth_pv alone.**
  Visibility: implicit | D_C: 0.4
- **If required_return approaches 0, the capitalized earnings term approaches infinity.**
  Visibility: implicit | D_C: 0.4
- **If eps_next is negative and abnormal_growth_pv is zero, the model returns a negative price, which is not economically valid for equity.**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- The model assumes that the capitalized earnings component (EPS₁/r) represents the no-growth perpetuity value of the firm, analogous to a zero-growth P/E of 1/r. The abnormal_growth_pv captures all value from growth above this baseline.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: The model assumes that the capitalized earnings component (EPS₁/r) represents the no-growth perpetuity value of the firm, analogous to a zero-growth P/E of 1/r. The abnormal_growth_pv captures all val?*
- The Ohlson-Juettner model applies to equity valuation and assumes earnings are a meaningful measure of value creation. It is most appropriate for firms with positive, stable earnings.
  Type: instrument_scope | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: The Ohlson-Juettner model applies to equity valuation and assumes earnings are a meaningful measure of value creation. It is most appropriate for firms with positive, stable earnings.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:abnormal_earnings_growth:01`

Identify required inputs: eps_next, required_return, abnormal_growth_pv.
Action: gather_inputs
Refs: `var:forward-eps`, `var:minimum-acceptable-return`, `var:present-value-of-abnormal-earnings-growth`

**[applicability_check]** `rs:abnormal_earnings_growth:02`

Verify the following constraints before computing:
- required_return must be strictly positive to avoid division by zero in eps_next / required_return.
- The model assumes that the capitalized earnings component (EPS₁/r) represents the no-growth perpetuity value of the firm, analogous to a zero-growth P/E of 1/r. The abnormal_growth_pv captures all value from growth above this baseline.
- If eps_next is negative, the capitalized earnings term is negative, and the model may produce a negative intrinsic price unless abnormal_growth_pv is sufficiently large and positive. This is economically questionable for equity with limited liability.
- The Ohlson-Juettner model applies to equity valuation and assumes earnings are a meaningful measure of value creation. It is most appropriate for firms with positive, stable earnings.
Action: check_constraints

**[computation]** `rs:abnormal_earnings_growth:03`

Apply the formula: Intrinsic price P_0 = capitalized next earnings + PV abnormal earnings growth.
Action: compute
Refs: `var:abnormal-earnings-growth`

**[validation]** `rs:abnormal_earnings_growth:04`

Validate the result against the following edge cases:
- If abnormal_growth_pv = 0, the intrinsic price equals eps_next / required_return, i.e., a no-growth perpetuity valuation.
- If eps_next = 0, the capitalized earnings component is zero and the price equals abnormal_growth_pv alone.
- If required_return approaches 0, the capitalized earnings term approaches infinity.
- If eps_next is negative and abnormal_growth_pv is zero, the model returns a negative price, which is not economically valid for equity.
Action: validate

**[decision]** `rs:abnormal_earnings_growth:05`

Return the computed result: Intrinsic price P_0 = capitalized next earnings + PV abnormal earnings growth.
Action: return
Refs: `var:abnormal-earnings-growth`

#### Test Vectors (3)

- `eps_next=487.71, required_return=0.08, abnormal_growth_pv=1157.16` → **7253.535** base case with typical values
- `eps_next=79.75, required_return=0.2275, abnormal_growth_pv=1425.04` → **1775.58945055** variation with different seed
- `eps_next=459.98, required_return=0.2772, abnormal_growth_pv=3250.14` → **4909.51950938** variation 2

#### Textbook References (3)

> "Earnings Persistence and Related Measures of Accruals311take Specifically, we15 Descriptions of certain indicators in this section follow Dechow, Ge, and Schrand (2010). A company's normal accruals are modeled as function of economic factors, such as growth in credit sales and the amount of depreciable assets. Growth in credit sales would be expected to result in accounts receivable growth, and depreciable assets would be associated with the amount of depreciation."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.319

> "Discretionary accruals are calculated from the model estimates and then used to screen firms that appear to be managing earnings most aggressively. Earnings Persistence and Related Measures of Accruals311take filings information across all registrants and estimate total accruals as function of a large set of factors that are proxies for discretionary and non-discretionary components..."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.320

> ",38042,56440,3342,5082,4161,999Abay is also concerned with earnings quality, so he intends to calculate Bickchip's fash-flow-base accruals ratio and the ratio of operating cash flow before interest and taxes to operating income."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.415

---

### Step 16: Price To Earnings Ratio

`eq:price-to-earnings-ratio`

> Computes the Price-to-Earnings (P/E) ratio by dividing the current market price per share by earnings per share, the most widely used equity valuation multiple that indicates how much investors are willing to pay per unit of earnings. P/E = Price / EPS. The reciprocal (EPS / Price) is the earnings yield. This function's output feeds directly into the earnings_yield function as 1/P/E and into peg_ratio as P/E divided by earnings growth rate.

**Formula:** P/E ratio

**Use case:** Applied in Equity valuation & asset pricing. Feeds into: peg_ratio, earnings_yield.

**Context:** Computes the Price-to-Earnings (P/E) ratio by dividing the current market price per share by earnings per share, the most widely used equity valuation multiple that indicates how much investors are willing to pay per unit of earnings.

#### Inputs

**`price_per_share`** = `9908.0` — *var:market-price-per-share-2*

Definition: The current market price per share of the common stock, used as the denominator to express the annual dividend as a yield. This is the observed trading price in the secondary market at the time of calculation.

How used: Current market price per share of the company's common equity as observed in the secondary market. This is the numerator of the P/E ratio. Must correspond to the same share class and currency as the EPS figure.

Type: price | Unit: None | Source: market_observable
Valid range: [0.01, 1000000]
Edge range: [0.001, 1000000]

- IS NOT `Not book value per share (which is an accounting measure)`: Not book value per share (which is an accounting measure)
- IS NOT `Not intrinsic value per share (which is a model-derived estimate)`: Not intrinsic value per share (which is a model-derived estimate)
- IS NOT `Not the par value or face value of the stock`: Not the par value or face value of the stock
- IS NOT `Not the price at a future date`: Not the price at a future date
- IS NOT `not the intrinsic or fair value per share (which is a model output, not a market observation)`: not the intrinsic or fair value per share (which is a model output, not a market observation)
- IS NOT `not the book value per share (which is an accounting measure)`: not the book value per share (which is an accounting measure)
- IS NOT `not the par value of the stock`: not the par value of the stock
- IS NOT `not the IPO or offering price`: not the IPO or offering price
- IS NOT `Not book value per share (which is the denominator)`: Not book value per share (which is the denominator)
- IS NOT `Not intrinsic value`: Not intrinsic value
- IS NOT `Not enterprise value per share`: Not enterprise value per share
- IS NOT `Not the offering price or IPO price`: Not the offering price or IPO price
- IS NOT `not the intrinsic value per share from a DCF model`: not the intrinsic value per share from a DCF model
- IS NOT `not the book value per share (which is the denominator)`: not the book value per share (which is the denominator)
- IS NOT `not the offering or IPO price`: not the offering or IPO price
- IS NOT `not the enterprise value per share`: not the enterprise value per share
- IS NOT `Not book value per share`: Not book value per share
- IS NOT `Not intrinsic value per share`: Not intrinsic value per share
- IS NOT `Not the earnings figure (which is the denominator)`: Not the earnings figure (which is the denominator)
- IS NOT `not the book value per share`: not the book value per share
- IS NOT `not earnings per share (which is the denominator)`: not earnings per share (which is the denominator)
- IS NOT `Not intrinsic value or fair value per share`: Not intrinsic value or fair value per share
- IS NOT `Not enterprise value`: Not enterprise value
- IS NOT `Not market capitalization (which is price times total shares outstanding)`: Not market capitalization (which is price times total shares outstanding)
- IS NOT `Not intrinsic value or target price`: Not intrinsic value or target price
- IS NOT `Not market capitalization (total equity value)`: Not market capitalization (total equity value)
- RAG: "'3:nIry reIfieu/ noun a ratio between the current market price of a share of stock and the earnings per share (the current dividend it produces), calculated by dividing the market price by the earning" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.547

**`eps`** = `878962.1111111111` — *var:earnings-per-share-2*

Definition: Earnings per share (EPS), computed as net income available to common shareholders divided by the number of common shares outstanding. This may be trailing (last twelve months' actual earnings) or forward (next twelve months' expected earnings). Per the Encyclopedia of Financial Models, the P/E ratio is the inverse of the earnings yield, and 'good stocks having higher P/Es and bad stocks generally having lower P/Es' reflects differences in growth prospects and risk.

How used: Earnings per share (EPS) of the company, typically net income attributable to common shareholders divided by the weighted average number of diluted common shares outstanding. This is the denominator of the P/E ratio. Can be trailing twelve months (TTM) or forward (consensus analyst estimate). This function feeds into earnings_yield (its reciprocal) and peg_ratio.

Type: currency | Unit: None | Source: derived_from_model
Valid range: [0.01, 1000]
Edge range: [-1000, 1000]

- IS NOT `Not revenue per share`: Not revenue per share
- IS NOT `Not EBITDA per share`: Not EBITDA per share
- IS NOT `Not cash flow per share`: Not cash flow per share
- IS NOT `Not book value per share (which is used in P/B ratio)`: Not book value per share (which is used in P/B ratio)
- IS NOT `Not dividend per share (which is used in dividend yield)`: Not dividend per share (which is used in dividend yield)
- IS NOT `not dividends per share (EPS includes retained earnings not distributed)`: not dividends per share (EPS includes retained earnings not distributed)
- IS NOT `not EBITDA per share`: not EBITDA per share
- IS NOT `not free cash flow per share`: not free cash flow per share
- IS NOT `not book value per share (EPS is a flow measure; BVPS is a stock measure)`: not book value per share (EPS is a flow measure; BVPS is a stock measure)
- IS NOT `not operating earnings per share (unless specifically using operating EPS)`: not operating earnings per share (unless specifically using operating EPS)
- IS NOT `Not dividends per share (which is the cash payout, not total earnings)`: Not dividends per share (which is the cash payout, not total earnings)
- IS NOT `Not EBIT or EBITDA per share`: Not EBIT or EBITDA per share
- IS NOT `Not book value per share (which is a balance sheet measure)`: Not book value per share (which is a balance sheet measure)
- IS NOT `Not EBIT or EBITDA per share (which are pre-interest/pre-tax measures)`: Not EBIT or EBITDA per share (which are pre-interest/pre-tax measures)
- IS NOT `Not dividends per share (which is the distributed portion of earnings)`: Not dividends per share (which is the distributed portion of earnings)
- IS NOT `Not operating EPS (which may exclude certain items)`: Not operating EPS (which may exclude certain items)
- CONFUSABLE WITH `var:dividend-payout-ratio`: earnings per share and Dividend Payout Ratio appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:residual-income`: earnings per share and residual income appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:return-on-equity`: earnings per share and Return on Equity appear as outputs of equations that share inputs
- RAG: "Abbreviation EPSearnings projection /'::ΙInz pre ,dzekfen noun a forecast of earnings per shareearnings-related contributions /,3:nIry ri,lettid konttr'bju:[(eenz plural noun contributions to social security which rise as the employee's earnings riseearnings-related pension /,3:nInz r1,lerddd 'penfe" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.235

#### Output

**Result:** `0.011272385777215274`
  P/E ratio

#### Implicit Constraints (3)

16. **[NEVER_STATED | hard]** P/E = Price / EPS. The reciprocal (EPS / Price) is the earnings yield. This function's output feeds directly into the earnings_yield function as 1/P/E and into peg_ratio as P/E divided by earnings growth rate.
16. **[NEVER_STATED | hard]** Trailing P/E uses historical (TTM) EPS; forward P/E uses consensus forecast EPS. The choice significantly affects the ratio's level and interpretation. EPS and price must be in the same currency.
16. **[NEVER_STATED | soft]** P/E is only economically meaningful when EPS is positive. Negative EPS produces a negative P/E that is conventionally excluded from peer comparisons and valuation screens.

#### Edge Cases (4)

- **If eps is zero, division by zero occurs.**
  Visibility: implicit | D_C: 0.4
- **If eps is negative, P/E is negative and typically not used in relative valuation.**
  Visibility: implicit | D_C: 0.4
- **Very small positive eps produces very large P/E, which may indicate high growth expectations or cyclically depressed earnings.**
  Visibility: implicit | D_C: 0.4
- **If price_per_share is zero (delisted), P/E is zero.**
  Visibility: implicit | D_C: 0.4

#### Overlays (1)

- Trailing P/E uses historical (TTM) EPS; forward P/E uses consensus forecast EPS. The choice significantly affects the ratio's level and interpretation. EPS and price must be in the same currency.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: Trailing P/E uses historical (TTM) EPS; forward P/E uses consensus forecast EPS. The choice significantly affects the ratio's level and interpretation. EPS and price must be in the same currency.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:price_to_earnings_ratio:01`

Identify required inputs: price_per_share, eps.
Action: gather_inputs
Refs: `var:market-price-per-share-2`, `var:earnings-per-share-2`

**[applicability_check]** `rs:price_to_earnings_ratio:02`

Verify the following constraints before computing:
- P/E = Price / EPS. The reciprocal (EPS / Price) is the earnings yield. This function's output feeds directly into the earnings_yield function as 1/P/E and into peg_ratio as P/E divided by earnings growth rate.
- Trailing P/E uses historical (TTM) EPS; forward P/E uses consensus forecast EPS. The choice significantly affects the ratio's level and interpretation. EPS and price must be in the same currency.
- P/E is only economically meaningful when EPS is positive. Negative EPS produces a negative P/E that is conventionally excluded from peer comparisons and valuation screens.
Action: check_constraints

**[computation]** `rs:price_to_earnings_ratio:03`

Apply the formula: P/E ratio.
Action: compute
Refs: `var:price-to-earnings-ratio`

**[validation]** `rs:price_to_earnings_ratio:04`

Validate the result against the following edge cases:
- If eps is zero, division by zero occurs.
- If eps is negative, P/E is negative and typically not used in relative valuation.
- Very small positive eps produces very large P/E, which may indicate high growth expectations or cyclically depressed earnings.
- If price_per_share is zero (delisted), P/E is zero.
Action: validate

**[decision]** `rs:price_to_earnings_ratio:05`

Return the computed result: P/E ratio.
Action: return
Refs: `var:price-to-earnings-ratio`

#### Test Vectors (3)

- `price_per_share=6612.18, eps=224.77` → **29.41753793** base case with typical values
- `price_per_share=8624.85, eps=189.54` → **45.50411523** variation with different seed
- `price_per_share=3473.48, eps=743.25` → **4.67336697** variation 2

#### Textbook References (3)

> "'3:nIry reIfieu/ noun a ratio between the current market price of a share of stock and the earnings per share (the current dividend it produces), calculated by dividing the market price by the earnings per share о These shares sell at a P/E ratio of 7 Also called P/E ratio."
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.547

> "lower prices, to reduce prices to make items cheaper verb to give a price to a product о We have two used cars for sale, both competitively priced sold at a low price whichpriced at ξ5,000."
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.547

> "10 for each hour worked the earnings per share the dividend received for each share the average sales per representative the average sales achieved by one representative'...a 100,000 square-foot warehouse generates $600 in sales per square foot of space' [Duns Business Month]PER abbreviation price/earnings ratioper annum /'per 'ænem/ adverb in a year о What is their turnover per annum?"
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.525

---

### Step 17: Residual Income

`eq:residual-income`

> Computes residual income (RI) for a single period as the net income minus the equity charge (cost of equity multiplied by beginning book value of equity), measuring economic profit above the required return on equity — a core metric in value-based management and the residual income valuation model. RI = NI - (R_e × B_{t-1}). Equivalently, RI = (ROE - R_e) × B_{t-1}, where ROE = NI / B_{t-1}. Positive RI indicates the firm earned more than its cost of equity, creating economic value.

**Formula:** Computed Residual Income RI = Net Income - R_e x Beginning Equity

**Use case:** Applied in Corporate finance, valuation & capital budgeting. Feeds into: residual_income_valuation. Residual income uses accounting (book) values for equity, not market values. This distinguishes it from EVA (Economic Value Added), which may use adjusted book values and NOPAT rather than net income.

**Context:** Computes residual income (RI) for a single period as the net income minus the equity charge (cost of equity multiplied by beginning book value of equity), measuring economic profit above the required return on equity — a core metric in value-based management and the residual income valuation model.

#### Inputs

**`net_income`** = `7910659.0` — *var:ni*

Definition: The borrower's net income for the period, typically gross income minus payroll deductions or, depending on the underwriting convention, take-home pay. This is the starting income figure from which taxes, housing costs, and other debt payments are subtracted to arrive at residual income. It is distinct from net operating income (a property-level metric) and from corporate net income.

How used: Net income for the period, representing total profit after all expenses, taxes, interest, and minority interests have been deducted from revenue. This is the bottom-line accounting profit attributable to common shareholders for the period, as reported on the income statement. In the residual income framework, this is the actual earnings generated on the beginning equity base.

Type: currency | Unit: None | Source: market_observable
Valid range: [0, 1000000000]
Edge range: [0, 1000000000]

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
- RAG: "Iny// plural noun the total earnings of a business after tax and other deductionsnet income 'InkAm/ noun a person's or organisation's income which is left after taking away tax and other deductionsnet interest margin /net 'Intrest ma:d3In/ noun the difference between what a bank receives in interest" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.472

**`cost_of_equity`** = `0.2503` — *var:r-e*

Definition: The required rate of return on equity (R_e) used as the discount rate for both the projected FCFE cash flows and the terminal value. Expressed as a decimal per period (e.g., 0.10 for 10%). Per DCF methodology (Fabozzi, Encyclopedia of Financial Models), this reflects the opportunity cost of equity capital and is often derived from the CAPM or a build-up method.

How used: The required rate of return on equity (R_e), representing the minimum return shareholders expect for bearing the risk of the equity investment. Typically estimated using the CAPM (R_e = R_f + β × ERP) or other asset pricing models. Expressed as a decimal (e.g., 0.10 for 10%). This rate is multiplied by beginning equity to compute the equity charge.

Type: rate | Unit: None | Source: derived_from_model
Valid range: [0.01, 0.5]
Edge range: [0.005, 0.4]

- IS NOT `not the WACC (which blends debt and equity costs; this is equity-only for FCFE)`: not the WACC (which blends debt and equity costs; this is equity-only for FCFE)
- IS NOT `not the dividend yield`: not the dividend yield
- IS NOT `not the cost of debt`: not the cost of debt
- IS NOT `not a continuously compounded rate (discrete compounding via (1+R_e)^t)`: not a continuously compounded rate (discrete compounding via (1+R_e)^t)
- IS NOT `not the WACC (which blends debt and equity costs)`: not the WACC (which blends debt and equity costs)
- IS NOT `not the risk-free rate alone`: not the risk-free rate alone
- IS NOT `Not the weighted average cost of capital (WACC), which blends equity and debt costs`: Not the weighted average cost of capital (WACC), which blends equity and debt costs
- IS NOT `Not the return on equity (ROE), which is the actual realized return (NI / Equity)`: Not the return on equity (ROE), which is the actual realized return (NI / Equity)
- IS NOT `Not the dividend yield, which is only one component of equity return`: Not the dividend yield, which is only one component of equity return
- IS NOT `Not a risk-free rate alone; it includes an equity risk premium`: Not a risk-free rate alone; it includes an equity risk premium
- IS NOT `Not the weighted average cost of capital (WACC), which blends debt and equity costs`: Not the weighted average cost of capital (WACC), which blends debt and equity costs
- IS NOT `Not the return on equity (ROE), which is an achieved/realized ratio of net income to equity`: Not the return on equity (ROE), which is an achieved/realized ratio of net income to equity
- IS NOT `Not the cost of debt, which reflects the required return by debt holders`: Not the cost of debt, which reflects the required return by debt holders
- IS NOT `Not the pre-tax cost of debt (R_d), which is the yield demanded by debt holders`: Not the pre-tax cost of debt (R_d), which is the yield demanded by debt holders
- IS NOT `Not the WACC itself, which is the blended cost of all capital sources`: Not the WACC itself, which is the blended cost of all capital sources
- IS NOT `Not the return on equity (ROE), which is an accounting profitability measure (net income / book equity)`: Not the return on equity (ROE), which is an accounting profitability measure (net income / book equity)
- IS NOT `Not the earnings yield (E/P), which is an accounting-based inverse valuation ratio`: Not the earnings yield (E/P), which is an accounting-based inverse valuation ratio
- IS NOT `Not the pre-tax cost of debt (which is the yield creditors require on the firm's debt)`: Not the pre-tax cost of debt (which is the yield creditors require on the firm's debt)
- IS NOT `Not the dividend yield (which is only one component of equity return in the Gordon growth model)`: Not the dividend yield (which is only one component of equity return in the Gordon growth model)
- IS NOT `Not the WACC itself (which is the blended cost across all capital sources)`: Not the WACC itself (which is the blended cost across all capital sources)
- IS NOT `Not the return on equity (ROE), which is an accounting profitability measure (net income / equity)`: Not the return on equity (ROE), which is an accounting profitability measure (net income / equity)
- RAG: "The cost of equity revolves around the return required by investors to shoulder the inherent risk of investment, including the risk of potential loss." — [Python for Finance Book 5 - Python for Finance Book 5] Quantitative Finance ..., p.149

**`beginning_equity`** = `3517992.0` — *var:beginning-book-value-of-equity*

Definition: The book value of shareholders' equity at the start of the measurement period. This is the accounting equity (total assets minus total liabilities) from the balance sheet at the beginning of the period, used as the capital base upon which the equity charge is computed. In the residual income model, this is often denoted B_{t-1} or BV_0.

How used: The book value of shareholders' equity at the start of the measurement period. This is the accounting equity (total assets minus total liabilities) from the balance sheet at the beginning of the period, used as the capital base upon which the equity charge is computed. In the residual income model, this is often denoted B_{t-1} or BV_0.

Type: currency | Unit: None | Source: derived_from_convention
Valid range: [0, 1000000000000000]
Edge range: [-1000000000000, 1000000000000000]

- IS NOT `Not the market value of equity (market capitalization), which reflects market prices rather than accounting values`: Not the market value of equity (market capitalization), which reflects market prices rather than accounting values
- IS NOT `Not ending equity (which would be after the period's retained earnings)`: Not ending equity (which would be after the period's retained earnings)
- IS NOT `Not total capital (which would include debt)`: Not total capital (which would include debt)
- IS NOT `Not invested capital (which typically includes both equity and debt minus cash)`: Not invested capital (which typically includes both equity and debt minus cash)
- IS NOT `Not the ending book value of equity (which would be after the period's retained earnings)`: Not the ending book value of equity (which would be after the period's retained earnings)
- IS NOT `Not total assets or total capital (which includes debt)`: Not total assets or total capital (which includes debt)
- RAG: ".equilibrium /jikww'lbbriam/ noun the state of balance in the economy where supply equals demand or a country's balance of payments is neither in deficit nor in excessequities /eewwttz// plural noun o" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.252

#### Output

**Result:** `7030105.6024`
  Computed Residual Income RI = Net Income - R_e x Beginning Equity

#### Implicit Constraints (4)

17. **[NEVER_STATED | hard]** RI = NI - (R_e × B_{t-1}). Equivalently, RI = (ROE - R_e) × B_{t-1}, where ROE = NI / B_{t-1}. Positive RI indicates the firm earned more than its cost of equity, creating economic value.
17. **[NEVER_STATED | hard]** Beginning equity and net income must correspond to the same accounting period. The equity charge is computed on the opening balance, not the closing balance.
17. **[NEVER_STATED | soft]** Residual income uses accounting (book) values for equity, not market values. This distinguishes it from EVA (Economic Value Added), which may use adjusted book values and NOPAT rather than net income.
17. **[NEVER_STATED | soft]** This formulation is equity-based residual income. For firm-level economic profit (e.g., EVA), one would use NOPAT and invested capital with WACC instead of net income and equity with cost of equity.

#### Edge Cases (5)

- **If cost_of_equity is 0, the equity charge is 0 and RI equals net_income (no required return on equity).**
  Visibility: implicit | D_C: 0.4
- **If beginning_equity is 0, the equity charge is 0 and RI equals net_income, but ROE is undefined.**
  Visibility: implicit | D_C: 0.4
- **If beginning_equity is negative (deficit equity), the equity charge becomes negative, effectively increasing RI — this may not be economically meaningful.**
  Visibility: implicit | D_C: 0.4
- **If net_income exactly equals the equity charge, RI is 0, indicating the firm earned exactly its cost of equity.**
  Visibility: implicit | D_C: 0.4
- **Negative net_income combined with positive equity charge produces a large negative RI, indicating significant value destruction.**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- Beginning equity and net income must correspond to the same accounting period. The equity charge is computed on the opening balance, not the closing balance.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: Beginning equity and net income must correspond to the same accounting period. The equity charge is computed on the opening balance, not the closing balance.?*
- This formulation is equity-based residual income. For firm-level economic profit (e.g., EVA), one would use NOPAT and invested capital with WACC instead of net income and equity with cost of equity.
  Type: instrument_scope | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: This formulation is equity-based residual income. For firm-level economic profit (e.g., EVA), one would use NOPAT and invested capital with WACC instead of net income and equity with cost of equity.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:residual_income:01`

Identify required inputs: net_income, cost_of_equity, beginning_equity.
Action: gather_inputs
Refs: `var:ni`, `var:r-e`, `var:beginning-book-value-of-equity`

**[applicability_check]** `rs:residual_income:02`

Verify the following constraints before computing:
- RI = NI - (R_e × B_{t-1}). Equivalently, RI = (ROE - R_e) × B_{t-1}, where ROE = NI / B_{t-1}. Positive RI indicates the firm earned more than its cost of equity, creating economic value.
- Beginning equity and net income must correspond to the same accounting period. The equity charge is computed on the opening balance, not the closing balance.
- Residual income uses accounting (book) values for equity, not market values. This distinguishes it from EVA (Economic Value Added), which may use adjusted book values and NOPAT rather than net income.
- This formulation is equity-based residual income. For firm-level economic profit (e.g., EVA), one would use NOPAT and invested capital with WACC instead of net income and equity with cost of equity.
Action: check_constraints

**[computation]** `rs:residual_income:03`

Apply the formula: Computed Residual Income RI = Net Income - R_e x Beginning Equity.
Action: compute
Refs: `var:residual-income`

**[validation]** `rs:residual_income:04`

Validate the result against the following edge cases:
- If cost_of_equity is 0, the equity charge is 0 and RI equals net_income (no required return on equity).
- If beginning_equity is 0, the equity charge is 0 and RI equals net_income, but ROE is undefined.
- If beginning_equity is negative (deficit equity), the equity charge becomes negative, effectively increasing RI — this may not be economically meaningful.
- If net_income exactly equals the equity charge, RI is 0, indicating the firm earned exactly its cost of equity.
- Negative net_income combined with positive equity charge produces a large negative RI, indicating significant value destruction.
Action: validate

**[decision]** `rs:residual_income:05`

Return the computed result: Computed Residual Income RI = Net Income - R_e x Beginning Equity.
Action: return
Refs: `var:residual-income`

#### Test Vectors (3)

- `net_income=1460156.0, cost_of_equity=0.478, beginning_equity=154945.0` → **1386092.29** base case with typical values
- `net_income=4051653.0, cost_of_equity=0.3693, beginning_equity=6040808.0` → **1820782.6056** variation with different seed
- `net_income=1919570.0, cost_of_equity=0.1186, beginning_equity=7328123.0` → **1050454.6122** variation 2

#### Textbook References (1)

> "Iny// plural noun the total earnings of a business after tax and other deductionsnet income 'InkAm/ noun a person's or organisation's income which is left after taking away tax and other deductionsnet interest margin /net 'Intrest ma:d3In/ noun the difference between what a bank receives in interest"
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.472

---

### Step 18: Sustainable Growth Rate

`eq:sustainable-growth-rate`

> Computes the sustainable growth rate (g = ROE × Retention Ratio), representing the maximum rate at which a firm can grow sales, earnings, and dividends using only internally generated equity (retained earnings) while maintaining a constant debt-to-equity ratio and without issuing new equity. Sustainable growth rate g = ROE × b, where b is the retention ratio. This assumes constant ROE, constant capital structure (debt-to-equity ratio), and no new equity issuance.

**Formula:** Computed sustainable growth rate g = ROE x Retention Ratio

**Use case:** Applied in Accounting & financial statement analysis. This formula is a simplified version. The more precise formulation is g = (ROE × b) / (1 − ROE × b), but the simplified version g = ROE × b is standard in CFA curriculum and most textbooks for typical growth rates.

**Context:** Computes the sustainable growth rate (g = ROE × Retention Ratio), representing the maximum rate at which a firm can grow sales, earnings, and dividends using only internally generated equity (retained earnings) while maintaining a constant debt-to-equity ratio and without issuing new equity.

#### Inputs

**`return_on_equity_roe`** = `2.7149520650106496` — *var:return-on-equity*

Definition: Return on equity (ROE), computed as Net Income / Average Shareholders' Equity (or Net Income / Book Value of Shareholders' Equity). Per the Encyclopedia of Financial Models and DuPont decomposition, ROE measures how effectively equity capital generates profit. In the sustainable growth rate formula, ROE represents the rate of return on the equity base that is available for reinvestment.

How used: Return on equity (ROE), computed as Net Income / Average Shareholders' Equity (or Net Income / Book Value of Shareholders' Equity). Per the Encyclopedia of Financial Models and DuPont decomposition, ROE measures how effectively equity capital generates profit. In the sustainable growth rate formula, ROE represents the rate of return on the equity base that is available for reinvestment.

Type: rate | Unit: None | Source: derived_from_model
Valid range: [-1, 1]
Edge range: [-5, 5]

- IS NOT `Not return on assets (ROA), which uses total assets in the denominator`: Not return on assets (ROA), which uses total assets in the denominator
- IS NOT `Not return on invested capital (ROIC), which uses total invested capital`: Not return on invested capital (ROIC), which uses total invested capital
- IS NOT `Not the cost of equity (which is the required return, not the achieved return)`: Not the cost of equity (which is the required return, not the achieved return)
- IS NOT `Not the earnings yield (which is EPS / price)`: Not the earnings yield (which is EPS / price)
- IS NOT `Not earnings per share (which is an absolute amount, not a ratio)`: Not earnings per share (which is an absolute amount, not a ratio)
- CONFUSABLE WITH `var:dividend-payout-ratio`: Return on Equity and Dividend Payout Ratio appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:earnings-per-share-2`: Return on Equity and earnings per share appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:residual-income`: Return on Equity and residual income appear as outputs of equations that share inputs
- RAG: "for distribution.408Learning Module 6Integration of Financial Statement Analysis TechniquesBickchip for 2020 is closest to:A." — 2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS, p.417

**`retention_ratio`** = `0.8826947995103821` — *var:retention-ratio*

Definition: The retention ratio (also called the plowback ratio or earnings retention rate), defined as 1 minus the dividend payout ratio. It represents the fraction of net income retained in the business rather than distributed as dividends. This is the output of the retention_ratio function in this system. In the sustainable growth rate formula, it determines how much of ROE is reinvested to fund growth.

How used: The retention ratio (also called the plowback ratio or earnings retention rate), defined as 1 minus the dividend payout ratio. It represents the fraction of net income retained in the business rather than distributed as dividends. This is the output of the retention_ratio function in this system. In the sustainable growth rate formula, it determines how much of ROE is reinvested to fund growth.

Type: ratio | Unit: None | Source: derived_from_model
Valid range: [0, 1]
Edge range: [-1, 2]

- IS NOT `Not the dividend payout ratio (which is the complement: 1 - retention_ratio)`: Not the dividend payout ratio (which is the complement: 1 - retention_ratio)
- IS NOT `Not the return on equity (ROE)`: Not the return on equity (ROE)
- IS NOT `Not the reinvestment rate used in free cash flow models (which considers capital expenditures)`: Not the reinvestment rate used in free cash flow models (which considers capital expenditures)
- IS NOT `Not the profit margin`: Not the profit margin
- IS NOT `Not the dividend payout ratio (which is 1 minus this value)`: Not the dividend payout ratio (which is 1 minus this value)
- IS NOT `Not the dividend yield (dividends per share / price per share)`: Not the dividend yield (dividends per share / price per share)
- IS NOT `Not ROE itself (which measures profitability, not reinvestment)`: Not ROE itself (which measures profitability, not reinvestment)
- IS NOT `Not the reinvestment rate in a DCF context (which may include debt-financed investment)`: Not the reinvestment rate in a DCF context (which may include debt-financed investment)
- RAG: "or her a fee in advance)retained earnings /rı, teind '3:nIny/ plural noun an amount of profit after tax which a company does not pay out as dividend to the shareholders, but which is kept to be used f" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.612

#### Output

**Result:** `2.3964740687048733`
  Computed sustainable growth rate g = ROE x Retention Ratio

#### Implicit Constraints (4)

18. **[NEVER_STATED | hard]** Sustainable growth rate g = ROE × b, where b is the retention ratio. This assumes constant ROE, constant capital structure (debt-to-equity ratio), and no new equity issuance.
18. **[NEVER_STATED | soft]** The sustainable growth rate formula assumes the firm has positive earnings and a stable dividend policy. If ROE is negative, the 'sustainable growth rate' is negative, indicating the firm is shrinking its equity base.
18. **[NEVER_STATED | soft]** This formula is a simplified version. The more precise formulation is g = (ROE × b) / (1 − ROE × b), but the simplified version g = ROE × b is standard in CFA curriculum and most textbooks for typical growth rates.
18. **[NEVER_STATED | hard]** The retention_ratio parameter is the output of the retention_ratio function (1 − dividend_payout_ratio), establishing a dependency chain in the knowledge graph.

#### Edge Cases (5)

- **When retention_ratio = 0 (100% payout), sustainable growth rate = 0, meaning the firm cannot grow without external financing.**
  Visibility: implicit | D_C: 0.4
- **When retention_ratio = 1 (no dividends), sustainable growth rate = ROE, the maximum internal growth rate.**
  Visibility: implicit | D_C: 0.4
- **When ROE = 0, sustainable growth rate = 0 regardless of retention ratio.**
  Visibility: implicit | D_C: 0.4
- **Negative ROE combined with positive retention ratio produces a negative sustainable growth rate, indicating equity erosion.**
  Visibility: implicit | D_C: 0.4
- **Very high ROE with high retention can produce growth rates that may not be sustainable in practice due to mean reversion of ROE.**
  Visibility: implicit | D_C: 0.4

#### Reasoning Trace (5 steps)

**[precondition]** `rs:sustainable_growth_rate:01`

Identify required inputs: return_on_equity_roe, retention_ratio.
Action: gather_inputs
Refs: `var:return-on-equity`, `var:retention-ratio`

**[applicability_check]** `rs:sustainable_growth_rate:02`

Verify the following constraints before computing:
- Sustainable growth rate g = ROE × b, where b is the retention ratio. This assumes constant ROE, constant capital structure (debt-to-equity ratio), and no new equity issuance.
- The sustainable growth rate formula assumes the firm has positive earnings and a stable dividend policy. If ROE is negative, the 'sustainable growth rate' is negative, indicating the firm is shrinking its equity base.
- This formula is a simplified version. The more precise formulation is g = (ROE × b) / (1 − ROE × b), but the simplified version g = ROE × b is standard in CFA curriculum and most textbooks for typical growth rates.
- The retention_ratio parameter is the output of the retention_ratio function (1 − dividend_payout_ratio), establishing a dependency chain in the knowledge graph.
Action: check_constraints

**[computation]** `rs:sustainable_growth_rate:03`

Apply the formula: Computed sustainable growth rate g = ROE x Retention Ratio.
Action: compute
Refs: `var:sustainable-growth-rate`

**[validation]** `rs:sustainable_growth_rate:04`

Validate the result against the following edge cases:
- When retention_ratio = 0 (100% payout), sustainable growth rate = 0, meaning the firm cannot grow without external financing.
- When retention_ratio = 1 (no dividends), sustainable growth rate = ROE, the maximum internal growth rate.
- When ROE = 0, sustainable growth rate = 0 regardless of retention ratio.
- Negative ROE combined with positive retention ratio produces a negative sustainable growth rate, indicating equity erosion.
- Very high ROE with high retention can produce growth rates that may not be sustainable in practice due to mean reversion of ROE.
Action: validate

**[decision]** `rs:sustainable_growth_rate:05`

Return the computed result: Computed sustainable growth rate g = ROE x Retention Ratio.
Action: return
Refs: `var:sustainable-growth-rate`

#### Test Vectors (3)

- `return_on_equity_roe=0.2435, retention_ratio=0.49` → **0.119315** base case with typical values
- `return_on_equity_roe=0.0436, retention_ratio=0.81` → **0.035316** variation with different seed
- `return_on_equity_roe=0.1211, retention_ratio=0.39` → **0.047229** variation 2

#### Textbook References (3)

> "iation35Investment Calculation150The Author(s), under exclusive license to Springer-Verlag GmbH, DE, part of Springer Nature 2023211F."
> — *Financial Math for Business and Economics*, p.217

> "expanding or has the potential to expand faster than other industriesgrowth market /'greu0 ma:kit/ noun a market where sales are increasing rapidly о We plan to build a factory in the Far East, which is a growth market for our products.growth cumber//gred nnmbe/ noun growth expressed as a percentage"
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.335

> "shows one possible calculation of Net Stable Funding Ratio, based on Citigroup's consolidated balance sheet amounts at 31 December 2016, 30 September 2016, and 31 December 2015. The calculation divides the estimated, unweighted amount of available stable funding by the estimated required amount of stable funding.Exhibit 23: Citigroup's Net Stable Funding Ratio(In billions of dollars)31 Dec."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.257

---

### Step 19: Combined Leverage

`eq:combined-leverage`

> Computes the Degree of Combined Leverage (DCL), which measures the total sensitivity of earnings per share (EPS) to a percentage change in sales, by multiplying the Degree of Operating Leverage (DOL) by the Degree of Financial Leverage (DFL): DCL = DOL × DFL. DCL = DOL × DFL, which equivalently equals %ΔEPS / %ΔSales. This is a point estimate valid at a specific level of sales and EBIT.

**Formula:** Combined leverage: DCL = DOL x DFL

**Use case:** Applied in Corporate finance, valuation & capital budgeting. The combined leverage framework assumes a linear cost structure (fixed costs are truly fixed, variable costs are proportional to sales) and that interest expense is fixed. It does not account for nonlinear cost behavior or variable-rate debt.

**Context:** Computes the Degree of Combined Leverage (DCL), which measures the total sensitivity of earnings per share (EPS) to a percentage change in sales, by multiplying the Degree of Operating Leverage (DOL) by the Degree of Financial Leverage (DFL): DCL = DOL × DFL.

#### Inputs

**`degree_of_operating_leverage`** = `9.19` — *var:dol*

Definition: The Degree of Operating Leverage (DOL), defined as the percentage change in EBIT for a given percentage change in sales revenue. DOL = %ΔEBIT / %ΔSales. At a given level of sales, DOL = (Sales − Variable Costs) / (Sales − Variable Costs − Fixed Costs) = Contribution Margin / EBIT. It captures the amplification of sales variability caused by fixed operating costs.

How used: The Degree of Operating Leverage (DOL), defined as the percentage change in EBIT for a given percentage change in sales revenue. DOL = %ΔEBIT / %ΔSales. At a given level of sales, DOL = (Sales − Variable Costs) / (Sales − Variable Costs − Fixed Costs) = Contribution Margin / EBIT. It captures the amplification of sales variability caused by fixed operating costs.

Type: ratio | Unit: None | Source: derived_from_model
Valid range: [1, 10]
Edge range: [-10, 50]

- IS NOT `Not the Degree of Financial Leverage (DFL)`: Not the Degree of Financial Leverage (DFL)
- IS NOT `Not the operating margin (EBIT/Sales)`: Not the operating margin (EBIT/Sales)
- IS NOT `Not the fixed cost ratio`: Not the fixed cost ratio
- IS NOT `Not the contribution margin ratio`: Not the contribution margin ratio
- IS NOT `Not the fixed-to-variable cost ratio`: Not the fixed-to-variable cost ratio
- RAG: "currency used in Bulgarialevel /'le(())// noun the position of something compared to others low levels of productivity or low productivity levels to raise the level of high level ofemployee benefits о" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.413

**`degree_of_financial_leverage`** = `9.54` — *var:dfl*

Definition: The Degree of Financial Leverage (DFL), defined as the percentage change in EPS for a given percentage change in EBIT (earnings before interest and taxes). DFL = %ΔEPS / %ΔEBIT. At a given level of EBIT, DFL = EBIT / (EBIT − Interest Expense). It captures the amplification of operating income variability caused by fixed financial charges (interest on debt).

How used: The Degree of Financial Leverage (DFL), defined as the percentage change in EPS for a given percentage change in EBIT (earnings before interest and taxes). DFL = %ΔEPS / %ΔEBIT. At a given level of EBIT, DFL = EBIT / (EBIT − Interest Expense). It captures the amplification of operating income variability caused by fixed financial charges (interest on debt).

Type: ratio | Unit: None | Source: derived_from_model
Valid range: [1, 10]
Edge range: [0.5, 50]

- IS NOT `Not the debt-to-equity ratio (D/E), which is a balance sheet leverage measure`: Not the debt-to-equity ratio (D/E), which is a balance sheet leverage measure
- IS NOT `Not the Degree of Operating Leverage (DOL)`: Not the Degree of Operating Leverage (DOL)
- IS NOT `Not the financial leverage ratio (Assets/Equity)`: Not the financial leverage ratio (Assets/Equity)
- IS NOT `Not the interest coverage ratio`: Not the interest coverage ratio
- IS NOT `Not the debt-to-equity ratio (which is a balance sheet leverage measure)`: Not the debt-to-equity ratio (which is a balance sheet leverage measure)
- IS NOT `Not the equity multiplier (Total Assets / Equity)`: Not the equity multiplier (Total Assets / Equity)
- IS NOT `Not the interest coverage ratio (though related, ICR = EBIT/Interest)`: Not the interest coverage ratio (though related, ICR = EBIT/Interest)
- RAG: "financial leverage was rather stable over the last three years, which does not completely satisfy the analyst's curiosity regarding Nestlé's financing strategies." — 2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS, p.394

#### Output

**Result:** `87.67259999999999`
  Combined leverage: DCL = DOL x DFL

#### Implicit Constraints (3)

19. **[NEVER_STATED | hard]** DCL = DOL × DFL, which equivalently equals %ΔEPS / %ΔSales. This is a point estimate valid at a specific level of sales and EBIT.
19. **[NEVER_STATED | soft]** Both DOL and DFL are typically computed at a specific base level of output/sales. They are not constant across all levels of output — they change as the firm moves along its cost structure.
19. **[NEVER_STATED | soft]** The combined leverage framework assumes a linear cost structure (fixed costs are truly fixed, variable costs are proportional to sales) and that interest expense is fixed. It does not account for nonlinear cost behavior or variable-rate debt.

#### Edge Cases (4)

- **If either DOL or DFL is 1.0, the combined leverage equals the other factor, meaning one type of leverage has no amplifying effect.**
  Visibility: implicit | D_C: 0.4
- **If both DOL and DFL are 1.0, DCL = 1.0, meaning EPS changes proportionally with sales (no leverage effect).**
  Visibility: implicit | D_C: 0.4
- **If DOL or DFL is negative (firm operating below breakeven or EBIT below interest), DCL can be negative, indicating an inverse relationship between sales changes and EPS changes.**
  Visibility: implicit | D_C: 0.4
- **If either factor is zero, DCL is zero.**
  Visibility: implicit | D_C: 0.4

#### Overlays (1)

- Both DOL and DFL are typically computed at a specific base level of output/sales. They are not constant across all levels of output — they change as the firm moves along its cost structure.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: Both DOL and DFL are typically computed at a specific base level of output/sales. They are not constant across all levels of output — they change as the firm moves along its cost structure.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:combined_leverage:01`

Identify required inputs: degree_of_operating_leverage, degree_of_financial_leverage.
Action: gather_inputs
Refs: `var:dol`, `var:dfl`

**[applicability_check]** `rs:combined_leverage:02`

Verify the following constraints before computing:
- DCL = DOL × DFL, which equivalently equals %ΔEPS / %ΔSales. This is a point estimate valid at a specific level of sales and EBIT.
- Both DOL and DFL are typically computed at a specific base level of output/sales. They are not constant across all levels of output — they change as the firm moves along its cost structure.
- The combined leverage framework assumes a linear cost structure (fixed costs are truly fixed, variable costs are proportional to sales) and that interest expense is fixed. It does not account for nonlinear cost behavior or variable-rate debt.
Action: check_constraints

**[computation]** `rs:combined_leverage:03`

Apply the formula: Combined leverage: DCL = DOL x DFL.
Action: compute
Refs: `var:combined-leverage`

**[validation]** `rs:combined_leverage:04`

Validate the result against the following edge cases:
- If either DOL or DFL is 1.0, the combined leverage equals the other factor, meaning one type of leverage has no amplifying effect.
- If both DOL and DFL are 1.0, DCL = 1.0, meaning EPS changes proportionally with sales (no leverage effect).
- If DOL or DFL is negative (firm operating below breakeven or EBIT below interest), DCL can be negative, indicating an inverse relationship between sales changes and EPS changes.
- If either factor is zero, DCL is zero.
Action: validate

**[decision]** `rs:combined_leverage:05`

Return the computed result: Combined leverage: DCL = DOL x DFL.
Action: return
Refs: `var:combined-leverage`

#### Test Vectors (3)

- `degree_of_operating_leverage=8.27, degree_of_financial_leverage=3.34` → **27.6218** base case with typical values
- `degree_of_operating_leverage=2.58, degree_of_financial_leverage=6.15` → **15.867** variation with different seed
- `degree_of_operating_leverage=7.78, degree_of_financial_leverage=3.33` → **25.9074** variation 2

#### Textbook References (3)

> "He knows that one short- coming of financial leverage as capital structure metric is that it says nothing about the nature, or riskiness, of the different financing instruments used by company. Not for distribution.386Learning Module 6Integration of Financial Statement Analysis Techniquespart of the financial leverage was rather stable over the last three years, which does not completely satisfy the analyst's curiosity regarding Nestlé's financing strategies."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.394

> "total book leverageDivD4.0120Size.0132ProfitabilityTangibility.0378Market_Book.0190RnD-.097Dividend11Advanced Corporate Finance Summer Term 2025 Discussion Session 1Solution:Dk to calculate the missing r-statistics. SE(Px)a) Again, we use the formula: tStep 1: Standard errors:Size: .0131557/1.16 .0113Market_Book: .0189958/(-1.02) .0186Step 2: 1-statistics:Profitability: :0378599/00224222 -13.32Dividend: 1230031//03749799 -3.28Constant: 13713778/.0704251 1.95b"
> — *Advanced Corporate Finance{KIT}(2025){111103111} libgen.li*, p.10

> "For example, the book value of Franklin's inventory (E12,000,000) is added to the fair value of inventory acquired from Jefferson (E3,000,000) for a combined inventory of E15,000,000. The combined long-term debt is recorded as E17,800,000.Franklin's post-merger financial statement reflects in stockholders' equi- ty the stock issued by Franklin to acquire Jefferson."
> — *2025 CFA© Program Curriculum Level II Volume 3 - FINANCIAL STATEMENT ANALYSIS*, p.38

---

### Step 20: Earnings Yield

`eq:earnings-yield`

> Computes the earnings yield (E/P), defined as earnings per share divided by the current market price per share, which is the mathematical inverse of the price-to-earnings (P/E) ratio and represents the return on each dollar invested at the current market price. Earnings yield is the exact reciprocal of the P/E ratio: E/P = 1 / (P/E). If P/E is computed from price_to_earnings_ratio with the same inputs, then earnings_yield = 1 / price_to_earnings_ratio.

**Formula:** E/P = EPS / Price

**Use case:** Applied in Equity valuation & asset pricing. Applicable only to common equity securities. Not meaningful for preferred shares, bonds, or other instruments.

**Context:** Computes the earnings yield (E/P), defined as earnings per share divided by the current market price per share, which is the mathematical inverse of the price-to-earnings (P/E) ratio and represents the return on each dollar invested at the current market price.

#### Inputs

**`eps_val`** = `862.07` — *var:earnings-per-share*

Definition: Earnings per share (EPS), the net income attributable to common shareholders divided by the weighted average number of common shares outstanding over the measurement period. This is the numerator of the coverage ratio and represents the firm's per-share earning power available to cover dividends.

How used: Earnings per share (EPS) of the company, typically computed as net income attributable to common shareholders divided by the weighted average number of common shares outstanding. This is the numerator of the earnings yield ratio. Can be trailing twelve months (TTM), forward (consensus estimate), or diluted EPS depending on the analyst's convention.

Type: currency | Unit: None | Source: derived_from_convention
Valid range: [-100, 1000]
Edge range: [-1000, -0.01]

- IS NOT `Not dividends per share (DPS)`: Not dividends per share (DPS)
- IS NOT `Not operating income per share or EBITDA per share`: Not operating income per share or EBITDA per share
- IS NOT `Not free cash flow per share`: Not free cash flow per share
- IS NOT `Not forward/estimated EPS (unless specified; typically trailing)`: Not forward/estimated EPS (unless specified; typically trailing)
- IS NOT `not dividends per share`: not dividends per share
- IS NOT `not free cash flow per share`: not free cash flow per share
- IS NOT `not EBITDA per share`: not EBITDA per share
- IS NOT `not diluted EPS (unless specified)`: not diluted EPS (unless specified)
- IS NOT `Not EBIT or EBITDA per share (which exclude different expense categories)`: Not EBIT or EBITDA per share (which exclude different expense categories)
- IS NOT `Not operating earnings per share (which excludes non-operating items)`: Not operating earnings per share (which excludes non-operating items)
- IS NOT `Not dividends per share (which is the cash distribution, not total earnings)`: Not dividends per share (which is the cash distribution, not total earnings)
- IS NOT `Not book value per share (which is a balance sheet measure of equity)`: Not book value per share (which is a balance sheet measure of equity)
- IS NOT `Not operating earnings per share (which may exclude non-recurring items differently)`: Not operating earnings per share (which may exclude non-recurring items differently)
- IS NOT `Not dividends per share (which is the portion of earnings actually distributed)`: Not dividends per share (which is the portion of earnings actually distributed)
- RAG: ", EPoS abbreviation electronic point of sale EPS abbreviation earnings per share e-purse /i: p3is/ noun same as digital walletequal /iikwel// adjective exactly the same Male and female employees have " — Dictionary of Banking and Finance (Bloomsbury, 2015), p.252

**`price`** = `4430.26` — *var:market-price*

Definition: The selling price per unit of the product or service. This is the revenue received for each unit sold and forms part of the contribution margin per unit (price minus variable cost per unit) in the denominator of the break-even formula.

How used: Current market price per share of the company's common equity, as observed in the secondary market. This is the denominator of the earnings yield calculation. Must be the same share class as the EPS figure to ensure consistency.

Type: price | Unit: None | Source: market_observable
Valid range: [0.01, 1000000000]
Edge range: [0.001, 1000000000000]

- IS NOT `not total revenue (which is price × quantity)`: not total revenue (which is price × quantity)
- IS NOT `not contribution margin per unit (which is price minus variable cost)`: not contribution margin per unit (which is price minus variable cost)
- IS NOT `not average revenue (unless the firm is a price taker)`: not average revenue (unless the firm is a price taker)
- IS NOT `not marginal revenue in imperfect competition`: not marginal revenue in imperfect competition
- IS NOT `Not the total revenue (which is price times quantity)`: Not the total revenue (which is price times quantity)
- IS NOT `Not the variable cost per unit`: Not the variable cost per unit
- IS NOT `Not the contribution margin per unit (which is price minus variable cost)`: Not the contribution margin per unit (which is price minus variable cost)
- IS NOT `Not the average revenue across multiple products`: Not the average revenue across multiple products
- IS NOT `not the face value (which is the maturity payment)`: not the face value (which is the maturity payment)
- IS NOT `not the dirty price of a coupon bond (T-bills have no coupons)`: not the dirty price of a coupon bond (T-bills have no coupons)
- IS NOT `not the discount yield itself`: not the discount yield itself
- IS NOT `not the dollar discount (which is F - P)`: not the dollar discount (which is F - P)
- IS NOT `not the face value (which is the maturity redemption amount)`: not the face value (which is the maturity redemption amount)
- IS NOT `not the discount yield itself (which is the output)`: not the discount yield itself (which is the output)
- IS NOT `not the money market yield price basis (which uses price in the denominator)`: not the money market yield price basis (which uses price in the denominator)
- IS NOT `not the clean price of a coupon bond`: not the clean price of a coupon bond
- IS NOT `Not the face/par value of the bond (which is the notional amount, typically 100 or 1000)`: Not the face/par value of the bond (which is the notional amount, typically 100 or 1000)
- IS NOT `Not the yield to maturity (which is the discount rate equating price to cash flows)`: Not the yield to maturity (which is the discount rate equating price to cash flows)
- IS NOT `Not the accrued interest alone`: Not the accrued interest alone
- IS NOT `Not the par value or face value of the bond`: Not the par value or face value of the bond
- IS NOT `Not the yield to maturity`: Not the yield to maturity
- IS NOT `Not the present value of a single cash flow`: Not the present value of a single cash flow
- IS NOT `Not a discount factor`: Not a discount factor
- IS NOT `not the bid or ask price specifically (it is a representative price for the period)`: not the bid or ask price specifically (it is a representative price for the period)
- IS NOT `not the market capitalization (which is price × total shares outstanding)`: not the market capitalization (which is price × total shares outstanding)
- IS NOT `not the notional value of a derivative contract`: not the notional value of a derivative contract
- IS NOT `not the arrival price or execution price in TCA context`: not the arrival price or execution price in TCA context
- IS NOT `not the bid-ask midpoint specifically (though it could be used as such)`: not the bid-ask midpoint specifically (though it could be used as such)
- IS NOT `not the dollar volume itself (which is the output of this function)`: not the dollar volume itself (which is the output of this function)
- IS NOT `Not book value per share (which is the accounting equity value per share)`: Not book value per share (which is the accounting equity value per share)
- IS NOT `Not intrinsic value per share (which is a model-derived fair value)`: Not intrinsic value per share (which is a model-derived fair value)
- IS NOT `Not enterprise value (which includes debt and excludes cash at the firm level)`: Not enterprise value (which includes debt and excludes cash at the firm level)
- IS NOT `Not market capitalization (which is price times total shares outstanding)`: Not market capitalization (which is price times total shares outstanding)
- IS NOT `Not book value per share (which is an accounting measure from the balance sheet)`: Not book value per share (which is an accounting measure from the balance sheet)
- IS NOT `Not intrinsic value or fair value (which are model-derived estimates)`: Not intrinsic value or fair value (which are model-derived estimates)
- IS NOT `Not enterprise value (which includes debt and excludes cash)`: Not enterprise value (which includes debt and excludes cash)
- IS NOT `Not the book value per share`: Not the book value per share
- IS NOT `Not the intrinsic or fair value`: Not the intrinsic or fair value
- IS NOT `Not the enterprise value per share`: Not the enterprise value per share
- IS NOT `Not a historical or average price`: Not a historical or average price
- IS NOT `not the intrinsic value or fair value from a model`: not the intrinsic value or fair value from a model
- IS NOT `not the book value per share`: not the book value per share
- IS NOT `not the enterprise value per share`: not the enterprise value per share
- IS NOT `not a historical price`: not a historical price
- IS NOT `not the face/par value`: not the face/par value
- IS NOT `not the clean price (unless accrued interest is zero)`: not the clean price (unless accrued interest is zero)
- IS NOT `not a yield or rate`: not a yield or rate
- IS NOT `not a discount factor`: not a discount factor
- IS NOT `not the par value or face value`: not the par value or face value
- IS NOT `not the present value computed from the model (which is what we're solving to match)`: not the present value computed from the model (which is what we're solving to match)
- IS NOT `not the clean price if accrued interest is excluded`: not the clean price if accrued interest is excluded
- IS NOT `not the discount margin itself`: not the discount margin itself
- IS NOT `Not the intrinsic or fair value (this is the market price used to back out the implied cost of equity)`: Not the intrinsic or fair value (this is the market price used to back out the implied cost of equity)
- IS NOT `Not the enterprise value or total market capitalization`: Not the enterprise value or total market capitalization
- IS NOT `Not a future expected price`: Not a future expected price
- IS NOT `not the intrinsic or fair value derived from a DDM`: not the intrinsic or fair value derived from a DDM
- IS NOT `not the terminal value or future expected price`: not the terminal value or future expected price
- IS NOT `not the enterprise value`: not the enterprise value
- IS NOT `Not enterprise value per share`: Not enterprise value per share
- IS NOT `Not the offer/ask price specifically (typically the last traded or mid price)`: Not the offer/ask price specifically (typically the last traded or mid price)
- IS NOT `Not market capitalization (which is price times shares outstanding)`: Not market capitalization (which is price times shares outstanding)
- IS NOT `Not book value per share (which is the accounting-based denominator)`: Not book value per share (which is the accounting-based denominator)
- IS NOT `Not intrinsic or fair value per share`: Not intrinsic or fair value per share
- IS NOT `Not market capitalization (which is total equity market value)`: Not market capitalization (which is total equity market value)
- IS NOT `not the call price (which is the redemption amount at the call date)`: not the call price (which is the redemption amount at the call date)
- IS NOT `not the face value`: not the face value
- IS NOT `not the price as a percentage of par (unless face_value is 100)`: not the price as a percentage of par (unless face_value is 100)
- IS NOT `not the clean price if accrued interest is significant and not accounted for separately`: not the clean price if accrued interest is significant and not accounted for separately
- IS NOT `not the face value (par value) of the bond`: not the face value (par value) of the bond
- IS NOT `not the call price`: not the call price
- IS NOT `not the present value of coupons alone`: not the present value of coupons alone
- IS NOT `not the accrued interest`: not the accrued interest
- IS NOT `not the face value (which is the redemption amount at maturity)`: not the face value (which is the redemption amount at maturity)
- IS NOT `not a percentage of par unless face_value is 100`: not a percentage of par unless face_value is 100
- IS NOT `not the clean price if accrued interest is material`: not the clean price if accrued interest is material
- IS NOT `not the face value (par value)`: not the face value (par value)
- IS NOT `not the clean price if accrued interest is excluded (implementation does not adjust for accrued interest)`: not the clean price if accrued interest is excluded (implementation does not adjust for accrued interest)
- RAG: "lower prices, to reduce prices to make items cheaper verb to give a price to a product о We have two used cars for sale, both competitively priced sold at a low price whichpriced at ξ5,000." — Dictionary of Banking and Finance (Bloomsbury, 2015), p.547

#### Output

**Result:** `0.19458677368822597`
  E/P = EPS / Price

#### Implicit Constraints (3)

20. **[NEVER_STATED | hard]** Earnings yield is the exact reciprocal of the P/E ratio: E/P = 1 / (P/E). If P/E is computed from price_to_earnings_ratio with the same inputs, then earnings_yield = 1 / price_to_earnings_ratio.
20. **[NEVER_STATED | hard]** EPS and price must correspond to the same share class and the same currency. Trailing vs. forward EPS choice affects interpretation (trailing yield vs. forward yield).
20. **[NEVER_STATED | hard]** Applicable only to common equity securities. Not meaningful for preferred shares, bonds, or other instruments.

#### Edge Cases (4)

- **If eps_val is zero, earnings yield is zero.**
  Visibility: implicit | D_C: 0.4
- **If eps_val is negative (loss-making firm), earnings yield is negative, which is economically interpretable but often excluded from value screens.**
  Visibility: implicit | D_C: 0.4
- **If price approaches zero, earnings yield approaches positive or negative infinity depending on the sign of eps_val.**
  Visibility: implicit | D_C: 0.4
- **Division by zero occurs if price is exactly zero.**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- EPS and price must correspond to the same share class and the same currency. Trailing vs. forward EPS choice affects interpretation (trailing yield vs. forward yield).
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: EPS and price must correspond to the same share class and the same currency. Trailing vs. forward EPS choice affects interpretation (trailing yield vs. forward yield).?*
- Applicable only to common equity securities. Not meaningful for preferred shares, bonds, or other instruments.
  Type: instrument_scope | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: Applicable only to common equity securities. Not meaningful for preferred shares, bonds, or other instruments.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:earnings_yield:01`

Identify required inputs: eps_val, price.
Action: gather_inputs
Refs: `var:earnings-per-share`, `var:market-price`

**[applicability_check]** `rs:earnings_yield:02`

Verify the following constraints before computing:
- Earnings yield is the exact reciprocal of the P/E ratio: E/P = 1 / (P/E). If P/E is computed from price_to_earnings_ratio with the same inputs, then earnings_yield = 1 / price_to_earnings_ratio.
- EPS and price must correspond to the same share class and the same currency. Trailing vs. forward EPS choice affects interpretation (trailing yield vs. forward yield).
- Applicable only to common equity securities. Not meaningful for preferred shares, bonds, or other instruments.
Action: check_constraints

**[computation]** `rs:earnings_yield:03`

Apply the formula: E/P = EPS / Price.
Action: compute
Refs: `var:earnings-yield`

**[validation]** `rs:earnings_yield:04`

Validate the result against the following edge cases:
- If eps_val is zero, earnings yield is zero.
- If eps_val is negative (loss-making firm), earnings yield is negative, which is economically interpretable but often excluded from value screens.
- If price approaches zero, earnings yield approaches positive or negative infinity depending on the sign of eps_val.
- Division by zero occurs if price is exactly zero.
Action: validate

**[decision]** `rs:earnings_yield:05`

Return the computed result: E/P = EPS / Price.
Action: return
Refs: `var:earnings-yield`

#### Test Vectors (3)

- `eps_val=617.03, price=5364.53` → **0.11502033** base case with typical values
- `eps_val=604.14, price=8771.08` → **0.06887863** variation with different seed
- `eps_val=166.64, price=5359.22` → **0.03109408** variation 2

#### Textbook References (2)

> "seasonearnings yield /'::niny ji:ld/ noun the money earned in dividends per share as a percentage of the current market price of the shareEASDAQ noun an independent European stock market, based in Brussels and London, trading in companies with European-wide interestsease /izz/ verb to fall a little o The share index eased slightly today."
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.235

> "о The calculation is based on average earnings over three years. the amount of dividend which a share is capable of earningearning power /'3:nIŋ) paue/ noun the amount of money someone should be able to carn о She is such a fine designer that her earning power is very large.earnings /'3:niyy// plural noun 1. salary, wages, dividends or interest received о High earnings in top management reflect the heavy responsibilities involved."
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.234

---

### Step 21: Peg Ratio

`eq:peg-ratio`

> Computes the Price/Earnings-to-Growth (PEG) ratio, a growth-adjusted valuation multiple that divides the P/E ratio by the expected earnings growth rate (expressed as a percentage), used to assess whether a stock's P/E is justified by its growth prospects.

**Formula:** PEG ratio

**Use case:** Applied in Corporate finance, valuation & capital budgeting. PEG ratio is meaningful only for companies with positive earnings and positive expected earnings growth. It is not applicable to loss-making companies or companies with declining earnings.

#### Inputs

**`p_over_e_ratio`** = `0.011272385777215274` — *var:p-e-ratio*

Definition: The Price-to-Earnings (P/E) ratio, computed as the market price per share divided by earnings per share. This can be trailing P/E (using last 12 months' EPS) or forward P/E (using projected next 12 months' EPS). As described in Fabozzi, the P/E ratio is the inverse of the earnings yield (E/P) and reflects the market's assessment of growth prospects and risk.

How used: The Price-to-Earnings (P/E) ratio, computed as the market price per share divided by earnings per share. This can be trailing P/E (using last 12 months' EPS) or forward P/E (using projected next 12 months' EPS). As described in Fabozzi, the P/E ratio is the inverse of the earnings yield (E/P) and reflects the market's assessment of growth prospects and risk.

Type: ratio | Unit: None | Source: market_observable
Valid range: [1, 100]
Edge range: [0.1, 500]

- IS NOT `Not the price-to-book (P/B) ratio`: Not the price-to-book (P/B) ratio
- IS NOT `Not the price-to-sales (P/S) ratio`: Not the price-to-sales (P/S) ratio
- IS NOT `Not the earnings yield (E/P), which is the inverse`: Not the earnings yield (E/P), which is the inverse
- IS NOT `Not the enterprise value to EBITDA (EV/EBITDA) multiple`: Not the enterprise value to EBITDA (EV/EBITDA) multiple
- IS NOT `Not the price-to-book ratio (P/B)`: Not the price-to-book ratio (P/B)
- IS NOT `Not the price-to-sales ratio (P/S)`: Not the price-to-sales ratio (P/S)
- IS NOT `Not the dividend yield`: Not the dividend yield
- CONFUSABLE WITH `var:continuous-dividend-yield`: P/E ratio and continuous dividend yield appear as outputs of equations that share inputs
- RAG: "'3:nIry reIfieu/ noun a ratio between the current market price of a share of stock and the earnings per share (the current dividend it produces), calculated by dividing the market price by the earning" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.547

**`earnings_growth`** = `0.1851` — *var:earnings-growth-rate*

Definition: The expected earnings growth rate expressed as a percentage number (e.g., 15 means 15% growth), not as a decimal. This is typically the projected annual EPS growth rate over the next 3-5 years. The PEG ratio convention uses the percentage form so that a P/E of 20 divided by 20% growth yields a PEG of 1.0.

How used: The expected earnings growth rate expressed as a percentage number (e.g., 15 means 15% growth), not as a decimal. This is typically the projected annual EPS growth rate over the next 3-5 years. The PEG ratio convention uses the percentage form so that a P/E of 20 divided by 20% growth yields a PEG of 1.0.

Type: rate | Unit: None | Source: derived_from_model
Valid range: [1, 50]
Edge range: [0.1, 100]

- IS NOT `Not the dividend growth rate g used in the Gordon Growth Model (which is a decimal)`: Not the dividend growth rate g used in the Gordon Growth Model (which is a decimal)
- IS NOT `Not revenue growth rate`: Not revenue growth rate
- IS NOT `Not expressed as a decimal (0.15); it is expressed as a whole number (15)`: Not expressed as a decimal (0.15); it is expressed as a whole number (15)
- IS NOT `Not historical earnings growth; typically forward-looking`: Not historical earnings growth; typically forward-looking
- IS NOT `Not the dividend growth rate g (which may differ from earnings growth)`: Not the dividend growth rate g (which may differ from earnings growth)
- IS NOT `Not expressed as a decimal (15% is entered as 15, not 0.15)`: Not expressed as a decimal (15% is entered as 15, not 0.15)
- IS NOT `Not historical earnings growth (typically forward-looking)`: Not historical earnings growth (typically forward-looking)
- RAG: "Also called salary drift, wage driftearnings growth /3:nII] grau0/ noun an increase in profit per share earnings mumber/3:nIny nAmbe/ noun profits expressed as a percentage earnings performance /'::Ιinz pa fo:mens/ noun a way in which shares earn dividendsearnings per share /,3tniny рe 'fea/ plural " — Dictionary of Banking and Finance (Bloomsbury, 2015), p.235

#### Output

**Result:** `0.060898896689439624`
  PEG ratio

#### Implicit Constraints (3)

21. **[NEVER_STATED | hard]** The PEG ratio convention uses earnings growth as a percentage number (not decimal), so a PEG of 1.0 indicates the P/E ratio equals the earnings growth rate percentage. A PEG < 1 is often considered undervalued relative to growth; PEG > 1 is considered overvalued.
21. **[NEVER_STATED | hard]** PEG ratio is meaningful only for companies with positive earnings and positive expected earnings growth. It is not applicable to loss-making companies or companies with declining earnings.
21. **[NEVER_STATED | soft]** The P/E and growth rate should be measured on a consistent basis — both trailing or both forward-looking — to avoid mismatched comparisons.

#### Edge Cases (5)

- **If earnings_growth is zero, division by zero occurs.**
  Visibility: implicit | D_C: 0.4
- **If earnings_growth is very small (near zero), PEG becomes extremely large, suggesting extreme overvaluation.**
  Visibility: implicit | D_C: 0.4
- **If p_over_e_ratio is zero (theoretically, price is zero), PEG is zero.**
  Visibility: implicit | D_C: 0.4
- **Negative earnings_growth produces a negative PEG, which lacks standard interpretation.**
  Visibility: implicit | D_C: 0.4
- **Very high growth rates compress PEG toward zero, potentially masking overvaluation.**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- The PEG ratio convention uses earnings growth as a percentage number (not decimal), so a PEG of 1.0 indicates the P/E ratio equals the earnings growth rate percentage. A PEG < 1 is often considered undervalued relative to growth; PEG > 1 is considered overvalued.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: The PEG ratio convention uses earnings growth as a percentage number (not decimal), so a PEG of 1.0 indicates the P/E ratio equals the earnings growth rate percentage. A PEG < 1 is often considered un?*
- PEG ratio is meaningful only for companies with positive earnings and positive expected earnings growth. It is not applicable to loss-making companies or companies with declining earnings.
  Type: instrument_scope | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: PEG ratio is meaningful only for companies with positive earnings and positive expected earnings growth. It is not applicable to loss-making companies or companies with declining earnings.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:peg_ratio:01`

Identify required inputs: p_over_e_ratio, earnings_growth.
Action: gather_inputs
Refs: `var:p-e-ratio`, `var:earnings-growth-rate`

**[applicability_check]** `rs:peg_ratio:02`

Verify the following constraints before computing:
- The PEG ratio convention uses earnings growth as a percentage number (not decimal), so a PEG of 1.0 indicates the P/E ratio equals the earnings growth rate percentage. A PEG < 1 is often considered undervalued relative to growth; PEG > 1 is considered overvalued.
- PEG ratio is meaningful only for companies with positive earnings and positive expected earnings growth. It is not applicable to loss-making companies or companies with declining earnings.
- The P/E and growth rate should be measured on a consistent basis — both trailing or both forward-looking — to avoid mismatched comparisons.
Action: check_constraints

**[computation]** `rs:peg_ratio:03`

Apply the formula: PEG ratio.
Action: compute
Refs: `var:peg-ratio`

**[validation]** `rs:peg_ratio:04`

Validate the result against the following edge cases:
- If earnings_growth is zero, division by zero occurs.
- If earnings_growth is very small (near zero), PEG becomes extremely large, suggesting extreme overvaluation.
- If p_over_e_ratio is zero (theoretically, price is zero), PEG is zero.
- Negative earnings_growth produces a negative PEG, which lacks standard interpretation.
- Very high growth rates compress PEG toward zero, potentially masking overvaluation.
Action: validate

**[decision]** `rs:peg_ratio:05`

Return the computed result: PEG ratio.
Action: return
Refs: `var:peg-ratio`

#### Test Vectors (3)

- `p_over_e_ratio=18.8, earnings_growth=0.1832` → **102.62008734** base case with typical values
- `p_over_e_ratio=74.83, earnings_growth=0.4069` → **183.90267879** variation with different seed
- `p_over_e_ratio=36.38, earnings_growth=0.4623` → **78.69348908** variation 2

#### Textbook References (3)

> "'3:nIry reIfieu/ noun a ratio between the current market price of a share of stock and the earnings per share (the current dividend it produces), calculated by dividing the market price by the earnings per share о These shares sell at a P/E ratio of 7 Also called P/E ratio."
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.547

> "10 for each hour worked the earnings per share the dividend received for each share the average sales per representative the average sales achieved by one representative'...a 100,000 square-foot warehouse generates $600 in sales per square foot of space' [Duns Business Month]PER abbreviation price/earnings ratioper annum /'per 'ænem/ adverb in a year о What is their turnover per annum?"
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.525

> "Ag/ noun a drug which is made by a particular company and marketed under a brand namepro rata /prre 'ra:te/ adjective, adverb at a rate which varies according to the size or importance of something о When part of the shipment was destroyed we received a pro rata payment."
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.562

---

## Hidden Constraints (74)

1. Net Income = Revenue - Expenses - Taxes. This is a simplified income statement identity where 'expenses' aggregates all non-tax costs.

2. The 'expenses' parameter must not include income taxes, as taxes are provided separately. Double-counting taxes would understate net income.

3. This function's output feeds into multiple downstream functions including net_margin, EPS, ROA, ROE, dividend_payout_ratio, residual_income, and FCFE calculations.

4. Payout Ratio = Dividends / Net Income. The retention ratio (or plowback ratio) = 1 - Payout Ratio, representing the fraction of earnings retained.

5. A payout ratio greater than 1.0 (100%) indicates the firm is paying dividends in excess of current-period earnings, drawing on accumulated retained earnings or reserves. This is unsustainable long-term.

6. Dividends and net income must correspond to the same fiscal period for the ratio to be meaningful.

7. This function feeds into the retention_ratio and sustainable_growth_rate functions, where sustainable growth = ROE × (1 - payout ratio).

8. Weighted average shares must be non-zero to avoid division by zero.

9. Net income in the EPS formula should be net income available to common shareholders (i.e., after deducting preferred dividends), per the Encyclopedia of Financial Models. If preferred dividends are not deducted, EPS will be overstated for companies with preferred stock.

10. Basic EPS ≥ Diluted EPS when net income is positive, because diluted shares ≥ basic shares.

11. Net income and weighted average shares must correspond to the same fiscal period (quarter or year).

12. All inputs must be for the same fiscal period (e.g., annual, quarterly) and in the same currency.

13. FCFE can be negative, indicating the firm needs to raise equity capital or reduce dividends/buybacks to fund its operations and investments.

14. This FCFE formula starts from net income (which already deducts interest expense), so the net_borrowing term adjusts for the principal component of debt flows. An alternative FCFE derivation starts from FCFF and subtracts interest(1-t) + debt repayment.

15. Average equity is typically computed as (beginning equity + ending equity) / 2 to smooth the denominator over the income measurement period, matching the flow numerator (net income) with a representative stock measure.

16. ROE = Net Profit Margin × Total Asset Turnover × Equity Multiplier (DuPont three-factor decomposition), per Encyclopedia of Financial Models p. 550.

17. Average equity must be non-zero; negative equity renders the ratio's sign interpretation ambiguous (a positive ROE with negative equity indicates losses, not profitability).

18. Applicable to all corporate entities with shareholders' equity. For firms with preferred equity, net income may need adjustment (subtract preferred dividends) to compute return on common equity specifically.

19. Revenue must be non-zero to avoid division by zero.

20. Net profit margin = Net income / Revenue. Per the Encyclopedia of Financial Models, this ratio considers financing costs (interest) and taxes that the operating profit margin does not. For Fictitious Corporation: $1,200,000 / $10,000,000 = 0.12 or 12%.

21. Net income and revenue must be measured over the same fiscal period (quarter, year) for the ratio to be meaningful.

22. Net margin is always less than or equal to operating margin and gross margin for the same period, since net income deducts additional expenses (interest, taxes) from operating income.

23. ROA = Net Income / Average Total Assets. This can be decomposed via DuPont as ROA = Net Profit Margin × Total Asset Turnover = (Net Income / Revenue) × (Revenue / Total Assets).

24. This ROA uses net income (after interest and taxes), not EBIT. The Encyclopedia of Financial Models (p. 547-548) distinguishes this from 'basic earning power' (EBIT / Total Assets). The net income version reflects financing structure, while the EBIT version does not.

25. Average assets is used to match the period-based income measure with a representative asset base. Some implementations use ending assets, but averaging is the standard convention.

26. ROE = ROA × Equity Multiplier, where Equity Multiplier = Total Assets / Shareholders' Equity. This links ROA to ROE in the DuPont framework.

27. FCFE is the cash flow available specifically to equity holders, after servicing debt obligations. It differs from FCFF which is available to all capital providers. FCFE = FCFF − Interest×(1−T) + Net Borrowing.

28. Net income already includes the deduction of interest expense (after-tax), so FCFE starts from the equity holder's perspective. Adding net borrowing accounts for the debt financing component.

29. All inputs should be for the same fiscal period and on a consistent accounting basis (same firm, same reporting period).

30. Residual Income = Net Income - Taxes - Housing Costs - Other Debt Payments. All components must be in the same currency and same period (typically monthly).

31. If net_income is already after-tax (take-home pay), then taxes should be 0 to avoid double-counting the tax deduction.

32. Residual income analysis is particularly associated with VA (Veterans Affairs) loan underwriting in the US, where minimum residual income thresholds vary by region and family size.

33. A negative residual income indicates the borrower's fixed obligations exceed their net income, which would typically disqualify the borrower from loan approval.

34. Retention Ratio = 1 - Dividend Payout Ratio, so the two ratios must sum to 1.0 by definition.

35. The payout ratio is typically computed using common dividends and net income available to common shareholders, excluding preferred dividends.

36. For the retention ratio to be economically meaningful as an input to the sustainable growth rate formula (g = ROE × b), the firm must have positive net income.

37. The dividend coverage ratio is the reciprocal of the dividend payout ratio: Coverage = EPS/DPS = 1 / (DPS/EPS) = 1 / Payout Ratio.

38. A coverage ratio above 1.0 indicates earnings exceed dividends (sustainable payout). A ratio below 1.0 indicates the firm is paying out more than it earns, which may be unsustainable unless supported by reserves or debt.

39. Both EPS and DPS should be measured over the same time period (e.g., both trailing twelve months or both for the same fiscal year) for the ratio to be meaningful.

40. P/E = Price per Share / EPS. The inverse (EPS / Price) is the earnings yield. Per the Encyclopedia of Financial Models, the earnings yield is analogous to the dividend yield and reflects the return investors demand.

41. P/E ratios are conventionally not reported or are reported as N/A when EPS is zero or negative, because negative P/E ratios are not meaningful for relative valuation comparisons. Per the Encyclopedia of Financial Models: 'If the denominator is close to zero, or negative, then the valuation multiple may be very large or negative.'

42. The P/E ratio can be trailing (using last 12 months' actual EPS) or forward (using next 12 months' consensus expected EPS). The distinction is critical for comparability across firms, especially when calendarization is needed for firms with different fiscal year ends.

43. During economic recessions, many firms may have low or negative earnings, making P/E ratios unreliable. The Encyclopedia of Financial Models recommends using metrics 'from higher up the income statement' (e.g., price/revenue) under such circumstances.

44. The forward P/E ratio is the reciprocal of the forward earnings yield (E/P). Per the Encyclopedia of Financial Models, the earnings yield is the modern substitute for dividend yield in valuation, and P/E is its inverse.

45. Per CFA curriculum Equation 24, the forward P/E can be decomposed as: P/E(t+1) = (D(t+1)/E(t+1)) / (r - g), linking it to the dividend payout ratio, required return, and growth rate under the Gordon Growth Model.

46. Forward EPS must be a positive estimate for the ratio to be economically interpretable. Firms with negative expected earnings are typically excluded from P/E-based analysis.

47. DFL > 1 when the firm has debt (fixed interest charges amplify EBIT changes into larger EPS changes). DFL = 1 for an all-equity firm with no fixed financial charges.

48. Both percentage changes must be measured over the same time period and from the same base level for the ratio to be meaningful.

49. The DFL formula assumes the firm has positive EBIT and positive EPS in the base period; otherwise the percentage changes and their ratio may be economically meaningless.

50. An alternative point-estimate DFL formula is EBIT / (EBIT - Interest), which avoids needing actual percentage changes. This function uses the empirical ratio approach instead.

51. required_return must be strictly positive to avoid division by zero in eps_next / required_return.

52. The model assumes that the capitalized earnings component (EPS₁/r) represents the no-growth perpetuity value of the firm, analogous to a zero-growth P/E of 1/r. The abnormal_growth_pv captures all value from growth above this baseline.

53. If eps_next is negative, the capitalized earnings term is negative, and the model may produce a negative intrinsic price unless abnormal_growth_pv is sufficiently large and positive. This is economically questionable for equity with limited liability.

54. The Ohlson-Juettner model applies to equity valuation and assumes earnings are a meaningful measure of value creation. It is most appropriate for firms with positive, stable earnings.

55. P/E = Price / EPS. The reciprocal (EPS / Price) is the earnings yield. This function's output feeds directly into the earnings_yield function as 1/P/E and into peg_ratio as P/E divided by earnings growth rate.

56. Trailing P/E uses historical (TTM) EPS; forward P/E uses consensus forecast EPS. The choice significantly affects the ratio's level and interpretation. EPS and price must be in the same currency.

57. P/E is only economically meaningful when EPS is positive. Negative EPS produces a negative P/E that is conventionally excluded from peer comparisons and valuation screens.

58. RI = NI - (R_e × B_{t-1}). Equivalently, RI = (ROE - R_e) × B_{t-1}, where ROE = NI / B_{t-1}. Positive RI indicates the firm earned more than its cost of equity, creating economic value.

59. Beginning equity and net income must correspond to the same accounting period. The equity charge is computed on the opening balance, not the closing balance.

60. Residual income uses accounting (book) values for equity, not market values. This distinguishes it from EVA (Economic Value Added), which may use adjusted book values and NOPAT rather than net income.

61. This formulation is equity-based residual income. For firm-level economic profit (e.g., EVA), one would use NOPAT and invested capital with WACC instead of net income and equity with cost of equity.

62. Sustainable growth rate g = ROE × b, where b is the retention ratio. This assumes constant ROE, constant capital structure (debt-to-equity ratio), and no new equity issuance.

63. The sustainable growth rate formula assumes the firm has positive earnings and a stable dividend policy. If ROE is negative, the 'sustainable growth rate' is negative, indicating the firm is shrinking its equity base.

64. This formula is a simplified version. The more precise formulation is g = (ROE × b) / (1 − ROE × b), but the simplified version g = ROE × b is standard in CFA curriculum and most textbooks for typical growth rates.

65. The retention_ratio parameter is the output of the retention_ratio function (1 − dividend_payout_ratio), establishing a dependency chain in the knowledge graph.

66. DCL = DOL × DFL, which equivalently equals %ΔEPS / %ΔSales. This is a point estimate valid at a specific level of sales and EBIT.

67. Both DOL and DFL are typically computed at a specific base level of output/sales. They are not constant across all levels of output — they change as the firm moves along its cost structure.

68. The combined leverage framework assumes a linear cost structure (fixed costs are truly fixed, variable costs are proportional to sales) and that interest expense is fixed. It does not account for nonlinear cost behavior or variable-rate debt.

69. Earnings yield is the exact reciprocal of the P/E ratio: E/P = 1 / (P/E). If P/E is computed from price_to_earnings_ratio with the same inputs, then earnings_yield = 1 / price_to_earnings_ratio.

70. EPS and price must correspond to the same share class and the same currency. Trailing vs. forward EPS choice affects interpretation (trailing yield vs. forward yield).

71. Applicable only to common equity securities. Not meaningful for preferred shares, bonds, or other instruments.

72. The PEG ratio convention uses earnings growth as a percentage number (not decimal), so a PEG of 1.0 indicates the P/E ratio equals the earnings growth rate percentage. A PEG < 1 is often considered undervalued relative to growth; PEG > 1 is considered overvalued.

73. PEG ratio is meaningful only for companies with positive earnings and positive expected earnings growth. It is not applicable to loss-making companies or companies with declining earnings.

74. The P/E and growth rate should be measured on a consistent basis — both trailing or both forward-looking — to avoid mismatched comparisons.

## Exhibits (3)

### Exhibit A — Financial Statements (Audited)

Type: financial_statement | Embedded: 23 values | Noise: 5 distractors
Notes: Currency: GBP; Period: For the quarter ended Q1, 2023

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                   Financial Statements (Audited)                   │
│                      Horizon Investment Fund                       │
│                   For the quarter ended Q1, 2023                   │
│                        Prepared under GAAP                         │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤

  Item                                                      Amount
  ─────────────────────────────────────────────  ──────────────────
  Average Shareholders' Equity                               £2.9M
  Average Total Assets                                       £4.4M
  beginning book value of equity                             £3.5M
  Capex                                                      £2.8M
  Change in Net Working Capital                              £6.8M
  D1, D2, ..., DT                                         £927,961
  Depreciation and Amortization                              £4.8M
  DFL                                                       9.5400
  DOL                                                       9.1900
  Earnings growth rate                                      18.51%
  Earnings Per Share                                       £862.07
  forward EPS                                              £473.75
  forward EPS                                            £3,249.18
  Income Tax Expense                                   £235,884.00
  minimum acceptable return                                 28.73%
  Net Borrowing                                              £1.8M
  Percentage Change in EBIT                                 46.87%
  Percentage Change in EPS                                  22.61%
  present value of abnormal earnings growth                 £76.47
  R_e                                                       25.03%
  Total Expenses                                       £370,068.00
  Total Revenue                                              £8.5M
  Weighted Average Shares Outstanding                            9

  Deferred Tax Liability                                     £3.9M
  Goodwill & Intangible Assets                              £45.3M
  Minority Interest                                         £15.8M
  Accumulated Other Comprehensive Income                     £7.4M
  Long-term Debt (non-current)                               £8.0M

  The accompanying notes are an integral part of these statements.
  Auditor: KPMG LLP

└────────────────────────────────────────────────────────────────────┘

```

### Exhibit B — Market Data Summary

Type: market_data | Embedded: 2 values | Noise: 5 distractors
Notes: Currency: GBP; Period: For the quarter ended Q1, 2023

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                        Market Data Summary                         │
│                      Horizon Investment Fund                       │
│                   For the quarter ended Q1, 2023                   │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤

  Metric                                                     Value
  ─────────────────────────────────────────────  ──────────────────
  market price                                           £4,430.26
  Market Price Per Share                                 £9,908.00

  52-Week Low                                               £33.5M
  Market Cap                                                £38.0M
  52-Week High                                              £19.2M
  Beta (5Y)                                                  2.94%
  Dividend Yield (TTM)                                      13.26%

  Source: FactSet
  Data as of close, 2023.

└────────────────────────────────────────────────────────────────────┘

```

### Exhibit C — Transaction Term Sheet

Type: term_sheet | Embedded: 3 values | Noise: 3 distractors
Notes: Currency: GBP; Period: For the quarter ended Q1, 2023

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                       Transaction Term Sheet                       │
│                      Horizon Investment Fund                       │
│                   For the quarter ended Q1, 2023                   │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤

  Term                                                      Detail
  ─────────────────────────────────────────────  ──────────────────
  DPS                                                      £301.82
  housing expense                                            £6.9M
  other debt obligations                                     £4.1M

  Maturity Date                                          Quarterly
  Facility Size                                              £6.5M
  Financial Covenants                                   Pari passu

  This term sheet is indicative only and does not constitute a binding offer.
  Arranging Bank: Goldman Sachs

└────────────────────────────────────────────────────────────────────┘

```

## Rubric (241 items)

### FORMULA (95)

- **gt_001** [stated] D_C=1.0 — Correct numeric output for Net Income
- **ic_002** [never_stated] D_C=0.3 — Net Income = Revenue - Expenses - Taxes. This is a simplified income statement identity where 'expenses' aggregates all non-tax costs.
- **ic_003** [never_stated] D_C=0.3 — The 'expenses' parameter must not include income taxes, as taxes are provided separately. Double-counting taxes would understate net income.
- **ic_004** [never_stated] D_C=0.3 — This function's output feeds into multiple downstream functions including net_margin, EPS, ROA, ROE, dividend_payout_ratio, residual_income, and FCFE calculations.
- **gt_010** [stated] D_C=1.0 — Correct numeric output for Dividend Payout Ratio
- **ic_011** [never_stated] D_C=0.3 — Payout Ratio = Dividends / Net Income. The retention ratio (or plowback ratio) = 1 - Payout Ratio, representing the fraction of earnings retained.
- **ic_012** [never_stated] D_C=0.15 — A payout ratio greater than 1.0 (100%) indicates the firm is paying dividends in excess of current-period earnings, drawing on accumulated retained earnings or reserves. This is unsustainable long-term.
- **ic_013** [never_stated] D_C=0.3 — Dividends and net income must correspond to the same fiscal period for the ratio to be meaningful.
- **ic_014** [never_stated] D_C=0.3 — This function feeds into the retention_ratio and sustainable_growth_rate functions, where sustainable growth = ROE × (1 - payout ratio).
- **gt_021** [stated] D_C=1.0 — Correct numeric output for Eps
- **ic_022** [never_stated] D_C=0.3 — Weighted average shares must be non-zero to avoid division by zero.
- **ic_023** [never_stated] D_C=0.3 — Net income in the EPS formula should be net income available to common shareholders (i.e., after deducting preferred dividends), per the Encyclopedia of Financial Models. If preferred dividends are not deducted, EPS will be overstated for companies with preferred stock.
- **ic_024** [never_stated] D_C=0.15 — Basic EPS ≥ Diluted EPS when net income is positive, because diluted shares ≥ basic shares.
- **ic_025** [never_stated] D_C=0.3 — Net income and weighted average shares must correspond to the same fiscal period (quarter or year).
- **gt_032** [stated] D_C=1.0 — Correct numeric output for Free Cash Flow To Equity Fcfe
- **ic_033** [never_stated] D_C=0.3 — All inputs must be for the same fiscal period (e.g., annual, quarterly) and in the same currency.
- **ic_034** [never_stated] D_C=0.15 — FCFE can be negative, indicating the firm needs to raise equity capital or reduce dividends/buybacks to fund its operations and investments.
- **ic_035** [never_stated] D_C=0.15 — This FCFE formula starts from net income (which already deducts interest expense), so the net_borrowing term adjusts for the principal component of debt flows. An alternative FCFE derivation starts from FCFF and subtracts interest(1-t) + debt repayment.
- **gt_042** [stated] D_C=1.0 — Correct numeric output for Return On Equity Roe
- **ic_043** [never_stated] D_C=0.15 — Average equity is typically computed as (beginning equity + ending equity) / 2 to smooth the denominator over the income measurement period, matching the flow numerator (net income) with a representative stock measure.
- **ic_044** [never_stated] D_C=0.3 — ROE = Net Profit Margin × Total Asset Turnover × Equity Multiplier (DuPont three-factor decomposition), per Encyclopedia of Financial Models p. 550.
- **ic_045** [never_stated] D_C=0.3 — Average equity must be non-zero; negative equity renders the ratio's sign interpretation ambiguous (a positive ROE with negative equity indicates losses, not profitability).
- **ic_046** [never_stated] D_C=0.15 — Applicable to all corporate entities with shareholders' equity. For firms with preferred equity, net income may need adjustment (subtract preferred dividends) to compute return on common equity specifically.
- **gt_053** [stated] D_C=1.0 — Correct numeric output for Net Margin
- **ic_054** [never_stated] D_C=0.3 — Revenue must be non-zero to avoid division by zero.
- **ic_055** [never_stated] D_C=0.3 — Net profit margin = Net income / Revenue. Per the Encyclopedia of Financial Models, this ratio considers financing costs (interest) and taxes that the operating profit margin does not. For Fictitious Corporation: $1,200,000 / $10,000,000 = 0.12 or 12%.
- **ic_056** [never_stated] D_C=0.3 — Net income and revenue must be measured over the same fiscal period (quarter, year) for the ratio to be meaningful.
- **ic_057** [never_stated] D_C=0.15 — Net margin is always less than or equal to operating margin and gross margin for the same period, since net income deducts additional expenses (interest, taxes) from operating income.
- **gt_064** [stated] D_C=1.0 — Correct numeric output for Return On Assets Roa
- **ic_065** [never_stated] D_C=0.3 — ROA = Net Income / Average Total Assets. This can be decomposed via DuPont as ROA = Net Profit Margin × Total Asset Turnover = (Net Income / Revenue) × (Revenue / Total Assets).
- **ic_066** [never_stated] D_C=0.3 — This ROA uses net income (after interest and taxes), not EBIT. The Encyclopedia of Financial Models (p. 547-548) distinguishes this from 'basic earning power' (EBIT / Total Assets). The net income version reflects financing structure, while the EBIT version does not.
- **ic_067** [never_stated] D_C=0.15 — Average assets is used to match the period-based income measure with a representative asset base. Some implementations use ending assets, but averaging is the standard convention.
- **ic_068** [never_stated] D_C=0.3 — ROE = ROA × Equity Multiplier, where Equity Multiplier = Total Assets / Shareholders' Equity. This links ROA to ROE in the DuPont framework.
- **gt_075** [stated] D_C=1.0 — Correct numeric output for Fcfe
- **ic_076** [never_stated] D_C=0.3 — FCFE is the cash flow available specifically to equity holders, after servicing debt obligations. It differs from FCFF which is available to all capital providers. FCFE = FCFF − Interest×(1−T) + Net Borrowing.
- **ic_077** [never_stated] D_C=0.3 — Net income already includes the deduction of interest expense (after-tax), so FCFE starts from the equity holder's perspective. Adding net borrowing accounts for the debt financing component.
- **ic_078** [never_stated] D_C=0.3 — All inputs should be for the same fiscal period and on a consistent accounting basis (same firm, same reporting period).
- **gt_085** [stated] D_C=1.0 — Correct numeric output for Debt To Income Residual
- **ic_086** [never_stated] D_C=0.3 — Residual Income = Net Income - Taxes - Housing Costs - Other Debt Payments. All components must be in the same currency and same period (typically monthly).
- **ic_087** [never_stated] D_C=0.3 — If net_income is already after-tax (take-home pay), then taxes should be 0 to avoid double-counting the tax deduction.
- **ic_088** [never_stated] D_C=0.15 — Residual income analysis is particularly associated with VA (Veterans Affairs) loan underwriting in the US, where minimum residual income thresholds vary by region and family size.
- **ic_089** [never_stated] D_C=0.15 — A negative residual income indicates the borrower's fixed obligations exceed their net income, which would typically disqualify the borrower from loan approval.
- **gt_096** [stated] D_C=1.0 — Correct numeric output for Retention Ratio
- **ic_097** [never_stated] D_C=0.3 — Retention Ratio = 1 - Dividend Payout Ratio, so the two ratios must sum to 1.0 by definition.
- **ic_098** [never_stated] D_C=0.15 — The payout ratio is typically computed using common dividends and net income available to common shareholders, excluding preferred dividends.
- **ic_099** [never_stated] D_C=0.15 — For the retention ratio to be economically meaningful as an input to the sustainable growth rate formula (g = ROE × b), the firm must have positive net income.
- **gt_105** [stated] D_C=1.0 — Correct numeric output for Dividend Coverage
- **ic_106** [never_stated] D_C=0.3 — The dividend coverage ratio is the reciprocal of the dividend payout ratio: Coverage = EPS/DPS = 1 / (DPS/EPS) = 1 / Payout Ratio.
- **ic_107** [never_stated] D_C=0.15 — A coverage ratio above 1.0 indicates earnings exceed dividends (sustainable payout). A ratio below 1.0 indicates the firm is paying out more than it earns, which may be unsustainable unless supported by reserves or debt.
- **ic_108** [never_stated] D_C=0.3 — Both EPS and DPS should be measured over the same time period (e.g., both trailing twelve months or both for the same fiscal year) for the ratio to be meaningful.
- **gt_113** [stated] D_C=1.0 — Correct numeric output for P Over E Ratio
- **ic_114** [never_stated] D_C=0.3 — P/E = Price per Share / EPS. The inverse (EPS / Price) is the earnings yield. Per the Encyclopedia of Financial Models, the earnings yield is analogous to the dividend yield and reflects the return investors demand.
- **ic_115** [never_stated] D_C=0.15 — P/E ratios are conventionally not reported or are reported as N/A when EPS is zero or negative, because negative P/E ratios are not meaningful for relative valuation comparisons. Per the Encyclopedia of Financial Models: 'If the denominator is close to zero, or negative, then the valuation multiple may be very large or negative.'
- **ic_116** [never_stated] D_C=0.15 — The P/E ratio can be trailing (using last 12 months' actual EPS) or forward (using next 12 months' consensus expected EPS). The distinction is critical for comparability across firms, especially when calendarization is needed for firms with different fiscal year ends.
- **ic_117** [never_stated] D_C=0.15 — During economic recessions, many firms may have low or negative earnings, making P/E ratios unreliable. The Encyclopedia of Financial Models recommends using metrics 'from higher up the income statement' (e.g., price/revenue) under such circumstances.
- **gt_124** [stated] D_C=1.0 — Correct numeric output for Forward P Over E
- **ic_125** [never_stated] D_C=0.3 — The forward P/E ratio is the reciprocal of the forward earnings yield (E/P). Per the Encyclopedia of Financial Models, the earnings yield is the modern substitute for dividend yield in valuation, and P/E is its inverse.
- **ic_126** [never_stated] D_C=0.15 — Per CFA curriculum Equation 24, the forward P/E can be decomposed as: P/E(t+1) = (D(t+1)/E(t+1)) / (r - g), linking it to the dividend payout ratio, required return, and growth rate under the Gordon Growth Model.
- **ic_127** [never_stated] D_C=0.3 — Forward EPS must be a positive estimate for the ratio to be economically interpretable. Firms with negative expected earnings are typically excluded from P/E-based analysis.
- **gt_132** [stated] D_C=1.0 — Correct numeric output for Financial Leverage
- **ic_133** [never_stated] D_C=0.15 — DFL > 1 when the firm has debt (fixed interest charges amplify EBIT changes into larger EPS changes). DFL = 1 for an all-equity firm with no fixed financial charges.
- **ic_134** [never_stated] D_C=0.3 — Both percentage changes must be measured over the same time period and from the same base level for the ratio to be meaningful.
- **ic_135** [never_stated] D_C=0.15 — The DFL formula assumes the firm has positive EBIT and positive EPS in the base period; otherwise the percentage changes and their ratio may be economically meaningless.
- **ic_136** [never_stated] D_C=0.15 — An alternative point-estimate DFL formula is EBIT / (EBIT - Interest), which avoids needing actual percentage changes. This function uses the empirical ratio approach instead.
- **gt_142** [stated] D_C=1.0 — Correct numeric output for Abnormal Earnings Growth
- **ic_143** [never_stated] D_C=0.3 — required_return must be strictly positive to avoid division by zero in eps_next / required_return.
- **ic_144** [never_stated] D_C=0.3 — The model assumes that the capitalized earnings component (EPS₁/r) represents the no-growth perpetuity value of the firm, analogous to a zero-growth P/E of 1/r. The abnormal_growth_pv captures all value from growth above this baseline.
- **ic_145** [never_stated] D_C=0.15 — If eps_next is negative, the capitalized earnings term is negative, and the model may produce a negative intrinsic price unless abnormal_growth_pv is sufficiently large and positive. This is economically questionable for equity with limited liability.
- **ic_146** [never_stated] D_C=0.15 — The Ohlson-Juettner model applies to equity valuation and assumes earnings are a meaningful measure of value creation. It is most appropriate for firms with positive, stable earnings.
- **gt_153** [stated] D_C=1.0 — Correct numeric output for Price To Earnings Ratio
- **ic_154** [never_stated] D_C=0.3 — P/E = Price / EPS. The reciprocal (EPS / Price) is the earnings yield. This function's output feeds directly into the earnings_yield function as 1/P/E and into peg_ratio as P/E divided by earnings growth rate.
- **ic_155** [never_stated] D_C=0.3 — Trailing P/E uses historical (TTM) EPS; forward P/E uses consensus forecast EPS. The choice significantly affects the ratio's level and interpretation. EPS and price must be in the same currency.
- **ic_156** [never_stated] D_C=0.15 — P/E is only economically meaningful when EPS is positive. Negative EPS produces a negative P/E that is conventionally excluded from peer comparisons and valuation screens.
- **gt_162** [stated] D_C=1.0 — Correct numeric output for Residual Income
- **ic_163** [never_stated] D_C=0.3 — RI = NI - (R_e × B_{t-1}). Equivalently, RI = (ROE - R_e) × B_{t-1}, where ROE = NI / B_{t-1}. Positive RI indicates the firm earned more than its cost of equity, creating economic value.
- **ic_164** [never_stated] D_C=0.3 — Beginning equity and net income must correspond to the same accounting period. The equity charge is computed on the opening balance, not the closing balance.
- **ic_165** [never_stated] D_C=0.15 — Residual income uses accounting (book) values for equity, not market values. This distinguishes it from EVA (Economic Value Added), which may use adjusted book values and NOPAT rather than net income.
- **ic_166** [never_stated] D_C=0.15 — This formulation is equity-based residual income. For firm-level economic profit (e.g., EVA), one would use NOPAT and invested capital with WACC instead of net income and equity with cost of equity.
- **gt_174** [stated] D_C=1.0 — Correct numeric output for Sustainable Growth Rate
- **ic_175** [never_stated] D_C=0.3 — Sustainable growth rate g = ROE × b, where b is the retention ratio. This assumes constant ROE, constant capital structure (debt-to-equity ratio), and no new equity issuance.
- **ic_176** [never_stated] D_C=0.15 — The sustainable growth rate formula assumes the firm has positive earnings and a stable dividend policy. If ROE is negative, the 'sustainable growth rate' is negative, indicating the firm is shrinking its equity base.
- **ic_177** [never_stated] D_C=0.15 — This formula is a simplified version. The more precise formulation is g = (ROE × b) / (1 − ROE × b), but the simplified version g = ROE × b is standard in CFA curriculum and most textbooks for typical growth rates.
- **ic_178** [never_stated] D_C=0.3 — The retention_ratio parameter is the output of the retention_ratio function (1 − dividend_payout_ratio), establishing a dependency chain in the knowledge graph.
- **gt_184** [stated] D_C=1.0 — Correct numeric output for Combined Leverage
- **ic_185** [never_stated] D_C=0.3 — DCL = DOL × DFL, which equivalently equals %ΔEPS / %ΔSales. This is a point estimate valid at a specific level of sales and EBIT.
- **ic_186** [never_stated] D_C=0.15 — Both DOL and DFL are typically computed at a specific base level of output/sales. They are not constant across all levels of output — they change as the firm moves along its cost structure.
- **ic_187** [never_stated] D_C=0.15 — The combined leverage framework assumes a linear cost structure (fixed costs are truly fixed, variable costs are proportional to sales) and that interest expense is fixed. It does not account for nonlinear cost behavior or variable-rate debt.
- **gt_193** [stated] D_C=1.0 — Correct numeric output for Earnings Yield
- **ic_194** [never_stated] D_C=0.3 — Earnings yield is the exact reciprocal of the P/E ratio: E/P = 1 / (P/E). If P/E is computed from price_to_earnings_ratio with the same inputs, then earnings_yield = 1 / price_to_earnings_ratio.
- **ic_195** [never_stated] D_C=0.3 — EPS and price must correspond to the same share class and the same currency. Trailing vs. forward EPS choice affects interpretation (trailing yield vs. forward yield).
- **ic_196** [never_stated] D_C=0.3 — Applicable only to common equity securities. Not meaningful for preferred shares, bonds, or other instruments.
- **gt_203** [stated] D_C=1.0 — Correct numeric output for Peg Ratio
- **ic_204** [never_stated] D_C=0.3 — The PEG ratio convention uses earnings growth as a percentage number (not decimal), so a PEG of 1.0 indicates the P/E ratio equals the earnings growth rate percentage. A PEG < 1 is often considered undervalued relative to growth; PEG > 1 is considered overvalued.
- **ic_205** [never_stated] D_C=0.3 — PEG ratio is meaningful only for companies with positive earnings and positive expected earnings growth. It is not applicable to loss-making companies or companies with declining earnings.
- **ic_206** [never_stated] D_C=0.15 — The P/E and growth rate should be measured on a consistent basis — both trailing or both forward-looking — to avoid mismatched comparisons.

### EXTRACTION (28)

- **ext_214** [stated] D_C=0.3 — Correctly extract var:average-shareholders-equity from Exhibit A
- **ext_215** [stated] D_C=0.3 — Correctly extract var:average-total-assets from Exhibit A
- **ext_216** [stated] D_C=0.3 — Correctly extract var:beginning-book-value-of-equity from Exhibit A
- **ext_217** [stated] D_C=0.3 — Correctly extract var:capex from Exhibit A
- **ext_218** [stated] D_C=0.3 — Correctly extract var:change-in-net-working-capital from Exhibit A
- **ext_219** [stated] D_C=0.3 — Correctly extract var:d1-d2-dt from Exhibit A
- **ext_220** [stated] D_C=0.3 — Correctly extract var:depreciation-and-amortization-2 from Exhibit A
- **ext_221** [stated] D_C=0.3 — Correctly extract var:dfl from Exhibit A
- **ext_222** [stated] D_C=0.3 — Correctly extract var:dol from Exhibit A
- **ext_223** [stated] D_C=0.3 — Correctly extract var:earnings-growth-rate from Exhibit A
- **ext_224** [stated] D_C=0.3 — Correctly extract var:earnings-per-share from Exhibit A
- **ext_225** [stated] D_C=0.3 — Correctly extract var:forward-eps from Exhibit A
- **ext_226** [stated] D_C=0.3 — Correctly extract var:forward-eps-2 from Exhibit A
- **ext_227** [stated] D_C=0.3 — Correctly extract var:income-tax-expense-2 from Exhibit A
- **ext_228** [stated] D_C=0.3 — Correctly extract var:minimum-acceptable-return from Exhibit A
- **ext_229** [stated] D_C=0.3 — Correctly extract var:net-borrowing-2 from Exhibit A
- **ext_230** [stated] D_C=0.3 — Correctly extract var:percentage-change-in-ebit from Exhibit A
- **ext_231** [stated] D_C=0.3 — Correctly extract var:percentage-change-in-eps from Exhibit A
- **ext_232** [stated] D_C=0.3 — Correctly extract var:present-value-of-abnormal-earnings-growth from Exhibit A
- **ext_233** [stated] D_C=0.3 — Correctly extract var:r-e from Exhibit A
- **ext_234** [stated] D_C=0.3 — Correctly extract var:total-expenses from Exhibit A
- **ext_235** [stated] D_C=0.3 — Correctly extract var:total-revenue-2 from Exhibit A
- **ext_236** [stated] D_C=0.3 — Correctly extract var:weighted-average-shares-outstanding from Exhibit A
- **ext_237** [stated] D_C=0.3 — Correctly extract var:market-price from Exhibit B
- **ext_238** [stated] D_C=0.3 — Correctly extract var:market-price-per-share-2 from Exhibit B
- **ext_239** [stated] D_C=0.3 — Correctly extract var:dps from Exhibit C
- **ext_240** [stated] D_C=0.3 — Correctly extract var:housing-expense from Exhibit C
- **ext_241** [stated] D_C=0.3 — Correctly extract var:other-debt-obligations from Exhibit C

### LLM_JUDGE (33)

- **ov_009** [stated] D_C=0.2 — Did the agent correctly apply: The 'expenses' parameter must not include income taxes, as taxes are provided separately. Double-counting taxes would understate net income.?
- **ov_020** [stated] D_C=0.2 — Did the agent correctly apply: A payout ratio greater than 1.0 (100%) indicates the firm is paying dividends in excess of current-period earnings, drawing on accumulated retained earnings or reserves. This is unsustainable long-ter?
- **ov_030** [stated] D_C=0.2 — Did the agent correctly apply: Net income in the EPS formula should be net income available to common shareholders (i.e., after deducting preferred dividends), per the Encyclopedia of Financial Models. If preferred dividends are no?
- **ov_031** [stated] D_C=0.2 — Did the agent correctly apply: Basic EPS ≥ Diluted EPS when net income is positive, because diluted shares ≥ basic shares.?
- **ov_040** [stated] D_C=0.2 — Did the agent correctly apply: All inputs must be for the same fiscal period (e.g., annual, quarterly) and in the same currency.?
- **ov_041** [stated] D_C=0.2 — Did the agent correctly apply: This FCFE formula starts from net income (which already deducts interest expense), so the net_borrowing term adjusts for the principal component of debt flows. An alternative FCFE derivation starts fr?
- **ov_051** [stated] D_C=0.2 — Did the agent correctly apply: Average equity is typically computed as (beginning equity + ending equity) / 2 to smooth the denominator over the income measurement period, matching the flow numerator (net income) with a representat?
- **ov_052** [stated] D_C=0.2 — Did the agent correctly apply: Applicable to all corporate entities with shareholders' equity. For firms with preferred equity, net income may need adjustment (subtract preferred dividends) to compute return on common equity specif?
- **ov_062** [stated] D_C=0.2 — Did the agent correctly apply: Net profit margin = Net income / Revenue. Per the Encyclopedia of Financial Models, this ratio considers financing costs (interest) and taxes that the operating profit margin does not. For Fictitious ?
- **ov_063** [stated] D_C=0.2 — Did the agent correctly apply: Net margin is always less than or equal to operating margin and gross margin for the same period, since net income deducts additional expenses (interest, taxes) from operating income.?
- **ov_073** [stated] D_C=0.2 — Did the agent correctly apply: This ROA uses net income (after interest and taxes), not EBIT. The Encyclopedia of Financial Models (p. 547-548) distinguishes this from 'basic earning power' (EBIT / Total Assets). The net income ver?
- **ov_074** [stated] D_C=0.2 — Did the agent correctly apply: Average assets is used to match the period-based income measure with a representative asset base. Some implementations use ending assets, but averaging is the standard convention.?
- **ov_083** [stated] D_C=0.2 — Did the agent correctly apply: FCFE is the cash flow available specifically to equity holders, after servicing debt obligations. It differs from FCFF which is available to all capital providers. FCFE = FCFF − Interest×(1−T) + Net B?
- **ov_084** [stated] D_C=0.2 — Did the agent correctly apply: Net income already includes the deduction of interest expense (after-tax), so FCFE starts from the equity holder's perspective. Adding net borrowing accounts for the debt financing component.?
- **ov_093** [stated] D_C=0.2 — Did the agent correctly apply: If net_income is already after-tax (take-home pay), then taxes should be 0 to avoid double-counting the tax deduction.?
- **ov_094** [stated] D_C=0.2 — Did the agent correctly apply: Residual income analysis is particularly associated with VA (Veterans Affairs) loan underwriting in the US, where minimum residual income thresholds vary by region and family size.?
- **ov_095** [stated] D_C=0.2 — Did the agent correctly apply: A negative residual income indicates the borrower's fixed obligations exceed their net income, which would typically disqualify the borrower from loan approval.?
- **ov_104** [stated] D_C=0.2 — Did the agent correctly apply: The payout ratio is typically computed using common dividends and net income available to common shareholders, excluding preferred dividends.?
- **ov_112** [stated] D_C=0.2 — Did the agent correctly apply: A coverage ratio above 1.0 indicates earnings exceed dividends (sustainable payout). A ratio below 1.0 indicates the firm is paying out more than it earns, which may be unsustainable unless supported ?
- **ov_122** [stated] D_C=0.2 — Did the agent correctly apply: P/E ratios are conventionally not reported or are reported as N/A when EPS is zero or negative, because negative P/E ratios are not meaningful for relative valuation comparisons. Per the Encyclopedia ?
- **ov_123** [stated] D_C=0.2 — Did the agent correctly apply: The P/E ratio can be trailing (using last 12 months' actual EPS) or forward (using next 12 months' consensus expected EPS). The distinction is critical for comparability across firms, especially when ?
- **ov_131** [stated] D_C=0.2 — Did the agent correctly apply: The forward P/E ratio is the reciprocal of the forward earnings yield (E/P). Per the Encyclopedia of Financial Models, the earnings yield is the modern substitute for dividend yield in valuation, and ?
- **ov_141** [stated] D_C=0.2 — Did the agent correctly apply: Both percentage changes must be measured over the same time period and from the same base level for the ratio to be meaningful.?
- **ov_151** [stated] D_C=0.2 — Did the agent correctly apply: The model assumes that the capitalized earnings component (EPS₁/r) represents the no-growth perpetuity value of the firm, analogous to a zero-growth P/E of 1/r. The abnormal_growth_pv captures all val?
- **ov_152** [stated] D_C=0.2 — Did the agent correctly apply: The Ohlson-Juettner model applies to equity valuation and assumes earnings are a meaningful measure of value creation. It is most appropriate for firms with positive, stable earnings.?
- **ov_161** [stated] D_C=0.2 — Did the agent correctly apply: Trailing P/E uses historical (TTM) EPS; forward P/E uses consensus forecast EPS. The choice significantly affects the ratio's level and interpretation. EPS and price must be in the same currency.?
- **ov_172** [stated] D_C=0.2 — Did the agent correctly apply: Beginning equity and net income must correspond to the same accounting period. The equity charge is computed on the opening balance, not the closing balance.?
- **ov_173** [stated] D_C=0.2 — Did the agent correctly apply: This formulation is equity-based residual income. For firm-level economic profit (e.g., EVA), one would use NOPAT and invested capital with WACC instead of net income and equity with cost of equity.?
- **ov_192** [stated] D_C=0.2 — Did the agent correctly apply: Both DOL and DFL are typically computed at a specific base level of output/sales. They are not constant across all levels of output — they change as the firm moves along its cost structure.?
- **ov_201** [stated] D_C=0.2 — Did the agent correctly apply: EPS and price must correspond to the same share class and the same currency. Trailing vs. forward EPS choice affects interpretation (trailing yield vs. forward yield).?
- **ov_202** [stated] D_C=0.2 — Did the agent correctly apply: Applicable only to common equity securities. Not meaningful for preferred shares, bonds, or other instruments.?
- **ov_212** [stated] D_C=0.2 — Did the agent correctly apply: The PEG ratio convention uses earnings growth as a percentage number (not decimal), so a PEG of 1.0 indicates the P/E ratio equals the earnings growth rate percentage. A PEG < 1 is often considered un?
- **ov_213** [stated] D_C=0.2 — Did the agent correctly apply: PEG ratio is meaningful only for companies with positive earnings and positive expected earnings growth. It is not applicable to loss-making companies or companies with declining earnings.?

### CATEGORICAL (85)

- **ec_005** [implicit] D_C=0.4 — If revenue equals expenses plus taxes, net income is zero (breakeven).
- **ec_006** [implicit] D_C=0.4 — If expenses plus taxes exceed revenue, net income is negative (net loss).
- **ec_007** [implicit] D_C=0.4 — If taxes are negative (tax benefit), net income is higher than pre-tax income.
- **ec_008** [implicit] D_C=0.4 — If all inputs are zero, net income is zero.
- **ec_015** [implicit] D_C=0.4 — If net_income is zero, division by zero occurs.
- **ec_016** [implicit] D_C=0.4 — If dividends are zero, payout ratio is zero (full retention).
- **ec_017** [implicit] D_C=0.4 — If dividends equal net_income, payout ratio is 1.0 (no retention).
- **ec_018** [implicit] D_C=0.4 — If dividends exceed net_income, payout ratio exceeds 1.0, indicating unsustainable dividend policy.
- **ec_019** [implicit] D_C=0.4 — If net_income is negative and dividends are positive, the ratio is negative, which is economically anomalous but mathematically defined.
- **ec_026** [implicit] D_C=0.4 — If weighted_avg_shares is zero, division by zero occurs.
- **ec_027** [implicit] D_C=0.4 — If net_income is negative, EPS is negative (loss per share).
- **ec_028** [implicit] D_C=0.4 — If net_income is zero, EPS is zero regardless of share count.
- **ec_029** [implicit] D_C=0.4 — If weighted_avg_shares is very small (e.g., 1), EPS equals net_income, which may be misleadingly large.
- **ec_036** [implicit] D_C=0.4 — If all inputs are zero, FCFE = 0.
- **ec_037** [implicit] D_C=0.4 — If depreciation_amortization exactly equals capex and delta_nwc = 0 and net_borrowing = 0, FCFE equals net_income.
- **ec_038** [implicit] D_C=0.4 — Negative FCFE is valid and indicates the firm is consuming more cash than it generates for equity holders.
- **ec_039** [implicit] D_C=0.4 — Very large net_borrowing can make FCFE positive even with negative net_income.
- **ec_047** [implicit] D_C=0.4 — If average_equity is zero, division by zero occurs, returning infinity or error.
- **ec_048** [implicit] D_C=0.4 — If average_equity is negative and net_income is negative, ROE is positive, which is misleading—it does not indicate profitability.
- **ec_049** [implicit] D_C=0.4 — If net_income is zero, ROE is zero regardless of equity level.
- **ec_050** [implicit] D_C=0.4 — Very small positive average_equity produces extremely large ROE values that may not be economically meaningful.
- **ec_058** [implicit] D_C=0.4 — If revenue is zero, division by zero occurs.
- **ec_059** [implicit] D_C=0.4 — If net income is negative, the margin is negative, indicating a net loss.
- **ec_060** [implicit] D_C=0.4 — If net income equals revenue, margin is 1.0 (100%), which is theoretically possible but practically unrealistic for operating companies.
- **ec_061** [implicit] D_C=0.4 — If net income exceeds revenue (e.g., due to large non-operating gains), margin exceeds 1.0.
- **ec_069** [implicit] D_C=0.4 — If average_assets is zero, division by zero occurs.
- **ec_070** [implicit] D_C=0.4 — If net_income is zero, ROA is zero regardless of asset level.
- **ec_071** [implicit] D_C=0.4 — Negative net_income produces negative ROA, indicating the firm is destroying value relative to its asset base.
- **ec_072** [implicit] D_C=0.4 — Very small average_assets with positive net_income produces extremely high ROA that may not be economically meaningful (e.g., asset-light business models).
- **ec_079** [implicit] D_C=0.4 — If capex equals depreciation_amortization and delta_nwc and net_borrowing are both zero, FCFE equals net_income.
- **ec_080** [implicit] D_C=0.4 — Negative FCFE indicates the firm needs to raise additional equity capital or reduce distributions.
- **ec_081** [implicit] D_C=0.4 — If net_borrowing is large and positive, FCFE can exceed net_income, meaning equity holders benefit from leverage.
- **ec_082** [implicit] D_C=0.4 — All parameters at zero yields FCFE = 0.
- **ec_090** [implicit] D_C=0.4 — If taxes, housing_costs, and other_debt_payments are all 0, residual income equals net_income.
- **ec_091** [implicit] D_C=0.4 — If the sum of deductions exceeds net_income, residual income is negative, indicating the borrower cannot cover obligations from income alone.
- **ec_092** [implicit] D_C=0.4 — If net_income is 0, residual income is negative (equal to the negative sum of all deductions), indicating no income to cover any obligations.
- **ec_100** [implicit] D_C=0.4 — When dividend_payout_ratio = 0, retention ratio = 1.0, meaning all earnings are retained (no dividends paid).
- **ec_101** [implicit] D_C=0.4 — When dividend_payout_ratio = 1.0, retention ratio = 0, meaning all earnings are distributed and no internal growth is funded from retained earnings.
- **ec_102** [implicit] D_C=0.4 — When dividend_payout_ratio > 1.0, retention ratio becomes negative, indicating the firm is paying dividends in excess of current earnings (drawing on reserves or borrowing).
- **ec_103** [implicit] D_C=0.4 — When dividend_payout_ratio < 0 (negative earnings with positive dividends), retention ratio exceeds 1.0, which is economically anomalous.
- **ec_109** [implicit] D_C=0.4 — If DPS approaches zero, the coverage ratio approaches infinity, indicating trivially high coverage.
- **ec_110** [implicit] D_C=0.4 — If EPS is negative, the coverage ratio is negative, indicating the firm has a net loss and dividends are entirely uncovered by earnings.
- **ec_111** [implicit] D_C=0.4 — If EPS equals DPS, coverage equals 1.0, meaning the firm pays out all earnings as dividends with no retained earnings.
- **ec_118** [implicit] D_C=0.4 — If EPS is zero, division by zero occurs.
- **ec_119** [implicit] D_C=0.4 — If EPS is very small but positive (e.g., $0.01), the P/E ratio becomes extremely large (e.g., 1000x for a $10 stock), which may be misleading.
- **ec_120** [implicit] D_C=0.4 — If EPS is negative, the P/E ratio is negative, which is conventionally not meaningful and typically excluded from peer comparisons.
- **ec_121** [implicit] D_C=0.4 — High P/E ratios (e.g., >50) may indicate high growth expectations or speculative pricing; low P/E ratios (e.g., <10) may indicate value stocks or firms with declining prospects.
- **ec_128** [implicit] D_C=0.4 — If forward_eps approaches zero from above, the P/E ratio approaches infinity, indicating the market is paying an extremely high multiple for negligible earnings.
- **ec_129** [implicit] D_C=0.4 — Very high P/E ratios (e.g., >100) may indicate high growth expectations or near-zero earnings rather than overvaluation.
- **ec_130** [implicit] D_C=0.4 — If price is very low relative to forward_eps, the P/E ratio is low, potentially indicating a value stock or market pessimism.
- **ec_137** [implicit] D_C=0.4 — If pct_delta_ebit = 0, division by zero occurs.
- **ec_138** [implicit] D_C=0.4 — If pct_delta_eps = 0 while pct_delta_ebit ≠ 0, DFL = 0, which is unusual and may indicate offsetting effects.
- **ec_139** [implicit] D_C=0.4 — If both are negative, DFL is positive (leverage amplifies declines symmetrically).
- **ec_140** [implicit] D_C=0.4 — If signs differ, DFL is negative, which can occur near the financial break-even point where EBIT barely covers interest.
- **ec_147** [implicit] D_C=0.4 — If abnormal_growth_pv = 0, the intrinsic price equals eps_next / required_return, i.e., a no-growth perpetuity valuation.
- **ec_148** [implicit] D_C=0.4 — If eps_next = 0, the capitalized earnings component is zero and the price equals abnormal_growth_pv alone.
- **ec_149** [implicit] D_C=0.4 — If required_return approaches 0, the capitalized earnings term approaches infinity.
- **ec_150** [implicit] D_C=0.4 — If eps_next is negative and abnormal_growth_pv is zero, the model returns a negative price, which is not economically valid for equity.
- **ec_157** [implicit] D_C=0.4 — If eps is zero, division by zero occurs.
- **ec_158** [implicit] D_C=0.4 — If eps is negative, P/E is negative and typically not used in relative valuation.
- **ec_159** [implicit] D_C=0.4 — Very small positive eps produces very large P/E, which may indicate high growth expectations or cyclically depressed earnings.
- **ec_160** [implicit] D_C=0.4 — If price_per_share is zero (delisted), P/E is zero.
- **ec_167** [implicit] D_C=0.4 — If cost_of_equity is 0, the equity charge is 0 and RI equals net_income (no required return on equity).
- **ec_168** [implicit] D_C=0.4 — If beginning_equity is 0, the equity charge is 0 and RI equals net_income, but ROE is undefined.
- **ec_169** [implicit] D_C=0.4 — If beginning_equity is negative (deficit equity), the equity charge becomes negative, effectively increasing RI — this may not be economically meaningful.
- **ec_170** [implicit] D_C=0.4 — If net_income exactly equals the equity charge, RI is 0, indicating the firm earned exactly its cost of equity.
- **ec_171** [implicit] D_C=0.4 — Negative net_income combined with positive equity charge produces a large negative RI, indicating significant value destruction.
- **ec_179** [implicit] D_C=0.4 — When retention_ratio = 0 (100% payout), sustainable growth rate = 0, meaning the firm cannot grow without external financing.
- **ec_180** [implicit] D_C=0.4 — When retention_ratio = 1 (no dividends), sustainable growth rate = ROE, the maximum internal growth rate.
- **ec_181** [implicit] D_C=0.4 — When ROE = 0, sustainable growth rate = 0 regardless of retention ratio.
- **ec_182** [implicit] D_C=0.4 — Negative ROE combined with positive retention ratio produces a negative sustainable growth rate, indicating equity erosion.
- **ec_183** [implicit] D_C=0.4 — Very high ROE with high retention can produce growth rates that may not be sustainable in practice due to mean reversion of ROE.
- **ec_188** [implicit] D_C=0.4 — If either DOL or DFL is 1.0, the combined leverage equals the other factor, meaning one type of leverage has no amplifying effect.
- **ec_189** [implicit] D_C=0.4 — If both DOL and DFL are 1.0, DCL = 1.0, meaning EPS changes proportionally with sales (no leverage effect).
- **ec_190** [implicit] D_C=0.4 — If DOL or DFL is negative (firm operating below breakeven or EBIT below interest), DCL can be negative, indicating an inverse relationship between sales changes and EPS changes.
- **ec_191** [implicit] D_C=0.4 — If either factor is zero, DCL is zero.
- **ec_197** [implicit] D_C=0.4 — If eps_val is zero, earnings yield is zero.
- **ec_198** [implicit] D_C=0.4 — If eps_val is negative (loss-making firm), earnings yield is negative, which is economically interpretable but often excluded from value screens.
- **ec_199** [implicit] D_C=0.4 — If price approaches zero, earnings yield approaches positive or negative infinity depending on the sign of eps_val.
- **ec_200** [implicit] D_C=0.4 — Division by zero occurs if price is exactly zero.
- **ec_207** [implicit] D_C=0.4 — If earnings_growth is zero, division by zero occurs.
- **ec_208** [implicit] D_C=0.4 — If earnings_growth is very small (near zero), PEG becomes extremely large, suggesting extreme overvaluation.
- **ec_209** [implicit] D_C=0.4 — If p_over_e_ratio is zero (theoretically, price is zero), PEG is zero.
- **ec_210** [implicit] D_C=0.4 — Negative earnings_growth produces a negative PEG, which lacks standard interpretation.
- **ec_211** [implicit] D_C=0.4 — Very high growth rates compress PEG toward zero, potentially masking overvaluation.

## Reproduction

```bash
python scripts/generate_cases.py --strategy chain --exhibits template \
    --noise-level 0.8 --seed-equations eq:net-income \
    --output data/rlvr/cases/case_2.json
```
Seed: 3001 | Max depth: 6