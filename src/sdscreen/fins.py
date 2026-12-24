"""Buried pipe with or without fins: 2-D transient conduction in one repeating cell.  See gates/GATE9_SPEC.md.

Rows run outwards along the radius, columns away from the fin.  Column 0 is half the fin thickness wide:
metal out to the fin tip, sand beyond it.  Annular fins repeat along the pipe (r-z), radial fins around it (r-theta).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu


@dataclass(frozen=True)
class Fins:
    kind: str = "none"          # "none", "annular" or "radial"
    n: int = 0                  # radial: fins around the pipe
    pitch: float = 0.0          # annular: spacing along the pipe [m]
    t: float = 0.0              # thickness [m]
    length: float = 0.0         # from pipe surface to tip [m]
    k: float = 390.0
    rho_c: float = 8900.0 * 385.0

    def volume_per_m(self, r_i):
        """Metal volume per metre of pipe [m3/m]."""
        if self.kind == "annular":
            return np.pi * ((r_i + self.length) ** 2 - r_i ** 2) * self.t / self.pitch
        return self.n * self.t * self.length if self.kind == "radial" else 0.0


class Cell:
    """All conductances and heat capacities are per metre of pipe."""

    def __init__(self, r_i, R, k, rho_c, fins=Fins(), Nr=100, Nt=24, grade_r=1.03, grade_t=1.12):
        self.r_i, self.R, self.fins = r_i, R, fins
        finned = fins.kind != "none"
        w = grade_r ** np.arange(Nr)
        rf = r_i + (R - r_i) * np.concatenate([[0.0], np.cumsum(w) / w.sum()])
        if finned:                                        # put a cell face on the fin tip
            j = int(np.argmin(np.abs(rf - (r_i + fins.length))))
            rf[j] = r_i + fins.length
        self.rf, self.r = rf, 0.5 * (rf[1:] + rf[:-1])
        g = grade_t ** np.arange(Nt)
        g = g / g.sum()

        def widths(r):                                    # extent of each column at radius r, summed over the pipe
            r = np.atleast_1d(r)
            if not finned:
                return (2.0 * np.pi * r)[:, None]
            if fins.kind == "annular":
                half, gap, scale = fins.t / 2, fins.pitch / 2 - fins.t / 2, 2.0 / fins.pitch * 2.0 * np.pi * r
                return scale[:, None] * np.concatenate([[half], gap * g])[None, :]
            half = fins.t / 2
            gap = np.pi * r / fins.n - half
            return 2.0 * fins.n * np.column_stack([np.full(len(r), half), gap[:, None] * g[None, :]])

        dr = np.diff(rf)
        W, Wf = widths(self.r), widths(rf)
        M = W.shape[1]
        K = np.full((Nr, M), float(k))
        C = np.full((Nr, M), float(rho_c))
        if finned:
            metal = self.r < r_i + fins.length
            K[metal, 0], C[metal, 0] = fins.k, fins.rho_c
        self.V = W * dr[:, None]
        self.C = C * self.V
        self.shape = (Nr, M)
        Gr = Wf[1:-1] / (0.5 * dr[:-1, None] / K[:-1] + 0.5 * dr[1:, None] / K[1:])
        idx = np.arange(Nr * M).reshape(Nr, M)
        i, j, c = [idx[:-1].ravel()], [idx[1:].ravel()], [Gr.ravel()]
        if M > 1:
            # copies: number of half-cells per metre of pipe; true width of one column in one half-cell = W / copies / depth
            if fins.kind == "annular":
                copies, depth = 2.0 / fins.pitch, 2.0 * np.pi * self.r
            else:
                copies, depth = 2.0 * fins.n, np.ones(Nr)
            x = W / copies / depth[:, None]
            Gt = copies * (depth * dr)[:, None] / (0.5 * x[:, :-1] / K[:, :-1] + 0.5 * x[:, 1:] / K[:, 1:])
            i.append(idx[:, :-1].ravel()); j.append(idx[:, 1:].ravel()); c.append(Gt.ravel())
        i, j, c = map(np.concatenate, (i, j, c))
        n = Nr * M
        A = coo_matrix((np.r_[c, c], (np.r_[i, j], np.r_[j, i])), shape=(n, n)).tocsr()
        self.Lap = diags(np.asarray(A.sum(1)).ravel()) - A
        self._wall = (Wf[0], 0.5 * dr[0] / K[0])          # pipe surface: width and half-cell resistance
        self._outer = (Wf[-1], 0.5 * dr[-1] / K[-1])

    def operator(self, dt, h, U_side=0.0, U_end=0.0, H=1.0, Rc=0.0):
        """Factorised backward-Euler step for pipe film coefficient h and losses to the room."""
        Nr, M = self.shape
        gin, gout = np.zeros((Nr, M)), np.zeros((Nr, M))
        gin[0] = self._wall[0] / (1.0 / h + Rc + self._wall[1])
        gout += U_end * 2.0 / H * self.V / 1.0
        if U_side > 0:
            gout[-1] += self._outer[0] / (1.0 / U_side + self._outer[1])
        A = (diags((self.C / dt + gin + gout).ravel()) + self.Lap).tocsc()
        return {"lu": splu(A), "gin": gin, "gout": gout, "dt": dt}

    def step(self, op, T, Tf, Troom=0.0):
        rhs = self.C / op["dt"] * T + op["gin"] * Tf + op["gout"] * Troom
        Tn = op["lu"].solve(rhs.ravel()).reshape(self.shape)
        q_pipe = float((op["gin"] * (Tn - Tf)).sum())     # W per metre into the fluid
        q_room = float((op["gout"] * (Tn - Troom)).sum())
        return Tn, q_pipe, q_room

    def probe(self, T, r):
        """Temperature at radius r, mid-way between fins."""
        return np.interp(r, self.r, T[:, -1])


def surface_drop(cell, t_end, dt, Rc_fin=0.0):
    """Pipe surface temperature drop per W/m drawn, at a constant heat rate.  Returns t, theta [K m/W], closure.

    The pipe surface is isothermal; its temperature is solved each step so that exactly 1 W/m leaves the cell.
    Rc_fin: extra resistance at the fin root [m2K/W].
    """
    gin = np.zeros(cell.shape)
    R = np.full(cell.shape[1], 1e-12) + cell._wall[1]
    if cell.fins.kind != "none":
        R[0] += Rc_fin
    gin[0] = cell._wall[0] / R
    lu = splu((diags((cell.C / dt + gin).ravel()) + cell.Lap).tocsc())
    s = lu.solve(gin.ravel()).reshape(cell.shape)          # response to a unit pipe temperature
    denom = float((gin * (s - 1.0)).sum())
    T = np.zeros(cell.shape)
    nt = int(round(t_end / dt))
    theta = np.zeros(nt)
    for n in range(nt):
        a = lu.solve((cell.C / dt * T).ravel()).reshape(cell.shape)
        Tp = (1.0 - float((gin * a).sum())) / denom        # sum gin (T - Tp) = 1
        T = a + Tp * s
        theta[n] = -Tp
    drawn = nt * dt
    return {"t": (np.arange(nt) + 1) * dt, "theta": theta, "closure": float(-(cell.C * T).sum() / drawn - 1.0)}


def surface_drop_long_time(k, rho_c, r_i, R, t):
    """Closed form for the plain annulus once the profile is established (t > about 0.3 R^2/alpha)."""
    a2, b2 = r_i ** 2, R ** 2
    shape = b2 ** 2 * np.log(R / r_i) / (b2 - a2) ** 2 - (3 * b2 - a2) / (4 * (b2 - a2))
    return t / (rho_c * np.pi * (b2 - a2)) + shape / (2 * np.pi * k)
