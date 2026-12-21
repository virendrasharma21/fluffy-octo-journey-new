import numpy as np

# ---------------------------------------------------------------------------
# first_passage_time_1d_diffusion : Kramers MFPT double integral in a potential
# ---------------------------------------------------------------------------
T = 300.0
D = 1.0e-9
L = 2.0
beta = 1.0 / (k_B * T)

# 1. Free diffusion U=0 (callable) -> exact L^2/(2D), and recovers the proposed_check.
U0 = lambda x: 0.0
t_free = m.first_passage_time_1d_diffusion(U0, D, T=T, x0=0.0, a=0.0, b=L)
exp_free = L ** 2 / (2.0 * D)
assert abs(t_free - exp_free) / exp_free < 1e-9, (t_free, exp_free)

# 2. Exact closed form for a linear (constant-force) potential U(x) = -F x.
#    <t> = (1/(D*alpha)) * (L - (1 - exp(-alpha L))/alpha), alpha = beta F.
for Fk in [0.5, 1.0, 2.0, -1.0]:
    F = Fk * k_B * T            # force chosen so beta*F = Fk per metre
    alpha = beta * F
    U = lambda x, F=F: -F * x
    t_lin = m.first_passage_time_1d_diffusion(U, D, T=T, x0=0.0, a=0.0, b=L)
    closed = (1.0 / (D * alpha)) * (L - (1.0 - np.exp(-alpha * L)) / alpha)
    assert abs(t_lin - closed) / abs(closed) < 1e-6, (Fk, t_lin, closed)

# 3. Independent re-evaluation of the double integral reproduces the function.
xc, w = 1.0, 0.2
Ub = 3.0 * k_B * T
Ubar = lambda x: Ub * np.exp(-((x - xc) / w) ** 2)
t_bar = m.first_passage_time_1d_diffusion(Ubar, D, T=T, x0=0.0, a=0.0, b=L)
def _outer(y):
    inner, _ = integrate.quad(lambda z: np.exp(-beta * Ubar(z)), 0.0, y, limit=200)
    return np.exp(beta * Ubar(y)) * inner
ref, _ = integrate.quad(_outer, 0.0, L, limit=200)
ref /= D
assert abs(t_bar - ref) / ref < 1e-6, (t_bar, ref)

# 4. A barrier raises the MFPT above the free value (Arrhenius-type enhancement).
assert t_bar > t_free, (t_bar, t_free)

# 5. General U=0 with a shifted reflecting boundary a=-0.5:
#    <t> = ((b-a)^2 - (x0-a)^2)/(2D).
t_shift = m.first_passage_time_1d_diffusion(U0, D, T=T, x0=0.0, a=-0.5, b=L)
closed_shift = ((L - (-0.5)) ** 2 - (0.0 - (-0.5)) ** 2) / (2.0 * D)
assert abs(t_shift - closed_shift) / closed_shift < 1e-9, (t_shift, closed_shift)

# 6. Legacy scalar mode preserved: a bare distance returns L^2/(2D).
assert abs(m.first_passage_time_1d_diffusion(L, D) - L ** 2 / (2.0 * D)) < 1e-9
