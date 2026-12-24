"""Fluid marched along a buried pipe, with a radial sand cell around every segment.  See gates/GATE8_SPEC.md."""
from __future__ import annotations

import numpy as np
from scipy.linalg import solve_banded


def cell_radius(volume, length, r_i):
    """Outer radius of the annulus that holds `volume` of sand along `length` of pipe."""
    return float(np.sqrt(volume / (np.pi * length) + r_i ** 2))


def discharge(h, mcp, Tin, k, rho_c, r_i, R, L, T0, t_end, dt, nz=40, N=120, grade=1.03):
    """Discharge a store at T0 with fluid of capacity rate mcp [W/K] entering at Tin.

    h: film coefficient on the pipe surface at r_i.  Backward Euler in time, fluid quasi-steady.
    Within a segment the wall-side sand temperature is uniform and the fluid relaxes exponentially.
    """
    w = grade ** np.arange(N)
    rf = r_i + (R - r_i) * np.concatenate([[0.0], np.cumsum(w) / w.sum()])
    rc = 0.5 * (rf[1:] + rf[:-1])
    C = rho_c * np.pi * (rf[1:] ** 2 - rf[:-1] ** 2)
    G = 2.0 * np.pi * k / np.log(rc[1:] / rc[:-1])
    Gin = 1.0 / (1.0 / (2.0 * np.pi * r_i * h) + np.log(rc[0] / r_i) / (2.0 * np.pi * k))
    ab = np.zeros((3, N))
    ab[0, 1:] = ab[2, :-1] = -G
    ab[1] = C / dt
    ab[1, :-1] += G
    ab[1, 1:] += G
    b = solve_banded((1, 1), ab, np.eye(N)[:, 0])        # response of the cell to 1 W/m drawn at the pipe
    dz = L / nz
    K = mcp / dz * (1.0 - np.exp(-Gin * dz / mcp))       # W/m per kelvin between first cell and segment inlet
    T = np.full((N, nz), float(T0))
    nt = int(round(t_end / dt))
    t, Tout, Q, Tmean = (np.zeros(nt) for _ in range(4))
    for n in range(nt):
        a = solve_banded((1, 1), ab, (C / dt)[:, None] * T)
        Tf, q = Tin, np.zeros(nz)
        for j in range(nz):
            q[j] = K * (a[0, j] - Tf) / (1.0 + K * b[0])
            Tf += q[j] * dz / mcp
        T = a - b[:, None] * q[None, :]
        t[n], Tout[n], Q[n] = (n + 1) * dt, Tf, q.sum() * dz
        Tmean[n] = (C[:, None] * T).sum() / (C.sum() * nz)
    E = np.cumsum(Q) * dt
    lost = (C[:, None] * (T0 - T)).sum() * dz
    return {"t": t, "Tout": Tout, "Q": Q, "E": E, "T_mean": Tmean, "closure": float(E[-1] / lost - 1.0)}


def section_2d(k, rho_c, r_i, T0, Tw, t_end, dt, side=0.5, cols=5, rows=3, pitch=(0.100, 0.120), n=250):
    """Square sand section with cols x rows pipes held at Tw.  Returns t and heat drawn per metre [J/m].

    Uses the symmetry of the centred array: one quarter, square cells, pipes as cells held at Tw.  The pipe
    outline is stepped, so the drawn heat is compared with a single cell solved in the same way.
    """
    from scipy.sparse import coo_matrix, diags
    from scipy.sparse.linalg import splu

    h = side / n
    m = n // 2
    x = (np.arange(m) + 0.5) * h                          # from the centre lines outwards
    X, Y = np.meshgrid(x, x, indexing="ij")
    cx = (np.arange(cols) - (cols - 1) / 2) * pitch[0]
    cy = (np.arange(rows) - (rows - 1) / 2) * pitch[1]
    pipe = np.zeros_like(X, bool)
    for a in cx:
        for c in cy:
            pipe |= (X - a) ** 2 + (Y - c) ** 2 < r_i ** 2
    idx = np.arange(m * m).reshape(m, m)
    i = np.concatenate([idx[:-1].ravel(), idx[:, :-1].ravel()])
    j = np.concatenate([idx[1:].ravel(), idx[:, 1:].ravel()])
    fixed = pipe.ravel()
    g = np.full(len(i), float(k))                         # square cells: conductance per metre depth = k
    A = coo_matrix((np.r_[g, g], (np.r_[i, j], np.r_[j, i])), shape=(m * m, m * m)).tocsr()
    Lap = diags(np.asarray(A.sum(1)).ravel()) - A
    cap = rho_c * h * h
    free = np.where(~fixed)[0]
    M = (diags(np.full(len(free), cap / dt)) + Lap[free][:, free]).tocsc()
    to_pipe = np.asarray(A[free][:, np.where(fixed)[0]].sum(1)).ravel()
    lu = splu(M)
    T = np.full(len(free), float(T0))
    nt = int(round(t_end / dt))
    E = np.zeros(nt)
    for s in range(nt):
        T = lu.solve(cap / dt * T + to_pipe * Tw)
        E[s] = 4.0 * cap * (T0 - T).sum()
    return {"t": (np.arange(nt) + 1) * dt, "E": E, "sand_area": 4.0 * len(free) * h * h}
