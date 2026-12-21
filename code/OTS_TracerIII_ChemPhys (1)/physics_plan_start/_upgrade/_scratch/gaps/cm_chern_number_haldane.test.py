import numpy as np
# Topological regime: t2 sin(phi) > |M|/(3 sqrt(3))  -> C = -sgn(sin phi) = -1 for phi=+pi/2.
C_topo = m.cm_chern_number_haldane(t1=1.0, t2=0.1, m_stagger=0.0, phi=np.pi/2, n_k=48)
assert C_topo == -1, f"expected C=-1 in topological phase, got {C_topo}"

# Opposite flux phase flips the sign.
C_flip = m.cm_chern_number_haldane(t1=1.0, t2=0.1, m_stagger=0.0, phi=-np.pi/2, n_k=48)
assert C_flip == +1, f"expected C=+1 for phi=-pi/2, got {C_flip}"

# Large staggered mass drives the system trivial (gap closes then reopens with C=0).
C_triv = m.cm_chern_number_haldane(t1=1.0, t2=0.1, m_stagger=1.0, phi=np.pi/2, n_k=48)
assert C_triv == 0, f"expected C=0 in trivial phase, got {C_triv}"

# No T-breaking (phi=0) with a mass gap -> trivial band insulator, C=0.
# (phi=0 AND M=0 is gapless graphene, where C is undefined; use M!=0 to define a clean gap.)
C_phi0 = m.cm_chern_number_haldane(t1=1.0, t2=0.1, m_stagger=0.5, phi=0.0, n_k=48)
assert C_phi0 == 0, f"expected C=0 at phi=0 (trivial), got {C_phi0}"
print("cm_chern_number_haldane OK", C_topo, C_flip, C_triv, C_phi0)
