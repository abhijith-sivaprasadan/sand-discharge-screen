"""Time-dependent sand-to-steam circuit with fan, bypass and feedwater control.  Simulation only.  See gates/GATE12_SPEC.md."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from math import exp, log, pi

import numpy as np

from .circuit import SteamGenerator, Store, fan_power
from .process import counterflow_eps_ntu


# --- saturated steam drum --------------------------------------------------------------------------------------------
@lru_cache
def _sat():
    import CoolProp.CoolProp as CP

    P = np.geomspace(0.8, 14.0, 80)
    get = lambda n, q: [CP.PropsSI(n, "P", p * 1e5, "Q", q, "Water") for p in P]
    y = (get("D", 0), get("D", 1), get("H", 0), get("H", 1), np.array(get("T", 0)) - 273.15)
    return np.polyfit(np.log(P), np.log(np.array(y).T), 7).T


def sat(P_bar):
    """rho_w, rho_s [kg/m3], h_w, h_s [J/kg], T_sat [C]."""
    x, out = log(P_bar), []
    for c in _sat():
        v = 0.0
        for a in c:
            v = v * x + a
        out.append(exp(v))
    return out


class Drum:
    """One saturated volume with its steel at saturation temperature.  Mass and energy are the states."""

    def __init__(self, P_bar=5.0, V=0.045, level=0.5, C_steel=150.0 * 500.0):
        self.V, self.Cs, self.P, self.level = V, C_steel, P_bar, level
        rw, rs, hw, hs, T = sat(P_bar)
        self.M = V * (level * rw + (1 - level) * rs)
        self.U = self._energy(P_bar)

    def _energy(self, P):
        rw, rs, hw, hs, T = sat(P)
        Vw = (self.M - rs * self.V) / (rw - rs)
        self.level, self.T = Vw / self.V, T
        return rw * Vw * hw + rs * (self.V - Vw) * hs - P * 1e5 * self.V + self.Cs * T

    def step(self, Q, m_feed, h_feed, m_steam, dt):
        self.M += (m_feed - m_steam) * dt
        self.U += (Q + m_feed * h_feed - m_steam * sat(self.P)[3]) * dt
        P = self.P
        for _ in range(20):
            f, d = self._energy(P) - self.U, 1e-4 * P
            dP = -f * d / (self._energy(P + d) - self.U - f)
            P += dP
            if abs(dP) < 1e-10:
                break
        self.P = P
        self._energy(P)

    def stiffness(self):
        """Energy needed per bar at constant mass [J/bar]."""
        d = 1e-3
        e = (self._energy(self.P + d) - self._energy(self.P - d)) / (2 * d)
        self._energy(self.P)
        return e


# --- store with pipe wall heat capacity --------------------------------------------------------------------------------
class PipeStore(Store):
    """Gate 11 store with the steel of the pipe wall as a heat store between sand and air."""

    def __init__(self, cell, T0, dt, *a, steel=1.0, **kw):
        nz, d_i = kw.get("nz", 20), kw.get("d_i", 0.016)
        self.Cp = steel * 7800.0 * 500.0 * pi * (cell.r_i ** 2 - d_i ** 2 / 4)
        self.Tp, self.D_sand = np.full(nz, float(T0)), None
        super().__init__(cell, T0, dt, *a, **kw)

    def prepare(self):
        if self.D_sand is None:
            self.D_sand = self.D
            self.D = self.D_sand + self.Cp / self.dt
        self.a = self.lu.solve(self.Cv * self.T)
        self.Te = ((self.g @ self.a) + self.Cp / self.dt * self.Tp) / self.D

    def heat_left(self, T0):
        return super().heat_left(T0) + self.Cp * float((T0 - self.Tp).sum()) * self.L / self.nz


# --- controllers -------------------------------------------------------------------------------------------------------
class PI:
    """Output = feedforward + Kc e + integral, clamped, with the integral held inside the limits."""

    def __init__(self, Kc, Ti):
        self.Kc, self.Ti, self.I = Kc, Ti, 0.0

    def __call__(self, e, ff, lo, hi, dt):
        self.I += self.Kc * e * dt / self.Ti
        u = ff + self.Kc * e + self.I
        c = min(max(u, lo), hi)
        if c != u:                                          # clamp: undo this step's integral if it pushes further out
            if (u - c) * e * self.Kc > 0:
                self.I -= self.Kc * e * dt / self.Ti
        return c


def simc_integrating(slope, tau_c, theta):
    """Skogestad's rule for y' = slope u with delay-like lag theta."""
    return 1.0 / (slope * (tau_c + theta)), 4.0 * (tau_c + theta)


@dataclass(frozen=True)
class Setup:
    """Assumed values from the Gate 12 spec; the D6 changes act on these."""
    steel_kg: float = 150.0
    pipe_steel: float = 1.0
    ua: float = 1.0
    ducts: float = 1.0
    lags: float = 1.0
    feedforward: bool = True
    fan_W: float = 3000.0
    flow_max: float = 2.0
    flow_min: float = 0.2
    P_set: float = 5.0
    T_set: float = 350.0


def simulate(cell, sg: SteamGenerator, cp, demand, hours, T0=600.0, L=98.742, L_pass=3.0, dt=2.0, setup=Setup(), nz=20,
             p_loop=1e5, extra=0.5, eff=0.60, stop_below=2.0, record=15):
    """demand(t) in kg/s.  Returns recorded signals, extremes and the energy balance."""
    import CoolProp.CoolProp as CP

    s = setup
    st = PipeStore(cell, T0, dt, L, L_pass, nz=nz, steel=s.pipe_steel)
    dr = Drum(s.P_set, C_steel=s.steel_kg * 500.0)
    h_feed = CP.PropsSI("H", "T", sg.T_feed + 273.15, "P", 5e5, "Water")
    m_x, cp_w = sg.C_design / cp, sg.Q_econ / (sg.T_sat - sg.T_feed) / sg.m_steam
    Ch, Cr = 5e3 * s.ducts, 10e3 * s.ducts

    def exchanger(Th, C, Ts, m_feed):
        f = s.ua * (C / sg.C_design) ** 0.6
        Tp = Ts + (Th - Ts) * exp(-sg.UA_evap * f / C)
        Qe = 0.0
        if m_feed > 1e-6:
            Qe = counterflow_eps_ntu(sg.UA_econ * f, C, m_feed * cp_w, Tp, sg.T_feed)["Q"]
            Qe = min(Qe, m_feed * cp_w * (Ts - sg.T_feed))
        return Tp - Qe / C                                   # air return temperature

    # fixed tuning at the nominal design point (nominal steel, UA, ducts and lags)
    nominal = Drum(s.P_set)
    dm = 0.01 * m_x
    q = [(m * cp) * (s.T_set - _return(sg, m * cp, cp_w)) for m in (m_x - dm, m_x + dm)]
    pc = PI(*simc_integrating((q[1] - q[0]) / (2 * dm) / nominal.stiffness(), 60.0, 6.0))
    span, tau = T0 - sg.required(sg.C_design)[1], 5e3 / sg.C_design
    tc = PI(tau / (span * (30.0 + 10.0)), min(tau, 4 * 40.0))
    rw = sat(s.P_set)[0]
    lc = PI(*simc_integrating(1.0 / (rw * dr.V), 120.0, 6.0))

    Tr = sg.required(sg.C_design)[1]
    Th = s.T_set
    x = (T0 - Th) / (T0 - Tr)
    m, m_feed = m_x, demand(0.0)
    y = dict(P=dr.P, L=dr.level, T101=T0, T102=Th, T103=Tr, Fs=demand(0.0))
    lag = dict(P=1.0, L=1.0, T101=10.0, T102=10.0, T103=10.0, Fs=1.0)
    m_hi, tripped = s.flow_max * m_x, False
    U0, Th0, Tr0, E_steam, E_feed = dr.U, Th, Tr, 0.0, 0.0
    rows, n = [], int(round(hours * 3600 / dt))
    lost, why = None, None
    P_min = P_max = dr.P
    T_max, L_min, L_max = Th, dr.level, dr.level
    for i in range(n):
        t = i * dt
        # controllers act on the measured values
        tripped = y["P"] > 5.25 or (tripped and y["P"] > 5.05)
        ff = y["Fs"] * (sg.Q / sg.m_steam) / (cp * max(y["T102"] - y["T103"], 30.0)) if s.feedforward else m_x
        m_sp = pc(s.P_set - y["P"], ff, s.flow_min * m_x, m_hi, dt)
        if tripped:
            m_sp = 0.0
        d = max(y["T101"] - y["T103"], 50.0)
        x_sp = tc(y["T102"] - s.T_set, min(max((y["T101"] - s.T_set) / d, 0.0), 1.0) if s.feedforward else x, 0.0, 1.0, dt)
        f_sp = lc(0.5 - y["L"], y["Fs"] if s.feedforward else sg.m_steam, 0.0, 2 * sg.m_steam, dt)
        # actuators
        a5 = 1.0 - exp(-dt / 5.0)
        r = 0.05 * s.flow_max * m_x * dt
        m = max(m + min(max((m_sp - m) * a5, -r), r), 1e-3 * m_x)
        x += min(max(x_sp - x, -dt / 60.0), dt / 60.0)
        m_feed += (f_sp - m_feed) * a5
        # air loop, quasi-steady over one step; ducts hold the heat between components
        m_st = max(m * (1.0 - x), 2e-4 * m_x)
        To, qz, Pend = st.march(m_st, cp, Tr, p_loop)
        st.commit(qz)
        W = fan_power(m, cp, Tr, p_loop, (1 + extra) * (p_loop - Pend), eff)
        m_hi = min(s.flow_max * m_x, m * (s.fan_W / max(W, 1.0)) ** (1 / 3))   # flow at which the fan reaches its power limit
        C = m * cp
        Tmix = Tr + m_st / m * (To - Tr)
        Tex = exchanger(Th, C, dr.T, m_feed)
        Q = C * (Th - Tex)
        Th_new = Th + C * dt * (Tmix - Th) / Ch
        Tr_new = Tr + C * dt * (Tex - Tr) / Cr
        ms = demand(t + dt)
        E_steam += ms * sat(dr.P)[3] * dt
        E_feed += m_feed * h_feed * dt
        dr.step(Q, m_feed, h_feed, ms, dt)
        Th, Tr = Th_new, Tr_new
        true = dict(P=dr.P, L=dr.level, T101=To, T102=Th, T103=Tr, Fs=ms)
        for k in y:
            y[k] += (true[k] - y[k]) * (1.0 - exp(-dt / (lag[k] * s.lags)))
        t += dt
        P_min, P_max, T_max = min(P_min, dr.P), max(P_max, dr.P), max(T_max, Th)
        L_min, L_max = min(L_min, dr.level), max(L_max, dr.level)
        if lost is None and not 4.5 <= dr.P <= 5.4:
            lost = t / 3600.0
            why = "high" if dr.P > 5 else ("fan power" if m_hi < 0.999 * s.flow_max * m_x and m > 0.97 * m_hi else "fan flow" if m > 0.97 * m_hi else "control")
        if (i + 1) % record == 0:
            rows.append((t / 3600.0, ms * 3600, dr.P, m, x, To, Th, Tr, W, dr.level))
        if dr.P < stop_below:
            break
    E_store = st.heat_left(T0)
    E_duct = Ch * (Th0 - Th) + Cr * (Tr0 - Tr)
    closure = (E_store + E_duct + E_feed - E_steam - (dr.U - U0)) / E_store
    return dict(rows=np.array(rows), P_min=P_min, P_max=P_max, T_hot_max=T_max, L_min=L_min, L_max=L_max, lost_h=lost, why=why,
                closure=closure, t_end=t / 3600.0, tuning=dict(pressure=(pc.Kc, pc.Ti), temperature=(tc.Kc, tc.Ti), level=(lc.Kc, lc.Ti)))


def _return(sg, C, cp_w):
    """Return temperature with the hot side held at its set value and nominal feed."""
    f = (C / sg.C_design) ** 0.6
    Tp = sg.T_sat + (sg.T_hot_design - sg.T_sat) * exp(-sg.UA_evap * f / C)
    Q = counterflow_eps_ntu(sg.UA_econ * f, C, sg.m_steam * cp_w, Tp, sg.T_feed)["Q"]
    return Tp - min(Q, sg.Q_econ) / C
