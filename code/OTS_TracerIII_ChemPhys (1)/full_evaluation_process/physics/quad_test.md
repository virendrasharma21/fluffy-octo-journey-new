# Quadrature ground-truth hardening — `safe_integrate`

**Status:** built, validated (16/16 unit matrix), wired into the fabricator GT path, and
audited against the full physics corpus (123 quad-using functions). **4 live silent
ground-truth bugs found and fixed.**

---

## 1. The problem (case_11)

`scipy.integrate.quad(f, a, b)` opens with a single 21-point Gauss–Kronrod rule over the
whole interval. If the integrand mass is a localized spike occupying ≪1 % of `[a, b]`,
**all 21 nodes miss it**, the default absolute-tolerance floor (`epsabs=1.49e-8`) is
satisfied on a near-zero estimate, and quad returns a value that can be **~10¹⁶ too
small with `ier=0` (no warning)**. The same routine is silently wrong for densely
oscillatory integrands (it cannot resolve more than ~n/2 cycles). This produced wrong
ground truth that looked physically plausible — e.g. case_11's multicolor-disk spectral
luminosity, stored as `1.859×10⁻¹⁷ W/Hz` when the true value is `0.622 W/Hz`.

## 2. Why "always use 20,000 points" is **not** the fix

A fixed high-order Gauss rule was considered and **rejected on evidence**:

- **Insufficient for narrow spikes.** The required order scales as `n ∝ 1/√(support)`.
  `inspiral_matched_filter_snr` has support fraction **10⁻³¹**; at n=20,000 it is still
  **100 % wrong** (returns ~0 for a true SNR of 8.59). There is no universal "enough" n.
- **Catastrophically wrong for oscillatory integrands.** For a `k`-cycle integrand the
  Nyquist requirement is `n ≈ 2k`; a 12,864-cycle kernel needs n > 25,728, so 20,000 is
  **~1000× wrong** (and sign-flipped). Fourier/FFT/wave kernels are common in physics.
- **~10⁴× slower on every call.** Generating `roots_legendre(20000)` costs **~6 s per
  call** (and `roots_legendre(50000)` ~35 s); the node table dominates, not the
  integrand. Across the corpus × every GT evaluation this is prohibitive.
- **Round-off floor.** Past some n, more points make the result *worse* (cancellation in
  summing 10⁴–10⁵ weighted terms).

The correct fix puts the nodes **where the integrand lives** (a change of variables or
the matched special rule) on the *adaptive* rule at low order — and **verifies**.

## 3. The fix: `safe_integrate.safe_quad`

`python/tracer_kb/rlvr_physics/safe_integrate.py` — a signature-compatible drop-in for
`scipy.integrate.quad` (returns `(value, err)`):

1. **Classify** the integrand by sampling it on a linear **and** log grid (a wide-domain
   inner spike is invisible to linear sampling — the very bug — but the log grid resolves
   it): `spike` (mass support tiny) · `oscillatory` (many sign changes) ·
   `endpoint_singular` (blows up at an end) · `smooth`.
2. **Route** to the matched method on the adaptive rule at low order:

   | kind | method |
   |---|---|
   | spike | **localize on the peak window** `[lo,hi]` (split at the support window + `points=peak`), **log-substitute the wide tails** — resolves a peak narrow in linear *or* log space |
   | oscillatory | **panel subdivision** so each panel holds O(1) cycles; resolution-doubling check |
   | endpoint_singular | **QAGS** (ε-extrapolation) verified by **tanh-sinh** |
   | smooth | plain adaptive quad |

   Cases the caller already handled — `weight=` (QAWO/QAWS Fourier/singular kernels),
   `points=`, infinite limits, `full_output` — **delegate** to the genuine quad.
3. **Verify** the routed value against the **closest of several independent
   high-accuracy methods** (the route-specific reference, tanh-sinh, log-substitution,
   dense Simpson) plus the integrand's own scale `∫|f|` (so a genuinely-near-zero
   integral is not falsely flagged), at a **2 % catastrophe tolerance** (the verify
   guards against orders-of-magnitude failure, not 0.1 % precision). **Raise**
   `QuadratureError` if no independent method confirms it — the next case_11 fails
   **loudly** at GT time instead of poisoning training data.

## 4. Validation (unit matrix — 16/16)

`safe_quad` was tested on hand-built integrands spanning every mode. It **fixes** both
spike cases (case_11 `4.7×10⁻¹⁹ → 1.575×10⁻²`; the 100×-narrower worse case `0 →
6.44×10⁻¹²`), resolves oscillatory (40 / 300 / 12,864 cycles) and every endpoint
singularity (`1/√x`, `log x`, `x⁻⁰·⁸`, `(1−x)⁻⁰·⁵`), nails an interior δ-like spike, and
crucially **never false-raises** on smooth / genuine-zero (`∫₋₁¹x dx`) / correct-tiny
(`∫₁₀²⁰e⁻ˣ²`) integrands — all in **3–16 ms** (the lone 89 ms is the pathological
12,864-cycle case).

## 5. Corpus audit (`quad_audit.py`)

Every corpus function whose source references a 1-D `.quad(` was executed (defaults +
name-based physical guesses for required args), its **real** integrand captured by
intercepting `scipy.integrate.quad`, and integrated three ways — naive / fixed-20k /
safe_quad — vs safe_quad's internally cross-verified value (a sampled subset
independently re-verified against tanh-sinh + log-sub + dense Simpson).

```
1-D quad sites referenced in source:                       180 functions
quad-using functions executed + fired quad:                123
  naive adaptive quad WRONG (>1e-3):                          5   (4 real bugs + 1 artifact)
  fixed-20,000-pt Gauss BREAKS:                               3   (1 real + 2 artifacts)
  safe_quad RAISED:                                          16   (all 16 = audit input artifacts)
  integrand kinds: smooth 105 · endpoint_singular 10 · spike 7 · oscillatory 1
```

### 5.1 The 4 confirmed silent ground-truth bugs (verified vs independent gold)

| function | naive quad returns | true value | naive error | fixed-20k | safe_quad |
|---|---|---|---|---|---|
| `inspiral_matched_filter_snr` | **1.83×10⁻⁹⁴** | 8.590 | 100 % | ❌ 100 % (support 10⁻³¹) | ✅ exact |
| `kramers_opacity` | **0.0** | 8.88×10²¹ | 100 % | ✅ | ✅ exact |
| `free_free_opacity` | **0.0** | 3.35×10⁻⁵ | 100 % | ✅ | ✅ exact |
| `electronic_specific_heat_coefficient` | 7.07×10⁻²⁶ | 6.81×10⁻²⁶ | 3.7 % | ✅ | ✅ exact |

All four "true value" columns are the consensus of tanh-sinh + log-substitution + dense
Simpson (agreement to ≤10⁻¹⁴). **`inspiral_matched_filter_snr` is the decisive case:**
naive returns 10⁻⁹⁴ and even 20,000 points fails (the spike is 10⁻³¹ of the domain) —
**only safe_quad recovers the true SNR of 8.59.** Three of the four are accretion/stellar
opacity & specific-heat integrals whose GT was silently zero or low.

### 5.2 The 16 raises are all audit artifacts, not safe_quad faults

- **13** functions take a *callable* argument (an integrand/kernel passed in); the audit
  handed them a float → `TypeError: 'float' object is not callable`. They never ran.
- **3** received non-physical guessed inputs → a `nan`/`inf`/reversed-limits integrand
  (`ising_2d_magnetization_onsager`, `maier_saupe_*`).

An earlier run raised on **5 additional** legitimate physics integrals
(`bcs_energy_gap_zero_T`, `bohr_sommerfeld_quantization`, `conformal_time_matter`,
`cosmo_sigma_r_definition`, `transition_radiation_threshold`) — those were **real
false-raises** caused by verifying against a single, sometimes-weak reference; fixed by
the multi-reference verify (§3.3). All 5 now resolve correctly. **No legitimate integral
in the corpus false-raises.**

## 6. Wiring — every corpus quad routes through it via the fabricator

`physics_eval_bridge.load_physics_corpus()` now calls `install_safe_quad()` immediately
after `exec_module`, patching the one shared `scipy.integrate.quad` symbol. Because every
corpus function resolves `_ig.quad` / `integrate.quad` against that symbol at call time,
**all 269 `.quad(` sites are hardened with zero edits to the corpus**, active whenever
the fabricator loads it for ground-truth execution.

## 7. Limitations & follow-ups

- **Sub-resolution narrow peaks (a fundamental limit, surfaced by adversarial review).**
  `safe_quad` detects a spike by sampling the integrand; it therefore resolves any peak
  down to roughly the **classifier's sampling resolution** (~10⁻³–10⁻⁴ of the domain in
  log space). A peak *narrower than that* in a **raw** wide-domain variable — e.g. a
  fabricated Breit-Wigner/Lorentzian resonance with Γ/E₀ ≲ 10⁻⁴ integrated in raw energy
  over `[10³, 10⁷]` — can be **missed entirely and silently** (the peak falls between
  samples, so the routed method *and* every reference straddle it and false-agree). This
  is **not a `safe_quad` defect but a fundamental property of black-box quadrature**: no
  finite sampling can detect a feature it never lands on, and it is indistinguishable from
  a genuinely-small integral. **Mitigation (structural, not algorithmic):** such integrals
  must be expressed with a **substituted/dimensionless variable** (making the peak
  O(1)-wide), **infinite limits** (QAGI), or an explicit **`points=`** at the known peak.
  **The current corpus is safe** — every resonance/line-shape integral already uses a
  substituted/dimensionless or infinite-limit variable (verified in review). **The
  fabricator must enforce this** for any fabricated line-shape: never emit a raw-variable
  wide-domain narrow resonance. (Improvements already applied: the spike route now
  localizes on the detected peak window and log-subs the tails, extending reliable
  resolution to ~10⁻⁴ and eliminating the worse-than-stock regression at Γ/E₀≈10⁻⁴.)
- **Audit input quality.** Required args were filled with name-based guesses; ~57 of the
  180 quad-referencing functions did not fire quad (or failed) on those inputs. A
  follow-up should re-run the audit with **fabricator-generated** inputs for full coverage
  and to retest the 13 callable-argument functions properly.
- **Multidimensional integrals.** `dblquad` (29), `tplquad` (9), `nquad` (1) are a
  separate 2-D/3-D resolution problem and are **not** yet routed through `safe_quad`;
  they need a multidimensional analog.
- **Fix the 4 source bugs at the GT layer.** With `safe_quad` installed they now return
  correct GT, but the four functions should also be spot-checked at their authored call
  sites, and any already-emitted cases that used them regenerated (as case_11 was).
- **Dense oscillation cost.** A ≳10⁴-cycle integrand costs ~90 ms via panel subdivision;
  if such kernels are common, expressing them with `weight='cos'/'sin'` (QAWO) is cheaper.

## 8. Files

- `python/tracer_kb/rlvr_physics/safe_integrate.py` — the hardened integrator.
- `python/tracer_kb/rlvr_physics/quad_audit.py` — the corpus audit harness (re-runnable).
- `python/tracer_kb/rlvr_physics/quad_audit_records.json` — per-function audit records.
- `python/tracer_kb/rlvr_physics/physics_eval_bridge.py` — wiring (`install_safe_quad`).
