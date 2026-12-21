# Test qcd_alpha_s_two_loop_ode against PDG-consistent 2-loop running and self-consistency.
f = m.qcd_alpha_s_two_loop_ode

# (1) Trivial round-trip: at the reference scale it returns the reference value exactly.
a_ref = f(91.1876)
assert abs(a_ref - 0.1179) < 1e-9, f"round-trip failed: {a_ref}"

# (2) Run down to Q = 2 GeV through the m_b threshold; PDG/textbook 2-loop value ~0.296.
a2 = f(2.0)
assert 0.285 < a2 < 0.305, f"alpha_s(2 GeV)={a2} outside expected 2-loop band"

# (3) Asymptotic freedom: alpha_s must DECREASE monotonically with increasing Q.
a_mz = f(91.1876)
a_1000 = f(1000.0)
a_5 = f(5.0)
assert a_1000 < a_mz < a_5, f"monotonic running violated: {a_1000}, {a_mz}, {a_5}"

# (4) Reversibility of the ODE flow: integrate M_Z -> 5 GeV, then use that as a new
#     reference and integrate back to M_Z; must recover 0.1179 to high precision.
a_at_5 = f(5.0)
back = f(91.1876, mu_ref_GeV=5.0, alpha_s_ref=a_at_5,
         thresholds=[(1.27, 3, 4), (4.18, 4, 5)])
assert abs(back - 0.1179) < 1e-6, f"flow not reversible: {back}"

# (5) Cross-check against the live oracle's RG integrator over a threshold-free window
#     (5 GeV -> 30 GeV, nf=5 throughout, no quark threshold in between). With a single
#     fixed flavour and n_loops=2 the two integrators solve the IDENTICAL ODE and must
#     agree to numerical-integration precision; this isolates the beta1 two-loop term.
a2_oracle = m.qcd_running_coupling_one_loop(a_at_5, 5.0, 30.0, 5, n_loops=2)
a2_30 = f(30.0, mu_ref_GeV=5.0, alpha_s_ref=a_at_5, thresholds=[(4.18, 4, 5)])
assert abs(a2_30 - a2_oracle) < 1e-7, f"2-loop ODE mismatch vs oracle: {a2_30} vs {a2_oracle}"

print("alpha_s(2 GeV) =", round(a2, 5), "| alpha_s(M_Z) round-trip =", round(a_ref, 6))
