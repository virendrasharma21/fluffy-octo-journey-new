import numpy as np
c = const.c; G = const.G
M_sun = 1.98892e30

# ---- radial_free_fall_proper_time ----
r_s = 2*G*M_sun/c**2
r0 = 10*r_s
tau = m.radial_free_fall_proper_time(r0, M_sun, 0.0)
closed = (np.pi/2)*(r0/c)*np.sqrt(r0/r_s)
assert abs(tau - closed)/closed < 1e-5, (tau, closed)
# magnitude for r0=10 r_s, solar: ~4.8945e-4 s
assert abs(tau - 4.89453e-4) < 1e-6, tau
# Released from REST: near r0, constant-accel kinematics give drop = 1/2 a tau^2,
# so tau ~ (r0-r_final)^{1/2}; a 4x larger drop -> 2x proper time.
t_small_a = m.radial_free_fall_proper_time(r0, M_sun, r0 - 1e-3*r0)
t_small_b = m.radial_free_fall_proper_time(r0, M_sun, r0 - 4e-3*r0)
ratio = t_small_b / t_small_a
assert abs(ratio - 2.0) < 0.05, ratio  # (4x drop)^0.5 = 2
# Full-fall time to the singularity scales as r0^{3/2} (Kepler-like): double r0 -> 2^1.5 = 2.828x.
t_r0 = m.radial_free_fall_proper_time(r0, M_sun, 0.0)
t_2r0 = m.radial_free_fall_proper_time(2*r0, M_sun, 0.0)
assert abs(t_2r0/t_r0 - 2.0**1.5) < 1e-4, t_2r0/t_r0

# ---- gr_eddington_finkelstein_r ----
r_ref = 1e4; rr = 2e4
rstar0 = m.gr_eddington_finkelstein_r(r_ref, M_sun, None, r_ref)
assert abs(rstar0) < 1e-6, rstar0
rstar = m.gr_eddington_finkelstein_r(rr, M_sun, None, r_ref)
cf = (rr - r_ref) + r_s*np.log(abs(rr/r_s - 1)/abs(r_ref/r_s - 1))
assert abs(rstar - cf)/abs(cf) < 1e-6, (rstar, cf)
# general f_func: Reissner-Nordstrom-like lapse still integrable
def f_rn(rp): return 1 - r_s/rp + (0.3*r_s)**2/rp**2
rstar_rn = m.gr_eddington_finkelstein_r(rr, M_sun, f_rn, r_ref)
assert rstar_rn > 0

# ---- gr_circular_velocity ----
def g_tt(r): return -(1 - r_s/r)
def g_pp(r): return r**2
r_orb = 1e7
v = m.gr_circular_velocity(g_tt, g_pp, r_orb)
v_expected = np.sqrt(G*M_sun/(r_orb - r_s))/c
assert abs(v - v_expected)/v_expected < 1e-4, (v, v_expected)
assert 0 < v < 1

# ---- gr_bssn_conformal_connection ----
def gflat(x,y,z): return np.eye(3)
Gam0 = m.gr_bssn_conformal_connection(gflat, {'x':1.0,'y':2.0,'z':3.0})
assert np.allclose(Gam0, 0.0, atol=1e-6), Gam0
def glin(x,y,z):
    g = np.eye(3); g[0,0] = 1 + 0.1*x; return g
Gam1 = m.gr_bssn_conformal_connection(glin, {'x':0.5,'y':0.0,'z':0.0})
assert abs(Gam1[0] - (-0.1)) < 1e-6, Gam1
assert abs(Gam1[1]) < 1e-6 and abs(Gam1[2]) < 1e-6
print("groupA asserts passed")
