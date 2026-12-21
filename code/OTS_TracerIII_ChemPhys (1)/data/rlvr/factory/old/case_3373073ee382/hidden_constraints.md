# Hidden Constraints — Case 3373073ee382

These 76 constraints must be satisfied by the model **without appearing in the prompt**.

1. EBIT = Revenue - Operating Expenses. Operating expenses must exclude interest expense and income tax expense to correctly compute EBIT as operating income.

2. Per the income statement structure in Fabozzi (p. 536), operating expenses include COGS, SG&A, depreciation, and amortization but exclude interest and taxes. If depreciation is included in operating_expenses, the result is EBIT (not EBITDA).

3. The output of this function (EBIT) must equal the output of ebit_from_base_values (net_income + interest + taxes) for the same firm and period, providing a consistency check between top-down and bottom-up EBIT computation.

4. EBITDA = EBIT + Depreciation & Amortization. Since D&A is non-negative, EBITDA >= EBIT always holds.

5. EBIT used here must already include the deduction of D&A from revenue (i.e., D&A is embedded in operating expenses). Adding D&A back to EBIT effectively removes the non-cash charge, yielding a cash-flow-like operating metric.

6. EBITDA is commonly used as a proxy for operating cash flow in valuation multiples (EV/EBITDA), leveraged buyout analysis, and credit analysis, but it does not account for working capital changes or capital expenditures.

7. Revenue must be non-zero to avoid division by zero.

8. Operating profit margin = EBIT / Revenue. Per the Encyclopedia of Financial Models, this ratio is affected by the same factors as gross profit margin plus operating expenses such as lease expense, administrative expense, and advertising. It does not consider how operations are financed.

9. EBIT and revenue must be measured over the same fiscal period.

10. Operating margin ≥ net margin for the same period (since net income = EBIT − interest − taxes, and interest and taxes are typically non-negative). Operating margin ≤ gross margin.

11. EV and EBIT must be measured in the same currency and for the same fiscal period. EV is typically a point-in-time measure while EBIT is a flow measure over a period (TTM or fiscal year).

12. EV/EBIT is a firm-level (not per-share) multiple. It is capital-structure neutral in the numerator (EV includes both debt and equity claims) and tax-regime neutral in the denominator (EBIT is pre-tax). This makes it useful for cross-firm comparisons as noted in relative valuation methodology (Encyclopedia of Financial Models).

13. The multiple is only economically meaningful when EBIT is positive. Negative EBIT produces a negative multiple that is not interpretable in the standard valuation framework.

14. Interest coverage = EBIT / Interest Expense. A ratio of 1.0 means EBIT exactly covers interest; below 1.0 means the firm cannot cover interest from operating earnings.

15. Per the Encyclopedia of Financial Models (p. 560), the interest coverage ratio uses EBIT (not EBITDA or net income) as the measure of funds available to pay interest, because interest is paid before taxes and is itself a pre-interest expense.

16. This ratio is most meaningful for firms with outstanding debt. For firms with no debt (zero interest expense), the ratio is undefined. The fixed-charge coverage ratio extends this concept to include lease payments.

17. Credit rating agencies typically require minimum interest coverage ratios (e.g., >3x for investment grade). A ratio below 1.5x is generally considered distressed.

18. An ICR below 1.0 indicates the firm cannot cover its interest obligations from operating earnings. Lenders typically require ICR of at least 1.5x-3.0x as a loan covenant, depending on industry and credit quality.

19. This ratio applies to corporate entities or projects with debt financing. It is not applicable to equity-only financed entities. Some variants use EBITDA instead of EBIT in the numerator for a cash-flow-based coverage measure.

20. interest_expense must be strictly positive for a meaningful ratio. If the entity has no debt, the ratio is undefined.

21. FCFF = EBIT×(1−T) + D&A − Capex − ΔNWC. This is equivalent to NOPAT + D&A − Capex − ΔNWC = OCF − Gross Investment, per the Encyclopedia of Financial Models.

22. FCFF is the cash flow available to ALL capital providers (equity + debt). It is discounted at WACC to obtain firm value. This differs from FCFE which is available only to equity holders.

23. Interest expense is NOT deducted in FCFF because FCFF represents cash flows before financing decisions. The tax computation uses EBIT×(1−T), not (EBIT−Interest)×(1−T).

24. All inputs must be for the same fiscal period and on a consistent accounting basis.

25. Z = 1.2*(Working Capital/Total Assets) + 1.4*(Retained Earnings/Total Assets) + 3.3*(EBIT/Total Assets) + 0.6*(Market Cap/Total Liabilities) + 1.0*(Revenue/Total Assets). The coefficients are derived from Altman's 1968 multiple discriminant analysis.

26. The original Altman Z-score model was developed for publicly traded manufacturing companies. For private firms, the Z'-score replaces market cap with book value of equity. For non-manufacturing firms, the Z''-score omits the X5 (asset turnover) variable.

27. Z > 2.99 indicates the 'safe zone' (low bankruptcy probability); 1.81 ≤ Z ≤ 2.99 is the 'grey zone' (uncertain); Z < 1.81 is the 'distress zone' (high bankruptcy probability). These thresholds are from Altman's original 1968 study.

28. Total assets must equal total liabilities plus total shareholders' equity (accounting identity). Working capital = current assets − current liabilities. These balance sheet identities constrain the relationships among inputs.

29. EBIT is used rather than net income to provide a capital-structure-neutral and tax-neutral measure of operating profitability, enabling comparison across firms with different leverage and tax situations, as noted in the Encyclopedia of Financial Models discussion of basic earning power.

30. Capital employed must be strictly positive for the ratio to be defined and economically meaningful.

31. Capital employed is typically a point-in-time balance sheet figure or an average of beginning and ending period values; the function uses a single value, implying either a point-in-time or pre-averaged input.

32. ROCE is most meaningful for non-financial companies; for banks and insurance companies, the concept of capital employed differs significantly as discussed in Copeland, Koller, and Murrin.

33. The formula EBIT×(1−T) + D&A − Capex − ΔNWC is equivalent to NOPAT + D&A − Capex − ΔNWC, which equals OCF − Gross Investment. This matches the Encyclopedia of Financial Models definition: FCF = OCF − Gross investment in operating capital.

34. EBIT should be computed after depreciation (i.e., EBIT already reflects D&A as an expense). Adding D&A back converts NOPAT to an EBITDA-based cash flow before subtracting actual capital spending.

35. FCFF is the cash flow available to ALL capital providers (debt, equity, preferred). It is computed before any financing cash flows (interest, dividends, principal repayment). This distinguishes it from FCFE (free cash flow to equity).

36. Net working capital excludes cash, marketable securities, and notes payable per the Encyclopedia of Financial Models, as these are financial rather than operating items.

37. DFL > 1 when the firm has debt (fixed interest charges amplify EBIT changes into larger EPS changes). DFL = 1 for an all-equity firm with no fixed financial charges.

38. Both percentage changes must be measured over the same time period and from the same base level for the ratio to be meaningful.

39. The DFL formula assumes the firm has positive EBIT and positive EPS in the base period; otherwise the percentage changes and their ratio may be economically meaningless.

40. An alternative point-estimate DFL formula is EBIT / (EBIT - Interest), which avoids needing actual percentage changes. This function uses the empirical ratio approach instead.

41. Equity Check Multiple = Equity / EBITDA. This is related to the entry multiple and leverage: Equity/EBITDA = Entry Multiple − Net Debt/EBITDA (approximately).

42. A lower equity check multiple (e.g., 3x–4x EBITDA) indicates higher leverage and potentially higher equity returns but also higher risk. A higher equity check multiple (e.g., 6x–8x EBITDA) indicates a more conservatively financed deal.

43. ebitda_val must be strictly positive to avoid division by zero and to produce a meaningful ratio.

44. This metric is specific to leveraged buyout transactions and is used by PE sponsors and lenders to assess the equity cushion in the capital structure.

45. Entry Enterprise Value = Entry EBITDA × Entry Multiple. This determines the total acquisition price for the target's operations.

46. The entry enterprise value is the starting point for the LBO sources and uses analysis. Sources = Debt + Equity; Uses = Enterprise Value + Transaction Fees + Financing Fees.

47. Per the Encyclopedia of Financial Models, enterprise value should use a denominator (EBITDA) that reflects total capital, ensuring consistency between the numerator (EV, which includes both equity and debt claims) and the denominator.

48. Cash Interest Coverage = (EBITDA - Capex) / Cash Interest. The numerator approximates unlevered free cash flow before taxes, and the ratio measures how many times the company can cover its cash interest obligations.

49. In leveraged finance, a cash interest coverage ratio below 1.0x indicates the company cannot cover interest from operating cash flow after capex, signaling potential distress. Typical LBO credit agreements require minimum coverage ratios of 1.5x-2.5x.

50. This metric is specific to credit analysis in leveraged finance. It differs from the standard interest coverage ratio (EBITDA/Interest) by deducting capex, providing a more conservative measure of debt service capacity.

51. The denominator (interest + scheduled_amortization + lease_payments) must be strictly positive to avoid division by zero. A company with zero fixed charges would have an undefined FCCR.

52. Unlike the textbook fixed-charge coverage ratio which adds lease expense to both numerator and denominator (EBIT + Lease)/(Interest + Lease), this LBO variant uses (EBITDA - Capex - Cash Taxes) as the numerator, reflecting a cash-flow-based approach more common in leveraged finance covenant analysis.

53. This ratio is primarily used in leveraged finance and LBO contexts for covenant compliance testing. Lenders typically require FCCR above 1.0x to 1.2x as a minimum threshold.

54. Scheduled amortization and preferred dividends are after-tax obligations. Per the Encyclopedia of Financial Models, since debt principal repayment is paid on an after-tax basis, the fixed charge should ideally be converted to before-tax dollars. This implementation does not perform that gross-up, implying the numerator is already on a comparable after-tax cash flow basis.

55. In LBO modeling, the exit multiple is often assumed equal to the entry multiple (no multiple expansion or contraction) as a base case, with sensitivity analysis around this assumption.

56. Exit Enterprise Value = Exit EBITDA × Exit Multiple. This is a direct application of relative valuation where firm value is estimated by applying a market-derived multiple to an earnings metric.

57. Per the Encyclopedia of Financial Models, when using firm value (enterprise value) as the numerator, the denominator should be a metric generated from total capital (like EBITDA), ensuring consistency between numerator and denominator.

58. Revenue must be non-zero to avoid division by zero.

59. EBITDA margin is typically expressed as a decimal (e.g., 0.20 for 20%). The function returns a raw ratio, not a percentage.

60. EBITDA margin is most meaningful for non-financial operating companies. For financial institutions (banks, insurers), EBITDA is less relevant because interest is an operating expense.

61. EBITDA = EBIT + Depreciation + Amortization. Both ebitda_val and revenue should be measured over the same fiscal period.

62. EV/EBITDA is capital-structure neutral: the numerator (EV) includes all claims, and the denominator (EBITDA) is before interest expense, ensuring consistency per Damodaran's principle that numerator and denominator should reflect the same set of claimants.

63. EV/EBITDA is most meaningful for non-financial firms. Banks and insurance companies have interest as an operating item, making EBITDA less meaningful, as noted in Copeland, Koller, and Murrin (2000).

64. EBITDA should correspond to the same fiscal period (FY0 or FY1) as the enterprise value measurement date for temporal consistency.

65. DCL = DOL × DFL, which equivalently equals %ΔEPS / %ΔSales. This is a point estimate valid at a specific level of sales and EBIT.

66. Both DOL and DFL are typically computed at a specific base level of output/sales. They are not constant across all levels of output — they change as the firm moves along its cost structure.

67. The combined leverage framework assumes a linear cost structure (fixed costs are truly fixed, variable costs are proportional to sales) and that interest expense is fixed. It does not account for nonlinear cost behavior or variable-rate debt.

68. Equity Value at Exit = Enterprise Value at Exit − Net Debt at Exit. This is the fundamental enterprise-value-to-equity bridge used in LBO analysis.

69. In LBO modeling, net debt at exit reflects cumulative debt repayment during the holding period from free cash flow. The difference between entry net debt and exit net debt represents the debt paydown, a key source of equity returns in LBOs.

70. This equity value represents the total equity claim, which may need to be further allocated between sponsor equity, management equity (rollover), and any co-investors.

71. Cash-on-cash return (MOIC) does not account for the time value of money. A 3.0x return over 3 years is very different from 3.0x over 10 years, but this metric treats them identically. IRR is the complementary metric that captures timing.

72. A cash-on-cash return of 1.0x means the sponsor received exactly its invested capital back (breakeven before time value). Values below 1.0x indicate a loss of principal; values above 1.0x indicate a profit.

73. This metric is specific to the equity sponsor's perspective in a leveraged buyout or private equity transaction, not the perspective of the fund's LPs (who have additional fee layers) or the lenders.

74. EBIT = Net Income + Interest Expense + Tax Expense. This is the algebraic rearrangement of the income statement identity: Net Income = EBIT - Interest - Taxes.

75. Interest and taxes must be stated as positive amounts representing expenses. If interest income exceeds interest expense, the net figure should still represent the gross interest expense for this reconstruction to yield true EBIT.

76. This reconstruction assumes a standard corporate income statement structure per GAAP/IFRS where EBIT is defined as operating earnings before the deduction of interest and taxes, as described in Fabozzi's income statement framework.

