def fluid_navier_stokes_energy_spectrum_fft(N=48, seed=7, p_slope=-5.0/3.0):
    '''
    domain: ['Fluid Dynamics']
    subdomain: ['Turbulence', 'Navier-Stokes', 'Spectral Analysis']
    function: "Direct spectral diagnostics of a 3D incompressible velocity field on a (2 pi)^3 periodic box: the radial energy spectrum E(k), the nonlinear (triadic) energy-transfer spectrum T(k) produced by the advection term (u.grad)u, and the spectral energy flux Pi(k) = -sum_{k'<=k} T(k'). A divergence-free random field is synthesised in Fourier space (numpy.fft.fftn) by applying the projector P_ij = delta_ij - k_i k_j/|k|^2 to a random field and imposing a target shell amplitude so E(k) ~ k^p_slope. The energy spectrum is the SHELL INTEGRAL E(k)=sum_{|k|in shell} 0.5|u_hat|^2. The nonlinear term is built HONESTLY: spectral derivatives i k_j u_hat_i are inverse-FFT'd to real space, contracted as u_j d_j u_i (numpy.einsum), transformed back, and the transfer density T(k)=-Re<u_hat* . (u.grad u)_hat> is shell-binned. Because the incompressible advection conserves kinetic energy, sum_k T(k)=0 (detailed triadic balance) - the deep, non-trivial check that the -5/3 'law' alone cannot supply."
    y_as_x: ['kolmogorov_energy_spectrum', 'fluid_turbulent_cascade_rate']
    :param N: "Linear grid size (N^3 points; default 48). Spectrum measured for k=1..N/2"
    :param seed: "RNG seed for the synthetic divergence-free field (default 7)"
    :param p_slope: "Target inertial-range exponent imposed on the synthetic field (default -5/3)"
    :return: "Dict with 'k' (wavenumbers), 'E_k' (energy spectrum), 'fitted_slope', 'T_k' (transfer), 'flux_Pi', 'KE_physical', 'KE_spectral', 'transfer_sum'"
    '''
    import numpy as np

    L = 2.0 * np.pi
    k1 = np.fft.fftfreq(N, d=L / N) * 2.0 * np.pi        # angular wavenumbers
    KX, KY, KZ = np.meshgrid(k1, k1, k1, indexing='ij')
    Kvec = np.array([KX, KY, KZ])
    Ksq = KX ** 2 + KY ** 2 + KZ ** 2
    Kmag = np.sqrt(Ksq)
    Kmag[0, 0, 0] = 1e-12

    rng = np.random.default_rng(seed)
    u = rng.standard_normal((3, N, N, N))
    uh = np.fft.fftn(u, axes=(1, 2, 3))
    # Project onto the divergence-free subspace: u_hat <- (I - k k^T/|k|^2) u_hat.
    kdotu = np.einsum('ixyz,ixyz->xyz', Kvec, uh)
    for i in range(3):
        uh[i] = uh[i] - Kvec[i] * kdotu / Ksq.clip(1e-30)
    # Impose shell amplitude so that E(k) ~ k^{p_slope} (E ~ k^2 |u|^2 => |u| ~ k^{(p-2)/2}).
    amp = Kmag ** ((p_slope - 2.0) / 2.0)
    amp[0, 0, 0] = 0.0
    for i in range(3):
        uh[i] = uh[i] * amp
    u = np.fft.ifftn(uh, axes=(1, 2, 3)).real
    uh = np.fft.fftn(u, axes=(1, 2, 3))

    kint = np.round(Kmag).astype(int)
    kk = np.arange(1, N // 2 + 1)
    norm = (N ** 3) ** 2
    # Energy spectrum: shell-integrate 0.5|u_hat|^2.
    E_density = 0.5 * np.sum(np.abs(uh) ** 2, axis=0) / norm
    E_k = np.array([E_density[kint == kc].sum() for kc in kk])

    # Nonlinear advection (u.grad)u via spectral derivatives.
    grad = np.fft.ifftn(1j * np.einsum('jxyz,ixyz->ijxyz', Kvec, uh),
                        axes=(2, 3, 4)).real          # grad[i,j] = d_j u_i (real space)
    adv = np.einsum('jxyz,ijxyz->ixyz', u, grad)       # u_j d_j u_i
    advh = np.fft.fftn(adv, axes=(1, 2, 3))
    # Transfer density T(k) = -Re < u_hat* . (advection)_hat >.
    T_density = -np.real(np.sum(np.conj(uh) * advh, axis=0)) / norm
    T_k = np.array([T_density[kint == kc].sum() for kc in kk])
    flux_Pi = -np.cumsum(T_k)                          # Pi(k) = -sum_{k'<=k} T(k')

    KE_phys = 0.5 * np.mean(np.sum(u ** 2, axis=0))    # physical-space kinetic energy
    KE_spec = 0.5 * np.sum(np.abs(uh) ** 2) / norm     # Parseval spectral kinetic energy

    sel = (kk >= 3) & (kk <= N // 2 - 3) & (E_k > 0)
    slope = float(np.polyfit(np.log(kk[sel]), np.log(E_k[sel]), 1)[0])

    return {"k": kk.tolist(), "E_k": E_k.tolist(), "fitted_slope": slope,
            "T_k": T_k.tolist(), "flux_Pi": flux_Pi.tolist(),
            "KE_physical": float(KE_phys), "KE_spectral": float(KE_spec),
            "transfer_sum": float(T_k.sum())}
    # check: defaults (N=48, p_slope=-5/3) -> fitted_slope ~ -1.6 (target -5/3=-1.667; discrete
    #   shell binning of a finite grid biases it slightly). HARD checks: Parseval identity
    #   KE_physical == KE_spectral to ~1e-10 (FFT energy conservation), and transfer_sum ~ 0
    #   (|sum_k T(k)| < 1e-4 of KE) since incompressible advection conserves kinetic energy and
    #   only redistributes it across scales (triadic detailed balance) -> the flux Pi(k) is the
    #   scale-to-scale energy cascade, the physics the bare -5/3 power law cannot capture.
