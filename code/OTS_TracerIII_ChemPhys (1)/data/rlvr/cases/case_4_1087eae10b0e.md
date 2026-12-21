# Case 3: 1087eae10b0e

**Domain:** Asset management & portfolio optimization, Banking, consumer lending & project finance, Corporate finance & capital budgeting, Corporate finance, valuation & capital budgeting, Equity valuation & asset pricing

**Chain (12 steps):** Cost Of Equity Capm → Security Market Line → Weighted Average Cost Of Capital Wacc → Alpha → Economic Value Added Eva → Terminal Value Gordon Growth → Appraisal Ratio → Adjusted Present Value Apv → Equivalent Annual Annuity Eaa → Profitability Index → Loan Life Coverage Ratio → Capm Expected Return

| Metric | Value |
|--------|-------|
| Equation steps | 12 |
| Rubric items | 160 |
| Hidden constraints | 50 |
| Exhibits | 5 |
| Difficulty | 0.203 |
| Regime | recovery |
| Jurisdiction | Switzerland |
| Entity | fund |
| Currency | EUR |

## Equation Chain — 12 Steps

### Step 1: Cost Of Equity Capm

`eq:cost-of-equity-capm`

> Computes the required rate of return on equity using the Capital Asset Pricing Model (CAPM), which states that the expected return on an asset equals the risk-free rate plus the asset's beta times the market risk premium. The equity risk premium (market_return - risk_free_rate) should be positive under standard CAPM assumptions, reflecting compensation for bearing systematic risk.

**Formula:** Cost of equity: R_e = R_f + beta * (E[R_m] - R_f)

**Use case:** Applied in Corporate finance, valuation & capital budgeting. Feeds into: weighted_average_cost_of_capital_wacc, alpha. CAPM assumes investors are mean-variance optimizers, markets are frictionless, and all investors have homogeneous expectations. The single-factor model captures only systematic (non-diversifiable) risk.

**Context:** Computes the required rate of return on equity using the Capital Asset Pricing Model (CAPM), which states that the expected return on an asset equals the risk-free rate plus the asset's beta times the market risk premium.

#### Inputs

**`risk_free_rate`** = `0.0586` — *var:risk-free-rate-2*

Definition: The risk-free rate of return per period, used to compute excess returns for both the asset and the market. Per Fabozzi (Financial Econometrics, eq. 5.2), this is r_ft, the observed return on the risk-free asset. Here it is assumed constant across all periods (scalar).

How used: The risk-free rate of return, R_f, representing the theoretical return on an investment with zero default risk and zero reinvestment risk. Typically proxied by the yield on government Treasury securities (e.g., 10-year U.S. Treasury bond yield) matching the investment horizon. In the CAPM formula, it serves as both the base return and the subtrahend in computing the equity risk premium.

Type: rate | Unit: None | Source: market_observable
Valid range: [-0.05, 0.2]
Edge range: [-0.02, 0.05]

- IS NOT `not an annualized rate (must match the return period frequency)`: not an annualized rate (must match the return period frequency)
- IS NOT `not the equity risk premium (which is R_m − R_f)`: not the equity risk premium (which is R_m − R_f)
- IS NOT `not a continuously compounded rate (used as simple subtraction)`: not a continuously compounded rate (used as simple subtraction)
- IS NOT `not a time-varying series (a single scalar applied uniformly)`: not a time-varying series (a single scalar applied uniformly)
- IS NOT `not an annualized rate (must match the periodicity of returns)`: not an annualized rate (must match the periodicity of returns)
- IS NOT `not the risk premium`: not the risk premium
- IS NOT `not the discount rate for equity valuation`: not the discount rate for equity valuation
- IS NOT `not the expected return on the market`: not the expected return on the market
- IS NOT `not an annualized risk-free rate (must match the periodicity of the return series)`: not an annualized risk-free rate (must match the periodicity of the return series)
- IS NOT `not a time series of risk-free rates (it is a single scalar applied uniformly to all periods)`: not a time series of risk-free rates (it is a single scalar applied uniformly to all periods)
- IS NOT `not the Treasury yield directly unless converted to the matching period frequency`: not the Treasury yield directly unless converted to the matching period frequency
- IS NOT `not an annualized risk-free rate (must match the periodicity of the return arrays)`: not an annualized risk-free rate (must match the periodicity of the return arrays)
- IS NOT `not a time-varying series of risk-free rates (this implementation uses a single scalar)`: not a time-varying series of risk-free rates (this implementation uses a single scalar)
- IS NOT `not the expected market risk premium E(R_M) - R_f`: not the expected market risk premium E(R_M) - R_f
- IS NOT `not the portfolio's required return`: not the portfolio's required return
- IS NOT `not a factor risk premium (it is the base rate, not compensation for risk)`: not a factor risk premium (it is the base rate, not compensation for risk)
- IS NOT `not the expected market return`: not the expected market return
- IS NOT `not a per-period rate if factor_risk_premia are annualized (must match periodicity)`: not a per-period rate if factor_risk_premia are annualized (must match periodicity)
- IS NOT `not a continuously compounded rate (used additively)`: not a continuously compounded rate (used additively)
- IS NOT `not the cost of equity`: not the cost of equity
- IS NOT `not a factor risk premium`: not a factor risk premium
- IS NOT `not the discount rate for DCF valuation`: not the discount rate for DCF valuation
- IS NOT `not used in the fallback implementation (only used if empyrical is installed)`: not used in the fallback implementation (only used if empyrical is installed)
- IS NOT `not an annualized rate (should match return periodicity)`: not an annualized rate (should match return periodicity)
- IS NOT `not the equity risk premium`: not the equity risk premium
- IS NOT `not used in the fallback numpy implementation`: not used in the fallback numpy implementation
- IS NOT `not the discount rate`: not the discount rate
- IS NOT `not a per-period risk-free rate (it is the total period risk-free return)`: not a per-period risk-free rate (it is the total period risk-free return)
- IS NOT `not an annualized risk-free rate`: not an annualized risk-free rate
- IS NOT `not a continuously compounded rate`: not a continuously compounded rate
- IS NOT `not a spread or premium`: not a spread or premium
- IS NOT `not a per-period risk-free rate (it is the total over the full evaluation horizon)`: not a per-period risk-free rate (it is the total over the full evaluation horizon)
- IS NOT `not the continuously compounded risk-free rate`: not the continuously compounded risk-free rate
- IS NOT `not the excess return itself`: not the excess return itself
- IS NOT `Not the expected market return`: Not the expected market return
- IS NOT `Not the equity risk premium`: Not the equity risk premium
- IS NOT `Not a corporate bond yield`: Not a corporate bond yield
- IS NOT `Not the real risk-free rate (typically nominal unless stated otherwise)`: Not the real risk-free rate (typically nominal unless stated otherwise)
- IS NOT `not the corporate bond yield`: not the corporate bond yield
- IS NOT `not the real risk-free rate unless inflation is zero`: not the real risk-free rate unless inflation is zero
- IS NOT `Not a discretely compounded rate (the implementation uses continuous compounding via exp(-r×t))`: Not a discretely compounded rate (the implementation uses continuous compounding via exp(-r×t))
- IS NOT `Not the hazard rate or default intensity`: Not the hazard rate or default intensity
- IS NOT `Not the CDS spread`: Not the CDS spread
- IS NOT `Not a credit-risky yield`: Not a credit-risky yield
- IS NOT `Not the hazard rate (default intensity)`: Not the hazard rate (default intensity)
- IS NOT `Not a discrete compounding rate (the implementation uses continuous compounding via np.exp)`: Not a discrete compounding rate (the implementation uses continuous compounding via np.exp)
- IS NOT `Not the risky discount rate`: Not the risky discount rate
- IS NOT `not the cost of debt (which includes a credit spread)`: not the cost of debt (which includes a credit spread)
- IS NOT `not the LIBOR/SOFR rate (which contains some credit risk)`: not the LIBOR/SOFR rate (which contains some credit risk)
- IS NOT `Not the cost of debt for the firm (which includes a credit spread)`: Not the cost of debt for the firm (which includes a credit spread)
- IS NOT `Not the LIBOR/SOFR rate (which contains credit risk)`: Not the LIBOR/SOFR rate (which contains credit risk)
- IS NOT `Not the real risk-free rate (unless inflation is zero)`: Not the real risk-free rate (unless inflation is zero)
- IS NOT `Not the MAR (minimum acceptable return) used in the Sortino ratio`: Not the MAR (minimum acceptable return) used in the Sortino ratio
- IS NOT `Not the expected return of the portfolio`: Not the expected return of the portfolio
- IS NOT `Not a spread or premium`: Not a spread or premium
- IS NOT `Not continuously compounded unless expected_returns are also continuously compounded`: Not continuously compounded unless expected_returns are also continuously compounded
- IS NOT `not the minimum acceptable return (MAR) in the Sortino ratio`: not the minimum acceptable return (MAR) in the Sortino ratio
- IS NOT `not the benchmark return`: not the benchmark return
- IS NOT `not the expected portfolio return`: not the expected portfolio return
- IS NOT `not a spread or excess return`: not a spread or excess return
- IS NOT `not an annualized rate when returns are sub-annual (must match return frequency)`: not an annualized rate when returns are sub-annual (must match return frequency)
- IS NOT `not a continuously compounded rate (used in simple arithmetic here)`: not a continuously compounded rate (used in simple arithmetic here)
- IS NOT `not the hurdle rate or MAR`: not the hurdle rate or MAR
- IS NOT `not an annualized rate unless returns are annual`: not an annualized rate unless returns are annual
- IS NOT `Not the expected market return E[Rm]`: Not the expected market return E[Rm]
- IS NOT `Not a corporate bond yield (which includes credit risk)`: Not a corporate bond yield (which includes credit risk)
- IS NOT `Not the real risk-free rate (this is typically nominal unless specified)`: Not the real risk-free rate (this is typically nominal unless specified)
- IS NOT `not the LIBOR/SOFR rate (though sometimes used as a proxy)`: not the LIBOR/SOFR rate (though sometimes used as a proxy)
- IS NOT `not the real risk-free rate (unless inflation is zero)`: not the real risk-free rate (unless inflation is zero)
- IS NOT `not the hurdle rate or MAR used in the Sortino ratio`: not the hurdle rate or MAR used in the Sortino ratio
- IS NOT `not an annualized rate (must match return frequency)`: not an annualized rate (must match return frequency)
- IS NOT `not the hurdle rate for the Sortino ratio`: not the hurdle rate for the Sortino ratio
- IS NOT `not the credit spread (which is the output of this function)`: not the credit spread (which is the output of this function)
- IS NOT `not the yield to maturity of the corporate bond`: not the yield to maturity of the corporate bond
- IS NOT `not a discretely compounded rate`: not a discretely compounded rate
- IS NOT `not the LIBOR/SOFR rate (though sometimes used as proxy)`: not the LIBOR/SOFR rate (though sometimes used as proxy)
- IS NOT `not the credit spread (which is what this function computes)`: not the credit spread (which is what this function computes)
- IS NOT `not the yield to maturity of the risky bond`: not the yield to maturity of the risky bond
- IS NOT `not a discrete compounding rate (the formula uses continuous compounding via e^{-rT})`: not a discrete compounding rate (the formula uses continuous compounding via e^{-rT})
- IS NOT `not the hazard rate or default intensity`: not the hazard rate or default intensity
- IS NOT `not the hurdle rate for a fund`: not the hurdle rate for a fund
- IS NOT `not a continuously compounded rate (it is used as a simple rate in the Sharpe ratio)`: not a continuously compounded rate (it is used as a simple rate in the Sharpe ratio)
- IS NOT `not the lending rate if different from borrowing rate`: not the lending rate if different from borrowing rate
- IS NOT `not the portfolio expected return`: not the portfolio expected return
- IS NOT `not the hurdle rate for performance fees`: not the hurdle rate for performance fees
- IS NOT `not the discount rate in DCF valuation`: not the discount rate in DCF valuation
- IS NOT `not the MAR or hurdle rate`: not the MAR or hurdle rate
- IS NOT `not used in the beta computation in this implementation`: not used in the beta computation in this implementation
- IS NOT `not an annualized rate if returns are sub-annual (despite docstring)`: not an annualized rate if returns are sub-annual (despite docstring)
- IS NOT `not the hurdle rate`: not the hurdle rate
- IS NOT `not an annualized risk-free rate (must match the return series periodicity)`: not an annualized risk-free rate (must match the return series periodicity)
- IS NOT `not a time-varying series of risk-free rates (it is a single constant scalar)`: not a time-varying series of risk-free rates (it is a single constant scalar)
- IS NOT `not a time-varying series of risk-free rates`: not a time-varying series of risk-free rates
- IS NOT `not the market risk premium`: not the market risk premium
- IS NOT `not the portfolio's hurdle rate`: not the portfolio's hurdle rate
- RAG: "to its assets (cash deposits and gold, for example, have no risk, while loans to Third World countries have a high risk)risk capital /rrsk kæpIt(θ))/ noun same as venture capitalrisk-free/ rIsk 'fri:/" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.620

**`beta`** = `2.58` — *var:x*

Definition: The systematic risk coefficient (beta) of the individual asset relative to the market portfolio, defined as Cov(R_i, R_m) / Var(R_m). It measures the asset's sensitivity to market-wide movements. This is the same beta used in the Security Market Line function.

How used: The equity beta (systematic risk measure) of the company, defined as the covariance of the stock's returns with the market portfolio's returns divided by the variance of the market portfolio's returns. Per the CAPM, beta measures the sensitivity of the stock's expected excess return to the market's excess return. A beta of 1.0 implies the stock moves in line with the market.

Type: ratio | Unit: None | Source: derived_from_model
Valid range: [-1, 4]
Edge range: [-2, 5]

- IS NOT `Not total risk or standard deviation of the asset's returns`: Not total risk or standard deviation of the asset's returns
- IS NOT `Not the correlation between the asset and the market (beta = correlation × σi/σm)`: Not the correlation between the asset and the market (beta = correlation × σi/σm)
- IS NOT `Not alpha (which is the deviation from the CAPM-predicted return)`: Not alpha (which is the deviation from the CAPM-predicted return)
- IS NOT `Not the asset's weight in a portfolio`: Not the asset's weight in a portfolio
- IS NOT `not the total risk (standard deviation) of the asset`: not the total risk (standard deviation) of the asset
- IS NOT `not the correlation between the asset and the market`: not the correlation between the asset and the market
- IS NOT `not the asset's alpha`: not the asset's alpha
- IS NOT `not the portfolio beta (unless the asset is a portfolio)`: not the portfolio beta (unless the asset is a portfolio)
- IS NOT `not asset beta (unlevered beta, which strips out financial leverage effects)`: not asset beta (unlevered beta, which strips out financial leverage effects)
- IS NOT `not debt beta`: not debt beta
- IS NOT `not total risk (standard deviation of returns)`: not total risk (standard deviation of returns)
- IS NOT `not the Sharpe ratio`: not the Sharpe ratio
- IS NOT `not the correlation coefficient with the market`: not the correlation coefficient with the market
- IS NOT `Not asset beta (unlevered beta, which strips out financial leverage effects)`: Not asset beta (unlevered beta, which strips out financial leverage effects)
- IS NOT `Not the beta of debt`: Not the beta of debt
- IS NOT `Not the accounting beta (derived from accounting earnings rather than market returns)`: Not the accounting beta (derived from accounting earnings rather than market returns)
- IS NOT `Not the downside beta (which only considers negative market returns)`: Not the downside beta (which only considers negative market returns)
- IS NOT `not the ARCH coefficient alpha`: not the ARCH coefficient alpha
- IS NOT `not the decay factor lambda in EWMA/RiskMetrics`: not the decay factor lambda in EWMA/RiskMetrics
- IS NOT `not the beta from CAPM`: not the beta from CAPM
- IS NOT `not the asymmetric leverage coefficient gamma`: not the asymmetric leverage coefficient gamma
- IS NOT `not the ARCH coefficient α (which weights the squared innovation)`: not the ARCH coefficient α (which weights the squared innovation)
- IS NOT `not the decay factor λ in RiskMetrics EWMA`: not the decay factor λ in RiskMetrics EWMA
- IS NOT `not the intercept ω`: not the intercept ω
- IS NOT `not a regression beta/market sensitivity`: not a regression beta/market sensitivity
- IS NOT `not the level smoothing parameter alpha`: not the level smoothing parameter alpha
- IS NOT `not a regression coefficient beta`: not a regression coefficient beta
- IS NOT `not the seasonal smoothing parameter`: not the seasonal smoothing parameter
- IS NOT `Not the level smoothing parameter alpha`: Not the level smoothing parameter alpha
- IS NOT `Not a regression coefficient beta in a linear model`: Not a regression coefficient beta in a linear model
- IS NOT `Not the GARCH beta parameter for conditional variance persistence`: Not the GARCH beta parameter for conditional variance persistence
- IS NOT `not the probability of default itself (beta is in log-odds space)`: not the probability of default itself (beta is in log-odds space)
- IS NOT `not the feature values (those are in X)`: not the feature values (those are in X)
- IS NOT `not OLS regression coefficients (logistic regression uses maximum likelihood estimation)`: not OLS regression coefficients (logistic regression uses maximum likelihood estimation)
- IS NOT `not the odds ratio (which is exp(beta_j) for each coefficient)`: not the odds ratio (which is exp(beta_j) for each coefficient)
- IS NOT `the intercept alone (beta includes all coefficients; an intercept may be embedded in X as a column of ones)`: the intercept alone (beta includes all coefficients; an intercept may be embedded in X as a column of ones)
- IS NOT `the feature values X (which are the data, not the model parameters)`: the feature values X (which are the data, not the model parameters)
- IS NOT `odds ratios (which are exp(β_j), not β_j itself)`: odds ratios (which are exp(β_j), not β_j itself)
- IS NOT `linear regression coefficients (logistic regression uses a different link function)`: linear regression coefficients (logistic regression uses a different link function)
- IS NOT `not logit coefficients (which use the logistic CDF instead of normal CDF)`: not logit coefficients (which use the logistic CDF instead of normal CDF)
- IS NOT `not OLS regression coefficients (probit uses MLE, not least squares)`: not OLS regression coefficients (probit uses MLE, not least squares)
- IS NOT `not the feature matrix X`: not the feature matrix X
- IS NOT `not marginal effects at the mean (which require additional scaling by φ(β'x̄))`: not marginal effects at the mean (which require additional scaling by φ(β'x̄))
- IS NOT `not logit coefficients (which use the logistic CDF instead of the normal CDF)`: not logit coefficients (which use the logistic CDF instead of the normal CDF)
- IS NOT `not OLS regression coefficients`: not OLS regression coefficients
- IS NOT `not marginal effects (which require scaling by φ(X·β))`: not marginal effects (which require scaling by φ(X·β))
- IS NOT `not the correlation rho`: not the correlation rho
- IS NOT `not a regression beta`: not a regression beta
- IS NOT `not the CAPM beta`: not the CAPM beta
- IS NOT `not the correlation parameter ρ`: not the correlation parameter ρ
- IS NOT `not the vol-of-vol ν`: not the vol-of-vol ν
- IS NOT `not the alpha parameter`: not the alpha parameter
- IS NOT `Not total risk (standard deviation of returns)`: Not total risk (standard deviation of returns)
- IS NOT `Not the correlation coefficient between the security and the market`: Not the correlation coefficient between the security and the market
- IS NOT `Not the Treynor ratio or any risk-adjusted return measure`: Not the Treynor ratio or any risk-adjusted return measure
- IS NOT `Not downside beta or conditional beta`: Not downside beta or conditional beta
- IS NOT `not the correlation coefficient between the security and the market`: not the correlation coefficient between the security and the market
- IS NOT `not the R-squared of a regression`: not the R-squared of a regression
- IS NOT `not the Treynor ratio`: not the Treynor ratio
- CONFUSABLE WITH `var:current-state-vector`: β and current state vector appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:annualized-volatility`: β and annualized volatility appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:covariance-matrix`: β and covariance matrix appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:excess-kurtosis`: β and excess kurtosis appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:maximum-drawdown`: β and maximum drawdown appear as outputs of equations that share inputs
- RAG: "I bet you f25 the dollar will rise against the pound.beta /'bi:te/ noun a measurement of the return on investment in a stock compared against a one percentage point return on the stock market in general: it shows the volatility in the price of the share compared to the FTSE All-Share Indexbeta share" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.78

**`market_return`** = `0.0671` — *var:expected-market-return*

Definition: The expected return on the market portfolio E[R_m]. This is the same conceptual quantity as 'expected_market_return' in the security_market_line function. Combined with the risk-free rate, it defines the equity risk premium (market_return - risk_free_rate) that compensates investors for bearing systematic risk.

How used: The expected return on the market portfolio, E[R_m], typically proxied by the expected return on a broad equity index such as the S&P 500. This is used to compute the equity risk premium (market_return minus risk_free_rate) in the CAPM formula.

Type: rate | Unit: None | Source: assumed
Valid range: [0, 0.3]
Edge range: [-0.3, 0.5]

- IS NOT `Not the equity risk premium (ERP) itself (which is E[Rm] - Rf)`: Not the equity risk premium (ERP) itself (which is E[Rm] - Rf)
- IS NOT `Not the risk-free rate`: Not the risk-free rate
- IS NOT `Not the realized historical market return (though historical data may inform the estimate)`: Not the realized historical market return (though historical data may inform the estimate)
- IS NOT `Not the return on a specific sector index`: Not the return on a specific sector index
- IS NOT `not the realized historical market return (though often estimated from it)`: not the realized historical market return (though often estimated from it)
- IS NOT `not the risk-free rate`: not the risk-free rate
- IS NOT `not the equity risk premium alone`: not the equity risk premium alone
- IS NOT `not the return on a specific stock`: not the return on a specific stock
- IS NOT `not the equity risk premium (which is E[R_m] − R_f)`: not the equity risk premium (which is E[R_m] − R_f)
- IS NOT `not the realized/historical market return (though historical averages may be used as estimates)`: not the realized/historical market return (though historical averages may be used as estimates)
- IS NOT `not the market excess return`: not the market excess return
- IS NOT `Not the realized/historical market return (which is backward-looking)`: Not the realized/historical market return (which is backward-looking)
- IS NOT `Not the equity risk premium itself (which is market_return minus risk_free_rate)`: Not the equity risk premium itself (which is market_return minus risk_free_rate)
- IS NOT `Not the required return on a specific stock`: Not the required return on a specific stock
- RAG: ":ıt kepıtelatzzeii@enn noun the total market value of a company, calculated by multiplying the price of its shares on the stock exchange by the number of shares outstanding о company with a flm capita" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.440

#### Output

**Result:** `0.08053000000000002`
  Cost of equity: R_e = R_f + beta * (E[R_m] - R_f)

#### Implicit Constraints (4)

1. **[NEVER_STATED | soft]** The equity risk premium (market_return - risk_free_rate) should be positive under standard CAPM assumptions, reflecting compensation for bearing systematic risk.
1. **[NEVER_STATED | soft]** CAPM assumes investors are mean-variance optimizers, markets are frictionless, and all investors have homogeneous expectations. The single-factor model captures only systematic (non-diversifiable) risk.
1. **[NEVER_STATED | hard]** All rates (risk_free_rate, market_return, and the resulting cost of equity) must be expressed in the same compounding convention and time period (typically annual, nominal).
1. **[NEVER_STATED | soft]** Beta should be estimated from a sufficiently long time series of returns (typically 2-5 years of monthly data or 1 year of weekly data) against the appropriate market index.

#### Edge Cases (4)

- **If beta = 0, cost of equity equals the risk-free rate (zero systematic risk).**
  Visibility: implicit | D_C: 0.4
- **If beta = 1, cost of equity equals the expected market return.**
  Visibility: implicit | D_C: 0.4
- **If market_return = risk_free_rate, cost of equity equals risk_free_rate regardless of beta.**
  Visibility: implicit | D_C: 0.4
- **Negative beta produces a cost of equity below the risk-free rate.**
  Visibility: implicit | D_C: 0.4

#### Overlays (1)

- All rates (risk_free_rate, market_return, and the resulting cost of equity) must be expressed in the same compounding convention and time period (typically annual, nominal).
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: All rates (risk_free_rate, market_return, and the resulting cost of equity) must be expressed in the same compounding convention and time period (typically annual, nominal).?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:cost_of_equity_capm:01`

Identify required inputs: risk_free_rate, beta, market_return.
Action: gather_inputs
Refs: `var:risk-free-rate-2`, `var:x`, `var:expected-market-return`

**[applicability_check]** `rs:cost_of_equity_capm:02`

Verify the following constraints before computing:
- The equity risk premium (market_return - risk_free_rate) should be positive under standard CAPM assumptions, reflecting compensation for bearing systematic risk.
- CAPM assumes investors are mean-variance optimizers, markets are frictionless, and all investors have homogeneous expectations. The single-factor model captures only systematic (non-diversifiable) risk.
- All rates (risk_free_rate, market_return, and the resulting cost of equity) must be expressed in the same compounding convention and time period (typically annual, nominal).
- Beta should be estimated from a sufficiently long time series of returns (typically 2-5 years of monthly data or 1 year of weekly data) against the appropriate market index.
Action: check_constraints

**[computation]** `rs:cost_of_equity_capm:03`

Apply the formula: Cost of equity: R_e = R_f + beta * (E[R_m] - R_f).
Action: compute
Refs: `var:cost-of-equity-capm`

**[validation]** `rs:cost_of_equity_capm:04`

Validate the result against the following edge cases:
- If beta = 0, cost of equity equals the risk-free rate (zero systematic risk).
- If beta = 1, cost of equity equals the expected market return.
- If market_return = risk_free_rate, cost of equity equals risk_free_rate regardless of beta.
- Negative beta produces a cost of equity below the risk-free rate.
Action: validate

**[decision]** `rs:cost_of_equity_capm:05`

Return the computed result: Cost of equity: R_e = R_f + beta * (E[R_m] - R_f).
Action: return
Refs: `var:cost-of-equity-capm`

#### Test Vectors (3)

- `risk_free_rate=0.0319, beta=2.99, market_return=0.2245` → **0.607774** base case with typical values
- `risk_free_rate=0.1182, beta=2.49, market_return=0.0919` → **0.052713** variation with different seed
- `risk_free_rate=0.1038, beta=1.48, market_return=0.0599` → **0.038828** variation 2

#### Textbook References (3)

> "and risk, given by the beta of an asset.5.1."
> — *Exotic Derivatives and Risk*, p.49

> "as in Table 1.Stewart (1990) defines the EVA as the difference between the net operating profit after taxes (NOPAT) and the cost of capital."
> — *Exotic Derivatives and Risk*, p.572

> "China Morning Post]capitalise on phrasal verb to make a profit from We are seeking to capitalise on our market position.capitalism //kept(e)ttz(()m// noun the economic system in which each person has the right to invest money, to work in business and to buy and sell, with no restrictions from the st"
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.111

---

### Step 2: Security Market Line

`eq:security-market-line`

> Computes the expected return of a security using the Security Market Line (SML) equation, which is the graphical representation of the CAPM relationship plotting expected return against beta (systematic risk): E[R] = R_f + β × (E[R_m] - R_f). The equity risk premium (expected_market_return - risk_free_rate) should be positive under standard CAPM assumptions, as investors require compensation for bearing systematic risk.

**Formula:** Computed E[R] = R_f + beta * (E[R_m] - R_f)

**Use case:** Applied in Equity valuation & asset pricing. Feeds into: capm_expected_return, alpha. CAPM/SML assumes mean-variance efficient markets, homogeneous expectations, no taxes or transaction costs, and that all investors can borrow/lend at the risk-free rate.

**Context:** Computes the expected return of a security using the Security Market Line (SML) equation, which is the graphical representation of the CAPM relationship plotting expected return against beta (systematic risk): E[R] = R_f + β × (E[R_m] - R_f).

#### Inputs

**`risk_free_rate`** = `0.0586` — *var:risk-free-rate-2*

Definition: The risk-free rate of return per period, used to compute excess returns for both the asset and the market. Per Fabozzi (Financial Econometrics, eq. 5.2), this is r_ft, the observed return on the risk-free asset. Here it is assumed constant across all periods (scalar).

How used: The risk-free rate of return (R_f), typically proxied by the yield on short-term government securities (e.g., Treasury bills). In the SML equation, this is the y-intercept—the expected return when beta equals zero. It represents the return on a zero-systematic-risk asset.

Type: rate | Unit: None | Source: market_observable
Valid range: [-0.05, 0.2]
Edge range: [-0.02, 0.05]

- IS NOT `not an annualized rate (must match the return period frequency)`: not an annualized rate (must match the return period frequency)
- IS NOT `not the equity risk premium (which is R_m − R_f)`: not the equity risk premium (which is R_m − R_f)
- IS NOT `not a continuously compounded rate (used as simple subtraction)`: not a continuously compounded rate (used as simple subtraction)
- IS NOT `not a time-varying series (a single scalar applied uniformly)`: not a time-varying series (a single scalar applied uniformly)
- IS NOT `not an annualized rate (must match the periodicity of returns)`: not an annualized rate (must match the periodicity of returns)
- IS NOT `not the risk premium`: not the risk premium
- IS NOT `not the discount rate for equity valuation`: not the discount rate for equity valuation
- IS NOT `not the expected return on the market`: not the expected return on the market
- IS NOT `not an annualized risk-free rate (must match the periodicity of the return series)`: not an annualized risk-free rate (must match the periodicity of the return series)
- IS NOT `not a time series of risk-free rates (it is a single scalar applied uniformly to all periods)`: not a time series of risk-free rates (it is a single scalar applied uniformly to all periods)
- IS NOT `not the Treasury yield directly unless converted to the matching period frequency`: not the Treasury yield directly unless converted to the matching period frequency
- IS NOT `not an annualized risk-free rate (must match the periodicity of the return arrays)`: not an annualized risk-free rate (must match the periodicity of the return arrays)
- IS NOT `not a time-varying series of risk-free rates (this implementation uses a single scalar)`: not a time-varying series of risk-free rates (this implementation uses a single scalar)
- IS NOT `not the expected market risk premium E(R_M) - R_f`: not the expected market risk premium E(R_M) - R_f
- IS NOT `not the portfolio's required return`: not the portfolio's required return
- IS NOT `not a factor risk premium (it is the base rate, not compensation for risk)`: not a factor risk premium (it is the base rate, not compensation for risk)
- IS NOT `not the expected market return`: not the expected market return
- IS NOT `not a per-period rate if factor_risk_premia are annualized (must match periodicity)`: not a per-period rate if factor_risk_premia are annualized (must match periodicity)
- IS NOT `not a continuously compounded rate (used additively)`: not a continuously compounded rate (used additively)
- IS NOT `not the cost of equity`: not the cost of equity
- IS NOT `not a factor risk premium`: not a factor risk premium
- IS NOT `not the discount rate for DCF valuation`: not the discount rate for DCF valuation
- IS NOT `not used in the fallback implementation (only used if empyrical is installed)`: not used in the fallback implementation (only used if empyrical is installed)
- IS NOT `not an annualized rate (should match return periodicity)`: not an annualized rate (should match return periodicity)
- IS NOT `not the equity risk premium`: not the equity risk premium
- IS NOT `not used in the fallback numpy implementation`: not used in the fallback numpy implementation
- IS NOT `not the discount rate`: not the discount rate
- IS NOT `not a per-period risk-free rate (it is the total period risk-free return)`: not a per-period risk-free rate (it is the total period risk-free return)
- IS NOT `not an annualized risk-free rate`: not an annualized risk-free rate
- IS NOT `not a continuously compounded rate`: not a continuously compounded rate
- IS NOT `not a spread or premium`: not a spread or premium
- IS NOT `not a per-period risk-free rate (it is the total over the full evaluation horizon)`: not a per-period risk-free rate (it is the total over the full evaluation horizon)
- IS NOT `not the continuously compounded risk-free rate`: not the continuously compounded risk-free rate
- IS NOT `not the excess return itself`: not the excess return itself
- IS NOT `Not the expected market return`: Not the expected market return
- IS NOT `Not the equity risk premium`: Not the equity risk premium
- IS NOT `Not a corporate bond yield`: Not a corporate bond yield
- IS NOT `Not the real risk-free rate (typically nominal unless stated otherwise)`: Not the real risk-free rate (typically nominal unless stated otherwise)
- IS NOT `not the corporate bond yield`: not the corporate bond yield
- IS NOT `not the real risk-free rate unless inflation is zero`: not the real risk-free rate unless inflation is zero
- IS NOT `Not a discretely compounded rate (the implementation uses continuous compounding via exp(-r×t))`: Not a discretely compounded rate (the implementation uses continuous compounding via exp(-r×t))
- IS NOT `Not the hazard rate or default intensity`: Not the hazard rate or default intensity
- IS NOT `Not the CDS spread`: Not the CDS spread
- IS NOT `Not a credit-risky yield`: Not a credit-risky yield
- IS NOT `Not the hazard rate (default intensity)`: Not the hazard rate (default intensity)
- IS NOT `Not a discrete compounding rate (the implementation uses continuous compounding via np.exp)`: Not a discrete compounding rate (the implementation uses continuous compounding via np.exp)
- IS NOT `Not the risky discount rate`: Not the risky discount rate
- IS NOT `not the cost of debt (which includes a credit spread)`: not the cost of debt (which includes a credit spread)
- IS NOT `not the LIBOR/SOFR rate (which contains some credit risk)`: not the LIBOR/SOFR rate (which contains some credit risk)
- IS NOT `Not the cost of debt for the firm (which includes a credit spread)`: Not the cost of debt for the firm (which includes a credit spread)
- IS NOT `Not the LIBOR/SOFR rate (which contains credit risk)`: Not the LIBOR/SOFR rate (which contains credit risk)
- IS NOT `Not the real risk-free rate (unless inflation is zero)`: Not the real risk-free rate (unless inflation is zero)
- IS NOT `Not the MAR (minimum acceptable return) used in the Sortino ratio`: Not the MAR (minimum acceptable return) used in the Sortino ratio
- IS NOT `Not the expected return of the portfolio`: Not the expected return of the portfolio
- IS NOT `Not a spread or premium`: Not a spread or premium
- IS NOT `Not continuously compounded unless expected_returns are also continuously compounded`: Not continuously compounded unless expected_returns are also continuously compounded
- IS NOT `not the minimum acceptable return (MAR) in the Sortino ratio`: not the minimum acceptable return (MAR) in the Sortino ratio
- IS NOT `not the benchmark return`: not the benchmark return
- IS NOT `not the expected portfolio return`: not the expected portfolio return
- IS NOT `not a spread or excess return`: not a spread or excess return
- IS NOT `not an annualized rate when returns are sub-annual (must match return frequency)`: not an annualized rate when returns are sub-annual (must match return frequency)
- IS NOT `not a continuously compounded rate (used in simple arithmetic here)`: not a continuously compounded rate (used in simple arithmetic here)
- IS NOT `not the hurdle rate or MAR`: not the hurdle rate or MAR
- IS NOT `not an annualized rate unless returns are annual`: not an annualized rate unless returns are annual
- IS NOT `Not the expected market return E[Rm]`: Not the expected market return E[Rm]
- IS NOT `Not a corporate bond yield (which includes credit risk)`: Not a corporate bond yield (which includes credit risk)
- IS NOT `Not the real risk-free rate (this is typically nominal unless specified)`: Not the real risk-free rate (this is typically nominal unless specified)
- IS NOT `not the LIBOR/SOFR rate (though sometimes used as a proxy)`: not the LIBOR/SOFR rate (though sometimes used as a proxy)
- IS NOT `not the real risk-free rate (unless inflation is zero)`: not the real risk-free rate (unless inflation is zero)
- IS NOT `not the hurdle rate or MAR used in the Sortino ratio`: not the hurdle rate or MAR used in the Sortino ratio
- IS NOT `not an annualized rate (must match return frequency)`: not an annualized rate (must match return frequency)
- IS NOT `not the hurdle rate for the Sortino ratio`: not the hurdle rate for the Sortino ratio
- IS NOT `not the credit spread (which is the output of this function)`: not the credit spread (which is the output of this function)
- IS NOT `not the yield to maturity of the corporate bond`: not the yield to maturity of the corporate bond
- IS NOT `not a discretely compounded rate`: not a discretely compounded rate
- IS NOT `not the LIBOR/SOFR rate (though sometimes used as proxy)`: not the LIBOR/SOFR rate (though sometimes used as proxy)
- IS NOT `not the credit spread (which is what this function computes)`: not the credit spread (which is what this function computes)
- IS NOT `not the yield to maturity of the risky bond`: not the yield to maturity of the risky bond
- IS NOT `not a discrete compounding rate (the formula uses continuous compounding via e^{-rT})`: not a discrete compounding rate (the formula uses continuous compounding via e^{-rT})
- IS NOT `not the hazard rate or default intensity`: not the hazard rate or default intensity
- IS NOT `not the hurdle rate for a fund`: not the hurdle rate for a fund
- IS NOT `not a continuously compounded rate (it is used as a simple rate in the Sharpe ratio)`: not a continuously compounded rate (it is used as a simple rate in the Sharpe ratio)
- IS NOT `not the lending rate if different from borrowing rate`: not the lending rate if different from borrowing rate
- IS NOT `not the portfolio expected return`: not the portfolio expected return
- IS NOT `not the hurdle rate for performance fees`: not the hurdle rate for performance fees
- IS NOT `not the discount rate in DCF valuation`: not the discount rate in DCF valuation
- IS NOT `not the MAR or hurdle rate`: not the MAR or hurdle rate
- IS NOT `not used in the beta computation in this implementation`: not used in the beta computation in this implementation
- IS NOT `not an annualized rate if returns are sub-annual (despite docstring)`: not an annualized rate if returns are sub-annual (despite docstring)
- IS NOT `not the hurdle rate`: not the hurdle rate
- IS NOT `not an annualized risk-free rate (must match the return series periodicity)`: not an annualized risk-free rate (must match the return series periodicity)
- IS NOT `not a time-varying series of risk-free rates (it is a single constant scalar)`: not a time-varying series of risk-free rates (it is a single constant scalar)
- IS NOT `not a time-varying series of risk-free rates`: not a time-varying series of risk-free rates
- IS NOT `not the market risk premium`: not the market risk premium
- IS NOT `not the portfolio's hurdle rate`: not the portfolio's hurdle rate
- RAG: "to its assets (cash deposits and gold, for example, have no risk, while loans to Third World countries have a high risk)risk capital /rrsk kæpIt(θ))/ noun same as venture capitalrisk-free/ rIsk 'fri:/" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.620

**`beta`** = `2.58` — *var:x*

Definition: The systematic risk coefficient (beta) of the individual asset relative to the market portfolio, defined as Cov(R_i, R_m) / Var(R_m). It measures the asset's sensitivity to market-wide movements. This is the same beta used in the Security Market Line function.

How used: The systematic risk coefficient (beta) of the security, measuring the sensitivity of the security's returns to the returns of the market portfolio. A beta of 1.0 implies the security moves in lockstep with the market; beta > 1 indicates higher systematic risk. In the SML context, this is the x-axis variable against which expected return is plotted.

Type: ratio | Unit: None | Source: derived_from_model
Valid range: [-1, 4]
Edge range: [-2, 5]

- IS NOT `Not total risk or standard deviation of the asset's returns`: Not total risk or standard deviation of the asset's returns
- IS NOT `Not the correlation between the asset and the market (beta = correlation × σi/σm)`: Not the correlation between the asset and the market (beta = correlation × σi/σm)
- IS NOT `Not alpha (which is the deviation from the CAPM-predicted return)`: Not alpha (which is the deviation from the CAPM-predicted return)
- IS NOT `Not the asset's weight in a portfolio`: Not the asset's weight in a portfolio
- IS NOT `not the total risk (standard deviation) of the asset`: not the total risk (standard deviation) of the asset
- IS NOT `not the correlation between the asset and the market`: not the correlation between the asset and the market
- IS NOT `not the asset's alpha`: not the asset's alpha
- IS NOT `not the portfolio beta (unless the asset is a portfolio)`: not the portfolio beta (unless the asset is a portfolio)
- IS NOT `not asset beta (unlevered beta, which strips out financial leverage effects)`: not asset beta (unlevered beta, which strips out financial leverage effects)
- IS NOT `not debt beta`: not debt beta
- IS NOT `not total risk (standard deviation of returns)`: not total risk (standard deviation of returns)
- IS NOT `not the Sharpe ratio`: not the Sharpe ratio
- IS NOT `not the correlation coefficient with the market`: not the correlation coefficient with the market
- IS NOT `Not asset beta (unlevered beta, which strips out financial leverage effects)`: Not asset beta (unlevered beta, which strips out financial leverage effects)
- IS NOT `Not the beta of debt`: Not the beta of debt
- IS NOT `Not the accounting beta (derived from accounting earnings rather than market returns)`: Not the accounting beta (derived from accounting earnings rather than market returns)
- IS NOT `Not the downside beta (which only considers negative market returns)`: Not the downside beta (which only considers negative market returns)
- IS NOT `not the ARCH coefficient alpha`: not the ARCH coefficient alpha
- IS NOT `not the decay factor lambda in EWMA/RiskMetrics`: not the decay factor lambda in EWMA/RiskMetrics
- IS NOT `not the beta from CAPM`: not the beta from CAPM
- IS NOT `not the asymmetric leverage coefficient gamma`: not the asymmetric leverage coefficient gamma
- IS NOT `not the ARCH coefficient α (which weights the squared innovation)`: not the ARCH coefficient α (which weights the squared innovation)
- IS NOT `not the decay factor λ in RiskMetrics EWMA`: not the decay factor λ in RiskMetrics EWMA
- IS NOT `not the intercept ω`: not the intercept ω
- IS NOT `not a regression beta/market sensitivity`: not a regression beta/market sensitivity
- IS NOT `not the level smoothing parameter alpha`: not the level smoothing parameter alpha
- IS NOT `not a regression coefficient beta`: not a regression coefficient beta
- IS NOT `not the seasonal smoothing parameter`: not the seasonal smoothing parameter
- IS NOT `Not the level smoothing parameter alpha`: Not the level smoothing parameter alpha
- IS NOT `Not a regression coefficient beta in a linear model`: Not a regression coefficient beta in a linear model
- IS NOT `Not the GARCH beta parameter for conditional variance persistence`: Not the GARCH beta parameter for conditional variance persistence
- IS NOT `not the probability of default itself (beta is in log-odds space)`: not the probability of default itself (beta is in log-odds space)
- IS NOT `not the feature values (those are in X)`: not the feature values (those are in X)
- IS NOT `not OLS regression coefficients (logistic regression uses maximum likelihood estimation)`: not OLS regression coefficients (logistic regression uses maximum likelihood estimation)
- IS NOT `not the odds ratio (which is exp(beta_j) for each coefficient)`: not the odds ratio (which is exp(beta_j) for each coefficient)
- IS NOT `the intercept alone (beta includes all coefficients; an intercept may be embedded in X as a column of ones)`: the intercept alone (beta includes all coefficients; an intercept may be embedded in X as a column of ones)
- IS NOT `the feature values X (which are the data, not the model parameters)`: the feature values X (which are the data, not the model parameters)
- IS NOT `odds ratios (which are exp(β_j), not β_j itself)`: odds ratios (which are exp(β_j), not β_j itself)
- IS NOT `linear regression coefficients (logistic regression uses a different link function)`: linear regression coefficients (logistic regression uses a different link function)
- IS NOT `not logit coefficients (which use the logistic CDF instead of normal CDF)`: not logit coefficients (which use the logistic CDF instead of normal CDF)
- IS NOT `not OLS regression coefficients (probit uses MLE, not least squares)`: not OLS regression coefficients (probit uses MLE, not least squares)
- IS NOT `not the feature matrix X`: not the feature matrix X
- IS NOT `not marginal effects at the mean (which require additional scaling by φ(β'x̄))`: not marginal effects at the mean (which require additional scaling by φ(β'x̄))
- IS NOT `not logit coefficients (which use the logistic CDF instead of the normal CDF)`: not logit coefficients (which use the logistic CDF instead of the normal CDF)
- IS NOT `not OLS regression coefficients`: not OLS regression coefficients
- IS NOT `not marginal effects (which require scaling by φ(X·β))`: not marginal effects (which require scaling by φ(X·β))
- IS NOT `not the correlation rho`: not the correlation rho
- IS NOT `not a regression beta`: not a regression beta
- IS NOT `not the CAPM beta`: not the CAPM beta
- IS NOT `not the correlation parameter ρ`: not the correlation parameter ρ
- IS NOT `not the vol-of-vol ν`: not the vol-of-vol ν
- IS NOT `not the alpha parameter`: not the alpha parameter
- IS NOT `Not total risk (standard deviation of returns)`: Not total risk (standard deviation of returns)
- IS NOT `Not the correlation coefficient between the security and the market`: Not the correlation coefficient between the security and the market
- IS NOT `Not the Treynor ratio or any risk-adjusted return measure`: Not the Treynor ratio or any risk-adjusted return measure
- IS NOT `Not downside beta or conditional beta`: Not downside beta or conditional beta
- IS NOT `not the correlation coefficient between the security and the market`: not the correlation coefficient between the security and the market
- IS NOT `not the R-squared of a regression`: not the R-squared of a regression
- IS NOT `not the Treynor ratio`: not the Treynor ratio
- CONFUSABLE WITH `var:current-state-vector`: β and current state vector appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:annualized-volatility`: β and annualized volatility appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:covariance-matrix`: β and covariance matrix appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:excess-kurtosis`: β and excess kurtosis appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:maximum-drawdown`: β and maximum drawdown appear as outputs of equations that share inputs
- RAG: "I bet you f25 the dollar will rise against the pound.beta /'bi:te/ noun a measurement of the return on investment in a stock compared against a one percentage point return on the stock market in general: it shows the volatility in the price of the share compared to the FTSE All-Share Indexbeta share" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.78

**`expected_market_return`** = `0.127` — *var:e-r-m*

Definition: The expected return on the market portfolio E[R_m], representing the return investors anticipate from holding the broad market portfolio. This is the same quantity as 'market_return' in the CAPM expected return function. Combined with the risk-free rate, it defines the equity risk premium (E[R_m] - R_f).

How used: The expected return on the market portfolio E[R_m], representing the return investors anticipate from holding the broad market portfolio. This is the same quantity as 'market_return' in the CAPM expected return function. Combined with the risk-free rate, it defines the equity risk premium (E[R_m] - R_f).

Type: rate | Unit: None | Source: assumed
Valid range: [0, 0.3]
Edge range: [-0.3, 0.5]

- IS NOT `Not the equity risk premium (which is E[Rm] - Rf)`: Not the equity risk premium (which is E[Rm] - Rf)
- IS NOT `Not the realized/historical market return (this is forward-looking expected)`: Not the realized/historical market return (this is forward-looking expected)
- IS NOT `Not the risk-free rate`: Not the risk-free rate
- IS NOT `Not the return on a specific sector or index other than the market portfolio`: Not the return on a specific sector or index other than the market portfolio
- IS NOT `not the realized/historical market return (though it may be estimated from it)`: not the realized/historical market return (though it may be estimated from it)
- IS NOT `not the risk-free rate`: not the risk-free rate
- IS NOT `not the equity risk premium alone (which is E[R_m] - R_f)`: not the equity risk premium alone (which is E[R_m] - R_f)
- IS NOT `not the return on a specific sector or index unless used as a market proxy`: not the return on a specific sector or index unless used as a market proxy
- RAG: "given by:NX +i R;where xai correspond to the weights invested in the market portfolio." — Exotic Derivatives and Risk, p.50

#### Output

**Result:** `0.235072`
  Computed E[R] = R_f + beta * (E[R_m] - R_f)

#### Implicit Constraints (4)

2. **[NEVER_STATED | soft]** The equity risk premium (expected_market_return - risk_free_rate) should be positive under standard CAPM assumptions, as investors require compensation for bearing systematic risk.
2. **[NEVER_STATED | hard]** The SML equation is identical to the CAPM equation. The distinction is conceptual: the SML is the graphical plot of E[R] vs. beta for all securities, and any security not on the line has a non-zero alpha (mispricing).
2. **[NEVER_STATED | soft]** CAPM/SML assumes mean-variance efficient markets, homogeneous expectations, no taxes or transaction costs, and that all investors can borrow/lend at the risk-free rate.
2. **[NEVER_STATED | hard]** Beta must be estimated relative to the same market portfolio whose expected return is used as expected_market_return. Mismatched benchmarks invalidate the SML relationship.

#### Edge Cases (4)

- **When beta = 0, the expected return equals the risk-free rate (y-intercept of the SML).**
  Visibility: implicit | D_C: 0.4
- **When beta = 1, the expected return equals the expected market return.**
  Visibility: implicit | D_C: 0.4
- **Negative beta produces an expected return below the risk-free rate, reflecting the asset's hedging properties.**
  Visibility: implicit | D_C: 0.4
- **If expected_market_return equals risk_free_rate, the SML is flat and all securities have the same expected return regardless of beta.**
  Visibility: implicit | D_C: 0.4

#### Overlays (1)

- The SML equation is identical to the CAPM equation. The distinction is conceptual: the SML is the graphical plot of E[R] vs. beta for all securities, and any security not on the line has a non-zero alpha (mispricing).
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: The SML equation is identical to the CAPM equation. The distinction is conceptual: the SML is the graphical plot of E[R] vs. beta for all securities, and any security not on the line has a non-zero al?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:security_market_line:01`

Identify required inputs: risk_free_rate, beta, expected_market_return.
Action: gather_inputs
Refs: `var:risk-free-rate-2`, `var:x`, `var:e-r-m`

**[applicability_check]** `rs:security_market_line:02`

Verify the following constraints before computing:
- The equity risk premium (expected_market_return - risk_free_rate) should be positive under standard CAPM assumptions, as investors require compensation for bearing systematic risk.
- The SML equation is identical to the CAPM equation. The distinction is conceptual: the SML is the graphical plot of E[R] vs. beta for all securities, and any security not on the line has a non-zero alpha (mispricing).
- CAPM/SML assumes mean-variance efficient markets, homogeneous expectations, no taxes or transaction costs, and that all investors can borrow/lend at the risk-free rate.
- Beta must be estimated relative to the same market portfolio whose expected return is used as expected_market_return. Mismatched benchmarks invalidate the SML relationship.
Action: check_constraints

**[computation]** `rs:security_market_line:03`

Apply the formula: Computed E[R] = R_f + beta * (E[R_m] - R_f).
Action: compute
Refs: `var:security-market-line`

**[validation]** `rs:security_market_line:04`

Validate the result against the following edge cases:
- When beta = 0, the expected return equals the risk-free rate (y-intercept of the SML).
- When beta = 1, the expected return equals the expected market return.
- Negative beta produces an expected return below the risk-free rate, reflecting the asset's hedging properties.
- If expected_market_return equals risk_free_rate, the SML is flat and all securities have the same expected return regardless of beta.
Action: validate

**[decision]** `rs:security_market_line:05`

Return the computed result: Computed E[R] = R_f + beta * (E[R_m] - R_f).
Action: return
Refs: `var:security-market-line`

#### Test Vectors (3)

- `risk_free_rate=0.0835, beta=2.44, expected_market_return=0.0939` → **0.108876** base case with typical values
- `risk_free_rate=0.0671, beta=2.71, expected_market_return=0.2009` → **0.429698** variation with different seed
- `risk_free_rate=0.1008, beta=2.34, expected_market_return=0.2965` → **0.558738** variation 2

#### Textbook References (3)

> "zero.8.6 Security Market Line and Beta PortfoliosThe CAPM predicts that our portfolios should lie on the security market line (SML). Figure 8.2 illustrates the security market line: We see that (not surprisingly) the high-beta portfolio returns have a high correlation with the market returns."
> — *Tidy Finance with Python (Scheuch et al.)*, p.100

> "According to the CAPM, returns should increase with beta across the portfolios and risk-adjusted returns should be statistically indistinguishable from zero.7.6The Security Market Line and Beta PortfoliosThe CAPM predicts that our portfolios should lie on the security market line (SML). Figure 7.2 illustrates the security market line: We see that (not The slope of the SML is equal to the market risk premium and reflects the risk-return trade-off at any given time."
> — *Tidy Finance with R (Voigt et al.)*, p.110

> "Figure 7.2 illustrates the security market line: We see that (not surprisingly) the high beta portfolio returns have a high correlation with the market returns."
> — *Tidy Finance with R (Voigt et al.)*, p.110

---

### Step 3: Weighted Average Cost Of Capital Wacc

`eq:weighted-average-cost-of-capital-wacc`

> Computes the Weighted Average Cost of Capital (WACC) as the blended required return on a firm's total capital, weighting the cost of equity and the after-tax cost of debt by their respective market-value proportions in the capital structure, per the standard corporate finance formula WACC = (E/V)·R_e + (D/V)·R_d·(1−T). Total firm value V = E + D must be strictly positive (V > 0) to avoid division by zero in the weight calculations E/V and D/V.

**Formula:** Computed WACC = (E/V)*R_e + (D/V)*R_d*(1-T)

**Use case:** Applied in Corporate finance & capital budgeting. Feeds into: terminal_value_gordon_growth, fcff_dcf_intrinsic_value, economic_value_added_eva. This two-component WACC formula considers only common equity and debt. It does not explicitly account for preferred stock as a separate financing source. If preferred stock exists, it should either be included in debt or equity, or a three-component WACC formula should be used instead.

**Context:** Computes the Weighted Average Cost of Capital (WACC) as the blended required return on a firm's total capital, weighting the cost of equity and the after-tax cost of debt by their respective market-value proportions in the capital structure, per the standard corporate finance formula WACC = (E/V)·R_e + (D/V)·R_d·(1−T).

#### Inputs

**`equity_value`** = `5652.03` — *var:market-value-of-equity-2*

Definition: Market capitalization of the firm's common equity, computed as share price multiplied by total shares outstanding. Per the Encyclopedia of Financial Models, this represents how investors are valuing the firm's equity capital using market prices, as opposed to book value of equity.

How used: The total market value of the firm's common equity (E), typically computed as the market capitalization (share price × shares outstanding). In the WACC formula, this represents the proportion of the firm's total value financed by equity holders. Expressed in the same currency units as debt_value.

Type: price | Unit: None | Source: market_observable
Valid range: [0, 10000000000000]
Edge range: [0, 100000000000000]

- IS NOT `not book value of equity (which is the accounting shareholders' equity on the balance sheet)`: not book value of equity (which is the accounting shareholders' equity on the balance sheet)
- IS NOT `not enterprise value itself (which includes debt and other claims)`: not enterprise value itself (which includes debt and other claims)
- IS NOT `not equity value per share (this is the total market cap)`: not equity value per share (this is the total market cap)
- IS NOT `not the intrinsic value from a DCF model`: not the intrinsic value from a DCF model
- IS NOT `Not book value of common equity (which is par plus paid-in capital plus retained earnings from the balance sheet)`: Not book value of common equity (which is par plus paid-in capital plus retained earnings from the balance sheet)
- IS NOT `Not total firm value (which includes debt and other claims)`: Not total firm value (which includes debt and other claims)
- IS NOT `Not enterprise value itself (EV includes debt and other claims beyond equity)`: Not enterprise value itself (EV includes debt and other claims beyond equity)
- IS NOT `Not equity value per share (this is the aggregate market cap)`: Not equity value per share (this is the aggregate market cap)
- IS NOT `Not the book value of equity`: Not the book value of equity
- IS NOT `Not the firm's total asset value V_A (which is the output being solved for)`: Not the firm's total asset value V_A (which is the output being solved for)
- IS NOT `Not the enterprise value (equity + debt market value)`: Not the enterprise value (equity + debt market value)
- IS NOT `not the book value of equity`: not the book value of equity
- IS NOT `not the firm's total asset value (which is the unknown being solved for)`: not the firm's total asset value (which is the unknown being solved for)
- IS NOT `not the enterprise value (equity + debt market value)`: not the enterprise value (equity + debt market value)
- IS NOT `Not the book value of equity (shareholders' equity on the balance sheet)`: Not the book value of equity (shareholders' equity on the balance sheet)
- IS NOT `Not the debt value (D), which is the market value of the firm's debt obligations`: Not the debt value (D), which is the market value of the firm's debt obligations
- IS NOT `Not the total enterprise value (V = E + D)`: Not the total enterprise value (V = E + D)
- IS NOT `Not retained earnings, which is an accounting component of book equity`: Not retained earnings, which is an accounting component of book equity
- IS NOT `Not the book value of equity (shareholders' equity on the balance sheet, which reflects historical cost)`: Not the book value of equity (shareholders' equity on the balance sheet, which reflects historical cost)
- IS NOT `Not the debt value (which represents the creditors' claim)`: Not the debt value (which represents the creditors' claim)
- IS NOT `Not the total firm value V (which is E + D)`: Not the total firm value V (which is E + D)
- IS NOT `Not retained earnings (which is a component of book equity)`: Not retained earnings (which is a component of book equity)
- RAG: ".equilibrium /jikww'lbbriam/ noun the state of balance in the economy where supply equals demand or a country's balance of payments is neither in deficit nor in excessequities /eewwttz// plural noun o" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.252

**`debt_value`** = `4210890.0` — *var:market-value-of-debt*

Definition: The total market value of the firm's interest-bearing debt (D), including bonds, notes payable, long-term loans, and other debt instruments. Per the WACC framework, this should be the market value (not book value) of all debt that carries an explicit interest cost. Expressed in the same currency units as equity_value.

How used: The total market value of the firm's interest-bearing debt (D), including bonds, notes payable, long-term loans, and other debt instruments. Per the WACC framework, this should be the market value (not book value) of all debt that carries an explicit interest cost. Expressed in the same currency units as equity_value.

Type: currency | Unit: None | Source: market_observable
Valid range: [0, 1000000000000000]
Edge range: [0, 1000000000000000]

- IS NOT `Not the book value of debt (carrying amount on the balance sheet), though book value is sometimes used as a proxy when market values are unavailable`: Not the book value of debt (carrying amount on the balance sheet), though book value is sometimes used as a proxy when market values are unavailable
- IS NOT `Not the equity value (E), which represents the market capitalization of the firm's equity`: Not the equity value (E), which represents the market capitalization of the firm's equity
- IS NOT `Not the total enterprise value (V = E + D), which is the sum of debt and equity`: Not the total enterprise value (V = E + D), which is the sum of debt and equity
- IS NOT `Not accounts payable or operating liabilities, which are typically excluded from WACC capital structure`: Not accounts payable or operating liabilities, which are typically excluded from WACC capital structure
- IS NOT `Not the book value of debt (though book value is often used as a proxy when market value is unavailable)`: Not the book value of debt (though book value is often used as a proxy when market value is unavailable)
- IS NOT `Not the equity value (which represents the residual claim of shareholders)`: Not the equity value (which represents the residual claim of shareholders)
- IS NOT `Not total liabilities (which includes non-interest-bearing items like accounts payable and accruals)`: Not total liabilities (which includes non-interest-bearing items like accounts payable and accruals)
- IS NOT `Not the face value or par value of bonds (which may differ from market value)`: Not the face value or par value of bonds (which may differ from market value)
- RAG: "/ noun money owed for goods or services The company stopped trading with debts of over fl million." — Dictionary of Banking and Finance (Bloomsbury, 2015), p.196

**`cost_of_equity`** = `0.4684` — *var:r-e*

Definition: The required rate of return on equity (R_e) used as the discount rate for both the projected FCFE cash flows and the terminal value. Expressed as a decimal per period (e.g., 0.10 for 10%). Per DCF methodology (Fabozzi, Encyclopedia of Financial Models), this reflects the opportunity cost of equity capital and is often derived from the CAPM or a build-up method.

How used: The required rate of return on the firm's common equity capital (R_e), typically estimated via the Capital Asset Pricing Model (CAPM), Fama-French factor models, or build-up methods. This is the return equity investors demand for bearing the systematic risk of the firm's equity, as described in standard corporate finance texts. It is expressed as a decimal (e.g., 0.10 for 10%).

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

**`pre_tax_cost_of_debt`** = `0.2702` — *var:pre-tax-cost-of-debt-2*

Definition: Pre-tax cost of debt (R_d), typically the yield to maturity on the firm's existing or new debt, representing the rate the firm pays to its debt holders before considering the tax benefit of interest deductibility. This is the market-required return on the firm's debt, not the coupon rate (unless the bond trades at par).

How used: The pre-tax yield or required rate of return on the firm's debt (R_d), representing the interest rate creditors charge the firm before accounting for the tax deductibility of interest. This is typically the yield to maturity on the firm's outstanding bonds or the weighted average interest rate on its debt portfolio. Expressed as a decimal (e.g., 0.05 for 5%).

Type: rate | Unit: None | Source: market_observable
Valid range: [0, 0.3]
Edge range: [0, 0.5]

- IS NOT `not the after-tax cost of debt (which is the output)`: not the after-tax cost of debt (which is the output)
- IS NOT `not the coupon rate (unless the bond trades at par)`: not the coupon rate (unless the bond trades at par)
- IS NOT `not the risk-free rate`: not the risk-free rate
- IS NOT `not the credit spread alone (it is the full yield)`: not the credit spread alone (it is the full yield)
- IS NOT `not the coupon rate (unless the bond is priced at par)`: not the coupon rate (unless the bond is priced at par)
- IS NOT `not the risk-free rate (which does not include credit spread)`: not the risk-free rate (which does not include credit spread)
- IS NOT `not the cost of equity (which compensates equity holders)`: not the cost of equity (which compensates equity holders)
- IS NOT `Not the after-tax cost of debt (R_d·(1−T)), which is the effective cost after the interest tax shield`: Not the after-tax cost of debt (R_d·(1−T)), which is the effective cost after the interest tax shield
- IS NOT `Not the cost of equity (R_e), which compensates equity holders for bearing residual risk`: Not the cost of equity (R_e), which compensates equity holders for bearing residual risk
- IS NOT `Not the coupon rate on a bond (which is the contractual rate, not the market yield)`: Not the coupon rate on a bond (which is the contractual rate, not the market yield)
- IS NOT `Not the risk-free rate, though the risk-free rate is a component of the cost of debt`: Not the risk-free rate, though the risk-free rate is a component of the cost of debt
- IS NOT `Not the after-tax cost of debt (which is R_d × (1−T); the tax adjustment is applied within the WACC formula)`: Not the after-tax cost of debt (which is R_d × (1−T); the tax adjustment is applied within the WACC formula)
- IS NOT `Not the cost of equity (which is the return required by equity holders)`: Not the cost of equity (which is the return required by equity holders)
- IS NOT `Not the coupon rate on a bond (which may differ from the yield to maturity if the bond trades at a premium or discount)`: Not the coupon rate on a bond (which may differ from the yield to maturity if the bond trades at a premium or discount)
- IS NOT `Not the risk-free rate (which does not include the credit spread for the firm's default risk)`: Not the risk-free rate (which does not include the credit spread for the firm's default risk)
- RAG: "its borrowings.pressure group /'pref rutp/ noun a group of people who try to influence the government, the local town council or some other organisation pretax /prittæks/, pre-tax adjective before tax" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.546

**`tax_rate`** = `0.261` — *var:corporate-tax-rate-2*

Definition: Marginal corporate tax rate (T) applied to interest expense, reflecting the proportion of interest payments that are offset by tax savings. The after-tax cost of debt is lower than the pre-tax cost because interest is tax-deductible. This should be the marginal rate applicable to the next dollar of interest expense, not the average effective tax rate.

How used: The corporate marginal tax rate (T) applicable to the firm's interest expense deductions. This rate determines the tax shield benefit of debt financing, as interest payments are tax-deductible, reducing the effective cost of debt to R_d × (1−T). This should be the marginal (not average/effective) tax rate, expressed as a decimal (e.g., 0.21 for 21%).

Type: rate | Unit: None | Source: institutional
Valid range: [0, 0.6]
Edge range: [0, 0.55]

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
- RAG: "possibletax bill/'tæks bIl/ noun an amount of tax (to be) paidtax bracket /'ækks ,bææktt/ noun the section of people paying a particular level of income taxtax break/ttæks breIk/ noun an allowance whi" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.704

#### Output

**Result:** `0.20003800652118722`
  Computed WACC = (E/V)*R_e + (D/V)*R_d*(1-T)

#### Implicit Constraints (8)

3. **[NEVER_STATED | hard]** Total firm value V = E + D must be strictly positive (V > 0) to avoid division by zero in the weight calculations E/V and D/V.
3. **[NEVER_STATED | hard]** The capital structure weights E/V and D/V must sum to 1.0, which is guaranteed by the formula since V = E + D.
3. **[NEVER_STATED | soft]** The WACC formula assumes that the capital structure weights are based on market values of debt and equity, not book values, consistent with standard corporate finance practice (e.g., as taught in CFA curriculum and Brealey-Myers).
3. **[NEVER_STATED | soft]** The tax shield is computed using the simple Modigliani-Miller with taxes approach: the after-tax cost of debt is R_d × (1−T). This assumes the firm has sufficient taxable income to fully utilize the interest tax deduction.
3. **[NEVER_STATED | soft]** This two-component WACC formula considers only common equity and debt. It does not explicitly account for preferred stock as a separate financing source. If preferred stock exists, it should either be included in debt or equity, or a three-component WACC formula should be used instead.
3. **[NEVER_STATED | soft]** The formula assumes a stable target capital structure. If the firm's capital structure is expected to change significantly over time, a time-varying WACC or APV (Adjusted Present Value) approach may be more appropriate.
3. **[NEVER_STATED | soft]** The cost of equity (R_e) should be consistent with the firm's leverage level. As per the Hamada equation or Modigliani-Miller Proposition II, the cost of equity increases with leverage (D/E ratio). Therefore, cost_of_equity, debt_value, and equity_value are jointly determined.
3. **[NEVER_STATED | conditional_activation]** WACC should exceed the long-term growth rate when used as a discount rate in a Gordon Growth terminal value calculation; otherwise the terminal value formula produces a negative or infinite result.

#### Edge Cases (6)

- **When debt_value = 0 (all-equity firm), WACC reduces to cost_of_equity, as the debt term vanishes entirely.**
  Visibility: implicit | D_C: 0.4
- **When equity_value approaches 0 (nearly all-debt firm), WACC approaches pre_tax_cost_of_debt × (1 − tax_rate), but equity_value = 0 exactly causes division by zero in the total_value calculation if debt_value is also 0.**
  Visibility: implicit | D_C: 0.4
- **When tax_rate = 0, there is no tax shield benefit and WACC = (E/V)·R_e + (D/V)·R_d, equivalent to the unlevered WACC with no tax adjustment.**
  Visibility: implicit | D_C: 0.4
- **When tax_rate = 1.0, the after-tax cost of debt becomes zero, so WACC = (E/V)·R_e, which is economically unrealistic but mathematically valid.**
  Visibility: implicit | D_C: 0.4
- **When cost_of_equity = pre_tax_cost_of_debt × (1 − tax_rate), WACC equals this common rate regardless of capital structure weights, though this equality is economically unusual since equity is riskier than debt.**
  Visibility: implicit | D_C: 0.4
- **Very large debt_value relative to equity_value drives WACC toward the after-tax cost of debt, but in practice such extreme leverage would increase both cost_of_equity and pre_tax_cost_of_debt due to heightened financial distress risk.**
  Visibility: implicit | D_C: 0.4

#### Overlays (3)

- The WACC formula assumes that the capital structure weights are based on market values of debt and equity, not book values, consistent with standard corporate finance practice (e.g., as taught in CFA curriculum and Brealey-Myers).
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: The WACC formula assumes that the capital structure weights are based on market values of debt and equity, not book values, consistent with standard corporate finance practice (e.g., as taught in CFA ?*
- The tax shield is computed using the simple Modigliani-Miller with taxes approach: the after-tax cost of debt is R_d × (1−T). This assumes the firm has sufficient taxable income to fully utilize the interest tax deduction.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: The tax shield is computed using the simple Modigliani-Miller with taxes approach: the after-tax cost of debt is R_d × (1−T). This assumes the firm has sufficient taxable income to fully utilize the i?*
- This two-component WACC formula considers only common equity and debt. It does not explicitly account for preferred stock as a separate financing source. If preferred stock exists, it should either be included in debt or equity, or a three-component WACC formula should be used instead.
  Type: instrument_scope | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: This two-component WACC formula considers only common equity and debt. It does not explicitly account for preferred stock as a separate financing source. If preferred stock exists, it should either be?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:weighted_average_cost_of_capital_wacc:01`

Identify required inputs: equity_value, debt_value, cost_of_equity, pre_tax_cost_of_debt, tax_rate.
Action: gather_inputs
Refs: `var:market-value-of-equity-2`, `var:market-value-of-debt`, `var:r-e`, `var:pre-tax-cost-of-debt-2`, `var:corporate-tax-rate-2`

**[applicability_check]** `rs:weighted_average_cost_of_capital_wacc:02`

Verify the following constraints before computing:
- Total firm value V = E + D must be strictly positive (V > 0) to avoid division by zero in the weight calculations E/V and D/V.
- The capital structure weights E/V and D/V must sum to 1.0, which is guaranteed by the formula since V = E + D.
- The WACC formula assumes that the capital structure weights are based on market values of debt and equity, not book values, consistent with standard corporate finance practice (e.g., as taught in CFA curriculum and Brealey-Myers).
- The tax shield is computed using the simple Modigliani-Miller with taxes approach: the after-tax cost of debt is R_d × (1−T). This assumes the firm has sufficient taxable income to fully utilize the interest tax deduction.
- This two-component WACC formula considers only common equity and debt. It does not explicitly account for preferred stock as a separate financing source. If preferred stock exists, it should either be included in debt or equity, or a three-component WACC formula should be used instead.
- The formula assumes a stable target capital structure. If the firm's capital structure is expected to change significantly over time, a time-varying WACC or APV (Adjusted Present Value) approach may be more appropriate.
- The cost of equity (R_e) should be consistent with the firm's leverage level. As per the Hamada equation or Modigliani-Miller Proposition II, the cost of equity increases with leverage (D/E ratio). Therefore, cost_of_equity, debt_value, and equity_value are jointly determined.
- WACC should exceed the long-term growth rate when used as a discount rate in a Gordon Growth terminal value calculation; otherwise the terminal value formula produces a negative or infinite result.
Action: check_constraints

**[computation]** `rs:weighted_average_cost_of_capital_wacc:03`

Apply the formula: Computed WACC = (E/V)*R_e + (D/V)*R_d*(1-T).
Action: compute
Refs: `var:wacc`

**[validation]** `rs:weighted_average_cost_of_capital_wacc:04`

Validate the result against the following edge cases:
- When debt_value = 0 (all-equity firm), WACC reduces to cost_of_equity, as the debt term vanishes entirely.
- When equity_value approaches 0 (nearly all-debt firm), WACC approaches pre_tax_cost_of_debt × (1 − tax_rate), but equity_value = 0 exactly causes division by zero in the total_value calculation if debt_value is also 0.
- When tax_rate = 0, there is no tax shield benefit and WACC = (E/V)·R_e + (D/V)·R_d, equivalent to the unlevered WACC with no tax adjustment.
- When tax_rate = 1.0, the after-tax cost of debt becomes zero, so WACC = (E/V)·R_e, which is economically unrealistic but mathematically valid.
- When cost_of_equity = pre_tax_cost_of_debt × (1 − tax_rate), WACC equals this common rate regardless of capital structure weights, though this equality is economically unusual since equity is riskier than debt.
- Very large debt_value relative to equity_value drives WACC toward the after-tax cost of debt, but in practice such extreme leverage would increase both cost_of_equity and pre_tax_cost_of_debt due to heightened financial distress risk.
Action: validate

**[decision]** `rs:weighted_average_cost_of_capital_wacc:05`

Return the computed result: Computed WACC = (E/V)*R_e + (D/V)*R_d*(1-T).
Action: return
Refs: `var:wacc`

#### Test Vectors (3)

- `equity_value=6924.62, debt_value=6229328.0, cost_of_equity=0.4748, pre_tax_cost_of_debt=0.2486, tax_rate=0.0912` → **0.22620402** base case with typical values
- `equity_value=9105.02, debt_value=1222603.0, cost_of_equity=0.2689, pre_tax_cost_of_debt=0.1136, tax_rate=0.3135` → **0.07939767** variation with different seed
- `equity_value=2062.15, debt_value=3855217.0, cost_of_equity=0.3185, pre_tax_cost_of_debt=0.1341, tax_rate=0.0538` → **0.12698786** variation 2

#### Textbook References (3)

> "Maximizing EVA can be set as a target while maximizing an accounting profit or accounting rate of return can lead to an undesired outcome.The weighted average cost of capital, WACC, is computed using Merton's (1987) model of capital market equilibrium with incomplete infor- mation for the cost of equity component. The WACC is computed as in Table 1.Stewart (1990) defines the EVA as the difference between the rate of return to capital is used because the IRR cannot be measured."
> — *Exotic Derivatives and Risk*, p.572

> "The cost of debt, on the other hand, is driven by the interest rates set by creditors.Companies always seek to minimize their weighted average cost of capital (WACC), which provides an average rate that a company is expected to pay to finance its assets.Capital structure matters not only to keep the cost of capital at bay but also to maintain an optimal level of financial leverage."
> — *[Python for Finance Book 5 - Python for Finance Book 5] Quantitative Finance ...*, p.149

> "as in Table 1.Stewart (1990) defines the EVA as the difference between the net operating profit after taxes (NOPAT) and the cost of capital."
> — *Exotic Derivatives and Risk*, p.572

---

### Step 4: Alpha

`eq:alpha`

> Computes Jensen's alpha per period (not annualized despite the docstring) as the intercept of the CAPM characteristic line: the mean excess asset return minus beta times the mean excess market return, where beta is estimated via Cov(excess_r, excess_m)/Var(excess_m) using sample covariance and sample variance (ddof=1). Beta is computed as Cov(excess_r, excess_m)[sample] / Var(excess_m)[sample with ddof=1]. Note np.cov uses ddof=1 by default but np.var is called with ddof=1 explicitly, so both use N-1 denominator. This is the OLS slope of the characteristic line regression.

**Formula:** Annualized Jensen's alpha

**Use case:** Applied in Equity valuation & asset pricing. Feeds into: capm_expected_return, appraisal_ratio, henriksson_merton_timing. Jensen's alpha is meaningful only for diversified portfolios per Jensen (1968). For undiversified portfolios or hedge funds, the measure may be misleading because idiosyncratic risk is not captured.

**Context:** Computes Jensen's alpha per period (not annualized despite the docstring) as the intercept of the CAPM characteristic line: the mean excess asset return minus beta times the mean excess market return, where beta is estimated via Cov(excess_r, excess_m)/Var(excess_m) using sample covariance and sample variance (ddof=1).

#### Inputs

**`returns`** = `0.1135` — *var:log-returns*

Definition: Array of observed periodic returns on the asset or portfolio being evaluated. Each element corresponds to the same time period as the matching element in 'factor_returns'. Per Fabozzi (Financial Econometrics, eq. 5.2), this is r_it, the observed return on asset i for time t.

How used: Array of observed periodic returns on the asset or portfolio being evaluated. Each element corresponds to the same time period as the matching element in 'factor_returns'. Per Fabozzi (Financial Econometrics, eq. 5.2), this is r_it, the observed return on asset i for time t.

Type: rate | Unit: None | Source: market_observable
Valid range: [-1, 10]
Edge range: [-0.99, 5]

- IS NOT `not excess returns (the risk-free rate is subtracted internally)`: not excess returns (the risk-free rate is subtracted internally)
- IS NOT `not log returns (simple arithmetic returns are assumed)`: not log returns (simple arithmetic returns are assumed)
- IS NOT `not annualized returns but per-period returns`: not annualized returns but per-period returns
- IS NOT `not the market/benchmark returns (those are factor_returns)`: not the market/benchmark returns (those are factor_returns)
- IS NOT `not the excess return (R_i - R_f); the risk-free rate is subtracted internally`: not the excess return (R_i - R_f); the risk-free rate is subtracted internally
- IS NOT `not the active return (R_i - R_benchmark)`: not the active return (R_i - R_benchmark)
- IS NOT `not the expected return from CAPM`: not the expected return from CAPM
- IS NOT `not a cumulative return`: not a cumulative return
- IS NOT `not cumulative returns over the entire period`: not cumulative returns over the entire period
- IS NOT `not excess returns (returns minus risk-free rate)`: not excess returns (returns minus risk-free rate)
- IS NOT `not annualized returns`: not annualized returns
- IS NOT `not dollar P&L (returns are fractional price changes)`: not dollar P&L (returns are fractional price changes)
- IS NOT `not cumulative returns (which aggregate over multiple periods)`: not cumulative returns (which aggregate over multiple periods)
- IS NOT `not excess returns (which subtract a benchmark or risk-free rate)`: not excess returns (which subtract a benchmark or risk-free rate)
- IS NOT `not dollar P&L (which is in currency units, not proportional)`: not dollar P&L (which is in currency units, not proportional)
- IS NOT `not volatility (which is a summary statistic of returns)`: not volatility (which is a summary statistic of returns)
- IS NOT `not absolute returns (the function takes the absolute value internally)`: not absolute returns (the function takes the absolute value internally)
- IS NOT `not excess returns over a benchmark`: not excess returns over a benchmark
- IS NOT `not volatility or standard deviation of returns`: not volatility or standard deviation of returns
- IS NOT `not cumulative returns over the full period`: not cumulative returns over the full period
- IS NOT `not excess returns (returns above a benchmark or risk-free rate)`: not excess returns (returns above a benchmark or risk-free rate)
- IS NOT `not absolute returns (the function takes absolute values internally)`: not absolute returns (the function takes absolute values internally)
- IS NOT `not cumulative returns`: not cumulative returns
- IS NOT `not log returns (which would be summed rather than geometrically compounded)`: not log returns (which would be summed rather than geometrically compounded)
- IS NOT `not annualized returns (these are the raw periodic returns to be annualized)`: not annualized returns (these are the raw periodic returns to be annualized)
- IS NOT `not cumulative returns (each element is a single-period return)`: not cumulative returns (each element is a single-period return)
- IS NOT `not excess returns (no risk-free rate is subtracted)`: not excess returns (no risk-free rate is subtracted)
- IS NOT `not log (continuously compounded) returns`: not log (continuously compounded) returns
- IS NOT `not annualized returns — these are the raw periodic returns to be annualized`: not annualized returns — these are the raw periodic returns to be annualized
- IS NOT `not excess returns (returns net of risk-free rate)`: not excess returns (returns net of risk-free rate)
- IS NOT `not cumulative returns — each element is a single-period return`: not cumulative returns — each element is a single-period return
- IS NOT `not log returns (though for small returns the difference is negligible)`: not log returns (though for small returns the difference is negligible)
- IS NOT `not annualized returns (these are raw periodic returns to be annualized)`: not annualized returns (these are raw periodic returns to be annualized)
- IS NOT `not excess returns (no risk-free rate subtraction implied)`: not excess returns (no risk-free rate subtraction implied)
- IS NOT `not annualized returns (the function performs the annualization)`: not annualized returns (the function performs the annualization)
- IS NOT `not excess returns unless pre-computed as such`: not excess returns unless pre-computed as such
- IS NOT `not prices or cumulative returns`: not prices or cumulative returns
- IS NOT `not prices (must be returns, not levels)`: not prices (must be returns, not levels)
- IS NOT `not residuals from a mean model unless explicitly specified`: not residuals from a mean model unless explicitly specified
- IS NOT `not prices (must be returns)`: not prices (must be returns)
- IS NOT `not volatility estimates`: not volatility estimates
- IS NOT `not percentage returns (the function internally converts to percentages for the arch library)`: not percentage returns (the function internally converts to percentages for the arch library)
- IS NOT `not the residuals/innovations (those are computed internally by subtracting the mean)`: not the residuals/innovations (those are computed internally by subtracting the mean)
- IS NOT `not the conditional volatility series (which is the output)`: not the conditional volatility series (which is the output)
- IS NOT `not squared returns`: not squared returns
- IS NOT `not percentage returns (the function converts internally by multiplying by 100 for the arch library)`: not percentage returns (the function converts internally by multiplying by 100 for the arch library)
- IS NOT `not the conditional volatility (which is the output)`: not the conditional volatility (which is the output)
- IS NOT `not squared returns or residuals`: not squared returns or residuals
- IS NOT `not price levels`: not price levels
- IS NOT `not excess returns over the risk-free rate`: not excess returns over the risk-free rate
- IS NOT `not log returns (simple arithmetic returns assumed)`: not log returns (simple arithmetic returns assumed)
- IS NOT `not a single expected return value`: not a single expected return value
- IS NOT `not the excess return over the risk-free rate`: not the excess return over the risk-free rate
- IS NOT `not the expected return`: not the expected return
- IS NOT `not the active return relative to benchmark`: not the active return relative to benchmark
- IS NOT `not daily returns (bipower variation is designed for intraday high-frequency data)`: not daily returns (bipower variation is designed for intraday high-frequency data)
- IS NOT `not simple/arithmetic returns (theory assumes log returns)`: not simple/arithmetic returns (theory assumes log returns)
- IS NOT `not residuals from a model`: not residuals from a model
- IS NOT `not absolute returns`: not absolute returns
- IS NOT `not squared returns (which would give realized variance)`: not squared returns (which would give realized variance)
- IS NOT `not overnight returns`: not overnight returns
- IS NOT `not log returns (continuously compounded returns)`: not log returns (continuously compounded returns)
- IS NOT `not excess returns (risk-free rate is subtracted separately)`: not excess returns (risk-free rate is subtracted separately)
- IS NOT `not log returns (the function uses (1+r).cumprod() which assumes simple returns)`: not log returns (the function uses (1+r).cumprod() which assumes simple returns)
- IS NOT `not log returns`: not log returns
- IS NOT `not excess returns (no risk-free subtraction)`: not excess returns (no risk-free subtraction)
- IS NOT `Not raw/total returns (must be excess of the risk-free rate when used as dependent variable)`: Not raw/total returns (must be excess of the risk-free rate when used as dependent variable)
- IS NOT `Not factor returns themselves (those are the independent variables)`: Not factor returns themselves (those are the independent variables)
- IS NOT `Not a single scalar return (must be a time series)`: Not a single scalar return (must be a time series)
- IS NOT `Not annualized returns (should be periodic returns matching the factor frequency)`: Not annualized returns (should be periodic returns matching the factor frequency)
- IS NOT `Not raw (total) returns of the asset (must be excess returns, i.e., net of the risk-free rate)`: Not raw (total) returns of the asset (must be excess returns, i.e., net of the risk-free rate)
- IS NOT `Not factor returns alone (must include the asset's own excess return as dependent variable)`: Not factor returns alone (must include the asset's own excess return as dependent variable)
- IS NOT `Not annualized returns (should be period returns matching the factor frequency)`: Not annualized returns (should be period returns matching the factor frequency)
- IS NOT `not a single asset's return series (must be multi-column DataFrame)`: not a single asset's return series (must be multi-column DataFrame)
- IS NOT `not a covariance matrix itself (this is the raw return data input)`: not a covariance matrix itself (this is the raw return data input)
- IS NOT `not excess returns (no risk-free rate subtracted)`: not excess returns (no risk-free rate subtracted)
- IS NOT `not cumulative returns or price levels`: not cumulative returns or price levels
- IS NOT `not log returns (PyPortfolioOpt sample_cov assumes simple arithmetic returns)`: not log returns (PyPortfolioOpt sample_cov assumes simple arithmetic returns)
- IS NOT `not excess returns (returns minus risk-free rate), though excess returns could be passed`: not excess returns (returns minus risk-free rate), though excess returns could be passed
- IS NOT `not a price matrix (prices must be converted to returns first)`: not a price matrix (prices must be converted to returns first)
- IS NOT `not a pre-computed covariance or correlation matrix`: not a pre-computed covariance or correlation matrix
- IS NOT `not a single asset's return series (must be multi-asset DataFrame)`: not a single asset's return series (must be multi-asset DataFrame)
- IS NOT `not log returns (logarithmic returns would be summed, not compounded via product)`: not log returns (logarithmic returns would be summed, not compounded via product)
- IS NOT `not cumulative returns (this function computes cumulative from periodic)`: not cumulative returns (this function computes cumulative from periodic)
- IS NOT `not excess returns (no risk-free rate has been subtracted)`: not excess returns (no risk-free rate has been subtracted)
- IS NOT `not log returns (which would be summed rather than chain-linked)`: not log returns (which would be summed rather than chain-linked)
- IS NOT `not cumulative returns (which are the output)`: not cumulative returns (which are the output)
- IS NOT `not excess returns (unless explicitly computed as such before input)`: not excess returns (unless explicitly computed as such before input)
- IS NOT `not cumulative returns or portfolio values (those must be converted to periodic returns first)`: not cumulative returns or portfolio values (those must be converted to periodic returns first)
- IS NOT `not excess returns unless the MAR is set to zero`: not excess returns unless the MAR is set to zero
- IS NOT `not annualized returns (should be at the same frequency as the MAR)`: not annualized returns (should be at the same frequency as the MAR)
- IS NOT `not log returns (Sortino framework typically uses arithmetic returns)`: not log returns (Sortino framework typically uses arithmetic returns)
- IS NOT `not excess returns over the risk-free rate (unless MAR is set to the risk-free rate)`: not excess returns over the risk-free rate (unless MAR is set to the risk-free rate)
- IS NOT `not percentage returns (the function multiplies by 100 internally)`: not percentage returns (the function multiplies by 100 internally)
- IS NOT `not price levels (must be pre-computed returns)`: not price levels (must be pre-computed returns)
- IS NOT `not excess returns unless explicitly computed as such`: not excess returns unless explicitly computed as such
- IS NOT `not prices (which must be differenced/log-differenced first)`: not prices (which must be differenced/log-differenced first)
- IS NOT `not percentage returns (the function internally converts to percentages)`: not percentage returns (the function internally converts to percentages)
- IS NOT `not price levels or index levels`: not price levels or index levels
- IS NOT `not price levels (must be converted to returns first)`: not price levels (must be converted to returns first)
- IS NOT `not already in percentage form (function multiplies by 100)`: not already in percentage form (function multiplies by 100)
- IS NOT `not conditional variance estimates`: not conditional variance estimates
- IS NOT `not standardized residuals η_t`: not standardized residuals η_t
- IS NOT `not squared returns (the squaring is done internally)`: not squared returns (the squaring is done internally)
- IS NOT `not the volatility series itself (which is the output)`: not the volatility series itself (which is the output)
- IS NOT `not demeaned residuals (the implementation uses raw returns without mean subtraction)`: not demeaned residuals (the implementation uses raw returns without mean subtraction)
- IS NOT `not squared returns (the function squares them internally)`: not squared returns (the function squares them internally)
- IS NOT `not price levels or cumulative returns`: not price levels or cumulative returns
- IS NOT `not prices (must be returns, not price levels)`: not prices (must be returns, not price levels)
- IS NOT `not a single scalar return value`: not a single scalar return value
- IS NOT `not excess returns over a benchmark unless explicitly computed as such`: not excess returns over a benchmark unless explicitly computed as such
- IS NOT `Not a single return value but a time series of returns`: Not a single return value but a time series of returns
- IS NOT `Not cumulative returns or price levels`: Not cumulative returns or price levels
- IS NOT `Not excess returns over a benchmark (unless specifically constructed that way)`: Not excess returns over a benchmark (unless specifically constructed that way)
- IS NOT `Not log-prices (must be returns, i.e., differences or ratios of prices)`: Not log-prices (must be returns, i.e., differences or ratios of prices)
- IS NOT `not log returns (the function uses 1+r multiplicative compounding)`: not log returns (the function uses 1+r multiplicative compounding)
- IS NOT `not cumulative returns (the function computes cumulative product internally)`: not cumulative returns (the function computes cumulative product internally)
- IS NOT `not excess returns unless specifically intended`: not excess returns unless specifically intended
- IS NOT `not log returns (the function uses multiplicative compounding via 1+r)`: not log returns (the function uses multiplicative compounding via 1+r)
- IS NOT `not P&L in dollar terms`: not P&L in dollar terms
- IS NOT `not prices`: not prices
- IS NOT `not a pre-sorted array (sorting/percentile is handled internally)`: not a pre-sorted array (sorting/percentile is handled internally)
- IS NOT `Not losses (the function negates the mean of tail returns to express CVaR as a positive loss)`: Not losses (the function negates the mean of tail returns to express CVaR as a positive loss)
- IS NOT `Not risk factor returns (these are portfolio-level returns)`: Not risk factor returns (these are portfolio-level returns)
- IS NOT `Not simulated returns (though the function would work on simulated data)`: Not simulated returns (though the function would work on simulated data)
- IS NOT `not percentage returns (the function handles conversion internally)`: not percentage returns (the function handles conversion internally)
- IS NOT `not prices or price levels`: not prices or price levels
- IS NOT `not squared returns or variance series`: not squared returns or variance series
- IS NOT `not intraday high-frequency returns`: not intraday high-frequency returns
- IS NOT `not log prices (these must be differenced first)`: not log prices (these must be differenced first)
- IS NOT `not residuals from a prior model`: not residuals from a prior model
- IS NOT `not intraday returns (this is designed for daily or lower frequency)`: not intraday returns (this is designed for daily or lower frequency)
- IS NOT `not percentage returns (conversion is handled internally)`: not percentage returns (conversion is handled internally)
- IS NOT `not price levels or index values`: not price levels or index values
- IS NOT `not percentage returns (internally multiplied by 100)`: not percentage returns (internally multiplied by 100)
- IS NOT `not demeaned returns (the zero-mean assumption is imposed by the model)`: not demeaned returns (the zero-mean assumption is imposed by the model)
- IS NOT `not log prices`: not log prices
- IS NOT `not percentage returns (conversion handled internally)`: not percentage returns (conversion handled internally)
- IS NOT `not residuals from a prior regression`: not residuals from a prior regression
- IS NOT `not intraday returns`: not intraday returns
- IS NOT `not standardized residuals`: not standardized residuals
- IS NOT `not lagged returns (these are contemporaneous with signed_volume)`: not lagged returns (these are contemporaneous with signed_volume)
- IS NOT `not the price level`: not the price level
- IS NOT `not the market return`: not the market return
- IS NOT `not loss amounts (losses are negative returns here)`: not loss amounts (losses are negative returns here)
- IS NOT `not percentage returns scaled by 100`: not percentage returns scaled by 100
- IS NOT `not simulated returns (that would be Monte Carlo VaR)`: not simulated returns (that would be Monte Carlo VaR)
- IS NOT `not GARCH-filtered standardized residuals`: not GARCH-filtered standardized residuals
- IS NOT `not P&L in currency units (these are returns/rates)`: not P&L in currency units (these are returns/rates)
- IS NOT `not excess returns relative to a benchmark (unless pre-computed as such before passing in)`: not excess returns relative to a benchmark (unless pre-computed as such before passing in)
- IS NOT `not cumulative returns over the entire sample`: not cumulative returns over the entire sample
- IS NOT `not binary win/loss indicators—these are actual return magnitudes`: not binary win/loss indicators—these are actual return magnitudes
- IS NOT `not trade-level returns unless each element corresponds to one trade`: not trade-level returns unless each element corresponds to one trade
- IS NOT `not binary win/loss indicators (the function derives the binary classification internally)`: not binary win/loss indicators (the function derives the binary classification internally)
- IS NOT `not cumulative wealth or index levels`: not cumulative wealth or index levels
- IS NOT `not the factor returns (those are the independent variables)`: not the factor returns (those are the independent variables)
- IS NOT `not excess returns unless pre-computed by the user`: not excess returns unless pre-computed by the user
- IS NOT `not the residuals themselves (those are computed internally)`: not the residuals themselves (those are computed internally)
- IS NOT `not a portfolio return unless the asset is a portfolio`: not a portfolio return unless the asset is a portfolio
- IS NOT `not the excess return unless pre-computed`: not the excess return unless pre-computed
- IS NOT `not the residual return`: not the residual return
- IS NOT `not the expected return from the factor model`: not the expected return from the factor model
- IS NOT `not the active return relative to a benchmark`: not the active return relative to a benchmark
- IS NOT `not benchmark returns`: not benchmark returns
- IS NOT `not active returns (active returns are computed internally as returns − benchmark_returns)`: not active returns (active returns are computed internally as returns − benchmark_returns)
- IS NOT `not active returns (the difference is computed internally)`: not active returns (the difference is computed internally)
- IS NOT `not a covariance matrix (this is raw return data to be estimated)`: not a covariance matrix (this is raw return data to be estimated)
- IS NOT `not a single time series (must be 2D with multiple assets)`: not a single time series (must be 2D with multiple assets)
- IS NOT `not annualized returns (typically periodic returns at daily/weekly/monthly frequency)`: not annualized returns (typically periodic returns at daily/weekly/monthly frequency)
- IS NOT `not excess returns unless explicitly pre-computed`: not excess returns unless explicitly pre-computed
- IS NOT `not price data (must be returns)`: not price data (must be returns)
- IS NOT `not a pre-computed covariance matrix (the function estimates covariance from raw returns)`: not a pre-computed covariance matrix (the function estimates covariance from raw returns)
- IS NOT `not excess returns specifically (though excess returns can be used)`: not excess returns specifically (though excess returns can be used)
- IS NOT `not a 1D array of a single asset's returns (requires multiple assets)`: not a 1D array of a single asset's returns (requires multiple assets)
- IS NOT `not annualized returns necessarily; the output covariance will be in the same frequency as the input returns`: not annualized returns necessarily; the output covariance will be in the same frequency as the input returns
- IS NOT `not log/continuously compounded returns (the function uses 1+r multiplicative compounding)`: not log/continuously compounded returns (the function uses 1+r multiplicative compounding)
- IS NOT `not cumulative returns or a wealth index (the function constructs the wealth index internally)`: not cumulative returns or a wealth index (the function constructs the wealth index internally)
- IS NOT `not portfolio absolute values or NAV levels`: not portfolio absolute values or NAV levels
- IS NOT `not excess returns over a benchmark or risk-free rate`: not excess returns over a benchmark or risk-free rate
- IS NOT `Not log returns (the function uses 1+r multiplicative compounding, not exp(r))`: Not log returns (the function uses 1+r multiplicative compounding, not exp(r))
- IS NOT `Not cumulative returns or a wealth index (the function internally compounds the returns)`: Not cumulative returns or a wealth index (the function internally compounds the returns)
- IS NOT `Not portfolio values or prices (the function assumes returns, not levels)`: Not portfolio values or prices (the function assumes returns, not levels)
- IS NOT `Not excess returns over a benchmark (this is total return drawdown, not active return drawdown)`: Not excess returns over a benchmark (this is total return drawdown, not active return drawdown)
- IS NOT `not a single asset's return series (must be multi-asset)`: not a single asset's return series (must be multi-asset)
- IS NOT `not cumulative returns (must be periodic returns)`: not cumulative returns (must be periodic returns)
- IS NOT `not a covariance matrix`: not a covariance matrix
- IS NOT `not expected returns vector (the mean is computed internally)`: not expected returns vector (the mean is computed internally)
- IS NOT `not expected returns (mean vector μ)`: not expected returns (mean vector μ)
- IS NOT `not excess returns unless explicitly stated`: not excess returns unless explicitly stated
- IS NOT `not the simulated returns (those are generated internally)`: not the simulated returns (those are generated internally)
- IS NOT `not loss amounts`: not loss amounts
- IS NOT `not simulated returns (these are the historical inputs used for calibration)`: not simulated returns (these are the historical inputs used for calibration)
- IS NOT `not P&L in currency units`: not P&L in currency units
- IS NOT `not GARCH-filtered returns`: not GARCH-filtered returns
- IS NOT `not benchmark returns (those are a separate parameter)`: not benchmark returns (those are a separate parameter)
- IS NOT `not excess returns (risk-free rate is subtracted internally)`: not excess returns (risk-free rate is subtracted internally)
- IS NOT `not log returns unless the user explicitly provides them as such`: not log returns unless the user explicitly provides them as such
- IS NOT `not log returns unless explicitly stated`: not log returns unless explicitly stated
- IS NOT `not cumulative returns or wealth index values`: not cumulative returns or wealth index values
- IS NOT `not annualized returns (should be periodic returns)`: not annualized returns (should be periodic returns)
- IS NOT `not excess returns (the threshold adjustment is handled internally)`: not excess returns (the threshold adjustment is handled internally)
- IS NOT `not cumulative returns (must be period-by-period returns)`: not cumulative returns (must be period-by-period returns)
- IS NOT `not excess returns unless the threshold is adjusted accordingly`: not excess returns unless the threshold is adjusted accordingly
- IS NOT `not annualized returns (should be in the same frequency as required_return)`: not annualized returns (should be in the same frequency as required_return)
- IS NOT `not portfolio weights`: not portfolio weights
- IS NOT `not drawdowns themselves (drawdowns are derived internally)`: not drawdowns themselves (drawdowns are derived internally)
- IS NOT `not cumulative returns (periodic returns are compounded internally)`: not cumulative returns (periodic returns are compounded internally)
- IS NOT `not excess returns (no benchmark subtraction)`: not excess returns (no benchmark subtraction)
- IS NOT `not prices or wealth levels`: not prices or wealth levels
- IS NOT `not portfolio prices or NAV (returns are expected, not levels)`: not portfolio prices or NAV (returns are expected, not levels)
- IS NOT `not drawdown values themselves`: not drawdown values themselves
- IS NOT `not individual asset returns (should be portfolio-level returns)`: not individual asset returns (should be portfolio-level returns)
- IS NOT `not percentage returns`: not percentage returns
- IS NOT `not excess returns over a benchmark unless intended`: not excess returns over a benchmark unless intended
- IS NOT `not individual asset returns (these are portfolio-level returns)`: not individual asset returns (these are portfolio-level returns)
- IS NOT `not cumulative returns or wealth indices`: not cumulative returns or wealth indices
- IS NOT `not excess returns over a benchmark (unless that is the intended portfolio)`: not excess returns over a benchmark (unless that is the intended portfolio)
- IS NOT `not annualized returns (should be at the VaR horizon frequency, typically daily)`: not annualized returns (should be at the VaR horizon frequency, typically daily)
- IS NOT `not individual asset returns unless the portfolio is a single asset`: not individual asset returns unless the portfolio is a single asset
- IS NOT `not percentage returns (should be decimal)`: not percentage returns (should be decimal)
- IS NOT `not cumulative wealth ratios`: not cumulative wealth ratios
- IS NOT `not individual asset returns (must be portfolio-level)`: not individual asset returns (must be portfolio-level)
- IS NOT `not annualized returns unless computing annual VaR`: not annualized returns unless computing annual VaR
- IS NOT `not GARCH conditional variance forecasts`: not GARCH conditional variance forecasts
- IS NOT `not market excess returns (which are provided separately)`: not market excess returns (which are provided separately)
- IS NOT `not log returns unless explicitly computed as such`: not log returns unless explicitly computed as such
- IS NOT `not excess returns over the risk-free rate despite the internal variable naming`: not excess returns over the risk-free rate despite the internal variable naming
- IS NOT `not excess returns (no risk-free rate subtracted in the implementation)`: not excess returns (no risk-free rate subtracted in the implementation)
- IS NOT `not log price levels`: not log price levels
- IS NOT `not market returns`: not market returns
- IS NOT `not absolute P&L in currency terms (though the ratio would be the same if consistently denominated)`: not absolute P&L in currency terms (though the ratio would be the same if consistently denominated)
- IS NOT `not cumulative returns or a wealth index`: not cumulative returns or a wealth index
- IS NOT `not excess returns over a benchmark (this measures raw strategy profitability)`: not excess returns over a benchmark (this measures raw strategy profitability)
- IS NOT `not individual trade returns (these are periodic time-series returns)`: not individual trade returns (these are periodic time-series returns)
- IS NOT `Not absolute P&L in currency terms (these are fractional returns, though the ratio is scale-invariant)`: Not absolute P&L in currency terms (these are fractional returns, though the ratio is scale-invariant)
- IS NOT `Not cumulative returns (these are period-by-period returns)`: Not cumulative returns (these are period-by-period returns)
- IS NOT `Not excess returns over a benchmark (this measures raw strategy profitability)`: Not excess returns over a benchmark (this measures raw strategy profitability)
- IS NOT `Not log returns (standard simple returns are expected by quantstats)`: Not log returns (standard simple returns are expected by quantstats)
- IS NOT `not a single asset's return series`: not a single asset's return series
- IS NOT `not expected returns (means are computed internally)`: not expected returns (means are computed internally)
- IS NOT `not excess returns unless pre-processed`: not excess returns unless pre-processed
- IS NOT `not expected returns (mean vector)`: not expected returns (mean vector)
- IS NOT `not a 1D array of single-asset returns`: not a 1D array of single-asset returns
- IS NOT `not a covariance matrix itself`: not a covariance matrix itself
- IS NOT `not a single asset's return series (must be 2D with multiple assets)`: not a single asset's return series (must be 2D with multiple assets)
- IS NOT `not a pre-computed covariance matrix`: not a pre-computed covariance matrix
- IS NOT `not demeaned returns (the implementation does not subtract means)`: not demeaned returns (the implementation does not subtract means)
- IS NOT `not correlation matrix inputs`: not correlation matrix inputs
- IS NOT `not prices or portfolio values`: not prices or portfolio values
- IS NOT `not excess returns unless explicitly computed`: not excess returns unless explicitly computed
- IS NOT `not annualized returns unless each element represents an annual period`: not annualized returns unless each element represents an annual period
- IS NOT `Not price levels or cumulative wealth values`: Not price levels or cumulative wealth values
- IS NOT `Not excess returns unless the target is set to zero and returns are already in excess form`: Not excess returns unless the target is set to zero and returns are already in excess form
- IS NOT `Not a single scalar return value`: Not a single scalar return value
- IS NOT `Not annualized returns unless each observation represents one year`: Not annualized returns unless each observation represents one year
- IS NOT `not excess returns (the risk-free rate is subtracted internally by empyrical)`: not excess returns (the risk-free rate is subtracted internally by empyrical)
- IS NOT `not annualized returns (empyrical handles annualization internally)`: not annualized returns (empyrical handles annualization internally)
- IS NOT `not log returns (empyrical expects simple/arithmetic returns)`: not log returns (empyrical expects simple/arithmetic returns)
- IS NOT `Not cumulative returns — these are period-by-period returns`: Not cumulative returns — these are period-by-period returns
- IS NOT `Not log returns (continuously compounded returns)`: Not log returns (continuously compounded returns)
- IS NOT `Not excess returns over a benchmark`: Not excess returns over a benchmark
- IS NOT `Not annualized returns`: Not annualized returns
- IS NOT `not annualized returns (they are per-period)`: not annualized returns (they are per-period)
- IS NOT `not annualized returns (periodicity is inferred by quantstats)`: not annualized returns (periodicity is inferred by quantstats)
- IS NOT `not log returns (the quantstats library expects simple returns)`: not log returns (the quantstats library expects simple returns)
- IS NOT `not returns from the recent/current period (those are used for regular VaR)`: not returns from the recent/current period (those are used for regular VaR)
- IS NOT `not P&L in currency terms (these are returns/rates of change)`: not P&L in currency terms (these are returns/rates of change)
- IS NOT `not P&L values (these are returns, not dollar losses)`: not P&L values (these are returns, not dollar losses)
- IS NOT `not simulated returns from a parametric model`: not simulated returns from a parametric model
- IS NOT `not the normal-period returns used for regular VaR`: not the normal-period returns used for regular VaR
- IS NOT `not prices or levels`: not prices or levels
- IS NOT `not a single return value`: not a single return value
- IS NOT `not drawdown series`: not drawdown series
- IS NOT `not expected returns (a scalar)`: not expected returns (a scalar)
- IS NOT `not active returns (which are already the difference R_p - R_b)`: not active returns (which are already the difference R_p - R_b)
- IS NOT `not excess returns (risk-free rate is subtracted internally for the numerator only)`: not excess returns (risk-free rate is subtracted internally for the numerator only)
- IS NOT `not alpha or residual returns`: not alpha or residual returns
- IS NOT `not excess returns (risk-free rate is subtracted from the mean internally)`: not excess returns (risk-free rate is subtracted from the mean internally)
- IS NOT `not active returns (portfolio minus benchmark)`: not active returns (portfolio minus benchmark)
- IS NOT `not drawdowns themselves (drawdowns are derived internally from these returns)`: not drawdowns themselves (drawdowns are derived internally from these returns)
- IS NOT `not excess returns`: not excess returns
- IS NOT `not prices (returns are fractional changes, not price levels)`: not prices (returns are fractional changes, not price levels)
- IS NOT `not portfolio prices or NAV levels (the function expects returns)`: not portfolio prices or NAV levels (the function expects returns)
- IS NOT `not excess returns (unless pre-computed)`: not excess returns (unless pre-computed)
- IS NOT `not drawdown values themselves (drawdowns are computed internally)`: not drawdown values themselves (drawdowns are computed internally)
- IS NOT `not benchmark returns (those define the up-market filter and denominator)`: not benchmark returns (those define the up-market filter and denominator)
- IS NOT `not the upside capture ratio itself (which is the output)`: not the upside capture ratio itself (which is the output)
- IS NOT `not the benchmark returns used to define up-market periods`: not the benchmark returns used to define up-market periods
- IS NOT `Not cumulative or compounded returns`: Not cumulative or compounded returns
- IS NOT `Not log returns`: Not log returns
- IS NOT `not excess returns over a risk-free rate`: not excess returns over a risk-free rate
- IS NOT `not log returns (though log returns could be passed, the interpretation changes)`: not log returns (though log returns could be passed, the interpretation changes)
- IS NOT `not cumulative returns or price levels (which must be differenced first)`: not cumulative returns or price levels (which must be differenced first)
- IS NOT `not simple (arithmetic) returns (though the test can be applied, log returns are standard)`: not simple (arithmetic) returns (though the test can be applied, log returns are standard)
- IS NOT `not q-period aggregated returns (those are computed internally)`: not q-period aggregated returns (those are computed internally)
- IS NOT `not cumulative returns or price levels (the function expects period-by-period returns)`: not cumulative returns or price levels (the function expects period-by-period returns)
- IS NOT `not simple (arithmetic) returns if the random walk test is intended for log prices`: not simple (arithmetic) returns if the random walk test is intended for log prices
- IS NOT `not excess returns (no benchmark subtraction is performed)`: not excess returns (no benchmark subtraction is performed)
- IS NOT `not volatility or variance series`: not volatility or variance series
- IS NOT `not residuals from a GARCH model (those would be standardized residuals)`: not residuals from a GARCH model (those would be standardized residuals)
- IS NOT `not residuals from an ARMA model (though those could also be tested)`: not residuals from an ARMA model (though those could also be tested)
- IS NOT `not cumulative or compounded returns over the full period`: not cumulative or compounded returns over the full period
- IS NOT `not excess returns (benchmark has not been subtracted)`: not excess returns (benchmark has not been subtracted)
- IS NOT `not log returns unless explicitly converted beforehand`: not log returns unless explicitly converted beforehand
- IS NOT `not trade-level P&L in currency units—these must be returns in decimal form`: not trade-level P&L in currency units—these must be returns in decimal form
- IS NOT `not excess returns over a benchmark (those would first subtract a benchmark return)`: not excess returns over a benchmark (those would first subtract a benchmark return)
- IS NOT `not log returns (the function uses arithmetic returns directly)`: not log returns (the function uses arithmetic returns directly)
- IS NOT `not trade-level P&L in currency units (these must be expressed as rates of return)`: not trade-level P&L in currency units (these must be expressed as rates of return)
- RAG: "profits or income from investment о The company is looking for quick returns on its investment." — Dictionary of Banking and Finance (Bloomsbury, 2015), p.614

**`factor_returns`** = `0.066` — *var:factor-returns*

Definition: Array of observed periodic returns on the market portfolio (or benchmark index) used as the single systematic factor in the CAPM. Each element corresponds to the same time period as the matching element in 'returns'. Per Fabozzi (Financial Econometrics, eq. 5.2), this is r_Mt, the observed return on the market portfolio for time t.

How used: Array of observed periodic returns on the market portfolio (or benchmark index) used as the single systematic factor in the CAPM. Each element corresponds to the same time period as the matching element in 'returns'. Per Fabozzi (Financial Econometrics, eq. 5.2), this is r_Mt, the observed return on the market portfolio for time t.

Type: rate | Unit: None | Source: market_observable
Valid range: [-1, 10]
Edge range: [-0.99, 5]

- IS NOT `not the market excess return (the risk-free rate is subtracted internally)`: not the market excess return (the risk-free rate is subtracted internally)
- IS NOT `not a single scalar expected market return but a time series of realized returns`: not a single scalar expected market return but a time series of realized returns
- IS NOT `not a multi-factor return matrix (this is a single-factor CAPM model)`: not a multi-factor return matrix (this is a single-factor CAPM model)
- IS NOT `not the market risk premium (lambda)`: not the market risk premium (lambda)
- IS NOT `not the market excess return (R_m - R_f); the risk-free rate is subtracted internally`: not the market excess return (R_m - R_f); the risk-free rate is subtracted internally
- IS NOT `not the market risk premium (E[R_m] - R_f)`: not the market risk premium (E[R_m] - R_f)
- IS NOT `not a multi-factor return matrix`: not a multi-factor return matrix
- IS NOT `not the market portfolio weight vector`: not the market portfolio weight vector
- IS NOT `not market excess returns (the fallback path does not subtract risk_free_rate despite the parameter existing)`: not market excess returns (the fallback path does not subtract risk_free_rate despite the parameter existing)
- IS NOT `not factor risk premia (lambda values in APT)`: not factor risk premia (lambda values in APT)
- IS NOT `not a multi-factor return matrix (single factor only)`: not a multi-factor return matrix (single factor only)
- IS NOT `not the expected market return (it is a time series of realized returns)`: not the expected market return (it is a time series of realized returns)
- IS NOT `not the market excess return (the risk_free_rate parameter is accepted but the fallback implementation does not subtract it)`: not the market excess return (the risk_free_rate parameter is accepted but the fallback implementation does not subtract it)
- IS NOT `not the market risk premium`: not the market risk premium
- IS NOT `not the expected market return`: not the expected market return
- IS NOT `Not the asset's own returns (those are in the 'returns' parameter)`: Not the asset's own returns (those are in the 'returns' parameter)
- IS NOT `Not factor loadings/betas (those are the regression output)`: Not factor loadings/betas (those are the regression output)
- IS NOT `Not a single factor series (this contains all four factors)`: Not a single factor series (this contains all four factors)
- IS NOT `Not risk-free rate adjusted returns (MKT is already excess of risk-free)`: Not risk-free rate adjusted returns (MKT is already excess of risk-free)
- IS NOT `Not individual stock returns (these are systematic factor portfolio returns)`: Not individual stock returns (these are systematic factor portfolio returns)
- IS NOT `Not the asset's excess returns (which are the dependent variable)`: Not the asset's excess returns (which are the dependent variable)
- IS NOT `Not factor exposures/betas (which are the regression coefficients to be estimated)`: Not factor exposures/betas (which are the regression coefficients to be estimated)
- IS NOT `Not raw market returns (MKT is already the market excess return, R_m - R_f)`: Not raw market returns (MKT is already the market excess return, R_m - R_f)
- IS NOT `not factor risk premia (lambda values); these are realized factor returns`: not factor risk premia (lambda values); these are realized factor returns
- IS NOT `not factor betas/loadings (those are regression coefficients, not inputs)`: not factor betas/loadings (those are regression coefficients, not inputs)
- IS NOT `not the asset's own returns (those are the dependent variable)`: not the asset's own returns (those are the dependent variable)
- IS NOT `not excess returns unless pre-computed as such by the user`: not excess returns unless pre-computed as such by the user
- IS NOT `not the factor risk premia (lambda_k)`: not the factor risk premia (lambda_k)
- IS NOT `not the factor betas/loadings`: not the factor betas/loadings
- IS NOT `not excess returns unless pre-computed as such`: not excess returns unless pre-computed as such
- IS NOT `not the residuals themselves`: not the residuals themselves
- RAG: "16214 Factor Selection via Machine LearningFinally, we need a set of atsetassess." — Tidy Finance with R (Voigt et al.), p.180

**`risk_free_rate`** = `0.0586` — *var:risk-free-rate-2*

Definition: The risk-free rate of return per period, used to compute excess returns for both the asset and the market. Per Fabozzi (Financial Econometrics, eq. 5.2), this is r_ft, the observed return on the risk-free asset. Here it is assumed constant across all periods (scalar).

How used: The risk-free rate of return per period, used to compute excess returns for both the asset and the market. Per Fabozzi (Financial Econometrics, eq. 5.2), this is r_ft, the observed return on the risk-free asset. Here it is assumed constant across all periods (scalar).

Type: rate | Unit: None | Source: market_observable
Valid range: [-0.05, 0.2]
Edge range: [-0.02, 0.05]

- IS NOT `not an annualized rate (must match the return period frequency)`: not an annualized rate (must match the return period frequency)
- IS NOT `not the equity risk premium (which is R_m − R_f)`: not the equity risk premium (which is R_m − R_f)
- IS NOT `not a continuously compounded rate (used as simple subtraction)`: not a continuously compounded rate (used as simple subtraction)
- IS NOT `not a time-varying series (a single scalar applied uniformly)`: not a time-varying series (a single scalar applied uniformly)
- IS NOT `not an annualized rate (must match the periodicity of returns)`: not an annualized rate (must match the periodicity of returns)
- IS NOT `not the risk premium`: not the risk premium
- IS NOT `not the discount rate for equity valuation`: not the discount rate for equity valuation
- IS NOT `not the expected return on the market`: not the expected return on the market
- IS NOT `not an annualized risk-free rate (must match the periodicity of the return series)`: not an annualized risk-free rate (must match the periodicity of the return series)
- IS NOT `not a time series of risk-free rates (it is a single scalar applied uniformly to all periods)`: not a time series of risk-free rates (it is a single scalar applied uniformly to all periods)
- IS NOT `not the Treasury yield directly unless converted to the matching period frequency`: not the Treasury yield directly unless converted to the matching period frequency
- IS NOT `not an annualized risk-free rate (must match the periodicity of the return arrays)`: not an annualized risk-free rate (must match the periodicity of the return arrays)
- IS NOT `not a time-varying series of risk-free rates (this implementation uses a single scalar)`: not a time-varying series of risk-free rates (this implementation uses a single scalar)
- IS NOT `not the expected market risk premium E(R_M) - R_f`: not the expected market risk premium E(R_M) - R_f
- IS NOT `not the portfolio's required return`: not the portfolio's required return
- IS NOT `not a factor risk premium (it is the base rate, not compensation for risk)`: not a factor risk premium (it is the base rate, not compensation for risk)
- IS NOT `not the expected market return`: not the expected market return
- IS NOT `not a per-period rate if factor_risk_premia are annualized (must match periodicity)`: not a per-period rate if factor_risk_premia are annualized (must match periodicity)
- IS NOT `not a continuously compounded rate (used additively)`: not a continuously compounded rate (used additively)
- IS NOT `not the cost of equity`: not the cost of equity
- IS NOT `not a factor risk premium`: not a factor risk premium
- IS NOT `not the discount rate for DCF valuation`: not the discount rate for DCF valuation
- IS NOT `not used in the fallback implementation (only used if empyrical is installed)`: not used in the fallback implementation (only used if empyrical is installed)
- IS NOT `not an annualized rate (should match return periodicity)`: not an annualized rate (should match return periodicity)
- IS NOT `not the equity risk premium`: not the equity risk premium
- IS NOT `not used in the fallback numpy implementation`: not used in the fallback numpy implementation
- IS NOT `not the discount rate`: not the discount rate
- IS NOT `not a per-period risk-free rate (it is the total period risk-free return)`: not a per-period risk-free rate (it is the total period risk-free return)
- IS NOT `not an annualized risk-free rate`: not an annualized risk-free rate
- IS NOT `not a continuously compounded rate`: not a continuously compounded rate
- IS NOT `not a spread or premium`: not a spread or premium
- IS NOT `not a per-period risk-free rate (it is the total over the full evaluation horizon)`: not a per-period risk-free rate (it is the total over the full evaluation horizon)
- IS NOT `not the continuously compounded risk-free rate`: not the continuously compounded risk-free rate
- IS NOT `not the excess return itself`: not the excess return itself
- IS NOT `Not the expected market return`: Not the expected market return
- IS NOT `Not the equity risk premium`: Not the equity risk premium
- IS NOT `Not a corporate bond yield`: Not a corporate bond yield
- IS NOT `Not the real risk-free rate (typically nominal unless stated otherwise)`: Not the real risk-free rate (typically nominal unless stated otherwise)
- IS NOT `not the corporate bond yield`: not the corporate bond yield
- IS NOT `not the real risk-free rate unless inflation is zero`: not the real risk-free rate unless inflation is zero
- IS NOT `Not a discretely compounded rate (the implementation uses continuous compounding via exp(-r×t))`: Not a discretely compounded rate (the implementation uses continuous compounding via exp(-r×t))
- IS NOT `Not the hazard rate or default intensity`: Not the hazard rate or default intensity
- IS NOT `Not the CDS spread`: Not the CDS spread
- IS NOT `Not a credit-risky yield`: Not a credit-risky yield
- IS NOT `Not the hazard rate (default intensity)`: Not the hazard rate (default intensity)
- IS NOT `Not a discrete compounding rate (the implementation uses continuous compounding via np.exp)`: Not a discrete compounding rate (the implementation uses continuous compounding via np.exp)
- IS NOT `Not the risky discount rate`: Not the risky discount rate
- IS NOT `not the cost of debt (which includes a credit spread)`: not the cost of debt (which includes a credit spread)
- IS NOT `not the LIBOR/SOFR rate (which contains some credit risk)`: not the LIBOR/SOFR rate (which contains some credit risk)
- IS NOT `Not the cost of debt for the firm (which includes a credit spread)`: Not the cost of debt for the firm (which includes a credit spread)
- IS NOT `Not the LIBOR/SOFR rate (which contains credit risk)`: Not the LIBOR/SOFR rate (which contains credit risk)
- IS NOT `Not the real risk-free rate (unless inflation is zero)`: Not the real risk-free rate (unless inflation is zero)
- IS NOT `Not the MAR (minimum acceptable return) used in the Sortino ratio`: Not the MAR (minimum acceptable return) used in the Sortino ratio
- IS NOT `Not the expected return of the portfolio`: Not the expected return of the portfolio
- IS NOT `Not a spread or premium`: Not a spread or premium
- IS NOT `Not continuously compounded unless expected_returns are also continuously compounded`: Not continuously compounded unless expected_returns are also continuously compounded
- IS NOT `not the minimum acceptable return (MAR) in the Sortino ratio`: not the minimum acceptable return (MAR) in the Sortino ratio
- IS NOT `not the benchmark return`: not the benchmark return
- IS NOT `not the expected portfolio return`: not the expected portfolio return
- IS NOT `not a spread or excess return`: not a spread or excess return
- IS NOT `not an annualized rate when returns are sub-annual (must match return frequency)`: not an annualized rate when returns are sub-annual (must match return frequency)
- IS NOT `not a continuously compounded rate (used in simple arithmetic here)`: not a continuously compounded rate (used in simple arithmetic here)
- IS NOT `not the hurdle rate or MAR`: not the hurdle rate or MAR
- IS NOT `not an annualized rate unless returns are annual`: not an annualized rate unless returns are annual
- IS NOT `Not the expected market return E[Rm]`: Not the expected market return E[Rm]
- IS NOT `Not a corporate bond yield (which includes credit risk)`: Not a corporate bond yield (which includes credit risk)
- IS NOT `Not the real risk-free rate (this is typically nominal unless specified)`: Not the real risk-free rate (this is typically nominal unless specified)
- IS NOT `not the LIBOR/SOFR rate (though sometimes used as a proxy)`: not the LIBOR/SOFR rate (though sometimes used as a proxy)
- IS NOT `not the real risk-free rate (unless inflation is zero)`: not the real risk-free rate (unless inflation is zero)
- IS NOT `not the hurdle rate or MAR used in the Sortino ratio`: not the hurdle rate or MAR used in the Sortino ratio
- IS NOT `not an annualized rate (must match return frequency)`: not an annualized rate (must match return frequency)
- IS NOT `not the hurdle rate for the Sortino ratio`: not the hurdle rate for the Sortino ratio
- IS NOT `not the credit spread (which is the output of this function)`: not the credit spread (which is the output of this function)
- IS NOT `not the yield to maturity of the corporate bond`: not the yield to maturity of the corporate bond
- IS NOT `not a discretely compounded rate`: not a discretely compounded rate
- IS NOT `not the LIBOR/SOFR rate (though sometimes used as proxy)`: not the LIBOR/SOFR rate (though sometimes used as proxy)
- IS NOT `not the credit spread (which is what this function computes)`: not the credit spread (which is what this function computes)
- IS NOT `not the yield to maturity of the risky bond`: not the yield to maturity of the risky bond
- IS NOT `not a discrete compounding rate (the formula uses continuous compounding via e^{-rT})`: not a discrete compounding rate (the formula uses continuous compounding via e^{-rT})
- IS NOT `not the hazard rate or default intensity`: not the hazard rate or default intensity
- IS NOT `not the hurdle rate for a fund`: not the hurdle rate for a fund
- IS NOT `not a continuously compounded rate (it is used as a simple rate in the Sharpe ratio)`: not a continuously compounded rate (it is used as a simple rate in the Sharpe ratio)
- IS NOT `not the lending rate if different from borrowing rate`: not the lending rate if different from borrowing rate
- IS NOT `not the portfolio expected return`: not the portfolio expected return
- IS NOT `not the hurdle rate for performance fees`: not the hurdle rate for performance fees
- IS NOT `not the discount rate in DCF valuation`: not the discount rate in DCF valuation
- IS NOT `not the MAR or hurdle rate`: not the MAR or hurdle rate
- IS NOT `not used in the beta computation in this implementation`: not used in the beta computation in this implementation
- IS NOT `not an annualized rate if returns are sub-annual (despite docstring)`: not an annualized rate if returns are sub-annual (despite docstring)
- IS NOT `not the hurdle rate`: not the hurdle rate
- IS NOT `not an annualized risk-free rate (must match the return series periodicity)`: not an annualized risk-free rate (must match the return series periodicity)
- IS NOT `not a time-varying series of risk-free rates (it is a single constant scalar)`: not a time-varying series of risk-free rates (it is a single constant scalar)
- IS NOT `not a time-varying series of risk-free rates`: not a time-varying series of risk-free rates
- IS NOT `not the market risk premium`: not the market risk premium
- IS NOT `not the portfolio's hurdle rate`: not the portfolio's hurdle rate
- RAG: "to its assets (cash deposits and gold, for example, have no risk, while loans to Third World countries have a high risk)risk capital /rrsk kæpIt(θ))/ noun same as venture capitalrisk-free/ rIsk 'fri:/" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.620

#### Output

**Result:** `nan`
  Annualized Jensen's alpha

#### Implicit Constraints (5)

4. **[NEVER_STATED | hard]** Beta is computed as Cov(excess_r, excess_m)[sample] / Var(excess_m)[sample with ddof=1]. Note np.cov uses ddof=1 by default but np.var is called with ddof=1 explicitly, so both use N-1 denominator. This is the OLS slope of the characteristic line regression.
4. **[NEVER_STATED | hard]** Despite the docstring claiming 'Annualized Jensen's alpha', the implementation returns per-period alpha (mean excess return minus beta times mean excess market return) with no annualization factor applied.
4. **[NEVER_STATED | soft]** Jensen's alpha is meaningful only for diversified portfolios per Jensen (1968). For undiversified portfolios or hedge funds, the measure may be misleading because idiosyncratic risk is not captured.
4. **[NEVER_STATED | soft]** Assumes the CAPM single-factor model is the correct asset pricing model. If additional factors (size, value, momentum) are priced, Jensen's alpha will capture those exposures as apparent outperformance or underperformance.
4. **[NEVER_STATED | hard]** The risk-free rate must be expressed in the same periodicity as the return observations. A mismatch (e.g., annual rate with monthly returns) will produce incorrect excess returns.

#### Edge Cases (4)

- **If all factor_returns are identical (zero variance of excess market returns), division by zero occurs in beta calculation, producing NaN or Inf.**
  Visibility: implicit | D_C: 0.4
- **If risk_free_rate equals the mean of factor_returns, the mean excess market return is zero, but beta is still well-defined; alpha equals the mean excess asset return.**
  Visibility: implicit | D_C: 0.4
- **If returns and factor_returns are perfectly correlated, alpha is the intercept of a perfect linear fit.**
  Visibility: implicit | D_C: 0.4
- **If arrays have length 1, np.cov returns a 2x2 matrix of NaN (insufficient data for sample covariance).**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- Despite the docstring claiming 'Annualized Jensen's alpha', the implementation returns per-period alpha (mean excess return minus beta times mean excess market return) with no annualization factor applied.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: Despite the docstring claiming 'Annualized Jensen's alpha', the implementation returns per-period alpha (mean excess return minus beta times mean excess market return) with no annualization factor app?*
- Jensen's alpha is meaningful only for diversified portfolios per Jensen (1968). For undiversified portfolios or hedge funds, the measure may be misleading because idiosyncratic risk is not captured.
  Type: instrument_scope | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: Jensen's alpha is meaningful only for diversified portfolios per Jensen (1968). For undiversified portfolios or hedge funds, the measure may be misleading because idiosyncratic risk is not captured.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:alpha:01`

Identify required inputs: returns, factor_returns, risk_free_rate.
Action: gather_inputs
Refs: `var:log-returns`, `var:factor-returns`, `var:risk-free-rate-2`

**[applicability_check]** `rs:alpha:02`

Verify the following constraints before computing:
- Beta is computed as Cov(excess_r, excess_m)[sample] / Var(excess_m)[sample with ddof=1]. Note np.cov uses ddof=1 by default but np.var is called with ddof=1 explicitly, so both use N-1 denominator. This is the OLS slope of the characteristic line regression.
- Despite the docstring claiming 'Annualized Jensen's alpha', the implementation returns per-period alpha (mean excess return minus beta times mean excess market return) with no annualization factor applied.
- Jensen's alpha is meaningful only for diversified portfolios per Jensen (1968). For undiversified portfolios or hedge funds, the measure may be misleading because idiosyncratic risk is not captured.
- Assumes the CAPM single-factor model is the correct asset pricing model. If additional factors (size, value, momentum) are priced, Jensen's alpha will capture those exposures as apparent outperformance or underperformance.
- The risk-free rate must be expressed in the same periodicity as the return observations. A mismatch (e.g., annual rate with monthly returns) will produce incorrect excess returns.
Action: check_constraints

**[computation]** `rs:alpha:03`

Apply the formula: Annualized Jensen's alpha.
Action: compute
Refs: `var:current-state-vector`

**[validation]** `rs:alpha:04`

Validate the result against the following edge cases:
- If all factor_returns are identical (zero variance of excess market returns), division by zero occurs in beta calculation, producing NaN or Inf.
- If risk_free_rate equals the mean of factor_returns, the mean excess market return is zero, but beta is still well-defined; alpha equals the mean excess asset return.
- If returns and factor_returns are perfectly correlated, alpha is the intercept of a perfect linear fit.
- If arrays have length 1, np.cov returns a 2x2 matrix of NaN (insufficient data for sample covariance).
Action: validate

**[decision]** `rs:alpha:05`

Return the computed result: Annualized Jensen's alpha.
Action: return
Refs: `var:current-state-vector`

#### Textbook References (3)

> "_col=DDate; parse__attesTTree)# Calculate a simple moving averagedata data.rolliggwwidddww-00mmmm# Generate trading signalsdata np.where(data data, 1, -1)# Calculate daily returnsdata data.pct_change0 data.shift(1)# Calculate cumulative returnsdata (1 data).cumprod()Python's ability to efficiently h"
> — *Python Advanced_ Advanced Techniques for Finance Pro&_039_s_ A comprehensive ...*, p.180

> "market returns as a benchmark to compute CAPM alphas.DOI: 10.120//b233237-1619319416 Parametric Portfolio Policiesfectors__f_monthhi (bl(tidd_iinance,, "factors_ff _mmothly")) |> collect()Next, we retrieve some stock characteristics that have been shown to have an effect on the expected returns or expected variances (or even higher moments) of the re- turn distribution."
> — *Tidy Finance with R (Voigt et al.)*, p.211

> "All rights are solely and exclusively licensed by the Publisher, whether the whole or part of the material is concerned, specifically the rights of translation, reprinting, reuse of illustrations, recitation, broadcasting, reproduction on microfilms or in any other physical way, and transmission or information storage and retrieval, electronic adaptation, computer software, or by similar or dissimilar methodology now known or hereafter developed."
> — *Financial Math for Business and Economics*, p.3

---

### Step 5: Economic Value Added Eva

`eq:economic-value-added-eva`

> Computes Economic Value Added (EVA), a value-based management metric that measures the firm's residual economic profit after deducting a capital charge (WACC × Invested Capital) from Net Operating Profit After Taxes (NOPAT), indicating whether the firm is creating or destroying shareholder value. EVA > 0 indicates the firm earns more than its cost of capital (value creation); EVA < 0 indicates value destruction. EVA = 0 means the firm earns exactly its cost of capital.

**Formula:** EVA = NOPAT - WACC * Invested Capital

**Use case:** Applied in Corporate finance, valuation & capital budgeting.

**Context:** Computes Economic Value Added (EVA), a value-based management metric that measures the firm's residual economic profit after deducting a capital charge (WACC × Invested Capital) from Net Operating Profit After Taxes (NOPAT), indicating whether the firm is creating or destroying shareholder value.

#### Inputs

**`nopat`** = `6764043.0` — *var:nopat*

Definition: Net Operating Profit After Taxes, computed as EBIT × (1 - Tax Rate) or equivalently operating income adjusted for taxes but before financing costs. NOPAT represents the after-tax profit generated by the firm's operations available to all capital providers (both debt and equity holders), before any interest deductions.

How used: Net Operating Profit After Taxes, computed as EBIT × (1 - Tax Rate) or equivalently operating income adjusted for taxes but before financing costs. NOPAT represents the after-tax profit generated by the firm's operations available to all capital providers (both debt and equity holders), before any interest deductions.

Type: currency | Unit: None | Source: derived_from_convention
Valid range: [-10000000000, 1000000000000]
Edge range: [-1000000000000, 1000000000000000]

- IS NOT `not net income (which deducts interest expense)`: not net income (which deducts interest expense)
- IS NOT `not EBIT (which is pre-tax)`: not EBIT (which is pre-tax)
- IS NOT `not EBITDA (which adds back depreciation and amortization)`: not EBITDA (which adds back depreciation and amortization)
- IS NOT `not free cash flow (which adjusts for capex and working capital changes)`: not free cash flow (which adjusts for capex and working capital changes)
- IS NOT `Not net income (which is after interest expense and thus reflects capital structure)`: Not net income (which is after interest expense and thus reflects capital structure)
- IS NOT `Not EBIT (which is before taxes)`: Not EBIT (which is before taxes)
- IS NOT `Not EBITDA (which adds back depreciation and amortization)`: Not EBITDA (which adds back depreciation and amortization)
- IS NOT `Not free cash flow (which adjusts for capex and working capital changes)`: Not free cash flow (which adjusts for capex and working capital changes)
- IS NOT `Not Net Income (which is after interest expense and thus affected by capital structure)`: Not Net Income (which is after interest expense and thus affected by capital structure)
- IS NOT `Not Operating Cash Flow (which includes non-cash adjustments and working capital changes)`: Not Operating Cash Flow (which includes non-cash adjustments and working capital changes)
- IS NOT `Not Free Cash Flow (which deducts capital expenditures from operating cash flow)`: Not Free Cash Flow (which deducts capital expenditures from operating cash flow)
- IS NOT `Not operating cash flow (which adds back depreciation to NOPAT)`: Not operating cash flow (which adds back depreciation to NOPAT)
- IS NOT `Not free cash flow (which further deducts capital expenditures and working capital changes)`: Not free cash flow (which further deducts capital expenditures and working capital changes)
- RAG: "as in Table 1.Stewart (1990) defines the EVA as the difference between the net operating profit after taxes (NOPAT) and the cost of capital." — Exotic Derivatives and Risk, p.572

**`wacc`** = `0.20003800652118722` — *var:wacc*

Definition: The Weighted Average Cost of Capital, representing the blended required rate of return across all sources of capital (debt and equity), weighted by their respective proportions in the firm's capital structure. In the EVA formula, WACC is multiplied by invested_capital to compute the capital charge—the minimum return the firm must earn to satisfy all capital providers.

How used: The Weighted Average Cost of Capital, representing the blended required rate of return across all sources of capital (debt and equity), weighted by their respective proportions in the firm's capital structure. In the EVA formula, WACC is multiplied by invested_capital to compute the capital charge—the minimum return the firm must earn to satisfy all capital providers.

Type: rate | Unit: None | Source: derived_from_model
Valid range: [0.01, 0.3]
Edge range: [0.005, 0.5]

- IS NOT `not the cost of equity alone`: not the cost of equity alone
- IS NOT `not the cost of debt alone`: not the cost of debt alone
- IS NOT `not the risk-free rate`: not the risk-free rate
- IS NOT `not the return on invested capital (ROIC)`: not the return on invested capital (ROIC)
- IS NOT `Not the cost of equity alone (which is only the equity component)`: Not the cost of equity alone (which is only the equity component)
- IS NOT `Not the cost of debt alone (which is only the debt component)`: Not the cost of debt alone (which is only the debt component)
- IS NOT `Not the discount rate for a specific project (unless the project has the same risk as the firm)`: Not the discount rate for a specific project (unless the project has the same risk as the firm)
- IS NOT `Not the IRR of the firm's investments`: Not the IRR of the firm's investments
- IS NOT `Not the cost of equity alone (WACC blends debt and equity costs)`: Not the cost of equity alone (WACC blends debt and equity costs)
- IS NOT `Not the cost of debt alone`: Not the cost of debt alone
- IS NOT `Not the risk-free rate`: Not the risk-free rate
- IS NOT `Not a continuously compounded rate (implementation uses discrete (1+WACC)^t)`: Not a continuously compounded rate (implementation uses discrete (1+WACC)^t)
- IS NOT `not the cost of equity alone (which would be used to discount FCFE or dividends)`: not the cost of equity alone (which would be used to discount FCFE or dividends)
- IS NOT `not the cost of debt`: not the cost of debt
- IS NOT `not the unlevered cost of equity`: not the unlevered cost of equity
- IS NOT `not the cost of equity alone (it includes the after-tax cost of debt)`: not the cost of equity alone (it includes the after-tax cost of debt)
- IS NOT `not the terminal growth rate g`: not the terminal growth rate g
- IS NOT `not a risk-free rate`: not a risk-free rate
- IS NOT `Not the cost of equity alone (which would be used in an FCFE or DDM model)`: Not the cost of equity alone (which would be used in an FCFE or DDM model)
- IS NOT `Not a risk-free rate`: Not a risk-free rate
- IS NOT `Not a nominal interest rate on any specific instrument`: Not a nominal interest rate on any specific instrument
- IS NOT `not the cost of equity alone (which would be used for FCFE valuation)`: not the cost of equity alone (which would be used for FCFE valuation)
- IS NOT `not the cost of debt (which is only one component of WACC)`: not the cost of debt (which is only one component of WACC)
- IS NOT `not the perpetual growth rate g`: not the perpetual growth rate g
- CONFUSABLE WITH `var:enterprise-value`: WACC and Enterprise Value appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:fcff`: WACC and FCFF appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:unlevered-beta`: WACC and Unlevered Beta appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:residual-income`: WACC and residual income appear as outputs of equations that share inputs
- RAG: "The cost of debt, on the other hand, is driven by the interest rates set by creditors.Companies always seek to minimize their weighted average cost of capital (WACC), which provides an average rate that a company is expected to pay to finance its assets.Capital structure matters not only to keep the" — [Python for Finance Book 5 - Python for Finance Book 5] Quantitative Finance ..., p.149

**`invested_capital`** = `7187271.0` — *var:total-invested-capital*

Definition: Total invested capital employed by the firm, typically defined as total debt plus total equity (or equivalently, total assets minus non-interest-bearing current liabilities). This represents the total capital base on which investors (both debt and equity holders) expect a return. It is multiplied by WACC to compute the capital charge deducted from NOPAT.

How used: Total invested capital employed by the firm, typically defined as total debt plus total equity (or equivalently, total assets minus non-interest-bearing current liabilities). This represents the total capital base on which investors (both debt and equity holders) expect a return. It is multiplied by WACC to compute the capital charge deducted from NOPAT.

Type: currency | Unit: None | Source: derived_from_convention
Valid range: [0, 1000000000000]
Edge range: [0, 1000000000000000]

- IS NOT `not total assets (which includes non-interest-bearing liabilities)`: not total assets (which includes non-interest-bearing liabilities)
- IS NOT `not equity alone (which excludes debt capital)`: not equity alone (which excludes debt capital)
- IS NOT `not market capitalization (which is market value of equity only)`: not market capitalization (which is market value of equity only)
- IS NOT `not net working capital (which is only the current portion)`: not net working capital (which is only the current portion)
- IS NOT `Not total assets (which includes non-interest-bearing liabilities)`: Not total assets (which includes non-interest-bearing liabilities)
- IS NOT `Not equity alone (which excludes debt capital)`: Not equity alone (which excludes debt capital)
- IS NOT `Not market capitalization (which is market value of equity only)`: Not market capitalization (which is market value of equity only)
- IS NOT `Not working capital (which is current assets minus current liabilities)`: Not working capital (which is current assets minus current liabilities)
- IS NOT `Not the market value of the firm (which is what is being compared against)`: Not the market value of the firm (which is what is being compared against)
- IS NOT `Not just equity capital; includes debt capital as well`: Not just equity capital; includes debt capital as well
- IS NOT `Not net working capital alone`: Not net working capital alone
- IS NOT `Not the market value of equity alone`: Not the market value of equity alone
- IS NOT `Not the book value of equity alone (it includes debt capital)`: Not the book value of equity alone (it includes debt capital)
- IS NOT `Not the enterprise value (which is a market-based measure)`: Not the enterprise value (which is a market-based measure)
- IS NOT `not the committed capital (which may not be fully drawn)`: not the committed capital (which may not be fully drawn)
- IS NOT `not the total uses of funds (which includes debt)`: not the total uses of funds (which includes debt)
- IS NOT `not the total value received`: not the total value received
- IS NOT `not the net asset value`: not the net asset value
- IS NOT `Not the committed capital (which may not be fully drawn)`: Not the committed capital (which may not be fully drawn)
- IS NOT `Not the total uses of funds (which includes debt)`: Not the total uses of funds (which includes debt)
- IS NOT `Not the total value (numerator)`: Not the total value (numerator)
- IS NOT `Not the net asset value`: Not the net asset value

#### Output

**Result:** `5326315.636832461`
  EVA = NOPAT - WACC * Invested Capital

#### Implicit Constraints (3)

5. **[NEVER_STATED | soft]** EVA > 0 indicates the firm earns more than its cost of capital (value creation); EVA < 0 indicates value destruction. EVA = 0 means the firm earns exactly its cost of capital.
5. **[NEVER_STATED | soft]** NOPAT and invested_capital should be computed using consistent accounting adjustments (e.g., capitalizing operating leases, adjusting for goodwill amortization) as prescribed by Stern Stewart's EVA methodology.
5. **[NEVER_STATED | hard]** WACC and NOPAT must be on the same time basis (e.g., both annual). If NOPAT is for a quarter, WACC should be the quarterly rate or invested_capital should be adjusted accordingly.

#### Edge Cases (4)

- **If WACC = 0, EVA equals NOPAT (no capital charge).**
  Visibility: implicit | D_C: 0.4
- **If invested_capital = 0, EVA equals NOPAT (no capital employed).**
  Visibility: implicit | D_C: 0.4
- **If NOPAT exactly equals WACC × invested_capital, EVA = 0 (firm earns exactly its cost of capital).**
  Visibility: implicit | D_C: 0.4
- **Negative NOPAT always produces negative EVA (assuming positive WACC and invested_capital).**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- NOPAT and invested_capital should be computed using consistent accounting adjustments (e.g., capitalizing operating leases, adjusting for goodwill amortization) as prescribed by Stern Stewart's EVA methodology.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: NOPAT and invested_capital should be computed using consistent accounting adjustments (e.g., capitalizing operating leases, adjusting for goodwill amortization) as prescribed by Stern Stewart's EVA me?*
- WACC and NOPAT must be on the same time basis (e.g., both annual). If NOPAT is for a quarter, WACC should be the quarterly rate or invested_capital should be adjusted accordingly.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: WACC and NOPAT must be on the same time basis (e.g., both annual). If NOPAT is for a quarter, WACC should be the quarterly rate or invested_capital should be adjusted accordingly.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:economic_value_added_eva:01`

Identify required inputs: nopat, wacc, invested_capital.
Action: gather_inputs
Refs: `var:nopat`, `var:wacc`, `var:total-invested-capital`

**[applicability_check]** `rs:economic_value_added_eva:02`

Verify the following constraints before computing:
- EVA > 0 indicates the firm earns more than its cost of capital (value creation); EVA < 0 indicates value destruction. EVA = 0 means the firm earns exactly its cost of capital.
- NOPAT and invested_capital should be computed using consistent accounting adjustments (e.g., capitalizing operating leases, adjusting for goodwill amortization) as prescribed by Stern Stewart's EVA methodology.
- WACC and NOPAT must be on the same time basis (e.g., both annual). If NOPAT is for a quarter, WACC should be the quarterly rate or invested_capital should be adjusted accordingly.
Action: check_constraints

**[computation]** `rs:economic_value_added_eva:03`

Apply the formula: EVA = NOPAT - WACC * Invested Capital.
Action: compute
Refs: `var:economic-value-added-eva`

**[validation]** `rs:economic_value_added_eva:04`

Validate the result against the following edge cases:
- If WACC = 0, EVA equals NOPAT (no capital charge).
- If invested_capital = 0, EVA equals NOPAT (no capital employed).
- If NOPAT exactly equals WACC × invested_capital, EVA = 0 (firm earns exactly its cost of capital).
- Negative NOPAT always produces negative EVA (assuming positive WACC and invested_capital).
Action: validate

**[decision]** `rs:economic_value_added_eva:05`

Return the computed result: EVA = NOPAT - WACC * Invested Capital.
Action: return
Refs: `var:economic-value-added-eva`

#### Test Vectors (3)

- `nopat=2400155.0, wacc=0.2394, invested_capital=4027164.0` → **1436051.9384** base case with typical values
- `nopat=1975395.0, wacc=0.2015, invested_capital=5430648.0` → **881119.428** variation with different seed
- `nopat=4960155.0, wacc=0.0867, invested_capital=3898398.0` → **4622163.8934** variation 2

#### Textbook References (3)

> "of Merton's model of capital market equilibrium as described above."
> — *Exotic Derivatives and Risk*, p.573

> "Maximizing EVA can be set as a target while maximizing an accounting profit or accounting rate of return can lead to an undesired outcome.The weighted average cost of capital, WACC, is computed using Merton's (1987) model of capital market equilibrium with incomplete infor- mation for the cost of equity component. The WACC is computed as in Table 1.Stewart (1990) defines the EVA as the difference between"
> — *Exotic Derivatives and Risk*, p.572

> "Economic Value Added, EVA, and Information CostsIn standard financial theory, every company's ultimate aim is to maximize shareholders' wealth. Currently, EVA is the most popular value based measure.A manager accepts a project with positive NPV; i.e., for which the inter- nal rate of return (IRR) is higher than the cost of capital. With practical performance measuring, the rate of return to capital is used because the IRR cannot be measured."
> — *Exotic Derivatives and Risk*, p.570

---

### Step 6: Terminal Value Gordon Growth

`eq:terminal-value-gordon-growth`

> Computes the terminal (horizon) value of a firm at the end of the explicit DCF forecast period using the Gordon growth perpetuity model, which capitalizes the first post-forecast-period free cash flow at the spread between WACC and the perpetual growth rate, as described in the Encyclopedia of Financial Models (TV = FCF_{n+1} / (WACC - g)). WACC must be strictly greater than growth_rate (WACC > g) for the Gordon growth formula to produce a finite, positive terminal value. This is the convergence condition for the growing perpetuity.

**Formula:** Computed terminal value TV = FCF_(n+1) / (WACC - g)

**Use case:** Applied in Corporate finance, valuation & capital budgeting. Feeds into: fcff_dcf_intrinsic_value, fcfe_dcf_intrinsic_value. The perpetual growth rate g should not exceed the long-term nominal GDP growth rate of the economy in which the firm operates. Per the Encyclopedia of Financial Models: 'Firms cannot grow faster than the overall economy forever. Growth must slow down at some point in the future to a more sustainable average rate.'

**Context:** Computes the terminal (horizon) value of a firm at the end of the explicit DCF forecast period using the Gordon growth perpetuity model, which capitalizes the first post-forecast-period free cash flow at the spread between WACC and the perpetual growth rate, as described in the Encyclopedia of Financial Models (TV = FCF_{n+1} / (WACC - g)).

#### Inputs

**`fcf_next`** = `4839578.0` — *var:fcf-n-1-2*

Definition: The expected free cash flow in the first year beyond the explicit projection period (year N+1). This is the normalized, sustainable cash flow that is assumed to grow at the constant rate g in perpetuity. Per the Encyclopedia of Financial Models, 'after Year N growth will be constant, so we can use the constant growth formula' with this as the numerator.

How used: The expected free cash flow in the first year beyond the explicit forecast period (FCF_{n+1}), representing the normalized, sustainable cash flow that is assumed to grow at a constant rate g in perpetuity. Per the Encyclopedia of Financial Models, this is typically computed as FCF_n × (1 + g), where FCF_n is the free cash flow in the last explicit forecast year. This is the numerator in the Gordon growth terminal value formula.

Type: currency | Unit: None | Source: derived_from_model
Valid range: [-1000000000000, 1000000000000]
Edge range: [-1000000000000000, 1000000000000000]

- IS NOT `not the last year's FCF within the explicit forecast period (it is one year beyond)`: not the last year's FCF within the explicit forecast period (it is one year beyond)
- IS NOT `not EBITDA or net income (it is free cash flow)`: not EBITDA or net income (it is free cash flow)
- IS NOT `not the terminal value itself (it is the numerator in the Gordon formula)`: not the terminal value itself (it is the numerator in the Gordon formula)
- IS NOT `not the last year's FCF in the projection period (it is one year beyond)`: not the last year's FCF in the projection period (it is one year beyond)
- IS NOT `not the current year's FCF`: not the current year's FCF
- IS NOT `not EBITDA or net income`: not EBITDA or net income
- IS NOT `Not the free cash flow in the last explicit forecast year (FCF_n) — it is FCF_n × (1+g)`: Not the free cash flow in the last explicit forecast year (FCF_n) — it is FCF_n × (1+g)
- IS NOT `Not EBITDA or revenue — it is after all reinvestment and tax adjustments`: Not EBITDA or revenue — it is after all reinvestment and tax adjustments
- IS NOT `Not a present value — it is a future nominal cash flow`: Not a present value — it is a future nominal cash flow
- IS NOT `Not a dividend unless the model is specifically a dividend discount model`: Not a dividend unless the model is specifically a dividend discount model
- IS NOT `not the free cash flow in the last explicit forecast year (FCF_n) — it is one period ahead`: not the free cash flow in the last explicit forecast year (FCF_n) — it is one period ahead
- IS NOT `not the terminal metric used in the exit multiple method (e.g., EBITDA_n)`: not the terminal metric used in the exit multiple method (e.g., EBITDA_n)
- IS NOT `not a dividend (though the formula structure is identical to the Gordon dividend growth model)`: not a dividend (though the formula structure is identical to the Gordon dividend growth model)
- IS NOT `not operating cash flow before capital expenditure deductions`: not operating cash flow before capital expenditure deductions
- RAG: "the member of a board of directors who is responsible for a company's financial operations." — Dictionary of Banking and Finance (Bloomsbury, 2015), p.286

**`weighted_average_cost_of_capital_wacc`** = `0.20003800652118722` — *var:wacc*

Definition: The Weighted Average Cost of Capital, representing the blended required rate of return across all sources of capital (debt and equity), weighted by their respective proportions in the firm's capital structure. In the EVA formula, WACC is multiplied by invested_capital to compute the capital charge—the minimum return the firm must earn to satisfy all capital providers.

How used: The weighted average cost of capital (WACC), which is the blended required rate of return reflecting the proportional costs of equity and after-tax debt financing. It serves as the discount rate for free cash flows to the firm (FCFF). In the terminal value formula, WACC must exceed the perpetual growth rate g to produce a finite positive terminal value. The Encyclopedia of Financial Models example uses a WACC of 10.84%.

Type: rate | Unit: None | Source: derived_from_model
Valid range: [0.01, 0.3]
Edge range: [0.005, 0.5]

- IS NOT `not the cost of equity alone`: not the cost of equity alone
- IS NOT `not the cost of debt alone`: not the cost of debt alone
- IS NOT `not the risk-free rate`: not the risk-free rate
- IS NOT `not the return on invested capital (ROIC)`: not the return on invested capital (ROIC)
- IS NOT `Not the cost of equity alone (which is only the equity component)`: Not the cost of equity alone (which is only the equity component)
- IS NOT `Not the cost of debt alone (which is only the debt component)`: Not the cost of debt alone (which is only the debt component)
- IS NOT `Not the discount rate for a specific project (unless the project has the same risk as the firm)`: Not the discount rate for a specific project (unless the project has the same risk as the firm)
- IS NOT `Not the IRR of the firm's investments`: Not the IRR of the firm's investments
- IS NOT `Not the cost of equity alone (WACC blends debt and equity costs)`: Not the cost of equity alone (WACC blends debt and equity costs)
- IS NOT `Not the cost of debt alone`: Not the cost of debt alone
- IS NOT `Not the risk-free rate`: Not the risk-free rate
- IS NOT `Not a continuously compounded rate (implementation uses discrete (1+WACC)^t)`: Not a continuously compounded rate (implementation uses discrete (1+WACC)^t)
- IS NOT `not the cost of equity alone (which would be used to discount FCFE or dividends)`: not the cost of equity alone (which would be used to discount FCFE or dividends)
- IS NOT `not the cost of debt`: not the cost of debt
- IS NOT `not the unlevered cost of equity`: not the unlevered cost of equity
- IS NOT `not the cost of equity alone (it includes the after-tax cost of debt)`: not the cost of equity alone (it includes the after-tax cost of debt)
- IS NOT `not the terminal growth rate g`: not the terminal growth rate g
- IS NOT `not a risk-free rate`: not a risk-free rate
- IS NOT `Not the cost of equity alone (which would be used in an FCFE or DDM model)`: Not the cost of equity alone (which would be used in an FCFE or DDM model)
- IS NOT `Not a risk-free rate`: Not a risk-free rate
- IS NOT `Not a nominal interest rate on any specific instrument`: Not a nominal interest rate on any specific instrument
- IS NOT `not the cost of equity alone (which would be used for FCFE valuation)`: not the cost of equity alone (which would be used for FCFE valuation)
- IS NOT `not the cost of debt (which is only one component of WACC)`: not the cost of debt (which is only one component of WACC)
- IS NOT `not the perpetual growth rate g`: not the perpetual growth rate g
- CONFUSABLE WITH `var:enterprise-value`: WACC and Enterprise Value appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:fcff`: WACC and FCFF appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:unlevered-beta`: WACC and Unlevered Beta appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:residual-income`: WACC and residual income appear as outputs of equations that share inputs
- RAG: "hull of the financial framework." — [Python for Finance Book 5 - Python for Finance Book 5] Quantitative Finance ..., p.149

**`growth_rate`** = `0.1403` — *var:perpetual-growth-rate*

Definition: The expected constant perpetual growth rate of dividends (g) used in the Gordon Growth Model. Per the CFA curriculum and Encyclopedia of Financial Models, this rate must be less than the required return (r) for the model to produce a finite positive value. It represents the sustainable long-run growth rate of dividends into perpetuity.

How used: The long-term perpetual growth rate (g) at which free cash flows are assumed to grow forever beyond the explicit forecast period. Per the Encyclopedia of Financial Models, this rate should not exceed the long-term nominal GDP growth rate (typically 2%–5%), because no single firm can grow faster than the overall economy indefinitely. This is the constant growth rate in the Gordon growth model applied to firm valuation.

Type: rate | Unit: None | Source: assumed
Valid range: [-0.05, 0.15]
Edge range: [-0.1, 0.2]

- IS NOT `Not the earnings growth rate (unless payout ratio is constant)`: Not the earnings growth rate (unless payout ratio is constant)
- IS NOT `Not a short-term or multi-stage growth rate`: Not a short-term or multi-stage growth rate
- IS NOT `Not the GDP growth rate (though it may be bounded by it in the long run)`: Not the GDP growth rate (though it may be bounded by it in the long run)
- IS NOT `Not the discount rate or required return`: Not the discount rate or required return
- IS NOT `not the short-term or supernormal growth rate in a multi-stage DDM`: not the short-term or supernormal growth rate in a multi-stage DDM
- IS NOT `not the earnings growth rate (unless payout ratio is constant)`: not the earnings growth rate (unless payout ratio is constant)
- IS NOT `not the GDP growth rate (though it may be informed by it)`: not the GDP growth rate (though it may be informed by it)
- IS NOT `not the required rate of return r`: not the required rate of return r
- IS NOT `Not the short-term revenue or earnings growth rate during the explicit forecast period`: Not the short-term revenue or earnings growth rate during the explicit forecast period
- IS NOT `Not the sustainable growth rate (ROE × retention ratio) unless specifically calibrated to match`: Not the sustainable growth rate (ROE × retention ratio) unless specifically calibrated to match
- IS NOT `Not the discount rate or cost of capital`: Not the discount rate or cost of capital
- IS NOT `Not a real growth rate — it is nominal if WACC is nominal`: Not a real growth rate — it is nominal if WACC is nominal
- IS NOT `not the short-term or nonconstant growth rate during the explicit forecast period`: not the short-term or nonconstant growth rate during the explicit forecast period
- IS NOT `not the required rate of return or discount rate (WACC)`: not the required rate of return or discount rate (WACC)
- IS NOT `not the dividend growth rate in the equity DDM (though mathematically analogous)`: not the dividend growth rate in the equity DDM (though mathematically analogous)
- IS NOT `not the historical revenue growth rate of the firm`: not the historical revenue growth rate of the firm
- RAG: "[Barrons]growth /grav0/ noun 1." — Dictionary of Banking and Finance (Bloomsbury, 2015), p.335

#### Output

**Result:** `81013382.96723296`
  Computed terminal value TV = FCF_(n+1) / (WACC - g)

#### Implicit Constraints (4)

6. **[NEVER_STATED | hard]** WACC must be strictly greater than growth_rate (WACC > g) for the Gordon growth formula to produce a finite, positive terminal value. This is the convergence condition for the growing perpetuity.
6. **[NEVER_STATED | soft]** The perpetual growth rate g should not exceed the long-term nominal GDP growth rate of the economy in which the firm operates. Per the Encyclopedia of Financial Models: 'Firms cannot grow faster than the overall economy forever. Growth must slow down at some point in the future to a more sustainable average rate.'
6. **[NEVER_STATED | soft]** fcf_next should represent a normalized, sustainable free cash flow level. If the firm is still in a high-growth or transitional phase, the Gordon growth model should not be applied until the firm has reached steady state.
6. **[NEVER_STATED | soft]** fcf_next is typically computed as FCF_n × (1 + g), where FCF_n is the last explicit forecast year's free cash flow. The textbook example computes terminal value as $49 × (1 + 0.05) / (0.1084 - 0.05) = $880.99 million.

#### Edge Cases (5)

- **If WACC equals growth_rate, the denominator is zero, producing division by zero (infinite terminal value).**
  Visibility: implicit | D_C: 0.4
- **If WACC is less than growth_rate, the terminal value is negative, which is economically meaningless for a going concern.**
  Visibility: implicit | D_C: 0.4
- **If fcf_next is zero, terminal value is zero regardless of WACC and growth_rate.**
  Visibility: implicit | D_C: 0.4
- **If fcf_next is negative (firm still investing heavily), the terminal value will be negative, suggesting the firm has not yet reached steady state.**
  Visibility: implicit | D_C: 0.4
- **As growth_rate approaches WACC from below, terminal value grows without bound, indicating extreme sensitivity to the growth rate assumption.**
  Visibility: implicit | D_C: 0.4

#### Overlays (1)

- fcf_next is typically computed as FCF_n × (1 + g), where FCF_n is the last explicit forecast year's free cash flow. The textbook example computes terminal value as $49 × (1 + 0.05) / (0.1084 - 0.05) = $880.99 million.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: fcf_next is typically computed as FCF_n × (1 + g), where FCF_n is the last explicit forecast year's free cash flow. The textbook example computes terminal value as $49 × (1 + 0.05) / (0.1084 - 0.05) =?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:terminal_value_gordon_growth:01`

Identify required inputs: fcf_next, weighted_average_cost_of_capital_wacc, growth_rate.
Action: gather_inputs
Refs: `var:fcf-n-1-2`, `var:wacc`, `var:perpetual-growth-rate`

**[applicability_check]** `rs:terminal_value_gordon_growth:02`

Verify the following constraints before computing:
- WACC must be strictly greater than growth_rate (WACC > g) for the Gordon growth formula to produce a finite, positive terminal value. This is the convergence condition for the growing perpetuity.
- The perpetual growth rate g should not exceed the long-term nominal GDP growth rate of the economy in which the firm operates. Per the Encyclopedia of Financial Models: 'Firms cannot grow faster than the overall economy forever. Growth must slow down at some point in the future to a more sustainable average rate.'
- fcf_next should represent a normalized, sustainable free cash flow level. If the firm is still in a high-growth or transitional phase, the Gordon growth model should not be applied until the firm has reached steady state.
- fcf_next is typically computed as FCF_n × (1 + g), where FCF_n is the last explicit forecast year's free cash flow. The textbook example computes terminal value as $49 × (1 + 0.05) / (0.1084 - 0.05) = $880.99 million.
Action: check_constraints

**[computation]** `rs:terminal_value_gordon_growth:03`

Apply the formula: Computed terminal value TV = FCF_(n+1) / (WACC - g).
Action: compute
Refs: `var:terminal-value-gordon-growth`

**[validation]** `rs:terminal_value_gordon_growth:04`

Validate the result against the following edge cases:
- If WACC equals growth_rate, the denominator is zero, producing division by zero (infinite terminal value).
- If WACC is less than growth_rate, the terminal value is negative, which is economically meaningless for a going concern.
- If fcf_next is zero, terminal value is zero regardless of WACC and growth_rate.
- If fcf_next is negative (firm still investing heavily), the terminal value will be negative, suggesting the firm has not yet reached steady state.
- As growth_rate approaches WACC from below, terminal value grows without bound, indicating extreme sensitivity to the growth rate assumption.
Action: validate

**[decision]** `rs:terminal_value_gordon_growth:05`

Return the computed result: Computed terminal value TV = FCF_(n+1) / (WACC - g).
Action: return
Refs: `var:terminal-value-gordon-growth`

#### Test Vectors (3)

- `fcf_next=21494.0, weighted_average_cost_of_capital_wacc=0.1011, growth_rate=0.0994` → **12643529.41176476** base case with typical values
- `fcf_next=9948368.0, weighted_average_cost_of_capital_wacc=0.2669, growth_rate=0.0095` → **38649448.32944833** variation with different seed
- `fcf_next=1270754.0, weighted_average_cost_of_capital_wacc=0.1936, growth_rate=0.086` → **11809981.41263941** variation 2

#### Textbook References (2)

> "Penny sell the property, assuming an interest rate of 2 % p.a., if she assumes that alternatively the property would belong to her or her family eternally?$30, 000 1.02= $1,530,000 Ro 0.02The "perpetual" value of the property is $1,530,000 assuming that the interest rate is % p.a. Since the capital is fully preserved, the result- ing return is generated "eternally".(a) Annuity in arrearsq"Present Value of AnnuityRo q.q"with i> 0Ro q""
> — *Financial Math for Business and Economics*, p.105

> "1.0110 125f(10) -, 676.640.010.010.010.001982510.1 In1.012550 += 302.7960.010.010.01nx+1 = 10 0.00198302.796n5 9.99999 ~ 10By continuing the approximation the following is obtainedn1 = 10.1574n2 = 10.0011984 Annuity Calculationr qRo = iq"r. Determine approximate value (test)+ + 50."
> — *Financial Math for Business and Economics*, p.101

---

### Step 7: Appraisal Ratio

`eq:appraisal-ratio`

> Computes the appraisal ratio (Treynor-Black ratio) as alpha divided by residual (idiosyncratic) risk, measuring the risk-adjusted value added by active management per unit of diversifiable risk, used in the Treynor-Black model to evaluate the attractiveness of active positions. The appraisal ratio is undefined when residual_risk = 0, which would imply the portfolio's returns are perfectly explained by the benchmark/factors (R² = 1).

**Formula:** Appraisal ratio = alpha / residual_risk

**Use case:** Applied in Asset management & portfolio optimization.

**Context:** Computes the appraisal ratio (Treynor-Black ratio) as alpha divided by residual (idiosyncratic) risk, measuring the risk-adjusted value added by active management per unit of diversifiable risk, used in the Treynor-Black model to evaluate the attractiveness of active positions.

#### Inputs

**`alpha_val`** = `0.025` — *var:jensen-s-alpha*

Definition: Jensen's alpha or the regression intercept from regressing portfolio excess returns on benchmark/factor excess returns. It represents the average return attributable to the manager's skill after adjusting for systematic risk exposure. Expressed in the same units (e.g., annualized percentage) as the residual_risk denominator.

How used: Jensen's alpha or the regression intercept from regressing portfolio excess returns on benchmark/factor excess returns. It represents the average return attributable to the manager's skill after adjusting for systematic risk exposure. Expressed in the same units (e.g., annualized percentage) as the residual_risk denominator.

Type: rate | Unit: None | Source: derived_from_model
Valid range: [-0.5, 0.5]
Edge range: [-0.2, 0.2]

- IS NOT `not the total portfolio return`: not the total portfolio return
- IS NOT `not the excess return over the risk-free rate (which is the Sharpe ratio numerator)`: not the excess return over the risk-free rate (which is the Sharpe ratio numerator)
- IS NOT `not the active return relative to a benchmark (which is used in the information ratio)`: not the active return relative to a benchmark (which is used in the information ratio)
- IS NOT `not the CAPM beta`: not the CAPM beta
- IS NOT `not the active return (which includes both alpha and beta-driven components)`: not the active return (which includes both alpha and beta-driven components)
- IS NOT `not the expected return from CAPM (which is the equilibrium return)`: not the expected return from CAPM (which is the equilibrium return)
- IS NOT `not the information ratio numerator (which is mean active return, not regression alpha)`: not the information ratio numerator (which is mean active return, not regression alpha)
- RAG: "have been taught that the best practice for valuing assets..." — Dictionary of Banking and Finance (Bloomsbury, 2015), p.78

**`residual_risk`** = `0.4458` — *var:residual-risk*

Definition: The standard deviation of the regression residuals (idiosyncratic or unsystematic risk) from the factor/benchmark regression used to estimate alpha. It measures the volatility of returns not explained by systematic factors. Must be strictly positive to avoid division by zero.

How used: The standard deviation of the regression residuals (idiosyncratic or unsystematic risk) from the factor/benchmark regression used to estimate alpha. It measures the volatility of returns not explained by systematic factors. Must be strictly positive to avoid division by zero.

Type: volatility | Unit: None | Source: derived_from_model
Valid range: [0.001, 1]
Edge range: [0.0001, 0.5]

- IS NOT `not total portfolio volatility (which includes systematic risk)`: not total portfolio volatility (which includes systematic risk)
- IS NOT `not tracking error (which is the volatility of active returns vs. benchmark, not regression residuals)`: not tracking error (which is the volatility of active returns vs. benchmark, not regression residuals)
- IS NOT `not systematic risk (beta × market volatility)`: not systematic risk (beta × market volatility)
- IS NOT `not the standard error of the alpha estimate`: not the standard error of the alpha estimate
- IS NOT `not tracking error (which is std of total active return, not just the residual)`: not tracking error (which is std of total active return, not just the residual)
- IS NOT `not total portfolio volatility`: not total portfolio volatility
- RAG: "Risk, thus, is the bedrock of any financial undertaking, akin to a high-wire performer maintaining balance, eyes fixed on the daredevil act's completion the reward.This chapter takes you behind the sc" — [Python for Finance Book 5 - Python for Finance Book 5] Quantitative Finance ..., p.84

#### Output

**Result:** `0.056078959174517724`
  Appraisal ratio = alpha / residual_risk

#### Implicit Constraints (3)

7. **[NEVER_STATED | hard]** The appraisal ratio is undefined when residual_risk = 0, which would imply the portfolio's returns are perfectly explained by the benchmark/factors (R² = 1).
7. **[NEVER_STATED | soft]** In the Treynor-Black model, the appraisal ratio squared determines the improvement in the Sharpe ratio of the optimal portfolio: SR²_optimal = SR²_benchmark + AR². Higher appraisal ratios indicate more attractive active positions.
7. **[NEVER_STATED | hard]** Alpha and residual risk must be measured over the same time horizon and frequency (e.g., both annualized) for the ratio to be meaningful.

#### Edge Cases (4)

- **If residual_risk approaches zero, the appraisal ratio approaches ±infinity.**
  Visibility: implicit | D_C: 0.4
- **If alpha_val is zero, the appraisal ratio is zero regardless of residual risk, indicating no skill-based value added.**
  Visibility: implicit | D_C: 0.4
- **Negative alpha_val produces a negative appraisal ratio, indicating the manager destroys value on a risk-adjusted basis.**
  Visibility: implicit | D_C: 0.4
- **If both alpha_val and residual_risk are very small, numerical precision issues may arise.**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- In the Treynor-Black model, the appraisal ratio squared determines the improvement in the Sharpe ratio of the optimal portfolio: SR²_optimal = SR²_benchmark + AR². Higher appraisal ratios indicate more attractive active positions.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: In the Treynor-Black model, the appraisal ratio squared determines the improvement in the Sharpe ratio of the optimal portfolio: SR²_optimal = SR²_benchmark + AR². Higher appraisal ratios indicate mor?*
- Alpha and residual risk must be measured over the same time horizon and frequency (e.g., both annualized) for the ratio to be meaningful.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: Alpha and residual risk must be measured over the same time horizon and frequency (e.g., both annualized) for the ratio to be meaningful.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:appraisal_ratio:01`

Identify required inputs: alpha_val, residual_risk.
Action: gather_inputs
Refs: `var:jensen-s-alpha`, `var:residual-risk`

**[applicability_check]** `rs:appraisal_ratio:02`

Verify the following constraints before computing:
- The appraisal ratio is undefined when residual_risk = 0, which would imply the portfolio's returns are perfectly explained by the benchmark/factors (R² = 1).
- In the Treynor-Black model, the appraisal ratio squared determines the improvement in the Sharpe ratio of the optimal portfolio: SR²_optimal = SR²_benchmark + AR². Higher appraisal ratios indicate more attractive active positions.
- Alpha and residual risk must be measured over the same time horizon and frequency (e.g., both annualized) for the ratio to be meaningful.
Action: check_constraints

**[computation]** `rs:appraisal_ratio:03`

Apply the formula: Appraisal ratio = alpha / residual_risk.
Action: compute
Refs: `var:appraisal-ratio`

**[validation]** `rs:appraisal_ratio:04`

Validate the result against the following edge cases:
- If residual_risk approaches zero, the appraisal ratio approaches ±infinity.
- If alpha_val is zero, the appraisal ratio is zero regardless of residual risk, indicating no skill-based value added.
- Negative alpha_val produces a negative appraisal ratio, indicating the manager destroys value on a risk-adjusted basis.
- If both alpha_val and residual_risk are very small, numerical precision issues may arise.
Action: validate

**[decision]** `rs:appraisal_ratio:05`

Return the computed result: Appraisal ratio = alpha / residual_risk.
Action: return
Refs: `var:appraisal-ratio`

#### Test Vectors (3)

- `alpha_val=0.2609, residual_risk=0.1512` → **1.7255291** base case with typical values
- `alpha_val=0.4896, residual_risk=0.6134` → **0.79817411** variation with different seed
- `alpha_val=0.3227, residual_risk=0.9868` → **0.32701662** variation 2

#### Textbook References (3)

> "who is being appraised by his or her manager in an appraisal interviewappreciate /a'pri:fiett/ verb 1."
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.39

> "ratio, which help assess risk-adjusted performance.Risk Metrics:Examining the ratio of profitable trades to losing trades provides an overview of strategy effectiveness.Win-Loss Ratios:Maximum Drawdown:Measures the largest loss from a peak to atrough.Calmar Ratio: Evaluates the risk-adjusted return "
> — *Python Advanced_ Advanced Techniques for Finance Pro&_039_s_ A comprehensive ...*, p.135

> "ttttt,,,tlength_year-12):"*"Calculate portfolio evaluation measures."
> — *Tidy Finance with Python (Scheuch et al.)*, p.202

---

### Step 8: Adjusted Present Value Apv

`eq:adjusted-present-value-apv`

> Computes the Adjusted Present Value (APV) of a project or firm by summing the net present value assuming all-equity financing with the present value of financing side effects (primarily the interest tax shield from debt), following the Modigliani-Miller framework where total value equals unlevered value plus value of tax shields. APV = NPV_unlevered + PV_financing_effects. This is a direct application of the value additivity principle from Modigliani-Miller.

**Formula:** APV = NPV_unlevered + PV(financing side effects)

**Use case:** Applied in Corporate finance & capital budgeting. The APV approach is most appropriate when the firm's capital structure is expected to change over time, making WACC-based valuation problematic because WACC assumes a constant debt-to-equity ratio.

**Context:** Computes the Adjusted Present Value (APV) of a project or firm by summing the net present value assuming all-equity financing with the present value of financing side effects (primarily the interest tax shield from debt), following the Modigliani-Miller framework where total value equals unlevered value plus value of tax shields.

#### Inputs

**`npv_unlevered`** = `4662294.0` — *var:npv-unlevered*

Definition: The net present value of the project or firm computed as if it were entirely equity-financed, i.e., the project's free cash flows discounted at the unlevered cost of equity (cost of capital for an all-equity firm). This isolates the operating value of the project from any financing effects.

How used: The net present value of the project or firm computed as if it were entirely equity-financed, i.e., the project's free cash flows discounted at the unlevered cost of equity (cost of capital for an all-equity firm). This isolates the operating value of the project from any financing effects.

Type: currency | Unit: None | Source: derived_from_model
Valid range: [-1000000000000, 1000000000000]
Edge range: [-1000000000000000, 1000000000000000]

- IS NOT `not the levered NPV (which already includes financing effects)`: not the levered NPV (which already includes financing effects)
- IS NOT `not the NPV computed using WACC (WACC blends debt and equity costs)`: not the NPV computed using WACC (WACC blends debt and equity costs)
- IS NOT `not the enterprise value (which is the total value, not the net present value of incremental cash flows)`: not the enterprise value (which is the total value, not the net present value of incremental cash flows)
- IS NOT `not the levered NPV (which includes financing effects in the discount rate via WACC)`: not the levered NPV (which includes financing effects in the discount rate via WACC)
- IS NOT `not the APV itself (which adds financing side effects)`: not the APV itself (which adds financing side effects)
- IS NOT `not the enterprise value`: not the enterprise value
- RAG: "information for the computation of the cost of capital, the expected net present value (ENPV) in the decision tree method." — Exotic Derivatives and Risk, p.570

**`pv_financing_effects`** = `5244848.0` — *var:pv-of-financing-side-effects*

Definition: The present value of all financing side effects, most commonly the tax shield from debt (PV of interest×tax_rate), but may also include subsidized financing benefits, flotation costs, or financial distress costs. Per Modigliani-Miller with taxes, the value of the tax shield for perpetual debt is T_c × D.

How used: The present value of all financing side effects, most commonly the tax shield from debt (PV of interest×tax_rate), but may also include subsidized financing benefits, flotation costs, or financial distress costs. Per Modigliani-Miller with taxes, the value of the tax shield for perpetual debt is T_c × D.

Type: currency | Unit: None | Source: derived_from_model
Valid range: [-1000000000000, 1000000000000]
Edge range: [-1000000000000000, 1000000000000000]

- IS NOT `not the interest expense itself (it is the present value of the tax benefit from interest)`: not the interest expense itself (it is the present value of the tax benefit from interest)
- IS NOT `not the total debt amount`: not the total debt amount
- IS NOT `not the unlevered NPV`: not the unlevered NPV
- IS NOT `not the WACC adjustment`: not the WACC adjustment
- IS NOT `not the interest expense itself`: not the interest expense itself
- IS NOT `not the tax rate`: not the tax rate
- IS NOT `not the amount of debt (it is the PV of the benefit from debt)`: not the amount of debt (it is the PV of the benefit from debt)
- RAG: "ôpe Si f_dsage -o f_ds dUc(t).Substituting the right-hand side for e -o pression of II, we arrive atTTAT r.dsBB(T ΛT) BB(0) in the ex-z VVA: Definition, Evaluation, and Risk Management387Proposition 1" — Interest Rate Modeling: Theory and Practice, p.410

#### Output

**Result:** `9907142.0`
  APV = NPV_unlevered + PV(financing side effects)

#### Implicit Constraints (3)

8. **[NEVER_STATED | hard]** APV = NPV_unlevered + PV_financing_effects. This is a direct application of the value additivity principle from Modigliani-Miller.
8. **[NEVER_STATED | soft]** The APV approach is most appropriate when the firm's capital structure is expected to change over time, making WACC-based valuation problematic because WACC assumes a constant debt-to-equity ratio.
8. **[NEVER_STATED | hard]** The unlevered NPV must be discounted at the unlevered cost of equity (r_U), not the WACC, to avoid double-counting the tax shield benefit.

#### Edge Cases (3)

- **If pv_financing_effects = 0, APV equals the unlevered NPV (all-equity firm).**
  Visibility: implicit | D_C: 0.4
- **If npv_unlevered is negative but pv_financing_effects is sufficiently positive, APV can be positive, meaning the project is viable only because of financing benefits.**
  Visibility: implicit | D_C: 0.4
- **Both inputs at zero yields APV = 0.**
  Visibility: implicit | D_C: 0.4

#### Overlays (1)

- The unlevered NPV must be discounted at the unlevered cost of equity (r_U), not the WACC, to avoid double-counting the tax shield benefit.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: The unlevered NPV must be discounted at the unlevered cost of equity (r_U), not the WACC, to avoid double-counting the tax shield benefit.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:adjusted_present_value_apv:01`

Identify required inputs: npv_unlevered, pv_financing_effects.
Action: gather_inputs
Refs: `var:npv-unlevered`, `var:pv-of-financing-side-effects`

**[applicability_check]** `rs:adjusted_present_value_apv:02`

Verify the following constraints before computing:
- APV = NPV_unlevered + PV_financing_effects. This is a direct application of the value additivity principle from Modigliani-Miller.
- The APV approach is most appropriate when the firm's capital structure is expected to change over time, making WACC-based valuation problematic because WACC assumes a constant debt-to-equity ratio.
- The unlevered NPV must be discounted at the unlevered cost of equity (r_U), not the WACC, to avoid double-counting the tax shield benefit.
Action: check_constraints

**[computation]** `rs:adjusted_present_value_apv:03`

Apply the formula: APV = NPV_unlevered + PV(financing side effects).
Action: compute
Refs: `var:adjusted-present-value-apv`

**[validation]** `rs:adjusted_present_value_apv:04`

Validate the result against the following edge cases:
- If pv_financing_effects = 0, APV equals the unlevered NPV (all-equity firm).
- If npv_unlevered is negative but pv_financing_effects is sufficiently positive, APV can be positive, meaning the project is viable only because of financing benefits.
- Both inputs at zero yields APV = 0.
Action: validate

**[decision]** `rs:adjusted_present_value_apv:05`

Return the computed result: APV = NPV_unlevered + PV(financing side effects).
Action: return
Refs: `var:adjusted-present-value-apv`

#### Test Vectors (3)

- `npv_unlevered=5632815.0, pv_financing_effects=8192024.0` → **13824839.0** base case with typical values
- `npv_unlevered=3320854.0, pv_financing_effects=5970583.0` → **9291437.0** variation with different seed
- `npv_unlevered=2651162.0, pv_financing_effects=1154161.0` → **3805323.0** variation 2

#### Textbook References (3)

> "10%p 10%B 10,000B 10,000ke 15%ke 15%ke 15%ke 15%Vu 20,000Vu 12,000V 20,000V 16,000S 10,000S 6,000ko 10%ko 7.5%ko 10%ko 7.50%ko 10%ko 7.5%0 2,000, D 10,000, B 10,000, S 10,000,V 20,000, 40%, p 10% and kd 5%,`u 0%, Àa 0%.The results show how to calculate the firm's value, the weighted average cost of "
> — *Exotic Derivatives and Risk*, p.570

> "200.001,470.0012,400.0030.000.001,200.001,200.00321,200.0015.0045.001,200.001,245.00Check for updatesChapter 6Investment CalculationIn the investment calculation, alternative investment projects are as- sessed and compared to each other."
> — *Financial Math for Business and Economics*, p.150

> "In this case, the above formulas"
> — *Exotic Derivatives and Risk*, p.572

---

### Step 9: Equivalent Annual Annuity Eaa

`eq:equivalent-annual-annuity-eaa`

> Converts a project's net present value (NPV) into an equivalent annual annuity (EAA) — the constant annual cash flow over the project's life that has the same NPV — enabling comparison of mutually exclusive projects with different lifespans under the assumption of infinite project replication. EAA = NPV × r / [1 - (1+r)^{-n}]. This is the inverse of the present value of an ordinary annuity formula: NPV = EAA × [1 - (1+r)^{-n}] / r. The denominator is the present value annuity factor from the Encyclopedia of Financial Models (Equation 11).

**Formula:** EAA = NPV * r / (1 - (1+r)^-n)

**Use case:** Applied in Corporate finance, valuation & capital budgeting.

**Context:** Converts a project's net present value (NPV) into an equivalent annual annuity (EAA) — the constant annual cash flow over the project's life that has the same NPV — enabling comparison of mutually exclusive projects with different lifespans under the assumption of infinite project replication.

#### Inputs

**`npv`** = `7568326.0` — *var:npv*

Definition: The net present value of the project, computed as the sum of all discounted future cash flows minus the initial investment, using the discount rate 'rate'. This is the total value created by the project in present value terms. The EAA converts this lump-sum value into an equivalent level annual stream.

How used: The net present value of the project, computed as the sum of all discounted future cash flows minus the initial investment, using the discount rate 'rate'. This is the total value created by the project in present value terms. The EAA converts this lump-sum value into an equivalent level annual stream.

Type: currency | Unit: None | Source: derived_from_model
Valid range: [-1000000000000, 1000000000000]
Edge range: [-1000000000000000, 1000000000000000]

- IS NOT `Not the initial investment alone (which is only one component of NPV)`: Not the initial investment alone (which is only one component of NPV)
- IS NOT `Not the sum of undiscounted cash flows`: Not the sum of undiscounted cash flows
- IS NOT `Not the profitability index (which is a ratio of PV of inflows to outflows)`: Not the profitability index (which is a ratio of PV of inflows to outflows)
- IS NOT `Not the internal rate of return (IRR)`: Not the internal rate of return (IRR)
- IS NOT `Not the initial investment cost alone (NPV nets out the investment against discounted cash inflows)`: Not the initial investment cost alone (NPV nets out the investment against discounted cash inflows)
- IS NOT `Not the gross present value of future cash flows (which does not subtract the initial outlay)`: Not the gross present value of future cash flows (which does not subtract the initial outlay)
- IS NOT `Not the internal rate of return (IRR), which is a rate, not a currency amount`: Not the internal rate of return (IRR), which is a rate, not a currency amount
- IS NOT `Not the profitability index (which is a ratio of PV of inflows to investment)`: Not the profitability index (which is a ratio of PV of inflows to investment)
- RAG: "AssetsVn zo (1 + idebit"" + Zi (1 + +icrddit) )n- ++22 (1 +1+1 leredit)" + + ZnAccording to the net present value method, an investment is consid- ered appropriate if the capital value (i.e." — Financial Math for Business and Economics, p.159

**`rate`** = `0.1962` — *var:zero-coupon-yield*

Definition: The interest rate per period used for compounding, expressed as a decimal. Per the Encyclopedia of Financial Models, this is 'i' in the future value annuity factor ((1+i)^N − 1)/i. It must match the periodicity of n_periods (e.g., if n_periods is in months, rate must be the monthly interest rate).

How used: The discount rate per period (typically per year) used both in the original NPV calculation and in the annuity conversion. This is the same rate used to compute the present value annuity factor in the denominator: 1 - (1+r)^{-n}. Per the CFA curriculum Equation 8, this is the market interest rate per period 'r'. It represents the project's cost of capital or required rate of return.

Type: rate | Unit: None | Source: assumed
Valid range: [0, 0.5]
Edge range: [-0.5, 1]

- IS NOT `not an annual rate unless the period is annual (must match the payment frequency)`: not an annual rate unless the period is annual (must match the payment frequency)
- IS NOT `not a continuously compounded rate`: not a continuously compounded rate
- IS NOT `not a discount rate in the present value sense (though mathematically related)`: not a discount rate in the present value sense (though mathematically related)
- IS NOT `not a real rate unless explicitly stated`: not a real rate unless explicitly stated
- IS NOT `Not an annual rate unless the period is one year (must match the payment frequency)`: Not an annual rate unless the period is one year (must match the payment frequency)
- IS NOT `Not a continuously compounded rate (the formula uses discrete compounding (1+r)^n)`: Not a continuously compounded rate (the formula uses discrete compounding (1+r)^n)
- IS NOT `Not a discount rate in the present value sense (though mathematically related)`: Not a discount rate in the present value sense (though mathematically related)
- IS NOT `Not the effective annual rate unless payments are annual`: Not the effective annual rate unless payments are annual
- IS NOT `not an annual rate unless the period is annual`: not an annual rate unless the period is annual
- IS NOT `not a continuously compounded rate (uses discrete compounding)`: not a continuously compounded rate (uses discrete compounding)
- IS NOT `not the coupon rate of a bond`: not the coupon rate of a bond
- IS NOT `not the internal rate of return`: not the internal rate of return
- IS NOT `Not a continuously compounded rate (the formula uses discrete discounting 1/(1+r)^t)`: Not a continuously compounded rate (the formula uses discrete discounting 1/(1+r)^t)
- IS NOT `Not the yield to maturity of a bond (though the formula is related to bond pricing)`: Not the yield to maturity of a bond (though the formula is related to bond pricing)
- IS NOT `not the annual interest rate (unless periods are annual)`: not the annual interest rate (unless periods are annual)
- IS NOT `not the effective annual rate`: not the effective annual rate
- IS NOT `not a risk-free rate in the derivatives pricing sense (despite the parameter description)`: not a risk-free rate in the derivatives pricing sense (despite the parameter description)
- IS NOT `not a discount rate applied to the balloon payment`: not a discount rate applied to the balloon payment
- IS NOT `not the annual nominal rate (unless payments are annual)`: not the annual nominal rate (unless payments are annual)
- IS NOT `not a risk-free government bond rate (despite the parameter name)`: not a risk-free government bond rate (despite the parameter name)
- IS NOT `not the dividend yield q`: not the dividend yield q
- IS NOT `not the expected return on the underlying`: not the expected return on the underlying
- IS NOT `not a discretely compounded rate`: not a discretely compounded rate
- IS NOT `not the discount rate applied to the payoff (the asset-or-nothing uses the dividend-adjusted spot)`: not the discount rate applied to the payoff (the asset-or-nothing uses the dividend-adjusted spot)
- IS NOT `not the dividend yield`: not the dividend yield
- IS NOT `not the discount rate applied to the payoff (the payoff is the asset, not cash)`: not the discount rate applied to the payoff (the payoff is the asset, not cash)
- IS NOT `not a forward rate`: not a forward rate
- IS NOT `not a swap rate`: not a swap rate
- IS NOT `not the cost of carry (already embedded in forward)`: not the cost of carry (already embedded in forward)
- IS NOT `not a discrete compounding rate`: not a discrete compounding rate
- IS NOT `not the forward rate implied by the term structure`: not the forward rate implied by the term structure
- IS NOT `not the convenience yield`: not the convenience yield
- IS NOT `not the volatility`: not the volatility
- IS NOT `not a discrete/annual compounding rate (the formula uses e^{-rT})`: not a discrete/annual compounding rate (the formula uses e^{-rT})
- IS NOT `not a credit-adjusted discount rate`: not a credit-adjusted discount rate
- IS NOT `not a discretely compounded rate (the formula uses e^{-rT}, not (1+r)^{-T})`: not a discretely compounded rate (the formula uses e^{-rT}, not (1+r)^{-T})
- IS NOT `not the expected return on the underlying asset`: not the expected return on the underlying asset
- IS NOT `not the repo rate or funding rate (though may be used as proxy)`: not the repo rate or funding rate (though may be used as proxy)
- IS NOT `not the expected return on the stock`: not the expected return on the stock
- IS NOT `not a credit spread`: not a credit spread
- IS NOT `not discretely compounded`: not discretely compounded
- IS NOT `not the repo rate`: not the repo rate
- IS NOT `not the expected return μ on the stock`: not the expected return μ on the stock
- IS NOT `not the expected return on the stock (μ)`: not the expected return on the stock (μ)
- IS NOT `not the IRR of the project (which is solved for, not assumed)`: not the IRR of the project (which is solved for, not assumed)
- IS NOT `not the reinvestment rate`: not the reinvestment rate
- IS NOT `not a risk-free rate unless the project is risk-free`: not a risk-free rate unless the project is risk-free
- IS NOT `not the IRR of the project (which is solved for, not given)`: not the IRR of the project (which is solved for, not given)
- IS NOT `not a continuously compounded rate (the formula uses (1+rate)^t)`: not a continuously compounded rate (the formula uses (1+rate)^t)
- IS NOT `not the risk-free rate unless the project is riskless`: not the risk-free rate unless the project is riskless
- IS NOT `Not a continuously compounded rate (the formula uses discrete compounding: (1+r)^n)`: Not a continuously compounded rate (the formula uses discrete compounding: (1+r)^n)
- IS NOT `Not the internal rate of return of the project`: Not the internal rate of return of the project
- IS NOT `Not a nominal rate if n is measured in real terms — must be consistent`: Not a nominal rate if n is measured in real terms — must be consistent
- IS NOT `Not a spread or margin; it is the full discount rate`: Not a spread or margin; it is the full discount rate
- IS NOT `Not the internal rate of return (IRR) of the project (which is the rate that makes NPV = 0)`: Not the internal rate of return (IRR) of the project (which is the rate that makes NPV = 0)
- IS NOT `Not a nominal rate requiring conversion to a periodic rate — it is already per-period`: Not a nominal rate requiring conversion to a periodic rate — it is already per-period
- IS NOT `Not the EAA itself (which is the output, not an input rate)`: Not the EAA itself (which is the output, not an input rate)
- IS NOT `not an annual rate unless periods are annual`: not an annual rate unless periods are annual
- IS NOT `not a continuously compounded rate (the formula uses (1+r)^n, not e^(r·n))`: not a continuously compounded rate (the formula uses (1+r)^n, not e^(r·n))
- IS NOT `not a discount rate applied to future cash flows`: not a discount rate applied to future cash flows
- IS NOT `not a real rate (it is nominal unless explicitly stated)`: not a real rate (it is nominal unless explicitly stated)
- IS NOT `not the annual percentage rate (APR) unless compounding is annual`: not the annual percentage rate (APR) unless compounding is annual
- IS NOT `not the effective annual rate (EAR)`: not the effective annual rate (EAR)
- IS NOT `not the annual percentage rate (APR) unless payments are annual`: not the annual percentage rate (APR) unless payments are annual
- IS NOT `not the effective annual rate unless the period is one year`: not the effective annual rate unless the period is one year
- IS NOT `not a spread or margin over a reference rate`: not a spread or margin over a reference rate
- IS NOT `not the yield to maturity of a bond`: not the yield to maturity of a bond
- IS NOT `not a real rate (it is the nominal periodic rate)`: not a real rate (it is the nominal periodic rate)
- IS NOT `not a continuously compounded rate (uses discrete compounding (1+r)^n)`: not a continuously compounded rate (uses discrete compounding (1+r)^n)
- IS NOT `not the spread or margin on a floating-rate loan`: not the spread or margin on a floating-rate loan
- IS NOT `not a local rate varying by maturity`: not a local rate varying by maturity
- IS NOT `not the dividend yield (which would add a -qC term if included)`: not the dividend yield (which would add a -qC term if included)
- IS NOT `not the local volatility output`: not the local volatility output
- IS NOT `not a discount factor`: not a discount factor
- IS NOT `Not the monthly periodic rate (which is rate/12, computed internally)`: Not the monthly periodic rate (which is rate/12, computed internally)
- IS NOT `Not the effective annual rate (which accounts for intra-year compounding)`: Not the effective annual rate (which accounts for intra-year compounding)
- IS NOT `Not the APR (which may include fees and points)`: Not the APR (which may include fees and points)
- IS NOT `Not the discount rate used in DCF analysis (which reflects required return, not contractual cost of debt)`: Not the discount rate used in DCF analysis (which reflects required return, not contractual cost of debt)
- IS NOT `Not the monthly rate (the implementation divides by 12 internally)`: Not the monthly rate (the implementation divides by 12 internally)
- IS NOT `Not the effective annual rate (EAR), which accounts for compounding: EAR = (1 + rate/12)^12 - 1`: Not the effective annual rate (EAR), which accounts for compounding: EAR = (1 + rate/12)^12 - 1
- IS NOT `Not the discount rate used in DCF property valuation (which reflects equity return requirements)`: Not the discount rate used in DCF property valuation (which reflects equity return requirements)
- IS NOT `Not the capitalization rate (which is NOI / property value)`: Not the capitalization rate (which is NOI / property value)
- IS NOT `Not the APR (which may include fees and points beyond the contract rate)`: Not the APR (which may include fees and points beyond the contract rate)
- IS NOT `not a continuously compounded rate (the formula uses (1+r)^t, not e^(rt))`: not a continuously compounded rate (the formula uses (1+r)^t, not e^(rt))
- IS NOT `not the internal rate of return (IRR is the rate that makes NPV zero)`: not the internal rate of return (IRR is the rate that makes NPV zero)
- IS NOT `not a nominal annual rate unless the period is annual`: not a nominal annual rate unless the period is annual
- IS NOT `not a spread or margin`: not a spread or margin
- IS NOT `Not a continuously compounded rate (the implementation uses discrete compounding (1+r)^t, not e^(rt))`: Not a continuously compounded rate (the implementation uses discrete compounding (1+r)^t, not e^(rt))
- IS NOT `Not the internal rate of return (IRR), which is the rate that makes NPV equal to zero`: Not the internal rate of return (IRR), which is the rate that makes NPV equal to zero
- IS NOT `Not the coupon rate on a bond`: Not the coupon rate on a bond
- IS NOT `Not the risk-free rate alone (it should reflect the project's risk)`: Not the risk-free rate alone (it should reflect the project's risk)
- IS NOT `not the nominal annual rate (which must be divided by periods per year)`: not the nominal annual rate (which must be divided by periods per year)
- IS NOT `not a spread or margin over a benchmark`: not a spread or margin over a benchmark
- IS NOT `not the annual nominal rate (APR) unless payments are annual`: not the annual nominal rate (APR) unless payments are annual
- IS NOT `not a spread or margin added to a reference rate`: not a spread or margin added to a reference rate
- IS NOT `not the annual percentage rate (APR), which is rate × periods_per_year`: not the annual percentage rate (APR), which is rate × periods_per_year
- IS NOT `not the continuously compounded rate`: not the continuously compounded rate
- IS NOT `not the discount rate for NPV calculations`: not the discount rate for NPV calculations
- IS NOT `not the annual nominal rate (APR), which must be divided by periods per year`: not the annual nominal rate (APR), which must be divided by periods per year
- IS NOT `not a continuously compounded rate (the formula uses discrete compounding (1+rate)^k)`: not a continuously compounded rate (the formula uses discrete compounding (1+rate)^k)
- IS NOT `not the effective annual rate unless periods are annual`: not the effective annual rate unless periods are annual
- IS NOT `not the annual percentage rate (APR) unless the payment frequency is annual`: not the annual percentage rate (APR) unless the payment frequency is annual
- IS NOT `not a continuously compounded rate (the implementation uses discrete compounding via (1+r)^t)`: not a continuously compounded rate (the implementation uses discrete compounding via (1+r)^t)
- IS NOT `Not the annual rate unless the period is one year`: Not the annual rate unless the period is one year
- IS NOT `Not a continuously compounded rate (the function uses discrete compounding)`: Not a continuously compounded rate (the function uses discrete compounding)
- IS NOT `Not the yield to maturity unless periods match`: Not the yield to maturity unless periods match
- IS NOT `Not the real rate (unless inflation is separately accounted for)`: Not the real rate (unless inflation is separately accounted for)
- IS NOT `Not the annual rate (unless the period is annual)`: Not the annual rate (unless the period is annual)
- IS NOT `Not a continuously compounded rate (discrete compounding is used)`: Not a continuously compounded rate (discrete compounding is used)
- IS NOT `Not the yield to maturity (unless periods and payments are set up to match)`: Not the yield to maturity (unless periods and payments are set up to match)
- IS NOT `Not the real rate (unless all cash flows are in real terms)`: Not the real rate (unless all cash flows are in real terms)
- IS NOT `not a spread or margin above a reference rate`: not a spread or margin above a reference rate
- IS NOT `not a periodic rate (the function divides by frequency internally)`: not a periodic rate (the function divides by frequency internally)
- IS NOT `not a discount yield on a bank discount basis`: not a discount yield on a bank discount basis
- IS NOT `not a spread over a benchmark`: not a spread over a benchmark
- IS NOT `not the coupon rate (zero-coupon bonds have no coupon)`: not the coupon rate (zero-coupon bonds have no coupon)
- IS NOT `not the forward rate`: not the forward rate
- IS NOT `not the par yield (which is the coupon rate making a coupon bond price equal to par)`: not the par yield (which is the coupon rate making a coupon bond price equal to par)
- RAG: "b(e) 'vælju: / noun the value of a property as a basis for calculating local taxesrate of exchange ev rks 'tfeInd3/ noun same as exchange rate o The current rate of exchange is $1.60 to the pound.rate of inflation /reett av In 'flerf(e)n/ noun the percentage increase in prices over a twelve-month pe" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.579

**`n`** = `44.0` — *var:insurance-term*

Definition: The number of observations used in the regression estimation. In a VAR(p) context, this is T - p (the total sample size minus the lag order), since p observations are consumed by the lagged structure. For example, in Rachev/Fabozzi's VAR(1) with T=160, n=159 observations are used; for VAR(2), n=158.

How used: The number of periods (typically years) representing the project's economic life or useful life. This is the total number of equal annuity payments over which the NPV is spread. It corresponds to 't' in the CFA curriculum's annuity formula (Equation 8) and 'N' in the Encyclopedia of Financial Models' present value annuity factor formula.

Type: count | Unit: None | Source: derived_from_convention
Valid range: [3, None]
Edge range: [3, None]

- IS NOT `not the number of regressors k`: not the number of regressors k
- IS NOT `not the total population size`: not the total population size
- IS NOT `not the number of time series variables in a VAR`: not the number of time series variables in a VAR
- IS NOT `not the number of regressors (that is k)`: not the number of regressors (that is k)
- IS NOT `not the total sample size before accounting for lags`: not the total sample size before accounting for lags
- IS NOT `not the number of variables in a multivariate system`: not the number of variables in a multivariate system
- IS NOT `not the degrees of freedom (which is n-k-1)`: not the degrees of freedom (which is n-k-1)
- IS NOT `not the Bühlmann K parameter (which is the variance ratio)`: not the Bühlmann K parameter (which is the variance ratio)
- IS NOT `not the credibility factor Z (which is the output)`: not the credibility factor Z (which is the output)
- IS NOT `not the number of risks in the collective (it is the exposure for one risk)`: not the number of risks in the collective (it is the exposure for one risk)
- IS NOT `not a probability or rate`: not a probability or rate
- IS NOT `not the number of risks in the collective (it pertains to a single risk's data volume)`: not the number of risks in the collective (it pertains to a single risk's data volume)
- IS NOT `not the number of payments minus one`: not the number of payments minus one
- IS NOT `not the age at maturity`: not the age at maturity
- IS NOT `not the deferral period`: not the deferral period
- IS NOT `not the number of remaining lifetime years (which is random)`: not the number of remaining lifetime years (which is random)
- IS NOT `not the age of the annuitant`: not the age of the annuitant
- IS NOT `not the age of the insured`: not the age of the insured
- IS NOT `not the number of premium payments`: not the number of premium payments
- IS NOT `not a continuous time measure`: not a continuous time measure
- IS NOT `not the number of premium payments (which could differ in a limited-pay endowment)`: not the number of premium payments (which could differ in a limited-pay endowment)
- IS NOT `not a continuous time measure (integer years assumed)`: not a continuous time measure (integer years assumed)
- IS NOT `not the number of time-period observations in a return series`: not the number of time-period observations in a return series
- IS NOT `not a portfolio weight value`: not a portfolio weight value
- IS NOT `not the number of portfolios or strategies`: not the number of portfolios or strategies
- IS NOT `not a risk or return parameter`: not a risk or return parameter
- IS NOT `not the number of time-period observations (T) used for estimation`: not the number of time-period observations (T) used for estimation
- IS NOT `not the number of risk factors (K) in a factor model`: not the number of risk factors (K) in a factor model
- IS NOT `not a weight value itself`: not a weight value itself
- IS NOT `not the number of portfolios`: not the number of portfolios
- IS NOT `Not the number of cash flows if there is an initial outlay at time 0 (n is the project duration, not the count of all cash flows)`: Not the number of cash flows if there is an initial outlay at time 0 (n is the project duration, not the count of all cash flows)
- IS NOT `Not a perpetuity horizon (which would be infinite)`: Not a perpetuity horizon (which would be infinite)
- IS NOT `Not a fractional period — typically an integer number of years`: Not a fractional period — typically an integer number of years
- IS NOT `Not the payback period`: Not the payback period
- IS NOT `Not the payback period (which is the time to recover the initial investment)`: Not the payback period (which is the time to recover the initial investment)
- IS NOT `Not the number of compounding periods within a single year`: Not the number of compounding periods within a single year
- IS NOT `Not the investment horizon of the investor (which may differ from the project life)`: Not the investment horizon of the investor (which may differ from the project life)
- IS NOT `Not a continuous time measure — it is a discrete integer count of periods`: Not a continuous time measure — it is a discrete integer count of periods
- IS NOT `not the number of years unless the period is annual`: not the number of years unless the period is annual
- IS NOT `not infinity (that would be a growing perpetuity)`: not infinity (that would be a growing perpetuity)
- IS NOT `not the number of compounding periods per year`: not the number of compounding periods per year
- IS NOT `not the time to the first payment (which is always 1 period)`: not the time to the first payment (which is always 1 period)
- IS NOT `not the number of years if the period is not annual`: not the number of years if the period is not annual
- IS NOT `not infinity (which would be a growing perpetuity)`: not infinity (which would be a growing perpetuity)
- IS NOT `not the age at maturity (that would be x+n)`: not the age at maturity (that would be x+n)
- IS NOT `not the number of periodic payments in an annuity`: not the number of periodic payments in an annuity
- IS NOT `not the current age x of the insured`: not the current age x of the insured
- IS NOT `not the deferral period of a deferred annuity (though related)`: not the deferral period of a deferred annuity (though related)
- IS NOT `not the limiting age omega`: not the limiting age omega
- IS NOT `not the number of payments actually made (which depends on survival)`: not the number of payments actually made (which depends on survival)
- IS NOT `not the age at which the annuity ends (that would be x+n)`: not the age at which the annuity ends (that would be x+n)
- IS NOT `not the deferral period of a deferred annuity`: not the deferral period of a deferred annuity
- IS NOT `not the number of years until the first payment (which is 0 for annuity-due)`: not the number of years until the first payment (which is 0 for annuity-due)
- IS NOT `not the age at maturity (which would be x + n)`: not the age at maturity (which would be x + n)
- IS NOT `not the number of premium payments (which may differ)`: not the number of premium payments (which may differ)
- IS NOT `not the age at expiry (that is x+n)`: not the age at expiry (that is x+n)
- IS NOT `not the current age x`: not the current age x
- RAG: "sain/ noun a sign (x) used to show that a number is being multiplied by anothermultiplier //mAltppaae// noun a number which multiplies another, or a factor which tends to multiply something, as the effect of new expenditure on total income and reservesNN abbreviation nairamail/neIl/ noun to pay on t" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.465

#### Output

**Result:** `1485465.9579246244`
  EAA = NPV * r / (1 - (1+r)^-n)

#### Implicit Constraints (5)

9. **[NEVER_STATED | hard]** EAA = NPV × r / [1 - (1+r)^{-n}]. This is the inverse of the present value of an ordinary annuity formula: NPV = EAA × [1 - (1+r)^{-n}] / r. The denominator is the present value annuity factor from the Encyclopedia of Financial Models (Equation 11).
9. **[NEVER_STATED | soft]** The EAA method assumes that projects can be replicated indefinitely at the same NPV and cost of capital. It is valid for comparing mutually exclusive projects with unequal lives only under this replication assumption.
9. **[NEVER_STATED | hard]** Cash flows are assumed to occur at the end of each period (ordinary annuity convention). If cash flows occur at the beginning, an annuity-due adjustment would be needed.
9. **[NEVER_STATED | hard]** The discount rate used in the EAA calculation must be the same rate used to compute the input NPV. Using different rates would produce an inconsistent annuity equivalent.
9. **[NEVER_STATED | hard]** The rate must be strictly positive and n must be a positive integer for the annuity factor [1 - (1+r)^{-n}] / r to be well-defined and positive.

#### Edge Cases (6)

- **When n = 1, EAA = NPV × r / (1 - 1/(1+r)) = NPV × (1+r), meaning the single-period annuity equals NPV grossed up by one period's interest.**
  Visibility: implicit | D_C: 0.4
- **As n approaches infinity, the annuity factor approaches 1/r, so EAA approaches NPV × r, which is the perpetuity payment equivalent.**
  Visibility: implicit | D_C: 0.4
- **If rate approaches 0, both numerator and denominator approach 0; by L'Hôpital's rule, EAA approaches NPV/n (simple equal division of NPV over n periods).**
  Visibility: implicit | D_C: 0.4
- **If NPV is 0, EAA is 0 regardless of rate and n.**
  Visibility: implicit | D_C: 0.4
- **If NPV is negative, EAA is negative, indicating the project destroys value on an annualized basis.**
  Visibility: implicit | D_C: 0.4
- **Very large n with moderate rate causes (1+rate)^{-n} to approach 0, making the denominator approach 1, so EAA approaches NPV × rate.**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- The EAA method assumes that projects can be replicated indefinitely at the same NPV and cost of capital. It is valid for comparing mutually exclusive projects with unequal lives only under this replication assumption.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: The EAA method assumes that projects can be replicated indefinitely at the same NPV and cost of capital. It is valid for comparing mutually exclusive projects with unequal lives only under this replic?*
- Cash flows are assumed to occur at the end of each period (ordinary annuity convention). If cash flows occur at the beginning, an annuity-due adjustment would be needed.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: Cash flows are assumed to occur at the end of each period (ordinary annuity convention). If cash flows occur at the beginning, an annuity-due adjustment would be needed.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:equivalent_annual_annuity_eaa:01`

Identify required inputs: npv, rate, n.
Action: gather_inputs
Refs: `var:npv`, `var:zero-coupon-yield`, `var:insurance-term`

**[applicability_check]** `rs:equivalent_annual_annuity_eaa:02`

Verify the following constraints before computing:
- EAA = NPV × r / [1 - (1+r)^{-n}]. This is the inverse of the present value of an ordinary annuity formula: NPV = EAA × [1 - (1+r)^{-n}] / r. The denominator is the present value annuity factor from the Encyclopedia of Financial Models (Equation 11).
- The EAA method assumes that projects can be replicated indefinitely at the same NPV and cost of capital. It is valid for comparing mutually exclusive projects with unequal lives only under this replication assumption.
- Cash flows are assumed to occur at the end of each period (ordinary annuity convention). If cash flows occur at the beginning, an annuity-due adjustment would be needed.
- The discount rate used in the EAA calculation must be the same rate used to compute the input NPV. Using different rates would produce an inconsistent annuity equivalent.
- The rate must be strictly positive and n must be a positive integer for the annuity factor [1 - (1+r)^{-n}] / r to be well-defined and positive.
Action: check_constraints

**[computation]** `rs:equivalent_annual_annuity_eaa:03`

Apply the formula: EAA = NPV * r / (1 - (1+r)^-n).
Action: compute
Refs: `var:equivalent-annual-annuity-eaa`

**[validation]** `rs:equivalent_annual_annuity_eaa:04`

Validate the result against the following edge cases:
- When n = 1, EAA = NPV × r / (1 - 1/(1+r)) = NPV × (1+r), meaning the single-period annuity equals NPV grossed up by one period's interest.
- As n approaches infinity, the annuity factor approaches 1/r, so EAA approaches NPV × r, which is the perpetuity payment equivalent.
- If rate approaches 0, both numerator and denominator approach 0; by L'Hôpital's rule, EAA approaches NPV/n (simple equal division of NPV over n periods).
- If NPV is 0, EAA is 0 regardless of rate and n.
- If NPV is negative, EAA is negative, indicating the project destroys value on an annualized basis.
- Very large n with moderate rate causes (1+rate)^{-n} to approach 0, making the denominator approach 1, so EAA approaches NPV × rate.
Action: validate

**[decision]** `rs:equivalent_annual_annuity_eaa:05`

Return the computed result: EAA = NPV * r / (1 - (1+r)^-n).
Action: return
Refs: `var:equivalent-annual-annuity-eaa`

#### Test Vectors (3)

- `npv=9759483.0, rate=0.4472, n=79.0` → **4364440.79760091** base case with typical values
- `npv=9520098.0, rate=0.4144, n=33.0` → **3945170.9932206** variation with different seed
- `npv=4158067.0, rate=0.4846, n=17.0` → **2017439.5488407** variation 2

#### Textbook References (3)

> "internal rate of discount, at the beginning or end of a considered period.6.4.2 Annuity MethodThe annuity method expresses the (monetary) valuation of an invest- ment in terms of periods."
> — *Financial Math for Business and Economics*, p.162

> "A36Extraordinary41Amount of Annuity38Final Annuity ValueLinear35Factor44Time Depreciation35Annual Percentage Rate29Units of ProductionAnnuity Calculation43Depreciation40Annual Annuity withSub-Annual Interest50FAnnuity Factor44Finite, Regular Annuity46Fundamentals of Finan- cial MathematicsFinite, Va"
> — *Financial Math for Business and Economics*, p.217

> "1.0110 125f(10) -, 676.640.010.010.010.001982510.1 In1.012550 += 302.7960.010.010.01nx+1 = 10 0.00198302.796n5 9.99999 ~ 10By continuing the approximation the following is obtainedn1 = 10.1574n2 = 10.0011984 Annuity Calculationr qRo = iq"r."
> — *Financial Math for Business and Economics*, p.101

---

### Step 10: Profitability Index

`eq:profitability-index`

> Computes the Profitability Index (PI), a capital budgeting metric defined as the ratio of the present value of a project's future cash flows to its initial investment, where PI > 1 indicates positive NPV and is used to rank mutually exclusive or capital-rationed projects by value created per dollar invested. PI = PV_future_cash_flows / initial_investment. Equivalently, PI = 1 + NPV / initial_investment. A PI > 1 implies NPV > 0.

**Formula:** Computed Profitability Index = PV of future cash flows / Initial Investment

**Use case:** Applied in Corporate finance & capital budgeting. PI is most useful for ranking independent projects under capital rationing. For mutually exclusive projects of different scale, NPV is the preferred criterion.

**Context:** Computes the Profitability Index (PI), a capital budgeting metric defined as the ratio of the present value of a project's future cash flows to its initial investment, where PI > 1 indicates positive NPV and is used to rank mutually exclusive or capital-rationed projects by value created per dollar invested.

#### Inputs

**`pv_future_cash_flows`** = `5786465.0` — *var:pv-of-future-cash-flows*

Definition: The present value of all expected future cash flows from the project, discounted at the appropriate cost of capital (e.g., WACC or required rate of return). This is the numerator of the PI ratio and represents the total value today of the project's future benefits.

How used: The present value of all expected future cash flows from the project, discounted at the appropriate cost of capital (e.g., WACC or required rate of return). This is the numerator of the PI ratio and represents the total value today of the project's future benefits.

Type: currency | Unit: None | Source: derived_from_model
Valid range: [0, 1000000000000]
Edge range: [-1000000000000, 1000000000000000]

- IS NOT `not the undiscounted sum of future cash flows`: not the undiscounted sum of future cash flows
- IS NOT `not the NPV (NPV = PV of future CFs − initial investment)`: not the NPV (NPV = PV of future CFs − initial investment)
- IS NOT `not the initial investment`: not the initial investment
- IS NOT `not a single period's cash flow`: not a single period's cash flow
- IS NOT `not the NPV (NPV = PV_future_cash_flows − initial_investment)`: not the NPV (NPV = PV_future_cash_flows − initial_investment)
- IS NOT `not the terminal value alone`: not the terminal value alone
- RAG: "These bills are not discountable.discount broker /dIskaunt brauke/ noun a broker who charges a lower commission than other brokersdiscounted cash flow /,dıskauntd 'kæf fleu/ nown the calculation of th" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.216

**`initial_investment`** = `7072776.0` — *var:initial-investment*

Definition: The initial cash outlay required to undertake the project at time 0, expressed as a positive number. This is the denominator in the PI ratio and represents the upfront capital commitment. It is the same concept as the initial outlay in NPV analysis.

How used: The initial cash outlay required to undertake the project at time 0, expressed as a positive number. This is the denominator in the PI ratio and represents the upfront capital commitment. It is the same concept as the initial outlay in NPV analysis.

Type: currency | Unit: None | Source: contractual
Valid range: [0.01, 1000000000000]
Edge range: [0.001, 1000000000000000]

- IS NOT `not the present value of future cash flows (that is the numerator)`: not the present value of future cash flows (that is the numerator)
- IS NOT `not the NPV (which is PV of future CFs minus the initial investment)`: not the NPV (which is PV of future CFs minus the initial investment)
- IS NOT `not a periodic cash flow`: not a periodic cash flow
- IS NOT `not the NPV (which is PV of future CFs minus initial investment)`: not the NPV (which is PV of future CFs minus initial investment)
- IS NOT `not a negative number (entered as positive)`: not a negative number (entered as positive)
- RAG: "called death dutyinitial /r'nI((e)l/ adjective first or starting The initial response to the TV advertising has been very good." — Dictionary of Banking and Finance (Bloomsbury, 2015), p.372

#### Output

**Result:** `0.8181320884473083`
  Computed Profitability Index = PV of future cash flows / Initial Investment

#### Implicit Constraints (3)

10. **[NEVER_STATED | hard]** PI = PV_future_cash_flows / initial_investment. Equivalently, PI = 1 + NPV / initial_investment. A PI > 1 implies NPV > 0.
10. **[NEVER_STATED | hard]** The accept/reject rule is: accept if PI > 1.0 (positive NPV), reject if PI < 1.0 (negative NPV). PI = 1.0 means the project breaks even on an NPV basis.
10. **[NEVER_STATED | soft]** PI is most useful for ranking independent projects under capital rationing. For mutually exclusive projects of different scale, NPV is the preferred criterion.

#### Edge Cases (4)

- **If pv_future_cash_flows equals initial_investment, PI = 1.0 (break-even NPV).**
  Visibility: implicit | D_C: 0.4
- **If initial_investment approaches zero, PI approaches infinity.**
  Visibility: implicit | D_C: 0.4
- **If pv_future_cash_flows = 0, PI = 0.**
  Visibility: implicit | D_C: 0.4
- **If pv_future_cash_flows is negative, PI is negative, indicating the project has negative total value.**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- The accept/reject rule is: accept if PI > 1.0 (positive NPV), reject if PI < 1.0 (negative NPV). PI = 1.0 means the project breaks even on an NPV basis.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: The accept/reject rule is: accept if PI > 1.0 (positive NPV), reject if PI < 1.0 (negative NPV). PI = 1.0 means the project breaks even on an NPV basis.?*
- PI is most useful for ranking independent projects under capital rationing. For mutually exclusive projects of different scale, NPV is the preferred criterion.
  Type: instrument_scope | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: PI is most useful for ranking independent projects under capital rationing. For mutually exclusive projects of different scale, NPV is the preferred criterion.?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:profitability_index:01`

Identify required inputs: pv_future_cash_flows, initial_investment.
Action: gather_inputs
Refs: `var:pv-of-future-cash-flows`, `var:initial-investment`

**[applicability_check]** `rs:profitability_index:02`

Verify the following constraints before computing:
- PI = PV_future_cash_flows / initial_investment. Equivalently, PI = 1 + NPV / initial_investment. A PI > 1 implies NPV > 0.
- The accept/reject rule is: accept if PI > 1.0 (positive NPV), reject if PI < 1.0 (negative NPV). PI = 1.0 means the project breaks even on an NPV basis.
- PI is most useful for ranking independent projects under capital rationing. For mutually exclusive projects of different scale, NPV is the preferred criterion.
Action: check_constraints

**[computation]** `rs:profitability_index:03`

Apply the formula: Computed Profitability Index = PV of future cash flows / Initial Investment.
Action: compute
Refs: `var:profitability-index`

**[validation]** `rs:profitability_index:04`

Validate the result against the following edge cases:
- If pv_future_cash_flows equals initial_investment, PI = 1.0 (break-even NPV).
- If initial_investment approaches zero, PI approaches infinity.
- If pv_future_cash_flows = 0, PI = 0.
- If pv_future_cash_flows is negative, PI is negative, indicating the project has negative total value.
Action: validate

**[decision]** `rs:profitability_index:05`

Return the computed result: Computed Profitability Index = PV of future cash flows / Initial Investment.
Action: return
Refs: `var:profitability-index`

#### Test Vectors (3)

- `pv_future_cash_flows=1034340.0, initial_investment=8932272.0` → **0.11579809** base case with typical values
- `pv_future_cash_flows=70416.0, initial_investment=66419.0` → **1.06017856** variation with different seed
- `pv_future_cash_flows=3732590.0, initial_investment=8048533.0` → **0.46376029** variation 2

#### Textbook References (3)

> "Profitability CalculationThe decision criterion of an evaluation of investment alternative is the period profitability within a certain period of time. The investment with the highest period profitability is recommended.6.4 Methods of Dynamic Investment CalculationThe dynamic methods of investment calculation are based on payment series that are related to a specific point in time, i.e."
> — *Financial Math for Business and Economics*, p.158

> "e $347, 624.43-$104, 955.05(1.08)4 1Ag $104, 995.05 $73, 487.01 531,468.04or alternatively with Ag Co (1+i)"..(1+1)" 1Co $60, 000+ + $70,000 (1.08) S70, 000 (1.08) -2 $45, 000:(1.08) + $5, 000 (1.08) -Co = $104,226.136.4 Methods of Dynamic Investment Calculation157Ag $5104,226.13 (1++0.0)) 0.00 $31,468.04(1+0008) 1The profit annuity of $31, .48.04 corresponds to the annual surplus (av- erage annual profit rate) of the investment at an interest rate of 8 %."
> — *Financial Math for Business and Economics*, p.164

> "The project with the shortest amortisation period is recom- mended.Profitability CalculationThe decision criterion of an evaluation of investment alternative is the period profitability within a certain period Here, the option with the highest profit is recommended.Amortisation Calculation (Pay-back Method, Pay-off Method or Pay-out Method)The amortisation calculation focuses on the question of when or within which period of time the invested capital of an investment project will be amortised."
> — *Financial Math for Business and Economics*, p.157

---

### Step 11: Loan Life Coverage Ratio

`eq:loan-life-coverage-ratio`

> Computes the Loan Life Coverage Ratio (LLCR) as the net present value of remaining project cash flows over the life of the loan divided by the outstanding debt balance, a key project finance metric assessing whether the project's future cash flows are sufficient to repay the outstanding debt in full. The discount rate used to compute npv_cashflows should be consistent with the cost of debt or the loan rate, as the LLCR measures the project's ability to repay debt at its contractual cost.

**Formula:** Loan life coverage ratio

**Use case:** Applied in Banking, consumer lending & project finance. The LLCR is specific to project finance and infrastructure lending where cash flows are ring-fenced to the project entity. It differs from the DSCR (Debt Service Coverage Ratio) which measures single-period coverage, whereas LLCR measures cumulative coverage over the remaining loan life.

**Context:** Computes the Loan Life Coverage Ratio (LLCR) as the net present value of remaining project cash flows over the life of the loan divided by the outstanding debt balance, a key project finance metric assessing whether the project's future cash flows are sufficient to repay the outstanding debt in full.

#### Inputs

**`npv_cashflows`** = `1625.12` — *var:npv-of-cash-flows-available-for-debt-service*

Definition: The net present value of all remaining projected free cash flows available for debt service (CFADS) over the remaining life of the loan, discounted at an appropriate rate (typically the loan interest rate or a weighted average cost of capital). This represents the present-value equivalent of the project's future debt-service capacity from the current date through loan maturity. It is a forward-looking, model-derived quantity specific to project finance.

How used: The net present value of all remaining projected free cash flows available for debt service (CFADS) over the remaining life of the loan, discounted at an appropriate rate (typically the loan interest rate or a weighted average cost of capital). This represents the present-value equivalent of the project's future debt-service capacity from the current date through loan maturity. It is a forward-looking, model-derived quantity specific to project finance.

Type: price | Unit: None | Source: derived_from_model
Valid range: [0, 100000000000]
Edge range: [-10000000000, 1000000000000]

- IS NOT `Not a single period's cash flow (this is the NPV over the entire remaining loan life)`: Not a single period's cash flow (this is the NPV over the entire remaining loan life)
- IS NOT `Not the NPV of equity cash flows`: Not the NPV of equity cash flows
- IS NOT `Not undiscounted cumulative cash flows`: Not undiscounted cumulative cash flows
- IS NOT `Not the DSCR numerator (which is a single-period measure)`: Not the DSCR numerator (which is a single-period measure)
- IS NOT `Not the undiscounted sum of future cash flows (which ignores time value of money)`: Not the undiscounted sum of future cash flows (which ignores time value of money)
- IS NOT `Not a single period's cash flow (it is the NPV over the entire remaining loan life)`: Not a single period's cash flow (it is the NPV over the entire remaining loan life)
- IS NOT `Not EBIT or EBITDA (which are single-period accounting measures)`: Not EBIT or EBITDA (which are single-period accounting measures)
- IS NOT `Not the NPV of equity cash flows (it should reflect cash available for debt service)`: Not the NPV of equity cash flows (it should reflect cash available for debt service)
- RAG: "AssetsVn zo (1 + idebit"" + Zi (1 + +icrddit) )n- ++22 (1 +1+1 leredit)" + + ZnAccording to the net present value method, an investment is consid- ered appropriate if the capital value (i.e." — Financial Math for Business and Economics, p.159

**`outstanding_debt`** = `6526586.0` — *var:outstanding-debt-balance*

Definition: The current outstanding principal balance of the project's debt (loan), representing the amount that remains to be repaid. This is the beginning-of-period remaining principal on the loan at the point of LLCR calculation. It does not include accrued interest or future interest obligations—only the principal balance owed.

How used: The current outstanding principal balance of the project's debt (loan), representing the amount that remains to be repaid. This is the beginning-of-period remaining principal on the loan at the point of LLCR calculation. It does not include accrued interest or future interest obligations—only the principal balance owed.

Type: currency | Unit: None | Source: contractual
Valid range: [0.01, 100000000000]
Edge range: [0.001, 1000000000000]

- IS NOT `Not total debt service (which includes interest payments)`: Not total debt service (which includes interest payments)
- IS NOT `Not the original loan amount (which may have been partially repaid)`: Not the original loan amount (which may have been partially repaid)
- IS NOT `Not the total project cost`: Not the total project cost
- IS NOT `Not a single period's principal repayment`: Not a single period's principal repayment
- IS NOT `Not the original loan amount (which is the initial principal at origination)`: Not the original loan amount (which is the initial principal at origination)
- IS NOT `Not the present value of future debt payments`: Not the present value of future debt payments
- IS NOT `Not the enterprise value or total liabilities of the project`: Not the enterprise value or total liabilities of the project
- RAG: "/ noun money owed for goods or services The company stopped trading with debts of over fl million." — Dictionary of Banking and Finance (Bloomsbury, 2015), p.196

#### Output

**Result:** `0.0002490000131768738`
  Loan life coverage ratio

#### Implicit Constraints (4)

11. **[NEVER_STATED | soft]** An LLCR below 1.0 indicates the project's discounted future cash flows are insufficient to repay the outstanding debt, signaling potential default risk. Project finance lenders typically require LLCR of at least 1.2x-1.5x as a covenant threshold.
11. **[NEVER_STATED | hard]** The LLCR is specific to project finance and infrastructure lending where cash flows are ring-fenced to the project entity. It differs from the DSCR (Debt Service Coverage Ratio) which measures single-period coverage, whereas LLCR measures cumulative coverage over the remaining loan life.
11. **[NEVER_STATED | soft]** The discount rate used to compute npv_cashflows should be consistent with the cost of debt or the loan rate, as the LLCR measures the project's ability to repay debt at its contractual cost.
11. **[NEVER_STATED | hard]** outstanding_debt must be strictly positive for a meaningful ratio.

#### Edge Cases (4)

- **If outstanding_debt approaches zero (loan nearly repaid), the ratio approaches infinity, indicating ample coverage.**
  Visibility: implicit | D_C: 0.4
- **If npv_cashflows is zero, the ratio is zero, indicating no future cash flows to service debt.**
  Visibility: implicit | D_C: 0.4
- **If npv_cashflows is negative, the ratio is negative, indicating the project is expected to consume rather than generate cash.**
  Visibility: implicit | D_C: 0.4
- **If npv_cashflows equals outstanding_debt, the ratio is exactly 1.0, indicating the project can just barely repay the debt with no margin.**
  Visibility: implicit | D_C: 0.4

#### Overlays (2)

- An LLCR below 1.0 indicates the project's discounted future cash flows are insufficient to repay the outstanding debt, signaling potential default risk. Project finance lenders typically require LLCR of at least 1.2x-1.5x as a covenant threshold.
  Type: convention | Binding: soft | Verification: llm_judge
  Judge: *Did the agent correctly apply: An LLCR below 1.0 indicates the project's discounted future cash flows are insufficient to repay the outstanding debt, signaling potential default risk. Project finance lenders typically require LLCR ?*
- The LLCR is specific to project finance and infrastructure lending where cash flows are ring-fenced to the project entity. It differs from the DSCR (Debt Service Coverage Ratio) which measures single-period coverage, whereas LLCR measures cumulative coverage over the remaining loan life.
  Type: instrument_scope | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: The LLCR is specific to project finance and infrastructure lending where cash flows are ring-fenced to the project entity. It differs from the DSCR (Debt Service Coverage Ratio) which measures single-?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:loan_life_coverage_ratio:01`

Identify required inputs: npv_cashflows, outstanding_debt.
Action: gather_inputs
Refs: `var:npv-of-cash-flows-available-for-debt-service`, `var:outstanding-debt-balance`

**[applicability_check]** `rs:loan_life_coverage_ratio:02`

Verify the following constraints before computing:
- An LLCR below 1.0 indicates the project's discounted future cash flows are insufficient to repay the outstanding debt, signaling potential default risk. Project finance lenders typically require LLCR of at least 1.2x-1.5x as a covenant threshold.
- The LLCR is specific to project finance and infrastructure lending where cash flows are ring-fenced to the project entity. It differs from the DSCR (Debt Service Coverage Ratio) which measures single-period coverage, whereas LLCR measures cumulative coverage over the remaining loan life.
- The discount rate used to compute npv_cashflows should be consistent with the cost of debt or the loan rate, as the LLCR measures the project's ability to repay debt at its contractual cost.
- outstanding_debt must be strictly positive for a meaningful ratio.
Action: check_constraints

**[computation]** `rs:loan_life_coverage_ratio:03`

Apply the formula: Loan life coverage ratio.
Action: compute
Refs: `var:loan-life-coverage-ratio`

**[validation]** `rs:loan_life_coverage_ratio:04`

Validate the result against the following edge cases:
- If outstanding_debt approaches zero (loan nearly repaid), the ratio approaches infinity, indicating ample coverage.
- If npv_cashflows is zero, the ratio is zero, indicating no future cash flows to service debt.
- If npv_cashflows is negative, the ratio is negative, indicating the project is expected to consume rather than generate cash.
- If npv_cashflows equals outstanding_debt, the ratio is exactly 1.0, indicating the project can just barely repay the debt with no margin.
Action: validate

**[decision]** `rs:loan_life_coverage_ratio:05`

Return the computed result: Loan life coverage ratio.
Action: return
Refs: `var:loan-life-coverage-ratio`

#### Test Vectors (3)

- `npv_cashflows=3016.16, outstanding_debt=3500704.0` → **0.00086159** base case with typical values
- `npv_cashflows=6901.98, outstanding_debt=644679.0` → **0.01070607** variation with different seed
- `npv_cashflows=2050.19, outstanding_debt=1267137.0` → **0.00161797** variation 2

#### Textbook References (3)

> "Abbreviation LTVloan-to-value ratio /,laun te 'vælju: reIfiau/ noun the amount of a first mortgage lien as a percentage of the total appraised value of real propertylocal /ee\k((e) adjective referring to a particular area, especially one near where a factory or an office is based noun 1."
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.422

> ", with a high initial management charge or commissionloan /laun/ noun money which has been lent verb to lend something о The truck has been loaned by the local haulage company.'...over the last few weeks, companies raising new loans from international banks have been forced to pay more, and an unusu"
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.421

> "f a'fued/ noun the person whose life has been covered by a life assurance policylifeboat operation /,laff,but ,pp 'reI((ə)n/ noun actions taken to rescue of a company (especially of a bank) which is in difficultieslife estate /lsterissert/ noun same as life interestlife expectancy /'larf ik,spektans"
> — *Dictionary of Banking and Finance (Bloomsbury, 2015)*, p.416

---

### Step 12: Capm Expected Return

`eq:capm-expected-return`

> Computes the expected return of an individual asset using the Capital Asset Pricing Model (CAPM): E[R_i] = R_f + β_i × (E[R_m] - R_f), where the expected return is a linear function of the asset's systematic risk (beta) and the market risk premium. The equity risk premium (market_return - risk_free_rate) should be positive under standard CAPM theory, reflecting compensation for systematic risk.

**Formula:** CAPM expected return: E[R_i] = R_f + beta_i * (E[R_m] - R_f)

**Use case:** Applied in Equity valuation & asset pricing. Feeds into: security_market_line. CAPM assumes a single-period mean-variance framework, homogeneous investor expectations, no taxes or transaction costs, and that all investors can borrow and lend at the risk-free rate.

**Context:** Computes the expected return of an individual asset using the Capital Asset Pricing Model (CAPM): E[R_i] = R_f + β_i × (E[R_m] - R_f), where the expected return is a linear function of the asset's systematic risk (beta) and the market risk premium.

#### Inputs

**`risk_free_rate`** = `0.0586` — *var:risk-free-rate-2*

Definition: The risk-free rate of return per period, used to compute excess returns for both the asset and the market. Per Fabozzi (Financial Econometrics, eq. 5.2), this is r_ft, the observed return on the risk-free asset. Here it is assumed constant across all periods (scalar).

How used: The risk-free rate of return (R_f), typically proxied by the yield on short-term government securities such as Treasury bills. In the CAPM equation, this is the base return earned for zero systematic risk, and it also serves as the rate at which the equity risk premium is measured.

Type: rate | Unit: None | Source: market_observable
Valid range: [-0.05, 0.2]
Edge range: [-0.02, 0.05]

- IS NOT `not an annualized rate (must match the return period frequency)`: not an annualized rate (must match the return period frequency)
- IS NOT `not the equity risk premium (which is R_m − R_f)`: not the equity risk premium (which is R_m − R_f)
- IS NOT `not a continuously compounded rate (used as simple subtraction)`: not a continuously compounded rate (used as simple subtraction)
- IS NOT `not a time-varying series (a single scalar applied uniformly)`: not a time-varying series (a single scalar applied uniformly)
- IS NOT `not an annualized rate (must match the periodicity of returns)`: not an annualized rate (must match the periodicity of returns)
- IS NOT `not the risk premium`: not the risk premium
- IS NOT `not the discount rate for equity valuation`: not the discount rate for equity valuation
- IS NOT `not the expected return on the market`: not the expected return on the market
- IS NOT `not an annualized risk-free rate (must match the periodicity of the return series)`: not an annualized risk-free rate (must match the periodicity of the return series)
- IS NOT `not a time series of risk-free rates (it is a single scalar applied uniformly to all periods)`: not a time series of risk-free rates (it is a single scalar applied uniformly to all periods)
- IS NOT `not the Treasury yield directly unless converted to the matching period frequency`: not the Treasury yield directly unless converted to the matching period frequency
- IS NOT `not an annualized risk-free rate (must match the periodicity of the return arrays)`: not an annualized risk-free rate (must match the periodicity of the return arrays)
- IS NOT `not a time-varying series of risk-free rates (this implementation uses a single scalar)`: not a time-varying series of risk-free rates (this implementation uses a single scalar)
- IS NOT `not the expected market risk premium E(R_M) - R_f`: not the expected market risk premium E(R_M) - R_f
- IS NOT `not the portfolio's required return`: not the portfolio's required return
- IS NOT `not a factor risk premium (it is the base rate, not compensation for risk)`: not a factor risk premium (it is the base rate, not compensation for risk)
- IS NOT `not the expected market return`: not the expected market return
- IS NOT `not a per-period rate if factor_risk_premia are annualized (must match periodicity)`: not a per-period rate if factor_risk_premia are annualized (must match periodicity)
- IS NOT `not a continuously compounded rate (used additively)`: not a continuously compounded rate (used additively)
- IS NOT `not the cost of equity`: not the cost of equity
- IS NOT `not a factor risk premium`: not a factor risk premium
- IS NOT `not the discount rate for DCF valuation`: not the discount rate for DCF valuation
- IS NOT `not used in the fallback implementation (only used if empyrical is installed)`: not used in the fallback implementation (only used if empyrical is installed)
- IS NOT `not an annualized rate (should match return periodicity)`: not an annualized rate (should match return periodicity)
- IS NOT `not the equity risk premium`: not the equity risk premium
- IS NOT `not used in the fallback numpy implementation`: not used in the fallback numpy implementation
- IS NOT `not the discount rate`: not the discount rate
- IS NOT `not a per-period risk-free rate (it is the total period risk-free return)`: not a per-period risk-free rate (it is the total period risk-free return)
- IS NOT `not an annualized risk-free rate`: not an annualized risk-free rate
- IS NOT `not a continuously compounded rate`: not a continuously compounded rate
- IS NOT `not a spread or premium`: not a spread or premium
- IS NOT `not a per-period risk-free rate (it is the total over the full evaluation horizon)`: not a per-period risk-free rate (it is the total over the full evaluation horizon)
- IS NOT `not the continuously compounded risk-free rate`: not the continuously compounded risk-free rate
- IS NOT `not the excess return itself`: not the excess return itself
- IS NOT `Not the expected market return`: Not the expected market return
- IS NOT `Not the equity risk premium`: Not the equity risk premium
- IS NOT `Not a corporate bond yield`: Not a corporate bond yield
- IS NOT `Not the real risk-free rate (typically nominal unless stated otherwise)`: Not the real risk-free rate (typically nominal unless stated otherwise)
- IS NOT `not the corporate bond yield`: not the corporate bond yield
- IS NOT `not the real risk-free rate unless inflation is zero`: not the real risk-free rate unless inflation is zero
- IS NOT `Not a discretely compounded rate (the implementation uses continuous compounding via exp(-r×t))`: Not a discretely compounded rate (the implementation uses continuous compounding via exp(-r×t))
- IS NOT `Not the hazard rate or default intensity`: Not the hazard rate or default intensity
- IS NOT `Not the CDS spread`: Not the CDS spread
- IS NOT `Not a credit-risky yield`: Not a credit-risky yield
- IS NOT `Not the hazard rate (default intensity)`: Not the hazard rate (default intensity)
- IS NOT `Not a discrete compounding rate (the implementation uses continuous compounding via np.exp)`: Not a discrete compounding rate (the implementation uses continuous compounding via np.exp)
- IS NOT `Not the risky discount rate`: Not the risky discount rate
- IS NOT `not the cost of debt (which includes a credit spread)`: not the cost of debt (which includes a credit spread)
- IS NOT `not the LIBOR/SOFR rate (which contains some credit risk)`: not the LIBOR/SOFR rate (which contains some credit risk)
- IS NOT `Not the cost of debt for the firm (which includes a credit spread)`: Not the cost of debt for the firm (which includes a credit spread)
- IS NOT `Not the LIBOR/SOFR rate (which contains credit risk)`: Not the LIBOR/SOFR rate (which contains credit risk)
- IS NOT `Not the real risk-free rate (unless inflation is zero)`: Not the real risk-free rate (unless inflation is zero)
- IS NOT `Not the MAR (minimum acceptable return) used in the Sortino ratio`: Not the MAR (minimum acceptable return) used in the Sortino ratio
- IS NOT `Not the expected return of the portfolio`: Not the expected return of the portfolio
- IS NOT `Not a spread or premium`: Not a spread or premium
- IS NOT `Not continuously compounded unless expected_returns are also continuously compounded`: Not continuously compounded unless expected_returns are also continuously compounded
- IS NOT `not the minimum acceptable return (MAR) in the Sortino ratio`: not the minimum acceptable return (MAR) in the Sortino ratio
- IS NOT `not the benchmark return`: not the benchmark return
- IS NOT `not the expected portfolio return`: not the expected portfolio return
- IS NOT `not a spread or excess return`: not a spread or excess return
- IS NOT `not an annualized rate when returns are sub-annual (must match return frequency)`: not an annualized rate when returns are sub-annual (must match return frequency)
- IS NOT `not a continuously compounded rate (used in simple arithmetic here)`: not a continuously compounded rate (used in simple arithmetic here)
- IS NOT `not the hurdle rate or MAR`: not the hurdle rate or MAR
- IS NOT `not an annualized rate unless returns are annual`: not an annualized rate unless returns are annual
- IS NOT `Not the expected market return E[Rm]`: Not the expected market return E[Rm]
- IS NOT `Not a corporate bond yield (which includes credit risk)`: Not a corporate bond yield (which includes credit risk)
- IS NOT `Not the real risk-free rate (this is typically nominal unless specified)`: Not the real risk-free rate (this is typically nominal unless specified)
- IS NOT `not the LIBOR/SOFR rate (though sometimes used as a proxy)`: not the LIBOR/SOFR rate (though sometimes used as a proxy)
- IS NOT `not the real risk-free rate (unless inflation is zero)`: not the real risk-free rate (unless inflation is zero)
- IS NOT `not the hurdle rate or MAR used in the Sortino ratio`: not the hurdle rate or MAR used in the Sortino ratio
- IS NOT `not an annualized rate (must match return frequency)`: not an annualized rate (must match return frequency)
- IS NOT `not the hurdle rate for the Sortino ratio`: not the hurdle rate for the Sortino ratio
- IS NOT `not the credit spread (which is the output of this function)`: not the credit spread (which is the output of this function)
- IS NOT `not the yield to maturity of the corporate bond`: not the yield to maturity of the corporate bond
- IS NOT `not a discretely compounded rate`: not a discretely compounded rate
- IS NOT `not the LIBOR/SOFR rate (though sometimes used as proxy)`: not the LIBOR/SOFR rate (though sometimes used as proxy)
- IS NOT `not the credit spread (which is what this function computes)`: not the credit spread (which is what this function computes)
- IS NOT `not the yield to maturity of the risky bond`: not the yield to maturity of the risky bond
- IS NOT `not a discrete compounding rate (the formula uses continuous compounding via e^{-rT})`: not a discrete compounding rate (the formula uses continuous compounding via e^{-rT})
- IS NOT `not the hazard rate or default intensity`: not the hazard rate or default intensity
- IS NOT `not the hurdle rate for a fund`: not the hurdle rate for a fund
- IS NOT `not a continuously compounded rate (it is used as a simple rate in the Sharpe ratio)`: not a continuously compounded rate (it is used as a simple rate in the Sharpe ratio)
- IS NOT `not the lending rate if different from borrowing rate`: not the lending rate if different from borrowing rate
- IS NOT `not the portfolio expected return`: not the portfolio expected return
- IS NOT `not the hurdle rate for performance fees`: not the hurdle rate for performance fees
- IS NOT `not the discount rate in DCF valuation`: not the discount rate in DCF valuation
- IS NOT `not the MAR or hurdle rate`: not the MAR or hurdle rate
- IS NOT `not used in the beta computation in this implementation`: not used in the beta computation in this implementation
- IS NOT `not an annualized rate if returns are sub-annual (despite docstring)`: not an annualized rate if returns are sub-annual (despite docstring)
- IS NOT `not the hurdle rate`: not the hurdle rate
- IS NOT `not an annualized risk-free rate (must match the return series periodicity)`: not an annualized risk-free rate (must match the return series periodicity)
- IS NOT `not a time-varying series of risk-free rates (it is a single constant scalar)`: not a time-varying series of risk-free rates (it is a single constant scalar)
- IS NOT `not a time-varying series of risk-free rates`: not a time-varying series of risk-free rates
- IS NOT `not the market risk premium`: not the market risk premium
- IS NOT `not the portfolio's hurdle rate`: not the portfolio's hurdle rate
- RAG: "to its assets (cash deposits and gold, for example, have no risk, while loans to Third World countries have a high risk)risk capital /rrsk kæpIt(θ))/ noun same as venture capitalrisk-free/ rIsk 'fri:/" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.620

**`beta`** = `2.58` — *var:x*

Definition: The systematic risk coefficient (beta) of the individual asset relative to the market portfolio, defined as Cov(R_i, R_m) / Var(R_m). It measures the asset's sensitivity to market-wide movements. This is the same beta used in the Security Market Line function.

How used: The systematic risk coefficient (beta) of the individual asset relative to the market portfolio, defined as Cov(R_i, R_m) / Var(R_m). It measures the asset's sensitivity to market-wide movements. This is the same beta used in the Security Market Line function.

Type: ratio | Unit: None | Source: derived_from_model
Valid range: [-1, 4]
Edge range: [-2, 5]

- IS NOT `Not total risk or standard deviation of the asset's returns`: Not total risk or standard deviation of the asset's returns
- IS NOT `Not the correlation between the asset and the market (beta = correlation × σi/σm)`: Not the correlation between the asset and the market (beta = correlation × σi/σm)
- IS NOT `Not alpha (which is the deviation from the CAPM-predicted return)`: Not alpha (which is the deviation from the CAPM-predicted return)
- IS NOT `Not the asset's weight in a portfolio`: Not the asset's weight in a portfolio
- IS NOT `not the total risk (standard deviation) of the asset`: not the total risk (standard deviation) of the asset
- IS NOT `not the correlation between the asset and the market`: not the correlation between the asset and the market
- IS NOT `not the asset's alpha`: not the asset's alpha
- IS NOT `not the portfolio beta (unless the asset is a portfolio)`: not the portfolio beta (unless the asset is a portfolio)
- IS NOT `not asset beta (unlevered beta, which strips out financial leverage effects)`: not asset beta (unlevered beta, which strips out financial leverage effects)
- IS NOT `not debt beta`: not debt beta
- IS NOT `not total risk (standard deviation of returns)`: not total risk (standard deviation of returns)
- IS NOT `not the Sharpe ratio`: not the Sharpe ratio
- IS NOT `not the correlation coefficient with the market`: not the correlation coefficient with the market
- IS NOT `Not asset beta (unlevered beta, which strips out financial leverage effects)`: Not asset beta (unlevered beta, which strips out financial leverage effects)
- IS NOT `Not the beta of debt`: Not the beta of debt
- IS NOT `Not the accounting beta (derived from accounting earnings rather than market returns)`: Not the accounting beta (derived from accounting earnings rather than market returns)
- IS NOT `Not the downside beta (which only considers negative market returns)`: Not the downside beta (which only considers negative market returns)
- IS NOT `not the ARCH coefficient alpha`: not the ARCH coefficient alpha
- IS NOT `not the decay factor lambda in EWMA/RiskMetrics`: not the decay factor lambda in EWMA/RiskMetrics
- IS NOT `not the beta from CAPM`: not the beta from CAPM
- IS NOT `not the asymmetric leverage coefficient gamma`: not the asymmetric leverage coefficient gamma
- IS NOT `not the ARCH coefficient α (which weights the squared innovation)`: not the ARCH coefficient α (which weights the squared innovation)
- IS NOT `not the decay factor λ in RiskMetrics EWMA`: not the decay factor λ in RiskMetrics EWMA
- IS NOT `not the intercept ω`: not the intercept ω
- IS NOT `not a regression beta/market sensitivity`: not a regression beta/market sensitivity
- IS NOT `not the level smoothing parameter alpha`: not the level smoothing parameter alpha
- IS NOT `not a regression coefficient beta`: not a regression coefficient beta
- IS NOT `not the seasonal smoothing parameter`: not the seasonal smoothing parameter
- IS NOT `Not the level smoothing parameter alpha`: Not the level smoothing parameter alpha
- IS NOT `Not a regression coefficient beta in a linear model`: Not a regression coefficient beta in a linear model
- IS NOT `Not the GARCH beta parameter for conditional variance persistence`: Not the GARCH beta parameter for conditional variance persistence
- IS NOT `not the probability of default itself (beta is in log-odds space)`: not the probability of default itself (beta is in log-odds space)
- IS NOT `not the feature values (those are in X)`: not the feature values (those are in X)
- IS NOT `not OLS regression coefficients (logistic regression uses maximum likelihood estimation)`: not OLS regression coefficients (logistic regression uses maximum likelihood estimation)
- IS NOT `not the odds ratio (which is exp(beta_j) for each coefficient)`: not the odds ratio (which is exp(beta_j) for each coefficient)
- IS NOT `the intercept alone (beta includes all coefficients; an intercept may be embedded in X as a column of ones)`: the intercept alone (beta includes all coefficients; an intercept may be embedded in X as a column of ones)
- IS NOT `the feature values X (which are the data, not the model parameters)`: the feature values X (which are the data, not the model parameters)
- IS NOT `odds ratios (which are exp(β_j), not β_j itself)`: odds ratios (which are exp(β_j), not β_j itself)
- IS NOT `linear regression coefficients (logistic regression uses a different link function)`: linear regression coefficients (logistic regression uses a different link function)
- IS NOT `not logit coefficients (which use the logistic CDF instead of normal CDF)`: not logit coefficients (which use the logistic CDF instead of normal CDF)
- IS NOT `not OLS regression coefficients (probit uses MLE, not least squares)`: not OLS regression coefficients (probit uses MLE, not least squares)
- IS NOT `not the feature matrix X`: not the feature matrix X
- IS NOT `not marginal effects at the mean (which require additional scaling by φ(β'x̄))`: not marginal effects at the mean (which require additional scaling by φ(β'x̄))
- IS NOT `not logit coefficients (which use the logistic CDF instead of the normal CDF)`: not logit coefficients (which use the logistic CDF instead of the normal CDF)
- IS NOT `not OLS regression coefficients`: not OLS regression coefficients
- IS NOT `not marginal effects (which require scaling by φ(X·β))`: not marginal effects (which require scaling by φ(X·β))
- IS NOT `not the correlation rho`: not the correlation rho
- IS NOT `not a regression beta`: not a regression beta
- IS NOT `not the CAPM beta`: not the CAPM beta
- IS NOT `not the correlation parameter ρ`: not the correlation parameter ρ
- IS NOT `not the vol-of-vol ν`: not the vol-of-vol ν
- IS NOT `not the alpha parameter`: not the alpha parameter
- IS NOT `Not total risk (standard deviation of returns)`: Not total risk (standard deviation of returns)
- IS NOT `Not the correlation coefficient between the security and the market`: Not the correlation coefficient between the security and the market
- IS NOT `Not the Treynor ratio or any risk-adjusted return measure`: Not the Treynor ratio or any risk-adjusted return measure
- IS NOT `Not downside beta or conditional beta`: Not downside beta or conditional beta
- IS NOT `not the correlation coefficient between the security and the market`: not the correlation coefficient between the security and the market
- IS NOT `not the R-squared of a regression`: not the R-squared of a regression
- IS NOT `not the Treynor ratio`: not the Treynor ratio
- CONFUSABLE WITH `var:current-state-vector`: β and current state vector appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:annualized-volatility`: β and annualized volatility appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:covariance-matrix`: β and covariance matrix appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:excess-kurtosis`: β and excess kurtosis appear as outputs of equations that share inputs
- CONFUSABLE WITH `var:maximum-drawdown`: β and maximum drawdown appear as outputs of equations that share inputs
- RAG: "I bet you f25 the dollar will rise against the pound.beta /'bi:te/ noun a measurement of the return on investment in a stock compared against a one percentage point return on the stock market in general: it shows the volatility in the price of the share compared to the FTSE All-Share Indexbeta share" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.78

**`market_return`** = `0.0671` — *var:expected-market-return*

Definition: The expected return on the market portfolio E[R_m]. This is the same conceptual quantity as 'expected_market_return' in the security_market_line function. Combined with the risk-free rate, it defines the equity risk premium (market_return - risk_free_rate) that compensates investors for bearing systematic risk.

How used: The expected return on the market portfolio E[R_m]. This is the same conceptual quantity as 'expected_market_return' in the security_market_line function. Combined with the risk-free rate, it defines the equity risk premium (market_return - risk_free_rate) that compensates investors for bearing systematic risk.

Type: rate | Unit: None | Source: assumed
Valid range: [0, 0.3]
Edge range: [-0.3, 0.5]

- IS NOT `Not the equity risk premium (ERP) itself (which is E[Rm] - Rf)`: Not the equity risk premium (ERP) itself (which is E[Rm] - Rf)
- IS NOT `Not the risk-free rate`: Not the risk-free rate
- IS NOT `Not the realized historical market return (though historical data may inform the estimate)`: Not the realized historical market return (though historical data may inform the estimate)
- IS NOT `Not the return on a specific sector index`: Not the return on a specific sector index
- IS NOT `not the realized historical market return (though often estimated from it)`: not the realized historical market return (though often estimated from it)
- IS NOT `not the risk-free rate`: not the risk-free rate
- IS NOT `not the equity risk premium alone`: not the equity risk premium alone
- IS NOT `not the return on a specific stock`: not the return on a specific stock
- IS NOT `not the equity risk premium (which is E[R_m] − R_f)`: not the equity risk premium (which is E[R_m] − R_f)
- IS NOT `not the realized/historical market return (though historical averages may be used as estimates)`: not the realized/historical market return (though historical averages may be used as estimates)
- IS NOT `not the market excess return`: not the market excess return
- IS NOT `Not the realized/historical market return (which is backward-looking)`: Not the realized/historical market return (which is backward-looking)
- IS NOT `Not the equity risk premium itself (which is market_return minus risk_free_rate)`: Not the equity risk premium itself (which is market_return minus risk_free_rate)
- IS NOT `Not the required return on a specific stock`: Not the required return on a specific stock
- RAG: ":ıt kepıtelatzzeii@enn noun the total market value of a company, calculated by multiplying the price of its shares on the stock exchange by the number of shares outstanding о company with a flm capita" — Dictionary of Banking and Finance (Bloomsbury, 2015), p.440

#### Output

**Result:** `0.08053000000000002`
  CAPM expected return: E[R_i] = R_f + beta_i * (E[R_m] - R_f)

#### Implicit Constraints (4)

12. **[NEVER_STATED | soft]** The equity risk premium (market_return - risk_free_rate) should be positive under standard CAPM theory, reflecting compensation for systematic risk.
12. **[NEVER_STATED | soft]** CAPM assumes a single-period mean-variance framework, homogeneous investor expectations, no taxes or transaction costs, and that all investors can borrow and lend at the risk-free rate.
12. **[NEVER_STATED | hard]** The beta must be estimated relative to the same market portfolio whose expected return is used as market_return. Using beta estimated against one benchmark and market_return from another introduces inconsistency.
12. **[NEVER_STATED | hard]** This function is mathematically identical to security_market_line. The distinction is semantic: CAPM expected return focuses on computing a single asset's required return, while SML emphasizes the graphical relationship across all assets.

#### Edge Cases (4)

- **When beta = 0, the expected return equals the risk-free rate.**
  Visibility: implicit | D_C: 0.4
- **When beta = 1, the expected return equals the expected market return.**
  Visibility: implicit | D_C: 0.4
- **Negative beta produces an expected return below the risk-free rate, reflecting the asset's role as a hedge against market downturns.**
  Visibility: implicit | D_C: 0.4
- **If market_return equals risk_free_rate, the expected return equals the risk-free rate regardless of beta (zero equity risk premium).**
  Visibility: implicit | D_C: 0.4

#### Overlays (1)

- This function is mathematically identical to security_market_line. The distinction is semantic: CAPM expected return focuses on computing a single asset's required return, while SML emphasizes the graphical relationship across all assets.
  Type: convention | Binding: hard | Verification: llm_judge
  Judge: *Did the agent correctly apply: This function is mathematically identical to security_market_line. The distinction is semantic: CAPM expected return focuses on computing a single asset's required return, while SML emphasizes the gra?*

#### Reasoning Trace (5 steps)

**[precondition]** `rs:capm_expected_return:01`

Identify required inputs: risk_free_rate, beta, market_return.
Action: gather_inputs
Refs: `var:risk-free-rate-2`, `var:x`, `var:expected-market-return`

**[applicability_check]** `rs:capm_expected_return:02`

Verify the following constraints before computing:
- The equity risk premium (market_return - risk_free_rate) should be positive under standard CAPM theory, reflecting compensation for systematic risk.
- CAPM assumes a single-period mean-variance framework, homogeneous investor expectations, no taxes or transaction costs, and that all investors can borrow and lend at the risk-free rate.
- The beta must be estimated relative to the same market portfolio whose expected return is used as market_return. Using beta estimated against one benchmark and market_return from another introduces inconsistency.
- This function is mathematically identical to security_market_line. The distinction is semantic: CAPM expected return focuses on computing a single asset's required return, while SML emphasizes the graphical relationship across all assets.
Action: check_constraints

**[computation]** `rs:capm_expected_return:03`

Apply the formula: CAPM expected return: E[R_i] = R_f + beta_i * (E[R_m] - R_f).
Action: compute
Refs: `var:capm-expected-return`

**[validation]** `rs:capm_expected_return:04`

Validate the result against the following edge cases:
- When beta = 0, the expected return equals the risk-free rate.
- When beta = 1, the expected return equals the expected market return.
- Negative beta produces an expected return below the risk-free rate, reflecting the asset's role as a hedge against market downturns.
- If market_return equals risk_free_rate, the expected return equals the risk-free rate regardless of beta (zero equity risk premium).
Action: validate

**[decision]** `rs:capm_expected_return:05`

Return the computed result: CAPM expected return: E[R_i] = R_f + beta_i * (E[R_m] - R_f).
Action: return
Refs: `var:capm-expected-return`

#### Test Vectors (3)

- `risk_free_rate=0.1263, beta=3.39, market_return=0.1199` → **0.104604** base case with typical values
- `risk_free_rate=0.1882, beta=1.04, market_return=0.2692` → **0.27244** variation with different seed
- `risk_free_rate=0.0583, beta=3.06, market_return=0.2897` → **0.766384** variation 2

#### Textbook References (3)

> "the CAPM, the expected return on a security should be:Rs Bs[Rm r]where Rs is the expected return on the asset S and Rm is the expected return on the market portfolio."
> — *Exotic Derivatives and Risk*, p.96

> "and risk, given by the beta of an asset.5.1."
> — *Exotic Derivatives and Risk*, p.49

> "given by:NX +i R;where xai correspond to the weights invested in the market portfolio."
> — *Exotic Derivatives and Risk*, p.50

---

## Hidden Constraints (50)

1. The equity risk premium (market_return - risk_free_rate) should be positive under standard CAPM assumptions, reflecting compensation for bearing systematic risk.

2. CAPM assumes investors are mean-variance optimizers, markets are frictionless, and all investors have homogeneous expectations. The single-factor model captures only systematic (non-diversifiable) risk.

3. All rates (risk_free_rate, market_return, and the resulting cost of equity) must be expressed in the same compounding convention and time period (typically annual, nominal).

4. Beta should be estimated from a sufficiently long time series of returns (typically 2-5 years of monthly data or 1 year of weekly data) against the appropriate market index.

5. The equity risk premium (expected_market_return - risk_free_rate) should be positive under standard CAPM assumptions, as investors require compensation for bearing systematic risk.

6. The SML equation is identical to the CAPM equation. The distinction is conceptual: the SML is the graphical plot of E[R] vs. beta for all securities, and any security not on the line has a non-zero alpha (mispricing).

7. CAPM/SML assumes mean-variance efficient markets, homogeneous expectations, no taxes or transaction costs, and that all investors can borrow/lend at the risk-free rate.

8. Beta must be estimated relative to the same market portfolio whose expected return is used as expected_market_return. Mismatched benchmarks invalidate the SML relationship.

9. Total firm value V = E + D must be strictly positive (V > 0) to avoid division by zero in the weight calculations E/V and D/V.

10. The capital structure weights E/V and D/V must sum to 1.0, which is guaranteed by the formula since V = E + D.

11. The WACC formula assumes that the capital structure weights are based on market values of debt and equity, not book values, consistent with standard corporate finance practice (e.g., as taught in CFA curriculum and Brealey-Myers).

12. The tax shield is computed using the simple Modigliani-Miller with taxes approach: the after-tax cost of debt is R_d × (1−T). This assumes the firm has sufficient taxable income to fully utilize the interest tax deduction.

13. This two-component WACC formula considers only common equity and debt. It does not explicitly account for preferred stock as a separate financing source. If preferred stock exists, it should either be included in debt or equity, or a three-component WACC formula should be used instead.

14. The formula assumes a stable target capital structure. If the firm's capital structure is expected to change significantly over time, a time-varying WACC or APV (Adjusted Present Value) approach may be more appropriate.

15. The cost of equity (R_e) should be consistent with the firm's leverage level. As per the Hamada equation or Modigliani-Miller Proposition II, the cost of equity increases with leverage (D/E ratio). Therefore, cost_of_equity, debt_value, and equity_value are jointly determined.

16. WACC should exceed the long-term growth rate when used as a discount rate in a Gordon Growth terminal value calculation; otherwise the terminal value formula produces a negative or infinite result.

17. Beta is computed as Cov(excess_r, excess_m)[sample] / Var(excess_m)[sample with ddof=1]. Note np.cov uses ddof=1 by default but np.var is called with ddof=1 explicitly, so both use N-1 denominator. This is the OLS slope of the characteristic line regression.

18. Despite the docstring claiming 'Annualized Jensen's alpha', the implementation returns per-period alpha (mean excess return minus beta times mean excess market return) with no annualization factor applied.

19. Jensen's alpha is meaningful only for diversified portfolios per Jensen (1968). For undiversified portfolios or hedge funds, the measure may be misleading because idiosyncratic risk is not captured.

20. Assumes the CAPM single-factor model is the correct asset pricing model. If additional factors (size, value, momentum) are priced, Jensen's alpha will capture those exposures as apparent outperformance or underperformance.

21. The risk-free rate must be expressed in the same periodicity as the return observations. A mismatch (e.g., annual rate with monthly returns) will produce incorrect excess returns.

22. EVA > 0 indicates the firm earns more than its cost of capital (value creation); EVA < 0 indicates value destruction. EVA = 0 means the firm earns exactly its cost of capital.

23. NOPAT and invested_capital should be computed using consistent accounting adjustments (e.g., capitalizing operating leases, adjusting for goodwill amortization) as prescribed by Stern Stewart's EVA methodology.

24. WACC and NOPAT must be on the same time basis (e.g., both annual). If NOPAT is for a quarter, WACC should be the quarterly rate or invested_capital should be adjusted accordingly.

25. WACC must be strictly greater than growth_rate (WACC > g) for the Gordon growth formula to produce a finite, positive terminal value. This is the convergence condition for the growing perpetuity.

26. The perpetual growth rate g should not exceed the long-term nominal GDP growth rate of the economy in which the firm operates. Per the Encyclopedia of Financial Models: 'Firms cannot grow faster than the overall economy forever. Growth must slow down at some point in the future to a more sustainable average rate.'

27. fcf_next should represent a normalized, sustainable free cash flow level. If the firm is still in a high-growth or transitional phase, the Gordon growth model should not be applied until the firm has reached steady state.

28. fcf_next is typically computed as FCF_n × (1 + g), where FCF_n is the last explicit forecast year's free cash flow. The textbook example computes terminal value as $49 × (1 + 0.05) / (0.1084 - 0.05) = $880.99 million.

29. The appraisal ratio is undefined when residual_risk = 0, which would imply the portfolio's returns are perfectly explained by the benchmark/factors (R² = 1).

30. In the Treynor-Black model, the appraisal ratio squared determines the improvement in the Sharpe ratio of the optimal portfolio: SR²_optimal = SR²_benchmark + AR². Higher appraisal ratios indicate more attractive active positions.

31. Alpha and residual risk must be measured over the same time horizon and frequency (e.g., both annualized) for the ratio to be meaningful.

32. APV = NPV_unlevered + PV_financing_effects. This is a direct application of the value additivity principle from Modigliani-Miller.

33. The APV approach is most appropriate when the firm's capital structure is expected to change over time, making WACC-based valuation problematic because WACC assumes a constant debt-to-equity ratio.

34. The unlevered NPV must be discounted at the unlevered cost of equity (r_U), not the WACC, to avoid double-counting the tax shield benefit.

35. EAA = NPV × r / [1 - (1+r)^{-n}]. This is the inverse of the present value of an ordinary annuity formula: NPV = EAA × [1 - (1+r)^{-n}] / r. The denominator is the present value annuity factor from the Encyclopedia of Financial Models (Equation 11).

36. The EAA method assumes that projects can be replicated indefinitely at the same NPV and cost of capital. It is valid for comparing mutually exclusive projects with unequal lives only under this replication assumption.

37. Cash flows are assumed to occur at the end of each period (ordinary annuity convention). If cash flows occur at the beginning, an annuity-due adjustment would be needed.

38. The discount rate used in the EAA calculation must be the same rate used to compute the input NPV. Using different rates would produce an inconsistent annuity equivalent.

39. The rate must be strictly positive and n must be a positive integer for the annuity factor [1 - (1+r)^{-n}] / r to be well-defined and positive.

40. PI = PV_future_cash_flows / initial_investment. Equivalently, PI = 1 + NPV / initial_investment. A PI > 1 implies NPV > 0.

41. The accept/reject rule is: accept if PI > 1.0 (positive NPV), reject if PI < 1.0 (negative NPV). PI = 1.0 means the project breaks even on an NPV basis.

42. PI is most useful for ranking independent projects under capital rationing. For mutually exclusive projects of different scale, NPV is the preferred criterion.

43. An LLCR below 1.0 indicates the project's discounted future cash flows are insufficient to repay the outstanding debt, signaling potential default risk. Project finance lenders typically require LLCR of at least 1.2x-1.5x as a covenant threshold.

44. The LLCR is specific to project finance and infrastructure lending where cash flows are ring-fenced to the project entity. It differs from the DSCR (Debt Service Coverage Ratio) which measures single-period coverage, whereas LLCR measures cumulative coverage over the remaining loan life.

45. The discount rate used to compute npv_cashflows should be consistent with the cost of debt or the loan rate, as the LLCR measures the project's ability to repay debt at its contractual cost.

46. outstanding_debt must be strictly positive for a meaningful ratio.

47. The equity risk premium (market_return - risk_free_rate) should be positive under standard CAPM theory, reflecting compensation for systematic risk.

48. CAPM assumes a single-period mean-variance framework, homogeneous investor expectations, no taxes or transaction costs, and that all investors can borrow and lend at the risk-free rate.

49. The beta must be estimated relative to the same market portfolio whose expected return is used as market_return. Using beta estimated against one benchmark and market_return from another introduces inconsistency.

50. This function is mathematically identical to security_market_line. The distinction is semantic: CAPM expected return focuses on computing a single asset's required return, while SML emphasizes the graphical relationship across all assets.

## Exhibits (5)

### Exhibit A — Modeling Assumptions & Key Inputs

Type: assumptions_memo | Embedded: 4 values | Noise: 5 distractors
Notes: Currency: EUR; Period: For the year ended Dec 31, 2023

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                 Modeling Assumptions & Key Inputs                  │
│                    Vanguard Capital Partners LP                    │
│                  For the year ended Dec 31, 2023                   │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤

  Parameter                                                  Value
  ─────────────────────────────────────────────  ──────────────────
  E[R_m]                                                    12.70%
  Expected Market Return                                     6.71%
  perpetual growth rate                                     14.03%
  zero-coupon yield                                         19.62%

  Working Capital % of Revenue                               1.78%
  Debt/Equity Target                                        €10.2M
  Tax Shield Assumption                                     €29.2M
  Marginal Tax Rate                                         10.27%
  Country Risk Premium                                       €8.1M

  Source: Vanguard Capital Partners LP internal modeling, For the year ended Dec 31, 2023

└────────────────────────────────────────────────────────────────────┘

```

### Exhibit B — Financial Statements (Audited)

Type: financial_statement | Embedded: 13 values | Noise: 5 distractors
Notes: Currency: EUR; Period: For the year ended Dec 31, 2023

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                   Financial Statements (Audited)                   │
│                    Vanguard Capital Partners LP                    │
│                  For the year ended Dec 31, 2023                   │
│                        Prepared under GAAP                         │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤

  Item                                                      Amount
  ─────────────────────────────────────────────  ──────────────────
  FCF_{n+1}                                                  €4.8M
  insurance term                                                44
  Jensen's alpha                                             2.50%
  NOPAT                                                      €6.8M
  NPV                                                        €7.6M
  NPV of Cash Flows Available for Debt Service           €1,625.12
  NPV_unlevered                                              €4.7M
  PV of financing side effects                               €5.2M
  PV of future cash flows                                    €5.8M
  R_e                                                       46.84%
  residual risk                                             44.58%
  Total invested capital                                     €7.2M
  β                                                         2.5800
  Current State Vector                                      2.8671
    Note: β and current state vector appear as outputs of equations that share inputs

  Accrued Liabilities                                       €43.3M
  Goodwill & Intangible Assets                              €17.8M
  Minority Interest                                         €31.5M
  Deferred Tax Liability                                     €7.1M

  The accompanying notes are an integral part of these statements.
  Auditor: KPMG LLP

└────────────────────────────────────────────────────────────────────┘

```

### Exhibit C — Market Data Summary

Type: market_data | Embedded: 6 values | Noise: 3 distractors
Notes: Currency: EUR; Period: For the year ended Dec 31, 2023

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                        Market Data Summary                         │
│                    Vanguard Capital Partners LP                    │
│                  For the year ended Dec 31, 2023                   │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤

  Metric                                                     Value
  ─────────────────────────────────────────────  ──────────────────
  factor returns                                             6.60%
  log returns                                               11.35%
  market value of debt                                       €4.2M
  market value of equity                                 €5,652.03
  pre-tax cost of debt                                      27.02%
  Risk-Free Rate                                             5.86%

  P/E (TTM)                                                 €22.7M
  52-Week High                                              €15.1M
  52-Week Low                                               €13.5M

  Source: S&P Capital IQ
  Data as of close, 2023.

└────────────────────────────────────────────────────────────────────┘

```

### Exhibit D — Regulatory Filing Extract

Type: regulatory_filing | Embedded: 1 values | Noise: 4 distractors
Notes: Currency: EUR; Period: For the year ended Dec 31, 2023

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                     Regulatory Filing Extract                      │
│                    Vanguard Capital Partners LP                    │
│                  For the year ended Dec 31, 2023                   │
│                        Filed in Switzerland                        │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤

  Parameter                                                  Value
  ─────────────────────────────────────────────  ──────────────────
  corporate tax rate                                        26.10%

  Pension Obligation                                        €26.7M
  Accumulated Other Comprehensive Income                    €15.8M
  Goodwill & Intangible Assets                              €34.0M
  Treasury Stock                                             €7.0M

  Source: Vanguard Capital Partners LP internal modeling, For the year ended Dec 31, 2023

└────────────────────────────────────────────────────────────────────┘

```

### Exhibit E — Transaction Term Sheet

Type: term_sheet | Embedded: 2 values | Noise: 4 distractors
Notes: Currency: EUR; Period: For the year ended Dec 31, 2023

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                       Transaction Term Sheet                       │
│                    Vanguard Capital Partners LP                    │
│                  For the year ended Dec 31, 2023                   │
│                                                                    │
├────────────────────────────────────────────────────────────────────┤

  Term                                                      Detail
  ─────────────────────────────────────────────  ──────────────────
  initial investment                                         €7.1M
  Outstanding Debt Balance                                   €6.5M

  Financial Covenants                                 See Appendix
  Prepayment Premium                                        €49.7M
  Security Package                                        Standard
  Facility Size                                             €44.8M

  This term sheet is indicative only and does not constitute a binding offer.
  Arranging Bank: Citi

└────────────────────────────────────────────────────────────────────┘

```

## Rubric (160 items)

### FORMULA (62)

- **gt_001** [stated] D_C=1.0 — Correct numeric output for Cost Of Equity Capm
- **ic_002** [never_stated] D_C=0.15 — The equity risk premium (market_return - risk_free_rate) should be positive under standard CAPM assumptions, reflecting compensation for bearing systematic risk.
- **ic_003** [never_stated] D_C=0.15 — CAPM assumes investors are mean-variance optimizers, markets are frictionless, and all investors have homogeneous expectations. The single-factor model captures only systematic (non-diversifiable) risk.
- **ic_004** [never_stated] D_C=0.3 — All rates (risk_free_rate, market_return, and the resulting cost of equity) must be expressed in the same compounding convention and time period (typically annual, nominal).
- **ic_005** [never_stated] D_C=0.15 — Beta should be estimated from a sufficiently long time series of returns (typically 2-5 years of monthly data or 1 year of weekly data) against the appropriate market index.
- **gt_011** [stated] D_C=1.0 — Correct numeric output for Security Market Line
- **ic_012** [never_stated] D_C=0.15 — The equity risk premium (expected_market_return - risk_free_rate) should be positive under standard CAPM assumptions, as investors require compensation for bearing systematic risk.
- **ic_013** [never_stated] D_C=0.3 — The SML equation is identical to the CAPM equation. The distinction is conceptual: the SML is the graphical plot of E[R] vs. beta for all securities, and any security not on the line has a non-zero alpha (mispricing).
- **ic_014** [never_stated] D_C=0.15 — CAPM/SML assumes mean-variance efficient markets, homogeneous expectations, no taxes or transaction costs, and that all investors can borrow/lend at the risk-free rate.
- **ic_015** [never_stated] D_C=0.3 — Beta must be estimated relative to the same market portfolio whose expected return is used as expected_market_return. Mismatched benchmarks invalidate the SML relationship.
- **gt_021** [stated] D_C=1.0 — Correct numeric output for Weighted Average Cost Of Capital Wacc
- **ic_022** [never_stated] D_C=0.3 — Total firm value V = E + D must be strictly positive (V > 0) to avoid division by zero in the weight calculations E/V and D/V.
- **ic_023** [never_stated] D_C=0.3 — The capital structure weights E/V and D/V must sum to 1.0, which is guaranteed by the formula since V = E + D.
- **ic_024** [never_stated] D_C=0.15 — The WACC formula assumes that the capital structure weights are based on market values of debt and equity, not book values, consistent with standard corporate finance practice (e.g., as taught in CFA curriculum and Brealey-Myers).
- **ic_025** [never_stated] D_C=0.15 — The tax shield is computed using the simple Modigliani-Miller with taxes approach: the after-tax cost of debt is R_d × (1−T). This assumes the firm has sufficient taxable income to fully utilize the interest tax deduction.
- **ic_026** [never_stated] D_C=0.15 — This two-component WACC formula considers only common equity and debt. It does not explicitly account for preferred stock as a separate financing source. If preferred stock exists, it should either be included in debt or equity, or a three-component WACC formula should be used instead.
- **ic_027** [never_stated] D_C=0.15 — The formula assumes a stable target capital structure. If the firm's capital structure is expected to change significantly over time, a time-varying WACC or APV (Adjusted Present Value) approach may be more appropriate.
- **ic_028** [never_stated] D_C=0.15 — The cost of equity (R_e) should be consistent with the firm's leverage level. As per the Hamada equation or Modigliani-Miller Proposition II, the cost of equity increases with leverage (D/E ratio). Therefore, cost_of_equity, debt_value, and equity_value are jointly determined.
- **ic_029** [never_stated] D_C=0.15 — WACC should exceed the long-term growth rate when used as a discount rate in a Gordon Growth terminal value calculation; otherwise the terminal value formula produces a negative or infinite result.
- **gt_039** [stated] D_C=1.0 — Correct numeric output for Alpha
- **ic_040** [never_stated] D_C=0.3 — Beta is computed as Cov(excess_r, excess_m)[sample] / Var(excess_m)[sample with ddof=1]. Note np.cov uses ddof=1 by default but np.var is called with ddof=1 explicitly, so both use N-1 denominator. This is the OLS slope of the characteristic line regression.
- **ic_041** [never_stated] D_C=0.3 — Despite the docstring claiming 'Annualized Jensen's alpha', the implementation returns per-period alpha (mean excess return minus beta times mean excess market return) with no annualization factor applied.
- **ic_042** [never_stated] D_C=0.15 — Jensen's alpha is meaningful only for diversified portfolios per Jensen (1968). For undiversified portfolios or hedge funds, the measure may be misleading because idiosyncratic risk is not captured.
- **ic_043** [never_stated] D_C=0.15 — Assumes the CAPM single-factor model is the correct asset pricing model. If additional factors (size, value, momentum) are priced, Jensen's alpha will capture those exposures as apparent outperformance or underperformance.
- **ic_044** [never_stated] D_C=0.3 — The risk-free rate must be expressed in the same periodicity as the return observations. A mismatch (e.g., annual rate with monthly returns) will produce incorrect excess returns.
- **gt_051** [stated] D_C=1.0 — Correct numeric output for Economic Value Added Eva
- **ic_052** [never_stated] D_C=0.15 — EVA > 0 indicates the firm earns more than its cost of capital (value creation); EVA < 0 indicates value destruction. EVA = 0 means the firm earns exactly its cost of capital.
- **ic_053** [never_stated] D_C=0.15 — NOPAT and invested_capital should be computed using consistent accounting adjustments (e.g., capitalizing operating leases, adjusting for goodwill amortization) as prescribed by Stern Stewart's EVA methodology.
- **ic_054** [never_stated] D_C=0.3 — WACC and NOPAT must be on the same time basis (e.g., both annual). If NOPAT is for a quarter, WACC should be the quarterly rate or invested_capital should be adjusted accordingly.
- **gt_061** [stated] D_C=1.0 — Correct numeric output for Terminal Value Gordon Growth
- **ic_062** [never_stated] D_C=0.3 — WACC must be strictly greater than growth_rate (WACC > g) for the Gordon growth formula to produce a finite, positive terminal value. This is the convergence condition for the growing perpetuity.
- **ic_063** [never_stated] D_C=0.15 — The perpetual growth rate g should not exceed the long-term nominal GDP growth rate of the economy in which the firm operates. Per the Encyclopedia of Financial Models: 'Firms cannot grow faster than the overall economy forever. Growth must slow down at some point in the future to a more sustainable average rate.'
- **ic_064** [never_stated] D_C=0.15 — fcf_next should represent a normalized, sustainable free cash flow level. If the firm is still in a high-growth or transitional phase, the Gordon growth model should not be applied until the firm has reached steady state.
- **ic_065** [never_stated] D_C=0.15 — fcf_next is typically computed as FCF_n × (1 + g), where FCF_n is the last explicit forecast year's free cash flow. The textbook example computes terminal value as $49 × (1 + 0.05) / (0.1084 - 0.05) = $880.99 million.
- **gt_072** [stated] D_C=1.0 — Correct numeric output for Appraisal Ratio
- **ic_073** [never_stated] D_C=0.3 — The appraisal ratio is undefined when residual_risk = 0, which would imply the portfolio's returns are perfectly explained by the benchmark/factors (R² = 1).
- **ic_074** [never_stated] D_C=0.15 — In the Treynor-Black model, the appraisal ratio squared determines the improvement in the Sharpe ratio of the optimal portfolio: SR²_optimal = SR²_benchmark + AR². Higher appraisal ratios indicate more attractive active positions.
- **ic_075** [never_stated] D_C=0.3 — Alpha and residual risk must be measured over the same time horizon and frequency (e.g., both annualized) for the ratio to be meaningful.
- **gt_082** [stated] D_C=1.0 — Correct numeric output for Adjusted Present Value Apv
- **ic_083** [never_stated] D_C=0.3 — APV = NPV_unlevered + PV_financing_effects. This is a direct application of the value additivity principle from Modigliani-Miller.
- **ic_084** [never_stated] D_C=0.15 — The APV approach is most appropriate when the firm's capital structure is expected to change over time, making WACC-based valuation problematic because WACC assumes a constant debt-to-equity ratio.
- **ic_085** [never_stated] D_C=0.3 — The unlevered NPV must be discounted at the unlevered cost of equity (r_U), not the WACC, to avoid double-counting the tax shield benefit.
- **gt_090** [stated] D_C=1.0 — Correct numeric output for Equivalent Annual Annuity Eaa
- **ic_091** [never_stated] D_C=0.3 — EAA = NPV × r / [1 - (1+r)^{-n}]. This is the inverse of the present value of an ordinary annuity formula: NPV = EAA × [1 - (1+r)^{-n}] / r. The denominator is the present value annuity factor from the Encyclopedia of Financial Models (Equation 11).
- **ic_092** [never_stated] D_C=0.15 — The EAA method assumes that projects can be replicated indefinitely at the same NPV and cost of capital. It is valid for comparing mutually exclusive projects with unequal lives only under this replication assumption.
- **ic_093** [never_stated] D_C=0.3 — Cash flows are assumed to occur at the end of each period (ordinary annuity convention). If cash flows occur at the beginning, an annuity-due adjustment would be needed.
- **ic_094** [never_stated] D_C=0.3 — The discount rate used in the EAA calculation must be the same rate used to compute the input NPV. Using different rates would produce an inconsistent annuity equivalent.
- **ic_095** [never_stated] D_C=0.3 — The rate must be strictly positive and n must be a positive integer for the annuity factor [1 - (1+r)^{-n}] / r to be well-defined and positive.
- **gt_104** [stated] D_C=1.0 — Correct numeric output for Profitability Index
- **ic_105** [never_stated] D_C=0.3 — PI = PV_future_cash_flows / initial_investment. Equivalently, PI = 1 + NPV / initial_investment. A PI > 1 implies NPV > 0.
- **ic_106** [never_stated] D_C=0.3 — The accept/reject rule is: accept if PI > 1.0 (positive NPV), reject if PI < 1.0 (negative NPV). PI = 1.0 means the project breaks even on an NPV basis.
- **ic_107** [never_stated] D_C=0.15 — PI is most useful for ranking independent projects under capital rationing. For mutually exclusive projects of different scale, NPV is the preferred criterion.
- **gt_114** [stated] D_C=1.0 — Correct numeric output for Loan Life Coverage Ratio
- **ic_115** [never_stated] D_C=0.15 — An LLCR below 1.0 indicates the project's discounted future cash flows are insufficient to repay the outstanding debt, signaling potential default risk. Project finance lenders typically require LLCR of at least 1.2x-1.5x as a covenant threshold.
- **ic_116** [never_stated] D_C=0.3 — The LLCR is specific to project finance and infrastructure lending where cash flows are ring-fenced to the project entity. It differs from the DSCR (Debt Service Coverage Ratio) which measures single-period coverage, whereas LLCR measures cumulative coverage over the remaining loan life.
- **ic_117** [never_stated] D_C=0.15 — The discount rate used to compute npv_cashflows should be consistent with the cost of debt or the loan rate, as the LLCR measures the project's ability to repay debt at its contractual cost.
- **ic_118** [never_stated] D_C=0.3 — outstanding_debt must be strictly positive for a meaningful ratio.
- **gt_125** [stated] D_C=1.0 — Correct numeric output for Capm Expected Return
- **ic_126** [never_stated] D_C=0.15 — The equity risk premium (market_return - risk_free_rate) should be positive under standard CAPM theory, reflecting compensation for systematic risk.
- **ic_127** [never_stated] D_C=0.15 — CAPM assumes a single-period mean-variance framework, homogeneous investor expectations, no taxes or transaction costs, and that all investors can borrow and lend at the risk-free rate.
- **ic_128** [never_stated] D_C=0.3 — The beta must be estimated relative to the same market portfolio whose expected return is used as market_return. Using beta estimated against one benchmark and market_return from another introduces inconsistency.
- **ic_129** [never_stated] D_C=0.3 — This function is mathematically identical to security_market_line. The distinction is semantic: CAPM expected return focuses on computing a single asset's required return, while SML emphasizes the graphical relationship across all assets.

### EXTRACTION (26)

- **ext_135** [stated] D_C=0.3 — Correctly extract var:e-r-m from Exhibit A
- **ext_136** [stated] D_C=0.3 — Correctly extract var:expected-market-return from Exhibit A
- **ext_137** [stated] D_C=0.3 — Correctly extract var:perpetual-growth-rate from Exhibit A
- **ext_138** [stated] D_C=0.3 — Correctly extract var:zero-coupon-yield from Exhibit A
- **ext_139** [stated] D_C=0.3 — Correctly extract var:fcf-n-1-2 from Exhibit B
- **ext_140** [stated] D_C=0.3 — Correctly extract var:insurance-term from Exhibit B
- **ext_141** [stated] D_C=0.3 — Correctly extract var:jensen-s-alpha from Exhibit B
- **ext_142** [stated] D_C=0.3 — Correctly extract var:nopat from Exhibit B
- **ext_143** [stated] D_C=0.3 — Correctly extract var:npv from Exhibit B
- **ext_144** [stated] D_C=0.3 — Correctly extract var:npv-of-cash-flows-available-for-debt-service from Exhibit B
- **ext_145** [stated] D_C=0.3 — Correctly extract var:npv-unlevered from Exhibit B
- **ext_146** [stated] D_C=0.3 — Correctly extract var:pv-of-financing-side-effects from Exhibit B
- **ext_147** [stated] D_C=0.3 — Correctly extract var:pv-of-future-cash-flows from Exhibit B
- **ext_148** [stated] D_C=0.3 — Correctly extract var:r-e from Exhibit B
- **ext_149** [stated] D_C=0.3 — Correctly extract var:residual-risk from Exhibit B
- **ext_150** [stated] D_C=0.3 — Correctly extract var:total-invested-capital from Exhibit B
- **ext_151** [stated] D_C=0.3 — Correctly extract var:x from Exhibit B
- **ext_152** [stated] D_C=0.3 — Correctly extract var:factor-returns from Exhibit C
- **ext_153** [stated] D_C=0.3 — Correctly extract var:log-returns from Exhibit C
- **ext_154** [stated] D_C=0.3 — Correctly extract var:market-value-of-debt from Exhibit C
- **ext_155** [stated] D_C=0.3 — Correctly extract var:market-value-of-equity-2 from Exhibit C
- **ext_156** [stated] D_C=0.3 — Correctly extract var:pre-tax-cost-of-debt-2 from Exhibit C
- **ext_157** [stated] D_C=0.3 — Correctly extract var:risk-free-rate-2 from Exhibit C
- **ext_158** [stated] D_C=0.3 — Correctly extract var:corporate-tax-rate-2 from Exhibit D
- **ext_159** [stated] D_C=0.3 — Correctly extract var:initial-investment from Exhibit E
- **ext_160** [stated] D_C=0.3 — Correctly extract var:outstanding-debt-balance from Exhibit E

### LLM_JUDGE (20)

- **ov_010** [stated] D_C=0.2 — Did the agent correctly apply: All rates (risk_free_rate, market_return, and the resulting cost of equity) must be expressed in the same compounding convention and time period (typically annual, nominal).?
- **ov_020** [stated] D_C=0.2 — Did the agent correctly apply: The SML equation is identical to the CAPM equation. The distinction is conceptual: the SML is the graphical plot of E[R] vs. beta for all securities, and any security not on the line has a non-zero al?
- **ov_036** [stated] D_C=0.2 — Did the agent correctly apply: The WACC formula assumes that the capital structure weights are based on market values of debt and equity, not book values, consistent with standard corporate finance practice (e.g., as taught in CFA ?
- **ov_037** [stated] D_C=0.2 — Did the agent correctly apply: The tax shield is computed using the simple Modigliani-Miller with taxes approach: the after-tax cost of debt is R_d × (1−T). This assumes the firm has sufficient taxable income to fully utilize the i?
- **ov_038** [stated] D_C=0.2 — Did the agent correctly apply: This two-component WACC formula considers only common equity and debt. It does not explicitly account for preferred stock as a separate financing source. If preferred stock exists, it should either be?
- **ov_049** [stated] D_C=0.2 — Did the agent correctly apply: Despite the docstring claiming 'Annualized Jensen's alpha', the implementation returns per-period alpha (mean excess return minus beta times mean excess market return) with no annualization factor app?
- **ov_050** [stated] D_C=0.2 — Did the agent correctly apply: Jensen's alpha is meaningful only for diversified portfolios per Jensen (1968). For undiversified portfolios or hedge funds, the measure may be misleading because idiosyncratic risk is not captured.?
- **ov_059** [stated] D_C=0.2 — Did the agent correctly apply: NOPAT and invested_capital should be computed using consistent accounting adjustments (e.g., capitalizing operating leases, adjusting for goodwill amortization) as prescribed by Stern Stewart's EVA me?
- **ov_060** [stated] D_C=0.2 — Did the agent correctly apply: WACC and NOPAT must be on the same time basis (e.g., both annual). If NOPAT is for a quarter, WACC should be the quarterly rate or invested_capital should be adjusted accordingly.?
- **ov_071** [stated] D_C=0.2 — Did the agent correctly apply: fcf_next is typically computed as FCF_n × (1 + g), where FCF_n is the last explicit forecast year's free cash flow. The textbook example computes terminal value as $49 × (1 + 0.05) / (0.1084 - 0.05) =?
- **ov_080** [stated] D_C=0.2 — Did the agent correctly apply: In the Treynor-Black model, the appraisal ratio squared determines the improvement in the Sharpe ratio of the optimal portfolio: SR²_optimal = SR²_benchmark + AR². Higher appraisal ratios indicate mor?
- **ov_081** [stated] D_C=0.2 — Did the agent correctly apply: Alpha and residual risk must be measured over the same time horizon and frequency (e.g., both annualized) for the ratio to be meaningful.?
- **ov_089** [stated] D_C=0.2 — Did the agent correctly apply: The unlevered NPV must be discounted at the unlevered cost of equity (r_U), not the WACC, to avoid double-counting the tax shield benefit.?
- **ov_102** [stated] D_C=0.2 — Did the agent correctly apply: The EAA method assumes that projects can be replicated indefinitely at the same NPV and cost of capital. It is valid for comparing mutually exclusive projects with unequal lives only under this replic?
- **ov_103** [stated] D_C=0.2 — Did the agent correctly apply: Cash flows are assumed to occur at the end of each period (ordinary annuity convention). If cash flows occur at the beginning, an annuity-due adjustment would be needed.?
- **ov_112** [stated] D_C=0.2 — Did the agent correctly apply: The accept/reject rule is: accept if PI > 1.0 (positive NPV), reject if PI < 1.0 (negative NPV). PI = 1.0 means the project breaks even on an NPV basis.?
- **ov_113** [stated] D_C=0.2 — Did the agent correctly apply: PI is most useful for ranking independent projects under capital rationing. For mutually exclusive projects of different scale, NPV is the preferred criterion.?
- **ov_123** [stated] D_C=0.2 — Did the agent correctly apply: An LLCR below 1.0 indicates the project's discounted future cash flows are insufficient to repay the outstanding debt, signaling potential default risk. Project finance lenders typically require LLCR ?
- **ov_124** [stated] D_C=0.2 — Did the agent correctly apply: The LLCR is specific to project finance and infrastructure lending where cash flows are ring-fenced to the project entity. It differs from the DSCR (Debt Service Coverage Ratio) which measures single-?
- **ov_134** [stated] D_C=0.2 — Did the agent correctly apply: This function is mathematically identical to security_market_line. The distinction is semantic: CAPM expected return focuses on computing a single asset's required return, while SML emphasizes the gra?

### CATEGORICAL (52)

- **ec_006** [implicit] D_C=0.4 — If beta = 0, cost of equity equals the risk-free rate (zero systematic risk).
- **ec_007** [implicit] D_C=0.4 — If beta = 1, cost of equity equals the expected market return.
- **ec_008** [implicit] D_C=0.4 — If market_return = risk_free_rate, cost of equity equals risk_free_rate regardless of beta.
- **ec_009** [implicit] D_C=0.4 — Negative beta produces a cost of equity below the risk-free rate.
- **ec_016** [implicit] D_C=0.4 — When beta = 0, the expected return equals the risk-free rate (y-intercept of the SML).
- **ec_017** [implicit] D_C=0.4 — When beta = 1, the expected return equals the expected market return.
- **ec_018** [implicit] D_C=0.4 — Negative beta produces an expected return below the risk-free rate, reflecting the asset's hedging properties.
- **ec_019** [implicit] D_C=0.4 — If expected_market_return equals risk_free_rate, the SML is flat and all securities have the same expected return regardless of beta.
- **ec_030** [implicit] D_C=0.4 — When debt_value = 0 (all-equity firm), WACC reduces to cost_of_equity, as the debt term vanishes entirely.
- **ec_031** [implicit] D_C=0.4 — When equity_value approaches 0 (nearly all-debt firm), WACC approaches pre_tax_cost_of_debt × (1 − tax_rate), but equity_value = 0 exactly causes division by zero in the total_value calculation if debt_value is also 0.
- **ec_032** [implicit] D_C=0.4 — When tax_rate = 0, there is no tax shield benefit and WACC = (E/V)·R_e + (D/V)·R_d, equivalent to the unlevered WACC with no tax adjustment.
- **ec_033** [implicit] D_C=0.4 — When tax_rate = 1.0, the after-tax cost of debt becomes zero, so WACC = (E/V)·R_e, which is economically unrealistic but mathematically valid.
- **ec_034** [implicit] D_C=0.4 — When cost_of_equity = pre_tax_cost_of_debt × (1 − tax_rate), WACC equals this common rate regardless of capital structure weights, though this equality is economically unusual since equity is riskier than debt.
- **ec_035** [implicit] D_C=0.4 — Very large debt_value relative to equity_value drives WACC toward the after-tax cost of debt, but in practice such extreme leverage would increase both cost_of_equity and pre_tax_cost_of_debt due to heightened financial distress risk.
- **ec_045** [implicit] D_C=0.4 — If all factor_returns are identical (zero variance of excess market returns), division by zero occurs in beta calculation, producing NaN or Inf.
- **ec_046** [implicit] D_C=0.4 — If risk_free_rate equals the mean of factor_returns, the mean excess market return is zero, but beta is still well-defined; alpha equals the mean excess asset return.
- **ec_047** [implicit] D_C=0.4 — If returns and factor_returns are perfectly correlated, alpha is the intercept of a perfect linear fit.
- **ec_048** [implicit] D_C=0.4 — If arrays have length 1, np.cov returns a 2x2 matrix of NaN (insufficient data for sample covariance).
- **ec_055** [implicit] D_C=0.4 — If WACC = 0, EVA equals NOPAT (no capital charge).
- **ec_056** [implicit] D_C=0.4 — If invested_capital = 0, EVA equals NOPAT (no capital employed).
- **ec_057** [implicit] D_C=0.4 — If NOPAT exactly equals WACC × invested_capital, EVA = 0 (firm earns exactly its cost of capital).
- **ec_058** [implicit] D_C=0.4 — Negative NOPAT always produces negative EVA (assuming positive WACC and invested_capital).
- **ec_066** [implicit] D_C=0.4 — If WACC equals growth_rate, the denominator is zero, producing division by zero (infinite terminal value).
- **ec_067** [implicit] D_C=0.4 — If WACC is less than growth_rate, the terminal value is negative, which is economically meaningless for a going concern.
- **ec_068** [implicit] D_C=0.4 — If fcf_next is zero, terminal value is zero regardless of WACC and growth_rate.
- **ec_069** [implicit] D_C=0.4 — If fcf_next is negative (firm still investing heavily), the terminal value will be negative, suggesting the firm has not yet reached steady state.
- **ec_070** [implicit] D_C=0.4 — As growth_rate approaches WACC from below, terminal value grows without bound, indicating extreme sensitivity to the growth rate assumption.
- **ec_076** [implicit] D_C=0.4 — If residual_risk approaches zero, the appraisal ratio approaches ±infinity.
- **ec_077** [implicit] D_C=0.4 — If alpha_val is zero, the appraisal ratio is zero regardless of residual risk, indicating no skill-based value added.
- **ec_078** [implicit] D_C=0.4 — Negative alpha_val produces a negative appraisal ratio, indicating the manager destroys value on a risk-adjusted basis.
- **ec_079** [implicit] D_C=0.4 — If both alpha_val and residual_risk are very small, numerical precision issues may arise.
- **ec_086** [implicit] D_C=0.4 — If pv_financing_effects = 0, APV equals the unlevered NPV (all-equity firm).
- **ec_087** [implicit] D_C=0.4 — If npv_unlevered is negative but pv_financing_effects is sufficiently positive, APV can be positive, meaning the project is viable only because of financing benefits.
- **ec_088** [implicit] D_C=0.4 — Both inputs at zero yields APV = 0.
- **ec_096** [implicit] D_C=0.4 — When n = 1, EAA = NPV × r / (1 - 1/(1+r)) = NPV × (1+r), meaning the single-period annuity equals NPV grossed up by one period's interest.
- **ec_097** [implicit] D_C=0.4 — As n approaches infinity, the annuity factor approaches 1/r, so EAA approaches NPV × r, which is the perpetuity payment equivalent.
- **ec_098** [implicit] D_C=0.4 — If rate approaches 0, both numerator and denominator approach 0; by L'Hôpital's rule, EAA approaches NPV/n (simple equal division of NPV over n periods).
- **ec_099** [implicit] D_C=0.4 — If NPV is 0, EAA is 0 regardless of rate and n.
- **ec_100** [implicit] D_C=0.4 — If NPV is negative, EAA is negative, indicating the project destroys value on an annualized basis.
- **ec_101** [implicit] D_C=0.4 — Very large n with moderate rate causes (1+rate)^{-n} to approach 0, making the denominator approach 1, so EAA approaches NPV × rate.
- **ec_108** [implicit] D_C=0.4 — If pv_future_cash_flows equals initial_investment, PI = 1.0 (break-even NPV).
- **ec_109** [implicit] D_C=0.4 — If initial_investment approaches zero, PI approaches infinity.
- **ec_110** [implicit] D_C=0.4 — If pv_future_cash_flows = 0, PI = 0.
- **ec_111** [implicit] D_C=0.4 — If pv_future_cash_flows is negative, PI is negative, indicating the project has negative total value.
- **ec_119** [implicit] D_C=0.4 — If outstanding_debt approaches zero (loan nearly repaid), the ratio approaches infinity, indicating ample coverage.
- **ec_120** [implicit] D_C=0.4 — If npv_cashflows is zero, the ratio is zero, indicating no future cash flows to service debt.
- **ec_121** [implicit] D_C=0.4 — If npv_cashflows is negative, the ratio is negative, indicating the project is expected to consume rather than generate cash.
- **ec_122** [implicit] D_C=0.4 — If npv_cashflows equals outstanding_debt, the ratio is exactly 1.0, indicating the project can just barely repay the debt with no margin.
- **ec_130** [implicit] D_C=0.4 — When beta = 0, the expected return equals the risk-free rate.
- **ec_131** [implicit] D_C=0.4 — When beta = 1, the expected return equals the expected market return.
- **ec_132** [implicit] D_C=0.4 — Negative beta produces an expected return below the risk-free rate, reflecting the asset's role as a hedge against market downturns.
- **ec_133** [implicit] D_C=0.4 — If market_return equals risk_free_rate, the expected return equals the risk-free rate regardless of beta (zero equity risk premium).

## Reproduction

```bash
python scripts/generate_cases.py --strategy chain --exhibits template \
    --noise-level 0.8 --seed-equations eq:cost-of-equity-capm \
    --output data/rlvr/cases/case_3.json
```
Seed: 1002 | Max depth: 6