| id | sev | case_id | domain | origin | audit diagnosis | fix target |
| --- | --- | --- | --- | --- | --- | --- |
| 67 | fatal | `case_1488_seeds_case_1_1` | Astrophysics | **A** | Asks spacecraft frame; key = lab-frame circular speed (Step 10 had it right) | `final_answer` extraction |
| 83 | fatal | `case_1092_seeds_case_1_1` | Other Physics | **A** | Asks frame S′; key = lab 3813 (author's Step 21 has 4313) | `final_answer` extraction |
| 103 | fatal | `case_1457_seeds_case_1_1` | Basic Physics | **A** | Asks observer frame; key = lab frame (author's Step 4 correct) | `final_answer` extraction |
| 125 | fatal | `case_1967_seeds_case_1_1` | Quantum Physics | **A** | Asks frame S′; key = lab momentum (author's Step 4 correct) | `final_answer` extraction |
| 130 | fatal | `case_2394_seeds_case_1_1` | Fluid Dynamics | **A** | Asks colleague's frame; key = raw √(2gh), no boost applied | `final_answer` extraction |
| 142 | fatal | `case_1518_seeds_case_1_1` | Magnetohydrodynamics | **A** | Asks frame S′; key = plasma-rest-frame slow-mode speed | `final_answer` extraction |
| 204 | fatal | `case_2494_seeds_case_1_1` | Soft Matter Physics | **A** | Asks instrument frame "using the Galilean transformation"; key is pre-transform | `final_answer` extraction |
| 35 | fatal | `case_520_seeds_case_1_1` | General Relativity | **B** | Perihelion shift extracted from float64 quadrature = pure roundoff | GT build gate |
| 96 | fatal | `case_1264_seeds_case_1_1` | Basic Physics | **B** | Displacement really \~1e-37595 m; key is scipy noise | GT build gate |
| 105 | fatal | `case_1708_seeds_case_1_1` | Quantum Physics | **B** | Cayley transform of real K is exactly unitary; residual is 0, key is machine epsilon | GT build gate |
| 163 | fatal | `case_1987_seeds_case_1_1` | Soft Matter Physics | **B** | RK integration artifact; closed-form first integral exists | GT build gate |
| 23 | fatal | `case_20_seeds_case_1_1` | Basic Physics | **C** | 3.082 pg → 3.082e-12 kg; pico attaches to gram | `ideal_response_md` + GT |
| 32 | major | `case_626_seeds_case_1_1` | Applied Physics | **C** | Long-base diode C_diff = τI/V_T; small-signal value is τI/(2V_T) | `ideal_response_md` + GT |
| 51 | fatal | `case_1224_seeds_case_1_1` | Quantum Physics | **C** | FWHM in Hz set to A; should be A/2π | `ideal_response_md` + GT |
| 56 | fatal | `case_882_seeds_case_1_1` | Astrophysics | **C** | Threshold denominator has spurious ×2; key sits below threshold | `ideal_response_md` + GT |
| 62 | fatal | `case_557_seeds_case_1_1` | Quantum Physics | **C** | Same A vs A/2π error, and unit demanded is Hz | `ideal_response_md` + GT |
| 66 | major | `case_994_seeds_case_1_1` | Condensed Matter Physi | **C** | Two compensating √10 errors; number within 1% but every intermediate wrong | `ideal_response_md` + GT |
| 68 | fatal | `case_600_seeds_case_1_1` | Computational Physics | **C** | Prompt pins one count per distinct pair; key uses ordered-pair normaliser | `ideal_response_md` + GT |
| 73 | fatal | `case_427_seeds_case_1_1` | Astrophysics | **C** | Cooling time drops ion thermal energy in a two-species plasma | `ideal_response_md` + GT |
| 81 | fatal | `case_432_seeds_case_1_1` | Quantum Physics | **C** | Key is the mean of the S² diagonal, not an eigenvalue | `ideal_response_md` + GT |
| 93 | fatal | `case_1465_seeds_case_1_1` | General Relativity | **C** | Photon falls 6004 m → blueshift, positive; key negative | `ideal_response_md` + GT |
| 104 | fatal | `case_1277_seeds_case_1_1` | Computational Physics | **C** | Wilson action per site vs per plaquette — factor D(D−1)/2 = 6 | `ideal_response_md` + GT |
| 108 | fatal | `case_1992_seeds_case_1_1` | Quantum Physics | **C** | 2π×1.709e9 written as 1.074e11 rad/s — one decade | `ideal_response_md` + GT |
| 138 | fatal | `case_1646_seeds_case_1_1` | Soft Matter Physics | **C** | Pole-exclusion trapezoid keeps the excluded abscissa | `ideal_response_md` + GT |
| 162 | fatal | `case_1580_seeds_case_1_1` | Astrophysics | **C** | SZ: key applies the ΔT/T function to ΔI/I | `ideal_response_md` + GT |
| 166 | fatal | `case_1534_seeds_case_1_1` | General Relativity | **C** | Lapse/shift misread as m/s against the prompt — factor c | `ideal_response_md` + GT |
| 174 | fatal | `case_1914_seeds_case_1_1` | General Relativity | **C** | EM stress-energy F²/μ₀ missing the ½ | `ideal_response_md` + GT |
| 182 | fatal | `case_2495_seeds_case_1_1` | Other Physics | **C** | Navier coefficient positive-down against the prompt's stated z-up convention | `ideal_response_md` + GT |
| 184 | major | `case_1971_seeds_case_1_1` | Astrophysics | **C** | Arithmetic slip combining primordial + metal cooling terms | `ideal_response_md` + GT |
| 190 | fatal | `case_2629_seeds_case_1_1` | Quantum Physics | **C** | Quoted root doesn't satisfy the author's own quantisation condition; 1.42% off | `ideal_response_md` + GT |
| 195 | fatal | `case_2427_seeds_case_1_1` | Photonics & Laser Phys | **C** | One dispersion length broadens an unchirped Gaussian by √2 — not applied | `ideal_response_md` + GT |
| 199 | fatal | `case_1805_seeds_case_1_1` | Other Physics | **C** | Free-end shear BC sign against the author's own stated convention | `ideal_response_md` + GT |
| 123 | fatal | `case_1871_seeds_case_1_1` | Photonics & Laser Phys | **D** | Finesse formula mixes field and intensity coefficients (prompt labels both) | corpus function |
| 131 | fatal | `case_1732_seeds_case_1_1` | Cosmology | **D** | Nambu-Goto plateau ∝√(Gμ), not (Gμ)² — 27 orders off | corpus function |
| 136 | fatal | `case_1639_seeds_case_1_1` | Photonics & Laser Phys | **D** | Asymptotic V²/2 invalid at V=3.22; exact count is 6 modes | corpus function |
| 141 | fatal | `case_2446_seeds_case_1_1` | Astrophysics | **D** | CCM89 extinction polynomial truncated at 2nd order; fails its own checkpoints | corpus function |
| 146 | fatal | `case_2024_seeds_case_1_1` | High Energy & Particle | **D** | Bethe-Heitler logarithmic factor omitted from the cross-section | corpus function |
| 165 | major | `case_2501_seeds_case_1_1` | Cosmology | **D** | f_peak prefactor 1.6e-5 vs correct 1.65e-5 | corpus function |
| 171 | fatal | `case_1834_seeds_case_1_1` | High Energy & Particle | **D** | Key is a truncated linearisation, not the DGLAP ODE solution claimed | corpus function |
| 188 | fatal | `case_1884_seeds_case_1_1` | Cosmology | **D** | Induced-GW kernel coefficient set to 1 — no induced-GW physics left | corpus function |
| 207 | fatal | `case_27_seeds_case_1_1b` | Soft Matter Physics | **D** | Unit demanded is J·s — dimensionally impossible for a time; k_BT deleted to match | corpus function |
| 6 | fatal | `case_974_seeds_case_1_1` | Condensed Matter Physi | **E** | Asks skyrmion radius; πD/4K is the domain-wall width. Radius needs exchange stiffness A, never g | `prompt_md` |
| 12 | fatal | `case_412_seeds_case_1_1` | Cosmology | **E** | Prompt says "reciprocal of the area"; key = 1/√detC, drops π | `prompt_md` |
| 20 | major | `case_874_seeds_case_1_1` | Fluid Dynamics | **E** | Prompt says "magnitude"; key ships negative | `prompt_md` |
| 177 | major | `case_2248_seeds_case_1_1` | Soft Matter Physics | **E** | Zimm D uses R_g; Stokes-Einstein friction needs the supplied R_H | `prompt_md` |
| 3 | fatal | `case_999_seeds_case_1_1` | Astrophysics | **F** | Prompt defines α by S_ν∝ν^α; key uses +(p−1)/2, sign flipped | `prompt_md` pin |
| 19 | minor | `case_583_seeds_case_1_1` | Other Physics | **F** | Thermoelastic stress sign unpinned (compressive under tension-positive) | `prompt_md` pin |
| 36 | major | `case_555_seeds_case_1_1` | Quantum Physics | **F** | Binding energy is positive by convention; key is the negative level energy | `prompt_md` pin |
| 40 | major | `case_1239_seeds_case_1_1` | Soft Matter Physics | **F** | Key declares the prompt's only exponent (2.5) wrong, supplies 2 from nowhere | `prompt_md` pin |
| 64 | major | `case_123_seeds_case_1_1` | Condensed Matter Physi | **F** | Zak phase ±π identical mod 2π but 200% apart to a signed grader | `prompt_md` pin |
| 80 | major | `case_1421_seeds_case_1_1` | Condensed Matter Physi | **F** | R per-junction or total? polarity also unpinned | `prompt_md` pin |
| 84 | major | `case_1250_seeds_case_1_1` | Soft Matter Physics | **F** | DLVO double-layer model not pinned; 16% spread | `prompt_md` pin |
| 100 | major | `case_538_seeds_case_1_1` | Statistical Mechanics | **F** | Landau F(φ) functional never written; normalisations differ by hundreds of % | `prompt_md` pin |
| 113 | major | `case_1445_seeds_case_1_1` | Photonics & Laser Phys | **F** | Brillouin G: exp(g·I·L_eff) or the exponent itself? | `prompt_md` pin |
| 143 | major | `case_1942_seeds_case_1_1` | High Energy & Particle | **F** | Transition-radiation yield normalisation never pinned | `prompt_md` pin |
| 156 | major | `case_2413_seeds_case_1_1` | Astrophysics | **F** | Relaxation-time prefactor convention unpinned, 4 s.f. demanded | `prompt_md` pin |
| 178 | major | `case_2132_seeds_case_1_1` | High Energy & Particle | **F** | Two-loop integration measure never stated | `prompt_md` pin |
| 183 | fatal | `case_2368_seeds_case_1_1` | Magnetohydrodynamics | **F** | NTM governing equation never written; answer fixed by unstated convention | `prompt_md` pin |
| 59 | major | `case_1240_seeds_case_1_1` | Cosmology | **G** | l₁ depends on Ω_γ; only Ω_r (photons+neutrinos) given | `prompt_md` (add given) |
| 85 | major | `case_1340_seeds_case_1_1` | Applied Physics | **G** | Parasitic C_p across L dismissed as "parallel, so negligible" — that's why it adds | `prompt_md` (add given) |
| 27 | fatal | `case_898_seeds_case_1_1` | Fluid Dynamics | **H** | C_D at Re=9.6e7 undetermined (spans 0.1–0.44); D,V,ν contradict stated Re | fabricator / drop |
| 42 | fatal | `case_103_seeds_case_1_1` | Applied Physics | **H** | F/A = 1.02e8 Pa vs Eε = 5.66e5 Pa — givens inconsistent by 180× | fabricator / drop |
| 193 | fatal | `case_2555_seeds_case_1_1` | Computational Physics | **H** | Used secondary 4-s.f. SI restatements; observable exponentially sensitive | fabricator / drop |
| 210 | major | `case_63_seeds_case_1_1b` | Quantum Physics | **H** | Given Z_eff inconsistent with the prompt's own trial function | fabricator / drop |
| 5 | major | `case_216_seeds_case_1_1` | Quantum Physics | **I** | CHSH: correlators sum to −1.578; key ships \|S\| without asking for it | none — close |