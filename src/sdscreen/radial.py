"""Radial (tube-in-sand) unit-cell conduction, finite volume, backward Euler.  See gates/GATE4_SPEC.md."""
from __future__ import annotations

import numpy as np
from scipy.linalg import solve_banded


def simulate(k, Rc=0.0, N=400, dt=None, r_i=0.020, R=0.100, rho_c=1.5e6, T0=600.0, Tf=300.0,
             outer="adiabatic", T_out=None, t_end=None, stop_fraction=None, dt_factor=5e-4):
    """Return dict(t, E, T_final, r, Etot, t_stop).  Energy per unit tube length [J/m].

    inner boundary: fluid at Tf through contact resistance Rc [m2K/W] plus half-cell conduction
    (Rc = 0 -> Dirichlet at the wall face).  outer: 'adiabatic' or 'dirichlet' (T_out at the face).
    """
    alpha = k / rho_c
    dr = (R - r_i) / N
    rf = r_i + dr * np.arange(N + 1)               # face radii
    rc = 0.5 * (rf[1:] + rf[:-1])                  # centres
    V = np.pi * (rf[1:] ** 2 - rf[:-1] ** 2)       # m2 per unit length
    C = rho_c * V                                  # J/K per unit length
    Gf = 2.0 * np.pi * k * rf[1:-1] / dr           # conductance between cell i and i+1
    Gin = 2.0 * np.pi * r_i / (Rc + 0.5 * dr / k)  # fluid -> cell 0
    Gout = 2.0 * np.pi * R * k / (0.5 * dr) if outer == "dirichlet" else 0.0
    if dt is None:
        dt = dt_factor * (R - r_i) ** 2 / alpha
    T = np.full(N, float(T0))
    Etot = C.sum() * (T0 - Tf)
    t, E, Eout = 0.0, 0.0, 0.0
    ts, Es = [0.0], [0.0]
    ab = np.zeros((3, N))
    lower = -Gf
    ab[0, 1:] = lower
    ab[2, :-1] = lower
    diag = C / dt
    diag[:-1] += Gf
    diag[1:] += Gf
    diag[0] += Gin
    diag[-1] += Gout
    ab[1] = diag
    n = 0
    while True:
        rhs = C / dt * T
        rhs[0] += Gin * Tf
        if outer == "dirichlet":
            rhs[-1] += Gout * T_out
        T = solve_banded((1, 1), ab, rhs)
        E += Gin * (T[0] - Tf) * dt                # backward-Euler flux at the new state
        if outer == "dirichlet":
            Eout += Gout * (T[-1] - T_out) * dt     # heat leaving through the outer face
        t += dt
        n += 1
        ts.append(t); Es.append(E)
        if stop_fraction is not None and E >= stop_fraction * Etot:
            break
        if t_end is not None and t >= t_end:
            break
        if n > 2_000_000:
            raise RuntimeError("no stop condition met")
    ts, Es = np.array(ts), np.array(Es)
    t_stop = None
    if stop_fraction is not None:
        j = np.searchsorted(Es, stop_fraction * Etot)
        t_stop = float(np.interp(stop_fraction * Etot, Es[j - 1:j + 1], ts[j - 1:j + 1]))
    stored_change = float((C * (T - T0)).sum())
    return {"t": ts, "E": Es, "T_final": T, "r": rc, "Etot": float(Etot), "t_stop": t_stop,
            "E_outer": float(Eout), "closure": float(E + Eout + stored_change), "alpha": alpha, "dr": dr}
