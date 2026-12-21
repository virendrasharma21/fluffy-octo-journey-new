# Test qft_sunset_master_integral: massless two-loop sunset, exact pole + finite part.
f = m.qft_sunset_master_integral
gamma_E = float(sp.EulerGamma)

# (1) Single UV pole with exact rational coefficient -1/4 (independent of p^2, mu).
pole, fin = f(-1.0, mu_GeV=1.0)            # p^2=-1 => -p^2=1, L=0
assert abs(pole - (-0.25)) < 1e-12, pole
pole2, _ = f(-37.0, mu_GeV=2.5)
assert abs(pole2 - (-0.25)) < 1e-12, pole2   # universal pole

# (2) Finite part at p^2 = -mu^2 (L=0): -13/8 + gamma_E/2.
exact_fin0 = -13.0 / 8.0 + gamma_E / 2.0
assert abs(fin - exact_fin0) < 1e-9, (fin, exact_fin0)

# (3) Finite part L-dependence: finite(L) = L/2 - 13/8 + gamma_E/2, slope exactly 1/2.
#     Use p^2 = -4 mu^2 => L = ln 4.
_, finL = f(-4.0, mu_GeV=1.0)
assert abs((finL - fin) - 0.5 * math.log(4.0)) < 1e-9, (fin, finL)

# (4) RG consistency: slope d(finite)/dL = 1/2 = -2 * pole.
assert abs(0.5 - (-2.0 * pole)) < 1e-12

# (5) Closed-form match against the exact Gamma-function value just above eps=0:
#     I/(-p^2) ~ pole/eps + finite + O(eps); reconstruct at a small eps and compare to
#     the exact Gamma expression (-p^2 = mu^2 so the (mu^2/-p^2)^{2eps} factor = 1).
eps0 = 1e-4
exact_small = float(sp.gamma(1 - eps0)**3 * sp.gamma(2 * eps0 - 1) / sp.gamma(3 - 3 * eps0))
reconstructed = pole / eps0 + fin            # leading two terms of the Laurent series at L=0
assert abs(exact_small - reconstructed) / abs(exact_small) < 1e-3, (exact_small, reconstructed)

print("qft_sunset_master_integral OK:", pole, fin, exact_fin0, finL)
