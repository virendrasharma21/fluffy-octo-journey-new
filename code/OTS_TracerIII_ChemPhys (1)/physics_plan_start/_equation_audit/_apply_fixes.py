import sys, importlib.util, warnings
sys.stdout.reconfigure(encoding='utf-8')
warnings.filterwarnings("ignore")
p = 'data/File/physics_functions_01-06-2026.py'
s = open(p, encoding='utf-8').read()

fixes = [
# 1 Sommerfeld electronic heat capacity: (pi^2/3) -> (pi^2/2) when using density n
('function: "Sommerfeld electronic heat capacity: C_el = (pi^2/3) * n * k_B^2 * T / E_F = gamma * T"',
 'function: "Sommerfeld electronic heat capacity: C_el = (pi^2/2) * n * k_B^2 * T / E_F = gamma * T (g(E_F)=3n/(2E_F))"'),
('    gamma = (np.pi**2 / 3) * n_density * k_B**2 / E_F',
 '    gamma = (np.pi**2 / 2) * n_density * k_B**2 / E_F'),
# 2 He variational: remove spurious extra negative sign (was returning +77.5)
('    return (Z_eff**2 - 27 * Z_eff / 8) * (-Ry_eV) * 2',
 '    return (Z_eff**2 - 27 * Z_eff / 8) * Ry_eV * 2'),
# 3 oscillator strength: divide by e^2 (d_fi is dipole moment in C m)
('function: "Oscillator strength: f = (2*m*omega/(3*hbar)) * |d_fi|^2 for a given transition"',
 'function: "Oscillator strength: f = (2*m*omega/(3*hbar*e^2)) * |d_fi|^2, d_fi = e*r is the dipole moment (C m)"'),
('    return 2 * m_atom * omega * d_fi**2 / (3 * hbar)',
 '    return 2 * m_atom * omega * d_fi**2 / (3 * hbar * e_charge**2)'),
# 4 muon lifetime: use natural units (was dimensionally broken)
('function: "Muon lifetime: tau_mu = 192*pi^3/(G_F^2 * m_mu^5 * c^4 / hbar). Returns in seconds."',
 'function: "Muon lifetime: tau_mu = 192*pi^3*hbar/(G_F^2 * m_mu^5) in natural units (G_F,m_mu in GeV). Returns seconds."'),
('''    G_F = 1.1663787e-5 * (1e9 * eV)**(-2)  # in J^-2
    m_mu = 1.883531627e-28  # muon mass in kg
    return 192 * np.pi**3 * hbar / (G_F**2 * (m_mu * c**2)**5 / (hbar * c)**4)''',
 '''    G_F = 1.1663787e-5            # Fermi constant in GeV^-2
    m_mu = 0.1056583755          # muon mass in GeV
    hbar_GeV_s = 6.582119569e-25  # reduced Planck constant in GeV s
    return 192 * np.pi**3 / (G_F**2 * m_mu**5) * hbar_GeV_s'''),
# 5 Lambda_QCD 1-loop inversion
('function: "Lambda_QCD from running coupling: Lambda = mu*exp(-2*pi/(b0*alpha_s)) where b0 = (33-2*n_f)/(12*pi)"',
 'function: "Lambda_QCD from running coupling: Lambda = mu*exp(-1/(2*b0*alpha_s)) where b0 = (33-2*n_f)/(12*pi)"'),
('    return mu_GeV * np.exp(-2 * np.pi / (b0 * alpha_s))',
 '    return mu_GeV * np.exp(-1 / (2 * b0 * alpha_s))'),
# 6 Uehling: alpha^2 -> alpha (e^2/4pi eps0 already carries one alpha)
('function: "Uehling potential (vacuum polarization): V_VP ≈ -(2*alpha^2/(3*pi*r))*exp(-2*m_e*c*r/hbar)*(1+1/(4*m_e*c*r/hbar))"',
 'function: "Uehling potential (vacuum polarization): V_VP ≈ -(2*alpha/(3*pi))*(e^2/(4*pi*eps0*r))*exp(-2*m_e*c*r/hbar)*(1+1/(4*m_e*c*r/hbar))"'),
('    return -(2 * alpha_em**2 * e_charge**2 / (3 * np.pi * 4 * np.pi * epsilon_0 * r)) * np.exp(-x) * (1 + 1/(4*x))',
 '    return -(2 * alpha_em * e_charge**2 / (3 * np.pi * 4 * np.pi * epsilon_0 * r)) * np.exp(-x) * (1 + 1/(4*x))'),
# 7 normal shock entropy jump: divide by (gamma-1) so result is Delta_s/R
('function: "Entropy jump: Delta_s/R = ln(P2/P1) - gamma*ln(rho2/rho1) (increases across shock)"',
 'function: "Entropy jump: Delta_s/R = [ln(P2/P1) - gamma*ln(rho2/rho1)]/(gamma-1) (increases across shock)"'),
('    return np.log(P_ratio) - g * np.log(rho_ratio)',
 '    return (np.log(P_ratio) - g * np.log(rho_ratio)) / (g - 1)'),
# 8 photon gas entropy: pi^2/45 -> pi^2/15 (energy-density coefficient)
('function: "Photon gas entropy: S = (4/3)*(pi^2/45)*(k_B^4*T^3*V)/(hbar*c)^3"',
 'function: "Photon gas entropy: S = (4/3)*(pi^2/15)*(k_B^4*T^3*V)/(hbar*c)^3"'),
('    return (4.0/3) * (np.pi**2 / 45) * k_B**4 * T**3 * V / (hbar * c)**3',
 '    return (4.0/3) * (np.pi**2 / 15) * k_B**4 * T**3 * V / (hbar * c)**3'),
# 9 Stratonovich->Ito sign: + 1/2 g g'
('function: "Stratonovich to Ito: f_Ito = f_Strat - (1/2)*g*dg/dx (noise-induced drift)"',
 'function: "Stratonovich to Ito: f_Ito = f_Strat + (1/2)*g*dg/dx (noise-induced drift)"'),
('    return -0.5 * g_diffusion * dg_dx',
 '    return 0.5 * g_diffusion * dg_dx'),
# 10 Ostwald LSW: V_m -> V_m^2
('function: "LSW Ostwald ripening: d<R^3>/dt = (8*D*gamma*V_m*C_inf)/(9*R*T)"',
 'function: "LSW Ostwald ripening: d<R^3>/dt = (8*D*gamma*V_m^2*C_inf)/(9*R*T)"'),
('    return 8 * D_diff * gamma_st * V_m * C_inf / (9 * R_gas * T)',
 '    return 8 * D_diff * gamma_st * V_m**2 * C_inf / (9 * R_gas * T)'),
# 11 tube diameter: sqrt -> cube root (dimensionally correct length)
('function: "Tube diameter: a_tube = sqrt(M_e*k_BT/(rho*R*T)) ≈ sqrt(k_BT/G_N0) per chain"',
 'function: "Tube diameter: a_tube ≈ (k_BT/G_N0)^(1/3) (one entanglement strand of energy k_BT per volume a^3)"'),
('    return np.sqrt(k_B * T / G_N0)',
 '    return (k_B * T / G_N0)**(1.0/3)'),
# 12 micelle aggregation: match docstring (volume-based, uses v_tail)
('''    R_micelle = l_tail
    return int(4 * np.pi * R_micelle**2 / a_head)''',
 '    return int(4 * np.pi * l_tail**3 / 3 / v_tail)'),
# 13 Kerr-Newman charge limit: correct dimensionless Q^2 term
('function: "Cosmic censorship: a*^2 + (GQ^2/(4*pi*epsilon_0*c^4*M^2)) <= 1"',
 'function: "Cosmic censorship: a*^2 + Q^2/(4*pi*epsilon_0*G*M^2) <= 1"'),
('    q_param = G * Q_charge**2 / (4 * np.pi * epsilon_0 * c**4 * M**2)',
 '    q_param = Q_charge**2 / (4 * np.pi * epsilon_0 * G * M**2)'),
# 14 MHD anomalous resistivity: drop extra m_e factor
('    return m_e * nu_eff / (epsilon_0 * omega_pe**2)',
 '    return nu_eff / (epsilon_0 * omega_pe**2)'),
# 15 spherical Laplacian: add f_r param, fix (2/r) term
('def other_laplacian_spherical(f_rr, r, f_theta, theta, f_phi_phi):',
 'def other_laplacian_spherical(f_rr, f_r, r, f_theta, theta, f_phi_phi):'),
('''    :param f_rr: "d^2f/dr^2"
    :param r: "Radius"''',
 '''    :param f_rr: "d^2f/dr^2"
    :param f_r: "df/dr (first radial derivative)"
    :param r: "Radius"'''),
('    return f_rr + 2*f_rr/r',
 '    return f_rr + 2*f_r/r'),
# 16 conformal time matter-dom: sqrt(a) in numerator
('function: "Conformal time: eta = integral da/(a^2*H(a)). Matter-dom: eta = 2/(H_0*sqrt(Omega_m)*a^(1/2))"',
 'function: "Conformal time: eta = integral da/(a^2*H(a)). Matter-dom: eta = 2*sqrt(a)/(H_0*sqrt(Omega_m))"'),
('    return 2.0 / (H0 * np.sqrt(Omega_m) * np.sqrt(a))',
 '    return 2.0 * np.sqrt(a) / (H0 * np.sqrt(Omega_m))'),
# 17 transverse comoving distance: restore D_H = c/H0 prefactor and argument
('''    sqrtk = np.sqrt(np.abs(Omega_k))
    if Omega_k > 0:
        return d_C * np.sinh(sqrtk * d_C) / (sqrtk * d_C)
    return d_C * np.sin(sqrtk * d_C) / (sqrtk * d_C)''',
 '''    D_H = 299792.458 / H0  # Hubble distance in Mpc (c in km/s, H0 in km/s/Mpc)
    sqrtk = np.sqrt(np.abs(Omega_k))
    if Omega_k > 0:
        return (D_H / sqrtk) * np.sinh(sqrtk * d_C / D_H)
    return (D_H / sqrtk) * np.sin(sqrtk * d_C / D_H)'''),
# 18 MOND: match docstring simple interpolation
('''    mu_mond = a_newtonian / np.sqrt(a_newtonian**2 + a0**2)
    return a_newtonian / mu_mond''',
 '    return a_newtonian / (1 + a0 / a_newtonian)'),
]

for i, (old, new) in enumerate(fixes, 1):
    c = s.count(old)
    assert c == 1, f"fix #{i}: match count {c} for: {old[:70]!r}"
    s = s.replace(old, new)
open(p, 'w', encoding='utf-8').write(s)
print(f"Applied {len(fixes)} replacements, each matched exactly once.")

# ---- numeric spot-checks ----
spec = importlib.util.spec_from_file_location("phys", p)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
import numpy as np, scipy.constants as C

checks = []
checks.append(("muon_lifetime_from_fermi()=2.197e-6 s", float(m.muon_lifetime_from_fermi()), 2.197e-6, 0.05))
checks.append(("variational_helium_energy(27/16)=-77.5 eV", float(m.variational_helium_energy(27/16)), -77.49, 0.02))
checks.append(("qcd_lambda(0.1179,91.19,5)~0.087 GeV", float(m.qcd_lambda_from_alpha(0.1179, 91.1876, 5)), 0.087, 0.15))
n = 1e28; EF = 5*C.e
checks.append(("sommerfeld gamma=(pi^2/2)n kB^2/EF", float(m.sommerfeld_electronic_heat_capacity(n,1.0,EF)), (np.pi**2/2)*n*C.k**2/EF, 1e-6))
a_rad = np.pi**2*C.k**4/(15*C.hbar**3*C.c**3); T=300.0; V=1.0
checks.append(("photon_gas_entropy=(4/3)a T^3 V", float(m.photon_gas_entropy(T,V)), (4/3)*a_rad*T**3*V, 1e-6))
checks.append(("mhd_anomalous=nu/(eps0 wpe^2)", float(m.mhd_anomalous_resistivity_estimate(1e10,1e6)), 1e6/(C.epsilon_0*1e20), 1e-9))
checks.append(("kerr_newman a*=0.9,Q=0 -> True", 1.0 if m.kerr_newman_charge_limit(2e30,0.9,0.0) else 0.0, 1.0, 0))
checks.append(("kerr_newman a*=1.1,Q=0 -> False", 0.0 if not m.kerr_newman_charge_limit(2e30,1.1,0.0) else 1.0, 0.0, 0))
checks.append(("laplacian_spherical(2,3,1,..)=8", float(m.other_laplacian_spherical(2.0,3.0,1.0,0.0,0.0,0.0)), 8.0, 1e-9))
checks.append(("normal_shock_entropy_jump(2)>0", float(m.normal_shock_entropy_jump(2.0)), 0.0, -1))  # just sign check below

print("\nNUMERIC SPOT-CHECKS:")
allok = True
for label, got, exp, tol in checks:
    if tol == -1:
        ok = got > 0
    elif tol == 0:
        ok = abs(got-exp) < 1e-9
    else:
        ok = abs(got-exp) <= abs(exp)*tol + 1e-12
    allok &= ok
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}: got={got:.6g}")
print("\nALL PASS" if allok else "\nSOME FAILED")