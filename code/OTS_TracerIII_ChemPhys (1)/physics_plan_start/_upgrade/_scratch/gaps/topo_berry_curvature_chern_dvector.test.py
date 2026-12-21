# Qi-Wu-Zhang two-band model: d(k) = (sin kx, sin ky, M - cos kx - cos ky).
# Lower-band Chern number must quantize: C=+1 for 0<M<2 (topological), 0 for M>2, -1 for -2<M<0.
def qwz(Mp):
    return lambda kx, ky: [math.sin(kx), math.sin(ky), Mp - math.cos(kx) - math.cos(ky)]

res_topo = m.topo_berry_curvature_chern_dvector(qwz(1.0), nk=140, band='lower')
assert res_topo['chern'] == 1, res_topo
assert abs(res_topo['chern_raw'] - 1.0) < 1e-3, res_topo          # integral really lands on the integer
assert res_topo['max_abs_curvature'] > 0.0

res_triv = m.topo_berry_curvature_chern_dvector(qwz(3.0), nk=140, band='lower')
assert res_triv['chern'] == 0, res_triv
assert abs(res_triv['chern_raw']) < 1e-3, res_triv

res_neg = m.topo_berry_curvature_chern_dvector(qwz(-1.0), nk=140, band='lower')
assert res_neg['chern'] == -1, res_neg

# Upper band must carry the opposite Chern number (total over both bands = 0).
res_up = m.topo_berry_curvature_chern_dvector(qwz(1.0), nk=140, band='upper')
assert res_up['chern'] == -1, res_up
assert res_topo['chern'] + res_up['chern'] == 0

# Cross-check against the existing link-variable Chern routine (consistent up to overall sign).
def H_qwz(kx, ky, Mp=1.0):
    sx = np.array([[0, 1], [1, 0]], complex)
    sy = np.array([[0, -1j], [1j, 0]], complex)
    sz = np.array([[1, 0], [0, -1]], complex)
    return math.sin(kx) * sx + math.sin(ky) * sy + (Mp - math.cos(kx) - math.cos(ky)) * sz
C_link, _ = m.chern_number_hall_conductance(lambda kx, ky: H_qwz(kx, ky, 1.0), band=0, nk=60)
assert abs(C_link) == abs(res_topo['chern']) == 1, (C_link, res_topo['chern'])
print("topo_berry_curvature_chern_dvector OK: C(M=1)=%d raw=%.5f, C(M=3)=%d, C(M=-1)=%d, link|C|=%d"
      % (res_topo['chern'], res_topo['chern_raw'], res_triv['chern'], res_neg['chern'], abs(C_link)))
