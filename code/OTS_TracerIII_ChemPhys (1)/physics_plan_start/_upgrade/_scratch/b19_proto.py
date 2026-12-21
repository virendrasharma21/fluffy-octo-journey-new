"""Prototype the Blasius solve + integral ratios + Fanno + Thwaites to nail constants."""
import numpy as np
from scipy import integrate, optimize


def blasius_profile(eta_max=10.0, n=2001):
    """Solve f''' + 0.5 f f'' = 0, f(0)=0, f'(0)=0, f'(inf)=1 by shooting on f''(0)."""
    def rhs(eta, y):
        f, fp, fpp = y
        return [fp, fpp, -0.5 * f * fpp]

    def shoot(s):
        sol = integrate.solve_ivp(rhs, [0.0, eta_max], [0.0, 0.0, s],
                                  rtol=1e-10, atol=1e-12, dense_output=True)
        return sol.y[1, -1] - 1.0  # f'(eta_max) - 1

    s = optimize.brentq(shoot, 0.1, 1.0, xtol=1e-12)
    sol = integrate.solve_ivp(rhs, [0.0, eta_max], [0.0, 0.0, s],
                              rtol=1e-10, atol=1e-12, dense_output=True)
    return sol, s


sol, s = blasius_profile()
print("f''(0) =", s, "(expect ~0.33206)")

# u/U = f'(eta). displacement-thickness const = int_0^inf (1 - f') deta = eta_edge - f(eta_edge)
eta_edge = 8.0
fp_edge = sol.sol(eta_edge)[1]
f_edge = sol.sol(eta_edge)[0]
disp_const = eta_edge - f_edge   # since int(1-f')=eta - f
print("displacement const (eta - f) =", disp_const, "(expect ~1.7208)")

# momentum const = int_0^inf f'(1-f') deta
fp = lambda e: sol.sol(e)[1]
mom_const, _ = integrate.quad(lambda e: fp(e) * (1 - fp(e)), 0, eta_edge, limit=200)
print("momentum const =", mom_const, "(expect ~0.664)")

# delta defined at eta=5 (where u/U~0.99). Ratios relative to delta:
# delta* / x = 1.7208/sqrt(Re), delta/x = 5.0/sqrt(Re) (eta_99~5.0)
# so delta*/delta = 1.7208/5.0:
print("delta*/delta =", disp_const / 5.0, "(expect ~0.344)")
print("theta/delta  =", mom_const / 5.0, "(expect ~0.133)")
print("H = delta*/theta =", disp_const / mom_const, "(expect ~2.59)")

# linear profile u/U = y/delta: delta* = int_0^delta (1 - y/delta) dy = delta/2
lin = lambda y: y  # over [0,1] with delta=1, U=1
dstar_lin, _ = integrate.quad(lambda y: 1 - lin(y), 0, 1)
theta_lin, _ = integrate.quad(lambda y: lin(y) * (1 - lin(y)), 0, 1)
print("linear delta* =", dstar_lin, "(expect 0.5)  theta =", theta_lin, "(expect 1/6=0.1667)")

# ---- Fanno ----
def fanno_integrand(M, gamma):
    return (1 - M**2) / (gamma * M**4 * (1 + 0.5 * (gamma - 1) * M**2)) * 2.0

def fanno_closed(M, gamma=1.4):
    return (1 - M**2) / (gamma * M**2) + (gamma + 1) / (2 * gamma) * np.log(
        (gamma + 1) * M**2 / (2 + (gamma - 1) * M**2))

for M in [0.5, 2.0, 0.3]:
    val, _ = integrate.quad(fanno_integrand, M, 1.0, args=(1.4,))
    val = -val if M > 1 else val  # quad from M to 1; for M>1 limits reversed give neg of [1,M]
    # actually integral_M^1 with M>1 is negative of integral_1^M; the Fanno function is positive.
    print(f"Fanno M={M}: integral={val:.6f}  closed={fanno_closed(M):.6f}")

# ---- Thwaites / Howarth separation: U_e = U0(1 - x/L), separation x/L ~ 0.12 ----
U0, L, nu = 1.0, 1.0, 1.0
Ue = lambda x: U0 * (1 - x / L)
def theta2_rhs(x, th2):
    # Thwaites: d(theta^2)/dx = 0.45 nu / U_e^6 * U_e^5 ... use the standard integral form instead
    return 0.45 * nu / Ue(x) - 6 * th2 / Ue(x) * _dUe(x)
def _dUe(x, h=1e-7):
    return (Ue(x + h) - Ue(x - h)) / (2 * h)
# Thwaites closed integral: theta^2 = 0.45 nu / U_e^6 * int_0^x U_e^5 dx'
def theta2_thwaites(x):
    integ, _ = integrate.quad(lambda xp: Ue(xp)**5, 0, x)
    return 0.45 * nu / Ue(x)**6 * integ
def lam(x):
    return theta2_thwaites(x) / nu * _dUe(x)
# separation when lambda = -0.09
def sep_eq(x):
    return lam(x) + 0.09
xs = optimize.brentq(sep_eq, 0.01, 0.99 * L, xtol=1e-10)
print("Howarth separation x/L =", xs, "(expect ~0.12)")
print("lambda at sep =", lam(xs))
