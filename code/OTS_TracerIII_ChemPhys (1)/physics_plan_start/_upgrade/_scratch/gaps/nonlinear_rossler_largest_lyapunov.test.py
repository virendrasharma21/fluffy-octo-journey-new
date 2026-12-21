lam1 = nonlinear_rossler_largest_lyapunov()
# positive => chaotic, near canonical 0.0714 (literature 0.07-0.08)
assert 0.05 < lam1 < 0.10, lam1
# strongly weaker than Lorenz lambda1 (~0.906) -- Rossler is only weakly chaotic
assert lam1 < 0.2, lam1
print("rossler_largest_lyapunov OK", lam1)
