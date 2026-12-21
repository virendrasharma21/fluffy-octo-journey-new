import numpy as np

# Genuine BZ Berry-curvature integral -> exact integer Chern numbers across the QWZ phase diagram.
C_top_neg = cm_chern_qwz_bz(1.0, n_k=28)    # 0 < u < 2  -> C = -1
C_top_pos = cm_chern_qwz_bz(-1.0, n_k=28)   # -2 < u < 0 -> C = +1
C_triv    = cm_chern_qwz_bz(3.0, n_k=28)    # |u| > 2    -> C =  0
C_triv2   = cm_chern_qwz_bz(-3.0, n_k=28)   # |u| > 2    -> C =  0

assert C_top_neg == -1, C_top_neg
assert C_top_pos == +1, C_top_pos
assert C_triv == 0, C_triv
assert C_triv2 == 0, C_triv2

# Independent cross-check: continuum skyrmion winding number of the unit d-vector,
# C_skyrmion = (1/4 pi) \int dhat . (d_kx dhat x d_ky dhat) d^2k, evaluated on a fine grid.
def skyrmion_winding(u, N=400):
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

assert abs(skyrmion_winding(1.0) - (-1.0)) < 0.05, skyrmion_winding(1.0)
assert abs(skyrmion_winding(-1.0) - (+1.0)) < 0.05, skyrmion_winding(-1.0)

# Total Berry flux over the closed torus must be 2*pi*C (Gauss-Bonnet / quantization).
C2, F = cm_chern_qwz_bz(1.0, n_k=28, return_curvature=True)
assert C2 == -1
assert abs(F.sum() / (2.0 * np.pi) - (-1.0)) < 1e-6, F.sum() / (2.0 * np.pi)

print("OK cm_chern_qwz_bz: C(u=1)=%d, C(u=-1)=%d, C(u=3)=%d; skyrmion(u=1)=%.4f"
      % (C_top_neg, C_top_pos, C_triv, skyrmion_winding(1.0)))
