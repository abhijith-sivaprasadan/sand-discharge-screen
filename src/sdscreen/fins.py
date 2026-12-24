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
