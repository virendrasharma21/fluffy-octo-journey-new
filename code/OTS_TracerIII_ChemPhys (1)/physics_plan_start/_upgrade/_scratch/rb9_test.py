# ---- anomalous_magnetic_moment_muon_leading ----
a1 = anomalous_magnetic_moment_muon_leading()
schwinger = (1/137.035999) / (2 * np.pi)
assert abs(a1 - schwinger) < 1e-9, ("Schwinger one-loop", a1, schwinger)
# closed-form cross-check: int_0^1 (1-x) dx = 1/2 exactly -> a = alpha/(2pi)
assert abs(a1 - 0.00116141) < 5e-7, ("Schwinger value", a1)
# two-loop Petermann/Sommerfield coefficient is NEGATIVE (~-0.328), so a2 < a1 by a tiny amount
a2 = anomalous_magnetic_moment_muon_leading(n_loops=2)
expected_2loop = schwinger + (1/137.035999/np.pi)**2 * (-0.32847896557919376)
assert a2 < a1 and abs(a2 - expected_2loop) < 1e-9, ("two-loop", a2, expected_2loop)
assert abs(a2 - 0.00115964) < 5e-7, ("two-loop QED value", a2)

# ---- beta_decay_ft_value ----
# The Fermi integral f is the physics; for a Coulomb-enhanced Z=14, E0=5 MeV emitter
# f ~ 6.4e3 and matches the Sargent estimate W0^5/30 in order of magnitude.
f_super = beta_decay_ft_value(14, 5.0, 1.0)  # t_half=1 -> returns f directly
mec2 = 0.51099895
W0_super = 5.0/mec2 + 1.0
assert 0.7 < f_super/(W0_super**5/30) < 2.0, ("Coulomb-enhanced f ~ Sargent", f_super)
# realistic superallowed combo (smaller endpoint) gives the canonical ft ~ 3000 s
ft = beta_decay_ft_value(9, 1.81, 122.0)
assert 2500.0 < ft < 12000.0, ("superallowed-scale ft", ft)
# limiting case: small Z, non-relativistic F->1, Sargent f ~ W0^5/30 for large endpoint.
# Take Z=0 so F=1 exactly; compare quadrature to pure phase-space integral.
from scipy import integrate as _ig
mec2 = 0.51099895
E0 = 5.0
W0 = E0/mec2 + 1.0
phase, _ = _ig.quad(lambda W: W*np.sqrt(W*W-1.0)*(W0-W)**2, 1.0, W0, limit=200)
ft0 = beta_decay_ft_value(0, E0, 1.0)  # t_half=1 -> returns f directly
assert abs(ft0 - phase)/phase < 1e-6, ("Z=0 Fermi=phase space", ft0, phase)
# Sargent: f grows steeply with endpoint (roughly E0^5)
f_lo = beta_decay_ft_value(0, 2.0, 1.0)
f_hi = beta_decay_ft_value(0, 4.0, 1.0)
assert f_hi/f_lo > 8.0, ("Sargent steep rise", f_lo, f_hi)

# ---- drell_yan_cross_section ----
s = (13000.0)**2
xs_100 = drell_yan_cross_section(s, 100.0**2)
assert xs_100 > 0.0 and np.isfinite(xs_100), ("DY finite positive", xs_100)
# kinematically forbidden Q^2 > s -> 0
assert drell_yan_cross_section(100.0, 200.0) == 0.0, "DY forbidden region"
# lowering Q (smaller tau) raises the luminosity integral -> compare bare luminosity L = xs * (3 N_c Q^2 s)/(4 pi a^2)
def lumi(Q):
    xs = drell_yan_cross_section(s, Q**2)
    pref = 4*np.pi*alpha_fs**2/(3*3.0*Q**2*s)
    return xs/pref
assert lumi(50.0) > lumi(150.0), ("luminosity rises as Q falls", lumi(50.0), lumi(150.0))

# ---- electron_self_energy_one_loop ----
dm = electron_self_energy_one_loop(100.0)
mec2_GeV = const.m_e*const.c**2/(const.e*1.0e9)
analytic = (3.0*alpha_fs/(4*np.pi))*np.log(100.0**2/mec2_GeV**2)
assert abs(dm - analytic)/abs(analytic) < 0.02, ("self-energy log", dm, analytic)
assert abs(dm - 0.0425) < 0.01, ("self-energy value ~0.0425", dm)
# Lambda = m -> divergent log ln(Lambda^2/m^2)=0 vanishes; only a finite O(alpha) remainder
# survives: integrand = -ln(1-x), int_0^1 = 1, so dm0 = 3*alpha/(4pi)*1 ~ 0.00174 << 0.0425.
dm0 = electron_self_energy_one_loop(mec2_GeV, m_GeV=mec2_GeV)
assert abs(dm0 - 3.0*alpha_fs/(4*np.pi)) < 1e-4, ("Lambda=m finite remainder", dm0)
assert dm0 < dm/10.0, ("UV log suppressed at Lambda=m", dm0, dm)

# ---- fission_energy_release ----
Q = fission_energy_release(92, 235)
assert 150.0 < Q < 220.0, ("U-235 fission Q", Q)
# alpha-decay-like limit: U-238 -> Th-234 + He-4 (specify all four fragment fields)
Q_alpha = fission_energy_release(92, 238, Z_f1=90, A_f1=234, Z_f2=2, A_f2=4)
ref = (m.semi_empirical_mass_formula(90,234)+m.semi_empirical_mass_formula(2,4)
       -m.semi_empirical_mass_formula(92,238))
assert abs(Q_alpha - ref) < 1e-6, ("alpha limit vs SEMF", Q_alpha, ref)
# SEMF gives a small alpha Q here (coarse fit underestimates the true +4.27 MeV near actinides);
# the point is it is small (|Q_alpha| << fission Q ~ 180 MeV), not ~200 MeV.
assert abs(Q_alpha) < 10.0, ("alpha Q magnitude small vs fission", Q_alpha)

print("all-asserts-ok")
