import numpy as np

# Genuine BZ Berry-curvature integral (Fukui-Hatsugai-Suzuki) -> exact integer Chern numbers
# across the QWZ phase diagram, in the Asboth-Oroszlany-Palyi convention where the lower-band
# Chern number equals the d-vector skyrmion winding: C=-1 for 0<u<2, +1 for -2<u<0, 0 for |u|>2.
C_top_neg = cm_chern_qwz_bz(1.0, n_k=28)    # 0 < u < 2  -> C = -1
C_top_pos = cm_chern_qwz_bz(-1.0, n_k=28)   # -2 < u < 0 -> C = +1
C_top_neg2 = cm_chern_qwz_bz(1.5, n_k=28)   # 0 < u < 2  -> C = -1 (interior)
C_top_pos2 = cm_chern_qwz_bz(-0.5, n_k=28)  # -2 < u < 0 -> C = +1 (interior)
C_triv    = cm_chern_qwz_bz(3.0, n_k=28)    # |u| > 2    -> C =  0
C_triv2   = cm_chern_qwz_bz(-3.0, n_k=28)   # |u| > 2    -> C =  0

assert C_top_neg == -1, C_top_neg
assert C_top_pos == +1, C_top_pos
assert C_top_neg2 == -1, C_top_neg2
assert C_top_pos2 == +1, C_top_pos2
assert C_triv == 0, C_triv
assert C_triv2 == 0, C_triv2

# FHS is exact even on a coarse mesh: the same integers come out at a different (finer) n_k.
assert cm_chern_qwz_bz(1.0, n_k=40) == -1
assert cm_chern_qwz_bz(-1.0, n_k=21) == +1   # odd mesh too

# Independent cross-check: continuum skyrmion winding number of the unit d-vector,
# W = (1/4 pi) \int dhat . (d_kx dhat x d_ky dhat) d^2k, evaluated on a fine grid.
# In this convention the lower-band Chern number EQUALS W (same sign), so this is a genuine
# non-circular check against a different algorithm (real-space gradient quadrature vs lattice links).
def skyrmion_winding(u, N=600):
    ks = np.linspace(0.0, 2.0 * np.pi, N, endpoint=False)
    dk = ks[1] - ks[0]
    KX, KY = np.meshgrid(ks, ks, indexing='ij')
    dx = np.sin(KX); dy = np.sin(KY); dz = u + np.cos(KX) + np.cos(KY)
    d = np.stack([dx, dy, dz], axis=-1)
    nrm = np.linalg.norm(d, axis=-1, keepdims=True)
    dhat = d / nrm
    ddx = np.gradient(dhat, dk, axis=0)
    ddy = np.gradient(dhat, dk, axis=1)
    cross = np.cross(ddx, ddy, axis=-1)
    integrand = np.sum(dhat * cross, axis=-1)
    return integrand.sum() * dk * dk / (4.0 * np.pi)

# Away from the gap-closing points u=0,+/-2 the continuum winding converges cleanly to the integer
# and matches the FHS Chern number with the SAME sign.
assert abs(skyrmion_winding(1.0) - (-1.0)) < 0.02, skyrmion_winding(1.0)
assert abs(skyrmion_winding(-1.0) - (+1.0)) < 0.02, skyrmion_winding(-1.0)
assert abs(skyrmion_winding(3.0) - 0.0) < 0.02, skyrmion_winding(3.0)
assert round(skyrmion_winding(1.0)) == C_top_neg, (skyrmion_winding(1.0), C_top_neg)
assert round(skyrmion_winding(-1.0)) == C_top_pos, (skyrmion_winding(-1.0), C_top_pos)

# Total Berry flux over the closed torus must be 2*pi*C (Gauss-Bonnet / quantization),
# and the per-plaquette flux array integrates to exactly the returned integer.
C2, Farr = cm_chern_qwz_bz(1.0, n_k=28, return_curvature=True)
assert C2 == -1
assert Farr.shape == (28, 28)
assert abs(Farr.sum() / (2.0 * np.pi) - (-1.0)) < 1e-6, Farr.sum() / (2.0 * np.pi)
C3, Farr3 = cm_chern_qwz_bz(-1.0, n_k=28, return_curvature=True)
assert abs(Farr3.sum() / (2.0 * np.pi) - (+1.0)) < 1e-6, Farr3.sum() / (2.0 * np.pi)

# The two nontrivial phases carry opposite Chern numbers (the gap closes at u=0 where C jumps by 2).
assert C_top_neg == -C_top_pos

print("OK cm_chern_qwz_bz: C(u=1)=%d, C(u=-1)=%d, C(u=1.5)=%d, C(u=3)=%d; "
      "skyrmion(u=1)=%.4f == C" % (C_top_neg, C_top_pos, C_top_neg2, C_triv,
                                   skyrmion_winding(1.0)))
