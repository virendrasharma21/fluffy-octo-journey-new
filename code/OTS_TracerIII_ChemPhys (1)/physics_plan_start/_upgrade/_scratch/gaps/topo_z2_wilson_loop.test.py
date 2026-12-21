# Test the BHZ Z2 invariant from Wilson-loop / Wannier-charge-center winding.
import numpy as np
f = m.topo_z2_wilson_loop

# (1) Phase diagram: topological (nu=1) for 0<M/B<4, trivial (nu=0) for M/B<0.
nu_topo_1 = f(1.0)
nu_topo_2 = f(2.0)
nu_trivial = f(-1.0)
assert nu_topo_1 == 1, f"expected Z2=1 (topological) at M=1, got {nu_topo_1}"
assert nu_topo_2 == 1, f"expected Z2=1 (topological) at M=2, got {nu_topo_2}"
assert nu_trivial == 0, f"expected Z2=0 (trivial) at M=-1, got {nu_trivial}"

# (2) The invariant must JUMP across the gap-closing band inversion at M=0.
assert f(0.5) != f(-0.5), "Z2 must change across the M=0 gap-closing transition"

# (3) Returns a clean integer in {0,1}.
for val in (f(1.5), f(-2.0)):
    assert val in (0, 1), f"Z2 must be 0 or 1, got {val}"

# (4) Cross-check against the live oracle's Fukui-Hatsugai-Suzuki Chern integrator applied
#     to the spin-UP block alone: |C_up| mod 2 must equal the Wilson-loop Z2 (block-diagonal
#     BHZ => spin-Chern parity = Z2). This validates the WCC winding by an independent route.
sx = np.array([[0, 1], [1, 0]], complex)
sy = np.array([[0, -1j], [1j, 0]], complex)
sz = np.array([[1, 0], [0, -1]], complex)

def h_up(M):
    return lambda kx, ky: (np.sin(kx) * sx + np.sin(ky) * sy
                           + (M - 2.0 * (2.0 - np.cos(kx) - np.cos(ky))) * sz)

C_topo, _ = m.chern_number_hall_conductance(h_up(1.0), nk=60)
C_triv, _ = m.chern_number_hall_conductance(h_up(-1.0), nk=60)
assert abs(C_topo) % 2 == f(1.0), f"spin-Chern parity {C_topo} disagrees with Z2 at M=1"
assert abs(C_triv) % 2 == f(-1.0), f"spin-Chern parity {C_triv} disagrees with Z2 at M=-1"

print("Z2(M=1)=", nu_topo_1, " Z2(M=2)=", nu_topo_2, " Z2(M=-1)=", nu_trivial,
      "| spin-Chern C_up(M=1)=", C_topo)
