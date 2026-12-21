# ---- bcs_energy_gap_zero_T ----
N0V = 0.3
hwD = m.k_B * 300.0
D0 = m.bcs_energy_gap_zero_T(hwD, N0V)
# closed form: Delta(0) = hbar_omega_D / sinh(1/N0V)
D0_closed = hwD / np.sinh(1.0 / N0V)
assert abs(D0 - D0_closed) / D0_closed < 1e-6, f"gap integral vs arcsinh closed form: {D0} vs {D0_closed}"
# weak coupling 2 hbar_omega_D exp(-1/N0V) is the leading term (within ~few % for N0V=0.3)
D0_weak = 2.0 * hwD * np.exp(-1.0 / N0V)
assert abs(D0 - D0_weak) / D0_weak < 0.05, f"weak-coupling check: {D0} vs {D0_weak}"

# universal ratio 2 Delta(0)/(k_B Tc) -> 3.528 (Tc solved from the Tc gap equation in the test)
from scipy import optimize as _opt, integrate as _intg
def _Tc(hbar_omega_D, N0V):
    def tc_eq(Tc):
        val, _ = _intg.quad(lambda xi: np.tanh(xi / (2.0 * m.k_B * Tc)) / xi, 0.0, hbar_omega_D, limit=200)
        return val - 1.0 / N0V
    kTc_est = 1.134 * hbar_omega_D * np.exp(-1.0 / N0V)
    Tc0 = kTc_est / m.k_B
    return _opt.brentq(tc_eq, Tc0 * 1e-2, Tc0 * 1e2, xtol=1e-12, rtol=1e-12)
Tc = _Tc(hwD, N0V)
ratio = 2.0 * D0 / (m.k_B * Tc)
assert abs(ratio - 3.528) < 0.05, f"2Delta(0)/kTc should be 3.528, got {ratio}"

# ---- bcs_gap_temperature ----
Tc_test = 10.0
# T->0 : Delta(0) ~ 1.764 k_B Tc (solve consistently with default N0V=0.3 cutoff reconstruction)
D_lowT = m.bcs_gap_temperature(0.01, Tc_test)
assert abs(D_lowT / (m.k_B * Tc_test) - 1.764) < 0.05, f"Delta(0)/kTc should be ~1.764, got {D_lowT/(m.k_B*Tc_test)}"
# T = Tc : gap closes
assert m.bcs_gap_temperature(Tc_test, Tc_test) == 0.0
assert m.bcs_gap_temperature(Tc_test * 1.1, Tc_test) == 0.0
# monotonic decrease: Delta(0.5 Tc) > Delta(0.9 Tc) > 0
D_mid = m.bcs_gap_temperature(0.5 * Tc_test, Tc_test)
D_hi = m.bcs_gap_temperature(0.9 * Tc_test, Tc_test)
assert D_lowT > D_mid > D_hi > 0, f"monotonicity failed: {D_lowT}, {D_mid}, {D_hi}"
# near-Tc mean-field exponent: Delta(T) ~ 1.74 Delta(0) sqrt(1-T/Tc) (standard BCS form;
# equivalently ~3.06 k_B Tc sqrt(1-T/Tc) since Delta(0)=1.764 k_B Tc). Verify the sqrt scaling
# and the 3.06 coefficient relative to k_B Tc in the asymptotic regime.
t = 0.999
D_near = m.bcs_gap_temperature(t * Tc_test, Tc_test)
coeff = D_near / (m.k_B * Tc_test * np.sqrt(1.0 - t))
assert abs(coeff - 3.06) < 0.1, f"near-Tc coefficient should be ~3.06 k_B Tc, got {coeff}"
# sqrt(1-T/Tc) scaling: halving (1-t) should scale Delta by 1/sqrt(2)
D_near2 = m.bcs_gap_temperature((1 - (1 - t) / 2) * Tc_test, Tc_test)
assert abs(D_near2 / D_near - 1.0 / np.sqrt(2.0)) < 0.03, f"sqrt scaling failed: {D_near2/D_near}"

# pass-through with explicit cutoff/coupling honoured (proposed signature)
D_explicit = m.bcs_gap_temperature(0.01, Tc_test, hbar_omega_D=hwD, N0V=N0V)
assert D_explicit > 0

print("bcs OK", D0, D0_closed, ratio, D_lowT/(m.k_B*Tc_test), D_mid, D_hi)
