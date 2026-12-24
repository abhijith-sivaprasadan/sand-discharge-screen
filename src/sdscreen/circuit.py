"""Closed air loop from a sand store to a steam generator, with fan and pressure screening.  See gates/GATE11_SPEC.md."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from math import exp, log, pi, sqrt

import numpy as np
from scipy.optimize import brentq
from scipy.sparse import diags
from scipy.sparse.linalg import splu

from . import pipe
from .process import counterflow_eps_ntu

K0 = 273.15


# --- air and water -------------------------------------------------------------------------------------------------
@lru_cache
def _air_fits():
    import CoolProp.CoolProp as CP

    T = np.linspace(350.0, 1300.0, 60)
    mu, k = (np.array([CP.PropsSI(x, "T", t, "P", 5e5, "Air") for t in T]) for x in ("V", "L"))
    return tuple(tuple(map(float, np.polyfit(np.log(T), np.log(y), 3))) for y in (mu, k))


def air(T_K):
    """Viscosity [Pa s] and conductivity [W/mK] of air."""
    x, (m, k) = log(T_K), _air_fits()
    return (exp(((m[0] * x + m[1]) * x + m[2]) * x + m[3]), exp(((k[0] * x + k[1]) * x + k[2]) * x + k[3]))


def air_cp_mean(T1_C, T2_C, p=5e5):
    import CoolProp.CoolProp as CP

    h = [CP.PropsSI("H", "T", T + K0, "P", p, "Air") for T in (T1_C, T2_C)]
    return (h[1] - h[0]) / (T2_C - T1_C)


# --- steam generator -----------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class SteamGenerator:
    """Evaporator and economiser in counterflow; UA scales with air flow^0.6.  Temperatures in C, C in W/K."""
    m_steam: float
    T_sat: float
    T_feed: float
    Q_evap: float
    Q_econ: float
    C_design: float
    UA_evap: float
    UA_econ: float
    T_hot_design: float

    @property
    def Q(self):
        return self.Q_evap + self.Q_econ

    @classmethod
    def size(cls, m_steam, p_steam, T_feed=90.0, T_hot=350.0, pinch=10.0):
        import CoolProp.CoolProp as CP

        Ts = CP.PropsSI("T", "P", p_steam, "Q", 1, "Water") - K0
        hf, hg = (CP.PropsSI("H", "P", p_steam, "Q", x, "Water") for x in (0, 1))
        h0 = CP.PropsSI("H", "T", T_feed + K0, "P", p_steam, "Water")
        Qv, Qe = m_steam * (hg - hf), m_steam * (hf - h0)
        Tp = Ts + pinch
        C = Qv / (T_hot - Tp)
        Tr = Tp - Qe / C
        d1, d2 = Tp - Ts, Tr - T_feed
        lmtd = d1 if abs(d1 - d2) < 1e-9 else (d1 - d2) / log(d1 / d2)
        return cls(m_steam, Ts, T_feed, Qv, Qe, C, C * log((T_hot - Ts) / pinch), Qe / lmtd, T_hot)

    def required(self, C):
        """Air inlet temperature needed for the full steam rate at capacity rate C, and the return temperature."""
        s = (C / self.C_design) ** 0.6
        ev = 1.0 - exp(-self.UA_evap * s / C)
        Cw = self.Q_econ / (self.T_sat - self.T_feed)
        eC = counterflow_eps_ntu(self.UA_econ * s, C, Cw, 1.0, 0.0)["Q"]       # W per kelvin of inlet difference
        # Q = C ev (Th - Ts) + eC (Tp - Tf),  Tp = Ts + (1 - ev)(Th - Ts)
        x = (self.Q - eC * (self.T_sat - self.T_feed)) / (C * ev + eC * (1.0 - ev))
        Tp = self.T_sat + (1.0 - ev) * x
        if eC * (Tp - self.T_feed) > self.Q_econ:                               # water already boiling: no more to give
            x = self.Q_evap / (C * ev)
            Tp = self.T_sat + (1.0 - ev) * x
        Th = self.T_sat + x
        return Th, Th - self.Q / C, Tp


# --- store ---------------------------------------------------------------------------------------------------------
class Store:
    """Pipes in parallel, each pass cut into nz segments with its own sand cell.  Temperatures in C."""

    def __init__(self, cell, T0, dt, L_total, L_pass=6.0, nz=20, d_i=0.016, k_wall=22.0):
        self.c, self.dt, self.L, self.Lp, self.nz, self.d = cell, dt, L_total, L_pass, nz, d_i
        self.n = L_total / L_pass
        gin = np.zeros(cell.shape)
        gin[0] = cell._wall[0] / cell._wall[1]
        self.lu = splu((diags((cell.C / dt + gin).ravel()) + cell.Lap).tocsc())
        self.s = self.lu.solve(gin.ravel())
        self.g = gin.ravel()
        self.D = float(self.g @ (1.0 - self.s))                                 # W/m per kelvin of pipe temperature
        self.R_wall = log(cell.r_i / (d_i / 2)) / (2 * pi * k_wall)
        self.T = np.full((cell.C.size, nz), float(T0))
        self.Cv = (cell.C / dt).ravel()[:, None]
        self.prepare()

    def prepare(self):
        self.a = self.lu.solve(self.Cv * self.T)
        self.Te = (self.g @ self.a) / self.D                                    # what the pipe sees this step

    def march(self, mdot, cp, Tin, p, h=None):
        """Air through the store: outlet temperature, heat per metre in each segment, end pressure."""
        m, dz, A = mdot / self.n, self.Lp / self.nz, pi * self.d ** 2 / 4
        G, T, P, q = m / A, Tin, p, np.empty(self.nz)
        for j in range(self.nz):
            mu, k = air(T + K0)
            Re = G * self.d / mu
            hj = h or pipe.nu_straight(Re, cp * mu / k, self.d, self.Lp) * k / self.d
            U = 1.0 / (1.0 / self.D + self.R_wall + 1.0 / (hj * pi * self.d))
            T2 = self.Te[j] - (self.Te[j] - T) * exp(-U * dz / (m * cp))
            q[j] = m * cp * (T2 - T) / dz
            P -= float(pipe.friction_straight(Re)) * dz / self.d * G ** 2 * pipe.R_AIR * (0.5 * (T + T2) + K0) / (2 * P) \
                + G ** 2 * pipe.R_AIR * (T2 - T) / P
            T = float(T2)
            if P < 0.5 * p:
                return T, q, 0.0
        return T, q, P

    def commit(self, q):
        Tp = self.Te - q / self.D
        self.T = self.a + self.s[:, None] * Tp[None, :]
        self.Tp = Tp
        self.prepare()

    def heat_left(self, T0):
        return float((self.c.C.ravel()[:, None] * (T0 - self.T)).sum()) * self.L / self.nz


def fan_power(mdot, cp, T_in_C, p_out, dp, eff):
    """Electric power for an adiabatic fan delivering at p_out."""
    if dp >= p_out:
        return float("inf")
    return mdot * cp * (T_in_C + K0) * ((p_out / (p_out - dp)) ** (pipe.R_AIR / cp) - 1.0) / eff


def discharge(store: Store, sg: SteamGenerator, cp, p_loop, t_max, extra=0.5, eff=0.60, cap=0.10, flow_cap=None):
    """Hold the steam rate until the store or the fan gives up.  flow_cap: largest loop flow / design flow."""
    T0 = float(store.T[0, 0])
    m_x, Tr_x = sg.C_design / cp, sg.required(sg.C_design)[1]
    out, m0 = [], None

    def state(m, bypass):
        Th, Tr = (sg.T_hot_design, Tr_x) if bypass else sg.required(m * cp)[:2]
        To, q, P = store.march(m, cp, Tr, p_loop)
        dp = (1 + extra) * (p_loop - P) if P > 0 else float("inf")
        return To, Th, Tr, q, dp

    def solve(bypass):
        def f(m):
            To, _, Tr, _, _ = state(m, bypass)
            return m * cp * (To - Tr) - sg.Q
        lo = 0.2 * m_x if m0 is None else 0.9 * m0
        while f(lo) > 0:
            lo *= 0.8
        hi = lo
        while f(hi) < 0:
            lo, hi = hi, hi * 1.15
            if hi > 100 * m_x or state(hi, bypass)[4] > 0.5 * p_loop:
                return None
        return brentq(f, lo, hi, xtol=1e-12, rtol=1e-13)

    reason, share_prev = "time", 0.0
    bypass = True
    while len(out) * store.dt < t_max - 1e-6:
        m = solve(bypass)
        if bypass and (m is None or m > m_x):                                   # store no longer hot enough to mix
            bypass = False
            m = solve(False)
        t = len(out) * store.dt
        if m is None:
            return dict(rows=out, t_end=t, reason="no flow holds the rate")
        To, Th, Tr, q, dp = state(m, bypass)
        W = fan_power(m_x if bypass else m, cp, Tr, p_loop, dp, eff)
        share = W / sg.Q
        if share > cap:
            return dict(rows=out, t_end=t + store.dt * (cap - share_prev) / (share - share_prev), reason="fan limit")
        if flow_cap and not bypass and m > flow_cap * m_x:
            return dict(rows=out, t_end=t, reason="flow limit")
        store.commit(q)
        out.append(dict(t=t + store.dt, m_store=m, m_loop=m_x if bypass else m, T_store_out=To, T_hot=min(To, Th), T_return=Tr,
                        dp=dp, fan_W=W, Q=float(q.sum()) * store.L / store.nz, Tp_min=float(store.Tp.min()), bypass=bypass))
        share_prev, m0 = share, m
    return dict(rows=out, t_end=len(out) * store.dt, reason=reason)


# --- pipe wall and pressure rules ------------------------------------------------------------------------------------
# 253 MA (1.4835), mean creep rupture strength at 100 000 h [MPa], EN 10095, Outokumpu Therma range datasheet, May 2015
CREEP_253MA = ((600, 88), (650, 55), (700, 35), (750, 22), (800, 15), (850, 11), (900, 8), (950, 5.5), (1000, 4))


def allowable_stress(T_C, factor=1.5):
    """Mean 100 000 h rupture strength divided by an assumed factor [MPa]; log-interpolated, 600 to 1000 C only."""
    T, s = np.array(CREEP_253MA, float).T
    if not T[0] <= T_C <= T[-1]:
        raise ValueError("creep data cover 600 to 1000 C")
    return float(np.exp(np.interp(T_C, T, np.log(s)))) / factor


def hoop_stress(p_gauge_Pa, d_o, wall):
    """Mean-diameter hoop stress [MPa]."""
    return p_gauge_Pa * (d_o - wall) / (2.0 * wall) / 1e6


def ped_table5(PS_bar, V_L):
    """Annex II Table 5 region for heated steam generators above 110 C (screening only)."""
    if PS_bar <= 0.5:
        return "outside scope"
    if V_L <= 2:
        return "Art. 4(3)"
    pv = PS_bar * V_L
    if PS_bar > 32 or V_L > 1000 or pv > 3000:
        return "IV"
    return "III" if pv > 200 else "II" if pv > 50 else "I"


def ped_table7(PS_bar, DN, T_C=20.0):
    """Annex II Table 7 region for Group 2 gas piping (screening only)."""
    if PS_bar <= 0.5:
        return "outside scope"
    x = PS_bar * DN
    if DN <= 32 or x <= 1000:
        return "Art. 4(3)"
    if DN > 250 and x > 5000:
        return "III"
    if DN > 100 and x > 3500:
        return "III" if T_C > 350 else "II"
    return "I"
