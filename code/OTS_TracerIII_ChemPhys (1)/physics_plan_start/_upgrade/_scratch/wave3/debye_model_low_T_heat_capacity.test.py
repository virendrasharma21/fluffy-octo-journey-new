# Debye heat capacity via the real Debye integral.
f = m.debye_model_low_T_heat_capacity

# --- Primary check: deep low-T (Cu) matches the (12 pi^4/5) cubic closed form. ---
T, theta_D, n = 10.0, 428.0, 8.49e28   # Cu number density m^-3
got = f(T, theta_D, n)
closed_lowT = (12.0 * np.pi**4 / 5.0) * n * k_B * (T / theta_D)**3
# x_D = 42.8 -> integral within ~1e-15 of 4 pi^4/15, so agreement is tight.
assert abs(got - closed_lowT) / closed_lowT < 1e-3, (got, closed_lowT)

# numeric anchor for the inline check value
assert abs(got - 3495.19) / 3495.19 < 0.05, got

# --- Cross-check 1: high-T limit -> Dulong-Petit 3 n k_B. ---
hot = f(1000.0, theta_D, n)
dulong = 3.0 * n * k_B
assert abs(hot - dulong) / dulong < 0.02, (hot, dulong)

# --- Cross-check 2: the bare Debye integral over [0, inf) = 4 pi^4/15. ---
val, _ = integrate.quad(lambda x: x**4 * np.exp(-x) / (1.0 - np.exp(-x))**2, 0.0, np.inf)
assert abs(val - 4.0 * np.pi**4 / 15.0) < 1e-6, val
assert abs(val - 25.97576) < 1e-3, val

print("debye_model_low_T_heat_capacity OK", got, hot)
