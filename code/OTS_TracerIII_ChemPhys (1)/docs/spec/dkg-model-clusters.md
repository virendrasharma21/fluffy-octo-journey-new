# DKG Model Clusters — Draft Enumeration

## §0 Status

Draft v1 for human review before phase 4 enrichment runs. Referenced by [dkg-pipeline.md §5](dkg-pipeline.md#5-enrichment-loop-contract).

## §1 Purpose

Model Clusters (`modcluster:` prefix) are first-class graph nodes representing families of models that share mathematical machinery, defining assumptions, and failure modes. They exist because finance practitioners reason about models in families — you don't learn Black-Scholes in isolation; you learn the closed-form option pricing family and BSM is your representative member.

Clusters enable two things individual model nodes can't:

1. **Cluster-level test case generation** — slicer can ask "which cluster member is appropriate for this problem?" instead of "apply this specific model."
2. **Cluster failure modes** — conditions under which *no* member of the cluster works, signaling the agent should switch to a different cluster entirely.

## §2 Cluster node fields

Per [dkg-pipeline.md §3](dkg-pipeline.md#3-snapshot-format):

```
ModelClusterNode {
  node_id: "modcluster:closed-form-option-pricing"
  node_type: "modcluster"
  name: string
  aliases: [string]
  defining_assumptions: [AssumptionRef]        // shared by all members
  mathematical_core: string                    // prose description + LaTeX where applicable
  mathematical_core_provenance: FieldProvenance
  members: [{model_id, distinguishing_characteristic, provenance}]
  evolution_chronology: [{step_index, model_id, problem_solved, year, source}]
  common_calibration: string                   // how any member is calibrated
  calibration_provenance: FieldProvenance
  cluster_level_test_cases: [CanonicalScenario]
  cluster_failure_modes: [{condition, consequence, alternative_cluster_id, source}]
  production_usage_status: string              // industry standard / historical / niche / deprecated
  domain: [domain_id]
  provenance: FieldProvenance
}
```

## §3 The 25 clusters

Grouped by broad area. Each entry lists: identity, members, distinguishing variants, evolution story, and the failure condition under which the cluster as a whole breaks down.

### Derivatives pricing — closed-form

**1. `modcluster:closed-form-equity-options`**
- Members: BSM, Merton-with-dividends, Black-76 (futures options), Garman-Kohlhagen (FX options)
- Shared assumptions: GBM dynamics, constant volatility, continuous trading, no transaction costs
- Evolution: BSM 1973 → Merton 1973 (dividends) → Black 1976 (futures) → Garman-Kohlhagen 1983 (FX)
- Cluster failure: vol surface smile/skew, jump risk, illiquid underlyings

**2. `modcluster:stochastic-volatility`**
- Members: Heston, 3/2, Hull-White-SV, SABR
- Shared assumptions: volatility follows its own stochastic process correlated with asset
- Evolution: Hull-White 1987 → Heston 1993 → SABR 2002 (Hagan)
- Cluster failure: extreme regime changes, correlation breakdowns

**3. `modcluster:local-volatility`**
- Members: Dupire local vol, parameterized local vol surfaces
- Shared assumptions: vol is a deterministic function of spot and time calibrated to vanilla prices
- Evolution: Dupire 1994 → parameterized variants (Andreasen-Huge)
- Cluster failure: dynamics don't match empirical vol behavior (forward smile is too flat)

**4. `modcluster:jump-diffusion`**
- Members: Merton jump-diffusion, Kou, Variance Gamma, CGMY
- Shared assumptions: asset dynamics include discrete jumps with specified intensity and size distribution
- Evolution: Merton 1976 → Kou 2002 → VG (Madan-Seneta 1990)
- Cluster failure: calibration instability, path-dependent exotics where jump timing matters

### Derivatives pricing — numerical

**5. `modcluster:lattice-methods`**
- Members: Cox-Ross-Rubinstein binomial, trinomial tree, Leisen-Reimer, implied tree
- Shared assumptions: discretized asset dynamics, no-arbitrage at each node
- Evolution: CRR 1979 → trinomial (Boyle 1986) → Leisen-Reimer 1996 → implied trees (Derman-Kani 1994)
- Cluster failure: high-dimensional problems (curse of dimensionality), continuous monitoring features

**6. `modcluster:finite-difference-pde`**
- Members: explicit, implicit, Crank-Nicolson, ADI, operator splitting
- Shared assumptions: discretize the PDE on a grid, march backward in time
- Evolution: explicit → Crank-Nicolson (1947) → ADI for multi-asset
- Cluster failure: path-dependent features, high dimensions, discontinuous payoffs

**7. `modcluster:monte-carlo-pricing`**
- Members: standard MC, low-discrepancy (Sobol/Halton), Longstaff-Schwartz (American), multilevel MC
- Shared assumptions: sample paths under risk-neutral measure, average discounted payoffs
- Evolution: MC 1977 (Boyle) → low-discrepancy → Longstaff-Schwartz 2001 → MLMC 2008 (Giles)
- Cluster failure: early-exercise in high dimensions, path-dependent barriers with low hit probability

### Interest rate modeling

**8. `modcluster:short-rate-equilibrium`**
- Members: Vasicek, CIR (Cox-Ingersoll-Ross), Dothan
- Shared assumptions: short rate follows a specified SDE, term structure derived endogenously
- Evolution: Vasicek 1977 → CIR 1985
- Cluster failure: cannot match arbitrary initial term structure, negative rates in Vasicek

**9. `modcluster:short-rate-no-arbitrage`**
- Members: Ho-Lee, Hull-White (one-factor), Black-Derman-Toy, Black-Karasinski
- Shared assumptions: short rate is fit to match the initial yield curve, optionally vol structure
- Evolution: Ho-Lee 1986 → Black-Derman-Toy 1990 → Hull-White 1990 → Black-Karasinski 1991
- Cluster failure: cannot match forward vol surface, only one factor

**10. `modcluster:forward-rate-models`**
- Members: HJM (Heath-Jarrow-Morton), LMM/BGM (LIBOR Market Model)
- Shared assumptions: model entire forward curve dynamics directly
- Evolution: HJM 1992 → BGM 1997 (Brace-Gatarek-Musiela)
- Cluster failure: non-Markovian, computationally expensive, calibration complexity

### Credit risk

**11. `modcluster:structural-credit`**
- Members: Merton 1974, Black-Cox (first-passage), KMV/Moody's Analytics, CreditGrades
- Shared assumptions: default triggered when firm asset value crosses a threshold
- Evolution: Merton 1974 → Black-Cox 1976 → KMV 1990s → CreditGrades 2002
- Cluster failure: cannot capture short-term default spreads, opaque firm value process

**12. `modcluster:reduced-form-credit`**
- Members: Jarrow-Turnbull, Duffie-Singleton, Hull-White credit
- Shared assumptions: default is an exogenous stopping time with intensity process
- Evolution: Jarrow-Turnbull 1995 → Duffie-Singleton 1999
- Cluster failure: no mechanistic link to fundamentals, poor stress-regime behavior

**13. `modcluster:credit-portfolio-correlation`**
- Members: Gaussian copula, t-copula, Archimedean copulas, factor copulas
- Shared assumptions: marginal default distributions linked via a copula function
- Evolution: Gaussian 1998 → base correlation for CDOs → factor copulas post-2008
- Cluster failure: documented catastrophically in 2008 mortgage crisis; correlation regime shift

### Factor / equity models

**14. `modcluster:linear-factor-models`**
- Members: CAPM, APT, Fama-French 3-factor, Carhart 4-factor, Fama-French 5-factor, q-factor
- Shared assumptions: returns are linear functions of systematic factors plus idiosyncratic noise
- Evolution: CAPM 1964 → APT 1976 → FF3 1993 → Carhart 1997 → FF5 2015 → q-factor 2015
- Cluster failure: factor zoo concerns, unstable out-of-sample, regime-dependent loadings

**15. `modcluster:equity-valuation-dcf-family`**
- Members: DCF, Gordon growth, multi-stage DDM, APV, EVA, Residual Income
- Shared assumptions: value = PV of future cash flows at appropriate discount rate
- Evolution: Williams 1938 → Gordon 1962 → APV (Myers 1974) → EVA 1991 → RI (Ohlson 1995)
- Cluster failure: terminal value sensitivity, growth assumption fragility, negative cash flows

**16. `modcluster:relative-valuation`**
- Members: comparable company multiples, precedent transactions, sum-of-the-parts
- Shared assumptions: value inferred from market-observed prices of similar assets
- Evolution: multiples as long as there's been trading; precedent transactions formalized in M&A
- Cluster failure: no true comparables, market-wide mispricing, definitional differences across firms

### Portfolio and risk

**17. `modcluster:portfolio-optimization`**
- Members: Markowitz mean-variance, Black-Litterman, robust MV, risk parity, hierarchical risk parity
- Shared assumptions: optimize a portfolio objective subject to constraints
- Evolution: Markowitz 1952 → Black-Litterman 1992 → robust MV 2000s → risk parity → HRP 2016
- Cluster failure: non-Gaussian returns, regime-dependent covariance, estimation error

**18. `modcluster:var-and-coherent-risk`**
- Members: historical VaR, parametric VaR, Monte Carlo VaR, Expected Shortfall, spectral risk measures
- Shared assumptions: quantify potential loss over a horizon at a confidence level
- Evolution: VaR 1994 (J.P. Morgan RiskMetrics) → ES 1997 (Artzner et al.) → spectral measures
- Cluster failure: tail event extrapolation, Basel 2 → Basel 3 transition from VaR to ES

**19. `modcluster:econometric-time-series`**
- Members: ARIMA, ARCH, GARCH family (EGARCH, GJR-GARCH, FIGARCH), state-space/Kalman, VAR
- Shared assumptions: time-series dynamics captured by a specified statistical process
- Evolution: AR/MA 1920s → Box-Jenkins 1970 → ARCH 1982 (Engle) → GARCH 1986 (Bollerslev)
- Cluster failure: structural breaks, regime shifts not captured by constant parameters

### Actuarial and insurance

**20. `modcluster:life-contingent-actuarial`**
- Members: classical reserving (net premium), gross premium reserving, Thiele's equation, cohort mortality models
- Shared assumptions: mortality follows a specified life table or parametric model
- Evolution: classical life tables 17th century → Thiele 1875 → Lee-Carter 1992 for mortality forecasting
- Cluster failure: longevity risk divergence from assumed tables, selection effects

**21. `modcluster:pc-insurance-pricing`**
- Members: pure premium, loss development (chain ladder), Bornhuetter-Ferguson, generalized linear models
- Shared assumptions: loss frequencies and severities are statistically stationary conditional on exposure
- Evolution: chain ladder → BF 1972 → GLMs for pricing 1990s
- Cluster failure: catastrophe risk, climate change, systemic correlated losses

### Structured / securitized

**22. `modcluster:mortgage-prepayment`**
- Members: PSA curve, OAS models, refinance-incentive models, burnout models
- Shared assumptions: prepayments follow a speed curve or incentive function
- Evolution: PSA 1985 → OAS in the 1990s → refinance elasticity models → burnout
- Cluster failure: behavior breaks under unprecedented rate regimes or policy interventions

**23. `modcluster:cdo-waterfall-simulation`**
- Members: cash flow waterfalls, OC/IC trigger models, tranche loss distributions
- Shared assumptions: deterministic waterfall rules applied to simulated default losses
- Evolution: classic MBS waterfalls → CDO waterfalls → post-2008 rating methodology
- Cluster failure: correlation assumption errors, tail default clustering

### Accounting and fundamental analysis

**24. `modcluster:financial-distress-prediction`**
- Members: Altman Z-score, Ohlson O-score, Beneish M-score (earnings manipulation)
- Shared assumptions: accounting ratios are predictive signals of distress or manipulation
- Evolution: Altman 1968 → Ohlson 1980 → Beneish 1999
- Cluster failure: industry-specific applicability, gaming the inputs

**25. `modcluster:fundamental-factor-investing`**
- Members: quality factor, momentum factor, value factor, low-volatility factor
- Shared assumptions: risk-adjusted returns accrue to characteristics identifiable from accounting + price data
- Evolution: value (Graham-Dodd) → momentum (Jegadeesh-Titman 1993) → quality (various) → low-vol
- Cluster failure: factor crowding, regime-dependent payoffs, rebalancing cost

## §4 Enrichment strategy for clusters

During pass 8 of the enrichment loop:

1. Load this draft document as a structured input (manual parse into a cluster spec list).
2. For each cluster, RAG over the textbook corpus to retrieve:
   - The historical origin paper and its key contribution
   - The defining mathematical machinery (equations, PDEs, measure changes)
   - Documented failure episodes
   - Current production usage status
3. Resolve each member model's `node_id` in the DKG by fuzzy matching `name`, `aliases`, and `func_name` fields. Record unresolved members as warnings.
4. Emit `modcluster:*` nodes with fully populated fields + `FieldProvenance` for each.
5. Emit `MEMBER_OF_CLUSTER` edges from each resolved model node to its cluster.
6. Emit `CLUSTER_EVOLUTION`, `CLUSTER_COMPETES_WITH`, and `CLUSTER_PREREQUISITE` edges between clusters where the relationships are explicit in textbooks.

## §5 Review checklist

Before phase 4 pass 8 runs, a human should verify:

- [ ] Are there clusters missing from this list that belong in the DKG?
- [ ] Are any members miscategorized? (A model that belongs to cluster X is listed under cluster Y.)
- [ ] Is the evolution chronology historically accurate?
- [ ] Are the cluster failure modes ones you'd teach an agent to recognize?
- [ ] Should any cluster be split into sub-clusters (e.g., splitting "closed-form-equity-options" into vanilla and barrier)?
- [ ] Should any clusters be merged (e.g., combining structural and reduced-form credit under a parent cluster)?

Feedback comes back as edits to this document. The enrichment pass reads the approved version.

## §6 Non-goals

- **Complete coverage of every published financial model.** The clusters cover the ~80% of finance that test cases will realistically draw from.
- **Automatic cluster discovery.** Clusters are human-curated because the family taxonomy is a judgment call, not a computation.
- **Cluster-within-cluster hierarchy.** Nesting is intentionally flat to keep the viewer simple. If a cluster gets too big it gets split.
