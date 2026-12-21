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

nfft = int(2 ** np.ceil(np.log2(2 * n_steps - 1)))
vacf = np.zeros(n_steps, dtype=float)
for d in range(3):
    vd = v[:, d]
    fv = np.fft.rfft(vd, n=nfft)
    acf_full = np.fft.irfft(fv * np.conjugate(fv), n=nfft)[:n_steps]
    vacf += acf_full
norm = (n_steps - np.arange(n_steps)).astype(float)
vacf /= norm
lags = np.arange(n_steps) * dt

# Strategy A: integrate up to first zero crossing of the VACF
sign = np.sign(vacf)
cross = np.where(sign[:-1] * sign[1:] < 0)[0]
if cross.size > 0:
    cut = int(cross[0]) + 1
else:
    cut = n_steps
print("first zero-crossing index:", cut, " lag:", lags[cut-1])
I_A = integrate.simpson(vacf[:cut], x=lags[:cut])
print("Strategy A (first zero-crossing) D =", I_A / 3.0, " expect ~1.0")

# robustness: try several seeds
for seed in [1, 2, 3, 7, 99]:
    rng2 = np.random.default_rng(seed)
    v2 = np.zeros((n_steps, 3))
    v2[0] = rng2.normal(0.0, np.sqrt(s2), size=3)
    xi2 = rng2.normal(0.0, 1.0, size=(n_steps, 3))
    for t in range(1, n_steps):
        v2[t] = a * v2[t - 1] + noise_amp * xi2[t]
    vacf2 = np.zeros(n_steps)
    for d in range(3):
        vd = v2[:, d]
        fv = np.fft.rfft(vd, n=nfft)
        acf_full = np.fft.irfft(fv * np.conjugate(fv), n=nfft)[:n_steps]
        vacf2 += acf_full
    vacf2 /= norm
    sgn = np.sign(vacf2)
    cr = np.where(sgn[:-1] * sgn[1:] < 0)[0]
    cut2 = int(cr[0]) + 1 if cr.size > 0 else n_steps
    D2 = integrate.simpson(vacf2[:cut2], x=lags[:cut2]) / 3.0
    print(f"seed {seed}: cut_lag={lags[cut2-1]:.3f}  D={D2:.4f}")
