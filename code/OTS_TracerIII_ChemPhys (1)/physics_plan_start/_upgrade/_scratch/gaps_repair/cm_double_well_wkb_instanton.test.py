# Test cm_double_well_wkb_instanton: the WKB/instanton bounce action and the single-well
# Bohr-Sommerfeld level must match INDEPENDENT references --
#   (a) the bounce action against the closed-form quartic-double-well value S0 = (2/3) m omega0 a^2,
#   (b) the Bohr-Sommerfeld level E_wkb against a direct finite-difference Schrodinger solve,
#   (c) the tunnel splitting against the exact numerical doublet splitting (order of magnitude,
#       since the Coleman one-loop formula is leading-order in 1/S0), plus exp(-S0/hbar) scaling.
import numpy as np
from scipy.linalg import eigh_tridiagonal

f = m.cm_double_well_wkb_instanton

# --- A genuinely DEEP, symmetric quartic double well so the single-well WKB level exists and
#     the doublet is exponentially split:  S0/hbar = 23.0, barrier V(0) = 4.32 hbar*omega0. ---
w0 = 1.0e13          # rad/s
a = 2.0e-8           # m  (minima at +/- a)
mass = m_e

r = f(w0, a, m_part=mass, n_level=0)

# ---- (1) Bounce action vs the analytic closed form S0 = (2/3) m omega0 a^2 (exact). ----
S0_analytic = (2.0 / 3.0) * mass * w0 * a ** 2
assert abs(r["S0_instanton"] - S0_analytic) / S0_analytic < 1e-6, \
    f"bounce action off: quad {r['S0_instanton']:.6e} vs analytic {S0_analytic:.6e}"
# S0_over_hbar must be the dimensionless S0/hbar, deep-well regime (>> 1).
assert abs(r["S0_over_hbar"] - S0_analytic / hbar) < 1e-9 * (S0_analytic / hbar)
assert r["S0_over_hbar"] > 5.0, f"not a deep well: S0/hbar = {r['S0_over_hbar']}"

# ---- (2) E_wkb vs an INDEPENDENT finite-difference Schrodinger solution of the same V(x). ----
# Eigenvalues of  -hbar^2/2m d^2/dx^2 + V(x)  on a symmetric grid (tridiagonal Hamiltonian).
def schrodinger_levels(w0, a, mass, N=4000, Lfac=2.2, n_levels=4):
    L = Lfac * a
    x = np.linspace(-L, L, N)
    dx = x[1] - x[0]
    lam = mass * w0 ** 2 / (8.0 * a ** 2)
    V = lam * (x * x - a * a) ** 2
    diag = hbar ** 2 / (mass * dx ** 2) + V                      # 2nd-difference Laplacian
    offd = -hbar ** 2 / (2.0 * mass * dx ** 2) * np.ones(N - 1)
    ev = eigh_tridiagonal(diag, offd, select="i", select_range=(0, n_levels - 1))[0]
    return ev

ev = schrodinger_levels(w0, a, mass)
doublet_mean = 0.5 * (ev[0] + ev[1])     # the n=0 single-well level sits at the doublet centre
# WKB single-well level reproduces the true (anharmonic) ground doublet centre to < 1%.
assert abs(r["E_wkb"] - doublet_mean) / doublet_mean < 1e-2, \
    f"E_wkb {r['E_wkb']:.6e} vs Schrodinger doublet mean {doublet_mean:.6e}"
# Anharmonic quartic well is softer than its harmonic fit -> level slightly BELOW (n+1/2)hbar w0.
assert 0.95 < r["E_wkb"] / r["E_harmonic"] < 1.0, r["E_wkb"] / r["E_harmonic"]

# ---- (3) E_harmonic is exactly (n+1/2) hbar omega0 (structural). ----
assert abs(r["E_harmonic"] - 0.5 * hbar * w0) < 1e-30

# ---- (4) Tunnel splitting: positive, exponentially small, right order vs the exact doublet
#          splitting, and dominated by exp(-S0/hbar). ----
dE_exact = ev[1] - ev[0]
assert dE_exact > 0.0 and r["delta_E_splitting"] > 0.0
# Leading-order Coleman one-loop formula -> within a factor of ~2 of the true splitting at S0/hbar~23.
assert 0.4 < r["delta_E_splitting"] / dE_exact < 2.5, \
    f"instanton splitting {r['delta_E_splitting']:.3e} vs exact {dE_exact:.3e}"
# Deep-well doublet is exponentially small compared with the level spacing.
assert r["delta_E_splitting"] / r["E_wkb"] < 1e-5, r["delta_E_splitting"] / r["E_wkb"]

# Exponential scaling: deepen the well (a -> 1.2 a => S0 -> 1.44 S0). The splitting must drop by
# essentially exp(-(S0_2 - S0_1)/hbar); the slowly varying prefactor stays O(1).
r2 = f(w0, 1.2 * a, m_part=mass, n_level=0)
assert r2["S0_over_hbar"] > r["S0_over_hbar"]
ratio = r2["delta_E_splitting"] / r["delta_E_splitting"]
exp_factor = np.exp(-(r2["S0_over_hbar"] - r["S0_over_hbar"]))
assert 0.3 < ratio / exp_factor < 3.0, \
    f"splitting not exp(-S0/hbar)-dominated: ratio {ratio:.3e}, exp {exp_factor:.3e}"

# ---- (5) Excited single-well levels exist below the barrier and soften monotonically with n. ----
softening = [f(w0, a, m_part=mass, n_level=n)["E_wkb"]
             / f(w0, a, m_part=mass, n_level=n)["E_harmonic"] for n in range(4)]
assert all(softening[k] > softening[k + 1] for k in range(3)), softening
assert all(0.85 < s < 1.0 for s in softening), softening

# ---- (6) Turning points bracket the well minimum at x = a and lie inside the barrier (x<a) and
#          outer wall (x>a). ----
x1, x2 = r["turning_points"]
assert 0.0 < x1 < a < x2, (x1, a, x2)

# ---- (7) A shallow well (no single-well level below the barrier) raises, not silently wrong. ----
raised = False
try:
    f(1.0e15, 2.0e-10, m_part=mass, n_level=0)   # V(0)=0.043 hbar*w0 << (1/2)hbar*w0
except ValueError:
    raised = True
assert raised, "shallow well should raise (no Bohr-Sommerfeld level below the barrier)"

print("OK cm_double_well_wkb_instanton: S0/hbar=%.3f, S0 rel-err=%.1e, "
      "E_wkb/E_harm=%.4f (Schrodinger %.4f), dE_inst/dE_exact=%.3f"
      % (r["S0_over_hbar"], abs(r["S0_instanton"] - S0_analytic) / S0_analytic,
         r["E_wkb"] / r["E_harmonic"], doublet_mean / r["E_harmonic"],
         r["delta_E_splitting"] / dE_exact))
