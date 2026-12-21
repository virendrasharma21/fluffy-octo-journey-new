rng = np.random.default_rng(12345)
tau = 0.5
s2 = 2.0
dt = 0.01
n_steps = 400000
a = np.exp(-dt / tau)
noise_amp = np.sqrt(s2 * (1.0 - a ** 2))
v = np.zeros((n_steps, 3))
v[0] = rng.normal(0.0, np.sqrt(s2), size=3)
xi = rng.normal(0.0, 1.0, size=(n_steps, 3))
for t in range(1, n_steps):
    v[t] = a * v[t - 1] + noise_amp * xi[t]

# reproduce the VACF computation
nfft = int(2 ** np.ceil(np.log2(2 * n_steps - 1)))
vacf = np.zeros(n_steps, dtype=float)
for d in range(3):
    vd = v[:, d]
    fv = np.fft.rfft(vd, n=nfft)
    acf_full = np.fft.irfft(fv * np.conjugate(fv), n=nfft)[:n_steps]
    vacf += acf_full
norm = (n_steps - np.arange(n_steps)).astype(float)
vacf /= norm

print("vacf[0] (should be ~3*s2=6):", vacf[0])
print("vacf[50] (t=0.5=tau, should be ~6*exp(-1)=2.207):", vacf[50])
print("vacf[250] (t=2.5=5tau, ~6*exp(-5)=0.040):", vacf[250])
lags = np.arange(n_steps) * dt
print("max lag:", lags[-1])
# tail behaviour
print("vacf[-1] (last, should be ~0 but unbiased noisy):", vacf[-1])
print("vacf[-10:]:", vacf[-10:])
# full integral
I_full = integrate.simpson(vacf, x=lags)
print("full integral/3 =", I_full / 3.0)
# integral only up to 20*tau
cut = int(20 * tau / dt)
I_cut = integrate.simpson(vacf[:cut], x=lags[:cut])
print("integral to 20 tau /3 =", I_cut / 3.0, " (expect ~1.0)")
# biased estimator (divide by n_steps) instead
vacf_b = np.zeros(n_steps)
for d in range(3):
    vd = v[:, d]
    fv = np.fft.rfft(vd, n=nfft)
    acf_full = np.fft.irfft(fv * np.conjugate(fv), n=nfft)[:n_steps]
    vacf_b += acf_full
vacf_b /= n_steps
I_b = integrate.simpson(vacf_b, x=lags)
print("biased full integral/3 =", I_b / 3.0)
print("biased vacf[0]:", vacf_b[0], " vacf[-1]:", vacf_b[-1])
