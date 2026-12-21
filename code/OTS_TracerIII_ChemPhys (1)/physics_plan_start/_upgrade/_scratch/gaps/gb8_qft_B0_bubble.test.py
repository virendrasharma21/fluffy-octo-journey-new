# Test qft_scalar_bubble_B0_finite against sympy-derived closed forms of the Feynman-parameter integral.
import sympy as sp
import math

# Case 1: equal masses, p^2 = 0 -> Delta = m^2 constant -> B0_fin = -ln(m^2/mu^2).
m2val, mu2 = 2.0, 1.0
got = m.qft_scalar_bubble_B0_finite(0.0, m2val, m2val, mu2)
expected = -math.log(m2val / mu2)
assert abs(got - expected) < 1e-9, f"equal-mass p=0: {got} vs {expected}"

# Case 2: one massless line, p^2=0, m1^2=M^2, m2^2->0.
# B0_fin = -integral_0^1 ln(x M^2/mu^2) dx = -(ln(M^2/mu^2) - 1) = -ln(M^2/mu^2)+1.
M2 = 3.0
got2 = m.qft_scalar_bubble_B0_finite(0.0, M2, 1e-30, mu2)
expected2 = -math.log(M2 / mu2) + 1.0
assert abs(got2 - expected2) < 1e-6, f"massless line: {got2} vs {expected2}"

# Case 3: spacelike p^2<0, general masses -> compare to an independent sympy symbolic integral.
x = sp.symbols('x', positive=True)
p2, mm1, mm2, mmu = -4.0, 1.0, 2.0, 1.0
Delta = x * mm1 + (1 - x) * mm2 - x * (1 - x) * p2
sym_int = sp.integrate(-sp.log(Delta / mmu), (x, 0, 1))
expected3 = float(sym_int.evalf())
got3 = m.qft_scalar_bubble_B0_finite(p2, mm1, mm2, mmu)
assert abs(got3 - expected3) < 1e-8, f"spacelike general: {got3} vs {expected3}"

# Case 4: full B0 = 1/eps - gamma + ln4pi + B0_fin reduces to the standard derivative relation
# dB0/dp^2 at p^2=0 equal masses = 1/(6 m^2) (well-known). Finite-difference the finite part.
h = 1e-4
dB = (m.qft_scalar_bubble_B0_finite(h, m2val, m2val, mu2)
      - m.qft_scalar_bubble_B0_finite(-h, m2val, m2val, mu2)) / (2 * h)
assert abs(dB - 1.0 / (6.0 * m2val)) < 1e-6, f"dB0/dp^2 at 0: {dB} vs {1.0/(6.0*m2val)}"
print("B0 bubble OK:", got, got3, dB)
