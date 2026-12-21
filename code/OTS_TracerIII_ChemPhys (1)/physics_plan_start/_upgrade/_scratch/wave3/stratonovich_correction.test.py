import numpy as np

# stratonovich_correction: differentiate g(x) to get the noise-induced drift (1/2) g g'.

# 1. Proposed check: g(x)=x^2 at x=3 -> g'=6, correction = 0.5*9*6 = 27.0.
g_sq = lambda x: x ** 2
corr = m.stratonovich_correction(g_sq, x=3.0)
assert abs(corr - 27.0) < 1e-6, corr

# 2. Multiplicative noise g(x)=sigma*x, sigma=0.4 at x=5 -> g'=0.4, correction = 0.4.
sigma = 0.4
g_mult = lambda x: sigma * x
corr2 = m.stratonovich_correction(g_mult, x=5.0)
assert abs(corr2 - 0.4) < 1e-9, corr2

# 3. Positional callable call stratonovich_correction(g, x) also works.
corr_pos = m.stratonovich_correction(g_sq, 3.0)
assert abs(corr_pos - 27.0) < 1e-6, corr_pos

# 4. Closed-form / numeric cross-check on a nontrivial g: g(x)=sin(x), g'=cos(x),
#    correction = 0.5 sin(x) cos(x). Compare against an independent finite difference.
g_sin = lambda x: np.sin(x)
x0 = 0.7
got = m.stratonovich_correction(g_sin, x=x0)
analytic = 0.5 * np.sin(x0) * np.cos(x0)
assert abs(got - analytic) < 1e-6, (got, analytic)
hstep = 1e-6
gp_num = (g_sin(x0 + hstep) - g_sin(x0 - hstep)) / (2 * hstep)
assert abs(got - 0.5 * g_sin(x0) * gp_num) < 1e-6, (got, 0.5 * g_sin(x0) * gp_num)

# 5. Backward-compatible legacy scalar mode: stratonovich_correction(g_val, dg_dx).
assert abs(m.stratonovich_correction(2.0, 0.4) - 0.5 * 2.0 * 0.4) < 1e-12

print("ALL_ASSERTS_OK")
