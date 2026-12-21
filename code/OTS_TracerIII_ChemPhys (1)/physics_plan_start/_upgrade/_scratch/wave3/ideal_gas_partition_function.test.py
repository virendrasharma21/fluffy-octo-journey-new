import numpy as np

# ideal_gas_partition_function: momentum Gaussian integral -> ln Z; P=-dF/dV recovers PV=NkT.

V = 0.0224          # ~ molar volume at STP, m^3
T = 300.0
mass = m_p          # proton mass
N = 1.0e3           # modest N so Stirling is accurate and floats stay finite

lnZ = m.ideal_gas_partition_function(V, T, mass, N)

# 1. Closed-form cross-check: analytic ln Z = N ln(V/lambda_th^3) - (N ln N - N).
lambda_th = h / np.sqrt(2 * np.pi * mass * k_B * T)
lnZ_closed = N * np.log(V / lambda_th ** 3) - (N * np.log(N) - N)
assert abs(lnZ - lnZ_closed) / abs(lnZ_closed) < 1e-9, (lnZ, lnZ_closed)

# 2. The numerically integrated momentum Gaussian reproduces sqrt(2 pi m k_B T)
#    (scaled substitution p = sqrt(2 m k_B T)*u so quad resolves the O(1) integrand).
scale = np.sqrt(2 * mass * k_B * T)
Iu, _ = integrate.quad(lambda u: np.exp(-u ** 2), -np.inf, np.inf)
Ip = scale * Iu
assert abs(Ip - np.sqrt(2 * np.pi * mass * k_B * T)) / Ip < 1e-9, Ip

# 3. Helmholtz free energy F = -kT ln Z, then P = -dF/dV (central difference) = N k_B T / V.
def F(Vol):
    return -k_B * T * m.ideal_gas_partition_function(Vol, T, mass, N)
dV = V * 1e-6
P_num = -(F(V + dV) - F(V - dV)) / (2 * dV)
P_ideal = N * k_B * T / V
assert abs(P_num - P_ideal) / P_ideal < 1e-4, (P_num, P_ideal)

# 4. Limiting / consistency: doubling V raises ln Z by exactly N ln 2 (Q ~ V^N).
lnZ_2V = m.ideal_gas_partition_function(2 * V, T, mass, N)
assert abs((lnZ_2V - lnZ) - N * np.log(2)) / (N * np.log(2)) < 1e-9, (lnZ_2V - lnZ, N * np.log(2))

# 5. Interacting branch runs and a hard-sphere potential lowers ln Z vs the ideal gas
#    (repulsion reduces accessible configuration space: B2>0 => ln(1-(N-1)B2/V)<0).
#    Hard sphere of diameter d has the analytic second virial B2 = (2 pi/3) d^3.
d = 1.0e-3
def U_hardsphere(r):
    return np.where(r < d, 50.0 * k_B * T, 0.0)
lnZ_int = m.ideal_gas_partition_function(V, T, mass, N, U_func=U_hardsphere)
assert np.isfinite(lnZ_int) and lnZ_int < lnZ, (lnZ_int, lnZ)
# Quantitative cross-check against the closed-form B2 (loose tol: step-function quad).
B2_analytic = (2.0 * np.pi / 3.0) * d ** 3
expected_delta = np.log(1.0 - (N - 1) * B2_analytic / V)
assert abs((lnZ_int - lnZ) - expected_delta) / abs(expected_delta) < 0.2, \
    (lnZ_int - lnZ, expected_delta)

print("ALL_ASSERTS_OK")
