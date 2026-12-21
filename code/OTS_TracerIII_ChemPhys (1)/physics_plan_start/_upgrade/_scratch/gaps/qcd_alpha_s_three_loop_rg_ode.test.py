import numpy as np
# Three-loop QCD RG flow integrated with solve_ivp.
f = qcd_alpha_s_three_loop_rg_ode

# (1) Trivial flow: Q = Q0 returns the input coupling exactly.
assert abs(f(91.1876, 91.1876, 0.118, 5) - 0.118) < 1e-9

# (2) Running DOWN to 10 GeV increases alpha_s (asymptotic freedom); ~0.178.
a10 = f(10.0, 91.1876, 0.118, 5)
assert a10 > 0.118
assert abs(a10 - 0.1781) < 3e-3, a10

# (3) Running UP to 200 GeV decreases alpha_s; ~0.1055.
a200 = f(200.0, 91.1876, 0.118, 5)
assert a200 < 0.118
assert abs(a200 - 0.1055) < 3e-3, a200

# (4) Monotonic decrease with scale between 10, M_Z, 200 GeV.
assert a10 > f(91.1876, 91.1876, 0.118, 5) > a200

# (5) Beta coefficients sign: with nf=5 the theory is asymptotically free,
#     so the coupling must keep falling as Q grows.
assert f(1000.0, 91.1876, 0.118, 5) < a200

print("alpha_s(10)=%.5f  alpha_s(M_Z)=0.118  alpha_s(200)=%.5f" % (a10, a200))
