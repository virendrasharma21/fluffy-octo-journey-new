def rayleigh_wave_velocity(v_s, v_p):
    '''
    domain: ['Other Physics']
    subdomain: ['Continuum Mechanics', 'Wave Propagation']
    function: "Rayleigh wave velocity (approximate): v_R ≈ v_s * (0.862 + 1.14*nu)/(1 + nu) where nu from v_p/v_s"
    y_as_x: []
    :param v_s: "Shear wave velocity in m/s"
    :param v_p: "Compressional wave velocity in m/s"
    :return: "Rayleigh wave velocity in m/s"
    '''
    import numpy as np
    # Rayleigh wave: root of the secular equation (2 - xi^2)^2 = 4*sqrt(1-xi^2)*sqrt(1-kappa*xi^2)
    # with xi = v_R/v_s and kappa = (v_s/v_p)^2 = (1-2nu)/(2(1-nu)).  Squaring the secular
    # equation yields a cubic in eta = xi^2: eta^3 - 8 eta^2 + (24 - 16 kappa) eta + 16(kappa-1)=0.
    # The physically admissible Rayleigh root has 0 < eta < 1 and satisfies the UN-squared
    # equation (squaring introduces a spurious root).  We root-find rather than use a curve fit.
    kappa = (v_s / v_p) ** 2
    coeffs = [1.0, -8.0, 24.0 - 16.0 * kappa, 16.0 * (kappa - 1.0)]
    roots = np.roots(coeffs)
    candidates = []
    for rt in roots:
        if abs(rt.imag) < 1e-9:
            eta = float(rt.real)
            if 0.0 < eta < 1.0:
                # verify the original (un-squared) secular equation to reject the spurious root
                xi2 = eta
                lhs = (2.0 - xi2) ** 2
                rhs = 4.0 * np.sqrt(max(1.0 - xi2, 0.0)) * np.sqrt(max(1.0 - kappa * xi2, 0.0))
                candidates.append((abs(lhs - rhs), eta))
    if not candidates:
        raise ValueError("No physical Rayleigh root found for given velocities")
    candidates.sort()
    eta = candidates[0][1]
    return v_s * np.sqrt(eta)
    # check: v_s=3000, v_p=sqrt(3)*3000 (Poisson solid nu=0.25, kappa=1/3) -> eta=0.8453,
    #   v_R/v_s = 0.9194 -> v_R ~ 2758 m/s.  Cross-check empirical (0.862+1.14*0.25)/1.25=0.9176
    #   (Bergmann fit, agrees to ~0.2%).  nu->0.5 (kappa->0): eta->0.9126 -> v_R/v_s -> 0.9553.


def polymer_end_to_end_dna(N_bp, b_rise=0.34e-9, l_p=50e-9):
    '''
    domain: ['Other Physics']
    subdomain: ['Biophysics', 'DNA']
    function: "DNA end-to-end: <R^2> = 2*l_p*L*(1-(l_p/L)*(1-exp(-L/l_p))) where L = N*b"
    y_as_x: []
    :param N_bp: "Number of base pairs"
    :param b_rise: "Rise per bp in metres (0.34 nm)"
    :param l_p: "Persistence length in metres (50 nm)"
    :return: "RMS end-to-end distance in metres"
    '''
    import numpy as np
    from scipy import integrate
    # Worm-like chain: <R^2> = int_0^L int_0^L <t(s).t(s')> ds ds' with <t(s).t(s')>=exp(-|s-s'|/l_p)
    # (t are UNIT tangents, so the correlator is dimensionless).  Reducing the double integral with
    # the change of variable u=s'-s and symmetry gives  <R^2> = 2*int_0^L (L-s) exp(-s/l_p) ds.
    # We integrate this for real.  To keep scipy.integrate.quad's absolute-tolerance machinery from
    # underflowing on the tiny (~1e-14) magnitudes, we non-dimensionalize with u = s/l_p:
    #   <R^2> = 2*l_p^2 * int_0^{L/l_p} (Ln - u) exp(-u) du,   Ln = L/l_p,   integrand now O(1).
    L = N_bp * b_rise
    Ln = L / l_p
    # The integrand (Ln-u)*exp(-u) is sharply peaked near u=0 and ~0 beyond u~50; for very long
    # chains (Ln huge) cap the quad range so the adaptive sampler still resolves the peak. The
    # discarded tail (Ln-u)*exp(-u) for u>cut is < Ln*exp(-cut), utterly negligible at cut~200.
    cut = min(Ln, 200.0)
    I_main, _ = integrate.quad(lambda u: (Ln - u) * np.exp(-u), 0.0, cut, limit=400)
    R2 = 2.0 * l_p ** 2 * I_main
    return np.sqrt(R2)
    # check: N_bp=1000, b_rise=0.34e-9 (L=3.4e-7), l_p=50e-9 -> <R^2> ~ 2.9006e-14 m^2,
    #   R_rms ~ 1.703e-7 m.  Closed form 2*l_p*L - 2*l_p**2*(1-exp(-L/l_p)) cross-checks.
    #   Limits: L<<l_p -> <R^2>->L^2 (rigid rod); L>>l_p -> <R^2>->2*l_p*L (ideal coil).


def bifurcation_hopf(r_param, omega_0, x0, y0, T, n_steps=2000):
    '''
    domain: ['Other Physics']
    subdomain: ['Nonlinear Dynamics', 'Bifurcations']
    function: "Supercritical Hopf: dx/dt = r*x - omega*y - (x^2+y^2)*x; dy/dt = omega*x + r*y - (x^2+y^2)*y"
    y_as_x: []
    :param r_param: "Bifurcation parameter"
    :param omega_0: "Natural frequency"
    :param x0: "Initial state x"
    :param y0: "Initial state y"
    :param T: "Integration time"
    :param n_steps: "Number of output samples for the trajectory"
    :return: "Asymptotic limit-cycle radius (mean |R| over the final period) in state-space units"
    '''
    import numpy as np
    from scipy import integrate
    # Integrate the coupled nonlinear ODE system (NOT just evaluate the instantaneous vector field).
    # In polar form dR/dt = r*R - R^3, dphi/dt = omega: for r>0 the flow spirals onto a stable limit
    # cycle of radius R* = sqrt(r) with period 2*pi/omega; for r<=0 it collapses to the origin.
    def f(t, state):
        x, y = state
        r2 = x * x + y * y
        return [r_param * x - omega_0 * y - r2 * x,
                omega_0 * x + r_param * y - r2 * y]

    t_eval = np.linspace(0.0, T, n_steps)
    sol = integrate.solve_ivp(f, (0.0, T), [x0, y0], t_eval=t_eval,
                              rtol=1e-9, atol=1e-12, method="RK45")
    x, y = sol.y[0], sol.y[1]
    R = np.sqrt(x ** 2 + y ** 2)
    # average the radius over the final period (or final 20% of the trajectory if period >= T)
    period = 2.0 * np.pi / abs(omega_0) if omega_0 != 0 else T
    t = sol.t
    mask = t >= (t[-1] - min(period, 0.2 * T)) if T > 0 else np.ones_like(t, dtype=bool)
    if not np.any(mask):
        mask = t >= (t[-1] - 0.2 * (t[-1] - t[0] + 1e-30))
    return float(np.mean(R[mask]))
    # check: r=1, omega_0=1, (x0,y0)=(0.1,0), T=50 -> asymptotic radius -> 1.0 (= sqrt(r)),
    #   period 2*pi=6.283.  r=-0.5 -> trajectory spirals into the origin, radius -> ~0.


def method_of_images_charge(q, d_from_plane, field_point):
    '''
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics', 'Methods']
    function: "Method of images: potential above grounded plane from charge q at height d: V = q/(4*pi*eps)*(1/r+ - 1/r-)"
    y_as_x: ['electric_potential_point_charge']
    :param q: "Charge in coulombs"
    :param d_from_plane: "Distance of charge from plane in metres"
    :param field_point: "Field point (x, y, z) in metres; plane is z=0, real charge at +d, image -q at -d"
    :return: "Electrostatic potential V in volts at field_point above the grounded plane"
    '''
    import numpy as np
    from scipy import integrate
    eps0 = epsilon_0  # module constant available in oracle namespace
    fp = np.asarray(field_point, dtype=float)
    x, y, z = fp[0], fp[1], fp[2]
    d = d_from_plane
    # Real charge +q at (0,0,+d); image charge -q at (0,0,-d).  Superposed Coulomb potentials.
    r_plus = np.sqrt(x ** 2 + y ** 2 + (z - d) ** 2)
    r_minus = np.sqrt(x ** 2 + y ** 2 + (z + d) ** 2)
    V = q / (4.0 * np.pi * eps0) * (1.0 / r_plus - 1.0 / r_minus)
    # Self-consistency: total induced surface charge = int_0^inf sigma(rho) 2*pi*rho drho = -q,
    # with sigma(rho) = -q*d / (2*pi*(rho^2+d^2)^(3/2)).  We integrate it to confirm the image model.
    sigma_dA = lambda rho: (-q * d / (2.0 * np.pi * (rho ** 2 + d ** 2) ** 1.5)) * 2.0 * np.pi * rho
    Q_induced, _ = integrate.quad(sigma_dA, 0.0, np.inf)
    assert abs(Q_induced - (-q)) <= 1e-6 * max(abs(q), 1e-30), "induced charge != -q"
    return float(V)
    # check: q=1e-9, d=0.1, field_point=(0,0,0) -> V=0 exactly (grounded boundary, z=0).
    #   field_point=(0,0,0.05): V = k*q*(1/0.05 - 1/0.15) = 8.9875e9*1e-9*(20-6.667)=119.8 V.
    #   Integrated induced surface charge equals -q (cross-check via quad).


def other_fourier_convolution(f, g, N=None):
    """
    domain: ['Other Physics']
    subdomain: ['Mathematical Physics']
    function: "F(f*g) = F(f)*F(g) (convolution theorem)"
    y_as_x: ['convolution_theorem_fft']
    :param f: "Signal 1"
    :param g: "Signal 2"
    :param N: "Optional FFT size (defaults to len(f)+len(g)-1 for an aliasing-free linear convolution)"
    :return: "Linear convolution (f*g) as a real ndarray of length len(f)+len(g)-1"
    """
    import numpy as np
    # The defined object is the convolution integral (f*g)(t)=int f(tau) g(t-tau) dtau, whose
    # discrete analogue is the LINEAR convolution h[n]=sum_m f[m] g[n-m].  We compute that directly;
    # the FFT product is used only to CROSS-CHECK the convolution theorem (with zero-padding to
    # length >= len(f)+len(g)-1 so no circular wrap-around / aliasing corrupts the result).
    f = np.asarray(f, dtype=float)
    g = np.asarray(g, dtype=float)
    h_linear = np.convolve(f, g, mode="full")           # direct integral analogue
    M = len(f) + len(g) - 1
    if N is None or N < M:
        N = M
    h_fft = np.real(np.fft.ifft(np.fft.fft(f, N) * np.fft.fft(g, N)))[:M]
    assert np.allclose(h_linear, h_fft, atol=1e-9), "FFT product disagrees with linear convolution"
    return h_linear
    # check: f=[1,1,1], g=[1,1,1] -> linear conv = [1,2,3,2,1] (triangular kernel); FFT product with
    #   M=5 padding matches to ~1e-12.  The old N=3 circular version would alias to [3,3,3].
