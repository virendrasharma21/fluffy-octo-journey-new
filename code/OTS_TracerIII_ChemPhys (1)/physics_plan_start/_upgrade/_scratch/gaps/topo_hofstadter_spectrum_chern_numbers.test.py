import numpy as np

# --- Canonical flux phi = 1/3: three magnetic subbands with Chern numbers [1, -2, 1] (TKNN). ---
r = m.topo_hofstadter_spectrum_chern_numbers(p=1, q=3, t_hop=1.0, n_k=18)
assert r['q'] == 3 and len(r['chern_numbers']) == 3, r
assert r['chern_numbers'] == [1, -2, 1], f"phi=1/3 Chern numbers wrong: {r['chern_numbers']}"
assert r['chern_sum'] == 0, r['chern_sum']
assert len(r['band_edges']) == 3
# Subbands are gapped and energy-ordered (max of band k <= min of band k+1, within mesh tol).
for k in range(2):
    assert r['band_edges'][k][1] <= r['band_edges'][k + 1][0] + 1e-9, r['band_edges']
# Spectrum extent at phi=1/3 is |E| <= 2*sqrt(3) t = 3.4641... (band touches at the corners).
assert abs(r['energy_max'] - 2.0 * np.sqrt(3.0)) < 0.05, r['energy_max']
assert abs(r['energy_min'] + 2.0 * np.sqrt(3.0)) < 0.05, r['energy_min']

# --- Per-band selection API. ---
r2 = m.topo_hofstadter_spectrum_chern_numbers(p=1, q=3, bands=1)
assert r2['selected_chern'] == 1, r2['selected_chern']
r3 = m.topo_hofstadter_spectrum_chern_numbers(p=1, q=3, bands=[1, 2, 3])
assert r3['selected_chern'] == [1, -2, 1], r3['selected_chern']

# --- Sum rule + Diophantine cross-check at several rational fluxes. ---
def diophantine_band_cherns(p, q):
    """TKNN/Wannier-Streda: gap r conductance t_r solves r = q*s + p*t, |t|<=q/2; C_band=t_r - t_{r-1}."""
    g = p * pow(p, -1, q) % q  # p^{-1} mod q  (since gcd(p,q)=1)
    t = [0]
    for rr in range(1, q):
        # t_r is the representative of (rr * g) mapped into (-q/2, q/2]
        tr = (rr * g) % q
        if tr > q / 2:
            tr -= q
        t.append(tr)
    return [t[k + 1] - t[k] for k in range(q - 1)] + [0 - t[q - 1]]

for (p, q) in [(1, 3), (1, 5), (2, 5), (1, 4)]:
    res = m.topo_hofstadter_spectrum_chern_numbers(p=p, q=q, n_k=16)
    assert res['chern_sum'] == 0, (p, q, res['chern_sum'])
    assert len(res['chern_numbers']) == q
    expect = diophantine_band_cherns(p, q)
    assert res['chern_numbers'] == expect, \
        f"phi={p}/{q}: Berry-curvature Cherns {res['chern_numbers']} != Diophantine {expect}"

print("topo_hofstadter_spectrum_chern_numbers OK",
      m.topo_hofstadter_spectrum_chern_numbers(p=1, q=3)['chern_numbers'])
