"""
Tracer KB Demo Graph — 20 Equation Nodes, Variables, and Rich Edge Structure.

Generates:
  1. demo/graph.json          — full graph as JSON (nodes + edges)
  2. demo/neo4j_import.cypher — ready-to-paste Cypher for Neo4j Browser or Aura
  3. stdout summary           — node/edge counts and domain breakdown

Usage:
    python demo/mock_graph.py
"""
from __future__ import annotations

import json
import uuid
import os
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Optional

OUT_DIR = Path(__file__).parent

# ---------------------------------------------------------------------------
# Domain types
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Variable:
    name: str
    definition: str
    domain: str

@dataclass
class Equation:
    id: str
    func_name: str
    human_name: str
    formula: str
    formal_definition: str
    domain: str
    sub_domain: str
    variables: list
    var_definitions: dict
    y_as_x: list
    review_status: str = "VERIFIED"

@dataclass(frozen=True)
class Edge:
    from_id: str
    to_id: str
    edge_type: str
    properties: dict = field(default_factory=dict)
    provenance: str = ""

# ---------------------------------------------------------------------------
# The 20 equations — hand-populated from the Python corpus
# ---------------------------------------------------------------------------

def _id() -> str:
    return str(uuid.uuid4())

EQUATIONS: list[Equation] = []
ALL_VARS: dict[str, Variable] = {}


def eq(func_name: str, human_name: str, formula: str, formal_def: str,
       domain: str, sub_domain: str,
       params: dict[str, str],
       y_as_x: list[str] | None = None) -> Equation:
    eid = _id()
    var_names = list(params.keys())
    e = Equation(
        id=eid, func_name=func_name, human_name=human_name,
        formula=formula, formal_definition=formal_def,
        domain=domain, sub_domain=sub_domain,
        variables=var_names, var_definitions=params,
        y_as_x=y_as_x or [],
    )
    EQUATIONS.append(e)
    for vname, vdef in params.items():
        if vname not in ALL_VARS:
            ALL_VARS[vname] = Variable(name=vname, definition=vdef, domain=domain)
    return e


# --- 1. Abnormal Earnings Growth ---
e_aeg = eq(
    "abnormal_earnings_growth", "Abnormal Earnings Growth",
    "P_0 = EPS_next / r + PV(abnormal_growth)",
    "Computes the intrinsic stock price using the Ohlson-Juettner model.",
    "Equity Valuation & Asset Pricing", "Earnings-Based Valuation",
    {"eps_next": "Expected EPS for next period",
     "required_return": "Required rate of return (cost of equity)",
     "abnormal_growth_pv": "PV of future abnormal earnings growth"},
    y_as_x=["clean_price"],
)

# --- 2. ABS Pool Factor ---
e_apf = eq(
    "abs_pool_factor", "ABS Pool Factor",
    "Pool Factor = Current Pool Balance / Original Pool Balance",
    "Fraction of the original ABS pool balance remaining outstanding.",
    "Structured Finance & Securitization", "Asset-Backed Securities",
    {"current_pool_balance": "Current outstanding principal of the ABS pool",
     "original_pool_balance": "Original principal at issuance"},
)

# --- 3. Accounting Identity ---
e_ai = eq(
    "accounting_identity", "Accounting Identity",
    "Assets = Liabilities + Equity",
    "Fundamental accounting identity — the balance sheet equation.",
    "Accounting & Financial Statement Analysis", "Balance Sheet Analysis",
    {"liabilities": "Total liabilities of the firm",
     "equity": "Total shareholders' equity"},
    y_as_x=["asset_turnover", "debt_to_assets", "book_value_per_share", "equity_ratio"],
)

# --- 4. Accrued Interest ---
e_accint = eq(
    "accrued_interest", "Accrued Interest",
    "AI = coupon_rate * face_value * day_count_fraction",
    "Proportional interest accumulated between coupon dates.",
    "Fixed Income & Bond Math", "Bond Pricing",
    {"coupon_rate": "Annual coupon rate (decimal)",
     "face_value": "Face (par) value of the bond",
     "day_count_fraction": "Fraction of coupon period elapsed"},
    y_as_x=["dirty_price", "clean_price"],
)

# --- 5. Accumulation/Distribution Line ---
e_adl = eq(
    "accumulation_over_distribution_line", "Accumulation/Distribution Line",
    "ADL_t = ADL_{t-1} + MFM_t * Volume_t",
    "Cumulative volume-based indicator for accumulation vs distribution.",
    "Technical Analysis", "Volume Indicators",
    {"high": "Array of high prices", "low": "Array of low prices",
     "close": "Array of closing prices", "volume": "Array of trading volume"},
    y_as_x=["chaikin_oscillator"],
)

# --- 6. Active Return ---
e_ar = eq(
    "active_return", "Active Return",
    "AR = R_portfolio - R_benchmark",
    "Difference between portfolio return and benchmark return.",
    "Asset Management & Portfolio Optimization", "Portfolio Performance",
    {"portfolio_return": "Portfolio return over measurement period",
     "benchmark_return": "Benchmark return over measurement period"},
    y_as_x=["information_ratio", "tracking_error", "active_risk_budget"],
)

# --- 7. Active Risk Budget ---
e_arb = eq(
    "active_risk_budget", "Active Risk Budget (Fundamental Law)",
    "IR = IC * sqrt(Breadth)",
    "Expected information ratio from the Fundamental Law of Active Management.",
    "Performance Measurement & Attribution", "Risk Budgeting",
    {"information_coefficient": "Correlation between forecasted and realized active returns",
     "breadth": "Number of independent investment decisions per year"},
)

# --- 8. Active Share ---
e_as = eq(
    "active_share", "Active Share",
    "Active Share = 0.5 * sum|w_i - w_{b,i}|",
    "Measures how different a portfolio is from its benchmark.",
    "Asset Management & Portfolio Optimization", "Portfolio Construction",
    {"portfolio_weights": "Array of portfolio weights",
     "benchmark_weights": "Array of benchmark weights"},
)

# --- 9. ADF Unit Root Test ---
e_adf = eq(
    "adf_unit_root_test", "Augmented Dickey-Fuller Test",
    "Δy_t = α + βt + γy_{t-1} + Σδ_iΔy_{t-i} + ε_t",
    "Tests for stationarity. H0: unit root (non-stationary).",
    "Econometrics & Time-Series Finance", "Stationarity Testing",
    {"time_series": "Time series data to test",
     "max_lags": "Maximum lags in test regression",
     "regression": "Constant/trend specification"},
)

# --- 10. Adjusted Present Value ---
e_apv = eq(
    "adjusted_present_value_apv", "Adjusted Present Value (APV)",
    "APV = NPV_unlevered + PV(financing side effects)",
    "Separates unlevered project value from financing side effects.",
    "Corporate Finance & Capital Budgeting", "Valuation",
    {"npv_unlevered": "NPV assuming all-equity financing",
     "pv_financing_effects": "PV of tax shields and financing side effects"},
)

# --- 11. Adjusted R-Squared ---
e_adjr2 = eq(
    "adjusted_r_squared", "Adjusted R-Squared",
    "Adj R² = 1 - (1-R²)(n-1)/(n-k-1)",
    "Penalizes R² for the number of regressors to prevent overfitting.",
    "Econometrics & Time-Series Finance", "Regression Analysis",
    {"r_squared": "Unadjusted R-squared",
     "n": "Number of observations",
     "k": "Number of independent variables"},
)

# --- 12. Advance Rate ---
e_advr = eq(
    "advance_rate", "Advance Rate",
    "Advance Rate = Loan Amount / Eligible Collateral Base",
    "Percentage of collateral value the lender will advance.",
    "Banking & Consumer Lending", "Secured Lending",
    {"loan_amount": "Total loan amount",
     "eligible_collateral_base": "Eligible collateral base value"},
    y_as_x=["borrowing_base"],
)

# --- 13. Adverse Selection Cost ---
e_asc = eq(
    "adverse_selection_cost", "Adverse Selection Cost",
    "ASC = Effective Spread - Realized Spread",
    "Cost of trading against informed traders in the bid-ask spread.",
    "Liquidity Risk & Execution Cost", "Market Microstructure",
    {"effective_spread": "Effective spread: 2*|trade_price - midpoint|",
     "realized_spread": "Realized spread after price impact"},
)

# --- 14. ADX ---
e_adx = eq(
    "adx", "Average Directional Index (ADX)",
    "ADX = SMA(DX, period)",
    "Measures trend strength regardless of direction (0-100 scale).",
    "Technical Analysis", "Trend Indicators",
    {"high": "Array of high prices", "low": "Array of low prices",
     "close": "Array of closing prices",
     "timeperiod": "Lookback period (default 14)"},
)

# --- 15. Affine Term Structure Bond Price ---
e_ats = eq(
    "affine_term_structure_bond_price", "Affine Term Structure Bond Price",
    "P(t,T) = exp(A(t,T) + B(t,T)' X_t)",
    "Zero-coupon bond price under an affine term structure model.",
    "Interest-Rate Modeling & Term Structures", "Affine Models",
    {"a_coeff": "Scalar A(t,T) coefficient",
     "b_coeff": "Vector B(t,T) of factor loadings",
     "state_vector": "Vector X_t of state variables (risk drivers)"},
)

# --- 16. After-Tax Cost of Debt ---
e_atcod = eq(
    "after_tax_cost_of_debt", "After-Tax Cost of Debt",
    "R_d(1-T)",
    "Effective cost of debt after tax shield.",
    "Corporate Finance & Capital Budgeting", "Cost of Capital",
    {"pre_tax_cost_of_debt": "Pre-tax cost of debt (R_d)",
     "tax_rate": "Marginal corporate tax rate (T)"},
    y_as_x=["weighted_average_cost_of_capital_wacc"],
)

# --- 17. Aggregate Loss Distribution ---
e_ald = eq(
    "aggregate_loss_distribution", "Aggregate Loss Distribution",
    "S = Σ_{i=1}^{N} X_i, N ~ Poisson(λ), X_i ~ LogNormal(μ,σ)",
    "Monte Carlo simulation of aggregate losses for insurance/actuarial risk.",
    "Actuarial Science & Insurance", "Loss Modeling",
    {"frequency_mean": "Poisson mean claim frequency (λ)",
     "severity_mean": "Mean of lognormal severity",
     "severity_std": "Std dev of lognormal severity",
     "n_simulations": "Number of Monte Carlo simulations",
     "seed": "Random seed"},
)

# --- 18. Alpha (Jensen's) ---
e_alpha = eq(
    "alpha", "Jensen's Alpha",
    "α = E[R_i] - [R_f + β_i(E[R_m]-R_f)]",
    "Excess return beyond CAPM prediction — measures manager skill.",
    "Equity Valuation & Asset Pricing", "CAPM",
    {"returns": "Array of asset returns",
     "factor_returns": "Array of market returns",
     "risk_free_rate": "Risk-free rate per period"},
    y_as_x=["alpha_from_regression", "appraisal_ratio"],
)

# --- 19. Returns ---
e_ret = eq(
    "returns", "Simple Return",
    "R = (V_end / V_start) - 1",
    "Percentage change in value over a period.",
    "Equity Valuation & Asset Pricing", "Asset Pricing",
    {"start_val": "Value at beginning of period",
     "end_val": "Value at end of period"},
    y_as_x=["alpha", "alpha_from_regression", "beta", "sharpe_ratio",
            "information_ratio", "tracking_error", "sortino_ratio",
            "maximum_drawdown", "realized_volatility", "treynor_ratio"],
)

# --- 20. Alpha from Regression ---
e_afr = eq(
    "alpha_from_regression", "Alpha from Regression",
    "R_p - R_f = α + β(R_b - R_f) + ε",
    "OLS regression to estimate alpha and beta.",
    "Performance Measurement & Attribution", "Regression Analysis",
    {"portfolio_returns": "Array of portfolio returns",
     "benchmark_returns": "Array of benchmark returns",
     "risk_free_rate": "Risk-free rate per period"},
)

# ==========================================================================
# Equations 21–60 — next 40 from the Python corpus
# ==========================================================================

e_azs = eq("altman_z_score", "Altman Z-Score",
    "Z = 1.2*X1 + 1.4*X2 + 3.3*X3 + 0.6*X4 + 1.0*X5",
    "Bankruptcy prediction model.",
    "Accounting & Financial Statement Analysis", "Credit Analysis",
    {"working_capital":"Working capital","total_assets":"Total assets","retained_earnings":"Retained earnings",
     "ebit":"EBIT","market_cap":"Market capitalization","total_liabilities":"Total liabilities","revenue":"Revenue"})

e_amopt = eq("american_option_binomial_pricing", "American Option (Binomial)",
    "CRR binomial tree with early exercise",
    "Cox-Ross-Rubinstein American option pricing.",
    "Derivatives, Options & Volatility", "Binomial Models",
    {"spot":"Current asset price","strike":"Strike price","rate":"Risk-free rate",
     "volatility":"Annualized volatility","time_to_maturity":"Time to expiration",
     "steps":"Binomial steps","option_type":"call or put","dividend_yield":"Dividend yield"})

e_amihud = eq("amihud_illiquidity", "Amihud Illiquidity",
    "ILLIQ = mean(|R_t| / DollarVol_t)",
    "Higher values = less liquid.",
    "Liquidity Risk & Execution Cost", "Market Microstructure",
    {"returns":"Asset returns","dollar_volume":"Dollar trading volume"})

e_amivest = eq("amivest_liquidity_ratio", "Amivest Liquidity Ratio",
    "LR = sum(Volume) / sum(|Return|)",
    "Higher values = greater liquidity — inverse of Amihud.",
    "Trading & Execution", "Market Microstructure",
    {"volume":"Trading volume","returns":"Asset returns"})

e_amort = eq("amortization_factor", "Amortization Factor",
    "AF = r(1+r)^n / ((1+r)^n - 1)",
    "Capital recovery factor: converts PV to periodic payment.",
    "Banking & Consumer Lending", "Loan Amortization",
    {"rate":"Periodic interest rate","n_periods":"Number of payment periods"},
    y_as_x=["equated_monthly_installment_emi","loan_payment_annuity"])

e_apr = eq("annual_percentage_rate_apr", "Annual Percentage Rate (APR)",
    "APR = periodic_rate * periods_per_year",
    "Standardized annual interest rate disclosure.",
    "Banking & Consumer Lending", "Interest Rate Disclosure",
    {"periodic_rate":"Rate per period","periods_per_year":"Compounding periods/year"},
    y_as_x=["effective_annual_rate_ear"])

e_cpii = eq("annualized_cpi_inflation_from_monthly_cpi", "CPI Inflation (Annualized)",
    "π = (CPI_t / CPI_{t-1})^12 - 1",
    "Annualizes month-over-month CPI change.",
    "Macroeconomics & Inflation", "Consumer Price Index",
    {"cpi_current":"Current month CPI","cpi_previous":"Previous month CPI"})

e_ppii = eq("annualized_ppi_inflation_from_monthly_ppi", "PPI Inflation (Annualized)",
    "π = (PPI_t / PPI_{t-1})^12 - 1",
    "Annualizes month-over-month PPI change.",
    "Macroeconomics & Inflation", "Producer Price Index",
    {"ppi_current":"Current month PPI","ppi_previous":"Previous month PPI"})

e_cagr = eq("annualized_return_cagr", "CAGR / Annualized Return",
    "CAGR = (cumulative)^(ann/n) - 1",
    "Compound annual growth rate from periodic returns.",
    "Performance Measurement & Attribution", "Return Measurement",
    {"returns":"Array of periodic returns","period":"daily/weekly/monthly"},
    y_as_x=["sharpe_ratio","calmar_ratio","sortino_ratio","treynor_ratio","information_ratio"])

e_annvol = eq("annualized_volatility", "Annualized Volatility",
    "σ_ann = σ_period * sqrt(m)",
    "Scales periodic std dev to annual.",
    "Performance Measurement & Attribution", "Risk Measurement",
    {"returns":"Array of periodic returns","period":"daily/weekly/monthly"},
    y_as_x=["sharpe_ratio","sortino_ratio","parametric_normal_var"])

e_annfv = eq("annuity_future_value", "Annuity Future Value",
    "FV = PMT * ((1+r)^n - 1) / r",
    "Future value of an ordinary annuity.",
    "Corporate Finance & Capital Budgeting", "Time Value of Money",
    {"payment":"Periodic payment","rate":"Rate per period","n_periods":"Number of periods"})

e_annpv = eq("annuity_present_value", "Annuity Present Value",
    "PV = PMT * (1 - (1+r)^{-n}) / r",
    "Present value of an ordinary annuity.",
    "Corporate Finance & Capital Budgeting", "Time Value of Money",
    {"payment":"Periodic payment","rate":"Discount rate per period","n_periods":"Number of periods"},
    y_as_x=["adjusted_present_value_apv","loan_payment_annuity"])

e_aparch = eq("aparch", "APARCH Volatility",
    "σ_t^δ = ω + α(|ε_{t-1}| - γε_{t-1})^δ + βσ_{t-1}^δ",
    "Asymmetric Power ARCH model for volatility.",
    "Market Risk & Volatility Modeling", "GARCH Family",
    {"returns":"Asset returns","omega":"Constant","alpha_coeff":"ARCH coeff",
     "gamma":"Leverage param","delta":"Power param","beta_coeff":"GARCH coeff"})

e_appratio = eq("appraisal_ratio", "Appraisal Ratio (Treynor-Black)",
    "AR = α / σ_ε",
    "Alpha per unit of idiosyncratic risk.",
    "Asset Management & Portfolio Optimization", "Performance Measurement",
    {"alpha_val":"Jensen's alpha","residual_risk":"Residual std dev"})

e_approxpc = eq("approximate_price_change", "Bond Price Change (Duration + Convexity)",
    "ΔP/P ≈ -D_mod·Δy + 0.5·C·Δy²",
    "Second-order Taylor expansion for bond price sensitivity.",
    "Fixed Income & Bond Math", "Duration & Convexity",
    {"modified_duration":"Modified duration","convexity":"Convexity","yield_change":"Yield change Δy"})

e_ar1 = eq("ar_1", "AR(1) Model",
    "y_t = c + φy_{t-1} + ε_t",
    "First-order autoregressive model fitted via OLS.",
    "Econometrics & Time-Series Finance", "Autoregressive Models",
    {"time_series":"Time series data","constant":"Include constant term"})

e_ar1v2 = eq("ar_1_v2", "AR(1) Model (Variant)",
    "x_t = c + φx_{t-1} + ε_t",
    "AR(1) alternative implementation.",
    "Econometrics & Time-Series Finance", "Autoregressive Models",
    {"time_series":"Time series data","constant":"Include constant term"})

e_arp = eq("ar_p", "AR(p) Model",
    "x_t = c + Σφ_i·x_{t-i} + ε_t",
    "General p-th order autoregressive model.",
    "Econometrics & Time-Series Finance", "Autoregressive Models",
    {"time_series":"Time series data","p":"Number of AR lags","constant":"Include constant"},
    y_as_x=["arma_pq","arima_pdq"])

e_apt = eq("arbitrage_pricing_theory_apt", "APT Expected Return",
    "E[R_i] = R_f + Σβ_ik·λ_k",
    "Multi-factor expected return from Arbitrage Pricing Theory.",
    "Equity Valuation & Asset Pricing", "Factor Models",
    {"risk_free_rate":"Risk-free rate","betas":"Factor betas","factor_risk_premia":"Factor risk premia"},
    y_as_x=["capm_expected_return"])

e_archq = eq("arch_q", "ARCH(q) Model",
    "σ²_t = ω + Σα_i·ε²_{t-i}",
    "Autoregressive conditional heteroskedasticity.",
    "Market Risk & Volatility Modeling", "ARCH Models",
    {"returns":"Asset returns","q":"Number of ARCH lags"},
    y_as_x=["garch_11","aparch"])

e_arima = eq("arima_pdq", "ARIMA(p,d,q)",
    "φ(L)(1-L)^d x_t = c + θ(L)ε_t",
    "Integrated ARMA model with differencing.",
    "Econometrics & Time-Series Finance", "ARIMA",
    {"time_series":"Time series data","order":"(p,d,q) tuple"},
    y_as_x=["arimax_over_dynamic_regression","sarima"])

e_arimax = eq("arimax_over_dynamic_regression", "ARIMAX / Dynamic Regression",
    "y_t = β'x_t + ARIMA(p,d,q) errors",
    "ARIMA with exogenous variables (SARIMAX).",
    "Econometrics & Time-Series Finance", "Dynamic Regression",
    {"endog":"Dependent variable","exog":"Independent variables","order":"(p,d,q)"})

e_arma = eq("arma_pq", "ARMA(p,q)",
    "x_t = c + Σφ_i·x_{t-i} + ε_t + Σθ_j·ε_{t-j}",
    "Combined autoregressive moving average model.",
    "Econometrics & Time-Series Finance", "ARMA",
    {"time_series":"Time series data","order":"(p,q) tuple"},
    y_as_x=["arima_pdq"])

e_aroondn = eq("aroon_down", "Aroon Down",
    "AroonDown = 100 * (n - periods_since_low) / n",
    "Bearish trend strength indicator.",
    "Technical Analysis", "Aroon Indicators",
    {"high":"High prices","low":"Low prices","timeperiod":"Lookback period"},
    y_as_x=["aroon_oscillator"])

e_aroonosc = eq("aroon_oscillator", "Aroon Oscillator",
    "AroonOsc = AroonUp - AroonDown",
    "Net bullish-minus-bearish Aroon signal.",
    "Technical Analysis", "Aroon Indicators",
    {"high":"High prices","low":"Low prices","timeperiod":"Lookback period"})

e_aroonup = eq("aroon_up", "Aroon Up",
    "AroonUp = 100 * (n - periods_since_high) / n",
    "Bullish trend strength indicator.",
    "Technical Analysis", "Aroon Indicators",
    {"high":"High prices","low":"Low prices","timeperiod":"Lookback period"},
    y_as_x=["aroon_oscillator"])

e_slip = eq("arrival_price_slippage", "Arrival Price Slippage",
    "Slippage = Executed Price - Arrival Price",
    "Execution cost relative to the decision price.",
    "Trading & Execution", "Transaction Cost Analysis",
    {"executed_price":"Average execution price","arrival_price":"Price at order decision"},
    y_as_x=["implementation_shortfall"])

e_asian = eq("asian_option_price", "Asian Option (MC)",
    "V = E_Q[e^{-rT} max(avg(S)-K, 0)]",
    "Average-price Asian option via Monte Carlo.",
    "Derivatives, Options & Volatility", "Exotic Options",
    {"spot":"Spot price","strike":"Strike","rate":"Risk-free rate","volatility":"Volatility",
     "time_to_maturity":"TTM","n_averaging":"Averaging dates","option_type":"call/put",
     "dividend_yield":"Dividend yield","n_simulations":"MC paths","seed":"Seed"})

e_asw = eq("asset_swap_spread", "Asset Swap Spread",
    "ASW ≈ (coupon - swap_rate) + (par - dirty)/par",
    "Credit spread implied by an asset swap package.",
    "Fixed Income & Bond Math", "Credit Markets",
    {"bond_coupon_rate":"Bond coupon rate","par_swap_rate":"Par swap rate",
     "bond_dirty_price":"Dirty price","face_value":"Face value"})

e_aturn = eq("asset_turnover", "Asset Turnover Ratio",
    "AT = Revenue / Avg Total Assets",
    "Efficiency of assets in generating revenue.",
    "Accounting & Financial Statement Analysis", "Efficiency Ratios",
    {"revenue":"Total revenue","average_total_assets":"Average total assets"},
    y_as_x=["altman_z_score","return_on_assets_roa"])

e_wala = eq("average_loan_age", "Weighted Average Loan Age (WALA)",
    "WALA = Σ(age_i · balance_i) / Σ(balance_i)",
    "Weighted average seasoning of an ABS/MBS pool.",
    "Structured Finance & Securitization", "MBS/ABS Analytics",
    {"loan_ages":"Loan ages (months)","loan_balances":"Loan balances"})

e_atr = eq("average_true_range_atr", "Average True Range (ATR)",
    "ATR = SMA(True Range, n)",
    "Market volatility indicator from true range.",
    "Technical Analysis", "Volatility Indicators",
    {"high":"High prices","low":"Low prices","close":"Close prices","timeperiod":"Smoothing period"},
    y_as_x=["keltner_channel_lower","keltner_channel_upper"])

e_ao = eq("awesome_oscillator", "Awesome Oscillator",
    "AO = SMA_5(MedianPrice) - SMA_34(MedianPrice)",
    "Momentum indicator from median price SMAs.",
    "Technical Analysis", "Momentum Indicators",
    {"high":"High prices","low":"Low prices","short_period":"Short SMA","long_period":"Long SMA"})

e_bach = eq("bachelier_option_price", "Bachelier Option Price",
    "Price = DF[(F-K)N(d) + σ√T·n(d)]",
    "Normal-model option pricing for rates/spreads.",
    "Interest-Rate Modeling & Term Structures", "Normal Model",
    {"forward":"Forward price","strike":"Strike","volatility":"Normal vol",
     "time_to_maturity":"TTM","discount_factor":"Discount factor","option_type":"call/put"})

e_dtib = eq("back_end_dti_gross_income", "Back-End DTI (Gross)",
    "DTI = Total Debt Payments / Gross Income",
    "Debt-to-income using gross income for underwriting.",
    "Banking & Consumer Lending", "Underwriting Ratios",
    {"total_monthly_debt_payments":"All monthly debt obligations",
     "gross_monthly_income":"Gross monthly income"})

e_dtin = eq("back_end_dti_net_income", "Back-End DTI (Net)",
    "DTI = Total Debt Payments / Net Income",
    "Debt-to-income using net income.",
    "Banking & Consumer Lending", "Underwriting Ratios",
    {"total_monthly_debt_payments":"All monthly debt obligations",
     "net_monthly_income":"Net monthly income"})

e_btexc = eq("backtesting_exception_rate", "Backtesting Exception Rate",
    "Exception Rate = Exceptions / Observations",
    "VaR model validation metric.",
    "Market Risk & Volatility Modeling", "Risk Model Validation",
    {"exceptions":"Number of VaR breaches","total_observations":"Total observations"},
    y_as_x=["kupiec_pof_likelihood_ratio"])

e_bkwd = eq("backwardation_slope", "Backwardation Slope",
    "Backwardation = 1 - F_long / F_short",
    "Futures term structure slope indicator.",
    "Commodities, Futures & Hedging", "Futures Term Structure",
    {"futures_long":"Longer-dated futures price","futures_short":"Shorter-dated futures price"})

e_balloon = eq("balloon_payment", "Balloon Payment",
    "Outstanding balance at shorter maturity than amortization",
    "Residual balance on a balloon loan at maturity.",
    "Banking & Consumer Lending", "Balloon Loans",
    {"rate":"Periodic rate","n_amortization_periods":"Amortization periods",
     "n_payment_periods":"Actual payment periods","loan_amount":"Loan amount"})

e_barrier = eq("barrier_option_price", "Barrier Option (MC)",
    "MC sim with knock-in/knock-out barrier monitoring",
    "Monte Carlo pricing for barrier options.",
    "Derivatives, Options & Volatility", "Exotic Options",
    {"spot":"Spot","strike":"Strike","barrier":"Barrier level","rate":"Rate",
     "volatility":"Vol","time_to_maturity":"TTM","option_type":"call/put",
     "barrier_type":"down-and-out etc.","dividend_yield":"Div yield",
     "n_simulations":"MC paths","seed":"Seed"})


# ==========================================================================
# Edge builder — relationships across all 60 equations
# ==========================================================================

EDGES: list[Edge] = []
func_to_eq: dict[str, Equation] = {e.func_name: e for e in EQUATIONS}


def add_edge(from_eq: Equation, to_eq: Equation, etype: str,
             props: dict = None, prov: str = "mock_demo") -> None:
    EDGES.append(Edge(from_id=from_eq.id, to_id=to_eq.id,
                      edge_type=etype, properties=props or {}, provenance=prov))


# --- USES_VARIABLE edges (equation → variable) ---
for eq_node in EQUATIONS:
    for vname in eq_node.variables:
        EDGES.append(Edge(from_id=eq_node.id, to_id=f"var:{vname}",
                          edge_type="USES_VARIABLE", provenance="commit_equation:pass3"))

# --- FEEDS_INTO from y_as_x cross-references (all 60) ---
for eq_node in EQUATIONS:
    for target_func in eq_node.y_as_x:
        if target_func in func_to_eq:
            add_edge(eq_node, func_to_eq[target_func], "FEEDS_INTO",
                     {"via": "y_as_x"}, "cross_reference")

# --- SHARED_VARIABLE edges ---
var_usage = {}
for eq_node in EQUATIONS:
    for vname in eq_node.variables:
        var_usage.setdefault(vname, []).append(eq_node.id)
for vname, eq_ids in var_usage.items():
    if len(eq_ids) > 1:
        for i in range(len(eq_ids)):
            for j in range(i+1, len(eq_ids)):
                EDGES.append(Edge(from_id=eq_ids[i], to_id=eq_ids[j],
                                  edge_type="SHARED_VARIABLE",
                                  properties={"shared_var": vname},
                                  provenance="commit_equation:shared_var"))

# --- DEPENDENCY edges (output → input across equations) ---
add_edge(e_ret, e_alpha, "DEPENDENCY", {"via_variable": "returns"}, "post_stage2_scan")
add_edge(e_ret, e_afr, "DEPENDENCY", {"via_variable": "portfolio_returns"}, "post_stage2_scan")
add_edge(e_ret, e_amihud, "DEPENDENCY", {"via_variable": "returns"}, "post_stage2_scan")
add_edge(e_ret, e_amivest, "DEPENDENCY", {"via_variable": "returns"}, "post_stage2_scan")
add_edge(e_ret, e_cagr, "DEPENDENCY", {"via_variable": "returns"}, "post_stage2_scan")
add_edge(e_ret, e_annvol, "DEPENDENCY", {"via_variable": "returns"}, "post_stage2_scan")
add_edge(e_ret, e_aparch, "DEPENDENCY", {"via_variable": "returns"}, "post_stage2_scan")
add_edge(e_ret, e_archq, "DEPENDENCY", {"via_variable": "returns"}, "post_stage2_scan")
add_edge(e_alpha, e_appratio, "DEPENDENCY", {"via_variable": "alpha_val"}, "post_stage2_scan")
add_edge(e_ai, e_azs, "DEPENDENCY", {"via_variable": "total_assets"}, "post_stage2_scan")
add_edge(e_ai, e_aturn, "DEPENDENCY", {"via_variable": "total_assets"}, "post_stage2_scan")
add_edge(e_accint, e_asw, "DEPENDENCY", {"via_variable": "bond_dirty_price includes accrued"}, "domain_logic")
add_edge(e_amort, e_balloon, "DEPENDENCY", {"via_variable": "amortization_schedule"}, "domain_logic")
add_edge(e_apr, e_amort, "DEPENDENCY", {"via_variable": "periodic_rate"}, "domain_logic")

# --- FEEDS_INTO (manual domain logic beyond y_as_x) ---
add_edge(e_alpha, e_afr, "FEEDS_INTO", {"relationship": "alpha computed then regressed"}, "domain_logic")
add_edge(e_ar, e_arb, "FEEDS_INTO", {"relationship": "active return drives IR estimate"}, "domain_logic")
add_edge(e_ar1, e_arp, "FEEDS_INTO", {"relationship": "AR(1) is special case of AR(p)"}, "domain_logic")
add_edge(e_arp, e_arma, "FEEDS_INTO", {"relationship": "AR(p) → ARMA(p,q) adds MA terms"}, "domain_logic")
add_edge(e_arma, e_arima, "FEEDS_INTO", {"relationship": "ARMA → ARIMA adds differencing"}, "domain_logic")
add_edge(e_arima, e_arimax, "FEEDS_INTO", {"relationship": "ARIMA → ARIMAX adds exogenous vars"}, "domain_logic")
add_edge(e_archq, e_aparch, "FEEDS_INTO", {"relationship": "ARCH → APARCH adds asymmetry+power"}, "domain_logic")
add_edge(e_aroondn, e_aroonosc, "FEEDS_INTO", {"relationship": "Aroon Down feeds oscillator"}, "domain_logic")
add_edge(e_aroonup, e_aroonosc, "FEEDS_INTO", {"relationship": "Aroon Up feeds oscillator"}, "domain_logic")
add_edge(e_cagr, e_annvol, "FEEDS_INTO", {"relationship": "Return and volatility jointly drive Sharpe"}, "domain_logic")
add_edge(e_annvol, e_amopt, "FEEDS_INTO", {"relationship": "Volatility is key input to option pricing"}, "domain_logic")
add_edge(e_annvol, e_asian, "FEEDS_INTO", {"relationship": "Vol drives Asian option MC"}, "domain_logic")
add_edge(e_annvol, e_barrier, "FEEDS_INTO", {"relationship": "Vol drives barrier option MC"}, "domain_logic")
add_edge(e_annvol, e_bach, "FEEDS_INTO", {"relationship": "Normal vol drives Bachelier pricing"}, "domain_logic")
add_edge(e_slip, e_asc, "FEEDS_INTO", {"relationship": "Slippage decomposes into adverse selection + realized"}, "domain_logic")
add_edge(e_apf, e_wala, "FEEDS_INTO", {"relationship": "Pool factor and WALA both characterize ABS pool"}, "domain_logic")

# --- CONSISTENCY edges ---
add_edge(e_ar, e_as, "CONSISTENCY", {"reason": "Both measure portfolio divergence from benchmark"}, "domain_consistency")
add_edge(e_alpha, e_afr, "CONSISTENCY", {"reason": "Both estimate alpha; different methods"}, "domain_consistency")
add_edge(e_aeg, e_alpha, "CONSISTENCY", {"reason": "Both equity valuation"}, "domain_consistency")
add_edge(e_apv, e_atcod, "CONSISTENCY", {"reason": "APV uses tax shields; after-tax debt cost quantifies them"}, "domain_consistency")
add_edge(e_adjr2, e_adf, "CONSISTENCY", {"reason": "Both econometric diagnostics"}, "domain_consistency")
add_edge(e_cpii, e_ppii, "CONSISTENCY", {"reason": "CPI and PPI inflation: same formula, different index"}, "domain_consistency")
add_edge(e_annfv, e_annpv, "CONSISTENCY", {"reason": "FV and PV of annuity: inverse perspectives on same cash flow"}, "domain_consistency")
add_edge(e_ar1, e_ar1v2, "CONSISTENCY", {"reason": "Two implementations of the same AR(1) model"}, "domain_consistency")
add_edge(e_amihud, e_amivest, "CONSISTENCY", {"reason": "Inverse liquidity measures: ILLIQ vs LR"}, "domain_consistency")
add_edge(e_dtib, e_dtin, "CONSISTENCY", {"reason": "Same DTI formula, gross vs net income"}, "domain_consistency")
add_edge(e_amopt, e_asian, "CONSISTENCY", {"reason": "Both option pricing; American vs Asian exotic"}, "domain_consistency")
add_edge(e_amopt, e_barrier, "CONSISTENCY", {"reason": "Both option pricing; American vs barrier exotic"}, "domain_consistency")
add_edge(e_adl, e_ao, "CONSISTENCY", {"reason": "Both technical volume/momentum oscillators"}, "domain_consistency")

# --- CONFLICTS edges (confusion pairs) ---
add_edge(e_ar, e_alpha, "CONFLICTS", {"reason": "Active return (raw) vs alpha (risk-adjusted)"}, "confusion_pair")
add_edge(e_accint, e_aeg, "CONFLICTS", {"reason": "Both use 'return' but in different domains"}, "confusion_pair")
add_edge(e_amihud, e_amivest, "CONFLICTS", {"reason": "Inverse measures — students apply the wrong direction"}, "confusion_pair")
add_edge(e_apr, e_cagr, "CONFLICTS", {"reason": "APR is nominal; CAGR compounds — commonly confused"}, "confusion_pair")
add_edge(e_dtib, e_dtin, "CONFLICTS", {"reason": "Gross vs net DTI — regulators differ on which to use"}, "confusion_pair")

# --- ENABLES edges ---
add_edge(e_ai, e_apv, "ENABLES", {"reason": "Balance sheet → APV decomposition"}, "prerequisite")
add_edge(e_atcod, e_apv, "ENABLES", {"reason": "After-tax cost of debt → tax shield PV"}, "prerequisite")
add_edge(e_ret, e_ar, "ENABLES", {"reason": "Must compute returns before active return"}, "prerequisite")
add_edge(e_ret, e_adf, "ENABLES", {"reason": "Returns needed for stationarity test"}, "prerequisite")
add_edge(e_adf, e_arima, "ENABLES", {"reason": "Stationarity test determines d in ARIMA"}, "prerequisite")
add_edge(e_adf, e_ar1, "ENABLES", {"reason": "Must confirm stationarity before fitting AR(1)"}, "prerequisite")
add_edge(e_annpv, e_apv, "ENABLES", {"reason": "Annuity PV used in APV tax shield calculation"}, "prerequisite")
add_edge(e_aturn, e_azs, "ENABLES", {"reason": "Asset turnover = X5 component of Z-score"}, "prerequisite")
add_edge(e_ai, e_aturn, "ENABLES", {"reason": "Total assets (from identity) needed for turnover"}, "prerequisite")
add_edge(e_approxpc, e_asw, "ENABLES", {"reason": "Duration/convexity needed for ASW spread estimation"}, "prerequisite")
add_edge(e_btexc, e_annvol, "ENABLES", {"reason": "Backtesting validates volatility models"}, "prerequisite")

# --- DOMAIN_EXCEPTION ---
add_edge(e_ald, e_ats, "DOMAIN_EXCEPTION", {"reason": "Actuarial vs rates — unrelated"}, "domain_exception")
add_edge(e_bkwd, e_azs, "DOMAIN_EXCEPTION", {"reason": "Commodities backwardation vs accounting Z-score"}, "domain_exception")

# --- OVERRIDES ---
add_edge(e_adjr2, e_adf, "OVERRIDES", {"reason": "Adj R² supersedes raw R² for model comparison"}, "model_selection")
add_edge(e_ar1v2, e_ar1, "OVERRIDES", {"reason": "Variant implementation supersedes original"}, "model_selection")

# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------

def build_graph_json() -> dict:
    eq_nodes = []
    for e in EQUATIONS:
        eq_nodes.append({
            "id": e.id,
            "label": "EquationNode",
            "func_name": e.func_name,
            "human_name": e.human_name,
            "formula": e.formula,
            "formal_definition": e.formal_definition,
            "domain": e.domain,
            "sub_domain": e.sub_domain,
            "variables": e.variables,
            "variable_definitions": e.var_definitions,
            "y_as_x": e.y_as_x,
            "review_status": e.review_status,
        })
    var_nodes = []
    for v in ALL_VARS.values():
        var_nodes.append({
            "id": f"var:{v.name}",
            "label": "VariableNode",
            "name": v.name,
            "definition": v.definition,
            "domain": v.domain,
        })
    edges_out = []
    for e in EDGES:
        edges_out.append({
            "from_id": e.from_id,
            "to_id": e.to_id,
            "type": e.edge_type,
            "properties": e.properties,
            "provenance": e.provenance,
        })
    return {"equations": eq_nodes, "variables": var_nodes, "edges": edges_out}


def build_cypher(graph: dict) -> str:
    lines: list[str] = []
    lines.append("// ===== Tracer KB Demo Graph — 20 Equations =====")
    lines.append("// Auto-generated by demo/mock_graph.py\n")

    # Equation nodes
    lines.append("// --- EquationNodes ---")
    for eq_n in graph["equations"]:
        safe = lambda s: s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ")
        lines.append(
            f"MERGE (e:EquationNode {{item_id: '{eq_n['id']}'}}) "
            f"SET e.func_name = '{safe(eq_n['func_name'])}', "
            f"e.name = '{safe(eq_n['human_name'])}', "
            f"e.formula = '{safe(eq_n['formula'])}', "
            f"e.formal_definition = '{safe(eq_n['formal_definition'])}', "
            f"e.domain = '{safe(eq_n['domain'])}', "
            f"e.sub_domain = '{safe(eq_n['sub_domain'])}', "
            f"e.review_status = '{eq_n['review_status']}', "
            f"e.y_as_x = {eq_n['y_as_x']};"
        )
    lines.append("")

    # Variable nodes
    lines.append("// --- VariableNodes ---")
    for vn in graph["variables"]:
        safe = lambda s: s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ")
        lines.append(
            f"MERGE (v:VariableNode {{name: '{safe(vn['name'])}'}}) "
            f"SET v.definition = '{safe(vn['definition'])}', "
            f"v.domain = '{safe(vn['domain'])}';"
        )
    lines.append("")

    # Edges
    lines.append("// --- Edges ---")
    edge_type_cypher = {
        "USES_VARIABLE": ("EquationNode", "item_id", "VariableNode", "name"),
        "SHARED_VARIABLE": ("EquationNode", "item_id", "EquationNode", "item_id"),
        "DEPENDENCY": ("EquationNode", "item_id", "EquationNode", "item_id"),
        "FEEDS_INTO": ("EquationNode", "item_id", "EquationNode", "item_id"),
        "CONSISTENCY": ("EquationNode", "item_id", "EquationNode", "item_id"),
        "CONFLICTS": ("EquationNode", "item_id", "EquationNode", "item_id"),
        "ENABLES": ("EquationNode", "item_id", "EquationNode", "item_id"),
        "DOMAIN_EXCEPTION": ("EquationNode", "item_id", "EquationNode", "item_id"),
        "OVERRIDES": ("EquationNode", "item_id", "EquationNode", "item_id"),
    }
    for e in graph["edges"]:
        et = e["type"]
        from_id = e["from_id"]
        to_id = e["to_id"]
        if et == "USES_VARIABLE":
            var_name = to_id.replace("var:", "")
            safe_var = var_name.replace("'", "\\'")
            lines.append(
                f"MATCH (e:EquationNode {{item_id: '{from_id}'}}), "
                f"(v:VariableNode {{name: '{safe_var}'}}) "
                f"MERGE (e)-[:USES_VARIABLE]->(v);"
            )
        else:
            props_str = ""
            if e.get("properties"):
                pairs = ", ".join(
                    f"{k}: '{v.replace(chr(39), chr(92)+chr(39))}'"
                    for k, v in e["properties"].items()
                )
                props_str = f" {{{pairs}}}"
            lines.append(
                f"MATCH (a:EquationNode {{item_id: '{from_id}'}}), "
                f"(b:EquationNode {{item_id: '{to_id}'}}) "
                f"MERGE (a)-[:{et}{props_str}]->(b);"
            )
    return "\n".join(lines)


def main() -> None:
    graph = build_graph_json()

    json_path = OUT_DIR / "graph.json"
    with open(json_path, "w") as f:
        json.dump(graph, f, indent=2)

    cypher_path = OUT_DIR / "neo4j_import.cypher"
    cypher = build_cypher(graph)
    with open(cypher_path, "w") as f:
        f.write(cypher)

    # Summary
    domains = {}
    for eq_n in graph["equations"]:
        d = eq_n["domain"]
        domains[d] = domains.get(d, 0) + 1

    edge_types = {}
    for e in graph["edges"]:
        et = e["type"]
        edge_types[et] = edge_types.get(et, 0) + 1

    print("=" * 60)
    print("TRACER KB DEMO GRAPH")
    print("=" * 60)
    print(f"Equation nodes:  {len(graph['equations'])}")
    print(f"Variable nodes:  {len(graph['variables'])}")
    print(f"Total edges:     {len(graph['edges'])}")
    print()
    print("Domains:")
    for d, c in sorted(domains.items(), key=lambda x: -x[1]):
        print(f"  {d}: {c}")
    print()
    print("Edge types:")
    for et, c in sorted(edge_types.items(), key=lambda x: -x[1]):
        print(f"  {et}: {c}")
    print()
    print(f"Written: {json_path}")
    print(f"Written: {cypher_path}")
    print()
    print("Paste neo4j_import.cypher into Neo4j Browser to load the graph.")


if __name__ == "__main__":
    main()
