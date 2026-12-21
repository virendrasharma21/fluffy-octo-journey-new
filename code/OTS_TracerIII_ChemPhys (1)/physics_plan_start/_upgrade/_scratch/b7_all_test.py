# ---- fourier_heat_conduction ----
# linear field T(x)=300+50x -> dT/dx=50
Tlin = lambda x: 300.0 + 50.0 * x
Q = m.fourier_heat_conduction(400.0, 1e-4, T_field=Tlin, x0=2.0)
assert abs(Q - (-400.0 * 1e-4 * 50.0)) < 1e-6, Q
# exponential field: q(x) = kappa*A*(300/L)*exp(-x/L)  (since dT/dx = -300/L exp(-x/L))
L = 0.1
Texp = lambda x: 300.0 * np.exp(-x / L)
x0 = 0.05
Qe = m.fourier_heat_conduction(50.0, 2e-3, T_field=Texp, x0=x0)
analytic = 50.0 * 2e-3 * (300.0 / L) * np.exp(-x0 / L)
assert abs(Qe - analytic) / abs(analytic) < 1e-4, (Qe, analytic)
# legacy scalar path still works
assert abs(m.fourier_heat_conduction(10.0, 1.0, dT_dx=5.0) - (-50.0)) < 1e-12
# symbolic field
xs = sp.Symbol('x')
Qsym = m.fourier_heat_conduction(2.0, 1.0, T_field=300 + 7 * xs**2, x0=3.0)
assert abs(Qsym - (-2.0 * 1.0 * (14.0 * 3.0))) < 1e-9, Qsym
print("fourier_heat_conduction OK")

# ---- gravitational_binding_energy_sphere ----
# uniform sphere: choose rho const so total mass = M; compare to 3GM^2/(5R)
G = const.G
R = 1.0e6
rho0 = 3000.0
M = 4.0 / 3.0 * np.pi * R**3 * rho0
U_num = m.gravitational_binding_energy_sphere(M, R, rho_func=lambda r: rho0)
U_closed = 3.0 * G * M**2 / (5.0 * R)
assert abs(U_num - U_closed) / U_closed < 2e-3, (U_num, U_closed)
# legacy closed-form path
assert abs(m.gravitational_binding_energy_sphere(M, R) - U_closed) < 1e-3 * U_closed
# centrally condensed profile (rho ~ 1/r-ish, here rho ~ (1-r/R)) is MORE bound than uniform
rho_cc = lambda r: rho0 * max(1.0 - r / R, 0.0)
# normalize so same total mass for fair comparison
import scipy.integrate as _si
Mcc, _ = _si.quad(lambda r: 4 * np.pi * r**2 * rho_cc(r), 0, R)
scale = M / Mcc
U_cc = m.gravitational_binding_energy_sphere(M, R, rho_func=lambda r: scale * rho_cc(r))
assert U_cc > U_closed, (U_cc, U_closed)   # centrally condensed -> larger binding energy
print("gravitational_binding_energy_sphere OK")

# ---- hamiltons_equations ----
q, p = sp.symbols('q p')
H = p**2 / 2 + 2 * q**2
qd, pd = m.hamiltons_equations(H, q, p, {q: 1, p: 3})
assert abs(qd - 3.0) < 1e-12 and abs(pd - (-4.0)) < 1e-12, (qd, pd)
# free particle: pdot = 0
mm = sp.Symbol('mm', positive=True)
Hf = p**2 / (2 * mm)
qd2, pd2 = m.hamiltons_equations(Hf, q, p, {q: 0.5, p: 2.0, mm: 1.5})
assert abs(pd2) < 1e-12 and abs(qd2 - 2.0 / 1.5) < 1e-12, (qd2, pd2)
# legacy scalar
assert abs(m.hamiltons_equations(7.0) - 7.0) < 1e-12
print("hamiltons_equations OK")

# ---- liouville_phase_space_density ----
q, p, t = sp.symbols('q p t')
k_, m_ = 2.0, 1.0
Hho = p**2 / (2 * m_) + 0.5 * k_ * q**2
rho_E = sp.exp(-Hho)          # function of energy -> conserved
val = m.liouville_phase_space_density(rho_E, Hho, q, p, t, {q: 0.3, p: 0.7})
assert abs(val) < 1e-9, val
# drifting Gaussian under free-particle flow: total derivative cancels to 0
Hfree = p**2 / (2 * m_)
rho_drift = sp.exp(-(q - p * t / m_)**2)
val2 = m.liouville_phase_space_density(rho_drift, Hfree, q, p, t, {q: 0.4, p: 1.1, t: 0.5})
assert abs(val2) < 1e-9, val2
# legacy pass-through
assert abs(m.liouville_phase_space_density(0.42) - 0.42) < 1e-12
print("liouville_phase_space_density OK")

# ---- noether_energy_conservation ----
q, qd = sp.symbols('q qd')
mass, kk = 1.0, 4.0
Lexpr = 0.5 * mass * qd**2 - 0.5 * kk * q**2
H = m.noether_energy_conservation(Lexpr, q_syms=[q], qdot_syms=[qd], subs={q: 0.3, qd: 0.5})
assert abs(H - 0.305) < 1e-9, H
# 2-DOF check: H = sum of kinetic + potential
q1, q2, qd1, qd2 = sp.symbols('q1 q2 qd1 qd2')
L2 = 0.5 * 2.0 * qd1**2 + 0.5 * 3.0 * qd2**2 - (q1**2 + q2**2)
H2 = m.noether_energy_conservation(L2, q_syms=[q1, q2], qdot_syms=[qd1, qd2],
                                   subs={q1: 1.0, q2: 2.0, qd1: 1.0, qd2: 1.0})
# kinetic = 0.5*2*1 + 0.5*3*1 = 2.5 ; potential = 1+4=5 ; H = 2.5+5 = 7.5
assert abs(H2 - 7.5) < 1e-9, H2
# legacy scalar
assert abs(m.noether_energy_conservation(2.0, q_dot=3.0, dL_dqdot=4.0) - (3.0 * 4.0 - 2.0)) < 1e-12
print("noether_energy_conservation OK")

# ---- adiabatic_invariant_harmonic ----
# harmonic: J = E/omega = 3/2 = 1.5
omega = 2.0
Vho = lambda x: 0.5 * 1.0 * omega**2 * x**2
J = m.adiabatic_invariant_harmonic(3.0, V=Vho, m=1.0)
assert abs(J - 1.5) < 1e-3, J
# legacy closed form
assert abs(m.adiabatic_invariant_harmonic(3.0, omega=2.0) - 1.5) < 1e-12
# quartic well V=q^4, E=1, m=1 (no elementary closed form). Turning points q=+/-1.
# J = (1/2pi)*int_{-1}^{1} 2*sqrt(2*(1-q^4)) dq = (2*sqrt(2)/pi)*int_0^1 sqrt(1-q^4) dq
Vq = lambda x: x**4
Jq = m.adiabatic_invariant_harmonic(1.0, V=Vq, m=1.0)
I0 = integrate.quad(lambda q: np.sqrt(1 - q**4), 0, 1)[0]   # ~0.87402
Jq_analytic = (2.0 * np.sqrt(2.0) / np.pi) * I0             # ~0.78689
assert abs(Jq - Jq_analytic) < 1e-3, (Jq, Jq_analytic)
assert abs(Jq - 0.78689) < 1e-3, Jq
print("adiabatic_invariant_harmonic OK", J, Jq)

# ---- pendulum_large_angle_period ----
T90 = m.pendulum_large_angle_period(1.0, 9.81, np.pi / 2)
assert abs(T90 - 2.3686) < 1e-2, T90
# cross-check against scipy.special.ellipk (m = k^2)
from scipy import special as _sp
k = np.sin((np.pi / 2) / 2)
T90_ref = 4.0 * np.sqrt(1.0 / 9.81) * _sp.ellipk(k**2)
assert abs(T90 - T90_ref) < 1e-6, (T90, T90_ref)
# small-angle limit -> series
th = 0.1
Tsmall = m.pendulum_large_angle_period(1.0, 9.81, th)
T0 = 2 * np.pi * np.sqrt(1.0 / 9.81)
Tseries = T0 * (1 + th**2 / 16 + 11 * th**4 / 3072)
assert abs(Tsmall - Tseries) < 1e-5, (Tsmall, Tseries)
print("pendulum_large_angle_period OK", T90)

# ---- most_probable_speed ----
T, mp = 300.0, 4.65e-26
vp = m.most_probable_speed(T, mp)
vp_closed = np.sqrt(2 * const.k * T / mp)
assert abs(vp - vp_closed) / vp_closed < 1e-3, (vp, vp_closed)
assert abs(vp - 421.0) < 5.0, vp
print("most_probable_speed OK", vp)

# ---- rms_speed ----
vr = m.rms_speed(T, mp)
vr_closed = np.sqrt(3 * const.k * T / mp)
assert abs(vr - vr_closed) / vr_closed < 1e-4, (vr, vr_closed)
assert abs(vr - 517.0) < 5.0, vr
# equipartition cross-check: (1/2) m v_rms^2 = (3/2) k_B T
assert abs(0.5 * mp * vr**2 - 1.5 * const.k * T) / (1.5 * const.k * T) < 1e-4
# moment ratio v_p : v_rms = sqrt(2):sqrt(3)
assert abs((vp / vr) - np.sqrt(2.0 / 3.0)) < 2e-3, (vp / vr)
print("rms_speed OK", vr)

print("ALL OK")
