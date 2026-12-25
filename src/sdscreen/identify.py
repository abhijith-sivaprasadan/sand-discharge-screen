"""Gate 14: the Gate 9 cell with contact, fin-joint and sensor effects, for comparison with curves.  See gates/GATE14_SPEC.md."""
from __future__ import annotations

import numpy as np
from scipy.sparse import coo_matrix, diags, lil_matrix
from scipy.sparse.linalg import splu

from .fins import Cell, Fins


class ContactCell(Cell):
    """`Rc` [m2K/W] between sand and metal on the pipe, `Rf` on the fin faces (default: same); `Rj` between fin and pipe."""

    def __init__(self, r_i, R, k, rho_c, fins=Fins(), Rc=0.0, Rj=0.0, Rf=None, **kw):
        super().__init__(r_i, R, k, rho_c, fins, **kw)
        self.Rc, self.Rj = Rc, Rj
        f = self.fins
        Rf = Rc if Rf is None else Rf
        if f.kind == "none" or Rf == 0.0:
            return
        Nr, M = self.shape
        dr = np.diff(self.rf)
        W = self.V / dr[:, None]
        if f.kind == "annular":
            copies, depth = 2.0 / f.pitch, 2.0 * np.pi * self.r
        else:
            copies, depth = 2.0 * f.n, np.ones(Nr)
        x = W / copies / depth[:, None]
        m = np.where(self.r < self.r_i + f.length)[0]
        area = copies * (depth * dr)[m]
        res = 0.5 * x[m, 0] / f.k + 0.5 * x[m, 1] / k
        d = area / (res + Rf) - area / res                 # change in conductance, fin face to sand
        i, j = m * M, m * M + 1
        n = Nr * M
        self.Lap = self.Lap + coo_matrix((np.r_[-d, -d, d, d], (np.r_[i, j, i, j], np.r_[j, i, i, j])), shape=(n, n)).tocsr()

    def operator(self, dt, h, U_side, U_end, H):
        Nr, M = self.shape
        gin, gout = np.zeros((Nr, M)), U_end * 2.0 / H * self.V
        R = np.full(M, self.Rc)
        if self.fins.kind != "none":
            R[0] = self.Rj
        gin[0] = self._wall[0] / (1.0 / h + R + self._wall[1])
        if U_side > 0:
            gout[-1] += self._outer[0] / (1.0 / U_side + self._outer[1])
        A = (diags((self.C / dt + gin + gout).ravel()) + self.Lap).tocsc()
        return {"lu": splu(A), "gin": gin, "gout": gout, "dt": dt}

    def sensors(self, radii, sheath=0.0, place=1.0):
        """Weights (one row per sensor) on the cell temperatures, and the weight left for the room."""
        Nr, M = self.shape
        W = self.V / np.diff(self.rf)[:, None]
        mid = (np.cumsum(W, 1) - 0.5 * W) / W.sum(1, keepdims=True)     # 0 at the fin, 1 mid-way
        P, room = lil_matrix((len(radii), Nr * M)), np.zeros(len(radii))
        for q, r0 in enumerate(radii):
            if sheath > 0:
                e = np.linspace(0, 8, 401)
                w = np.exp(-e[:-1]) - np.exp(-e[1:])
                w, s = w / w.sum(), 0.5 * (e[1:] + e[:-1]) * sheath
            else:
                w, s = np.ones(1), np.zeros(1)
            for wi, r in zip(w, r0 + s):
                if r > self.R:
                    room[q] += wi
                    continue
                i = int(np.clip(np.searchsorted(self.r, r) - 1, 0, Nr - 2))
                a = float(np.clip((r - self.r[i]) / (self.r[i + 1] - self.r[i]), 0, 1))
                for ii, b in ((i, 1 - a), (i + 1, a)):
                    if M == 1:
                        P[q, ii] += wi * b
                        continue
                    j = int(np.clip(np.searchsorted(mid[ii], place) - 1, 0, M - 2))
                    c = float(np.clip((place - mid[ii, j]) / (mid[ii, j + 1] - mid[ii, j]), 0, 1))
                    P[q, ii * M + j] += wi * b * (1 - c)
                    P[q, ii * M + j + 1] += wi * b * c
        return P.tocsr(), room


def run(cell, sensors, T0, Troom, phases, U_side, U_end, H, dt=120.0):
    """phases: list of (hours, film coefficient, water temperature as function of hours).

    Returns [(t in hours, readings)] per phase and the relative energy balance."""
    P, room = sensors
    T = np.full(cell.shape, float(T0)).ravel()
    C = cell.C.ravel()
    E0, flow, out = float(C @ T), 0.0, []
    for hours, h, water in phases:
        n = max(1, int(np.ceil(hours * 3600.0 / dt - 1e-9)))
        step = hours * 3600.0 / n
        op = cell.operator(step, h, U_side, U_end, H)
        gin, gout, cap = op["gin"].ravel(), op["gout"].ravel(), C / step
        t = np.arange(n + 1) * hours / n
        y = np.empty((n + 1, P.shape[0]))
        y[0] = P @ T + room * Troom
        for i in range(n):
            Tf = water(t[i + 1])
            T = op["lu"].solve(cap * T + gin * Tf + gout * Troom)
            flow += step * float(gin @ (T - Tf) + gout @ (T - Troom))
            y[i + 1] = P @ T + room * Troom
        out.append((t, y))
    return out, (float(C @ T) - E0 + flow) / float((C * 49.0).sum())
