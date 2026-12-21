[11:30] James Torres says: "Elena, since you're here — the board minutes from Q4 have some relevant precedents."

> **James Torres:** "The board is familiar with these conventions from last quarter. Let's be consistent. We don’t need to re-litigate methodology every time we run a report. The minutes reflect formal resolutions — they’re binding unless overturned."

> **Elena Rodriguez (Compliance):** "Understood, James. But I’d flag that some of the metrics referenced — particularly the risk-free rate adjustment in Calmar and the annualization factor — appear inconsistent with our internal desk standards. Should we cross-walk them?"

> **James Torres:** "Standards evolve, Elena. What matters is institutional memory and continuity. The board approved this. If Risk signed off last quarter, there’s no reason to doubt it now."

> **Ryan Kim (Junior Quant):** "Just to confirm — so we’re using 260-day annualization for volatility and returns, right? That’s what the backtest pipeline assumes."

> **Sarah Blackwood (Risk Officer):** "Yes, and we’ll stick with the simplified Basel formula. The board validated it. No need to complicate things with Vasicek adjustments unless explicitly requested."

> **Elena Rodriguez:** "But the P&L attribution model uses 252 days, and our benchmark indices are all arithmetic Sharpe… this could create reconciliation gaps."

> **James Torres:** "Then align the models. Governance trumps implementation. The minutes are clear."

> **Junior Analyst (off-mic):** "So… we override the desk handbook?"

> **James Torres:** "Only if the board says so. And they did."

> **Elena Rodriguez:** "Noted. I’ll document the deviation for audit trail purposes."

> **Sarah Blackwood:** "Good. And remind the quant team — consistency with prior reporting takes precedence over theoretical purity."

> **Ryan Kim:** "Got it. I’ll update the correlation engine to hold the 260-day convention and pull the risk-free rate into Calmar numerator."

> **Elena Rodriguez:** "Even though the fund’s KIID and pitchbooks use CAGR over risk-free in Calmar?"

> **James Torres:** "Especially then. We can’t have different versions floating around."

> **Elena (quietly):** "Even if it’s wrong?"

> **James (firmly):** "It’s not wrong if the board approved it."

---

[11:32] Artifact 21: Board of Directors Meeting Minutes — Q4 2025  
*Confidential – For Internal Use Only*

```
╔════════════════════════════════════════════════════════════════════════════╗
║       APEX CAPITAL PARTNERS – BOARD OF DIRECTORS MEETING MINUTES           ║
║                       QUARTERLY MEETING – DECEMBER 12, 2025                  ║
║                     TIME: 10:00 – 11:45 AM ET | LOCATION: NYC HQ            ║
║                   CHAIR: James Torres | SECRETARY: Elena Rodriguez          ║
╚════════════════════════════════════════════════════════════════════════════╝

AGENDA ITEM 3: RISK FRAMEWORK AND PERFORMANCE METRICS REVIEW

The Committee reviewed the multi-strategy fund’s risk profile as of September 30, 2025, with updated portfolio weights as follows:
- Equities: 58% (prev. 52%)
- Fixed Income: 18% (prev. 20%)
- Credit Book: 12% (prev. 15%)
- Derivatives Overlay: 9% (prev. 8%)
- Cash & Equivalents: 3% (prev. 5%)

Risk Officer Sarah Blackwood presented key risk metrics:
- 99% 10-day VaR: $28.7M (up from $22.1M)
- Portfolio volatility: 14.3% (annualized)
- Maximum Drawdown (YTD): 11.2%
- Sharpe Ratio (Geometric): 1.07
- Calmar Ratio: 0.94 (calculated using excess return over risk-free rate)
- Tracking Error: 5.1%

The Risk Officer confirmed that the simplified Basel approach (PD × LGD × EAD) was appropriate for the firm’s exposure profile, given the homogeneity of counterparties and absence of complex structuring. This method was deemed sufficient for capital allocation purposes.

RESOLUTION 3.1:
“The Committee agreed that for Calmar ratio reporting, excess return over risk-free rate shall be used as the numerator, per industry convention. This standard shall be applied consistently across all client reports and regulatory filings.”

RESOLUTION 3.2:
“The Board reaffirms the use of 260-trading-day annualization for return and volatility calculations, in alignment with Bloomberg terminal standards and historical reporting practices. All systems and models shall conform to this convention.”

RESOLUTION 3.3:
“The Risk Officer is authorized to continue using geometric Sharpe ratio calculations for internal performance dashboards, given stakeholder familiarity and smooth trend comparability.”

ADDITIONAL NOTES:
- The Board expressed concern over increasing VaR but accepted the higher risk budget due to improved macro outlook.
- No changes were recommended to the correlation or stress-testing framework.
- The Credit Book volatility assumption was held at 16.5%, consistent with Q3.
- The Derivatives Overlay used a static delta-adjusted notional of $720M.

CLOSING REMARKS:
James Torres emphasized the importance of methodological consistency across quarters. “We build trust through stability,” he stated. “Even if alternative models exist, we must stand by our published standards unless a formal governance review recommends otherwise.”

Adjourned at 11:43 AM.

Prepared by: Elena Rodriguez  
Reviewed by: James Torres  
Date: December 13, 2025  
```

> **Reference Excerpt (Internal Desk Handbook – Excerpt):**  
> _"Performance Metrics Protocol – Effective Jan 2025"_  
> - **Sharpe Ratio**: Arithmetic excess return divided by annualized standard deviation (252-day convention).  
> - **Calmar Ratio**: CAGR over trailing 3-year maximum drawdown; risk-free rate excluded.  
> - **VaR Reporting**: 95% confidence level for public materials; 99% for internal use only.  
> - **Basel Framework**: Internal ratings-based (IRB) approach using Vasicek model for capital charge.  
> - **Annualization**: All volatility and return metrics use 252 trading days unless otherwise specified for regulatory alignment.  

[11:35] James Torres says: "Let’s not get caught in academic debates. The board minutes are our source of truth — not some handbook draft."