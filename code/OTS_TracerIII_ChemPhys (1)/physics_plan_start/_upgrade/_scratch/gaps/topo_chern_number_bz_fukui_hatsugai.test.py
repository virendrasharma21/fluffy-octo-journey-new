# QWZ two-band model: C = -1 for 0<u<2, +1 for -2<u<0, 0 for |u|>2 (exact integers).
C_topo = topo_chern_number_bz_fukui_hatsugai(1.0, n_k=24)
C_topo_neg = topo_chern_number_bz_fukui_hatsugai(-1.0, n_k=24)
C_trivial = topo_chern_number_bz_fukui_hatsugai(3.0, n_k=20)
C_trivial2 = topo_chern_number_bz_fukui_hatsugai(-2.5, n_k=20)

assert isinstance(C_topo, int), f"Chern number must be a Python int, got {type(C_topo)}"
assert C_topo == -1, f"expected C=-1 for u=1 (QWZ topological), got {C_topo}"
assert C_topo_neg == 1, f"expected C=+1 for u=-1, got {C_topo_neg}"
assert C_trivial == 0, f"expected C=0 for u=3 (trivial), got {C_trivial}"
assert C_trivial2 == 0, f"expected C=0 for u=-2.5 (trivial), got {C_trivial2}"

# Robustness: the quantized integer must be independent of grid resolution inside a phase.
assert topo_chern_number_bz_fukui_hatsugai(1.0, n_k=16) == -1
assert topo_chern_number_bz_fukui_hatsugai(0.7, n_k=32) == -1
print("OK chern:", C_topo, C_topo_neg, C_trivial, C_trivial2)
