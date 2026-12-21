# Stacked equation sets

## Layer 1 (6 equations)

### After Tax Cost Of Debt — `after_tax_cost_of_debt`

**Formula:** After-tax cost of debt = R_d * (1 - T)
**Return:** After-tax cost of debt = R_d * (1 - T)
**Description:** Computes the after-tax cost of debt, reflecting the tax deductibility of interest payments.

### Unlevered Beta — `unlevered_beta`

**Formula:** Computed unlevered beta = beta_L / [1 + (1-T) * D/E]
**Return:** Computed unlevered beta = beta_L / [1 + (1-T) * D/E]
**Description:** Unlevered beta (asset beta) removes the effect of financial leverage from the observed equity beta using the Hamada equation. It represents the systematic risk of the firm's assets without the amplifying effect of debt: beta_U = beta_L / [1 + (1-T) * D/E].

### Cost Of Equity Capm — `cost_of_equity_capm`

**Formula:** Cost of equity: R_e = R_f + beta * (E[R_m] - R_f)
**Return:** Cost of equity: R_e = R_f + beta * (E[R_m] - R_f)
**Description:** Computes the cost of equity using the Capital Asset Pricing Model (CAPM).

### Weighted Average Cost Of Capital Wacc — `weighted_average_cost_of_capital_wacc`

**Formula:** Computed WACC = (E/V)*R_e + (D/V)*R_d*(1-T)
**Return:** Computed WACC = (E/V)*R_e + (D/V)*R_d*(1-T)
**Description:** WACC (Weighted Average Cost of Capital) is the blended cost of a firm's capital, weighing the cost of equity and after-tax cost of debt by their respective proportions in the capital structure. WACC = (E/V)*R_e + (D/V)*R_d*(1-T), where V = E + D.

### Terminal Value Gordon Growth — `terminal_value_gordon_growth`

**Formula:** Computed terminal value TV = FCF_(n+1) / (WACC - g)
**Return:** Computed terminal value TV = FCF_(n+1) / (WACC - g)
**Description:** Terminal value using the Gordon growth model (perpetuity growth method) estimates the value of all future free cash flows beyond the explicit forecast period, assuming a constant growth rate in perpetuity. TV = FCF_(n+1) / (WACC - g).

### Fcff Dcf Intrinsic Value — `fcff_dcf_intrinsic_value`

**Formula:** Enterprise value
**Return:** Enterprise value
**Description:** Computes enterprise value using FCFF DCF model. EV = sum_t FCFF_t/(1+WACC)^t + TV/(1+WACC)^T

## Layer 2 (4 equations)

### Alpha And Beta From Regression — `alpha_and_beta_from_regression`

**Formula:** Tuple of (alpha, beta, r_squared) from the regression
**Return:** Tuple of (alpha, beta, r_squared) from the regression
**Description:** Estimates alpha from a single-factor regression: R_p - R_f = alpha + beta(R_b - R_f) + epsilon.

### Alpha — `alpha`

**Formula:** Annualized Jensen's alpha
**Return:** Annualized Jensen's alpha
**Description:** Computes Jensen's alpha: the excess return of an asset beyond what is predicted by the CAPM. alpha = E[R_i] - [R_f + beta_i(E[R_m]-R_f)].

### Appraisal Ratio — `appraisal_ratio`

**Formula:** Appraisal ratio = alpha / residual_risk
**Return:** Appraisal ratio = alpha / residual_risk
**Description:** Computes the appraisal ratio (Treynor-Black): alpha divided by residual (idiosyncratic) risk.

### Capm Expected Return — `capm_expected_return`

**Formula:** CAPM expected return: E[R_i] = R_f + beta_i * (E[R_m] - R_f)
**Return:** CAPM expected return: E[R_i] = R_f + beta_i * (E[R_m] - R_f)
**Description:** Computes the expected return of an asset using the Capital Asset Pricing Model (CAPM).

## Merged execution order (FEEDS_INTO over all layers)

1. **After Tax Cost Of Debt** (`after_tax_cost_of_debt`) — After-tax cost of debt = R_d * (1 - T)
2. **Alpha And Beta From Regression** (`alpha_and_beta_from_regression`) — Tuple of (alpha, beta, r_squared) from the regression
3. **Unlevered Beta** (`unlevered_beta`) — Computed unlevered beta = beta_L / [1 + (1-T) * D/E]
4. **Cost Of Equity Capm** (`cost_of_equity_capm`) — Cost of equity: R_e = R_f + beta * (E[R_m] - R_f)
5. **Alpha** (`alpha`) — Annualized Jensen's alpha
6. **Appraisal Ratio** (`appraisal_ratio`) — Appraisal ratio = alpha / residual_risk
7. **Capm Expected Return** (`capm_expected_return`) — CAPM expected return: E[R_i] = R_f + beta_i * (E[R_m] - R_f)
8. **Weighted Average Cost Of Capital Wacc** (`weighted_average_cost_of_capital_wacc`) — Computed WACC = (E/V)*R_e + (D/V)*R_d*(1-T)
9. **Terminal Value Gordon Growth** (`terminal_value_gordon_growth`) — Computed terminal value TV = FCF_(n+1) / (WACC - g)
10. **Fcff Dcf Intrinsic Value** (`fcff_dcf_intrinsic_value`) — Enterprise value
