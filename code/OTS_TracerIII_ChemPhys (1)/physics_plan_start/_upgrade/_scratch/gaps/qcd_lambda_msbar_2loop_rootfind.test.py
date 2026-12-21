# Test qcd_lambda_msbar_2loop_rootfind: ODE Landau-pole vs exact analytic 2-loop integral.
f = m.qcd_lambda_msbar_2loop_rootfind

def lambda_analytic(a, mu, nf):
    b0 = (33.0 - 2.0 * nf) / (12.0 * np.pi)
    b1 = (153.0 - 19.0 * nf) / (24.0 * np.pi**2)
    ln_mu2_over_L2 = 1.0 / (b0 * a) + (b1 / b0**2) * np.log(b1 * a / (b0 + b1 * a))
    return mu * np.exp(-0.5 * ln_mu2_over_L2)

# (1) Canonical: alpha_s(M_Z)=0.1179, nf=5.  ODE pole must match analytic integral.
L = f(0.1179, 91.1876, nf=5)
La = lambda_analytic(0.1179, 91.1876, 5)
assert abs(L - La) / La < 2e-3, (L, La)
# Genuinely a 2-loop result: differs strongly from the 1-loop Lambda = mu*exp(-1/(2 b0 a)).
b0 = (33.0 - 2.0 * 5) / (12.0 * np.pi)
L1 = 91.1876 * np.exp(-1.0 / (2.0 * b0 * 0.1179))
assert abs(L - L1) / L > 0.5, (L, L1)          # 2-loop != 1-loop (here ~0.24 vs ~0.087)
assert 0.15 < L < 0.35, L                       # physical ballpark for Lambda^(5) (GeV)

# (2) Different flavour number nf=4 and a lower reference scale -> still matches analytic.
L4 = f(0.215, 4.18, nf=4)                        # alpha_s ~ 0.215 near m_b, nf=4
La4 = lambda_analytic(0.215, 4.18, 4)
assert abs(L4 - La4) / La4 < 3e-3, (L4, La4)

# (3) Self-consistency / monotonicity: a larger alpha at the same scale => larger Lambda
#     (the coupling reaches the Landau pole sooner coming down from a larger value).
assert f(0.13, 91.1876, nf=5) > f(0.11, 91.1876, nf=5)

print("qcd_lambda_msbar_2loop_rootfind OK:", L, La, L4, La4)
