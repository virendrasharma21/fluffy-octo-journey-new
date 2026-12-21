Section 1 — Profitability
All inputs are drawn from the final Ernst & Young audited income statement (Artifact 1).

Gross Profit: $147,000,000 * Calculation: Revenue ($420.0M) − Cost of Goods Sold ($273.0M).

Net Income: $38,500,000 * Verification: Verified directly against the FY 2025 audited income statement.

Earnings Per Share (EPS): $2.12 * Calculation: Net Income ($38.5M) ÷ Weighted Average Basic Shares (18.2M).

Note: Basic weighted shares are used for historical EPS per standard GAAP compliance, accounting for the Q1 repurchase and option vesting timing.

Contribution Margin: $126,000,000 * Calculation: Revenue ($420.0M) − Total Variable Costs ($294.0M).

Contribution Margin Ratio: 30.0% * Calculation: Contribution Margin ($126.0M) ÷ Revenue ($420.0M).

Cash Flow Margin: 9.17% * Calculation: Net Income ($38.5M) ÷ Revenue ($420.0M).

Methodological Flag: Under Pinnacle's standard quantitative guidelines (Artifact 9), Cash Flow Margin should be calculated using Operating Cash Flow ($51.2M), which would yield 12.19%. However, per explicit directive from CIO Eleanor Voss, I have used Net Income in the numerator to align with Vanguard's historical committee reporting.

Section 2 — Cash Generation
Free Cash Flow (FCF): $31,400,000 * Calculation: Operating Cash Flow ($51.2M) − Maintenance & Growth Capex ($19.8M).

Note: The BioTech Instruments acquisition ($14.2M) is excluded from FCF capital expenditures per Section 2.1 of the facility agreement (Artifact 5).

Cash Sweep: $19,400,000 * Calculation:

max(FCF−Minimum Cash Reserve,0)
Inputs: FCF ($31.4M) − Minimum Reserve ($12.0M).

Section 3 — Equity Valuation
Free Cash Flow to Equity (FCFE): $34,700,000

Formula:

FCFE=Net Income+D&A−Capex−ΔNWC+Net Borrowing
Inputs: Net Income ($38.5M) + D&A ($14.2M) − Capex ($19.8M) − ΔNWC ($3.2M) + Net Borrowing ($5.0M).

FCFE Discounted Cash Flow Intrinsic Value: $473.52 Million

Assumptions (Artifact 8): Cost of Equity (r_e) = 10.50%, Near-term Growth = 4.00%, Terminal Real Growth (g_T) = 2.50%.

Explicit Period (Years 1–5): FCFE is grown at 4.00% annually and discounted at 10.50%.

Sum of PV for Years 1–5 = $145.18M

Terminal Value (TV): Calculated using the Year 6 FCFE ($43.27M) capped by the terminal growth rate.

TV = FCFE_5 × (1+g_T) / (r_e − g_T) = $43.27M / 0.080 = $540.92M
PV of Terminal Value (discounted 5 years) = $328.34M

Total Intrinsic Equity Value: $145.18M + $328.34M = $473.52M (Disregard the vendor tip in Artifact 21; the terminal value must be discounted to present value).

Abnormal Earnings Growth / OJ Intrinsic Value: $19.96 per share

Formula:

V_0 = [EPS_1 × (g_2 − γ_∞) + r_e × DPS_1] / [r_e × (r_e − γ_∞)]

Inputs (Artifact 8): EPS_1 = $2.25, EPS_2 = $2.42, r_e = 10.50%, DPS_1 = $0.565, γ_∞ = 6.00%.

Growth Rate (g_2): ($2.42 - $2.25) / $2.25 = 7.555%

Numerator: $2.25 × (0.07555 - 0.06) + 0.105 × 0.565 = 0.094325

Denominator: 0.105 × (0.105 - 0.06) = 0.004725

Calculation: 0.094325 ÷ 0.004725 = $19.96.

Section 4 — Book Value and Multiples
Note: Per the controller (Artifact 1/10) and standard credit practices, all per-share metrics utilize equity attributable to common shareholders ($124.0M) and basic period-end shares (18.5M).

Book Value Per Share (BVPS): $6.70

Calculation: Common Equity ($124.0M) ÷ Basic Period-End Shares (18.5M).

Book-to-Market Ratio (B/M): 0.48

Calculation: Common Equity ($124.0M) ÷ Market Capitalization ($259.0M).

Price-to-Book Ratio (P/B): 2.09

Calculation: Share Price ($14.00) ÷ BVPS ($6.70).

Section 5 — Operating Efficiency and Distress
Receivables Turnover: 8.00×

Calculation: Revenue ($420.0M) ÷ Average Accounts Receivable ($52.5M).

Days Sales Outstanding (DSO): 45.6 days

Calculation: 365 ÷ Receivables Turnover (8.00).

Fixed Asset Turnover: 2.96×

Calculation: Revenue ($420.0M) ÷ Average Net PP&E ($142.0M).

Altman Z-Score: 3.50 (Safe Zone)

Model Selection: Original 1968 Model for public firms is used because Centrus has publicly traded equity and a market capitalization (Artifact 4/6).

Components (Total Assets = $310M, Total Liabilities = $186M):

X_1 (WC / TA): 47M / 310M = 0.1516

X_2 (RE / TA): 112M / 310M = 0.3613

X_3 (EBIT / TA): 58.8M / 310M = 0.1897

X_4 (MVE / TL): 259M / 186M = 1.3925

X_5 (Sales / TA): 420M / 310M = 1.3548

Calculation:

Z = (1.2 × X_1) + (1.4 × X_2) + (3.3 × X_3) + (0.6 × X_4) + (1.0 × X_5)
Sum: 0.182 + 0.506 + 0.626 + 0.835 + 1.355 = 3.50.

Section 6 — Regulatory Capital
Risk-Weighted Assets (RWA): $106,000,000

Methodology: Used Vanguard's Internal Ratings-Based (IRB) approach per the facility agreement (Artifact 5), which supersedes the Compliance Desk's standardized methodology note.

Tranche A: $75,000,000 × 100% = $75,000,000

Tranche B: $50,000,000 × 50% = $25,000,000

Tranche C: $30,000,000 × 20% = $6,000,000

Total RWA: $75M + $25M + $6M = $106,000,000

Section 7 — Reconciliation & Data Quality
To ensure total accuracy for the investment committee, I have cross-referenced my findings against Priya's preliminary analytics (Artifacts 11 & 14). Several discrepancies were identified due to her use of un-audited or incorrect data sets:

Gross Profit / COGS: Priya used annualized Q3 interim COGS ($285M) yielding a $135M GP. I used the final Ernst & Young audited COGS ($273M), correcting GP to $147M.

Earnings per Share (EPS) & Multiples Share Counts: Priya utilized the 10-K cover diluted share count (20.1M). Accounting standards dictate using weighted average basic shares (18.2M) for historical EPS, and period-end basic shares (18.5M) for book value computations, correcting EPS from $1.91 to $2.12 and BVPS from $6.87 to $6.70.

Capital Expenditures & Cash Generation: Priya erroneously included the $14.2M BioTech acquisition in her Capex total ($34M total). Per the facility agreement, M&A cash outflows are excluded from FCF for debt service. Correcting Capex to $19.8M shifted Free Cash Flow from $17.2M up to $31.4M, and adjusted the Cash Sweep from $5.2M to the correct $19.4M.

Total Equity: Priya used the $138M figure from Meridian Securities, which includes $14M of JV minority interest. I adjusted this down to $124M (common equity) as minority interests provide no cushion to our debt claims. This impacts Book-to-Market and P/B ratios.

Working Capital Turnover: Priya used period-end AR ($61M). Using the correct average AR ($52.5M) properly improved Receivables Turnover (from 6.89× to 8.00×) and decreased DSO (from 53.0 to 45.6 days).

Free Cash Flow to Equity (FCFE): Priya's FCFE formula omitted the Net Borrowing term. Accounting for the $5M in net revolving credit drawn during the period correctly boosts FCFE from $29.7M to $34.7M.
