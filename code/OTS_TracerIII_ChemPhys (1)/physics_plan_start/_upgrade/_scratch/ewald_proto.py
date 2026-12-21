import numpy as np
from scipy import special

def madelung_alpha(basis_charges, basis_positions, lattice_vectors, r0, eta=None, n_real=8, n_recip=8):
    q = np.asarray(basis_charges, float)
    pos = np.asarray(basis_positions, float)          # Cartesian, in same length units as lattice
    A = np.asarray(lattice_vectors, float)            # rows = a1,a2,a3
    V = abs(np.linalg.det(A))
    B = 2 * np.pi * np.linalg.inv(A).T                # reciprocal rows = b1,b2,b3
    if eta is None:
        eta = np.sqrt(np.pi) / V**(1.0 / 3.0)         # ~ optimal width
    nat = len(q)

    # ---- real space: 0.5 sum_{i,j,R} q_i q_j erfc(eta r)/r, exclude self (i=j,R=0) ----
    E_real = 0.0
    rng = range(-n_real, n_real + 1)
    for n1 in rng:
        for n2 in rng:
            for n3 in rng:
                R = n1 * A[0] + n2 * A[1] + n3 * A[2]
                for i in range(nat):
                    for j in range(nat):
                        d = pos[i] - pos[j] + R
                        r = np.linalg.norm(d)
                        if r < 1e-12:
                            continue
                        E_real += q[i] * q[j] * special.erfc(eta * r) / r
    E_real *= 0.5

    # ---- reciprocal space: 0.5 (4pi/V) sum_{G!=0} exp(-G^2/4eta^2)/G^2 |S(G)|^2 ----
    E_recip = 0.0
    rng2 = range(-n_recip, n_recip + 1)
    for m1 in rng2:
        for m2 in rng2:
            for m3 in rng2:
                if m1 == 0 and m2 == 0 and m3 == 0:
                    continue
                G = m1 * B[0] + m2 * B[1] + m3 * B[2]
                G2 = G @ G
                S = np.sum(q * np.exp(1j * (pos @ G)))
                E_recip += np.exp(-G2 / (4 * eta**2)) / G2 * (S.real**2 + S.imag**2)
    E_recip *= 0.5 * 4 * np.pi / V

    # ---- self energy ----
    E_self = -eta / np.sqrt(np.pi) * np.sum(q**2)

    E_tot = E_real + E_recip + E_self           # in units of 1/length (energy * 4pi eps0 / e^2)
    n_pairs = nat / 2.0                          # ion pairs per cell
    E_per_pair = E_tot / n_pairs                 # = -alpha / r0  (for z+=z-=1)
    alpha = -E_per_pair * r0
    return alpha, E_tot


# NaCl: FCC, a; Na at FCC sites, Cl at FCC + (a/2,0,0). r0 = a/2
a = 1.0
A = a * np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
fcc = a * np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]])
na = fcc
cl = fcc + a * np.array([0.5, 0, 0])
pos = np.vstack([na, cl])
charges = np.array([1, 1, 1, 1, -1, -1, -1, -1], float)
for nr in [6, 8, 10]:
    al, et = madelung_alpha(charges, pos, A, a / 2.0, n_real=nr, n_recip=nr)
    print(f"NaCl n={nr}: alpha = {al:.6f}  (expect 1.747565)")
