# The 1% Error Margin Rule

> Verbatim extraction of the source .docx. This defines how a model trial is graded CORRECT
> (not stumped) vs INCORRECT (stumped).

A model's decimal response is considered CORRECT (and therefore, NOT STUMPED) if its final value
yields a Percent Error of 1% or less when compared to the exact correct answer. As an SME, you must
still provide the most accurate, exact final answer in your solution block.

## The Critical Exception: Whole Numbers
This 1% tolerance applies only to decimals and irrational approximations. It does **not** apply to
whole numbers (integers). If the exact answer is a whole number, the model must produce that exact
whole number. A whole number answer indicates discrete counting or clean algebraic cancellation;
therefore, an off-by-one error represents a fundamental failure in logic or arithmetic, not a
rounding quirk.

## The Formula for Acceptable Limits (Decimals Only)
Percent Error = | (Model Answer − Exact Answer) / Exact Answer | × 100

The Acceptable Limit: The calculated Percent Error must be ≤ 1%. If the result is strictly greater
than 1%, the model is considered stumped.

## Applied Examples
**Example 1: Physics (Kinematics) — Decimal Tolerance.** Exact SME answer is 9.8 − 1.963; exact
decimal equivalent 6.40519...
- Model outputs 6.41: | (6.41 − 6.40519) / 6.40519 | × 100 ≈ 0.075% < 1% → CORRECT (Not Stumped).
- Model outputs 6.54: | (6.54 − 6.40519) / 6.40519 | × 100 ≈ 2.10% > 1% → INCORRECT (Stumped).

**Example 2: Biology (Population Genetics) — Decimal Tolerance.** Exact SME answer 3795/8192; exact
decimal equivalent 0.4632568359375.
- Model outputs 0.46: ≈ 0.70% < 1% → CORRECT (Not Stumped).
- Model outputs 0.48: ≈ 3.61% > 1% → INCORRECT (Stumped).

**Example 3: The Whole Number Exception.** Exact SME answer is exactly 1000. The Percent Error
formula is void for integers; the tolerance is strictly 0%.
- Model outputs 1000 → CORRECT (Not Stumped).
- Model outputs 1001 → even though within 1% of 1000, it is the wrong integer → INCORRECT (Stumped).

## Key Takeaways for SMEs
- Do not intentionally round your own answers: provide exact mathematical expressions (fractions,
  radicals, full precision) in your final submission block as the gold standard.
- Calculate the Percent Error before evaluating: during the 5 Qwen trials, always run the model's
  decimal output through the Percent Error formula. Do not guess if a number "looks close enough."
- Integers must be exact: if the true answer is a whole number, grant zero tolerance for deviation.
- True Stumping requires logical failure: because models are forgiven for minor floating-point
  rounding errors, design questions where a misunderstanding of the core concept produces a wildly
  different number.
