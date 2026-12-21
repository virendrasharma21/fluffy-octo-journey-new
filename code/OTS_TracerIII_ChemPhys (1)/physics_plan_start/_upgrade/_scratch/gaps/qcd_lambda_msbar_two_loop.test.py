import numpy as np
# alpha_s(M_Z)=0.1179, nf=5 -> Lambda_MSbar^(5) about 0.20-0.23 GeV at two loops.
Lam = m.qcd_lambda_msbar_two_loop(0.1179, 91.1876, n_f=5)
assert 0.15 < Lam < 0.30, f"Lambda_QCD(nf=5) out of physical range: {Lam}"

# Self-consistency: feed Lambda back into the same two-loop relation, recover alpha_s.
def alpha_2loop(mu, Lam, nf):
    beta0 = 11.0 - 2.0*nf/3.0
    beta1 = 102.0 - 38.0*nf/3.0
    L = np.log(mu**2 / Lam**2)
    return (4.0*np.pi/(beta0*L)) * (1.0 - (beta1/beta0**2)*np.log(L)/L)

assert abs(alpha_2loop(91.1876, Lam, 5) - 0.1179) < 1e-6, "round-trip alpha_s failed"

# Two-loop Lambda must differ from the one-loop shortcut Lambda = mu exp(-1/(2 b0 alpha)).
b0 = (33 - 2*5)/(12*np.pi)
Lam_1loop = 91.1876*np.exp(-1.0/(2*b0*0.1179))
assert abs(Lam - Lam_1loop) > 1e-3, "two-loop Lambda indistinguishable from one-loop"

# Fewer flavours -> larger beta0 -> different (larger) Lambda for same alpha at same mu.
Lam_nf4 = m.qcd_lambda_msbar_two_loop(0.1179, 91.1876, n_f=4)
assert Lam_nf4 > Lam, f"nf=4 Lambda should exceed nf=5: {Lam_nf4} vs {Lam}"
print("qcd_lambda_msbar_two_loop OK", Lam, Lam_1loop, Lam_nf4)
