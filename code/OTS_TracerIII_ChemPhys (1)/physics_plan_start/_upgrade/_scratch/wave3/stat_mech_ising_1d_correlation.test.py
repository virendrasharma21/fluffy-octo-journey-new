# Test: 1D Ising spin-spin correlation from the 2x2 transfer-matrix spectrum.
# Closed-form check (h=0): <s_0 s_r> must equal tanh(beta J)^r exactly.
# proposed_check: beta J = 0.5, r=3 -> tanh(0.5)^3 = 0.098686.
import itertools

T = 300.0
beta = 1.0 / (k_B * T)
J = 0.5 * k_B * T                       # so that beta*J = 0.5 exactly

# --- backward-compatible 3-arg call still works and reproduces the closed form ---
for r in (1, 2, 3, 5, 8):
    val = m.stat_mech_ising_1d_correlation(J, T, r)
    closed = np.tanh(beta * J) ** r
    assert isinstance(val, float)
    assert abs(val - closed) < 1e-12, (r, val, closed)

# --- exact proposed_check value ---
v3 = m.stat_mech_ising_1d_correlation(J, T, 3)
assert abs(v3 - np.tanh(0.5) ** 3) < 1e-12, v3
assert abs(v3 - 0.0986864) < 1e-6, v3            # numeric value from the batch

# --- correlation length xi = -1/ln(tanh(beta J)) recovered from the eigenvalue ratio ---
# corr(r) = ratio^r with ratio = tanh(beta J), so ln(corr(r))/r = ln(ratio) = -1/xi.
ratio = m.stat_mech_ising_1d_correlation(J, T, 10) ** (1.0 / 10.0)
xi = -1.0 / np.log(ratio)
xi_closed = -1.0 / np.log(np.tanh(beta * J))
assert abs(xi - xi_closed) / xi_closed < 1e-9, (xi, xi_closed)

# --- monotone decay with separation (|ratio|<1) ---
seq = [m.stat_mech_ising_1d_correlation(J, T, r) for r in (1, 2, 3, 4)]
assert all(seq[i + 1] < seq[i] for i in range(len(seq) - 1)), seq
assert seq[0] > 0.0

# --- h != 0 generalisation: validate the transfer-matrix formula against a brute-force
#     periodic-chain enumeration (no simple closed form exists for h != 0). ---
def corr_brute(Jv, Tv, rv, hv, N=16):
    bv = 1.0 / (k_B * Tv)
    Z = 0.0
    num = 0.0
    for cfg in itertools.product((+1, -1), repeat=N):
        sarr = np.array(cfg, dtype=float)
        E = -Jv * np.sum(sarr * np.roll(sarr, -1)) - hv * np.sum(sarr)
        wgt = np.exp(-bv * E)
        Z += wgt
        num += wgt * sarr[0] * sarr[rv]
    return num / Z

for hf in (0.2 * k_B * T, 0.8 * k_B * T):
    for r in (1, 2, 3):
        tm_val = m.stat_mech_ising_1d_correlation(J, T, r, h_field=hf)
        bf = corr_brute(J, T, r, hf, N=16)
        assert abs(tm_val - bf) < 1e-4, (hf / (k_B * T), r, tm_val, bf)

# At strong field the correlation saturates near full alignment (~m^2 -> 1).
strong = m.stat_mech_ising_1d_correlation(J, T, 3, h_field=2.0 * k_B * T)
assert 0.97 < strong <= 1.0, strong

print("stat_mech_ising_1d_correlation OK", v3, xi, xi_closed)
