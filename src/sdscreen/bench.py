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


def readings(rig, x, power, hours, r_probe, **mesh):
    """What the sensors would read (rise above the room, rod first) for the unknowns x in the order fit_joint uses.

    x: log k, log rho c, log Rc, log h_side; rod heat capacity and power (relative); radius shifts [m]; offsets [K].
    """
    from dataclasses import replace

    m = len(r_probe)
    k, c, Rc, h = np.exp(x[:4])
    r = simulate(replace(rig, Rc=Rc, h_side=h, rc_rod=rig.rc_rod * (1 + x[4])), k, c, power, hours, r_probe + x[6:6 + m], **mesh)
    return r["t"], (1 + x[5]) * r["T"], x[6 + m:]


def fit_joint(rig, t, T, power, r_probe, noise=0.1, start=(0.25, 1.35e6, 5e-3), n=24, **mesh):
    """k, rho c and contact from the rod and the sand sensors together (Gate 15).  T: rod first, then each r_probe.

    Sensor radii (0.5 mm), offsets (0.1 K), power (1.4 %) and rod heat capacity (5 %) may move within those spreads.
    """
    mesh, m = dict(dt=60.0, Nr=30, Nz=12) | mesh, len(r_probe)
    at = np.geomspace(max(120.0, t[0]), t[-1], n)
    y = np.column_stack([np.interp(at, t, T[:, j]) for j in range(m + 1)])
    sd = np.r_[np.full(4, 5.0), 0.05, 0.014, np.full(m, 5e-4), np.full(m + 1, 0.1)]
    first = np.r_[np.log([*start, rig.h_side]), np.zeros(len(sd) - 4)]

    def model(x):
        ts, Ts, off = readings(rig, x, power, t[-1] / 3600.0, r_probe, **mesh)
        return np.column_stack([np.interp(at, np.r_[0.0, ts], np.r_[0.0, Ts[:, j]]) for j in range(m + 1)]) + off

    err = lambda x: np.r_[((model(x) - y) / noise).ravel(), (x - first) / sd]
    scale = np.minimum(sd, 0.3)

    def jac(x):
        J = np.empty((n * (m + 1) + len(sd), len(sd)))
        for i in range(len(sd)):
            e = np.zeros(len(sd)); e[i] = 0.1 * scale[i]
            J[:, i] = (err(x + e) - err(x - e)) / (2 * e[i])
        return J

    lo, hi = np.full(len(sd), -np.inf), np.full(len(sd), np.inf)
    lo[:4], hi[:4] = np.log([0.05, 5e5, 1e-5, 0.5]), np.log([2.0, 6e6, 0.2, 100.0])
    s = least_squares(err, first, jac=jac, bounds=(lo, hi), x_scale=scale, xtol=1e-7, ftol=1e-7)
    cov = np.linalg.inv(s.jac.T @ s.jac)
    half = 1.96 * np.sqrt(np.diag(cov))[:3]
    out = dict(zip(("k", "rho_c", "Rc", "h_side"), map(float, np.exp(s.x[:4]))))
    return out | dict(x=s.x, cov=cov) | dict(uncertainty_pct=dict(zip(("k", "rho_c", "Rc"), map(float, 100 * half))), rms_K=float(np.sqrt(np.mean((model(s.x) - y) ** 2))))
