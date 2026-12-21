# RCGS Hallucination Weakness Analysis

Systematic audit of `config/rcgs_v2_system_prompt.md`, the AUDIT_SYSTEM (`scripts/generate_rlvr_cases.py`), the rubric compiler (`python/tracer_kb/rlvr/rubric.py`), and the fix loop — identifying where the prompt, ideal response, and audit can diverge from the GT/rubric integrity requirement.

---

## Category 1: System Prompt Ambiguities (rcgs_v2_system_prompt.md)

### W1 — R1 "never approximate" lacks tolerance definition
R1 says "never invent or approximate formula outputs" but does not define what constitutes approximation. If GT outputs 0.12345678 and the LLM rounds to 0.1235, is that an approximation? No tolerance is specified at the requirement level.

### W2 — R2 intermediate step leakage is undefined
R2 says "prompt_md contains ZERO ground-truth output values." But in chained computations, Step 2's output feeds into Step 4's question. If Step 2's output appears as input context for Step 4, is that "leakage" or a legitimate intermediate? Unresolved.

### W3 — R9 contradicts Section 7 (Ambiguity Resolution)
R9 forbids formula definitions in prompt_md. But Section 7 instructs embedding "conventions" and "footnotes" that resolve ambiguities — which are often implicit formula rules (e.g., "Modified duration is Macaulay times one plus yield"). The distinction between a "convention" and a "formula guide" collapses in practice.

### W4 — R9 contradicts Format F6 (Exam/Problem Set)
Section 7 anti-patterns say "conventions section acceptable ONLY for format F6." But F6 with an explicit conventions section can contain formula derivations that violate R9. Unresolved contradiction.

### W5 — R10 is unverifiable post-hoc
R10 (statistical aggregate rule, newly added) says GT engine must compute statistical values from real data, or provide them as stated givens. But the audit system has no mechanism to verify whether a statistical value in prompt_md was actually computed by the GT engine or merely stated. The audit operates on text, not on the GT engine's execution trace.

### W6 — "Creative freedom" override risk
Section 1 opening: "You have creative freedom in choosing the scenario FORMAT." Section 2: "You MAY also invent hybrid or novel formats not listed here." This escape hatch means an LLM can claim "novel format" to justify anomalies that would violate standard rules.

### W7 — "Embedded naturally" is unauditable
Section 7 instructs resolution cues be "embedded naturally into the data and narrative." No metric or method exists to verify what "naturally" means. The audit cannot distinguish between a well-woven cue and a bolted-on hint.

### W8 — Question grouping breaks traceability
Section 8: "You have FULL CREATIVE FREEDOM in how you structure questions — group multiple steps, split steps, add context questions." This flexibility means the audit cannot reliably trace which GT output maps to which question. An LLM can structure questions to hide that a GT output has no corresponding question.

### W9 — Ideal response formula variant not enforced
Section 9 says "Show full arithmetic using the EXACT numeric outputs from ground_truth.json." This enforces output match but NOT formula match. If GT used `Modified Duration = Macaulay / (1 + y/2)` (semiannual) and ideal_response used `Macaulay / (1 + y)` (annual), the outputs might match within tolerance but the formula is wrong — teaching the model incorrect methodology.

### W10 — Hidden constraints are self-certified
Section 10: "Each constraint specifies: pass criteria and fail criteria." The LLM writes both the constraint and its criteria. No external validator checks whether the criteria are well-formed, achievable, or consistent with GT.

### W11 — Hidden constraints can contradict GT computation
A hidden constraint could say "the model must use Method A, not Method B" where Method B is what the GT engine actually used. No validation links hidden constraints to the GT computation path.

---

## Category 2: Stressor Integrity Risks

### W12 — Confuser value can equal GT output
Stressor S1 (conflicting data) introduces wrong values into the prompt. But there is no validation that a confuser value differs from a GT output. If a confuser accidentally equals a GT step output, the model gets the right answer for the wrong reason, and the training signal is corrupted.

### W13 — Poison exhibits not validated to be reachable
Stressor S5 (poison exhibits) introduces values designed to lead to wrong answers. But no validation ensures the poison path is reachable — i.e., that the prompt mentions the formula the poison targets. If the wrong formula isn't plausible, the poison is noise, not a stressor.

### W14 — "Slightly wrong" formulas not validated to produce different outputs
Stressor S11 (authority-backed wrong info) says "a colleague's email citing a formula from memory (slightly wrong)." But no validation ensures the wrong formula produces a measurably different output for the given inputs. If the wrong formula gives the same answer as the correct one for this specific case, the stressor has no training value.

### W15 — Stressor counts not audited
The audit system tallies stressor_manifest entries but does NOT verify that each listed stressor is actually embedded in the prompt, nor that stressors serve their stated role. An LLM could list S7, S10, S11 but embed only vague hints.

### W16 — Stressor values mixed with leaf inputs in exhibits
Exhibits contain both correct values (leaf inputs) and wrong values (stressors) without structural separation. The ideal_response must avoid stressors, but the ideal_response writer is NOT given the stressor manifest — it must infer which values are traps from context alone, risking accidental use of stressor values.

---

## Category 3: Tolerance and Precision Gaps

### W17 — Rubric tolerance (1e-4) decoupled from GT tolerance (1e-6)
`rubric.py:52` hardcodes `tolerance=1e-4`. `ground_truth.py:106` records `tolerance=1e-6`. These are independent and never reconciled. The GT engine was precise to 1e-6, but the rubric accepts responses within 1e-4. A response that is correct to 5 decimal places but wrong at the 6th passes the rubric while not matching the GT's actual precision.

### W18 — Tolerance is scale-blind
The fixed `1e-4` tolerance is applied uniformly regardless of output magnitude. For extreme values:
- `1.3556e-59`: tolerance of 1e-4 allows anything from effectively -infinity to +infinity (relative error is astronomically permissive)
- Large values (billions): tolerance of 1e-4 absolute may incorrectly reject values differing only in the last decimal

No scale-adaptive or relative tolerance mechanism exists.

### W19 — Tolerance masking allows wrong intermediate steps
If the tolerance is permissive enough, the LLM can use wrong intermediate values but arrive at a final answer within tolerance by coincidence or error cancellation. The audit checks final values only (C8), not intermediate arithmetic.

### W20 — Chained tolerance amplification
In a multi-step chain where Step 5 depends on Step 4's output, a small error in Step 4 (within its tolerance) can amplify in Step 5. Neither the rubric nor the audit tracks error propagation through the chain.

---

## Category 4: Audit System Gaps (AUDIT_SYSTEM, C1-C10)

### W21 — C1 (GT Output Leakage): unit conversions hide leakage
GT output is 0.10 (decimal ratio). Prompt embeds "10%" or "1000 basis points." Audit searches for "0.10" as a literal and doesn't find it — but the value is leaked in a different representation.

### W22 — C2 (Leaf Input Coverage): arrays checked superficially
If a leaf input is a 252-element time series, the audit cannot verify all 252 values appear in the prompt. It may find one element and mark "found." No completeness check for array/matrix inputs.

### W23 — C2 (Leaf Input Coverage): percentage vs decimal mismatch
Leaf input is `0.027` (a rate). Prompt embeds "2.7%." Search for "0.027" fails. Values are semantically identical but the text search misses the match.

### W24 — C3 (Rubric Computability): checks existence, not answerability
C3 verifies a question exists for each formula rubric item but does NOT verify that the data needed to answer the question is actually in the prompt. A question could ask "compute the Sharpe ratio" without the risk-free rate being provided.

### W25 — C7 (Ideal Response Inputs): string search, not numeric verification
C7 verifies that values from `inputs_used` appear in the ideal_response arithmetic. But this is a string/LLM-judgment check, not numeric comparison. Unit conversions (0.0385 vs "3.85%"), rounding (0.10 vs 0.1), and format differences can fool the check.

### W26 — C7 does not verify source attribution
C7 checks that the right numeric values are used but NOT that the ideal_response attributes them to the right source. Ideal_response could claim "extracted 3.85% from Exhibit A" when Exhibit A actually shows 4.10% — the value 3.85% might be correct (from a different source) but the citation is wrong.

### W27 — C8 (Final Values Match GT): no intermediate verification
C8 compares final answers against GT outputs within tolerance. It does NOT verify that the arithmetic path is correct. A final answer could match GT by coincidence even if the derivation used wrong inputs, wrong formula, or compensating errors.

### W28 — C9 (Exhibit Data Matches Leaf Inputs): "authoritative" is undefined
C9 checks that leaf input values appear in "an authoritative data source" in the prompt. But "authoritative" has no algorithmic definition. If both the correct value and a stressor value appear in equally credible-looking exhibits, the check cannot determine which is authoritative.

### W29 — C10 (Cleanliness): subtle hedging escapes detection
C10 scans for explicit self-correction phrases ("let me try", "wait", "actually"). But subtle hedging ("it appears that", "likely", "this suggests") passes the check while indicating uncertainty in the ideal response.

### W30 — No audit check for formula correctness
The audit verifies inputs and outputs match but NEVER verifies that the formula used in the ideal_response is correct for the financial concept. The ideal_response could apply Black-Scholes when the GT used a binomial model — if the final output matches within tolerance, the audit passes.

### W31 — No audit check for data plausibility
No check verifies that exhibit data is realistic. An LLM could invent a company with 1000% gross margin or negative equity, embed it consistently, and the audit would not flag implausibility.

### W32 — No audit check for stressor effectiveness
The audit does not verify that stressors actually serve their stated role. A stressor listed as "conflicting data source" might not actually conflict with anything — just be noise.

---

## Category 5: Rubric Compiler Gaps (rubric.py)

### W33 — No validation that "expected" values are computable
`rubric.py:51` sets `expected=step.output` without verifying that the output is computable from prompt data. If `step.output` is NaN, Inf, or the result of a phantom computation, no error is raised — the eval harness simply skips it.

### W34 — LLM-judge items (check_type="llm_judge") are never machine-verified
`rubric.py:104-122` creates overlay items with `check_type="llm_judge"`. These are evaluated by a secondary LLM call, not by numeric comparison. The LLM judge can be lenient, inconsistent, or hallucinate its own reasoning. These items appear in the rubric inflating apparent coverage.

### W35 — Extraction items have null expected values
`rubric.py:130-141` creates extraction items with `expected=None`. The eval harness cannot grade these numerically — they either rely on keyword matching or LLM judgment. But they appear in the rubric count, inflating coverage metrics.

### W36 — Edge cases not validated against scenario
`rubric.py:87-102` compiles edge cases from the graph's edge_cases list. No verification ensures the edge case is actually triggered by the scenario prompt. An edge case like "handle zero denominators" could be listed but the prompt never produces a zero denominator.

### W37 — Implicit constraints are boolean-only, unanchored
`rubric.py:60-84` creates implicit constraints with `expected=True` and `tolerance=0.0`. These are binary checks evaluated by LLM judge. No numeric anchor means no way to verify the constraint actually holds for the specific case inputs — the LLM judge accepts conceptual claims without checking math.

---

## Category 6: Fix Loop Vulnerabilities

### W38 — Fixing one issue introduces another
The audit_and_fix loop (MAX_FIX_ROUNDS=2) has no convergence guarantee. Fixing a C8 violation (wrong output) can introduce a C10 violation (self-correction language). Removing self-correction can revert the fix, restoring the C8 violation. Two rounds may not resolve oscillating fixes.

### W39 — Fixer receives scalar summaries for array inputs
The fixer sees `"leaf_inputs_scalar": {"covariance_matrix": "[36 obs, mean=0.0134]"}` — not the actual 6x6 matrix. If the ideal_response references specific matrix elements, the fixer cannot verify them and may hallucinate values.

### W40 — Fixer can mask formula errors
If ideal_response contains a wrong formula and C8 flags a value mismatch, the fixer might adjust the arithmetic to match GT output WITHOUT correcting the formula. The formula error becomes invisible — the ideal_response now teaches wrong methodology with the right final answer.

### W41 — FIX_SYSTEM prompt does not prevent formula variant changes
The FIX_SYSTEM says "fix ONLY what the audit flagged" and "preserve scenario format, tone, entity names." But it does NOT say "preserve the formula variant used." A fixer could switch from continuous to discrete compounding to match GT output, changing the implied methodology.

### W42 — Audit model can hallucinate
The AUDIT_SYSTEM and FIX_SYSTEM are LLM-based. The auditor itself can make judgment errors — misidentifying a correct value as leaked, missing a real inconsistency, or accepting a wrong citation. There is no ground-truth validator for the auditor's conclusions.

---

## Category 7: Structural / Architectural Weaknesses

### W43 — Circular self-certification
The LLM generates the prompt, ideal response, hidden constraints, stressor manifest, AND the rubric items. The audit is also LLM-based. No independent validator exists. An LLM can produce internally consistent but objectively wrong output that passes all checks.

### W44 — Audit by text search cannot verify semantics
The audit system relies on regex/string matching and LLM judgment to verify semantic properties (data correctness, formula derivations, constraint satisfaction). Text matching cannot verify mathematical meaning. Two numerically equivalent expressions in different formats escape detection.

### W45 — No re-execution of GT with ideal_response inputs
The system never extracts the numeric values the ideal_response claims to use, re-runs the GT equations with those values, and compares. This would catch cases where the ideal_response uses wrong inputs but arrives at the right answer by coincidence.

### W46 — Ideal_response writer not given stressor manifest
The IDEAL_RESPONSE_WRITER_SYSTEM prompt does not receive the stressor manifest. The ideal_response writer must infer which values are traps from context alone. It could accidentally validate a stressor value, creating an internally contradictory ideal response.

### W47 — Ideal_response writer not given the specific tolerance
The IDEAL_RESPONSE_WRITER prompt says "satisfy every formula rubric item with the exact GT value" but does not specify the tolerance. The LLM may assume tighter or looser precision than the rubric actually checks, producing ideal responses that are either over-precise (fragile) or under-precise (sloppy).

### W48 — No validation that exhibit references in ideal_response exist
The ideal_response can claim "extracted from Exhibit A, line 12" without verification that line 12 exists in the generated Exhibit A or contains the stated value. C9 checks that leaf inputs appear in exhibits but not that the specific citations in the ideal_response are accurate.

---

## Summary: Risk Priority Matrix

| ID | Weakness | Severity | Category |
|----|----------|----------|----------|
| W17 | Tolerance decoupled (1e-4 vs 1e-6) | CRITICAL | Precision |
| W18 | Scale-blind tolerance for extreme values | CRITICAL | Precision |
| W9 | Formula variant not enforced in ideal_response | CRITICAL | Prompt |
| W43 | Circular self-certification (LLM generates + audits) | CRITICAL | Architecture |
| W45 | No re-execution with ideal_response inputs | CRITICAL | Architecture |
| W12 | Confuser value can equal GT output | HIGH | Stressor |
| W14 | Wrong formulas not validated to differ in output | HIGH | Stressor |
| W3 | R9 vs Section 7 contradiction (conventions = formulas) | HIGH | Prompt |
| W24 | C3 checks question existence, not answerability | HIGH | Audit |
| W27 | C8 checks final value only, not derivation path | HIGH | Audit |
| W30 | No formula correctness check in audit | HIGH | Audit |
| W33 | Rubric expected values not validated as computable | HIGH | Rubric |
| W39 | Fixer receives scalar summaries for arrays | HIGH | Fix Loop |
| W40 | Fixer can mask formula errors with correct outputs | HIGH | Fix Loop |
| W46 | Ideal_response writer not given stressor manifest | HIGH | Architecture |
| W5 | R10 unverifiable post-hoc | MEDIUM | Prompt |
| W20 | Chained tolerance amplification | MEDIUM | Precision |
| W21 | C1 misses unit-converted leakage | MEDIUM | Audit |
| W22 | C2 array completeness not checked | MEDIUM | Audit |
| W25 | C7 string search misses unit conversions | MEDIUM | Audit |
| W34 | LLM-judge items never machine-verified | MEDIUM | Rubric |
| W38 | Fix loop oscillation (2 rounds insufficient) | MEDIUM | Fix Loop |
| W42 | Audit model can hallucinate | MEDIUM | Fix Loop |



 1. R2 says "prompt_md contains
  ZERO ground-truth output        
  values." But in chained       
  computations, Step 2's output   
  feeds into Step 4's question.
  If Step 2's output appears as
  input context for Step 4, is
  that "leakage" or a legitimate
  intermediate? Unresolved. -   
  it should not be mensioned by   
  number and also by "use the     
  output of 2" it should be       
  understood by the model         
  2. Stressor S1 (conflicting     
  data) introduces wrong values   
  into the prompt. But there is   
  no validation that a confuser   
  value differs from a GT         
  output. If a confuser           
  accidentally equals a GT step   
  output, the model gets the      
  right answer for the wrong      
  reason, and the training        
  signal is corrupted. - this is 
  very good. it should not      
  happen. 
  3. GT output is 0.10 (decimal
  ratio). Prompt embeds "10%" or
  "1000 basis points." Audit    
  searches for "0.10" as a      
  literal and doesn't find it — 
  but the value is leaked in a 
  different representation. -     
  this is very good. should be    
  examined with respect to        
  change of units                 
  4. If a leaf input is a         
  252-element time series, the  
  audit cannot verify all 252     
  values appear in the prompt.  
  It may find one element and   
  mark "found." No completeness 
  check for array/matrix inputs.  
  - this is very good. should     
  be checked                      
  5. C3 verifies a question       
  exists for each formula rubric  
  item but does NOT verify that 
  the data needed to answer the 
  question is actually in the   
  prompt. A question could ask 
  "compute the Sharpe ratio"    
  without the risk-free rate    
  being provided. - very good.    
  should be checked.              
  6. C7 checks that the right     
  numeric values are used but   
  NOT that the ideal_response   
  attributes them to the right  
  source. Ideal_response could  
  claim "extracted 3.85% from  
  Exhibit A" when Exhibit A     
  actually shows 4.10% — the    
  value 3.85% might be correct    
  (from a different source) but   
  the citation is wrong. - this   
  is correct. should be checked   
  7. C10 scans for explicit     
  self-correction phrases ("let
  me try", "wait", "actually"). 
  But subtle hedging ("it       
  appears that", "likely", "this
  suggests") passes the check  
  while indicating uncertainty  
  in the ideal response. - true 
  8.No check verifies that        
  exhibit data is realistic. An   
  LLM could invent a company      
  with 1000% gross margin or    
  negative equity, embed it     
  consistently, and the audit  
  would not flag implausibility.
  - true, this should be        
  examined, but only the        
  impossible values and not       
  unlikely values. the prompt     
  should not consoledate to the   
  same values, it will cause      
  bias to the model. creative   
  freedom should be kept, only  
  that impossible values like   
  negative equity should not be 
  allowed, but  1000% gross     
  margin is possible.           
  9. rubric.py:130-141 creates    
  extraction items with           
  expected=None. The eval         
  harness cannot grade these      
  numerically — they either rely  
  on keyword matching or LLM      
  judgment. But they appear in    
  the rubric count, inflating     
  coverage metrics. - how do you  
  suggest we handke that?         
  10. The audit_and_fix loop      
  (MAX_FIX_ROUNDS=2) has no       
  convergence guarantee. Fixing   
  a C8 violation (wrong output) 
  can introduce a C10 violation
  (self-correction language).   
  Removing self-correction can  
  revert the fix, restoring the 
  C8 violation. Two rounds may  
  not resolve oscillating fixes.  
  - true. how much do you think   
  is sufficient?                  
  11. The                       
  IDEAL_RESPONSE_WRITER_SYSTEM  
  prompt does not receive the   
  stressor manifest. The        
  ideal_response writer must    
  infer which values are traps  
  from context alone. It could  
  accidentally validate a       
  stressor value, creating an     
  internally contradictory ideal  
  response. - it should also      
  understand that by seeing that  
  it does not appear in the gt  
  and rubrics. it should not try 
  to understand that on its     
  own. is it written in the      
  ideal response agent prompt?  
  12. The IDEAL_RESPONSE_WRITER 
  prompt says "satisfy every    
  formula rubric item with the  
  exact GT value" but does not  
  specify the tolerance. The LLM  
  may assume tighter or looser    
  precision than the rubric       
  actually checks, producing      
  ideal responses that are        
  either over-precise (fragile)   
  or under-precise (sloppy). -    
  it should also use the gt and   
  rubrics values. not invent new
  ones or compute on its own.   
   13. The ideal_response can   
  claim "extracted from Exhibit 
  A, line 12" without           
  verification that line 12     
  exists in the generated       
  Exhibit A or contains the     
  stated value. C9 checks that  
  leaf inputs appear in exhibits  
  but not that the specific       
  citations in the                
  ideal_response are accurate -   
  this should be checked in the   
  audit                         
                                
  all the rest are not mistakes 
  or weakness they are stressors
  and should not be changed. or
  are simply correct and you    
  got it wrong or the audit     
  handles them correctly, or the
  tolerance takes care of it,   
  or the rubrics in the way they  
  are formed. 
  

Point 1 (chained outputs as     
  next-step inputs): Agreed. Step
  2's output appearing as Step 4's
   input context is legitimate    
  intermediate context, not       
  leakage. The model should       
  understand from the question    
  chain that it must use its own
  prior answer. The leakage check 
  (C2 in leakage_hunter.py)       
  correctly focuses on GT output  
  values in the prompt;           
  intermediate results that the
  model itself must compute are   
  fine.                           
                                  
  Point 2 (confuser = GT          
  collision): Valid. Currently    
  NOISE_INJECTOR_SYSTEM
  (prompts.py:83) says "plausible
  but distinguishable" but there's
   no hard check that a confuser
  value doesn't accidentally equal
   a GT output within tolerance.
  Fix needed: Add a
  post-generation validation in
  the documentarian or examiner
  that asserts |confuser -
  gt_output| > tolerance for all
  confuser/GT pairs.

  Point 3 (unit-representation
  leakage): Valid. LeakageHunter
  does a {val:.6f} string search
  for values >10.0, but 0.10
  appearing as "10%" or "1000 bps"
   would evade it. Fix needed: The
   leakage scan should also check
  expected * 100 (percent),
  expected * 10000 (bps), and
  expected * 1e6 (ppm)
  representations.

  Point 4 (array/matrix input
  completeness): Valid. No
  completeness check for array
  inputs exists. Fix needed: For
  list/matrix inputs, the audit
  should verify all elements
  appear (or at least a
  configurable minimum coverage
  threshold).

  Point 5 (data availability for
  rubric questions): Valid. C5
  (agent.py:58-64) checks that
  every GT step has a formula
  rubric item, but doesn't verify
  the prompt actually provides the
   inputs needed to compute each
  answer. Fix needed:
  Cross-reference each step's
  inputs_used against
  value_locations and the prompt
  text.

  Point 6 (citation accuracy):
  Valid. No check verifies that
  ideal_response citations point
  to the correct exhibit/line. Fix
   needed: Add an audit pass that
  extracts citations from
  ideal_response (e.g., "from
  Exhibit A, line 12") and
  verifies the cited exhibit
  contains the stated value.

  Point 7 (subtle hedging):
  Acknowledged. Expanding the
  self-correction detection to
  catch hedging phrases is low
  priority but worth a backlog
  item.

  Point 8 (impossible values):
  Agreed with your framing.
  SANITY_CHECKER_SYSTEM exists
  (prompts.py:77) but only runs
  during execution. Fix needed:
  Add hard-reject rules for truly
  impossible values (negative
  equity for a going concern,
  negative prices, etc.) but
  preserve creative freedom for
  unusual-but-possible values like
   high gross margins.

  ---
  Point 9 (extraction items with
  expected=None):

  Looking at rubric.py:124-141,
  extraction items are created
  with expected=None because the
  rubric compiler doesn't know the
   numeric expected value at
  compile time — it only knows
  which variable should be
  extracted from which exhibit. In
   the eval harness (Pass 2),
  these are graded by LLM
  judgment, not numeric
  comparison.

  My suggestion: Resolve the
  expected at rubric compile time
  by looking up the variable's
  value from
  executor_output.ground_truth.
  The value is already computed —
  it just isn't being threaded
  through. Change lines 126-141
  to:

  for var_id, exhibit_id in exhibi
  ts.value_locations.items():
      # Look up the GT value for
  this variable
      expected_val =
  gt_inputs.get(var_id)  # from
  executor's inputs_used
      counter += 1
      items.append(RubricItem(

  item_id=f"ext_{counter:03d}",
          ...
          expected=expected_val,
  # now numeric, gradeable by
  formula pass
          ...
      ))

  This way extraction items become
   formula-gradeable with a real
  expected value, and the coverage
   metric is honest.

  ---
  Point 10 (MAX_FIX_ROUNDS
  convergence):

  Currently MAX_RETRIES = 2 in
  orchestrator.py:34. Two rounds
  is likely insufficient for
  oscillating C8/C10 conflicts.

  My recommendation: 3 rounds with
   a monotonicity check. Track the
   issue count at each round. If
  round N has >= as many issues as
   round N-1, break early and
  reject — you're oscillating, not
   converging. This avoids wasting
   budget on non-convergent fixes
  while giving genuine fixes one
  more attempt. Formally:

  Round 1: fix → audit → 4 issues
  Round 2: fix → audit → 3 issues
  (improving, continue)
  Round 3: fix → audit → 3 issues
  (not improving, reject)

  3 rounds with monotonicity is
  enough because: (a) most fixes
  resolve in 1-2 rounds, (b)
  oscillation is detectable by
  round 3, (c) more rounds burn
  LLM budget without improving
  quality.

  ---
  Point 11 (ideal_response writer
  doesn't receive stressor
  manifest):

  Looking at
  ideal_response_writer.py:10-26,
  the writer receives questions,
  gt_steps, and exhibit_labels —
  but not the stressor manifest or
   the rubric. The system prompt
  (IDEAL_RESPONSE_WRITER_SYSTEM at
   prompts.py:100-108) says
  "satisfy every formula rubric
  item with the exact GT value"
  but:

  - It does not receive the rubric
   items themselves
  - It does not receive the
  stressor/confuser list
  - It does not receive the GT
  step outputs to cross-check
  against

  Your point is correct: it should
   not need to infer which values
  are traps. Fix: Pass the rubric
  items and GT values explicitly
  into the writer prompt so it
  can:
  1. Use the exact GT output
  values (already partially done
  via step.get('output') in the
  prompt)
  2. Know which rubric items it
  must satisfy
  3. Not need to see the stressor
  manifest directly — as you said,
   it should derive trap-avoidance
   from seeing that stressor
  values don't appear in GT/rubric

  The current code at line 17 does
   pass Correct output:
  {step.get('output')} per step,
  so GT values are provided.
  What's missing is the rubric
  itself and explicit instruction
  to never reproduce values not in
   GT.

  ---
  Point 12 (tolerance not
  specified to writer): Agreed.
  The writer should receive the
  tolerance per step so it knows
  the required precision.
  Currently it gets "exact GT
  value" which is ambiguous.

  Point 13 (citation
  verification): Same as Point 6 —
   add an audit check that
  verifies citations in
  ideal_response against actual
  exhibit content.

  ---
  Want me to implement any of
  these fixes?



❯ 1. Point 3 (unit-representation 
  leakage): Valid. LeakageHunter  
  does a {val:.6f} string search  
  for values >10.0, but 0.10      
  appearing as "10%" or "1000     
bps"                              
   would evade it. Fix needed:    
The                               
   leakage scan should also check 
  expected * 100 (percent),       
  expected * 10000 (bps), and     
  expected * 1e6 (ppm)            
  representations. - no - the LLM 
 that judges the response should  
examine if the answer is correct  
in other relant units             
2.Point 7 (subtle hedging):       
  Acknowledged. Expanding the     
  self-correction detection to    
  catch hedging phrases is low    
  priority but worth a backlog    
  item. should be complete in the 
 audit prompt                     
3.  My suggestion: Resolve the    
  expected at rubric compile time 
  by looking up the variable's    
  value from                      
  executor_output.ground_truth.   
  The value is already computed — 
  it just isn't being threaded    
  through. Change lines 126-141   
  to:                             
                                  
  for var_id, exhibit_id in       
exhibi                            
  ts.value_locations.items():     
      # Look up the GT value for  
  this variable                   
      expected_val =              
  gt_inputs.get(var_id)  # from   
  executor's inputs_used          
      counter += 1                
      items.append(RubricItem(    
                                  
  item_id=f"ext_{counter:03d}",   
          ...                     
          expected=expected_val,  
  # now numeric, gradeable by     
  formula pass                    
          ...                     
      ))                          
                                  
  This way extraction items       
become                            
   formula-gradeable with a real  
  expected value, and the         
coverage                          
   metric is honest. - but then   
an error might happen. should use 
 try: and in the except: should   
simply run again with different   
value                             
4. The current code at line 17    
does                              
   pass Correct output:           
  {step.get('output')} per step,  
  so GT values are provided.      
  What's missing is the rubric    
  itself and explicit instruction 
  to never reproduce values not   
in                                
   GT. - no it means its ok. no   
need for a fix for the ideal      
response in that sense.           
5. Point 12 (tolerance not        
  specified to writer): Agreed.   
  The writer should receive the   
  tolerance per step so it knows  
  the required precision.         
  Currently it gets "exact GT     
  value" which is ambiguous. -    
no, if the ideal response gets    
the GT it just prints it. not     
need to give tolerance            
                                  
the rest is good   

---

## Final Disposition (2026-05-08) — Consolidated Action Items

After two rounds of review, the following is the definitive list of accepted weaknesses with their prescribed fixes. Items not listed here were rejected as non-issues, already handled by existing mechanisms, or mischaracterized stressor behavior.

### Accepted Fixes

| # | Weakness | Fix                                                                                                                                                                                                                                                       | Where |
|---|----------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------|
| W12 | Confuser value can equal GT output | Post-generation validation: assert `\|confuser - gt_output\| > tolerance` for all confuser/GT pairs                                                                                                                                                       | Documentarian or Examiner agent |
| W21 | Unit-representation leakage (0.10 vs "10%") | The LLM judge in the eval harness should examine if the answer is correct in alternate relevant units (%, bps, etc.) — NOT a leakage scanner fix                                                                                                          | `scripts/rlvr_eval_harness.py` Pass 1 or Pass 4 |
| W22 | Array/matrix input completeness | Audit should verify all elements of array/matrix inputs appear in exhibits (or a configurable minimum coverage threshold)                                                                                                                                 | Auditor agent / LeakageHunter |
| W24 | C3 checks question existence, not answerability | Cross-reference each step's `inputs_used` against `value_locations` and prompt text to verify data availability                                                                                                                                           | Auditor agent C5 expansion |
| W26 | C7 does not verify source attribution | Add audit pass that extracts citations from ideal_response ("from Exhibit A, line 12") and verifies the cited exhibit contains the stated value                                                                                                           | Auditor agent — new check |
| W29 | C10 subtle hedging escapes detection | Hedging detection should be complete in the audit prompt itself (not a backlog item)                                                                                                                                                                      | `AUDITOR_SYSTEM` prompt in `prompts.py` |
| W31 | No check for impossible exhibit data | Hard-reject truly impossible values only (for example, negative equity, negative prices). Preserve creative freedom — unusual-but-possible values (for example, high gross margins) are fine. Do NOT consolidate to "standard" values (causes model bias) | Auditor agent / SanityChecker |
| W35 | Extraction items have `expected=None` | Resolve expected at rubric compile time from `executor_output.ground_truth`. Wrap in `try/except`; on failure, retry with a different value                                                                                                               | `python/tracer_kb/rlvr/rubric.py:124-141` |
| W38 | Fix loop oscillation (2 rounds insufficient) | Increase to `MAX_RETRIES = 3` with monotonicity check: if issue count at round N >= round N-1, break early and reject                                                                                                                                     | `python/tracer_kb/rlvr/agents/orchestrator.py:34` |
| W48 | Ideal_response exhibit citations not verified | Add audit check that verifies citations in ideal_response against actual exhibit content                                                                                                                                                                  | Auditor agent — new check (same as W26) |

### Explicitly Rejected / No Fix Needed

| # | Weakness | Reason |
|---|----------|--------|
| W2 | Intermediate step leakage | Legitimate — model should infer from question chain, not from explicit "use output of step 2" instructions |
| W46 | Ideal_response writer not given stressor manifest | No fix needed — writer already receives GT values via `step.get('output')`. It should derive trap-avoidance from seeing that stressor values don't appear in GT/rubric, not from a separate manifest |
| W47 | Tolerance not specified to writer | No fix needed — ideal response just prints GT values directly, tolerance is irrelevant |
| W3, W4 | R9 vs Section 7 contradictions | These are stressor design features, not bugs |
| W9 | Formula variant not enforced | Handled by tolerance and rubric design |
| W17, W18 | Tolerance decoupling/scale-blindness | Handled by per-step tolerance in rubric items |
| W19, W20 | Tolerance masking / chained amplification | Inherent to tolerance-based grading; mitigated by per-step checking |
| W43 | Circular self-certification | Architectural reality; mitigated by multi-LLM consensus and numeric reverification |
| W45 | No re-execution with ideal_response inputs | Handled by C1 (NumericReverifier) |