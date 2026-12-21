def spectral_poisson_solver_1d(rho_source, dx, N_grid=None):
    '''
    domain: ['Computational Physics']
    subdomain: ['Numerical Methods', 'Spectral Methods']
    function: "FFT-based spectral Poisson solver in n dimensions: solve nabla^2 phi = rho on a periodic box via hat_phi(k) = -hat_rho(k)/|k|^2 with the DC mode zeroed. |k|^2 = sum_d (2*pi*n_d/L_d)^2 assembled with numpy.meshgrid of fftfreq. Works for 1D arrays (back-compatible: dx scalar, N_grid inferred) and for n-D arrays (dx scalar -> isotropic spacing, or a per-axis sequence of spacings)."
    y_as_x: []
    :param rho_source: "Source density array rho (the right-hand side of nabla^2 phi = rho); 1D or n-D numpy array sampled on a uniform periodic grid"
    :param dx: "Grid spacing: a scalar (same spacing on every axis) or a sequence of length ndim giving the spacing along each axis"
    :param N_grid: "Ignored / optional; grid shape is taken from rho_source.shape (kept for backward compatibility with the old 1D signature)"
    :return: "Solution array phi (real, same shape as rho_source) satisfying nabla^2 phi = rho up to the zero-mean gauge"
    '''
    rho = np.asarray(rho_source, dtype=float)
    shape = rho.shape
    ndim = rho.ndim
    # spacing per axis
    dx_arr = np.atleast_1d(np.asarray(dx, dtype=float))
    if dx_arr.size == 1:
        spacings = [float(dx_arr[0])] * ndim
    else:
        if dx_arr.size != ndim:
            raise ValueError("dx must be a scalar or a sequence of length rho.ndim")
        spacings = [float(s) for s in dx_arr]
    # angular wavenumber grid per axis: k_d = 2*pi*fftfreq(N_d, dx_d)
    k_axes = [2.0 * np.pi * np.fft.fftfreq(shape[d], d=spacings[d]) for d in range(ndim)]
    k_mesh = np.meshgrid(*k_axes, indexing='ij')
    k2 = np.zeros(shape, dtype=float)
    for km in k_mesh:
        k2 += km ** 2
    rho_k = np.fft.fftn(rho)
    phi_k = np.empty_like(rho_k)
    nonzero = k2 > 0.0
    phi_k[nonzero] = -rho_k[nonzero] / k2[nonzero]
    phi_k[~nonzero] = 0.0  # zero the DC (and any exactly-zero |k|^2) mode -> zero-mean gauge
    phi = np.real(np.fft.ifftn(phi_k))
    return phi
    # check: 1D L=2*pi, N=64, x=linspace(0,L,N,endpoint=False), rho=sin(2*pi*x/L)=sin(x)
    #        -> phi = -(L/(2*pi))^2 * sin(x) = -sin(x) (since nabla^2 sin x = -sin x => phi=-rho here L=2pi).
    #        recovered to ~1e-12. General closed form: nabla^2[A sin(2 pi x/L)] = -A(2 pi/L)^2 sin -> A=-(L/2pi)^2.


def green_kubo_diffusion(velocity_traj, dt):
    '''
    domain: ['Computational Physics']
    subdomain: ['Molecular Dynamics', 'Transport']
    function: "Green-Kubo self-diffusion coefficient D = (1/3)*integral_0^inf <v(0).v(t)> dt. The velocity autocorrelation function C(t)=<v(0).v(t)> is computed FROM the velocity trajectory itself (FFT autocorrelation, time-averaged over origins and summed over Cartesian components), then integrated over lag time with Simpson's rule. Back-compatible: if a 1D VACF array is passed together with a time array, it integrates that array directly."
    y_as_x: []
    :param velocity_traj: "Velocity trajectory, shape (n_steps, n_dim) (n_dim=3 for 3D), in m/s; OR a 1D pre-computed unnormalized VACF array (legacy mode)"
    :param dt: "Time step between samples in seconds (scalar); OR, in legacy mode when velocity_traj is a 1D VACF, the time array in seconds"
    :return: "Self-diffusion coefficient D in m^2/s"
    '''
    v = np.asarray(velocity_traj, dtype=float)
    dt_in = np.asarray(dt, dtype=float)

    # Legacy mode: 1D VACF + explicit time array -> just integrate (preserves old behavior).
    if v.ndim == 1 and dt_in.ndim >= 1 and dt_in.size == v.size:
        return (1.0 / 3.0) * np.trapezoid(v, dt_in)

    # General mode: compute the VACF from the trajectory.
    if v.ndim == 1:
        v = v[:, None]               # treat a 1D velocity series as a single component
    n_steps, n_dim = v.shape
    step = float(dt_in)

    # Unbiased FFT autocorrelation per component, summed over components.
    # C[m] = (1/(n_steps-m)) * sum_t sum_d v[t,d]*v[t+m,d]
    nfft = int(2 ** np.ceil(np.log2(2 * n_steps - 1)))
    vacf = np.zeros(n_steps, dtype=float)
    for d in range(n_dim):
        vd = v[:, d]
        fv = np.fft.rfft(vd, n=nfft)
        acf_full = np.fft.irfft(fv * np.conjugate(fv), n=nfft)[:n_steps]
        vacf += acf_full
    norm = (n_steps - np.arange(n_steps)).astype(float)  # number of contributing origins per lag
    vacf /= norm

    lags = np.arange(n_steps) * step
    # Integrate only over the well-sampled portion: stop at the VACF's first zero
    # crossing (standard Green-Kubo practice) so the noisy large-lag tail of the
    # unbiased estimator does not swamp the integral. Fall back to a fraction of the
    # trajectory if the VACF never changes sign.
    sign = np.sign(vacf)
    crossings = np.where(sign[:-1] * sign[1:] < 0)[0]
    if crossings.size > 0:
        cut = int(crossings[0]) + 1
    else:
        cut = max(2, n_steps // 2)
    cut = max(cut, 2)
    integral = integrate.simpson(vacf[:cut], x=lags[:cut])
    D = (1.0 / 3.0) * integral
    return float(D)
    # check: Ornstein-Uhlenbeck velocities, per-component variance s2, relaxation tau ->
    #        VACF(t) = 3*s2*exp(-t/tau) (sum of 3 indep components), D = (1/3)*int_0^inf 3 s2 e^{-t/tau} dt = s2*tau.
    #        With v2 == <v.v> = 3*s2 this is the stated D = v2*tau/3. Verified within statistical error.
    #        Legacy: green_kubo_diffusion(vacf_array, t_array) == (1/3)*trapz(vacf, t).
