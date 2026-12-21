import numpy as np
H0 = 2.2e-18  # ~ Hubble constant in 1/s

# ---- Matter domination: a(t)/a0 = (t/t0)^(2/3) ----
t0 = (2.0/3.0)/H0  # so a propto t^(2/3) with a(0)=0
for frac in [0.5, 1.5, 2.0, 5.0]:
    t = frac*t0
    a = m.flrw_metric_scale_factor_matter(t, H0, Omega_m=1.0, a0=1.0, t0=t0)
    expected = (t/t0)**(2.0/3.0)
    assert abs(a - expected)/expected < 1e-5, (frac, a, expected)

# default t0 path (t0 auto = (2/3)/H0) reproduces the same
a_def = m.flrw_metric_scale_factor_matter(2.0*t0, H0, Omega_m=1.0)
assert abs(a_def - 2.0**(2.0/3.0))/2.0**(2.0/3.0) < 1e-5, a_def

# ---- de Sitter (Omega_L=1): a = a0 * exp(H0 (t-t0)) ----
t0d = 1.0/H0
for dt in [0.3/H0, 1.0/H0]:
    t = t0d + dt
    a = m.flrw_metric_scale_factor_matter(t, H0, Omega_m=0.0, Omega_L=1.0, a0=1.0, t0=t0d)
    expected = np.exp(H0*(t - t0d))
    assert abs(a - expected)/expected < 1e-5, (dt, a, expected)

# ---- Radiation (Omega_r=1): a propto t^(1/2), with a(0)=0 => H0=1/(2 t0) ----
t0r = 1.0/(2.0*H0)  # H = adot/a = 1/(2t) so H0 = 1/(2 t0r)
for frac in [0.5, 2.0, 4.0]:
    t = frac*t0r
    a = m.flrw_metric_scale_factor_matter(t, H0, Omega_m=0.0, Omega_r=1.0, a0=1.0, t0=t0r)
    expected = (t/t0r)**0.5
    assert abs(a - expected)/expected < 1e-5, (frac, a, expected)

# ---- Mixed LambdaCDM-like: monotonically increasing, finite ----
a_mix = m.flrw_metric_scale_factor_matter(1.2*t0, H0, Omega_m=0.3, Omega_L=0.7, a0=1.0, t0=t0)
assert a_mix > 1.0 and np.isfinite(a_mix), a_mix
print("flrw asserts passed")
