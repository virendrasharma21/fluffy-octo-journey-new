# Henon attractor (a=1.4, b=0.3): largest LE ~ +0.419; spectrum SUM must equal ln|b| exactly
# (det J = b is constant -> divergence theorem for maps).
le_h = m.nonlinear_henon_lyapunov_qr(map_kind='henon', a_henon=1.4, b_henon=0.3,
                                     n_iter=120000, n_transient=2000)
assert abs(le_h[0] - 0.419) < 0.01, f"Henon lambda1 wrong: {le_h}"
assert le_h[1] < 0.0, f"Henon lambda2 must be negative: {le_h}"
assert abs((le_h[0] + le_h[1]) - math.log(0.3)) < 1e-3, \
    f"Henon spectrum sum must equal ln(0.3): got {le_h.sum()} vs {math.log(0.3)}"

# Chirikov standard map K=10: area-preserving => exponents symmetric (sum==0), lambda1 ~ ln(K/2)=1.609.
le_s = m.nonlinear_henon_lyapunov_qr(map_kind='standard', K_kick=10.0,
                                     n_iter=150000, n_transient=2000)
assert abs(le_s[0] + le_s[1]) < 1e-6, f"Standard map must be area-preserving (sum==0): {le_s}"
assert 1.45 < le_s[0] < 1.75, f"Standard-map lambda1 (~ln(K/2)=1.609) out of range: {le_s}"
print("nonlinear_henon_lyapunov_qr OK", le_h, le_s)
