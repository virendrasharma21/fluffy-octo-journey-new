import numpy as np
f = qcd_lambda_qcd_from_rg_ode

# (1) One-loop Landau pole must match the closed form Lambda = Q0*exp(-1/(2*b0*alpha0)).
nf = 5
b0 = (33.0 - 2.0 * nf) / (12.0 * np.pi)
MZ, aMZ = 91.1876, 0.118
lam1_closed = MZ * np.exp(-1.0 / (2.0 * b0 * aMZ))
lam1_ode = f(aMZ, MZ, nf=5, n_loops=1)
assert abs(lam1_ode - lam1_closed) / lam1_closed < 1e-3, (lam1_ode, lam1_closed)
assert abs(lam1_ode - 0.0878) < 5e-3, lam1_ode

# (2) Two-loop Lambda is larger and in the QCD MS-bar ballpark ~0.24 GeV.
lam2 = f(aMZ, MZ, nf=5, n_loops=2)
assert 0.10 < lam2 < 0.40, lam2
assert lam2 > lam1_ode
assert abs(lam2 - 0.243) < 0.02, lam2

# (3) Scale invariance: feeding alpha_s at a different scale (running it with the
#     SAME 1-loop law) must give the SAME Lambda. Use 1-loop closed running of alpha to 10 GeV.
#     1/alpha(Q) = 1/alpha(Q0) + b0*ln(Q^2/Q0^2).
Q = 10.0
inv = 1.0 / aMZ + b0 * np.log(Q**2 / MZ**2)
a10 = 1.0 / inv
lam_from10 = f(a10, Q, nf=5, n_loops=1)
assert abs(lam_from10 - lam1_ode) / lam1_ode < 1e-2, (lam_from10, lam1_ode)

print("Lambda 1-loop = %.4f GeV (closed %.4f), 2-loop = %.4f GeV" % (lam1_ode, lam1_closed, lam2))
