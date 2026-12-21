# Test qft_scalar_bubble_dimreg_pole_and_finite: pole residue and finite part in several schemes.
import math
import sympy as sp

# 1) Pole residue is always 1 (the universal 1/eps coefficient of B0).
pole, fin = m.qft_scalar_bubble_dimreg_pole_and_finite(0.0, 2.0, 2.0, 1.0, scheme='MSbar')
assert abs(pole - 1.0) < 1e-12, f"pole residue: {pole}"

# 2) MSbar finite, equal masses, p^2=0 -> -ln(m^2/mu^2).
assert abs(fin - (-math.log(2.0 / 1.0))) < 1e-9, f"MSbar finite: {fin}"

# 3) MS scheme adds -gamma_E.
pole2, fin_ms = m.qft_scalar_bubble_dimreg_pole_and_finite(0.0, 2.0, 2.0, 1.0, scheme='MS')
gammaE = float(sp.EulerGamma)
assert abs(fin_ms - (fin - gammaE)) < 1e-9, f"MS finite: {fin_ms}"

# 4) full scheme adds -gamma_E + ln(4pi).
_, fin_full = m.qft_scalar_bubble_dimreg_pole_and_finite(0.0, 2.0, 2.0, 1.0, scheme='full')
assert abs(fin_full - (fin - gammaE + math.log(4 * math.pi))) < 1e-9, f"full finite: {fin_full}"

# 5) Spacelike, general masses: MSbar finite must equal an independent sympy parametric integral.
x = sp.symbols('x', positive=True)
p2, mm1, mm2, mmu = -2.0, 1.0, 3.0, 1.5
Delta = x * mm1 + (1 - x) * mm2 - x * (1 - x) * p2
expected = float(sp.integrate(-sp.log(Delta / mmu), (x, 0, 1)).evalf())
_, got = m.qft_scalar_bubble_dimreg_pole_and_finite(p2, mm1, mm2, mmu, scheme='MSbar')
assert abs(got - expected) < 1e-8, f"spacelike MSbar: {got} vs {expected}"

# 6) Consistency with the pure-finite companion function (if present in oracle).
if hasattr(m, 'qft_scalar_bubble_B0_finite'):
    fin_companion = m.qft_scalar_bubble_B0_finite(p2, mm1, mm2, mmu)
    assert abs(got - fin_companion) < 1e-8, f"companion mismatch: {got} vs {fin_companion}"
print("bubble pole+finite OK:", pole, fin, fin_full)
