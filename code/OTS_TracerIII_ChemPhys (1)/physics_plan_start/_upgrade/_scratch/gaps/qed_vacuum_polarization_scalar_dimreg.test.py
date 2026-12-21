# Test qed_vacuum_polarization_scalar_dimreg: exact pole coeff + exact absorptive part.
f = m.qed_vacuum_polarization_scalar_dimreg
alpha = m.alpha_fs

# (1) Exact 1/eps pole coefficient = -alpha/(3*pi), independent of p^2, m, mu.
pole, fin = f(-4.0, 0.8, mu_GeV=2.0)
assert abs(pole - (-alpha / (3.0 * math.pi))) < 1e-15, pole
pole2, _ = f(123.0, 5.0, mu_GeV=0.3)
assert abs(pole2 - pole) < 1e-15, (pole, pole2)   # pole coeff is universal

# (2) Spacelike p^2 < 0: purely real finite part (no absorptive cut).
_, fin_sl = f(-5.0, 1.0, mu_GeV=1.0)
assert abs(fin_sl.imag) < 1e-9, fin_sl.imag

# (3) Absorptive part above threshold p^2 > 4 m^2 (m=1, p^2=10):
#     Im Pi_fin = -(alpha/3)*(1+2 m^2/p^2)*sqrt(1-4 m^2/p^2).
_, fin_th = f(10.0, 1.0, mu_GeV=1.0)
beta = math.sqrt(1.0 - 4.0 / 10.0)
im_exact = -(alpha / 3.0) * (1.0 + 2.0 / 10.0) * beta
assert abs(fin_th.imag - im_exact) < 1e-6, (fin_th.imag, im_exact)

# (4) p^2 = 0 finite part: Delta = m^2 const => fin = (-2 alpha/pi)*(1/6)*(-ln(m^2/mu^2))
#     = (alpha/(3 pi)) * ln(m^2/mu^2).  m=2, mu=1 -> (alpha/(3 pi)) * ln 4.
_, fin0 = f(0.0, 2.0, mu_GeV=1.0)
exact0 = (alpha / (3.0 * math.pi)) * math.log(4.0)
assert abs(fin0.real - exact0) < 1e-9, (fin0.real, exact0)
assert abs(fin0.imag) < 1e-9, fin0.imag

# (5) mu scaling: shifting mu^2 by factor 4 shifts fin.real by pole-like constant
#     (-2a/pi)*(1/6)*ln(mu_new^2/mu_old^2) = pole*ln4  (since -ln(Delta/mu^2)).
_, finA = f(-7.0, 1.3, mu_GeV=1.0)
_, finB = f(-7.0, 1.3, mu_GeV=2.0)
assert abs((finB.real - finA.real) - pole * math.log(4.0)) < 1e-9, (finA.real, finB.real)

print("qed_vacuum_polarization_scalar_dimreg OK:", pole, fin0.real, fin_th.imag, im_exact)
