"""Enthalpy-based radial conduction with temperature-dependent k, cp and a smoothed alpha-beta quartz term.
See gates/GATE7_SPEC.md for inputs and their provenance (several are assumptions)."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.linalg import solve_banded

T_TR, W_TR, L_TR = 573.0, 10.0, 10.7e3          # transition centre [C], smoothing width [K], latent heat [J/kg]


@dataclass
class Props:
    rho_b: float = 1586.0
    k_mode: str = "linear"      # "const" or "linear"
    k_const: float = 0.30
    k_lo: float = 0.30          # W/mK at 20 C
    k_hi: float = 0.65          # W/mK at 700 C
    cp_mode: str = "linear"     # "const" or "linear"
    cp_const: float = 1062.0
    cp_lo: float = 850.0        # J/kgK at 20 C
    cp_hi: float = 1187.0       # J/kgK at 600 C
    latent: bool = True

    def k(self, T):
        if self.k_mode == "const":
            return np.full_like(np.asarray(T, float), self.k_const)
        x = np.clip((np.asarray(T, float) - 20.0) / 680.0, 0.0, 1.0)
        return self.k_lo + (self.k_hi - self.k_lo) * x

    def h_mass(self, T):
        """Specific enthalpy relative to 0 C [J/kg]."""
        T = np.asarray(T, float)
        if self.cp_mode == "const":
            h = self.cp_const * T
        else:
            Tc = np.clip(T, 20.0, 600.0)
            slope = (self.cp_hi - self.cp_lo) / 580.0
            cp20 = self.cp_lo
            h = cp20 * 20.0 + (cp20 * (Tc - 20.0) + 0.5 * slope * (Tc - 20.0) ** 2) + np.where(T > 600.0, self.cp_hi * (T - 600.0), 0.0)
            h = np.where(T < 20.0, cp20 * T, h)
        if self.latent:
            x = np.clip((T - (T_TR - W_TR / 2)) / W_TR, 0.0, 1.0)
            h = h + L_TR * 0.5 * (1.0 - np.cos(np.pi * x))
        return h

    def cp_eff(self, T):
        T = np.asarray(T, float)
        if self.cp_mode == "const":
            c = np.full_like(T, self.cp_const)
        else:
            c = np.where(T <= 20.0, self.cp_lo, np.where(T >= 600.0, self.cp_hi,
                         self.cp_lo + (self.cp_hi - self.cp_lo) * (T - 20.0) / 580.0))
        if self.latent:
            x = (T - (T_TR - W_TR / 2)) / W_TR
            c = c + np.where((x > 0) & (x < 1), L_TR * 0.5 * np.pi * np.sin(np.pi * x) / W_TR, 0.0)
        return c

    def Hv(self, T):
        return self.rho_b * self.h_mass(T)


def simulate(p: Props, N=200, dt=None, r_i=0.020, R=0.100, T0=600.0, Tf=300.0, stop_fraction=0.5,
             dt_factor=5e-4, t_end=None, tol=1e-12, max_newton=50):
    dr = (R - r_i) / N
    rf = r_i + dr * np.arange(N + 1)
    V = np.pi * (rf[1:] ** 2 - rf[:-1] ** 2)
    if dt is None:
        alpha_ref = 0.5 / 1.5e6
        dt = dt_factor * (R - r_i) ** 2 / alpha_ref
    T = np.full(N, float(T0))
    Hv0 = p.Hv(T)
    Etot = float((V * (p.Hv(np.full(N, T0)) - p.Hv(np.full(N, Tf)))).sum())
    t, E = 0.0, 0.0
    ts, Es = [0.0], [0.0]
    n_it_max = 0
    while True:
        Told, Hold = T.copy(), p.Hv(T)
        Tn = T.copy()
        for it in range(max_newton):
            kc = p.k(Tn)
            kf = 0.5 * (kc[:-1] + kc[1:])
            Gf = 2.0 * np.pi * kf * rf[1:-1] / dr
            Gin = 2.0 * np.pi * r_i * kc[0] / (0.5 * dr)
            cap = V * p.rho_b * p.cp_eff(Tn)
            F = V * (p.Hv(Tn) - Hold) / dt
            F[:-1] += Gf * (Tn[:-1] - Tn[1:])
            F[1:] += Gf * (Tn[1:] - Tn[:-1])
            F[0] += Gin * (Tn[0] - Tf)
            ab = np.zeros((3, N))
            diag = cap / dt
            diag[:-1] += Gf
            diag[1:] += Gf
            diag[0] += Gin
            ab[0, 1:] = -Gf
            ab[2, :-1] = -Gf
            ab[1] = diag
            dT = solve_banded((1, 1), ab, -F)
            Tn = Tn + dT
            if np.max(np.abs(F)) / (Etot / (dt * N)) < tol:
                break
        else:
            raise RuntimeError("Newton did not converge")
        n_it_max = max(n_it_max, it + 1)
        T = Tn
        kc = p.k(T)
        Gin = 2.0 * np.pi * r_i * kc[0] / (0.5 * dr)
        E += Gin * (T[0] - Tf) * dt
        t += dt
        ts.append(t); Es.append(E)
        if stop_fraction is not None and E >= stop_fraction * Etot:
            break
        if t_end is not None and t >= t_end:
            break
        if len(ts) > 3_000_000:
            raise RuntimeError("no stop condition met")
    ts, Es = np.array(ts), np.array(Es)
    t_stop = None
    if stop_fraction is not None and Es[-1] >= stop_fraction * Etot:
        j = np.searchsorted(Es, stop_fraction * Etot)
        t_stop = float(np.interp(stop_fraction * Etot, Es[j - 1:j + 1], ts[j - 1:j + 1]))
    stored = float((V * (p.Hv(T) - Hv0)).sum())
    return {"t": ts, "E": Es, "Etot": Etot, "t_stop": t_stop, "closure": float(E + stored), "T": T,
            "newton_max": n_it_max, "dt": dt}
