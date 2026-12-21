import importlib.util as u, math
import numpy as np, sympy as sp
from scipy import integrate
P=r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py"
s=u.spec_from_file_location('m',P); m=u.module_from_spec(s); s.loader.exec_module(m)
hbar=m.hbar; c=m.c; G=m.G

def hawk(M_init, t, n_species=1.0):
    alpha = hbar * c**4 / (15360 * np.pi * G**2)
    if t <= 0:
        return float(M_init)
    # Integrate the physical mass-loss ODE dM/dt = -alpha*n*f(M)/M^2 (f(M)=1 here) with
    # solve_ivp + terminal event at M=0. Near M->0 the rate diverges, so cap the integration
    # span at the single-species analytic lifetime and let the event stop it.
    f_grey = lambda M: 1.0                            # greybody factor (1 = std single species)
    # lifetime where M -> 0 for this loss rate; beyond it the hole has fully evaporated.
    t_life = M_init**3 / (3.0 * alpha * n_species)
    if t >= t_life:
        return 0.0

    def dMdt(_t, y):
        Mc = y[0]
        if Mc <= 0.0:
            return [0.0]
        return [-alpha * n_species * f_grey(Mc) / Mc**2]

    sol = integrate.solve_ivp(dMdt, (0.0, float(t)), [float(M_init)],
                              method='LSODA', rtol=1e-11, atol=1e-3,
                              max_step=float(t) / 50.0)
    M_end = float(sol.y[0, -1])
    return M_end if M_end > 0.0 else 0.0

# tests
M0=1e12; t=1e9
alpha=hbar*c**4/(15360*math.pi*G**2)
closed=(M0**3-3*alpha*t)**(1/3)
print('t=1e9', hawk(M0,t), 'closed', closed, 'rel', abs(hawk(M0,t)-closed)/closed)
te=m.black_hole_evaporation_time(M0)
print('2*t_evap', hawk(M0,2*te))
print('0.999 t_evap', hawk(M0,0.999*te), 'closed', (M0**3-3*alpha*0.999*te)**(1/3))
print('0.5 t_evap', hawk(M0,0.5*te), 'closed', (M0**3-3*alpha*0.5*te)**(1/3))
print('n=2 t=1e9', hawk(M0,t,2.0), '< g1?', hawk(M0,t,2.0)<hawk(M0,t,1.0))
