# Test qed_passarino_veltman_b0 against exact closed forms of the PV scalar two-point function.
f = m.qed_passarino_veltman_b0

# (1) Equal-mass, zero external momentum: B0_fin(0, m, m) = -ln(m^2/mu^2).
b = f(0.0, 2.0, 2.0, mu_GeV=1.0)
exact1 = -math.log(2.0**2 / 1.0**2)            # = -ln 4
assert abs(b.real - exact1) < 1e-9, (b.real, exact1)
assert abs(b.imag) < 1e-9, b.imag              # spacelike/zero p^2 => purely real

# (2) One massless leg, zero momentum: B0_fin(0, 0, m) = 1 - ln(m^2/mu^2).
b2 = f(0.0, 0.0, 3.0, mu_GeV=1.0)
exact2 = 1.0 - math.log(3.0**2)
assert abs(b2.real - exact2) < 1e-8, (b2.real, exact2)

# (3) mu-dependence is a pure constant shift: B0(mu=2) - B0(mu=1) = +2*ln(2) for any args
#     (since -int ln(Delta/mu^2) = -int ln(Delta) + ln(mu^2), and ln(mu^2) jumps by ln4=2ln2).
ba = f(-5.0, 1.5, 0.7, mu_GeV=1.0)
bb = f(-5.0, 1.5, 0.7, mu_GeV=2.0)
assert abs((bb.real - ba.real) - 2.0 * math.log(2.0)) < 1e-8, (ba.real, bb.real)

# (4) Absorptive (imaginary) part above threshold: equal masses m, timelike p^2 > 4 m^2:
#     Im B0 = pi * sqrt(1 - 4 m^2 / p^2).  m0=m1=1, p^2=10 -> pi*sqrt(0.6).
bthr = f(10.0, 1.0, 1.0, mu_GeV=1.0)
im_exact = math.pi * math.sqrt(1.0 - 4.0 / 10.0)
assert abs(bthr.imag - im_exact) < 1e-6, (bthr.imag, im_exact)

# (5) Below threshold (spacelike p^2) the result is real (no absorptive part).
bsl = f(-3.0, 1.0, 1.0, mu_GeV=1.0)
assert abs(bsl.imag) < 1e-9, bsl.imag

print("qed_passarino_veltman_b0 OK:", b.real, b2.real, bthr.imag, im_exact)
