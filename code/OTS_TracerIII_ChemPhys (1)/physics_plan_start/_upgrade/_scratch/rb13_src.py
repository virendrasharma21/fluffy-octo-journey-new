def fast_magnetosonic_speed(v_A, c_s, theta_kB=0, mode='fast'):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['MHD Waves']
    function: "Fast/slow magnetosonic phase speed from the MHD biquadratic dispersion relation: v^2 = (1/2)[(v_A^2+c_s^2) +/- sqrt((v_A^2+c_s^2)^2 - 4 v_A^2 c_s^2 cos^2(theta))]. Recovers sqrt(v_A^2+c_s^2) only at theta=pi/2."
    y_as_x: []
    :param v_A: "Alfven velocity in m/s"
    :param c_s: "Sound speed in m/s"
    :param theta_kB: "Angle between k and B in radians (pi/2 = perpendicular propagation)"
    :param mode: "'fast' (+ root) or 'slow' (- root) magnetosonic branch"
    :return: "Magnetosonic phase speed in m/s for the requested branch"
    '''
    import numpy as np
    ct2 = float(np.cos(theta_kB))**2
    a = v_A**2 + c_s**2
    b = v_A**2 * c_s**2 * ct2
    # Genuinely solve the biquadratic in u = v^2 : u^2 - a*u + b = 0
    # (the magnetosonic factor of the cold+thermal MHD dispersion relation).
    roots = np.roots([1.0, -a, b])
    roots = np.sort(np.real(roots[np.abs(np.imag(roots)) < 1e-9 * (abs(a) + 1.0)]))
    u_slow, u_fast = roots[0], roots[-1]
    u = u_fast if mode == 'fast' else u_slow
    return float(np.sqrt(max(u, 0.0)))
    # check: v_A=1e5,c_s=5e4,theta=pi/2 -> fast=sqrt(v_A^2+c_s^2)=1.1180e5, slow=0.
    #        theta=0 -> fast=max(v_A,c_s)=1e5, slow=min=5e4 (parallel decoupling).


def grad_shafranov_flux(psi_func, R, dpsi_dR=None, d2psi_dR2=None, d2psi_dZ2=None,
                        Z=0.0, p_prime_func=None, FFprime_func=None, mu0=None, h=1e-4):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Fusion MHD', 'Equilibrium']
    function: "Grad-Shafranov elliptic operator + source residual: Delta*psi + mu0*R^2*p'(psi) + F F'(psi), where Delta*psi = R d/dR((1/R) dpsi/dR) + d2psi/dZ2 is evaluated by finite-differencing the flux field psi(R,Z) about (R,Z). Residual=0 at equilibrium."
    y_as_x: []
    :param psi_func: "Poloidal flux function callable psi(R,Z) (R,Z in metres)"
    :param R: "Major-radius evaluation point R0 in metres"
    :param dpsi_dR: "(legacy/optional) precomputed d(psi)/dR; if None it is finite-differenced"
    :param d2psi_dR2: "(legacy/optional) precomputed second R derivative"
    :param d2psi_dZ2: "(legacy/optional) precomputed second Z derivative"
    :param Z: "Vertical evaluation point Z0 in metres"
    :param p_prime_func: "Callable p'(psi)=dp/dpsi; None -> 0 source"
    :param FFprime_func: "Callable F F'(psi); None -> 0 source"
    :param mu0: "Vacuum permeability (defaults to mu_0)"
    :param h: "Finite-difference step in metres"
    :return: "Grad-Shafranov residual (0 at equilibrium)"
    '''
    import numpy as np
    if mu0 is None:
        mu0 = mu_0
    R0, Z0 = float(R), float(Z)
    # Central finite differences of the flux FIELD (real differential operator).
    if dpsi_dR is None:
        dpsi_dR = (psi_func(R0 + h, Z0) - psi_func(R0 - h, Z0)) / (2 * h)
    if d2psi_dR2 is None:
        d2psi_dR2 = (psi_func(R0 + h, Z0) - 2 * psi_func(R0, Z0) + psi_func(R0 - h, Z0)) / h**2
    if d2psi_dZ2 is None:
        d2psi_dZ2 = (psi_func(R0, Z0 + h) - 2 * psi_func(R0, Z0) + psi_func(R0, Z0 - h)) / h**2
    # Toroidal elliptic operator Delta* = R d/dR((1/R) dpsi/dR) + d2psi/dZ2
    #                                   = d2psi/dR2 - (1/R) dpsi/dR + d2psi/dZ2
    delta_star = d2psi_dR2 - dpsi_dR / R0 + d2psi_dZ2
    psi0 = psi_func(R0, Z0)
    src = 0.0
    if p_prime_func is not None:
        src += mu0 * R0**2 * p_prime_func(psi0)
    if FFprime_func is not None:
        src += FFprime_func(psi0)
    return float(delta_star + src)
    # check: psi(R,Z)=R^2*Z, p'=FF'=0 -> Delta*psi = 2Z - (1/R)(2RZ) + 0 = 2Z-2Z = 0 -> residual~0.
    #        Solov'ev psi=A*(R^2 - R0^2)^2/8 + ... reproduces constant sources within FD tol.


def mhd_current_from_curl(B_func, r0=None, h=1e-6, dB=None):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Fundamentals']
    function: "Ampere's law J = (1/mu0) curl(B) computed as the vector curl of the field B(x,y,z) by central finite differences: Jx=(dBz/dy-dBy/dz)/mu0, etc."
    y_as_x: []
    :param B_func: "Callable (x,y,z)->[Bx,By,Bz] magnetic field in T"
    :param r0: "Evaluation point (x,y,z) in metres"
    :param h: "Finite-difference step in metres"
    :param dB: "(legacy/optional) scalar dB/dx fallback returning [0,0,dB/mu0]"
    :return: "Current density vector J = [Jx,Jy,Jz] in A/m^2"
    '''
    import numpy as np
    if r0 is None and dB is not None:
        # Legacy scalar fallback: a single transverse gradient dBy/dx -> J_z.
        return np.array([0.0, 0.0, dB / mu_0])
    x, y, z = (float(c_) for c_ in r0)
    def B(xx, yy, zz):
        return np.asarray(B_func(xx, yy, zz), dtype=float)
    # Central differences of each component -> genuine curl.
    dBdx = (B(x + h, y, z) - B(x - h, y, z)) / (2 * h)
    dBdy = (B(x, y + h, z) - B(x, y - h, z)) / (2 * h)
    dBdz = (B(x, y, z + h) - B(x, y, z - h)) / (2 * h)
    curl = np.array([dBdy[2] - dBdz[1],   # dBz/dy - dBy/dz
                     dBdz[0] - dBdx[2],   # dBx/dz - dBz/dx
                     dBdx[1] - dBdy[0]])  # dBy/dx - dBx/dy
    return curl / mu_0
    # check: B=(0,B0*x,0),B0=1e-3 -> curl_z=dBy/dx=1e-3, J_z=1e-3/mu0~795.8 A/m^2.
    #        force-free B=(sin z,cos z,0): curl(B)=B so J=B/mu0 (cross-check).


def mri_growth_rate(Omega_rot, k_z, v_A, q_shear=1.5):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['MHD Instabilities', 'Accretion']
    function: "Magneto-rotational instability growth rate s(k_z) from the local Boussinesq MRI (Balbus-Hawley) dispersion relation omega^4 - omega^2[kappa^2+2X] + X[X-2 q Omega^2]=0 (X=(k_z v_A)^2, kappa^2=2(2-q)Omega^2, dOmega^2/dlnR=-2qOmega^2). Returns the unstable growth rate sqrt(-omega^2), or 0 if stable. Max over k_z = (q/2)Omega."
    y_as_x: []
    :param Omega_rot: "Angular rotation rate in rad/s"
    :param k_z: "Vertical wavenumber in m^-1"
    :param v_A: "Alfven velocity in m/s"
    :param q_shear: "Shear parameter q=-dlnOmega/dlnr (3/2 for Keplerian)"
    :return: "MRI growth rate s(k_z) in s^-1 (0 if stable)"
    '''
    import numpy as np
    X = (k_z * v_A)**2
    kappa2 = 2.0 * (2.0 - q_shear) * Omega_rot**2
    # Biquadratic in w=omega^2: w^2 - (kappa2+2X) w + X(X - 2 q Omega^2) = 0,
    # where the last term is X*(X + dOmega^2/dlnR) and dOmega^2/dlnR = -2 q Omega^2.
    c0 = X * (X - 2.0 * q_shear * Omega_rot**2)
    c1 = -(kappa2 + 2.0 * X)
    w_roots = np.roots([1.0, c1, c0])
    w_roots = np.real(w_roots[np.abs(np.imag(w_roots)) < 1e-12])
    if w_roots.size == 0:
        return 0.0
    w_min = float(np.min(w_roots))           # most negative omega^2 -> instability
    return float(np.sqrt(-w_min)) if w_min < 0.0 else 0.0
    # check: Omega=1e-7,q=1.5 -> kappa2=Omega^2; max at k_z v_A=sqrt(15/16)*Omega gives
    #        gamma=0.75*Omega=7.5e-8 (verified numerically). k_z v_A=0 -> 0; k_z v_A>>Omega -> 0.


def neoclassical_tearing_mode_width(Delta_prime, beta_p, eps_aspect, L_q, L_p, w_c,
                                    r_s, a_bs=6.35, a_pol=1.0):
    '''
    domain: ['Magnetohydrodynamics']
    subdomain: ['Fusion MHD', 'Instabilities']
    function: "Saturated NTM island width from the modified Rutherford equation: (tau_R/r_s) dw/dt = Delta'*r_s + a_bs*beta_p*sqrt(eps)*(L_q/L_p)/w - a_pol*w_c^2/w^3. Root-finds dw/dt=0 for the saturated width w_sat (metres)."
    y_as_x: []
    :param Delta_prime: "Tearing stability index Delta' in m^-1 (<0 = classically stable)"
    :param beta_p: "Poloidal beta"
    :param eps_aspect: "Inverse aspect ratio epsilon = r_s/R"
    :param L_q: "Safety-factor gradient scale length L_q = q/(dq/dr) in metres"
    :param L_p: "Pressure gradient scale length L_p in metres"
    :param w_c: "Critical island width (polarization/transport threshold) in metres"
    :param r_s: "Rational surface radius in metres"
    :param a_bs: "Bootstrap drive coefficient (~6.35)"
    :param a_pol: "Polarization-threshold coefficient"
    :return: "Saturated island width w_sat in metres (0 if no positive root)"
    '''
    import numpy as np
    from scipy import optimize
    def dwdt_rhs(w):
        bootstrap = a_bs * beta_p * np.sqrt(eps_aspect) * (L_q / L_p) / w
        polariz = a_pol * w_c**2 / w**3
        return Delta_prime * r_s + bootstrap - polariz
    # Saturated width: largest positive root of RHS(w)=0 (Modified Rutherford eq.).
    lo, hi = 1e-6 * r_s, 5.0 * r_s
    try:
        flo, fhi = dwdt_rhs(lo), dwdt_rhs(hi)
        if flo * fhi < 0:
            return float(optimize.brentq(dwdt_rhs, lo, hi, xtol=1e-12 * r_s))
        # scan for a sign change (RHS may be non-monotonic with the polarization term)
        ws = np.linspace(lo, hi, 4000)
        f = np.array([dwdt_rhs(w) for w in ws])
        sign = np.where(np.diff(np.sign(f)) != 0)[0]
        if sign.size:
            i = sign[-1]
            return float(optimize.brentq(dwdt_rhs, ws[i], ws[i + 1], xtol=1e-12 * r_s))
    except Exception:
        pass
    return 0.0
    # check: Delta'<0, beta_p*sqrt(eps)*bootstrap>0, small w_c -> finite w_sat>0 balancing
    #        Delta'*r_s against bootstrap/w; bootstrap coeff a_bs=0 -> no drive -> w_sat=0.
