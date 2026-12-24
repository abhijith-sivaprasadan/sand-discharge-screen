"""Bench test of sand conductivity: heated rod on the axis of a sand-filled tube.  See docs/BENCH_TEST_PLAN.md.

Axisymmetric conduction, upper half of the tube (symmetric about mid-height), rod heated evenly along its length.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import least_squares
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu


@dataclass(frozen=True)
class Rig:
    R: float = 0.0625            # inside radius of the tube [m]
    H: float = 0.300             # sand height = heated length [m]
    r_rod: float = 0.003
    k_rod: float = 4.6           # 6 x 0.5 mm stainless tube, sand filled, spread over the section
    rc_rod: float = 2.2e6
    Rc: float = 1e-3             # rod to sand contact [m2K/W], assumed
    h_side: float = 8.0          # still air, assumed [W/m2K]
    U_end: float = 1.0           # 30 mm foam and still air, assumed [W/m2K]


def simulate(rig: Rig, k, rho_c, power, hours, r_probe, dt=60.0, Nr=60, Nz=24):
    """power(t) in W.  Temperature rise above the room at mid-height: rod axis first, then each r_probe."""
    n1 = 6
    rf = np.concatenate([np.linspace(0, rig.r_rod, n1 + 1), np.geomspace(rig.r_rod, rig.R, Nr + 1)[1:]])
    w = 1.12 ** -np.arange(Nz)
    zf = np.concatenate([[0.0], np.cumsum(w) / w.sum()]) * rig.H / 2           # fine towards the end
    r, dr, dz = 0.5 * (rf[1:] + rf[:-1]), np.diff(rf), np.diff(zf)
    A = np.pi * np.diff(rf ** 2)
    K = np.where(r < rig.r_rod, rig.k_rod, k)
    C = np.where(r < rig.r_rod, rig.rc_rod, rho_c)
    M = len(r)
    res = np.log(rf[1:-1] / r[:-1]) / K[:-1] + np.log(r[1:] / rf[1:-1]) / K[1:]
    res[n1 - 1] += rig.Rc / rig.r_rod
    Gr = (2 * np.pi / res)[:, None] * dz
    Gz = (K * A)[:, None] / (0.5 * (dz[1:] + dz[:-1]))
    idx = np.arange(M * Nz).reshape(M, Nz)
    i, j = np.r_[idx[:-1].ravel(), idx[:, :-1].ravel()], np.r_[idx[1:].ravel(), idx[:, 1:].ravel()]
    g = np.r_[Gr.ravel(), Gz.ravel()]
    S = coo_matrix((np.r_[g, g], (np.r_[i, j], np.r_[j, i])), shape=(M * Nz,) * 2).tocsr()
    loss = np.zeros((M, Nz))
    loss[-1] += 2 * np.pi * dz / (np.log(rig.R / r[-1]) / k + 1.0 / (rig.h_side * rig.R))
    loss[:, -1] += A / (1.0 / rig.U_end + 0.5 * dz[-1] / K)
    cap = (C * A)[:, None] * dz
    lu = splu((diags((cap / dt + loss).ravel() + np.asarray(S.sum(1)).ravel()) - S).tocsc())
    src = np.where(r < rig.r_rod, A / (np.pi * rig.r_rod ** 2), 0.0)[:, None] * dz / rig.H      # per watt
    T, nt = np.zeros((M, Nz)), int(round(hours * 3600 / dt))
    out, lost, put = np.zeros((nt, 1 + len(r_probe))), 0.0, 0.0
    for n in range(nt):
        P = power((n + 0.5) * dt)
        T = lu.solve((cap / dt * T + src * P).ravel()).reshape(M, Nz)
        out[n] = np.r_[T[0, 0], np.interp(np.log(r_probe), np.log(r[n1:]), T[n1:, 0])]
        lost += (loss * T).sum() * dt
        put += (src * P).sum() * dt
    return dict(t=(np.arange(nt) + 1) * dt, T=out, closure=float((put - lost - (cap * T).sum()) / put))


def k_slope(t, T_rod, q, window):
    """Line-source method: k = q / (4 pi dT/dln t) over the window [s]."""
    m = (t >= window[0]) & (t <= window[1])
    return q / (4 * np.pi * np.polyfit(np.log(t[m]), T_rod[m], 1)[0])


def k_steady(T1, T2, r1, r2, q):
    """Steady radial method between two radii."""
    return q * np.log(r2 / r1) / (2 * np.pi * (T1 - T2))


def fit(rig, t, T_sand, power, r_probe, dt=60.0, start=(0.25, 1.35e6)):
    """k and rho c that best match all sand thermocouples; the outer film is fitted too, so the room does not matter."""
    from dataclasses import replace

    hours = t[-1] / 3600.0

    def err(x):
        p = np.exp(x)
        return (simulate(replace(rig, h_side=p[2]), p[0], p[1], power, hours, r_probe, dt)["T"][:, 1:] - T_sand).ravel()

    s = least_squares(err, np.log([*start, rig.h_side]), x_scale=0.1)
    return dict(zip(("k", "rho_c", "h_side"), map(float, np.exp(s.x))))
