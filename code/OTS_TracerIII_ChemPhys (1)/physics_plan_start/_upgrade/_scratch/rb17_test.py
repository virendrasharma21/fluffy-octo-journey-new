# ---- 1. med_dose_rate_effect_factor : Lea-Catcheside G via real double integral ----
# Constant rate r=1 over T=1, mu=1 -> closed form G = 2(muT-1+e^-muT)/(muT)^2 = 2 e^-1.
G = med_dose_rate_effect_factor(lambda t: 1.0, 1.0, 1.0)
G_closed = 2.0 * (1.0 - 1.0 + math.exp(-1.0)) / 1.0**2
assert abs(G - 0.735759) < 1e-4, G
assert abs(G - G_closed) < 1e-6, (G, G_closed)
# A bare float should be accepted as a constant-rate profile and match the callable.
assert abs(med_dose_rate_effect_factor(2.0, 1.0, 1.0) - G) < 1e-6
# Acute limit mu*T -> 0 gives G -> 1.
assert abs(med_dose_rate_effect_factor(lambda t: 1.0, 1.0, 1e-12) - 1.0) < 1e-6
# General profile vs closed form for an arbitrary mu*T (mu=0.5, T=4): closed form holds for const rate.
muT = 2.0
Gc = 2.0 * (muT - 1.0 + math.exp(-muT)) / muT**2
assert abs(med_dose_rate_effect_factor(lambda t: 3.7, 4.0, 0.5) - Gc) < 1e-4

# ---- 2. highland_multiple_scattering : beta factor restored ----
LX = 0.01
th_rel = highland_multiple_scattering(310.3, LX * 1.0, 1.0, m_MeV=938.0)   # 50 MeV proton
th_ur = highland_multiple_scattering(310.3, LX * 1.0, 1.0, m_MeV=0.0)      # beta=1
ratio = th_rel / th_ur
beta = 310.3 / math.sqrt(310.3**2 + 938.0**2)
assert abs(beta - 0.31407) < 1e-4, beta
# beta<1 increases the angle ~ 1/beta (with a small ln correction) -> ~3.2-3.5x.
assert 3.0 < ratio < 3.6, ratio
assert abs(ratio / (1.0 / beta) - 1.0) < 0.15, ratio
# m->0 reproduces the beta=1 branch (default arg).
assert abs(highland_multiple_scattering(310.3, LX, 1.0) - th_ur) < 1e-12

# ---- 3. let_from_stopping_power : restricted LET integral ----
# Rutherford-like dsigma/dW = 1/W^2 -> int W*dsigma/dW = ln(Delta/W_min).
L = let_from_stopping_power(lambda W: 1.0 / W**2, 1.0, 1.0, 100.0)
assert abs(L - math.log(100.0)) < 1e-6, L
# Delta -> larger grows logarithmically.
L2 = let_from_stopping_power(lambda W: 1.0 / W**2, 1.0, 1.0, 1000.0)
assert abs(L2 - math.log(1000.0)) < 1e-6, L2
# Electron density scales the result linearly.
assert abs(let_from_stopping_power(lambda W: 1.0 / W**2, 5.0, 1.0, 100.0) - 5.0 * math.log(100.0)) < 1e-6
assert L2 > L  # bigger cutoff -> more energy retained locally

# ---- 4. med_dose_volume_histogram : clinical DVH metrics ----
uni = np.full(1000, 60.0)
mu = med_dose_volume_histogram(uni, D_levels=(95.0,), V_levels=(20.0, 70.0))
assert abs(mu['D95'] - 60.0) < 1e-9, mu
assert abs(mu['V20'] - 1.0) < 1e-9, mu
assert abs(mu['V70'] - 0.0) < 1e-9, mu
ramp = np.linspace(0.0, 100.0, 1001)
mr = med_dose_volume_histogram(ramp, D_levels=(50.0,), V_levels=())
assert abs(mr['D50'] - 50.0) < 1.0, mr

# ---- 5. med_wedge_angle_from_profile : angle from lateral gradient ----
# Linear profile dropping 30% over w=20 at depth 17.863 cm -> 15 deg wedge.
w = 20.0
prof = lambda x: 100.0 * (1.0 - 0.015 * x)   # slope -1.5 -> |dD/dx|/D_mid = 0.015
ang = med_wedge_angle_from_profile(prof, w, 17.863)
assert abs(ang - 15.0) < 0.05, ang
# Flat profile -> 0 deg.
assert abs(med_wedge_angle_from_profile(lambda x: 70.0, w, 17.863)) < 1e-9
# Array input supported and steeper gradient -> larger angle.
ang_arr = med_wedge_angle_from_profile(np.array([prof(x) for x in np.linspace(-10, 10, 51)]), w, 17.863)
assert abs(ang_arr - 15.0) < 0.1, ang_arr

print("all checks ok")
