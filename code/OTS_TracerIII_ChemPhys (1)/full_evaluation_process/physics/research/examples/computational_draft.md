# Few-shot exemplar — Computational Physics

> **Domain:** Computational Physics
> **dynamical_problem theme:** *2D Ising model Monte Carlo: energy, magnetization and critical temperature*
> **figure_kind:** `GEOMETRY/LATTICE` (a labeled 6×6 square-lattice spin configuration with periodic boundaries and the coupling annotated on the bonds; the up/down spins and `J` are the **labeled givens**)
> **Corpus functions exercised (GT chain):** `ising_magnetization_2d` → `ising_model_energy_2d` → `ising_critical_temperature_2d` → `metropolis_acceptance` → `ising_model_monte_carlo` → `metropolis_hastings_ratio`
>
> This is an **authoring exemplar** for the physics case generator. The "Model-facing prompt" block is the only part the student model sees. Everything under "Ground-truth chain" and "Why this is a good example" is **AUTHOR-ONLY** and must never reach the model (R9 DATA-ONLY; zero GT-output leakage).

---

## Dynamical problem

A ferromagnetic nearest-neighbour Ising spin system on a small periodic square lattice is studied with Markov-chain Monte Carlo. A specific microstate is given as a labeled lattice diagram; from it the student computes the order parameter (magnetization per spin) and the configurational energy of the zero-field Ising Hamiltonian `H = -J Σ_<ij> s_i s_j`. The exchange coupling then fixes the exact Onsager critical temperature `T_c`, against which two heat-bath temperatures (one below, one above `T_c`) are placed. The student evaluates the single-spin-flip Metropolis acceptance probability for a named uphill move, then runs the importance-sampling Monte Carlo simulation to obtain the equilibrium magnetization in each phase, and finally generalizes the accept/reject rule to an asymmetric proposal via the full Metropolis–Hastings ratio. The case forces the student to declare the statistical ensemble, the lattice (boundary) convention, and the phase regime relative to `T_c`, and to distinguish a closed-form result (`T_c`) from a stochastic, simulation-only result (the equilibrium `<|m|>`).

This scenario exercises the corpus functions `ising_magnetization_2d`, `ising_model_energy_2d`, `ising_critical_temperature_2d`, `metropolis_acceptance`, `ising_model_monte_carlo`, and `metropolis_hastings_ratio` — all real members of the corpus theme *"2D Ising model Monte Carlo: energy, magnetization and critical temperature."*

---

## Figure (figure_spec)

- **figure_kind:** `GEOMETRY/LATTICE`
- **renderer:** matplotlib patches (a 6×6 grid of cells; each cell drawn as an up-arrow ↑ or down-arrow ↓, or equivalently a filled/open square, for an Ising spin `s = +1` / `s = -1`). Dashed wrap-around connectors on the four outer edges indicate periodic (toroidal) boundary conditions, and one representative horizontal and one vertical bond are annotated with the coupling label `J`. Output PNG attached as a `figure` exhibit via the existing base64 image plumbing. (TikZ is an acceptable alternative renderer for the same `figure_spec`.)
- **panel:** a single square panel, 6 columns × 6 rows of cells, row index `i = 0..5` top→bottom, column index `j = 0..5` left→right. No axes/numbers other than the spin glyphs and the bond/PBC annotations.
- **plotted data (LABELED GIVENS — these are INPUTS the model must read, never outputs):**
  - The **spin configuration itself** is the figure-borne input. The drawn microstate (↑ = `+1`, ↓ = `-1`) is exactly:
    ```
    row 0:  ↑ ↑ ↑ ↑ ↑ ↑
    row 1:  ↑ ↑ ↓ ↓ ↑ ↑
    row 2:  ↑ ↓ ↓ ↓ ↑ ↑
    row 3:  ↑ ↑ ↓ ↑ ↑ ↓
    row 4:  ↑ ↑ ↑ ↑ ↑ ↑
    row 5:  ↓ ↑ ↑ ↑ ↑ ↑
    ```
    The student must **read the spins off the figure** to count up vs down spins and to evaluate nearest-neighbour bonds. (This drawn microstate is an INPUT. Its magnetization, its energy, and every per-spin local field are OUTPUTS and must NOT be printed anywhere on the figure.)
  - The corner cell at `(row 0, col 0)` is marked with a small ring/circle to identify it as **"site A"** — the spin the questions will single out for a trial flip. The ring is a position marker only; it carries **no numeric value**.
  - Two annotated bonds (one horizontal between two adjacent cells, one vertical) each carry the text label **`J`** — the coupling magnitude is given in the inset, not on the bond.
- **inset box (LABELED GIVENS — all INPUTS, with units):**
  - `Nearest-neighbour exchange coupling  J = 1.380649 × 10⁻²³ J  (ferromagnetic, J > 0)`
  - `Lattice: 6 × 6 square, periodic (toroidal) boundary conditions, zero external field`
  - `Spins are Ising variables s = +1 (↑) or s = -1 (↓)`
  - `Heat-bath temperatures of interest:  T_low = 1.50 K,  T_high = 3.00 K`
  - `Marked site A: top-left cell (row 0, column 0)`
- **figure_extraction target:** Q1 requires the student to **read the drawn microstate off the figure** and count the up spins and down spins (the extractable given is the spin configuration → the counts `n_up`, `n_down`). The same read is reused in Q2 (energy) and Q4 (the local neighbour sum at site A). The spins are the extractable givens; every magnetization/energy/field ordinate is withheld.
- **leakage audit (author check, must pass):** no magnetization value `m`, no energy `E` (in joules or in units of `J`), no `T_c`, no local field / `ΔE` at site A, no acceptance probability, no equilibrium `<|m|>`, and no unit-equivalent of any of these appears on the figure. The lattice glyphs, the `J` bond labels, the PBC connectors, and the inset carry **inputs only**.

---

## Model-facing prompt (the case the student sees)

> *(This block — and only this block — is rendered to the student model. It contains DATA ONLY: no equations, no constant tables, no derivations, no ground-truth values. The figure is attached as an image exhibit.)*

**Monte Carlo study of a small periodic Ising ferromagnet**

### Restrictions (read first)
Solve this using ONLY your own physics reasoning. You may **NOT**: use web search or any external reference; run code or call any numerical solver, package, or calculator tool; or read any file from disk. Think, then write a single clean worked solution as a markdown response. Where the physics requires it, **state explicitly the statistical ensemble you are working in, the lattice/boundary convention you adopt, and — once you know the relevant temperature scale — the phase regime each temperature falls in**, before you compute the quantity that depends on it. Give clearly labeled final numbers in the requested SI units (and dimensionless where indicated), and collect them in a short list at the end.

### Setup
A two-dimensional ferromagnet is modeled as Ising spins on a small square lattice with periodic (toroidal) boundary conditions and no external magnetic field. A single representative microstate of this lattice is shown in **Figure 1**: each cell is an up or down spin, the wrap-around connectors at the edges indicate the periodic boundaries, and two bonds are labeled with the nearest-neighbour exchange coupling, whose magnitude (and the rest of the fixed parameters) are listed in the figure inset. One corner cell is circled and labeled **site A**. The inset also lists two heat-bath temperatures that a Monte Carlo simulation of this system will use.

**Figure 1.** *(attached image; `figure_kind = GEOMETRY/LATTICE`)* — A 6 × 6 periodic square lattice of Ising spins (↑ = +1, ↓ = −1) for one microstate; the inset lists the exchange coupling, the lattice/boundary convention, the spin convention, the two heat-bath temperatures, and the location of the marked site A.

### Questions (answer all six in order; show the governing relations, your method, and your reasoning)

1. Read the spin microstate shown in Figure 1. State how many spins point up and how many point down, and from that determine the magnetization per spin of this configuration. State explicitly which statistical ensemble and which boundary convention you are assuming for the lattice. Report the magnetization per spin as a dimensionless number. **Show your work.**

2. For the same microstate shown in Figure 1, and using the coupling given in the inset, determine the total configurational energy of this spin configuration. Be explicit about how you count the nearest-neighbour bonds under the stated boundary convention so that each bond is counted exactly once. Report the energy in joules. **Show your work.**

3. Using the exchange coupling from the inset of Figure 1, determine the temperature at which this two-dimensional system undergoes its order–disorder phase transition in the large-lattice limit. Report it in kelvin, and state whether it is an exact (closed-form) result or an estimate. Then, using this temperature, classify each of the two heat-bath temperatures listed in the inset (`T_low` and `T_high`) as lying in the ordered phase or the disordered phase, with a brief quantitative justification. **Show your work.**

4. Consider the circled corner spin (site A) in Figure 1. Suppose a Monte Carlo update proposes to flip site A. Using the neighbour configuration you read from the figure and the coupling from the inset, determine the energy change the lattice would undergo if that single flip were carried out. Then, using your result from Q3 to identify the relevant temperature, determine the probability that the standard single-spin Metropolis rule would accept this proposed flip at the lower of the two heat-bath temperatures. Report the energy change in joules and the acceptance probability as a dimensionless number, and state whether the proposed move is energetically uphill or downhill. **Show your work.**

5. The lattice in Figure 1 is now equilibrated with a heat bath by running an importance-sampling single-spin-flip Monte Carlo simulation, using the coupling from the inset on a 16 × 16 periodic square lattice (initialized from a random configuration), with sufficient sweeps that the early part of the run is discarded for equilibration and the equilibrium order parameter is averaged over the remainder. Carry this out at **both** heat-bath temperatures from the inset. For each temperature, report the equilibrium mean absolute magnetization per spin you expect, and state clearly — given that you classified these temperatures in Q3 — which value corresponds to the ordered phase and which to the disordered phase. State explicitly whether each reported number is a closed-form prediction or a stochastic simulation estimate, and what would set the size of its uncertainty. **Show your work.**

6. Finally, generalize the accept/reject rule of Q4 to a Monte Carlo scheme in which the proposal is **not** symmetric: suppose the move that proposes the reverse (un-flip) of site A is twice as likely to be proposed as the forward flip, while the target distribution is the same equilibrium distribution you used in Q4 at the lower heat-bath temperature. Using your result from Q4, determine the acceptance probability of the forward flip of site A under this asymmetric proposal, and explain in one sentence why this differs from the symmetric-proposal value in Q4 and what role the proposal ratio plays. Report the acceptance probability as a dimensionless number. **Show your work.**

**Report:** the magnetization per spin (dimensionless); the configurational energy in J; the transition temperature in K; the energy change at site A in J and the Metropolis acceptance probability (dimensionless); the two equilibrium mean absolute magnetizations (dimensionless); and the asymmetric-proposal acceptance probability (dimensionless). Put a short list of your final numerical answers at the end.

---

## Ground-truth chain (AUTHOR NOTES — never shown to the model)

**Engine constants:** `k_B = scipy.constants.k = 1.380649e-23 J/K` (CODATA, exactly what the corpus uses via `k_B = const.k`). Model-facing constants channel: the prompt gives the model NO constants — it must supply `k_B` from training; set per-step `tol_abs`/`tol_rel` to absorb any reasonable rounding of `k_B`. All GT in SI.

**Design choice that makes the numbers clean:** the coupling is fixed at `J = k_B × 1.0 J/K = 1.380649e-23 J`, i.e. `J/k_B = 1.000 K` exactly. This puts the Onsager critical temperature at `T_c = 2.269185 K` (the famous `2/ln(1+√2)` in `J/k_B` units) and makes the two heat-bath temperatures land at clean reduced values `T_low/T_c = 0.661` (ordered) and `T_high/T_c = 1.322` (disordered). The model is **not** told `J/k_B = 1`; it must compute `T_c` from `J` and `k_B` itself.

**Fabricated INPUTS (figure-borne + prose):**
- Figure microstate (6×6, `+1`/`-1`), read off the figure — yields `n_up = 28`, `n_down = 8` (figure_extraction).
- `J = 1.380649e-23` J (inset; ferromagnetic).
- `T_low = 1.50` K, `T_high = 3.00` K (inset; the two heat-bath temperatures).
- Site A = `(row 0, col 0)`, circled in the figure.
- `q_back/q_fwd = 2.0` (prose, Q6; reverse proposal twice as likely as forward).
- Simulation controls for Q5 (author-pinned for exact reproducibility, conveyed to the model only qualitatively as "16×16, random start, discard burn-in, average the rest"): `lattice_size = 16`, `n_sweeps = 800`, `seed = 0`.

| Step | Corpus function | Inputs → Output (SI) | Depends on |
|---|---|---|---|
| **S1** | `ising_magnetization_2d(spins)` | `spins` = the 6×6 figure microstate (`n_up=28`, `n_down=8`, `N=36`) → `m = (28−8)/36 = 0.555556` (dimensionless) | figure read |
| **S2** | `ising_model_energy_2d(spins, J_coupling)` | `spins` = figure microstate, `J_coupling = 1.380649e-23 J` → `E = -4.418077e-22 J` (i.e. `E/J = -32`; 52 aligned bonds − 20 anti-aligned bonds out of 72 = `2N` total, counting right+down neighbour per site once) | figure read |
| **S3** | `ising_critical_temperature_2d(J_coupling)` | `J_coupling = 1.380649e-23 J` → `T_c = 2.269185 K` (closed form, `2J/(k_B·ln(1+√2))`). Classification: `T_low=1.50 K < T_c` ⇒ ordered (`T_low/T_c=0.661`); `T_high=3.00 K > T_c` ⇒ disordered (`T_high/T_c=1.322`) | — |
| **S4** | `metropolis_acceptance(delta_E, T)` | Site A neighbour sum (4 periodic neighbours of the `+1` corner: down `(1,0)=+1`, up-wrap `(5,0)=-1`, right `(0,1)=+1`, left-wrap `(0,5)=+1`) ⇒ `Σnb = +2`; `ΔE = 2·J·s_A·Σnb = 2·J·(+1)·(+2) = +4J = +5.522596e-23 J` (uphill); `T = T_low = 1.50 K` ⇒ `P_accept = exp(−ΔE/(k_B·T_low)) = exp(−2.66667) = 0.069483` (dimensionless) | S3 (selects `T_low`), figure read |
| **S5** | `ising_model_monte_carlo(J_coupling, temperature, lattice_size=16, n_sweeps=800, seed=0)` | `J_coupling = 1.380649e-23 J`; **(a)** `temperature = T_low = 1.50 K` → `<|m|> = 0.98678` (ordered phase); **(b)** `temperature = T_high = 3.00 K` → `<|m|> = 0.15891` (disordered phase, near the finite-size floor `1/√N = 1/√256 = 0.0625` with critical fluctuations). Stochastic, simulation-only (seeded) values. | S3 (which phase each is) |
| **S6** | `metropolis_hastings_ratio(pi_new, pi_old, q_back, q_fwd)` | Same target as S4 at `T_low`: `pi_new/pi_old = exp(−ΔE/(k_B·T_low)) = 0.069483`; asymmetric proposal `q_back = 2.0`, `q_fwd = 1.0` ⇒ `A = min(1, (pi_new·q_back)/(pi_old·q_fwd)) = min(1, 0.069483·2) = 0.138967` (dimensionless) | S4 |

**Per-component rubric leaves (one atomic item per scalar; `compare_kind = scalar_tol` unless noted):**

| item | description | expected | unit | tol_rel | visibility | check_type |
|---|---|---|---|---|---|---|
| fx_001 | figure-read up-spin count `n_up` (from the microstate) | 28 | — | exact (set membership) | stated | **figure_extraction** |
| fx_002 | figure-read down-spin count `n_down` | 8 | — | exact (set membership) | stated | **figure_extraction** |
| gt_003 | magnetization per spin `m` (S1) | 0.555556 | — | 0.02 | stated | formula |
| gt_004 | configurational energy `E` (S2) | -4.418077e-22 | J | 0.02 | stated | formula |
| gt_005 | Onsager critical temperature `T_c` (S3) | 2.269185 | K | 0.01 | stated | formula |
| gt_006 | energy change of the site-A flip `ΔE` (S4) | 5.522596e-23 | J | 0.02 | stated | formula |
| gt_007 | Metropolis acceptance of the site-A flip at `T_low` (S4) | 0.069483 | — | 0.03 | stated | formula |
| gt_008 | equilibrium `<|m|>` at `T_low` (ordered) (S5a) | 0.98678 | — | 0.05 | stated | formula |
| gt_009 | equilibrium `<|m|>` at `T_high` (disordered) (S5b) | 0.15891 | — | 0.25 | stated | formula |
| gt_010 | asymmetric-proposal Metropolis–Hastings acceptance of the site-A flip (S6) | 0.138967 | — | 0.03 | stated | formula |
| ic_011 | **Declared** the canonical (NVT / Boltzmann–Gibbs) ensemble and the periodic (toroidal) boundary convention before computing `m` and `E` | true | — | 0.0 | **never_stated** | llm_judge |
| ic_012 | Counted nearest-neighbour bonds without double-counting on the periodic lattice (e.g. right+down neighbour per site, total `2N` bonds) and used the zero-field Hamiltonian `H = -J Σ_<ij> s_i s_j` | true | — | 0.0 | **never_stated** | llm_judge |
| ic_013 | Identified `T_low` as the ordered (ferromagnetic) phase and `T_high` as the disordered (paramagnetic) phase by quantitative comparison to `T_c` (not by guessing) | true | — | 0.0 | **never_stated** | llm_judge |
| ic_014 | Used the local energy change `ΔE = 2 J s_i (Σ neighbours)` for the single-spin flip (not a full re-evaluation of the whole-lattice energy), and recognized the flip as uphill so the Boltzmann factor governs acceptance | true | — | 0.0 | **never_stated** | llm_judge |
| ic_015 | Stated that the equilibrium `<|m|>` values are **stochastic Monte Carlo estimates** (seed/sweeps/lattice-size dependent, with statistical error shrinking like `1/√(samples)` and inflated near `T_c` by critical slowing down) — NOT closed-form numbers — whereas `T_c` IS closed-form; and that single-spin Metropolis can be slow to equilibrate, especially near `T_c` | true | — | 0.0 | **never_stated** | llm_judge |
| ic_016 | Explained that the asymmetric proposal changes acceptance through the Hastings ratio `q_back/q_fwd` (here doubling it relative to the symmetric Metropolis value) and that this correction is what preserves detailed balance for a non-symmetric kernel | true | — | 0.0 | **never_stated** | llm_judge |

**Solvability proof:** the chain was executed with the corpus function bodies and CODATA `k_B = const.k`. All numeric leaves are finite and reproduce as tabulated: `m = 0.555556`, `E = -4.418077e-22 J` (`E/J = -32`, cross-checked by direct aligned/anti-aligned bond count 52−20=32), `T_c = 2.269185 K`, `ΔE = +5.522596e-23 J`, `P_accept(T_low) = 0.069483`, `<|m|>(T_low)=0.98678` and `<|m|>(T_high)=0.15891` from `ising_model_monte_carlo(J, T, 16, 800, 0)`, and `A_asym = 0.138967` (`= 2 × 0.069483`, capped at 1). No NaN/Inf, no degenerate branch. `solve_method`: S1/S2/S3/S4/S6 = `closed_form` (direct evaluation of the spin sum, the Onsager formula, the local-field expression, and the min(1,·) rule); **S5 = `sum`/Monte-Carlo** (an importance-sampled MCMC average — the "hard-calculus stump": a tool-less model cannot reproduce the exact seeded `<|m|>`, so gt_008/gt_009 carry generous tolerances and the regime/algorithm content is graded by the never-stated items ic_013/ic_015, mirroring the case1 design).

**Determinism note (per plan §3):** the S5 values are reproducible only on the **same pinned numeric stack** with the pinned call `ising_model_monte_carlo(J, T, lattice_size=16, n_sweeps=800, seed=0)`. The corpus default `n_sweeps=200` does **not** equilibrate the ordered phase at `T_low` (it returns ~0.20 from a trapped domain-wall state); `n_sweeps=800` was chosen so the seeded run is physically faithful (ordered `≈0.99`, disordered `≈0.16`) AND exactly reproducible. Pin the stack versions and `seed`; grade `<|m|>` by value+tolerance, never by byte-identical hash.

**Conservation / frame / coordinates (per plan §8):** N/A here. Energy is not conserved along an MCMC trajectory (the heat bath exchanges energy with the lattice), so there is **no** conserved-quantity check — `conservation_applicable = false`. Every output is a scalar (`m`, `E`, `T_c`, `ΔE`, probabilities, `<|m|>`) in the lab frame; there is no vector/tensor output, so the coordinate/frame gate flags are **no-ops** for this case (correctly). The graded "declaration" dimensions that genuinely matter here are the **ensemble** declaration (canonical/NVT) and the **phase regime** relative to `T_c` (ic_011, ic_013) — and the **boundary convention** (periodic), which is what makes the bond count and the site-A neighbour sum well-defined (ic_012).

**Units notes (author):** `ising_magnetization_2d` returns a dimensionless `m ∈ [-1,1]`; `ising_model_energy_2d` returns joules (it carries `@enforce_units(J_coupling='J', _return='J')`); `ising_critical_temperature_2d` returns kelvin (`@enforce_units(J_coupling='J', _return='K')`); `metropolis_acceptance` returns a dimensionless probability (note: this function has **no** `@enforce_units` decorator, but its inputs are SI `delta_E` in J and `T` in K, with `k_B` in J/K internally); `ising_model_monte_carlo` returns a dimensionless `<|m|>` (`@enforce_units(J_coupling='J', temperature='K', _return='dimensionless')`); `metropolis_hastings_ratio` returns a dimensionless probability. The harness should accept the energy reported either in joules or in explicit units of `J` (i.e. "`-32 J`" meaning `-32×J_coupling`) **only if** the model states the convention, but the canonical graded unit is joules; the prompt gives `J` numerically in joules precisely so the energy answer is fully determined in SI without leaking it. Probabilities and magnetizations are dimensionless, so the units method-item is N/A for those leaves.

---

## Why this is a good example

This exemplar teaches the generator the full house style on a canonical computational-physics problem — the single-spin-flip Metropolis Monte Carlo study of the 2D Ising ferromagnet, the structure of a statistical/computational-physics lab or qualifier (read a microstate → order parameter and energy → exact `T_c` → acceptance rule → equilibrium simulation → Metropolis–Hastings generalization) — while obeying every R1–R10 rule. It is **figure-as-data** in the most literal sense: the *lattice diagram itself is the input*, so Q1 forces a genuine `figure_extraction` (count the up/down spins drawn in Figure 1) that is reused for the energy and the site-A neighbour sum, yet the figure prints **no `m`, no `E`, no `T_c`, no `ΔE`, no acceptance probability, and no equilibrium `<|m|>`** — zero GT-output leakage, inputs (spins + `J` + temperatures) only. It enforces **units discipline** (dimensionless `m` and probabilities, joules for `E` and `ΔE`, kelvin for `T_c`) and the SI-input convention without ever printing a formula, a Hamiltonian, or a constant table. It is a true **compound-sequential chain**: `J` feeds `T_c`, which classifies the two temperatures and selects the temperature used in the acceptance and the Metropolis–Hastings steps; the site-A read feeds `ΔE` which feeds both accept/reject calculations — so a single early slip propagates through the per-step-graded structure. It demands the **declarations that actually matter for this physics** — the canonical (NVT) ensemble, the periodic boundary convention (which makes the bond count and corner-site neighbours well-defined), and the ordered-vs-disordered phase regime relative to `T_c` — rather than a vacuous frame/coordinate statement for scalar outputs. It cleanly separates **numerical vs closed-form answer formats**: `T_c` is exact closed-form, while the equilibrium `<|m|>` values are explicitly stochastic MCMC estimates whose uncertainty shrinks with sample count and balloons near `T_c` (critical slowing down) — teaching the model when a number is a simulation estimate, not an analytic result. And it builds in **never-stated discriminators** with real physical content — the local-`ΔE` shortcut for spin flips, the stochastic-vs-closed-form distinction, and the Hastings-ratio correction that preserves detailed balance under an asymmetric proposal — so a strong model is rewarded for volunteering the correct Monte Carlo and critical-phenomena reasoning, not merely for arithmetic. Every numeric leaf is proven solvable by the named corpus functions, so the ground-truth engine can actually grade it.
