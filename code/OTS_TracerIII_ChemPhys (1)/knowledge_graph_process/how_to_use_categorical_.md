# Categorical Parameters (from how_used in dkg_enriched.json)

Total: 63 parameters with quoted options in how_used

| # | Equation | Parameter | Options | Default (DKG how_used) | Default (Python file) |
|---|----------|-----------|---------|----------------------|---------------------|
| 1 | Adf Unit Root Test | regression | `c`, `ct`, `ctt`, `n` | --- | `'c'` |
| 2 | Annualized Return Cagr | period | `daily`, `weekly`, `monthly` | --- | `'daily'` |
| 3 | Annualized Volatility | period | `daily`, `weekly`, `monthly` | --- | `'daily'` |
| 4 | Ar 1 | constant | `c`, `n` | --- | `True` |
| 5 | Ar 1 V2 | constant | `c`, `n` | --- | `True` |
| 6 | Arrival Price Slippage | arrival_price | `decision price`, `arrival price` | --- | --- |
| 7 | Average Loan Age | loan_ages | `the number of months since the mortgage was originated.`, `t`, `s age when applying the PSA benchmark, though ` | --- | --- |
| 8 | Average True Range Atr | timeperiod | `s smoothing method. The initial ATR value (at index timeperiod-1) is the simple arithmetic mean of the first `, ` True Range values. Subsequent values use the recursive formula: ATR_t = (ATR_{t-1} * (timeperiod-1) + TR_t) / timeperiod, which is equivalent to an exponential moving average with alpha = 1/timeperiod. Default is 14, per Wilder` | `14` | `14` |
| 9 | Bachelier Option Price | option_type | `call`, `put` | --- | `'call'` |
| 10 | Bid Ask Spread | ask_price | `s sell side. As stated in the Encyclopedia of Financial Models, the ask price is `, ` and the difference between ask and bid prices constitutes ` | --- | --- |
| 11 | Black 76 Option Price | option_type | `call`, `put` | --- | `'call'` |
| 12 | Black Swaption Price | option_type | `payer`, `receiver` | --- | `'payer'` |
| 13 | Black Litterman Posterior Mean | Q | `Asset 1 will return 1.5%`, `Asset 3 will outperform Asset 2 by 4%` | --- | --- |
| 14 | Calmar Ratio | period | `daily`, `monthly`, `yearly` | --- | `'daily'` |
| 15 | Capital Conservation Buffer | cet1_ratio | `s Common Equity Tier 1 capital ratio, defined as CET1 capital (common stock, issuance surplus, retained earnings, AOCI, less deductions for intangible assets and deferred tax assets) divided by total risk-weighted assets. Per Basel III and the CFA curriculum, CET1 capital is `, ` funds at risk of loss in the event of insolvency.` | --- | --- |
| 16 | Carhart 4 Factor Model | returns | `excess_return`, `MKT`, `SMB`, `HML`, `MOM` | --- | --- |
| 17 | Carhart 4 Factor Model | factor_returns | `MKT`, `SMB`, `HML`, `MOM`, `returns`, `returns` | --- | --- |
| 18 | Cash Sweep | required_cash | `minimum cash balance`, `cash floor.` | --- | --- |
| 19 | Catch Up Distribution | gp_carry_pct | `s carried interest percentage, representing the target share of total fund profits that the GP is entitled to receive. In the standard `, ` model, this is 0.20 (20%). The catch-up mechanism is designed to bring the GP` | --- | --- |
| 20 | Cost Of Equity Capm | beta | `s returns with the market portfolio`, `s returns. Per the CAPM, beta measures the sensitivity of the stock` | --- | --- |
| 21 | Delinquency Trigger | threshold | `s pooling and servicing agreement (PSA) or indenture. When the pool`, `dictate cash flow distributions within individual transactions.` | --- | --- |
| 22 | Downside Deviation | mar | `s framework, this is the investor-specified target return that separates `, ` volatility (above MAR) from ` | `0` | `0.0` |
| 23 | Effective Spread | mid_price | `fair`, `no-trade` | --- | --- |
| 24 | Equity Contribution | existing_cash | `s balance sheet that is available to fund the transaction, reducing the amount of external financing (debt + equity) required. This is sometimes called `, ` or ` | `0` | `0.0` |
| 25 | Equivalent Annual Annuity Eaa | n | `s economic life or useful life. This is the total number of equal annuity payments over which the NPV is spread. It corresponds to `, ` in the CFA curriculum`, `N` | --- | --- |
| 26 | Expected Future Lifetime | life_table | `ages`, `lx` | --- | --- |
| 27 | Force Of Mortality | life_table | `ages`, `lx` | --- | --- |
| 28 | Funds Transfer Pricing Spread V2 | internal_transfer_rate | `s treasury or ALM function, expressed as a decimal. This rate represents the cost of funds (for assets) or the credit for funds (for liabilities) that treasury assigns to the business unit based on the matched-maturity funding cost or a transfer pricing curve. It separates interest rate risk (retained by treasury) from credit/business risk (retained by the business unit). For a loan, this is the rate at which treasury `, ` funds to the business unit; for a deposit, this is the rate at which treasury ` | --- | --- |
| 29 | Fx Option Garman Kohlhagen | option_type | `call`, `put` | --- | `'call'` |
| 30 | Garman Klass Volatility | open_price | `open_price`, `s built-in ` | --- | --- |
| 31 | Holt Winters Seasonality | trend | `add`, `mul` | --- | `'add'` |
| 32 | Holt Winters Seasonality | seasonal | `add`, `mul` | --- | `'add'` |
| 33 | Hull White Model | a | `a`, `a` | --- | --- |
| 34 | Implementation Shortfall | arrival_price | `paper portfolio`, `use prices occurring before or at the decision to trade as the benchmark` | --- | --- |
| 35 | Implied Volatility | option_type | `call`, `put` | --- | `'call'` |
| 36 | Kpss Stationarity Test | regression | `c`, `ct` | --- | `'c'` |
| 37 | Loan Amortization Schedule Identity | principal_paid | `s loan payment, computed as the total periodic payment minus the interest component for that period. Per the Encyclopedia of Financial Models: `, ` This is the amount by which the outstanding loan balance is reduced in the current period, also referred to as `, ` or ` | --- | --- |
| 38 | Loan Loss Coverage Ratio | loan_loss_reserves | `s balance sheet to absorb expected credit losses. Per the CFA curriculum, loans are `, ` This is a contra-asset representing management` | --- | --- |
| 39 | Lookback Option Price | option_type | `call`, `put` | --- | `'call'` |
| 40 | Option Value | option_type | `call`, `put` | --- | `'call'` |
| 41 | Money Weighted Return Mwrr | cashflows | `s perspective (contributions, purchases) and positive values represent cash inflows (distributions, withdrawals, ending portfolio value). The first element (CF_0) is typically the initial investment (negative), and the last element typically includes the terminal portfolio value (positive). This follows the CFA curriculum convention where `, ` and ` | --- | --- |
| 42 | Naive Bayes Classifier | y_train | `good credit`, `bad credit` | --- | --- |
| 43 | Net Debt At Entry | cash_acquired | `s balance sheet at the time of closing that is acquired by the buyer as part of the transaction. In LBO modeling, this cash effectively reduces the net debt burden because it can be used to pay down debt or fund operations. This is sometimes referred to as `, ` or ` | --- | --- |
| 44 | Npl Ratio | gross_loans | `s balance sheet before deducting the allowance for loan losses. Includes both consumer and corporate loans, performing and nonperforming. Per the CFA curriculum (Exhibit 14), Citigroup`, `Loans, net of unearned income` | --- | --- |
| 45 | P Over E Ratio | eps | ` actual earnings) or forward (next twelve months`, `good stocks having higher P/Es and bad stocks generally having lower P/Es` | --- | --- |
| 46 | Parabolic Sar | maximum | `acceleration`, `acceleration` | `0` | `0.2` |
| 47 | Plus Directional Indicator Plusdi | timeperiod | `s smoothing is equivalent to an exponential moving average with a decay factor of (timeperiod - 1)/timeperiod. The default value of 14 follows Wilder`, `New Concepts in Technical Trading Systems` | --- | `14` |
| 48 | Prepayment Speed Psa | month | `t`, `the number of months since the mortgage was originated.`, `ramp` | --- | --- |
| 49 | Return On Equity Roe | average_equity | ` equity over the reporting period, typically computed as (beginning shareholders`, ` equity) / 2. Shareholders` | --- | --- |
| 50 | Rho | option_type | `call`, `put` | --- | `'call'` |
| 51 | Solvency Ratio | available_capital | `s available capital, also known as `, ` under Solvency II or ` | --- | --- |
| 52 | Stochastic Rsi | timeperiod | `s smoothing method, before the stochastic normalization is applied. This is the `, ` in the n-period RSI that serves as the input to the stochastic formula. Default is 14, consistent with Wilder` | `14` | `14` |
| 53 | Survival Function | **params | `B`, `c` | --- | --- |
| 54 | Theta | option_type | `c`, `p` | --- | `'c'` |
| 55 | Trinomial Tree Option Value | option_type | `call`, `put` | --- | `'call'` |
| 56 | Trinomial Tree Option Value | exercise | `european`, `american`, `american` | --- | `'european'` |
| 57 | Tvpi | paid_in_capital | `paid-in capital`, `contributed capital.` | --- | --- |
| 58 | Upside Capture | benchmark_returns | `up-market`, `s average return during those periods. The benchmark is typically a broad market index appropriate for the portfolio` | --- | --- |
| 59 | Variance Ratio Test | q | `k`, `q` | --- | `2` |
| 60 | Vc Liquidation Preference Payout | participating | `straight`, `double-dip` | --- | `False` |
| 61 | Vega | option_type | `c`, `p` | --- | `'c'` |
| 62 | Weighted Moving Average Wma | period | `period`, `period - 1` | `10` | `10` |
| 63 | Zero Coupon Bond Price | compounding | `discrete`, `continuous` | --- | `'discrete'` |
