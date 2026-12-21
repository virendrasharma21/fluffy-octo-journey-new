# Plan to fix the 65 unusable cases

> ## EXECUTION STATUS (pipeline only — generated cases are regenerated, not patched)
>
> **Done**
> - **Step 3 / Group B (machine precision, critical).** `regime_gate.py`: cancellation floor is now
>   method-aware (`_CANCEL_FLOOR_ULP_NUMERIC = 4096` when the formula shows a quadrature / ODE /
>   root-finder marker, vs 8 for closed form) — the old `8·ulp` bound modelled a *single*
>   subtraction, and `case_520`'s key sat at 840×ulp(2π), i.e. 105× above it. Plus a new
>   `check_residual_is_structural_zero` for residuals that are analytically 0 and shipped as machine
>   epsilon (`case_1708`). Both wired into `ground_truth.py`. **Verified: both target failures now
>   dropped, all 6 regressions still pass** (incl. `case_230`'s original 1-ulp catch).
> - **Step 1 (part).** `C34` and `C36` added to `_REQUIRED_CHECKS` — both had `AUDIT_SYSTEM`
>   headings but were absent from the tuple, so the coverage gate exempted them without trace.
> - **Step 4 (2 of 9).** `cosmic_string_gw_spectrum` `G_mu**2 → G_mu**0.5` (wrong by 3.2e10× at the
>   CMB bound, 3.2e16× in the PTA range; the docstring's derivation argued *for* the quadratic
>   scaling and was rewritten). `phase_transition_gw_spectrum` `1.6e-5 → 1.65e-5`.
>   Remaining 7 quarantined with per-function repair notes in
>   `quarantine_corpus_functions.json`; all 9 names verified to resolve against the corpus.
>
> **Attempted and REMOVED — deterministic C36.** Comparing `final_answer` to the solution's terminal
> value does not work. Measured: "last line carrying a number" catches 7/7 but flags **49/60**
> unrelated cases; "answer appears in the last N lines" catches 2/7 at N=3 and 0/7 at N=20. In
> `case_1092` the correct 4313 is on line 70 and the shipped 3813 on line 64 of 79, with the last
> four lines being prose commentary. Both values sit mid-solution and distinguishing a result line
> from a remark is semantic, so C36 is enforced by the LLM auditor instead.
>
> **Attempted and NOT BUILDABLE — the `# check:` self-verification gate (§9, group D).** Proposed as
> the missing gate because `dust_extinction` fails its own checkpoints. Measured: 835 of 3122
> functions carry a `# check:` comment, but they are **pedagogical prose, not test vectors**
> ("recovers the standard lattice energy", "within ~10%"). A parser finds 146 candidates and
> inspection shows most of those are spurious — `thomson_coefficient` reads "At T=300 -> mu_T = 30…"
> as input 300 / expect 300; `meissner_magnetization` reads "2*lambda/d=0.1" as expect 2.
> **Prerequisite pipeline change:** require a fixed machine-checkable vector
> (`# check: f(a=..., b=...) -> <number>` with a tolerance) on every new corpus function, then
> migrate the 835. Only after that does the gate become implementable.
>
> **Skipped by instruction** (case-level, regenerated not patched): steps 2, 5, 7 and the case half
> of 6. Their diagnoses below stand as the spec for regeneration.

Source: `stumped_audit_report.md` (211 items audited, 65 tier-Unusable) against `stumped.json`.

**Headline: the 65 defects have nine distinct origins, and they do not want the same fix.** Fixing them case-by-case is the wrong shape of work — 7 of them are one harness bug, 20 are one authoring-gate gap, 9 need physics changes in the corpus itself, and 2 are audit errors that need nothing at all. Sequenced by leverage rather than by id, a third of the list closes with three changes and no physics.

---

## 0. Verification of false positives

The audit's own method (blind solve + adjudicator + two adversarial verifiers) is strong, so its hit rate should be high. I independently re-derived the three flagged to me as suspect: **two are genuine audit errors, one is not.**

### `case_216_seeds_case_1_1` (id 5) — CONFIRMED false positive, close it

The audit says the key ships `|S| = 1.578` while the correlators sum to `−1.578`. But the prompt never writes the CHSH combination — it supplies four correlators and asks to "Calculate the CHSH parameter S". **Which of the four terms carries the minus sign is a relabelling freedom**: swapping the labels `B ↔ B'` flips the sign of `S` without touching the experiment. Both the classical bound (`|S| ≤ 2`) and Tsirelson (`|S| ≤ 2√2`) are stated for the magnitude, so `|S| = 1.578` (no violation) is the convention-free physical content. Shipping `1.578` is defensible; this is §5b(1) "grade the invariant", already satisfied.

**Action: none.** Re-tier to Ships. If you want it airtight, add "report the magnitude |S|" to the prompt — but the case is not wrong as it stands.

### `case_626_seeds_case_1_1` (id 32) — CONFIRMED false positive, close it

The audit says `C_diff = τI/V_T` should be the "small-signal value" `τI/(2V_T)`. That is the **short-base** (transit-time-limited) result, where the stored charge is `Q = ½·τ_t·I`. The prompt opens with **"A long-base silicon p-n junction diode"** and supplies the **minority-carrier lifetime τ**. For a long-base diode the full lifetime is stored, `Q = τI`, so

```
C_diff = dQ/dV = τ · dI/dV = τI/V_T          (no factor of ½)
```

Back-solving the key confirms the case is internally consistent: `τ = C·V_T/I = 2.37894e-10 × 0.025852 / 1.076e-6 ≈ 5.7 µs`, and `1/(2πτ) ≈ 28 kHz`, matching the solution's own stated ~26 kHz validity note. **The audit applied the wrong regime's formula.**

**Action: none.** Re-tier to Ships.

### `case_20_seeds_case_1_1` (id 23) — NOT a false positive; the audit is correct

Flagged to me as a second false positive. I checked it and **disagree** — the arithmetic leaves no room:

- The prompt states `m = 3.082 pg` and spells out **"(picograms)"**.
- `pico` attaches to the **gram**: `1 pg = 1e-12 g = 1e-15 kg`. So `3.082 pg = 3.082e-15 kg`.
- The solution's Step 1 writes `m = 3.082 pg = 3.082e-12 kg` — high by 1000×.
- `b_c = 2√(km)` with `k = 2.301e4 N/m`:

| mass used | `b_c` |
| --- | --- |
| `3.082e-12 kg` (solution) | **5.326042e-4 kg/s** ← the shipped key |
| `3.082e-15 kg` (correct) | **1.684243e-5 kg/s** ← the audit's value |

The key is wrong by `√1000 ≈ 31.6×`. There is no reading of "picograms" that rescues `3.082e-12 kg`. **Treat as fatal, group C.** If this was meant to be nanograms the fix is the prompt, not the key — but as written the prompt is right and the solution is wrong.

**The remaining 62 were classified from the audit diagnosis cross-referenced against each case's `input_text` / `solution_process` — not independently re-derived.** Given that 2 of the 3 I did check in depth were audit errors, the false-positive rate on the rest is unlikely to be zero. §8 gives a targeted sweep to run *before* committing the expensive work.

---

## 1. Origin taxonomy

| origin | n | what actually went wrong | fix target |
| --- | --: | --- | --- |
| **A** | 7 | Harness extracted the wrong number from a *correct* solution | `final_answer` extraction |
| **B** | 4 | Float noise / below double precision shipped as physics | GT-build gate |
| **C** | 20 | Golden derivation error that propagated into the key | `ideal_response_md` + GT |
| **D** | 9 | Corpus equation wrong or physically incomplete | corpus function |
| **E** | 4 | Prompt asks a different quantity than the GT returns | `prompt_md` |
| **F** | 13 | Convention / normalisation not pinned | `prompt_md` pin |
| **G** | 2 | Underdetermined — required quantity never supplied | `prompt_md` (add given) |
| **H** | 4 | Fabricator coherence — givens mutually inconsistent | fabricator / drop |
| **I** | 2 | False positive (ids 5, 32) — both verified | none |

Two facts worth reading off this table before planning any work:

1. **Only 9 of 65 are physics errors in the corpus.** The corpus is in better shape than a 31% unusable rate suggests. 54 are authoring, harness or gate failures downstream of correct equations.
2. **Group A is free.** The report says it explicitly: *"the author transforms correctly in the body, then `final_answer` quotes the pre-boost value. The right number is already in the author's own text."* No physics needs redoing.

---

## 2. Group A — harness (7 cases) — DO THIS FIRST

**ids 67, 83, 103, 125, 130, 142, 204.** Every one asks for a boosted/observer frame; the worked solution performs the transform correctly and then `final_answer` ships the *pre-transform* intermediate. id 83's own Step 21 holds 4313 while the key says 3813; id 103's Step 4 and id 125's Step 4 are likewise correct.

**Root cause:** `final_answer` is being taken from the wrong step of the solution — almost certainly the last *numerically parseable* value rather than the declared terminal one.

**Fix**
1. Find the extraction in the case-export path and bind it to the **declared terminal quantity**, not the last number seen.
2. Re-export all 7 keys from the existing solutions. No re-authoring.
3. **Gate:** this is exactly what **C36 (closure / terminal)** exists to catch — *"the last value the response computes IS the declared answer"*. C36 is a heading in `AUDIT_SYSTEM` but is **absent from `_REQUIRED_CHECKS`** in `generate_rlvr_cases_physics.py`, so the coverage gate silently exempts it. Add `C36` (and `C34`, same gap) to that tuple.

**Expected yield: 7 fatal → Ships, for one code change.**

---

## 3. Group B — MACHINE PRECISION (4 cases) — **CRITICAL, treat as the top priority**

**ids 35, 96, 105, 163.** These are the worst defects in the entire report and should be ranked above everything else, including the corpus-physics group.

**Why they are worse than a wrong number.** Every other defect here is *reachable*: a solver who does the right physics gets a number, and the disagreement is a factor, a sign, or a convention. These four are **unreachable in principle** — the published key contains no physical signal at all, only floating-point noise. No prompt wording, no pin, no convention statement can rescue them, and a perfect physicist is graded wrong 100% of the time. They also silently poison any statistic computed over the set, because they look like ordinary four-significant-figure answers.

**Worked mechanism — `case_520_seeds_case_1_1` (id 35).** The solution integrates the orbit, accumulates φ over one radial period, then subtracts the Newtonian `2π` to get the advance:

| quantity | value |
| --- | --- |
| `2π` | 6.283185307179586 |
| `ulp(2π)` — smallest representable increment there | `8.8818e-16` |
| **shipped key** | `7.4607e-13 rad` = **840 × ulp(2π)** |
| **true advance** | `1.941e-35 rad` = `2.2e-20 × ulp` — **unresolvable in float64** |
| key / true | **3.84e22 ×** |

The key is not "imprecise", it is entirely accumulated quadrature noise. The physical answer is 19 orders of magnitude below what double precision can represent at 2π.

**Why the existing gate missed it — and this is the actionable part.** `regime_gate.check_gt_integrity` was built for exactly this pattern and did catch `case_230` (`mean(spacings) − 2π = −1 ulp`). Its rule is `|out| ≤ 8 · ulp(constant)`, i.e. a threshold of `7.1e-15` here. The key is `7.46e-13` — **105× above the floor**, so it passed.

> The `8·ulp` bound models a **single** subtraction. A quadrature or ODE solve accumulates error over many evaluations, so its noise floor is `~1e3 ulp`, not `~1 ulp`. The gate's threshold is right for the case it was written against and an order of magnitude too tight for every numerically-integrated one.

**Fix**
1. **Make the threshold method-aware.** Where the GT comes from `quad`/`solve_ivp`/any iterative routine, scale the floor by the accumulated error — either the solver's own reported `abserr` (scipy returns it; use it directly), or a conservative `~1e3 · ulp`. Prefer the reported error estimate: it is exact information the pipeline is currently discarding.
2. **Add a relative-precision test** independent of any named constant: if `|output|` is below `~1e-13 ×` the magnitude of the largest intermediate it was formed from, the signal is below float64 relative resolution — drop at GT build.
3. **Add an exact-zero check.** Where a residual is analytically zero (unitarity, a conserved quantity, a first integral), machine epsilon must never be shipped as a value — that is id 105, where the Cayley transform of a real `K` is *exactly* unitary and the key is `4.44e-16 = 2·eps`.
4. **Prefer a closed form when one exists** — id 163 has a first integral and was integrated numerically anyway.
5. **Sweep the whole 211, not just these 4.** The audit found these by re-deriving each item; a mechanical detector (answer magnitude vs the magnitudes it was formed from, plus an explicit `subtract π/2π/1` pattern) is cheap and does not depend on anyone noticing. Run it before shipping any of the remaining set.

**These must be GT-build drops, never prose fixes** — C28 is explicit that a round-off artifact is dropped and regenerated, not patched.

---

## 4. Group C — golden derivation errors (20 cases) — the biggest bucket

**ids 23, 51, 56, 62, 66, 68, 73, 81, 93, 104, 108, 138, 162, 166, 174, 182, 184, 190, 195, 199.**

These share a signature: **the shown work contains a defect that propagated into the key.** Sub-patterns already named in the report:

- **dropped factor of 2** — 68, 73, 174 (ordered vs distinct pairs; electron-only vs two-species; `F²/μ₀` vs `F²/(2μ₀)`). *The report also listed id 32 here; that one is a verified false positive — see §0.*
- **angular vs ordinary frequency** — 51, 62 (`A` is rad/s; Hz needs `A/2π`)
- **SI prefix / decade slip** — 23, 108
- **sign against the author's own stated convention** — 93, 182, 199
- **normalisation/measure** — 104 (per-site vs per-plaquette, factor 6), 68

**Fix**
1. Re-derive and re-issue each key. This is genuine per-case work — budget it as such (21 cases).
2. **Gate that would have caught most of them: C30** (`worked_steps` arithmetic must reproduce the GT) — but C30 only checks **top-level GT steps**. Every one of these hides *inside* the derivation. Two upgrades:
   - extend the solver's captured `intermediates` to closure-internal values (already implemented for nested single-call closures in `physics_eval_bridge`) so C30 has something to check against;
   - add a **units/prefix linter** on the worked steps: flag any conversion where the stated prefix and the numeric change disagree (would have caught 23 and 108 mechanically).
3. **Add a dimensional check on the demanded `answer_unit`** — id 207 (`J·s` demanded for a time) is dimensionally impossible and detectable without any physics.

---

## 5. Group D — corpus equation wrong (9 cases) — highest severity

**ids 123, 131, 136, 141, 146, 165, 171, 188, 207.** These are the only ones where the physics library itself is wrong, so they contaminate every future case built on those functions.

| id | function defect |
| --- | --- |
| 131 | Nambu-Goto plateau coded `∝ √(Gμ)`; correct is `(Gμ)²` — **27 orders off** |
| 188 | induced-GW kernel coefficient set to 1 — no induced-GW physics left |
| 146 | Bethe-Heitler logarithmic factor omitted from the cross-section |
| 171 | key is a truncated linearisation, not the DGLAP ODE solution it claims |
| 141 | CCM89 extinction polynomial truncated at 2nd order — fails its own checkpoints |
| 136 | asymptotic `V²/2` mode count invalid at `V = 3.22` (exact count is 6) |
| 123 | finesse formula mixes field and intensity coefficients |
| 165 | `f_peak` prefactor `1.6e-5` vs correct `1.65e-5` |
| 207 | `k_BT` deleted to make units work; demanded unit dimensionally impossible |

**Fix**
1. Repair each function **and its docstring together**, then re-run the checkpoint comment each carries (`# check:` lines) — 141 already fails its own.
2. **Quarantine before repair:** mark these 9 in the DKG so no new case is generated from them until fixed. Otherwise every regeneration re-issues the same defect.
3. 136 and 171 are *regime* failures (an asymptotic form used outside its validity). Add the validity bound as a hard `implicit_constraints` predicate so the gate rejects out-of-range draws rather than silently returning a wrong number.

---

## 6. Groups E / F / G — prompt-side (19 cases)

**E (4): prompt asks a different quantity** — 6, 12, 20, 177.
**F (13): convention not pinned** — 3, 19, 36, 40, 64, 80, 84, 100, 113, 143, 156, 178, 183.
**G (2): underdetermined** — 59, 85.

The GT is frozen and correct in all 19; only `prompt_md` moves.

**Already converted into RCGS rules this session** (no further spec work needed, just apply):
- **id 3** (synchrotron α sign) → §5b *"A convention you STATE must itself be CORRECT"*
- **id 12** (FoM missing π) → §5g *"The corpus HEDGES on purpose — the prompt must not harden the hedge"*
- **id 19** (thermoelastic sign) → §5b *"When the CORPUS fixes the sign, it is not a convention — it is the answer"*

**Fix for the rest**
1. **E**: re-target the ask to the quantity the GT returns (id 20 is the clean case — prompt says "magnitude", key ships negative; that is **C31/§5f answer-type parity** and should have been caught).
2. **F**: add a non-disclosing pin per §5d. Where the sign is a *relabelling freedom* (64: Zak phase `±π` are the same point mod 2π; note `−π` is outside the usual principal branch `(−π, π]`), prefer asking for the magnitude — same remedy as the confirmed FP at id 5.
3. **G**: supply the missing given (59 needs `Ω_γ` separately from `Ω_r`; 85 needs the parasitic-`C_p` treatment stated).

---

## 7. Group H — fabricator coherence (4 cases)

**ids 27, 42, 193, 210.** Givens that contradict each other: `F/A = 1.02e8 Pa` vs `Eε = 5.66e5 Pa` (**180×** apart, id 42); `D, V, ν` inconsistent with the stated `Re` (27); `Z_eff` inconsistent with the prompt's own trial function (210); secondary 4-s.f. SI restatements feeding an exponentially sensitive observable (193).

**Important distinction:** a *planted* inconsistency is a legitimate stressor. The defect is that here **the inconsistent value is load-bearing** — the GT consumes it. Per the standing rule, never "fix" a stressor by deleting it; fix the golden path so it consumes the authoritative value (**C29**).

**Fix**
1. 42, 210: the value-chooser's coherence loop should have rejected these. Add the cross-check as a hard predicate on the affected equations.
2. 27: the drag coefficient is genuinely undetermined at `Re = 9.6e7` (spans 0.1–0.44) — **retire the case**, or pin the correlation branch.
3. 193: forbid deriving an exponentially-sensitive observable from a rounded restatement; carry full precision.

---

## 8. Sequencing

| step | work | cases closed | cost |
| --- | --- | --: | --- |
| 1 | Fix `final_answer` extraction + add C34/C36 to `_REQUIRED_CHECKS` | **7** | one code change |
| 2 | Close ids 5 and 32 as verified false positives | **2** | none |
| 3 | Extend `check_gt_integrity` (relative-precision + exact-zero) | **4** | small, deterministic |
| 4 | Quarantine + repair the 9 corpus functions | **9** | physics work, highest severity |
| 5 | Prompt-side pins/re-targets (E/F/G), applying the 3 new RCGS rules | **19** | prose only, GT untouched |
| 6 | Fabricator coherence predicates; retire id 27 | **4** | medium |
| 7 | Re-derive the 20 group-C keys | **20** | largest, per-case |

Steps 1–3 close **13 cases for essentially no physics work** and should go first.

### Run the false-positive sweep BEFORE step 7

Two of the three cases I checked in depth were audit errors — a **~2 in 3 hit rate on the ones flagged as suspect**, and 2 of 65 overall so far. Both share one signature, and it is not the "auditor did bad arithmetic" kind:

> **The auditor substituted a neighbouring physical regime or convention for the one the prompt actually pins.**
> - id 32: applied the **short-base** diode formula to a prompt that says **long-base** in its first five words.
> - id 5: applied one specific CHSH sign convention where the prompt leaves the measurement-setting labels free, so the sign is a relabelling artefact and `|S|` is the invariant.

So the sweep is targeted, not generic. For each remaining flagged case, ask two questions:

1. **Does the prompt name a regime, branch or base case that the audit's formula does not respect?** (long/short base, thin/thick, laminar/turbulent, degenerate/non-degenerate, near/far field, optically thin/thick, injection vs cooled spectrum.) Grep the prompt's first sentences for such a qualifier and check the audit's proposed formula against it.
2. **Do key and audit differ by a relabelling-invariant amount?** A sign on a quantity defined mod 2π, a magnitude-vs-signed pair, an arbitrary branch choice. **id 64** (Zak phase `±π`) and **id 80** (per-junction vs total `R`, polarity unpinned) are the strongest candidates on this criterion — though note that for 64 the shipped `−π` sits outside the usual principal branch `(−π, π]`, so it may be a real defect after all.

This is minutes of work per case and directly de-risks the most expensive bucket. **Do not start step 7 until it is done** — group C is 20 re-derivations, and every false positive removed there is a full case of avoided work.

---

## 9. Recurrence prevention

Each group maps to a gate that exists but did not fire:

| origin | gate | why it missed |
| --- | --- | --- |
| A | **C36** (closure/terminal) | heading exists in `AUDIT_SYSTEM`, **absent from `_REQUIRED_CHECKS`** — silently exempt |
| B | **C28** (GT integrity) | keys on formula-subtracts-constant; blind to quadrature/ODE residuals |
| C | **C30** (per-step arithmetic) | iterates GT *steps*; these defects live inside the derivation |
| D | — | **no gate compares a function against its own `# check:` comment**; add one |
| E | **C13 / C31** | present but not enforced on `answer_unit` dimensionality |
| F | **C24 / C26** | check pins exist and reproduce GT; neither checks the convention is *true* — now covered by the two new §5b subsections |
| G | **C2 / R3** | leaf-input coverage compares numbers, not whether the quantity is derivable |
| H | **C29** | authoritative-value rule exists; the coherence loop is not enforcing it as a hard predicate |

**The single highest-value structural fix is adding `C34` and `C36` to `_REQUIRED_CHECKS`** — a check absent from that tuple is one the coverage gate lets the auditor skip without trace, which is the documented failure mode that function's own docstring warns about.

---

## Appendix — all 65, by origin

| id | sev | case_id | domain | origin | audit diagnosis | fix target |
| --- | --- | --- | --- | --- | --- | --- |
| 67 | fatal | `case_1488_seeds_case_1_1` | Astrophysics | **A** | Asks spacecraft frame; key = lab-frame circular speed (Step 10 had it right) | `final_answer` extraction |
| 83 | fatal | `case_1092_seeds_case_1_1` | Other Physics | **A** | Asks frame S′; key = lab 3813 (author's Step 21 has 4313) | `final_answer` extraction |
| 103 | fatal | `case_1457_seeds_case_1_1` | Basic Physics | **A** | Asks observer frame; key = lab frame (author's Step 4 correct) | `final_answer` extraction |
| 125 | fatal | `case_1967_seeds_case_1_1` | Quantum Physics | **A** | Asks frame S′; key = lab momentum (author's Step 4 correct) | `final_answer` extraction |
| 130 | fatal | `case_2394_seeds_case_1_1` | Fluid Dynamics | **A** | Asks colleague's frame; key = raw √(2gh), no boost applied | `final_answer` extraction |
| 142 | fatal | `case_1518_seeds_case_1_1` | Magnetohydrodynamics | **A** | Asks frame S′; key = plasma-rest-frame slow-mode speed | `final_answer` extraction |
| 204 | fatal | `case_2494_seeds_case_1_1` | Soft Matter Physics | **A** | Asks instrument frame "using the Galilean transformation"; key is pre-transform | `final_answer` extraction |
| 35 | fatal | `case_520_seeds_case_1_1` | General Relativity | **B** | Perihelion shift extracted from float64 quadrature = pure roundoff | GT-build gate |
| 96 | fatal | `case_1264_seeds_case_1_1` | Basic Physics | **B** | Displacement really \~1e-37595 m; key is scipy noise | GT-build gate |
| 105 | fatal | `case_1708_seeds_case_1_1` | Quantum Physics | **B** | Cayley transform of real K is exactly unitary; residual is 0, key is machine epsilon | GT-build gate |
| 163 | fatal | `case_1987_seeds_case_1_1` | Soft Matter Physics | **B** | RK integration artifact; closed-form first integral exists | GT-build gate |
| 23 | fatal | `case_20_seeds_case_1_1` | Basic Physics | **C** | 3.082 pg → 3.082e-12 kg; pico attaches to gram | `ideal_response_md` + GT |
| 51 | fatal | `case_1224_seeds_case_1_1` | Quantum Physics | **C** | FWHM in Hz set to A; should be A/2π | `ideal_response_md` + GT |
| 56 | fatal | `case_882_seeds_case_1_1` | Astrophysics | **C** | Threshold denominator has spurious ×2; key sits below threshold | `ideal_response_md` + GT |
| 62 | fatal | `case_557_seeds_case_1_1` | Quantum Physics | **C** | Same A vs A/2π error, and unit demanded is Hz | `ideal_response_md` + GT |
| 66 | major | `case_994_seeds_case_1_1` | Condensed Matter Phy | **C** | Two compensating √10 errors; number within 1% but every intermediate wrong | `ideal_response_md` + GT |
| 68 | fatal | `case_600_seeds_case_1_1` | Computational Physic | **C** | Prompt pins one count per distinct pair; key uses ordered-pair normaliser | `ideal_response_md` + GT |
| 73 | fatal | `case_427_seeds_case_1_1` | Astrophysics | **C** | Cooling time drops ion thermal energy in a two-species plasma | `ideal_response_md` + GT |
| 81 | fatal | `case_432_seeds_case_1_1` | Quantum Physics | **C** | Key is the mean of the S² diagonal, not an eigenvalue | `ideal_response_md` + GT |
| 93 | fatal | `case_1465_seeds_case_1_1` | General Relativity | **C** | Photon falls 6004 m → blueshift, positive; key negative | `ideal_response_md` + GT |
| 104 | fatal | `case_1277_seeds_case_1_1` | Computational Physic | **C** | Wilson action per site vs per plaquette — factor D(D−1)/2 = 6 | `ideal_response_md` + GT |
| 108 | fatal | `case_1992_seeds_case_1_1` | Quantum Physics | **C** | 2π×1.709e9 written as 1.074e11 rad/s — one decade | `ideal_response_md` + GT |
| 138 | fatal | `case_1646_seeds_case_1_1` | Soft Matter Physics | **C** | Pole-exclusion trapezoid keeps the excluded abscissa | `ideal_response_md` + GT |
| 162 | fatal | `case_1580_seeds_case_1_1` | Astrophysics | **C** | SZ: key applies the ΔT/T function to ΔI/I | `ideal_response_md` + GT |
| 166 | fatal | `case_1534_seeds_case_1_1` | General Relativity | **C** | Lapse/shift misread as m/s against the prompt — factor c | `ideal_response_md` + GT |
| 174 | fatal | `case_1914_seeds_case_1_1` | General Relativity | **C** | EM stress-energy F²/μ₀ missing the ½ | `ideal_response_md` + GT |
| 182 | fatal | `case_2495_seeds_case_1_1` | Other Physics | **C** | Navier coefficient positive-down against the prompt's stated z-up convention | `ideal_response_md` + GT |
| 184 | major | `case_1971_seeds_case_1_1` | Astrophysics | **C** | Arithmetic slip combining primordial + metal cooling terms | `ideal_response_md` + GT |
| 190 | fatal | `case_2629_seeds_case_1_1` | Quantum Physics | **C** | Quoted root doesn't satisfy the author's own quantisation condition; 1.42% off | `ideal_response_md` + GT |
| 195 | fatal | `case_2427_seeds_case_1_1` | Photonics & Laser Ph | **C** | One dispersion length broadens an unchirped Gaussian by √2 — not applied | `ideal_response_md` + GT |
| 199 | fatal | `case_1805_seeds_case_1_1` | Other Physics | **C** | Free-end shear BC sign against the author's own stated convention | `ideal_response_md` + GT |
| 123 | fatal | `case_1871_seeds_case_1_1` | Photonics & Laser Ph | **D** | Finesse formula mixes field and intensity coefficients (prompt labels both) | corpus function |
| 131 | fatal | `case_1732_seeds_case_1_1` | Cosmology | **D** | Nambu-Goto plateau ∝√(Gμ), not (Gμ)² — 27 orders off | corpus function |
| 136 | fatal | `case_1639_seeds_case_1_1` | Photonics & Laser Ph | **D** | Asymptotic V²/2 invalid at V=3.22; exact count is 6 modes | corpus function |
| 141 | fatal | `case_2446_seeds_case_1_1` | Astrophysics | **D** | CCM89 extinction polynomial truncated at 2nd order; fails its own checkpoints | corpus function |
| 146 | fatal | `case_2024_seeds_case_1_1` | High Energy & Partic | **D** | Bethe-Heitler logarithmic factor omitted from the cross-section | corpus function |
| 165 | major | `case_2501_seeds_case_1_1` | Cosmology | **D** | f_peak prefactor 1.6e-5 vs correct 1.65e-5 | corpus function |
| 171 | fatal | `case_1834_seeds_case_1_1` | High Energy & Partic | **D** | Key is a truncated linearisation, not the DGLAP ODE solution claimed | corpus function |
| 188 | fatal | `case_1884_seeds_case_1_1` | Cosmology | **D** | Induced-GW kernel coefficient set to 1 — no induced-GW physics left | corpus function |
| 207 | fatal | `case_27_seeds_case_1_1b` | Soft Matter Physics | **D** | Unit demanded is J·s — dimensionally impossible for a time; k_BT deleted to match | corpus function |
| 6 | fatal | `case_974_seeds_case_1_1` | Condensed Matter Phy | **E** | Asks skyrmion radius; πD/4K is the domain-wall width. Radius needs exchange stiffness A, never | `prompt_md` re-target |
| 12 | fatal | `case_412_seeds_case_1_1` | Cosmology | **E** | Prompt says "reciprocal of the area"; key = 1/√detC, drops π | `prompt_md` re-target |
| 20 | major | `case_874_seeds_case_1_1` | Fluid Dynamics | **E** | Prompt says "magnitude"; key ships negative | `prompt_md` re-target |
| 177 | major | `case_2248_seeds_case_1_1` | Soft Matter Physics | **E** | Zimm D uses R_g; Stokes-Einstein friction needs the supplied R_H | `prompt_md` re-target |
| 3 | fatal | `case_999_seeds_case_1_1` | Astrophysics | **F** | Prompt defines α by S_ν∝ν^α; key uses +(p−1)/2, sign flipped | `prompt_md` pin |
| 19 | minor | `case_583_seeds_case_1_1` | Other Physics | **F** | Thermoelastic stress sign unpinned (compressive under tension-positive) | `prompt_md` pin |
| 36 | major | `case_555_seeds_case_1_1` | Quantum Physics | **F** | Binding energy is positive by convention; key is the negative level energy | `prompt_md` pin |
| 40 | major | `case_1239_seeds_case_1_1` | Soft Matter Physics | **F** | Key declares the prompt's only exponent (2.5) wrong, supplies 2 from nowhere | `prompt_md` pin |
| 64 | major | `case_123_seeds_case_1_1` | Condensed Matter Phy | **F** | Zak phase ±π identical mod 2π but 200% apart to a signed grader | `prompt_md` pin |
| 80 | major | `case_1421_seeds_case_1_1` | Condensed Matter Phy | **F** | R per-junction or total? polarity also unpinned | `prompt_md` pin |
| 84 | major | `case_1250_seeds_case_1_1` | Soft Matter Physics | **F** | DLVO double-layer model not pinned; 16% spread | `prompt_md` pin |
| 100 | major | `case_538_seeds_case_1_1` | Statistical Mechanic | **F** | Landau F(φ) functional never written; normalisations differ by hundreds of % | `prompt_md` pin |
| 113 | major | `case_1445_seeds_case_1_1` | Photonics & Laser Ph | **F** | Brillouin G: exp(g·I·L_eff) or the exponent itself? | `prompt_md` pin |
| 143 | major | `case_1942_seeds_case_1_1` | High Energy & Partic | **F** | Transition-radiation yield normalisation never pinned | `prompt_md` pin |
| 156 | major | `case_2413_seeds_case_1_1` | Astrophysics | **F** | Relaxation-time prefactor convention unpinned, 4 s.f. demanded | `prompt_md` pin |
| 178 | major | `case_2132_seeds_case_1_1` | High Energy & Partic | **F** | Two-loop integration measure never stated | `prompt_md` pin |
| 183 | fatal | `case_2368_seeds_case_1_1` | Magnetohydrodynamics | **F** | NTM governing equation never written; answer fixed by unstated convention | `prompt_md` pin |
| 59 | major | `case_1240_seeds_case_1_1` | Cosmology | **G** | l₁ depends on Ω_γ; only Ω_r (photons+neutrinos) given | `prompt_md` add given |
| 85 | major | `case_1340_seeds_case_1_1` | Applied Physics | **G** | Parasitic C_p across L dismissed as "parallel, so negligible" — that's why it adds | `prompt_md` add given |
| 27 | fatal | `case_898_seeds_case_1_1` | Fluid Dynamics | **H** | C_D at Re=9.6e7 undetermined (spans 0.1–0.44); D,V,ν contradict stated Re | fabricator / retire |
| 42 | fatal | `case_103_seeds_case_1_1` | Applied Physics | **H** | F/A = 1.02e8 Pa vs Eε = 5.66e5 Pa — givens inconsistent by 180× | fabricator / retire |
| 193 | fatal | `case_2555_seeds_case_1_1` | Computational Physic | **H** | Used secondary 4-s.f. SI restatements; observable exponentially sensitive | fabricator / retire |
| 210 | major | `case_63_seeds_case_1_1b` | Quantum Physics | **H** | Given Z_eff inconsistent with the prompt's own trial function | fabricator / retire |
| 5 | major | `case_216_seeds_case_1_1` | Quantum Physics | **I** | CHSH: correlators sum to −1.578; key ships /S/ without asking for it | none — close as FP |
| 32 | major | `case_626_seeds_case_1_1` | Applied Physics | **I** | Long-base diode C_diff = τI/V_T; small-signal value is τI/(2V_T) | none — close as FP |
