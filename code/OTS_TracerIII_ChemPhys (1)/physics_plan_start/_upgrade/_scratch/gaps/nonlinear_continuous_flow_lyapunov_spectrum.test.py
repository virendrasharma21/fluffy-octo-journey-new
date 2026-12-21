# Lorenz spectrum (10, 28, 8/3): [+0.906, 0, -14.57]; sum == -(sigma+1+beta) exactly; D_KY ~ 2.06.
sig, rho, bet = 10.0, 28.0, 8.0 / 3.0
res = m.nonlinear_continuous_flow_lyapunov_spectrum(system='lorenz', n_segments=2500,
                                                    seg_time=0.5, n_transient=60)
le = res['spectrum']
assert le[0] >= le[1] >= le[2], le
assert abs(le[0] - 0.906) < 0.03, le
assert abs(le[1]) < 0.02, le
assert le[2] < -10.0, le
assert abs(res['sum'] - (-(sig + 1.0 + bet))) < 1e-3, (res['sum'], -(sig + 1.0 + bet))
assert 2.0 < res['kaplan_yorke_dimension'] < 2.12, res['kaplan_yorke_dimension']

# Rossler (0.2, 0.2, 5.7): largest ~0.071, middle ~0, D_KY ~ 2.0.
resr = m.nonlinear_continuous_flow_lyapunov_spectrum(system='rossler', n_segments=3000,
                                                     seg_time=1.0, n_transient=200)
ler = resr['spectrum']
assert 0.04 < ler[0] < 0.10, ler
assert abs(ler[1]) < 0.02, ler
assert ler[2] < -3.0, ler
assert 2.0 <= resr['kaplan_yorke_dimension'] < 2.05, resr['kaplan_yorke_dimension']
print("nonlinear_continuous_flow_lyapunov_spectrum OK", le, res['kaplan_yorke_dimension'], ler)
