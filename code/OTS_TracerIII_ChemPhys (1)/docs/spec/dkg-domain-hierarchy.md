# DKG Domain Hierarchy — Draft

## §0 Status

Draft v1 for human review. Referenced by [dkg-pipeline.md §5](dkg-pipeline.md#5-enrichment-loop-contract) pass 8.

## §1 Purpose

The current DKG has 32 flat domain strings with empty `parent_domain` and `child_domains` fields. A proper hierarchy gives the slicer precise routing for test cases — "agent should understand capital structure" should pull from a specific sub-domain, not the entire corporate-finance category. A hierarchy also enables `DOMAIN_BRIDGE` edges that encode the cross-domain knowledge required for realistic problems like convertible bonds (fixed income + equity options) or pension LDI (actuarial + capital markets).

## §2 Target hierarchy

Three-level structure. Level 1 is the broad area (10 roots). Level 2 is the specialization (33 children). Level 3 is the specific topic (~90 leaves). The 32 current DKG domain strings are mapped to specific level-2 or level-3 slots.

### Root: Quantitative Finance

**Derivatives & Structured Products**
- Equity derivatives
  - Vanilla equity options (BSM, Merton, Greeks)
  - Exotic equity options (barriers, lookbacks, Asians, cliquets)
  - Variance derivatives (variance swaps, vol targeting)
- Rates derivatives
  - Interest rate swaps and cross-currency swaps
  - Swaptions and caps/floors
  - Constant maturity products
- Credit derivatives
  - Credit default swaps
  - Synthetic CDOs and tranches
  - Total return swaps
- FX derivatives
  - Vanilla FX options (Garman-Kohlhagen family)
  - FX exotics and barrier options
- Commodity derivatives
  - Energy derivatives
  - Agricultural and metals

**Fixed Income**
- Government bonds
- Investment grade corporate bonds
- High yield and distressed
- Municipal and tax-exempt
- Structured fixed income
  - Agency MBS
  - Non-agency RMBS
  - ABS (auto, credit card, student loan)
  - CLOs and corporate CDOs

**Quantitative Risk**
- Market risk (VaR, ES, stress testing)
- Credit risk
  - Structural credit modeling
  - Reduced-form credit modeling
  - Credit portfolio correlation
- Liquidity risk (market and funding)
- Operational risk (economic capital)
- Counterparty credit risk (CVA, DVA, FVA, MVA)

**Quantitative Portfolio Management**
- Factor investing and smart beta
- Systematic strategies
- Portfolio construction and optimization
- Performance attribution and measurement

### Root: Corporate Finance

**Valuation**
- DCF family (DCF, APV, residual income, EVA)
- Relative valuation and multiples
- LBO and buyout modeling
- M&A valuation and accretion/dilution

**Capital Structure**
- Optimal capital structure theory
- Debt instruments and covenants
- Equity issuance and buybacks

**Capital Budgeting**
- NPV and IRR
- Real options in capital budgeting
- Project risk analysis

**Payout Policy**
- Dividend policy
- Share repurchases
- Signaling and clientele effects

### Root: Accounting & Financial Statement Analysis

**Statement Analysis**
- Balance sheet analysis
- Income statement and profitability analysis
- Cash flow analysis
- DuPont decomposition and ratio analysis

**Valuation-Adjacent Accounting**
- Earnings quality assessment
- Accruals and manipulation detection (Beneish M)
- Distress prediction (Altman Z, Ohlson O)

**Accounting Standards**
- IFRS framework
- US GAAP framework
- Revenue recognition
- Lease accounting

### Root: Banking & Treasury

**Consumer and Commercial Lending**
- Loan origination and underwriting
- Portfolio credit risk
- Provisioning and expected loss

**Treasury and ALM**
- Asset-liability management
- Liquidity management and LCR/NSFR
- Funds transfer pricing

**Project Finance**
- Infrastructure project evaluation
- Debt service coverage analysis

### Root: Actuarial & Insurance

**Life Insurance**
- Mortality modeling and life tables
- Product pricing (term, whole life, universal)
- Reserving and embedded value

**P&C Insurance**
- Loss reserving (chain ladder, BF, GLM)
- Catastrophe modeling
- Reinsurance pricing

**Pensions and Retirement**
- Pension liability valuation
- Liability-driven investing
- Longevity risk management

### Root: Private Markets

**Private Equity & Venture Capital**
- Buyout modeling (LBO)
- Venture valuation (VC method, scorecard, comparable)
- Carry and fund economics

**Real Estate Finance**
- Commercial real estate valuation
- Mortgage-backed finance
- REIT valuation

**Infrastructure & Project Finance**

### Root: Market Microstructure & Trading

**Execution and Transaction Cost Analysis**
- Market impact models
- Optimal execution (Almgren-Chriss)
- Slippage and implementation shortfall

**High-Frequency and Algorithmic Trading**
- Order book dynamics
- Market making strategies

**Liquidity and Market Design**

### Root: Econometrics & Time Series Finance

**Classical Time Series**
- ARIMA and Box-Jenkins
- State-space and Kalman filtering
- Vector autoregression (VAR)

**Financial Volatility Modeling**
- ARCH/GARCH family
- Stochastic volatility estimation
- Realized volatility

**Cross-sectional Asset Pricing**
- Fama-French regressions
- Risk-based anomaly tests

### Root: Regulation & Compliance

**Prudential Regulation**
- Basel framework (I, II, III, IV)
- Capital adequacy
- Liquidity coverage

**Market Conduct**
- MiFID II
- Dodd-Frank Title VII

**Accounting Regulation**
- SEC disclosure requirements
- FASB and IASB standards

## §3 Mapping the existing 32 domains

From `data/graph/dkg_enriched.json` domain strings:

| Current DKG Domain | Mapped Level-2 / Level-3 Parent |
|---|---|
| Derivatives, options & volatility | Quant Finance > Derivatives > Equity derivatives |
| Accounting & financial statement analysis | Accounting > Statement Analysis |
| Asset management & portfolio optimization | Quant Finance > Portfolio Management |
| Technical analysis & chart-based indicators | Econometrics > Cross-sectional Asset Pricing (weak fit) |
| Corporate finance, valuation & capital budgeting | Corporate Finance (parent) |
| Market risk & volatility modeling | Quant Risk > Market risk |
| Actuarial science & insurance | Actuarial & Insurance (parent) |
| Banking, consumer lending & project finance | Banking & Treasury > Consumer/Commercial Lending |
| Fixed income, bonds & credit markets | Fixed Income (parent) |
| Credit risk, default modeling & credit portfolio | Quant Risk > Credit risk |
| Interest-rate modeling & term structures | Fixed Income > Government bonds (rate modeling belongs here) |
| Private equity, venture capital & LBO | Private Markets > PE/VC |
| Equity valuation & asset pricing | Corporate Finance > Valuation (DCF family overlap) |
| Structured finance & securitization | Fixed Income > Structured fixed income |
| Econometrics & time-series finance | Econometrics (parent) |
| Performance measurement & attribution | Quant Finance > Portfolio Management > Performance attribution |
| Liquidity risk, market liquidity & execution cost | Market Microstructure > Liquidity |
| Commodities, futures & hedging | Quant Finance > Derivatives > Commodity derivatives |
| Treasury, ALM & balance-sheet management | Banking & Treasury > Treasury and ALM |
| Real estate finance & mortgages | Private Markets > Real Estate Finance |
| ... (12 more, see code for exact list) | (mapped during enrichment pass 8) |

## §4 DOMAIN_BRIDGE edges

These are the cross-domain bridges the enrichment loop should create. Each bridge points to test cases that require knowledge from both domains.

| Domain A | Domain B | Bridge Topic | Required Knowledge |
|---|---|---|---|
| Corporate Finance > Valuation | Derivatives > Equity options | Convertible bonds | DCF + option pricing |
| Corporate Finance > Valuation | Derivatives > Equity options | Employee stock option expense | Option valuation + compensation accounting |
| Corporate Finance > Capital Budgeting | Derivatives > Equity options | Real options in capital budgeting | NPV + option valuation |
| Fixed Income | Quant Risk > Credit risk | Corporate bond pricing | Rate modeling + default modeling |
| Quant Portfolio Management | Quant Risk > Market risk | VaR-constrained portfolio optimization | MV optimization + tail risk |
| Accounting > Statement Analysis | Quant Risk > Credit risk | Financial statement analysis for creditworthiness | Ratio analysis + distress prediction |
| Actuarial > Life Insurance | Quant Finance > Portfolio Management | Embedded value calculation | Actuarial reserves + market-consistent valuation |
| Actuarial > Pensions | Fixed Income | Pension liability-driven investing | Liability discounting + fixed income cash flow matching |
| Banking > Treasury | Quant Risk > Market risk | Interest rate risk in banking book | ALM + rate sensitivity |
| Quant Risk > Market risk | Quant Risk > Liquidity risk | Liquidity-adjusted VaR | VaR methodology + liquidity haircuts |
| Corporate Finance > Capital Structure | Fixed Income | Credit spread models for corporates | Capital structure theory + credit pricing |
| Derivatives > Credit | Fixed Income > Structured | CDS-implied hazard rates for CLO modeling | CDS pricing + securitization cash flows |
| Private Equity > Buyout | Corporate Finance > Capital Structure | LBO feasibility and debt capacity | LBO mechanics + leverage limits |
| Market Microstructure > Execution | Quant Portfolio Management | Transaction cost-aware portfolio rebalancing | Impact models + portfolio optimization |

## §5 Enrichment strategy

During pass 8:

1. Load this draft as a structured hierarchy.
2. For each current DKG domain string, resolve it to a level-2 or level-3 node in the hierarchy. Create the hierarchy node if needed.
3. Populate `parent_domain` and `child_domains` on every existing domain.
4. Emit `DOMAIN_BRIDGE` edges from §4 above. For each bridge, RAG-retrieve textbook passages that describe the cross-domain problem and attach them as provenance.
5. Emit `DOMAIN_OVERLAPS` edges quantifying variable and equation sharing between any two domains that have at least 3 shared variables.

## §6 Review checklist

- [ ] Are the 10 root categories mutually exclusive and collectively exhaustive for finance?
- [ ] Are the level-2 children appropriately scoped?
- [ ] Are the 32 current DKG domains correctly mapped?
- [ ] Are the 14 listed domain bridges the most important ones? What's missing?
- [ ] Should any domain be in a different root? (e.g., "Technical analysis" is a poor fit for Econometrics; maybe it deserves its own niche root or gets dropped.)
- [ ] Is level 3 granular enough for test case routing, or too granular?
