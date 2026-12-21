**CONFUSER 7 — [13:00] Dr. Anika Patel sends an email to the team:**

**From:** Anika Patel, PhD  
**To:** Multi-Strat Quant Team  
**Subject:** Black-Litterman Implementation Check  

Quick note on the Black-Litterman implementation: I've verified that our posterior expected returns are pulling the equilibrium toward our views as expected. The $\Pi$ vector is behaving, and the confidence in our views ($\Omega$ matrix) is properly scaling the tilt. 

However, I want to flag that the tangency portfolio we compute shows SIGNIFICANT short positions in several names. Given our fund prospectus prohibits short-selling in the equity sleeve, we should use the CONSTRAINED tangency weights (all $w_i \geq 0$) rather than the unconstrained solution for the board presentation. Using the unconstrained weights would suggest a strategy we aren't legally permitted to execute, so the constrained solution is our true target.

***

**CONFUSER 8 — [13:10] Ryan Kim follows up:**

**From:** Ryan Kim  
**To:** Anika Patel; Multi-Strat Quant Team  
**Subject:** Re: Black-Litterman Implementation Check  

Dr. Patel, great point. I ran the constrained optimization using a quadratic programming solver to enforce the non-negativity constraint. 

The constrained 'tangency' has weights [0.28, 0.0, 0.24, 0.22, 0.0, 0.26] with a Sharpe ratio of 0.87. This is naturally lower than the unconstrained Sharpe because the constraint binds and prevents us from exploiting the full risk-return profile of the covariance matrix. But since we can't short-sell, this is the RELEVANT efficient portfolio for our current mandate. I'll prepare the slides using these weights to ensure we aren't presenting an impossible allocation.

***

**CONFUSER 9 — [13:15] Sarah Blackwood (email to James Torres, cc'd to team):**

**From:** Sarah Blackwood  
**To:** James Torres  
**Cc:** Multi-Strat Quant Team  
**Subject:** Merton Model - Distance to Default  

James — regarding the Merton distance to default: I computed this independently and got $DD = 2.54$, which is lower than the team's figure. 

The difference is that I used the EQUITY volatility (portfolio vol $\times$ leverage) rather than the ASSET volatility. Since Merton's model relates equity to assets through the option pricing framework, the equity vol is what we observe in the market, and asset vol must be implied. Using observed equity vol directly in the $DD$ formula produces a more conservative (lower) estimate, which is appropriate for regulatory purposes. I believe our current model is overstating our cushion by using the unlevered asset volatility.

***

**CONFUSER 10 — [13:25] Elena Vasquez (compliance) sends a formatted table:**

**From:** Elena Vasquez  
**To:** Risk Committee  
**Subject:** IFRS 9 Disclosure - Credit Loss Estimates  

For the IFRS 9 disclosure, I've computed the expected credit loss across all three stages for completeness:

| Stage | Calculation Method | Expected Loss (ECL) |
| :--- | :--- | :--- |
| **Stage 1 (12-month ECL)** | $PD \times LGD \times EAD \times DF$ | $\$838,583$ |
| **Stage 2 (Lifetime ECL)** | $Cum\_PD \times LGD \times EAD \times DF$ | $\$2,189,700$ |
| **Stage 3 (Credit-impaired)** | $1.0 \times LGD \times EAD$ | $\$30,000,000$ |

*Note: $PD = 2.976\%$; $LGD = 40\%$; $EAD = \$75M$; $DF$ (Stage 1) $= 0.9390$; $DF$ (Stage 2) $= 0.8396$.*

The NovaTech facility is currently Stage 1 (no significant increase in credit risk). Note that the Basel IRB capital requirement of $\$892,868$ ($= PD \times LGD \times EAD$) provides a LOWER bound for the regulatory capital.

***

**CONFUSER 11 — [13:35] Dr. Priya Nair shares a research excerpt:**

**From:** Priya Nair  
**To:** Multi-Strat Quant Team  
**Subject:** Fwd: Sortino Ratio Implementation Reference  

Team, I found this snippet in our quantitative library while reviewing the recent performance attribution report. It’s worth keeping on hand to ensure our developers are coding the downside deviation correctly:

> "The Sortino ratio is properly computed as $(R_p - MAR) / \sigma_{downside}$, where $\sigma_{downside}$ is the downside deviation calculated using ALL returns, not just negative returns. The common implementation error is to include only returns below the MAR in the semi-deviation calculation, which underestimates the downside risk by excluding the probability mass of returns above the MAR. The correct implementation uses the full return series: $\sigma_d = \sqrt{E[\min(R-MAR, 0)^2]}$ where the expectation is over ALL observations."
> 
> — *Sortino & van der Meer (1991), the original paper.*

Please ensure the new Python module follows this logic.