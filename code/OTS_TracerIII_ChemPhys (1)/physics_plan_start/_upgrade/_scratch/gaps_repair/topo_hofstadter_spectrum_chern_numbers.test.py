import numpy as np
from math import gcd

f = m.topo_hofstadter_spectrum_chern_numbers

# ---------------------------------------------------------------------------
# Independent closed-form reference: TKNN / Wannier-Streda Diophantine equation.
# After filling f bands the Hall conductance sigma(f) = t_f solves f = q*s + p*t_f
# with |t_f| <= q/2 (unique representative), i.e. t_f = (f * p^{-1}) mod q folded into
# (-q/2, q/2].  The r-th SUBBAND Chern is C_r = t_r - t_{r-1} (t_0 = t_q = 0).
# This is a pure number-theoretic prediction -- completely independent of the
# numerical Berry-curvature plaquette integral the function computes.
# ---------------------------------------------------------------------------
def diophantine(p, q):
    pinv = pow(p, -1, q)                       # modular inverse, p coprime with q
    t = {0: 0, q: 0}
    for fll in range(1, q):
        tf = (fll * pinv) % q
        if tf > q / 2:
            tf -= q
        t[fll] = tf
    sub = [t[r + 1] - t[r] for r in range(q)]
    return t, sub

# --- Canonical flux phi = 1/3: three magnetic subbands, Chern numbers [1, -2, 1] (TKNN). ---
r = f(p=1, q=3, t_hop=1.0, n_k=18)
assert r['q'] == 3 and len(r['chern_numbers']) == 3, r
assert r['chern_numbers'] == [1, -2, 1], f"phi=1/3 Chern numbers wrong: {r['chern_numbers']}"
assert r['chern_sum'] == 0, r['chern_sum']
assert all(isinstance(c, int) for c in r['chern_numbers']), "Chern numbers must be integers"
assert len(r['band_edges']) == 3
# Subbands are gapped and energy-ordered (max of band k <= min of band k+1, within mesh tol).
for k in range(2):
    assert r['band_edges'][k][1] <= r['band_edges'][k + 1][0] + 1e-9, r['band_edges']
# Analytic spectrum extent at phi=1/3 is |E| <= (1 + sqrt(3)) t = 2.73205... (independently
# confirmed by direct real-space Peierls-phase diagonalization; NOT 2*sqrt(3)).
assert abs(r['energy_max'] - (1.0 + np.sqrt(3.0))) < 0.02, r['energy_max']
assert abs(r['energy_min'] + (1.0 + np.sqrt(3.0))) < 0.02, r['energy_min']
# Open-gap Hall conductances equal the closed-form Diophantine t_f.
tref3, sub3 = diophantine(1, 3)
assert r['open_gaps'] == [1, 2], r['open_gaps']
assert r['gap_chern'] == {1: tref3[1], 2: tref3[2]}, (r['gap_chern'], tref3)

# --- Per-band selection API. ---
r2 = f(p=1, q=3, bands=1)
assert r2['selected_chern'] == 1, r2['selected_chern']
r3 = f(p=1, q=3, bands=[1, 2, 3])
assert r3['selected_chern'] == [1, -2, 1], r3['selected_chern']

# --- ODD q: all bands isolated -> per-subband Berry-curvature Cherns == Diophantine. ---
for (p, q) in [(1, 3), (1, 5), (2, 5), (1, 7), (2, 7), (3, 7)]:
    res = f(p=p, q=q, n_k=16)
    assert res['chern_sum'] == 0, (p, q, res['chern_sum'])
    assert len(res['chern_numbers']) == q
    assert all(isinstance(c, int) for c in res['chern_numbers']), (p, q, res['chern_numbers'])
    _, expect = diophantine(p, q)
    assert res['chern_numbers'] == expect, \
        f"phi={p}/{q}: Berry-curvature subband Cherns {res['chern_numbers']} != Diophantine {expect}"

# --- STRONGEST independent check, valid for EVERY rational flux (incl. even q where the
#     central band gap is closed): the cumulative Berry-curvature Hall conductance at every
#     OPEN gap must equal the closed-form Diophantine t_f. ---
for (p, q) in [(1, 3), (1, 4), (1, 5), (2, 5), (1, 6), (5, 6), (1, 7), (3, 7)]:
    if gcd(p, q) != 1:
        continue
    res = f(p=p, q=q, n_k=16)
    assert res['chern_sum'] == 0, (p, q, res['chern_sum'])
    tref, _ = diophantine(p, q)
    for fll, sigma in res['gap_chern'].items():
        assert isinstance(sigma, int), (p, q, fll, sigma)
        assert sigma == tref[fll], \
            f"phi={p}/{q}: FHS Hall conductance sigma({fll})={sigma} != Diophantine t={tref[fll]}"

# --- Even q (phi=1/4): the two central bands touch, so the central gap is NOT open; only the
#     f=1 and f=3 gaps survive, with Hall conductances +1 and -1 (Diophantine). ---
r4 = f(p=1, q=4, n_k=20)
assert r4['open_gaps'] == [1, 3], r4['open_gaps']
assert r4['gap_chern'] == {1: 1, 3: -1}, r4['gap_chern']
# central gap closed: band 1 top and band 2 bottom coincide near E=0.
assert abs(r4['band_edges'][1][1] - r4['band_edges'][2][0]) < 1e-3, r4['band_edges']

# --- Cross-check against the oracle's own Fukui-Hatsugai-Suzuki Chern helper on a 2-band model:
#     same plaquette construction must give the QWZ result C=-1 for u=1 (sanity of the method). ---
assert m.topo_chern_number_bz_fukui_hatsugai(1.0, n_k=20) == -1, "oracle FHS helper sanity"

# --- t_hop only rescales energy, never the topology. ---
ra = f(p=2, q=5, t_hop=1.0, n_k=14)
rb = f(p=2, q=5, t_hop=3.0, n_k=14)
assert ra['chern_numbers'] == rb['chern_numbers'], (ra['chern_numbers'], rb['chern_numbers'])
assert abs(rb['energy_max'] - 3.0 * ra['energy_max']) < 1e-6, "energy must scale with t"

# --- Reject non-coprime flux (not a genuine p/q). ---
try:
    f(p=2, q=4)
    raise AssertionError("should reject gcd(p,q) != 1")
except ValueError:
    pass

print("topo_hofstadter_spectrum_chern_numbers OK:",
      "phi=1/3 ->", f(p=1, q=3)['chern_numbers'],
      "| phi=2/5 ->", f(p=2, q=5)['chern_numbers'],
      "| gap_chern(1/4) =", f(p=1, q=4)['gap_chern'],
      "| Emax(1/3) =", round(f(p=1, q=3)['energy_max'], 5))
