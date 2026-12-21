# Physics audit — `stumped_3.json` (Grok 4.3 stumps)

**Date:** 2026-08-06
**Corpus:** `tracer_process/testing_models/3/stumped_3.json` — 151 numerical, single-turn physics cases
**Grading rule assumed:** model is correct if within **1 %** of `final_answer`
**Question:** for each case, are the question and the golden `solution_process` physically sound and mutually consistent, so that the stump is REAL rather than an artefact of a broken ground truth?

---

## 1. Headline result

| Metric | Count | Share |
| --- | --- | --- |
| Cases audited | 151 | 100 % |
| **Defective (unusable as shipped)** | **47** | **31.1 %** |
| — BLOCKER (drop, or the graded number is simply wrong) | 19 | 12.6 % |
| — MAJOR (usable only after a specific fix) | 28 | 18.5 % |
| Clean (stump is REAL) | 104 | 68.9 % |

**Interpretation.** Roughly one stump in three is false: the model was graded against a number that either answers a different question than the one asked, encodes a definite physics error in the golden, or cannot be reached without guessing an unstated convention. This is in line with the 26.6 % false-stump rate measured on `stumped2`, and the dominant root causes are the same ones (unstated correlations/conventions, graded sink ≠ terminal ask).

**Method.** Thirteen independent physics auditors, one per disjoint slice of the corpus, each recomputing every case numerically in Python from the numbers given in the prompt (not from the golden's own arithmetic), then adversarially attempting to refute each suspected defect before recording it. Independently of the agents, a deterministic sweep over all 151 records cross-checked `final_answer` against every `\boxed{}` / `Final answer:` value inside the corresponding `solution_process`, checked significant-figure adequacy against the 1 % band, and scanned for answer leakage into the prompt.

**Deterministic sweep results (all 151):**

- **0 cases** where `final_answer` disagrees with the golden's own stated/boxed value by more than 1 %. Internal drift between the worked solution and the graded number is *not* a failure mode in this corpus — the failures are upstream, in the physics itself.
- **1 case** (id 3) where the graded number appears verbatim in the prompt.
- **5 cases** (3, 48, 87, 112, 147) whose `final_answer` carries ≤ 3 significant digits, so the 1 % band is finer than the stated ground truth.
- **35/151 goldens** never restate the final number in a `Final answer:` or `\boxed{}` line (hygiene note only, not a physics defect).

---

## 2. A note on stressors

Every case is deliberately loaded with stressors: superseded/current value pairs, cross-domain constant dumps, false authority insertions ("Hamermesh states all irreducible characters are integers", "older textbooks quote $\chi=+\beta\,dC/dt$"), unit-system traps, frame-change red herrings that are genuine no-ops, and "the group's usual practice is to first map the entire …" procedural diversions.

**A stressor is not a defect.** In the overwhelming majority of cases the golden resolved the trap correctly — it took the current value over the superseded one, rejected the planted false formula, ignored the irrelevant constants, and recognised when a boost leaves the answer invariant. Those cases are scored CLEAN here even when the inputs are physically absurd, provided the prescribed chain is unambiguous and computable.

A stressor was scored as a defect **only where the golden itself consumed the wrong branch** — e.g. id 75, where the prompt's cgs-coefficient/SI-constants unit trap was sprung on the golden rather than on the model.

The defect classes below are therefore *not* about difficulty. They are about the ground truth being wrong, unreachable, or answering a different question.

---

## 3. Master defect table

Severity: **BLOCKER** = drop the case, or the graded number itself is wrong; **MAJOR** = usable once the stated fix is applied.

| id | case_id | subdomain | Sev | Problem | Required fix | Equations used |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | case_1020 | Quantum Physics | BLOCKER | **FWHM/HWHM convention error, ×3.99 (+299 %).** Prompt pins $\Gamma_{\rm res}=7.013\times10^{-22}$ J as the **full** width at half maximum, but Step 5 uses $T=\Gamma^2/[(E-E_r)^2+\Gamma^2]$, whose half-maximum is at $|E-E_r|=\Gamma$ — i.e. it treats $\Gamma$ as the **half**-width. Far off resonance the discrepancy is a clean factor 4. Golden $3.67955\times10^{-3}$; correct $9.22434\times10^{-4}$. A solver honouring the prompt's own FWHM wording is graded wrong. | Recompute `final_answer` to $9.22434\times10^{-4}$ and change Step 5 to $T=(\Gamma/2)^2/[(E-E_r)^2+(\Gamma/2)^2]$; or re-word the prompt so $\Gamma$ is the HWHM. | $T(E)=\frac{\Gamma_L\Gamma_R}{(E-E_r)^2+(\Gamma/2)^2}$, $\Gamma=\Gamma_L+\Gamma_R$ |
| 3 | case_590 | Cosmology | BLOCKER | **Answer leak + degenerate GT + ambiguous ask.** The graded value $0.0019$ is handed to the model verbatim in the prompt (`y = 0.0019`); the golden's entire derivation is "$y_{\rm distortion}=y_{\rm Compton}$". Zero physics is exercised. Worse, "spectral distortion amplitude" is defensibly $\Delta T/T=-2y=-0.0038$ in the Rayleigh–Jeans limit or $\Delta I/I$, both of which are graded wrong. Also only 2 s.f. under a 1 % band. | Drop, or re-target to a quantity that is actually computed from $y$ (e.g. $\Delta T/T$ at a stated frequency) and pin the definition in `prompt_md`. | $y=\int \frac{k_BT_e}{m_ec^2}n_e\sigma_T\,d\ell$; $\Delta T/T=-2y$ (R-J) |
| 7 | case_1029 | Soft Matter Physics | MAJOR | **Unit-prefix slip of $10^3$.** Step 3 asserts "$\zeta=1.297\ \mathrm{pg\,s^{-1}}=1.297\times10^{-12}\ \mathrm{kg\,s^{-1}}$", but $1$ pg $=10^{-15}$ kg. Error propagates linearly: golden $\tau_R=6.169\times10^{-7}$ s vs correct $6.169\times10^{-10}$ s (1000× high). The 2015/2023 $\zeta$ stressor pair was resolved correctly; the defect is pure prefix arithmetic. | Recompute `final_answer` to $6.169\times10^{-10}$ s and fix Step 3; or restate the prompt values in ng s⁻¹. | $\tau_R=\frac{\zeta N^2b^2}{3\pi^2k_BT}$ |
| 13 | case_841 | Astrophysics | BLOCKER | **Spurious $2\pi$ + missing $\sqrt{4\pi}$, ×22.27 (−95.5 %).** Golden invents $M_{\rm crit}=c_\Phi\Phi/(2\pi\sqrt{\mu_0G})=3.42009\times10^{30}$ kg. The quoted $c_\Phi\approx0.12$ is the Mouschovias–Spitzer **cgs** coefficient, defined by $M_{\rm crit}=c_\Phi\Phi/\sqrt{G}$; direct cgs evaluation and the correct SI transcription both give $7.6177\times10^{31}$ kg. The prompt never writes the relation, so even a correct solver cannot reproduce the golden. | Recompute `final_answer` to $7.618\times10^{31}$ kg and pin the exact relation with its $2\pi/\sqrt{4\pi}$ convention in `prompt_md`; otherwise drop. | $M_{\rm crit}=c_\Phi\Phi/\sqrt{G}$ (cgs) $=c_\Phi\Phi\sqrt{4\pi/(\mu_0G)}$ (SI) |
| 16 | case_273 | General Relativity | MAJOR | **Internal factor-4 contradiction over a primary datum.** Step 1 sets $\alpha=\frac{\hbar c^4}{15360\pi G^2}n$ **with** the prompt-supplied $n=4.0$; Step 2 then evaluates $P=\frac{\hbar c^6}{15360\pi G^2M^2}=544.729$ W **without** $n$. The golden's own $\alpha$ gives $P=2178.92$ W. A solver using the stated $n=4$ is failed by +300 %. | Either delete $n=4.0$ from `prompt_md` (544.729 W stands), or keep $n$ and recompute to $2.1789\times10^{3}$ W. One convention in both steps. | $\dot M=-\alpha/M^2$, $\alpha=n\hbar c^4/(15360\pi G^2)$; $P=n\hbar c^6/(15360\pi G^2M^2)$ |
| 17 | case_158 | Computational Physics | MAJOR | **Self-contradictory lumping algebra.** From $\mathbf M^{(e)}=\frac{\rho AL}{6}\begin{psmallmatrix}2&1\\1&2\end{psmallmatrix}$ the golden writes "$m=\frac12[\frac{\rho AL}{6}(2+1)]=\frac{\rho AL}{3}$", but $\frac12\cdot\frac36=\frac14$. Standard row-sum (HRZ) lumping gives $\rho AL/2=0.0511763$ kg — which the golden itself asserts in Step 19, contradicting its answer. The graded $0.0341175$ kg is merely the diagonal $M_{11}$; two such nodal masses sum to $\frac23\rho AL$, violating mass conservation. 1.5× off standard lumping. | Decide the quantity: row-sum → `final_answer` $0.0511763$ kg and fix the algebra; or diagonal entry → state that explicitly in `prompt_md` and delete the false row-sum derivation. | $\mathbf M^{(e)}=\frac{\rho AL}{6}[[2,1],[1,2]]$; $m_{\rm lump}=\rho AL/2$; $M_{11}=\rho AL/3$ |
| 18 | case_484 | Medical Physics | MAJOR | **Graded number depends on a bespoke, never-stated recipe.** Requires: unweighted linear LSQ of 4 doses vs $x$; take the **fit intercept** (121.9977, not any measured dose) as $D_{\rm mid}$; $\tan\theta=\text{depth}\times|{\rm slope}|/D_{\rm mid}$. None is in the prompt, and no standard wedge-angle definition has this form (ICRU wedge angle needs $\partial D/\partial z$). The profile is also non-monotonic (155.63, 100.50, 106.91, 124.94), so the linear fit is meaningless — residuals ±21 % of the fitted level. | Pin the full recipe in `prompt_md`, or replace with a monotonic wedged profile and a defensible isodose-tilt definition; otherwise drop. | LSQ $D(x)=ax+b$; $\theta=\arctan(z|a|/b)$ |
| 22 | case_360 | Astrophysics | MAJOR | **Unpinned factor-2 convention.** Golden uses $\tau_{AD}=\gamma\rho_i\rho_nL^2/P_B$ with $P_B=B^2/2\mu_0$ → $1.5013\times10^{13}$ s. The standard drift derivation ($v_D=f_L/\gamma\rho_i\rho_n$, $f_L\simeq B^2/\mu_0L$) gives exactly half, $7.507\times10^{12}$ s. The prompt states no formula, so the mainstream form is 100 % off. | Pin $\tau_{AD}=\gamma\rho_i\rho_nL^2/(B^2/2\mu_0)$ in `prompt_md`, or adopt the drift convention and recompute to $7.507\times10^{12}$ s. | $\rho_n=2n_nm_p$, $\rho_i=n_im_p$; $\tau_{AD}=\gamma\rho_i\rho_nL^2/P_B$ |
| 25 | case_51 | Astrophysics | MAJOR | **Prompt and golden are different models.** Prompt says "a **single** grey slab … **opaque** in the thermal infrared" → $T_s=2^{1/4}T_{\rm eq}=1349.8$ K. Golden uses the N-layer form $T_{\rm eq}(1+\tau_{IR})^{1/4}=1707.06$ K: **+26.5 %**. A third common grey convention $T_{\rm eq}(1+\tfrac34\tau)^{1/4}$ gives 1613.9 K. All three defensible readings are > 1 % apart; none is pinned. | Pin "use $T_s=T_{\rm eq}(1+\tau_{IR})^{1/4}$" and drop the "single opaque slab" wording, or re-describe as an N-grey-layer column. Otherwise drop. | $T_s=T_{\rm eq}(1+\tau)^{1/4}$ vs $2^{1/4}T_{\rm eq}$ vs $T_{\rm eq}(1+\tfrac34\tau)^{1/4}$ |
| 29 | case_733 | Medical Physics | MAJOR | **Named-quantity mismatch, ×4.63.** Prompt asks "determine the dose **buildup factor**" but already supplies "$B=79.8809$" — and $B$ *is* the dose buildup factor. Golden computes $D=Be^{-\mu x}=17.2690$, the transmission factor *with* buildup. The golden's own check ("at zero thickness $D=B$") concedes the mislabel; a literal answer of 79.88 is graded wrong. | Rename the ask in `prompt_md` to "dose transmission factor including buildup, $Be^{-\mu x}$"; label $B$ as the buildup factor. Keep 17.269. | $\mu x=1.53162$; $D=Be^{-\mu x}$ |
| 30 | case_962 | Astrophysics | MAJOR | **Golden computes $\Delta T/T$, prompt asks $\Delta I_\nu/I_\nu$; ×3.371 (237 %).** The two differ by $xe^x/(e^x-1)=3.37143$ at $x=3.2393$. Golden $-4.85916\times10^{-5}$ vs correct $-1.63823\times10^{-4}$. The Itoh–Nozawa relativistic evaluation itself is correct. | Change the ask to $\Delta T/T$ (keep $-4.85916\times10^{-5}$), or keep $\Delta I_\nu/I_\nu$ and recompute to $-1.63823\times10^{-4}$. | $\Delta T/T=y[Y_0+\theta_eY_1]$; $\Delta I/I=(\Delta T/T)\,xe^x/(e^x-1)$ |
| 31 | case_1482 | Medical Physics | MAJOR | **Direction of the factor unpinned; golden is the reciprocal of clinical convention, ×24.6.** Golden ${\rm CF}=(d_2/d_1)^2=4.95548$; the standard radiotherapy inverse-square correction from calibration to new geometry is $[(\mathrm{SSD}_1+d_1)/(\mathrm{SSD}_2+d_2)]^2=0.201797$. The prompt never says which distance is numerator. | Pin the direction in `prompt_md`, or change `final_answer` to 0.201797. | $d=\mathrm{SSD}+\text{depth}$; ${\rm CF}=(d_2/d_1)^2$ or reciprocal |
| 32 | case_1138 | Cosmology | MAJOR | **Invented normalisation with no standard value.** Golden's "peak amplitude formula" $\Omega_{GW}=\Omega_{r,0}h^2A_\zeta^2$ appears nowhere in the prompt; for a delta-function curvature peak in RD the literature gives $\Omega_{GW,0}\simeq c_g\Omega_{r,0}\mathcal O(1)A_\zeta^2$ with $c_g\approx0.4$ and transfer $\approx0.8$, so a real second-order calculation lands several-fold away. The number produced is $\Omega_{GW}h^2$ while the asked symbol is $\Omega_{GW}$ (a further $h^2\approx0.47$, dodged by setting $h=1$). $k_{\rm peak}$, $f_\star$, $f$ never enter. | State the relation and normalisation explicitly, label the answer $\Omega_{GW}h^2$; otherwise drop. | $f_\star=ck_{\rm peak}/2\pi$; $\Omega_{GW}h^2=\Omega_{r,0}h^2A_\zeta^2$ |
| 33 | case_1232 | Fluid Dynamics | BLOCKER | **Graded answer is the wrong frame, +69.3 %.** Question asks efflux speed "as measured by an observer moving horizontally at $u=1.500$ m/s"; the golden's Step 2 computes exactly that, $v'=2.16457$ m/s — but `final_answer` is $3.66457$, the lab-frame value. The golden also emits a stray two-part "(a)/(b)" answer for a single-answer question. | Change `final_answer` to $2.165$ m s⁻¹, or delete the moving-observer clause. Remove the (a)/(b) block. | $v=\sqrt{2gh}$; $v'=v-u$ |
| 34 | case_40 | Applied Physics | MAJOR | **Carrier sign dropped; sign is graded but undeterminable.** Golden uses $V_H=IB/(net)$ with $e>0$ → $-2.22899\times10^{-4}$ V, the *positive-carrier* form, despite the prompt stressing "n-type", "expected polarity based on the sign of the charge carriers", "with the correct sign". For n-type, $R_H=-1/(ne)$ → $+2.22899\times10^{-4}$ V. The prompt also never fixes axes or which transverse contact is $+$. Magnitude is correct. | Pin geometry and sign in `prompt_md` ($\hat x\parallel I$, $\hat z\parallel B$, $V_H=V(+y)-V(-y)$) and use $q=-e$ — i.e. flip the sign unless the geometry is redefined. | $V_H=IB/(nqt)$, $q=-e$; $R_H=-1/(ne)$ |
| 35 | case_1030 | Quantum Physics | MAJOR | **Saha equation missing the electron-spin degeneracy factor 2 — exactly ×2 (100 %).** Golden $4.94796\times10^{24}$ m⁻³; standard Saha gives $9.89591\times10^{24}$ m⁻³. | Insert the factor 2 and recompute to $9.89591\times10^{24}$ m⁻³; or state in `prompt_md` that $g_{\rm ion}$ already absorbs the electron spin weight. | $\frac{n_en_i}{n_n}=\frac{2g_i}{g_n}\left(\frac{2\pi m_ek_BT}{h^2}\right)^{3/2}e^{-E_i/k_BT}$ |
| 39 | case_492 | Quantum Physics | MAJOR | **Graded sink ≠ terminal ask, +24.9 %.** The prompt ends with sub-question 2 ("determine $\omega'$ in $S'$"), but `final_answer` is the part-1 lab value $1.63547\times10^{23}$ rad s⁻¹. The golden's own part-2 result is $\omega'=2.042\times10^{23}$. A model that answers the last question correctly is automatically failed. | Drop sub-question 2 so the terminal ask is $\omega_{\rm lab}$, or move the graded item to $\omega'$ and recompute to $2.0424\times10^{23}$ rad s⁻¹. | $\omega=c\sqrt{k^2+(mc/\hbar)^2}$; $\omega'=\gamma(\omega-\beta ck_x)$ |
| 45 | case_1615 | Medical Physics | MAJOR | **Exponents and energy unit never stated.** Prompt says only "a well-known power-law approximation". Golden silently adopts $Z^{4.5}/E_{\rm keV}^{3}$. Competing standard choices give $Z^4/E^3$: −58 %; $Z^5/E^3$: +140 %; $Z^{4.5}/E^{3.5}$: −88 %; $E$ in eV: $10^9$ slip. "Relative to a reference" is also never defined. | Pin verbatim: "use $\sigma_{\rm pe}\propto Z^{4.5}/E^{3}$ with $E$ in keV, relative to a reference of unity". `final_answer` unchanged. | $\sigma_{\rm pe}\propto Z^{4.5}/E_{\rm keV}^{3}$ |
| 47 | case_1263 | General Relativity | BLOCKER | **Ground truth is pure floating-point noise.** Exterior Schwarzschild is Ricci-flat, so the exact answer is $R=0$ — the golden says so in Step 6 and then reports the catastrophic-cancellation residue $3.19390\times10^{-85}$ m⁻² as the graded value, admitting it "reflects the finite-precision cancellation". The residue is not reproducible (depends on operation ordering), so no model can hit it, and every model giving the physically correct $0$ is penalised. | Drop. (If retained, re-pose as a yes/no "is the exterior Schwarzschild Ricci scalar zero?" with GT $=0$ and an absolute tolerance.) | $R_{\mu\nu}=0\Rightarrow R=g^{\mu\nu}R_{\mu\nu}=0$ |
| 48 | case_836 | Photonics & Laser Physics | MAJOR | **Integer floor vs the prompt's own "four significant figures", 1.27 % — just outside the band.** Physics gives $M\approx V^2/2=33.4197$; the golden computes exactly that in Step 22 and then truncates in Step 24 to `final_answer` $=33$. The flooring is unjustified: $V^2/2$ is an asymptotic estimate, not a quantity to floor. | Recompute `final_answer` to $33.42$ (drop Step 24), or change the ask to an integer mode count and widen the tolerance. Do not leave a 4-s.f. instruction with an integer GT. | $NA=\sqrt{n_{\rm co}^2-n_{\rm cl}^2}$; $V=2\pi a\,NA/\lambda$; $M\approx V^2/2$ |
| 49 | case_280 | Cosmology | MAJOR | **Invented Lyth-bound normalisation, +112 %.** Golden uses $\Delta\phi/M_{\rm Pl}=\sqrt{r/0.01}\sqrt{N/60}=7.6525$. Integrating the actual bound $d\phi/dN=M_{\rm Pl}\sqrt{r/8}$ over $N=59.991$ gives $16.232\,M_{\rm Pl}$; the Baumann–McAllister form gives $17.110$. The golden's $\sqrt N$ scaling contradicts the linear-in-$N$ result of slow-roll integration. | Quote the bound literally in `prompt_md`, or switch to $\Delta\phi=NM_{\rm Pl}\sqrt{r/8}$ and recompute to $16.2322$. | $d\phi/dN=M_{\rm Pl}\sqrt{r/8}$, $r=16\varepsilon$ |
| 50 | case_1146 | High Energy & Particle | BLOCKER | **Sign error on the $n$–$p$ term, +18.4 %.** With $M=Zm_p+Nm_n-B$ and charge-symmetric $B$, the isobaric mass difference is $\Delta M=\Delta E_C-(m_n-m_p)c^2$, because the heavier-$Z$ member has one *fewer* neutron. Step 3 writes "$\Delta M=\Delta E_C+\Delta m_{np}=16.6505$ MeV"; correct is $14.0638$ MeV. The Coulomb term itself is right. | Change Step 3 to a subtraction and recompute `final_answer` to $14.0638$ MeV. | $\Delta E_C=\frac{3}{5}\frac{e^2(2Z-1)}{4\pi\varepsilon_0r_0A^{1/3}}$; $\Delta M=\Delta E_C-(m_n-m_p)c^2$ |
| 56 | case_1337 | Condensed Matter | BLOCKER | **Question–answer unit mismatch, 20 orders of magnitude.** Prompt: "give your answer **in meV**, to four significant figures"; `final_answer` $=-7.112\times10^{-22}$ with `answer_unit` **J** — the golden never converts back. In the requested unit the answer is $-4.4390$ meV. | Set `final_answer` $=-4.43895$ with `answer_unit` meV, or change `prompt_md` to request joules. | $E=-2J\mathbf S_1\!\cdot\!\mathbf S_2$; $1$ meV $=1.602176634\times10^{-22}$ J |
| 57 | case_352 | Photonics & Laser Physics | MAJOR | **Transform-limit convention never pinned; rival readings span 8 %–628 %.** Golden uses $\tau_{\min}=\hbar/E_{\rm cut}$. Equally standard readings give $h/E_{\rm cut}$ (6.28×), Gaussian TBP $0.441h/\Delta E$ (2.77×), and — using the *plateau* bandwidth $E_{\rm cut}-I_p$, the physically natural coherent bandwidth — $2.479\times10^{-18}$ s, already 8 % off. Nothing selects $\Delta E=E_{\rm cut}$ nor the $\Delta E\Delta t=\hbar$ normalisation. | Pin: "take the coherent bandwidth to be the full cut-off energy $E_{\rm cut}=I_p+3.17U_p$ and use $\tau_{\min}=\hbar/E_{\rm cut}$". Keep `final_answer`. | $E_{\rm cut}=I_p+3.17U_p$; $\tau_{\min}=\hbar/\Delta E$ |
| 59 | case_748 | Astrophysics | BLOCKER | **Two compounding errors, net ×1810.** (1) Density unit inconsistency ×1000: the calibration constant is built with the **cgs** $\rho_{\rm ref}=1$ while the target state uses the **SI** $\rho=69.54$. Consistent units either way give $\kappa_R=2.3881\times10^{-10}$ m² kg⁻¹, confirmed by the independent Kramers scaling check. (2) The declared composition factor $(Z+0.001)/(Z_{\rm ref}+0.001)=0.55238$ is defined and evaluated in Steps 17–19 but never applied in Step 20. | Use one unit system throughout and actually apply the composition ratio; recompute to $1.31915\times10^{-10}$ m² kg⁻¹ (or $2.38812\times10^{-10}$ if the composition factor is dropped from the formula). | $\kappa_R=A(h/k_BT)^3I_4/I_7$, $A\propto\rho T^{-1/2}$; $\kappa\propto\rho T^{-7/2}(Z+0.001)$ |
| 62 | case_1584 | Magnetohydrodynamics | MAJOR | **The asked quantity does not exist under the golden's own equation, and the equation is never given.** With $\Delta'r_s=+2304$ and the bootstrap term $+7.33\times10^4$ both positive, $dw/dt>0$ for every $w$ above the root, so the reported "saturated" width is the *unstable marginal* width; it is also 108× smaller than the stated seed threshold $w_c$. Separately, replacing the small-island bootstrap $1/w$ by the equally standard $w/(w^2+w_c^2)$ (Sauter/La Haye) gives 10.3× the golden. | Write the exact stationary MRE into `prompt_md` and relabel the ask as the **marginal/threshold** island half-width (or add a width-dependent $\Delta'(w)$ that truly saturates). Otherwise drop. | $\frac{\tau_R}{r_s}\dot w=\Delta'r_s+a_{bs}\beta_p\sqrt\varepsilon\frac{L_q}{L_p}\frac1w-a_{\rm pol}\frac{w_c^2}{w^3}$ |
| 64 | case_680 | Magnetohydrodynamics | MAJOR | **Missing $1/\sqrt2$ in the Parker dynamo-wave frequency, +41.4 %.** Golden asserts $\omega_0=\sqrt{|\alpha\Omega_{\rm shear}k|}$. The $\alpha\Omega$ dispersion relation gives $\omega^2=-i\alpha Gk$, so both cycle frequency and growth rate equal $\sqrt{|\alpha Gk|/2}=1.13763\times10^{-5}$ rad s⁻¹. The prompt supplies no formula, so any model applying the textbook Parker result is graded wrong. | Pin the order-of-magnitude form in `prompt_md`, or adopt the standard result and recompute to $1.13763\times10^{-5}$ rad s⁻¹. | $k=\pi/L$; $\omega^2=-i\alpha Gk\Rightarrow\omega_{\rm cyc}=\sqrt{|\alpha Gk|/2}$ |
| 71 | case_1646 | Other Physics | BLOCKER | **The graded quantity $S$ is never defined anywhere in the question.** The prompt gives $|G|=7$, $\chi_i=4.308$, $\chi_j=-0.1823$ and says only "Calculate the quantity $S$." The golden silently adopts $S=\chi_i\chi_j|G|=-5.49744$; obvious alternatives ($\chi_i\chi_j^*$, $\frac1{|G|}\chi_i\chi_j^*$, $|\chi_i|^2+|\chi_j|^2$) differ by factors of 7–49. Secondary: a group of order 7 is cyclic, all irreps 1-dimensional with $|\chi|=1$, so $\chi_i=4.308$ is impossible — the data contradict the stated group, removing the last route to infer $S$ by consistency. | Define $S$ explicitly in `prompt_md`, or drop. If retained, repair the order-7 framing. | $S=|G|\chi_i\chi_j^*$; orthogonality $\frac1{|G|}\sum_g\chi_i\chi_j^*=\delta_{ij}$ |
| 74 | case_1388 | Condensed Matter | BLOCKER | **Dimensionality branches inverted, ×$7.2\times10^5$.** Golden states "$\xi=l_e e^{\pi k_Fl_e/2}$ for $d>2$, while for $d\le2$ … $\xi=l_e$" and concludes $\xi=l_e=3.602\times10^{-8}$ m. The exponential expression **is** the 2D result (Abrahams et al. 1979; Lee–Ramakrishnan RMP 1985); in 3D there is a mobility edge and no such closed form. With $k_F=0.2384$ nm⁻¹: $\xi=2.598\times10^{-2}$ m. Corroborating signal: the case supplies $k_F$ to 4 s.f. in two competing calibrations and asks for 4 s.f., yet the golden declares $k_F$ irrelevant. | Replace the $d\le2$ branch with $\xi=l_e\exp(\pi k_Fl_e/2)$ and recompute to $2.598\times10^{-2}$ m; otherwise drop. | $\xi_{\rm 2D}=l_e\exp(\tfrac\pi2 k_Fl_e)$ |
| 75 | case_1297 | Astrophysics | MAJOR | **Gaussian→SI slip of $\sqrt{4\pi}$, ×3.545 (+254 %).** The Mouschovias–Spitzer $c_1=0.12$ is the **cgs** coefficient for $M_{\rm crit}=c_1\Phi/\sqrt G$; the golden writes $c_1\Phi/\sqrt{\mu_0G}$ with SI $\Phi$, dropping $\sqrt{4\pi}$. Energy balance gives the SI coefficient $\sqrt{4\pi}c_1=0.4253$. Golden $9.64483\times10^{32}$ kg vs correct $3.4190\times10^{33}$ kg — the latter also matches the standard rule of thumb $M_\Phi\sim10^3M_\odot(B/30\,\mu{\rm G})(R/2\,{\rm pc})^2$. **Same root cause as id 13.** | Recompute to $3.4190\times10^{33}$ kg, or pin $M_{\rm crit}=c_1\Phi/\sqrt{\mu_0G}$ verbatim and drop the Mouschovias–Spitzer attribution. | $\Phi=\pi R^2B$; $M_{\rm crit}=c_1\Phi/\sqrt G$ (cgs) $=\sqrt{4\pi}c_1\Phi/\sqrt{\mu_0G}$ (SI) |
| 83 | case_876 | High Energy & Particle | BLOCKER | **Factor-$10^3$ conversion error, ×44.6 (+4360 %).** Step 5 writes "$E_\gamma=114.0$ MeV $=1.826\times10^{-8}$ J"; correct is $1.8265\times10^{-11}$ J. This drives $u=E_\gamma/E_e=220.878$ instead of $0.22093$, and the golden then rationalises the impossible result with a false claim ("the given photon energy is larger than the electron kinetic energy") and evaluates the spectrum anyway. The inputs are perfectly consistent ($E_\gamma<E_e$). Correct: $3.5677\times10^{9}$ J⁻¹ m⁻¹. | Recompute `final_answer` to $3.5677\times10^{9}$ J⁻¹ m⁻¹ and delete the bogus "kinematically forbidden" step. | $u=E_\gamma/E_e$; $\frac{dN}{dE}=\frac{1}{X_0E_\gamma}(\tfrac43-\tfrac43u+u^2)$ |
| 86 | case_1360 | Fluid Dynamics | BLOCKER | **Graded answer is the wrong frame, ×4770 and opposite sign.** Prompt asks for the average velocity "**as measured by the moving observer** … with the sign indicating direction relative to the pressure gradient". The golden computes it in Step 14 ($v=-0.4999$ m/s, its "Answer 2"), but `final_answer` is the lab-frame "Answer 1". Secondary ambiguity: "parallel to the direction of the pressure gradient" is unpinned — the gradient points along $-x$ while flow is along $+x$, a ±1.0 m/s swing on a 0.5 m/s answer. | Recompute to $-0.4999$ m s⁻¹ and pin the observer's direction; or change the ask to the lab-frame value and delete the moving-observer sentence. | $\bar v=-\frac{h^2}{12\mu}\frac{dp}{dx}$; $v'=v-u$ |
| 94 | case_1477 | Cosmology | MAJOR | **Fitting-formula normalisation never stated, graded at 1 %.** Prompt gives only $m=18730$ eV; the golden silently adopts $\lambda_{\rm fs}=0.1\,{\rm Mpc}/m_{\rm keV}$ (coefficient *and* exponent unstated). Bode/Viel-type $0.11(m/{\rm keV})^{-1.11}$ gives −20.3 %; the $\sim0.2(\Omega h^2/0.15)^{1/3}({\rm keV}/m)^{4/3}$ form gives −25 %. Literature coefficients span 0.1–0.4 Mpc and exponents 1–4/3. | Pin "use $\lambda_{\rm fs}=(0.1\ {\rm Mpc})(m/{\rm keV})^{-1}$", keeping `final_answer`. If it cannot be pinned, drop. | $\lambda_{\rm fs}\approx0.1\,{\rm Mpc}\,(m/{\rm keV})^{-1}$ |
| 97 | case_721 | General Relativity | BLOCKER | **Graded GT is floating-point noise, off by $2.2\times10^{72}$.** The closed-form Kerr Kretschmann scalar gives $K=2.0480\times10^{-132}$ m⁻⁴ (the $a\ll r$ limit $48M_g^2/r^6$ agrees to 16 digits); the golden's "full finite-difference calculation" yields $4.510\times10^{-60}$. This is unavoidable: $g_{\theta\theta}=4.28\times10^{26}$, so double-precision round-off in the FD stencils swamps a $10^{-132}$ invariant by ~70 orders. The number is also irreproducible — the prompt never pins the stencils, step, or inversion route. | Drop (round-off-dominated GT). If retained, delete the finite-difference instruction, require the analytic Kerr invariant, and recompute to $2.048\times10^{-132}$ m⁻⁴. | $K=\frac{48M_g^2(r^2-a^2\cos^2\theta)[(r^2+a^2\cos^2\theta)^2-16r^2a^2\cos^2\theta]}{\Sigma^6}$ |
| 98 | case_1993 | Computational Physics | MAJOR | **Plaquette multiplicity dropped — exactly ×6.** Prompt asks for the Wilson action **per lattice site** on a **four-dimensional** hypercubic lattice; the golden writes $S_W/N_{\rm sites}=\beta(1-\langle P\rangle)=15.6497$, which is the action per *plaquette*. There are $\binom42=6$ orientations per site, so the correct value is $93.898$. | Pin the normalisation ("report the action per plaquette"), or keep the per-site ask and recompute to $93.90$. | $S_W=\beta\sum_{x,\mu<\nu}(1-\tfrac13{\rm ReTr}\,U_{\mu\nu})$; $S_W/N_{\rm sites}=6\beta(1-\langle P\rangle)$ |
| 102 | case_868 | High Energy & Particle | BLOCKER | **Wrong power of $\alpha$ plus an ad-hoc unstated expression, ×24.2.** Golden uses $\alpha_K=(Z/137)^3n^{-3}E_e^{-(L+2.5)}=4.5191\times10^{-5}$. The standard non-relativistic K-shell result is $\alpha_K(EL)=\frac{Z^3}{n^3}\frac{L}{L+1}\alpha^4(2m_ec^2/E_\gamma)^{L+5/2}=1.866\times10^{-6}$. The golden drops one power of $\alpha$, drops $L/(L+1)=\tfrac12$, and drops the factor 2 inside the bracket (worth $2^{3.5}=11.3$). The prompt says "the non-relativistic scaling expression" without writing it. | Drop, or replace with the standard relation, pin it verbatim, and recompute to $1.866\times10^{-6}$. | $\alpha_K(EL)=\frac{Z^3}{n^3}\frac{L}{L+1}\alpha^4\!\left(\frac{2m_ec^2}{E_\gamma}\right)^{L+5/2}$ |
| 105 | case_832 | Astrophysics | MAJOR | **Sky/dark normalisation unpinned; the prompt's own wording contradicts the golden, ×3.9.** The source rate is "65.06 e⁻/s **within the photometric aperture**" and the sky is given in exactly parallel language, "**within the same aperture**" — i.e. also an aperture total. The golden nevertheless multiplies it by $n_{\rm pix}=22$. Under the prompt's literal reading $t=18.50$ s; the golden gives 72.609 s. | Pin the units ("sky background 37.28 e⁻/s **per pixel**", "dark current 0.671 e⁻/s **per pixel**"), keeping `final_answer`; otherwise recompute to 18.50 s. | ${\rm SNR}=\frac{St}{\sqrt{St+n_{\rm pix}(Bt+Dt+R^2)}}$ |
| 111 | case_1734 | High Energy & Particle | BLOCKER | **Golden numeric result is wrong by 29.5 %.** LO non-singlet DGLAP evolution of the stated $F_2(x,Q_0^2)$ from $Q_0^2=4$ to $1328$ GeV² was computed by **two independent methods** — an $x$-space ODE on a grid (evolution is closed on $x\in[0.35,1]$; grid- and quadrature-converged) and exact Mellin-moment evolution with numerical inversion. Both give **0.0644175**; the graded value is **0.0454168**. Both reproduce the stated initial condition exactly, and both plus-prescription regularisations agree, so it is not a convention choice. Separately, the Step-15 integrand as written is logarithmically divergent at $z\to1$ (the subtraction must sit inside the numerator), so it cannot have produced 0.045417 either. | Recompute `final_answer` to **0.06442** and fix the Step-15 integrand to $[(1+z^2)F_2(x/z)/z-2F_2(x)]/(1-z)$ plus the $(3/2+2\ln(1-x))$ term; otherwise drop. | $dF_2/d\ln Q^2=\frac{\alpha_s}{2\pi}P_{qq}\otimes F_2$; $P_{qq}(z)=C_F[\frac{1+z^2}{(1-z)_+}+\frac32\delta(1-z)]$ |
| 114 | case_1171 | Basic Physics | BLOCKER | **Graded value is ODE-solver round-off dust.** With $\gamma=271.9$ s⁻¹ and $t=249.3$ s, $e^{-\gamma t}\approx10^{-29438}$, so the analytic displacement is exactly 0 to any representable precision and underflows to 0.0 in double precision. The golden admits this ("underflows to zero in double-precision arithmetic") yet the 1 % band is applied to the artefact $4.01132\times10^{-16}$ m — about $5\times10^{-17}$ of the 8.632 m initial amplitude. A different step size or method produces a different dust value. | Drop (same class as the eps-dust GT-integrity gate). If retained, move the evaluation to $t\lesssim0.05$ s where $x(t)$ is resolvable, recompute analytically, and pin the damping convention ($\gamma$ vs $2\gamma$). | $\ddot x+2\gamma\dot x+\omega_0^2x=0$; $x(t)=e^{-\gamma t}[x_0\cos\omega_dt+\frac{v_0+\gamma x_0}{\omega_d}\sin\omega_dt]$ |
| 116 | case_2181 | Fluid Dynamics | MAJOR | **$2\pi$ dropped converting rev/day, ×$\sqrt{2\pi}=2.507$ (+150.7 %).** Step 3 writes $f=7.67232$ rev day⁻¹ $=7.67232/86400=8.88\times10^{-5}$ s⁻¹, silently setting 1 rev $=1$. But $f$ is an *angular* frequency in $\delta=\sqrt{2\nu/f}$, so $f=7.67232\times2\pi/86400=5.57947\times10^{-4}$ s⁻¹ and $\delta=0.0671253$ m, not the graded 0.168258 m. The round trip is transparent: $8.88\times10^{-5}\times86400=7.672$, so the fabricator produced the rev/day label by multiplying an SI value by 86400 without the radian factor. | State $f$ in SI in `prompt_md` ($8.88\times10^{-5}$ s⁻¹, keeping 0.168258 m), or keep rev/day and recompute to **0.06713 m**. | $\delta_E=\sqrt{2\nu/f}$; $f[{\rm s^{-1}}]=f[{\rm rev\,day^{-1}}]\times2\pi/86400$ |
| 125 | case_2779 | Other Physics | BLOCKER | **Graded answer is the wrong frame, 68× and opposite sign.** Question asks the front speed "as measured in the rest frame of the chase plane"; the golden's own Steps 16/19 give $c'=c_{\rm lab}-u=-1.1827$ m s⁻¹, but `final_answer` is the lab-frame $0.0173008$. Any solver performing the requested boost is graded wrong. | Recompute to $-1.18270$ m s⁻¹, or delete the chase-plane sentence and ask for the lab-frame speed. | $c_{\min}=2\sqrt{Dr}$ (KPP front); $c'=c_{\rm lab}-u$ |
| 127 | case_1201 | Cosmology | MAJOR *(number sound)* | **Golden states the sound horizon with the wrong integration limits.** Step 9 writes $r_s=\int_0^{z_\star}c_s/H\,dz$; evaluating the *stated* integral gives $\ell_1=23.55$, **8.3× off** its own quoted value. The quoted $r_s=4.88531\times10^{24}$ m is in fact the correct $\int_{z_\star}^{\infty}$ (independent recomputation: $\ell_1=194.97$, 0.17 % from graded). So `final_answer` is sound and **the stump is REAL** — but the reference solution is unusable as an ideal response for training. | Edit Step 9 limits to $r_s=\int_{z_\star}^{\infty}c_s\,dz/H(z)$. All other steps and `final_answer` unchanged. | $r_s=\int_{z_\star}^\infty\frac{c\,dz}{\sqrt{3(1+R)}H}$; $\ell_A=\pi D_M/r_s$; $\ell_1=\ell_A(1-\delta)$ |
| 129 | case_1565 | Astrophysics | BLOCKER | **Factor-2 error in the photopion threshold — exactly ×2 (−50 %).** Golden writes $E_p^{\rm th}=\frac{(m_n+m_\pi)^2-m_n^2}{4E_\gamma(1-\cos\theta)}$ and sets $1-\cos\theta=2$, giving a denominator $8E_\gamma$. Correct kinematics: $s=m_p^2+2E_pE_\gamma(1-\cos\theta)$, so $E_p^{\rm th}=\Delta/(4E_\gamma)$ head-on. An exact numerical root-solve of $s=(m_n+m_\pi)^2$ with the question's own $E_\gamma$ gives $22.7950$ J; golden gives $11.3975$ J. | Change the denominator to $2E_\gamma(1-\cos\theta)$ and recompute `final_answer` to $22.79$ J ($1.4228\times10^{20}$ eV). | $s=m_p^2+2E_pE_\gamma(1-\cos\theta)$; threshold $s=(m_n+m_\pi)^2$ |
| 135 | case_2799 | Photonics & Laser Physics | BLOCKER | **Graded answer is the wrong frame, ×3.284 (+228 %).** The ask is explicit: "determine the group velocity *as measured in frame $S'$*". The golden computes both — Step 3 gives $v_g^{(S')}=6.5654\times10^4$ m/s and Step 4 lists it as item 2 — but Step 5 and `final_answer` report the **laboratory** value $2.15654\times10^5$ m/s. Any model performing the Galilean subtraction, the entire point of the case, is marked wrong. | Recompute `final_answer` to $6.56536\times10^4$ m/s (matches the ask and the golden's own Step 3), or change the ask to the lab frame and delete the $S'$ boost. | $v_g=c/n_g$; $v'=v-u$ |
| 143 | case_2668 | Condensed Matter | MAJOR | **Golden contradicts the prompt's own labelling of $\omega$, factor $(2\pi)^2=39.478$.** The prompt states "Phonon **angular** frequency: $\omega=0.15524$ THz (ordinary frequency $f=\omega/2\pi$)", pinning $\omega=1.5524\times10^{11}$ rad s⁻¹. The golden writes "$\omega=9.754\times10^{11}$ rad s⁻¹ (from 0.15524 THz **ordinary** frequency)", silently reinterpreting the number. Since $\Gamma\propto\omega^2$ this propagates as $1/\kappa$: golden 6811.1 vs prompt-literal $2.68892\times10^5$ W m⁻¹ K⁻¹. | Edit `prompt_md` to match the golden ("ordinary frequency $f=0.15524$ THz, $\omega=2\pi f$"), or recompute `final_answer` to $2.68892\times10^5$. | $\Gamma=\hbar\gamma^2\omega^2T/(Mv_s^2\Theta_D)$; $\kappa=\tfrac13C_Vv_{\rm cond}\ell$ |
| 147 | case_1883 | Statistical Mechanics | MAJOR | **Degenerate, non-discriminating GT plus a name clash.** The algebra is right ($B=1-n\lambda_{\rm th}^3/4\sqrt2=0.9999999998845$), but the graded value is `1` and the entire physics content — mass, $T$, $n$, boson sign — moves the answer only at the $1.15\times10^{-10}$ level, **8 orders below the 1 % band**. Every input can be replaced (even flipping to the fermion sign) and the graded answer is unchanged, so the item verifies nothing. Compounding this, the prompt calls the quantity "the second virial coefficient $B$" while defining it as the whole bracket; the universally used $B_2=-\lambda_{\rm th}^3/4\sqrt2=-2.808\times10^{-27}$ m³, so a model reporting the only informative answer is graded wrong. | Re-target to something resolvable: $B_2$ (GT $-2.80761\times10^{-27}$ m³), the correction $n\lambda^3/4\sqrt2$ (GT $1.15477\times10^{-10}$), or $\lambda_{\rm th}$ (GT $2.51365\times10^{-9}$ m); or raise $n$ / lower $T$ until $n\lambda^3\gtrsim10^{-2}$. As written, drop. | $\lambda_{\rm th}=h/\sqrt{2\pi mk_BT}$; $p=nk_BT[1-\frac{n\lambda^3}{4\sqrt2}]$; $B_2=-\lambda_{\rm th}^3/2^{5/2}$ |
| 148 | case_2374 | High Energy & Particle | MAJOR | **Convention-dependent GT, and the golden's convention is not the $\overline{\rm MS}$ one the prompt names; +16.4 %.** Golden defines $\Lambda$ as the Landau pole of the *exact* two-loop RGE → 6.85998 GeV. The standard $\overline{\rm MS}$ two-loop convention gives **5.89505 GeV**; the asymptotic inversion gives 5.66885 GeV. Cross-check: fed the real world ($\alpha_s(M_Z)=0.1181$, $n_f=5$) the golden's recipe returns $\Lambda^{(5)}=0.2445$ GeV where the standard convention returns 0.2099 GeV — and the literature value is $\approx0.21$ GeV. | Recompute to $5.89505$ GeV using $\ln\frac{\mu^2}{\Lambda^2}=\frac1{b_0\alpha_s}+\frac{b_1}{b_0^2}\ln(b_0\alpha_s)$; or pin the golden's pole convention verbatim and drop the "$\overline{\rm MS}$" label. | $\frac{d\alpha_s}{d\ln\mu^2}=-b_0\alpha_s^2-b_1\alpha_s^3$; $\ln\frac{\mu^2}{\Lambda^2}=\frac1{b_0\alpha_s}+\frac{b_1}{b_0^2}\ln(b_0\alpha_s)$ |

---

## 4. Summary table — problems by root cause

| # | Root cause | What goes wrong | ids | Count | Share of defects |
| --- | --- | --- | --- | --- | --- |
| **R1** | **Frame / sub-question mismatch** — `final_answer` is not the quantity the terminal question asks | The golden computes *both* the lab-frame and boosted value (or part 1 and part 2) and ships the wrong one as GT. Every model that performs the requested transform — the entire skill under test — is failed. | 33, 39, 86, 125, 135 | **5** | 10.6 % |
| **R2** | **Unpinned convention / normalisation** — GT unreachable without guessing | The prompt names a relation vaguely ("a well-known power-law", "the non-relativistic scaling expression") or not at all, and rival standard forms differ by 8 %–2400 %. | 18, 22, 25, 31, 32, 45, 49, 57, 62, 94, 102, 105, 148 | **13** | 27.7 % |
| **R3** | **Definite physics error in the golden** | A checkable mistake: wrong branch, wrong sign, dropped factor, dropped multiplicity, wrong power. | 1, 13, 16, 17, 34, 35, 50, 64, 74, 75, 98, 111, 129 | **13** | 27.7 % |
| **R4** | **Arithmetic / unit-prefix slip** | Clean powers of 10 or $2\pi$ lost in a conversion the golden performs explicitly. | 7, 59, 83, 116 | **4** | 8.5 % |
| **R5** | **Asked-quantity / unit mismatch** | Question names quantity X or unit U; golden delivers Y or unit V. | 29, 30, 56, 143 | **4** | 8.5 % |
| **R6** | **Degenerate / round-off / leaked GT** | The graded number carries no information: it is floating-point noise, a value handed to the model in the prompt, or insensitive to every input. | 3, 47, 48, 97, 114, 147 | **6** | 12.8 % |
| **R7** | **Undefined quantity** | The graded symbol is never defined anywhere in the prompt. | 71 | **1** | 2.1 % |
| **R8** | **Golden prose wrong, number sound** | The stump is REAL but the reference solution states a relation inconsistent with its own result — unusable as a training target. | 127 | **1** | 2.1 % |
| | | | **Total** | **47** | 100 % |

### Sub-pattern: repeated root causes across cases

| Pattern | ids | Note |
| --- | --- | --- |
| cgs↔SI $\sqrt{4\pi}$ on the magnetic critical mass | 13, 75 | Same equation, same coefficient, same slip — found independently in two different chunks. Fix once at the fabricator level. |
| GR curvature invariant evaluated by finite differences → round-off dust | 47, 97 | Both are exactly-zero-or-$10^{-132}$ invariants swamped by double-precision cancellation. |
| Frame boost computed, then discarded in favour of the lab value | 33, 86, 125, 135 | Four cases; in all four the golden's own text contains the correct answer. |
| Missing factor of exactly 2 | 22, 35, 129 | Magnetic-pressure convention, Saha spin degeneracy, photopion threshold. |
| $2\pi$ / $\omega$-vs-$f$ confusion | 116, 143 | One in the fabricator (rev/day), one in the golden (THz label). |

---

## 5. Summary table — severity and disposition

| Disposition | ids | Count |
| --- | --- | --- |
| **DROP** — GT is noise, leaked, degenerate, or the quantity is undefined | 3, 47, 71, 97, 114, 147 | 6 |
| **RECOMPUTE `final_answer`** — golden's method or arithmetic is wrong; the correct value is known and stated above | 1, 7, 13, 16, 17, 30, 33, 34, 35, 48, 50, 56, 59, 64, 74, 75, 83, 86, 98, 102, 111, 116, 125, 129, 135 | 25 |
| **PIN A CONVENTION in `prompt_md`** — golden is defensible, but the model cannot reach it without the missing statement | 18, 22, 25, 31, 32, 45, 49, 57, 62, 94, 105, 143, 148 | 13 |
| **RENAME / RE-SCOPE THE ASK** — question names the wrong quantity or the wrong sub-question | 29, 39 | 2 |
| **EDIT THE GOLDEN'S PROSE ONLY** — graded number stands, stump is REAL | 127 | 1 |

---

## 6. Summary table — defects by subdomain

| Subdomain | Audited | Defective | Rate |
| --- | --- | --- | --- |
| Medical Physics | 8 | 4 (18, 29, 31, 45) | 50 % |
| High Energy & Particle Physics | 15 | 5 (50, 83, 102, 111, 148) | 33 % |
| Astrophysics | 17 | 8 (13, 22, 25, 30, 59, 75, 105, 129) | 47 % |
| Cosmology | 11 | 5 (3, 32, 49, 94, 127) | 45 % |
| General Relativity | 10 | 3 (16, 47, 97) | 30 % |
| Condensed Matter Physics | 8 | 3 (56, 74, 143) | 38 % |
| Fluid Dynamics | 12 | 3 (33, 86, 116) | 25 % |
| Magnetohydrodynamics | 10 | 2 (62, 64) | 20 % |
| Photonics & Laser Physics | 9 | 3 (48, 57, 135) | 33 % |
| Quantum Physics | 3 | 3 (1, 35, 39) | 100 % |
| Computational Physics | 5 | 2 (17, 98) | 40 % |
| Other Physics | 6 | 2 (71, 125) | 33 % |
| Applied Physics | 9 | 1 (34) | 11 % |
| Statistical Mechanics | 3 | 1 (147) | 33 % |
| Basic Physics | 8 | 1 (114) | 13 % |
| Soft Matter Physics | 16 | 1 (7) | 6 % |
| Condensed Matter, Topological Matter | 1 | 0 | 0 % |

The two lowest-defect subdomains, Soft Matter (6 %) and Applied Physics (11 %), are the ones whose cases are dominated by single-relation plug-ins with SI inputs. The highest-defect areas are those requiring either a **convention choice** (Medical Physics dosimetry, Cosmology fitting formulas) or a **frame/unit transformation** (Quantum Physics, Fluid Dynamics, Photonics).

---

## 7. Systemic recommendations

1. **Add a terminal-ask ↔ graded-sink assertion to the generator.** Five BLOCKERs (R1) and one MAJOR (39) exist purely because the golden computed a two-part answer and shipped part 1. A deterministic check — "does the last sub-question's computed value equal `final_answer`?" — catches all six. This is the highest-yield single fix in the corpus.
2. **Extend the GT-integrity gate to relativistic-invariant and exponential-underflow cases.** Ids 47, 97 (curvature invariants of vacuum/near-vacuum metrics evaluated numerically) and 114 ($e^{-\gamma t}$ with $\gamma t\sim7\times10^4$) all produce round-off dust. The existing catastrophic-cancellation detector should also flag: (a) any GT whose analytic value is identically zero by symmetry, (b) any GT whose magnitude is below $\varepsilon_{\rm mach}$ times the largest intermediate, (c) any exponential whose argument exceeds ~700 in magnitude.
3. **Add a "GT insensitivity" probe.** For each case, perturb each input by ±5 % and recompute. If `final_answer` moves by less than the grading band (ids 3, 87-class, 112, 147), the item verifies nothing and should be re-targeted or dropped. This also catches answer leaks: if the GT equals an input verbatim, reject (the existing C25 numeric-inputs rule should be extended from "value-is-answer" in the prompt to "value-is-answer" in the GT).
4. **Require the governing relation in `prompt_md` whenever the quantity is convention-dependent.** Thirteen MAJORs (R2) share one shape: the prompt names a physical quantity whose standard definitions differ by more than 1 %. A pre-flight check should flag any case whose asked quantity is on a known convention-sensitive list — FWHM/HWHM, $\Lambda_{\overline{\rm MS}}$, greenhouse/grey-slab temperature, Lyth bound, free-streaming length, per-site vs per-plaquette, inverse-square direction, internal-conversion coefficient, transform limit, MRE bootstrap form — and require the relation verbatim.
5. **Fix the cgs↔SI coefficient handling at the fabricator level.** Ids 13 and 75 are the same equation with the same $\sqrt{4\pi}$ slip. Any tabulated coefficient carrying a literature attribution (Mouschovias–Spitzer, Weisskopf, Echeverria) must carry its unit system as metadata, and the generator must refuse to substitute SI inputs into a cgs-normalised coefficient.
6. **Enforce the answer unit against the prompt's stated unit.** Id 56 asks for meV and grades joules; id 143's prompt and golden disagree on whether a number is $\omega$ or $f$. A string-level check that the unit requested in `prompt_md` matches `answer_unit` would catch both.
7. **Reject integer-flooring under a significant-figure instruction.** Id 48 asks for four significant figures and grades an integer floor, landing 1.27 % from the physics — just outside the band. Flooring, ceiling, and "take the integer part" should be disallowed whenever the prompt requests s.f. precision.

---

## 8. Coverage

All 151 records were audited; each was recomputed numerically from the prompt's own inputs rather than checked against the golden's arithmetic. Per-chunk rosters (CLEAN/DEFECT for every id) and the full stressor inventory for all 151 cases are preserved in `audit_chunks/findings_01.md` … `findings_13.md`.

| Chunk | ids | Defective ids | n |
| --- | --- | --- | --- |
| 01 | 1–12 | 1, 7 *(+3, added on independent review)* | 2 (+1) |
| 02 | 13–24 | 13, 16, 17, 18, 22 | 5 |
| 03 | 25–36 | 25, 29, 30, 31, 32, 33, 34, 35 | 8 |
| 04 | 37–48 | 39, 45, 47, 48 | 4 |
| 05 | 49–60 | 49, 50, 56, 57, 59 | 5 |
| 06 | 61–72 | 62, 64, 71 | 3 |
| 07 | 73–84 | 74, 75, 83 | 3 |
| 08 | 85–96 | 86, 94 | 2 |
| 09 | 97–108 | 97, 98, 102, 105 | 4 |
| 10 | 109–120 | 111, 114, 116 | 3 |
| 11 | 121–132 | 125, 127, 129 | 3 |
| 12 | 133–144 | 135, 143 | 2 |
| 13 | 145–151 | 147, 148 | 2 |
| | **151** | | **47** |

**Note on id 3.** The chunk-01 auditor passed id 3 as CLEAN on the ground that "spectral distortion amplitude $=y$" is standard usage in the $\mu/y$-distortion literature. That reading is defensible, but the case still fails on two independent counts verified directly: the graded value is handed to the model verbatim in the prompt, and the golden's derivation is the identity $y_{\rm distortion}=y_{\rm Compton}$. It is recorded as a BLOCKER here.

### The 104 clean cases

The clean cases are genuinely hard and the stumps on them are real. They include several where the golden correctly declined a well-laid trap — id 27 (rejected a planted false textbook claim $S_p=\beta\langle P\rangle$), id 57 (refuted a colleague's wrong Keldysh classification), id 65 (correctly took the real part across a branch cut), id 112 (rejected the false claim that the Chern number is $-1$ for any negative mass term, verified three independent ways), id 115 (a self-refuting Cu K-α hook that would require $\sin\theta=2.001$), id 118 (rejected planted advice to neglect the Fermi age), id 145 (a planted volume/radius inconsistency the golden did not consume). Several clean cases also survive scrutiny only because the wrong branch of a planted pair happens to land inside the 1 % band (ids 66, 68, 101, 132, 139) — these are working stressors, not defects, but they are weak discriminators.

---
---

# Part II — Origin of each mistake: physics function file vs. instruction file

**Question addressed:** for each of the 47 defects, did it come from the **equation or docstring** in `data/File/physics_functions_01-06-2026.py`, or from the **case-generation instructions** in `config/rcgs_v2_system_prompt_physics.md`?

**Method.** Cases link to their backing function through `knowledge_points[0]` (the humanised function name). All 47 functions were extracted from the 25 MB library and each defect was re-examined against four artefacts side by side: the function **body**, its **docstring** (`function:` narrative, `:param`, `:return`, `input_domain`, `@enforce_units`), the **prompt** shown to the model, and the **golden**. A separate pass indexed the instruction file's own audit gate (C1–C38) to establish, for each failure, whether a governing rule already exists.

## 9. Headline attribution

| Origin | Meaning | Count | Share |
| --- | --- | --- | --- |
| **F-CODE** | The function's returned expression is physically wrong — the GT engine computes the wrong number | **7** | 14.9 % |
| **F-DOC** | Code correct, but the docstring is wrong, self-contradictory, or silent on the convention | **4** | 8.5 % |
| **F-MISSING** | No backing function exists; the case was authored free-hand with no executable GT | **3** | 6.4 % |
| **P-PROMPT** | Function *and* docstring correct and sufficient; prompt generation lost or contradicted the definition | **24** | 51.1 % |
| **P-GOLDEN** | Everything upstream fine; the golden worked solution introduced the error | **3** | 6.4 % |
| **P-PIPELINE** | Value fabricator / regime gate sampled into a degenerate, out-of-domain, or unresolvable state | **6** | 12.8 % |

**Rolled up:**

| Source | Cases | Share |
| --- | --- | --- |
| `physics_functions_01-06-2026.py` (equation, docstring, or missing function) | **14** | **29.8 %** |
| `rcgs_v2_system_prompt_physics.md` + the generation/fabrication pipeline it governs | **33** | **70.2 %** |

**The single dominant finding: the docstrings are mostly right, and prompt generation throws the information away.** In **15 of the 24 P-PROMPT cases** the docstring explicitly pins — often two or three times over — exactly the convention the prompt omitted or contradicted. This is not a knowledge gap in the physics library. It is a transcription loss between the library and `prompt_md`.

Case 1 is the archetype. The docstring states the convention three times:

```
function:         "...half-width-at-half-maximum equal to Gamma_res
                   (T = 1/2 when |E - E_res| = Gamma_res, FWHM = 2*Gamma_res)"
:param Gamma_res: "...equal to the half-width-at-half-maximum (HWHM) of the
                   transmission peak (full width FWHM = 2*Gamma_res)"
input_domain:     'note': 'resonance HWHM of ueV to meV'
```

and the prompt says: *"whose intrinsic energy width (**full width at half maximum** of the resonance) is Γ_res = 7.013e-22 J"*. The equation is correct. The prompt inverted the one word that matters.

## 10. Per-case attribution

| id | function | Origin | What actually went wrong |
| --- | --- | --- | --- |
| 1 | `resonant_tunneling_double_barrier` | P-PROMPT | Docstring pins HWHM in three places; prompt says FWHM. |
| 3 | `kompaneets_y_distortion` | P-PIPELINE | Backing function is a pure pass-through (`return y_compton`). An identity equation should never have entered the case pool; the GT is therefore an input. |
| 7 | `rouse_time_fn` | P-PROMPT | GT input was ζ = 1.297e-12 kg/s; prompt printed it as "1.297 pg s⁻¹" (= 1.297e-15 kg/s). The printed value sits 1000× **below** the function's own declared `input_domain` floor — proof the prompt label, not the golden, is wrong. |
| 13 | `magnetic_critical_mass_mouschovias` | **F-CODE** | `return 0.12*Phi/(2*np.pi*np.sqrt(mu_0*G))` — a spurious 2π that appears nowhere in its own docstring, plus the missing cgs→SI √(4π). Combined 22.27×. |
| 16 | `hawking_radiation_power` | P-PROMPT | `input_domain` declares exactly one parameter (M) and the docstring says the prefactor is for "a **single** massless bosonic degree of freedom". The prompt injects `n = 4.0`, a quantity the GT has no slot for. |
| 17 | `fe_mass_matrix_1d` | P-PROMPT | `:return:` says plainly "the diagonal entry ρAL/3 … distinguishes this CONSISTENT mass matrix from the LUMPED (row-sum/HRZ) mass matrix ρAL/2". The prompt asks for the lumped nodal mass — the other quantity. |
| 18 | `wedge_angle_from_profile` | P-PIPELINE | `input_domain` gives `profile` only a scalar band, no shape precondition, so the fabricator drew four unordered values forming a V-shaped profile. The golden's own stated assumption ("lateral gradient approximately linear") is violated by its own data. |
| 22 | `ambipolar_diffusion_timescale` | **F-DOC** | Docstring is self-contradictory by exactly the audited factor 2: it gives τ ~ γρ_iρ_nL²/u_B *and* "equivalently" D_AD = v_A²/(γρ_i), which differ by 2. Every formula is prefixed "~", so nothing is pinned. |
| 25 | `greenhouse_effect_simple` | P-PROMPT | Docstring pins "τ_IR = 1 (one optically thick slab) gives 2^(1/4) warming". The prompt describes an **opaque** single slab (τ = ∞) while handing over τ = 4.117. |
| 29 | `dose_buildup_factor` | P-PROMPT | `:return:` says "total transmission factor **including** buildup, B·exp(−μx)". The prompt templated its question off the misleading *function name* and asked for the buildup factor — which it had already supplied as an input. |
| 30 | `sz_thermal_decrement` | P-PROMPT | `:return:` pins "fractional CMB **temperature** change ΔT/T". Prompt asks ΔI/I. |
| 31 | `inverse_square_correction` | P-PROMPT | `:return:` pins the ratio direction explicitly ("new to reference"). Prompt asks only for "the inverse square correction factor", whose clinical convention is the reciprocal. |
| 32 | `scalar_induced_gw_spectrum` | **F-MISSING** | No such function anywhere in 3102 defs. The golden invented the closure Ω_GW = Ω_r,0h²A_ζ². |
| 33 | `torricelli` | P-PROMPT | Signature has no frame parameter. The prompt bolts on a moving observer the GT cannot express. |
| 34 | `hall_sensor_voltage` | **F-DOC** | Docstring promises a sign-bearing law ("R_H … whose SIGN reveals the carrier type") but the code hard-codes positive R_H, and `:param n_carrier:` then retracts it ("carrier sign carried by physics not this magnitude"). `:return:` never defines which contact is +. |
| 35 | `saha_ionization_equation` | P-PROMPT | Docstring pins the convention three times — "with the electron-spin factor of 2 **absorbed into g_ion**". The prompt states a bare "ion statistical weight = 2.0", stripping it. |
| 39 | `klein_gordon_dispersion` | P-PROMPT | No boost parameter exists in the signature. The prompt makes the *terminal* ask a boosted ω′ the GT never computes. |
| 45 | `photoelectric_cross_section_z_dependence` | P-PROMPT | Docstring pins Z^4.5/E_keV³ twice. Prompt says only "a well-known power-law approximation" and states E in eV. |
| 47 | `ricci_scalar_schwarzschild` | P-PIPELINE | Docstring *warns* the output is "~0 … to floating-point roundoff … a self-consistency check". Selected anyway as a 4-s.f. numeric case. Also M = 2.73e-10 kg against a declared floor of 1e30 kg. |
| 48 | `fiber_v_number` | **P-GOLDEN** | Function, docstring and prompt all agree (N ≈ V²/2, "round to four significant figures"). The golden computed 33.42 correctly and then invented an uninstructed Step 23, "taking the integer part". |
| 49 | `lyth_bound` | **F-CODE** | The docstring derives dφ/dN = M_pl√(r/8) (linear in N); the code returns `sqrt(r/0.01)*sqrt(N/60)` (a √N normalisation). Docstring and body disagree; the body is wrong. |
| 50 | `mirror_nuclei_mass_difference` | **F-CODE** | `return coulomb_diff + mass_diff`; the proton-rich member has one *fewer* neutron, so it must subtract. The docstring repeats the same error ("**plus** the neutron-proton difference"), so it corroborates rather than catches it. |
| 56 | `heisenberg_exchange_energy` | P-PROMPT | `@enforce_units(_return='J')`, `return_unit: 'J'`, `:return:` "in joules" — all consistent. The prompt demands "Give your answer in meV". |
| 57 | `attosecond_pulse_duration_limit` | P-PROMPT | `:return:` pins τ = ħ/E_bandwidth and even names the competing choice ("1.83 ħ for a Gaussian"). Prompt states none of it. |
| 59 | `kramers_opacity` | P-PROMPT | The prompt reprints the function's **internal calibration state** with two false labels — ρ_ref = 1 kg m⁻³ mislabelled as 1 g cm⁻³, and a Z_ref = 0.02 the code never uses. The golden's two "errors" are forced compensations that cancel exactly; its number equals the executable GT. |
| 62 | `neoclassical_tearing_mode_width` | P-PROMPT | Docstring pins the full MRE and "the largest positive root". Prompt lists nine numbers and asks for "the saturated island half-width". Aggravating: six inputs sit outside their declared bands and Δ′ > 0 puts the case in the branch where "saturated" is not what the root means. |
| 64 | `dynamo_wave_frequency` | P-PROMPT | Docstring explicitly flags its own non-canonical normalisation: "the rigorous Parker result carries an extra factor 1/2 inside the root … here absorbed into the approximation". Prompt never says which form to use. |
| 71 | `character_orthogonality` | **F-MISSING** | No such function. Free-hand authoring shows: S is never defined, and χ = 4.308 is impossible for a group of prime order 7 (cyclic ⇒ all abs(χ) = 1). |
| 74 | `anderson_localization_length` | **F-CODE** | The `function:` narrative states the correct physics (the exponential form is the 2D case); the body assigns it to d > 2 and returns the bare mean free path for d ≤ 2. The `:param`/`:return` were then written to match the *wrong* body. |
| 75 | `magnetic_critical_mass` | **F-CODE** | `return 0.12*Phi/np.sqrt(mu_0*G)`; the docstring asserts "the extra sqrt(mu0) restor[es] dimensional consistency" — true dimensionally, false numerically, since c_Φ = 0.12 is the Gaussian coefficient. Missing √(4π) = 3.545×. |
| 83 | `bremsstrahlung_spectrum_endpoint` | **P-GOLDEN** | Function, docstring, prompt all consistent. The golden wrote "114.0 MeV = 1.826e-8 J" (correct: 1.8265e-11), derived u = 220.878, declared it "kinematically forbidden", and evaluated anyway. |
| 86 | `hele_shaw` | P-PROMPT | Signature `hele_shaw(h_hs, dp_hs, mu_hs)` admits no observer. Prompt adds one and grades the un-boosted value. |
| 94 | `free_streaming_length` | P-PROMPT | `:return:` pins "computed as 0.1 / (m_dm in keV)". Neither coefficient nor exponent appears in the prompt. |
| 97 | `kerr_kretschmann_numeric` | P-PIPELINE | `input_domain` M ∈ [1e30, 2e40] kg; the prompt uses 2.46 kg — 30 orders below the floor. The metric then departs from Minkowski by ~1e-40, so the finite differences are pure round-off. |
| 98 | `wilson_gauge_action` | P-PROMPT | `:return:` says "per plaquette … summed over all **6·V** plaquettes gives the total". The prompt asks per site and never carries the 6. |
| 102 | `internal_conversion_coefficient` | **F-CODE** | Returns α³ (not α⁴), omits L/(L+1), and uses (m_ec²/E) instead of (2m_ec²/E) — while its own docstring names the correct Hager-Seltzer form. 24.2×. |
| 105 | `exposure_time_photometry` | P-PROMPT | `:param m_sky:` and `input_domain` both say "**per pixel**". The prompt says "within the same aperture". |
| 111 | `structure_function_f2` | **F-MISSING** | No such function. The golden narrates "we evolve numerically using an ODE solver" and asserts a number with no executable trace; two independent recomputations put it 29.5 % off. |
| 114 | `damped_oscillator_amplitude` | P-PIPELINE | γ and t are each individually inside their declared ranges, but jointly γt = 6.8e4, so e^(−γt) ≈ 1e−29450 underflows. Only a **joint** gate can catch this. |
| 116 | `ekman_layer_thickness` | **F-DOC** | `@enforce_units(f_coriolis='Hz')` and `input_domain` unit `'Hz'` contradict the prose `:param` ("rotation period 2π/f" ⇒ rad/s) and the code, which needs rad/s. The `'Hz'` declaration is what licensed the prompt to render an angular rate as "rev day⁻¹". |
| 125 | `fisher_kpp_wave_speed` | P-PROMPT | `:return:` defines one medium-frame speed. Prompt adds a chase plane. Also reuses the symbol `u` for both the field u(x,t) and the plane speed. |
| 127 | `cmb_first_peak` | **P-GOLDEN** | Docstring and code both integrate from z\* to ∞. The golden's Step 39 writes the integral from 0 to z\* while quoting the correct number. Prose broken, number sound. |
| 129 | `gzk_cutoff_energy` | **F-CODE** | Denominator is `4.0*E_gamma*one_minus_cos` where the Mandelstam threshold gives `2.0*E_gamma*(1−cosθ)`. The docstring states the correct kinematics one sentence earlier and then the wrong coefficient — self-inconsistent, and the code follows the wrong branch. |
| 135 | `slow_light_group_index` | P-PROMPT | `return c/n_g`, one frame-free quantity. Prompt asks for frame S′. |
| 143 | `thermal_conductivity_kinetic` | P-PROMPT | The prompt line is self-contradictory: "Phonon **angular** frequency: ω = 0.15524 THz (ordinary frequency f = ω/2π)". The GT consumed it as ordinary f. (2π)² = 39.5×. |
| 147 | `ideal_quantum_gas_virial_expansion` | P-PIPELINE | Code and docstring both correct. The fabricator sampled nλ³ ≈ 6.5e-10, so the answer is 1.000 regardless of every input. Both `input_domain` ranges are respected — the fault is the absence of a *sensitivity* requirement. |
| 148 | `lambda_qcd_from_rg_ode` | **F-DOC** | The code correctly implements the exact Landau pole; the docstring sells it as "the **MS-bar scheme**" and claims it "yields the standard nf=5 value Λ ~ 0.21-0.24 GeV". The prompt merely echoed that claim. |

## 11. What the instruction file already requires — and where it failed

The instruction file is **not** mostly missing rules. It declares an audit gate of **C1–C38** (C1–C30, C34, C36–C38 defined; C31/C32 tag-only; C33/C35 undefined). Of twelve probes, nine came back YES:

| Probe | Rule exists? | Governing rule | Cases that slipped through |
| --- | --- | --- | --- |
| Prompt must reuse the `:param` definition | **YES** | C37 + §5c/C23 | 1, 25, 29, 30, 31, 35, 45, 57, 59, 62, 64, 94, 98, 105, 143 (**15**) |
| Graded value must answer the terminal ask | **YES** | C36 (+C19/§3b, C13) | 33, 39, 86, 125, 135 |
| Requested unit must match graded unit | **YES**, but broken | R13/§6 — tagged **C9b, and no C9b bullet exists** | 56 |
| Convention must be pinned when ambiguous | **YES** | §5b + §5d/C24 (+C26, §5g) | 45, 57, 62, 64, 94, 148 |
| No round-off / cancellation GT | **YES** | C28 | 47, 97 |
| …no underflow GT | **NO** | — | 114 |
| No input-insensitive (degenerate) GT | **NO** | — | 3, 147 |
| No answer leakage into the prompt | **YES** | R2/C1 | 3 |
| Golden's formula must reproduce its own number | **YES** | C30 + C17/§7.3 | 48, 83, 127 |
| Frame asked must be the frame computed | **YES** (no dedicated parity check) | §6b `require_frame_change` + C14(a) + C20 | 33, 86, 125, 135 |
| Rounding precision honoured | **YES** | C22/§4 | — |
| …no integer floor under an s.f. instruction | **NO** | — | 48 |
| Every case backed by an executable function | **YES** | R1 + §1/§1b + §7.3/C30 | 32, 71, 111 |
| Governing relation stated when not recoverable | **YES** | C34 exception + §5g | 32, 45, 49, 57, 62, 64, 94, 102 |

**So the instruction file's problem is enforcement, not specification.** Only three genuine gaps exist — underflow, degenerate GT, integer flooring — plus one outright bug: **R13/§6 is tagged C9b and no C9b bullet is ever defined**, so the prompt-unit ↔ answer-unit check is declared but never runs. That dangling reference is exactly what let id 56 ship asking for meV and grading joules.

A second, cheaper systemic finding: **`input_domain` is declared but not enforced at fabrication.** Ids 47 (M 40 orders below floor), 97 (30 orders below floor), 62 (six parameters out of band plus a violated regime note), 50 (Z = 46, A = 95 against caps Z ≤ 30, A ≤ 60 and the coupling A = 2Z−1), and 7 (printed value 1000× below the declared minimum) are all catchable by a single assert before GT freeze. That one gate fixes five defects.

## 12. Ranked fix list

| # | Fix | Where | Defects closed |
| --- | --- | --- | --- |
| 1 | **Make prompt generation copy `:param` / `:return:` text verbatim** for every stated input and for the asked quantity — including absorbed factors, intensive/extensive qualifiers, ratio direction, and normalisation. C37/C23 already require this; enforce it mechanically rather than by instruction. A `:param` containing "absorbed into", "includes", "already", "rather than", "per pixel", "per plaquette" should be a hard flag. | instructions | **15** |
| 2 | **Enforce `input_domain` min/max and declared couplings at fabrication**, before GT freeze. | pipeline | 5 (7, 47, 50, 62, 97) |
| 3 | **Forbid un-executed frame transforms.** A prompt may name a boosted frame only if a frame-transform node exists in the executed GT chain; assert `final_answer` answers the terminal sentence. C36 exists — add the frame-parity assert. | instructions | 5 (33, 39, 86, 125, 135) |
| 4 | **Fix the 7 wrong equations** in the physics library and re-freeze every GT built on them. | `physics_functions` | 7 (13, 49, 50, 74, 75, 102, 129) |
| 5 | **Add a GT-sensitivity gate**: perturb each input across its sampled range; reject if the answer moves less than the grading band, or differs from a trivial limit (0, 1, the classical value) by less than the reported significant figures. Extend C28 to underflow (any dimensionless decay exponent > ~35). | pipeline | 4 (3, 114, 147; reinforces 47/97) |
| 6 | **Repair the 4 misleading docstrings** — 22 (two mutually inconsistent formulas), 34 (sign promised then retracted), 116 (`Hz` where the code needs rad/s), 148 (claims MS-bar, computes the exact pole). Add a validator that fails any docstring containing two inconsistent expressions for the same quantity. | `physics_functions` | 4 |
| 7 | **Define the missing C9b bullet** so the prompt-unit ↔ answer-unit check actually runs; likewise define C33/C35 or delete their tags. | instructions | 1 (56) |
| 8 | **Make an unresolved `function_name` fatal at GT-build.** No case may be emitted whose golden is an LLM-authored derivation with no executable trace. | pipeline | 3 (32, 71, 111) |
| 9 | **Strengthen the golden audit**: re-evaluate every "X unit = Y SI" line numerically; check that every integral written in a worked step has the same limits as the executed call; forbid any rounding rule other than the one stated in the prompt (no integer flooring under a significant-figure instruction); abort rather than rationalise when the golden detects a violated precondition of its own function. | instructions | 3 (48, 83, 127) |

Fixes 1–3 alone close **25 of 47** defects and touch no physics. Fix 4 is the only one requiring equation edits, and it is the smallest bucket.

**Supporting artefacts:** per-case evidence with docstring quotations in `origin_batches/origin_01.md` … `origin_06.md`; the full C1–C38 index in `origin_batches/rcgs_rule_index.md`.
