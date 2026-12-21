import numpy as np
# Topological phase |w| > |v|: Zak phase magnitude must be pi.
g_topo = m.cm_zak_phase_ssh(0.4, 1.0, n_k=600)
assert abs(abs(g_topo) - np.pi) < 1e-6, f"topological Zak phase != pi: {g_topo}"

# Trivial phase |v| > |w|: Zak phase must be 0.
g_triv = m.cm_zak_phase_ssh(1.0, 0.4, n_k=600)
assert abs(g_triv) < 1e-6, f"trivial Zak phase != 0: {g_triv}"

# Deeper into each phase, robust to the dimerisation strength.
assert abs(abs(m.cm_zak_phase_ssh(0.1, 1.0, n_k=400)) - np.pi) < 1e-5
assert abs(m.cm_zak_phase_ssh(1.0, 0.1, n_k=400)) < 1e-5
print("cm_zak_phase_ssh OK", g_topo, g_triv)
