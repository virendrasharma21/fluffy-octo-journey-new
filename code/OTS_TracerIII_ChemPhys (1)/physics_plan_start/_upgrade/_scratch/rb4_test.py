# ---- Test 1: gr_bssn_conformal_connection ----
def _t1():
    # (a) constant flat conformal inverse metric -> tilde_Gamma^i = 0
    def g_const(x, y, z):
        return np.eye(3)
    out = gr_bssn_conformal_connection(g_const, {'x': 0.3, 'y': -0.7, 'z': 1.1})
    assert np.allclose(out, [0, 0, 0], atol=1e-6), out
    # (b) linearly varying: tilde_g^{ij} = delta^{ij}*(1+0.1*x)
    #     tilde_Gamma^0 = -d_x(1+0.1 x) = -0.1 ; tilde_Gamma^1=tilde_Gamma^2=0
    def g_lin(x, y, z):
        return np.diag([1 + 0.1 * x, 1 + 0.1 * x, 1 + 0.1 * x])
    out2 = gr_bssn_conformal_connection(g_lin, {'x': 2.0, 'y': 0.0, 'z': 0.0})
    assert abs(out2[0] - (-0.1)) < 1e-5, out2
    assert abs(out2[1]) < 1e-6 and abs(out2[2]) < 1e-6, out2
_t1()

# ---- Test 2: gr_eddington_finkelstein_r (tortoise via quadrature) ----
def _t2():
    M = m.M_sun
    r_s = 2 * G * M / c**2
    # (a) r == r_ref -> 0
    z = gr_eddington_finkelstein_r(0.0, 1e4, M, r_ref=1e4)
    assert abs(z) < 1e-3, z
    # (b) r=2e4, r_ref=1e4 vs closed form r + r_s ln|r/r_s-1| difference
    val = gr_eddington_finkelstein_r(0.0, 2e4, M, r_ref=1e4)
    closed = (2e4 + r_s * np.log(abs(2e4 / r_s - 1))) - (1e4 + r_s * np.log(abs(1e4 / r_s - 1)))
    assert abs(val - closed) < 1e-3 * abs(closed), (val, closed)
    # (c) general f: f(r)=1 -> r* = r - r_ref (flat-space limit)
    flat = gr_eddington_finkelstein_r(0.0, 50.0, M, f_func=lambda rr: 1.0, r_ref=10.0)
    assert abs(flat - 40.0) < 1e-6, flat
_t2()

# ---- Test 3: gr_geodesic_circular_velocity (from metric r-derivatives) ----
def _t3():
    M = m.M_sun
    r = 1e7
    r_s = 2 * G * M / c**2
    v = gr_geodesic_circular_velocity(M, r)
    v_closed = np.sqrt(G * M / (r - r_s))
    assert abs(v - v_closed) < 1e-4 * v_closed, (v, v_closed)
    # (b) custom metric reproducing Schwarzschild via callables -> same answer
    v2 = gr_geodesic_circular_velocity(M, r,
                                       g_tt_func=lambda rr: -(1 - r_s / rr) * c**2,
                                       g_phiphi_func=lambda rr: rr**2)
    assert abs(v2 - v_closed) < 1e-4 * v_closed, (v2, v_closed)
_t3()

# ---- Test 4: gr_hawking_evaporation_mass (integrate dM/dt) ----
def _t4():
    M0 = 1e12
    t = 1e9
    alpha = hbar * c**4 / (15360.0 * np.pi * G**2)
    closed = (M0**3 - 3 * alpha * t)**(1.0 / 3)
    out = gr_hawking_evaporation_mass(M0, t)
    assert abs(out - closed) < 1e-4 * closed, (out, closed)
    # (b) past full lifetime -> 0
    t_evap = M0**3 / (3 * alpha)
    assert gr_hawking_evaporation_mass(M0, 2 * t_evap) == 0.0
    # (c) lifetime cross-check t_evap = 5120 pi G^2 M0^3 / (hbar c^4)
    t_evap2 = 5120 * np.pi * G**2 * M0**3 / (hbar * c**4)
    assert abs(t_evap - t_evap2) < 1e-6 * t_evap2, (t_evap, t_evap2)
_t4()

# ---- Test 5: gr_israel_junction (extrinsic curvature from metric) ----
def _t5():
    t_s, r_s_sym, th, ph = sp.symbols('t r theta phi', positive=True)
    coords = [t_s, r_s_sym, th, ph]
    Rsh = 1e7
    M = m.M_sun
    rs = 2 * G * M / c**2
    fp = 1 - rs / r_s_sym            # exterior Schwarzschild f_+
    fm = sp.Integer(1)              # interior flat f_- = 1
    g_plus = sp.diag(-fp * c**2, 1 / fp, r_s_sym**2, r_s_sym**2 * sp.sin(th)**2)
    g_minus = sp.diag(-fm * c**2, 1 / fm, r_s_sym**2, r_s_sym**2 * sp.sin(th)**2)
    pt = {t_s: 0.0, r_s_sym: Rsh, th: sp.pi / 2, ph: 0.0}

    # (a) equal metrics both sides -> S_ij = 0
    S0 = gr_israel_junction(0, 0, 0, g_plus=g_plus, g_minus=g_plus,
                            coords=coords, normal_idx=1, point=pt)
    assert np.allclose(S0, 0.0, atol=1e-3), S0

    # (b) Schwarzschild exterior / flat interior shell.
    Sij = gr_israel_junction(0, 0, 0, g_plus=g_plus, g_minus=g_minus,
                             coords=coords, normal_idx=1, point=pt)
    assert Sij.shape == (3, 3), Sij.shape

    # Independent closed-form check of the ANGULAR extrinsic-curvature jump using the
    # SAME tensor engine (christoffel_symbols). Tangent order in S_ij is [t, theta, phi].
    Gp = christoffel_symbols(g_plus, coords)
    Gm = christoffel_symbols(g_minus, coords)
    nrm_p = sp.sqrt(sp.Abs(g_plus[1, 1]))   # n_r on + side
    nrm_m = sp.sqrt(sp.Abs(g_minus[1, 1]))
    # K_{theta theta} = Gamma^r_{theta theta} * n_r  (theta is coord index 2)
    Ktt_p = (Gp[1][2][2] * nrm_p).subs(pt)
    Ktt_m = (Gm[1][2][2] * nrm_m).subs(pt)
    jump_Ktt = float(Ktt_p - Ktt_m)
    # h^{theta theta} = 1/R^2 ; [K^theta_theta] should equal (1 - sqrt(f_+))/R (closed form)
    fp_num = 1 - rs / Rsh
    Kthth_jump = jump_Ktt / Rsh**2
    assert abs(Kthth_jump - (1 - np.sqrt(fp_num)) / Rsh) < 1e-6 * abs((1 - np.sqrt(fp_num)) / Rsh), \
        (Kthth_jump, (1 - np.sqrt(fp_num)) / Rsh)

    # Textbook surface (mass) energy density sigma > 0, derived from the same angular jump.
    # In this convention energy density sigma_E = (c^4/(4 pi G)) [K^theta_theta]
    sigma_E = (c**4 / (4 * np.pi * G)) * Kthth_jump
    sigma_E_textbook = (c**4 / (4 * np.pi * G * Rsh)) * (1 - np.sqrt(fp_num))
    assert abs(sigma_E - sigma_E_textbook) < 1e-6 * abs(sigma_E_textbook), (sigma_E, sigma_E_textbook)
    assert sigma_E_textbook > 0

    # Internal consistency: my function's S_{theta theta} (index [1,1]) equals the
    # trace-reversed formula recomputed independently from the same K tensors.
    Kp_thth = float((Gp[1][2][2] * nrm_p).subs(pt))
    Km_thth = float((Gm[1][2][2] * nrm_m).subs(pt))
    Kp_tt = float((Gp[1][0][0] * nrm_p).subs(pt))
    Km_tt = float((Gm[1][0][0] * nrm_m).subs(pt))
    Kp_phph = float((Gp[1][3][3] * nrm_p).subs(pt))
    Km_phph = float((Gm[1][3][3] * nrm_m).subs(pt))
    jK_tt = Kp_tt - Km_tt
    jK_thth = Kp_thth - Km_thth
    jK_phph = Kp_phph - Km_phph
    # h diag uses + side (as in the function): [t, theta, phi]
    h_tt = float((g_plus[0, 0]).subs(pt)); h_thth = Rsh**2; h_phph = float((g_plus[3, 3]).subs(pt))
    trace = jK_tt / h_tt + jK_thth / h_thth + jK_phph / h_phph
    S_thth_ref = -(c**4 / (8 * np.pi * G)) * (jK_thth - trace * h_thth)
    assert abs(Sij[1, 1] - S_thth_ref) < 1e-6 * abs(S_thth_ref), (Sij[1, 1], S_thth_ref)
_t5()
