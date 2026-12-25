import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
def align(ref, new):
    tree = cKDTree(ref)
    _, nb = tree.query(ref, k=10)
    N = ref[nb]
    N = N - N.mean(axis=1, keepdims=True)
    C = np.einsum('nki,nkj->nij', N, N)
    w, v = np.linalg.eigh(C)
    normals = v[:, :, 0]

    S = new[::20]
    Rt = np.eye(3)
    tt = np.zeros(3)
    last = 1e9
    for k in range(60):
        d, i = tree.query(S)
        keep = d < max(10 * 0.8**k, 1.0)
        Sk = S[keep]
        Q = ref[i][keep]
        n = normals[i][keep]
        A = np.hstack([np.cross(Sk, n), n])
        b = np.sum((Q - Sk) * n, axis=1)
        x = np.linalg.lstsq(A, b, rcond=None)[0]
        Rk = Rotation.from_rotvec(x[:3]).as_matrix()
        S = S @ Rk.T + x[3:]
        Rt = Rk @ Rt
        tt = Rk @ tt + x[3:]
        gap = d[keep].mean()
        if abs(last - gap) < 1e-4:
            break
        last = gap
    return Rt, tt, gap, keep.sum()
def merge(a, b):
    M = np.vstack([a, b])
    keys = np.floor(M / 0.5).astype(int)
    _, idx = np.unique(keys, axis=0, return_index=True)
    return M[idx]
if __name__ == '__main__':
    P = np.loadtxt('scans/scan_20261225_123326.ply', skiprows=7)
    a = np.radians(10)
    R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    c = np.array([0, 0, 275.0])
    t = np.array([3.0, -2.0, 4.0])
    rng = np.random.default_rng(0)
    noise = rng.normal(0, 0.1, P.shape)
    P2 = (P + noise - c) @ R.T + c + t
    P1 = P[P[:, 0] < 20]
    right = P[:, 0] > -20
    P2 = P2[right]
    truth = P[right]
    print(P1.shape, P2.shape)

    Rt, tt, gap, kept = align(P1, P2)
    print(np.degrees(np.arccos(np.clip((np.trace(Rt) - 1) / 2, -1, 1))), tt, gap, kept)
    P2a = P2 @ Rt.T + tt
    print('error', np.linalg.norm(P2a - truth, axis=1).mean())

    M = merge(P1, P2a)
    np.savetxt('scans/merged.ply', M, fmt='%.3f', comments='',
               header=f'ply\nformat ascii 1.0\nelement vertex {len(M)}\nproperty float x\nproperty float y\nproperty float z\nend_header')
    print(M.shape)