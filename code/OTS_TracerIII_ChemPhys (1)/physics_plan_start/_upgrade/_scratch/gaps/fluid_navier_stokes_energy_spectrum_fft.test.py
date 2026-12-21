import numpy as np

res = fluid_navier_stokes_energy_spectrum_fft()
k = np.array(res["k"]); E = np.array(res["E_k"])
assert len(k) == len(E) and len(k) == 24, len(k)        # N/2 = 24 shells
assert np.all(E > 0)
# HARD check 1: Parseval / FFT energy conservation (physical == spectral KE)
kep, kes = res["KE_physical"], res["KE_spectral"]
assert abs(kep - kes) <= 1e-9 * max(1.0, abs(kep)), (kep, kes)
# HARD check 2: incompressible nonlinear transfer conserves energy -> sum_k T(k) ~ 0
assert abs(res["transfer_sum"]) < 1e-4 * kep, (res["transfer_sum"], kep)
# spectrum slope in the inertial-ish range near -5/3 (loose band: discrete shells bias it)
assert -2.1 < res["fitted_slope"] < -1.2, res["fitted_slope"]
# flux array shape consistent
assert len(res["flux_Pi"]) == len(k)
print("ns_energy_spectrum_fft OK slope=%.3f Parseval_relerr=%.2e Tsum=%.2e"
      % (res["fitted_slope"], abs(kep - kes) / kep, res["transfer_sum"]))
