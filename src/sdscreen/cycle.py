"""Repeated days of the Gate 11 store: discharge to steam, charge, rest, with heat loss.  See gates/GATE17_SPEC.md."""
from __future__ import annotations

from math import exp, pi

import numpy as np

from .circuit import Store, discharge, fan_power

ROOM = 20.0


def cube_loss(V, t=0.4, k=0.10):
    """Conductance [W/K] through insulation of thickness t round a cube of volume V, with edges and corners."""
    a = V ** (1 / 3)
    return k * (6 * a * a / t + 0.54 * 12 * a + 0.15 * 8 * t)


class DayStore(Store):
    """Store that also loses heat to the room, taken evenly from the sand."""

    def __init__(self, cell, T0, dt, L_total, L_pass, nz=20, loss=True):
        self.UA = cube_loss(L_total * pi * (cell.R ** 2 - cell.r_i ** 2)) if loss else 0.0
        self.capacity = float(cell.C.sum()) * L_total
        self.keep, self.lost = exp(-self.UA * dt / self.capacity), 0.0
        super().__init__(cell, T0, dt, L_total, L_pass, nz)

    def commit(self, q, warm=0.0):
        """One step with q [W/m] drawn per segment; `warm` [K] is added evenly to all sand."""
        self.Tp = self.Te - q / self.D
        T = self.a + self.s[:, None] * self.Tp[None, :] + warm
        self.T = ROOM + (T - ROOM) * self.keep
        self.lost += (1 - self.keep) * (self.mean(T) - ROOM) * self.capacity
        self.prepare()

    def mean(self, T=None):
        T = self.T if T is None else T
        return float((self.c.C.ravel() @ T).sum() / (self.c.C.sum() * self.nz))

    def rest(self, hours):
        for _ in range(int(round(hours * 3600 / self.dt))):
            self.commit(np.zeros(self.nz))

    def turn(self):
        """Reverse the flow direction."""
        self.T = self.T[:, ::-1].copy()
        self.prepare()


def charge(st: DayStore, way, limit, hours, cp, m_air, power=60e3, full=600.0, p=1e5, extra=0.5, eff=0.60):
    """Charge until the sand averages `full` or the time is up.  Returns heat in, fan work [J], hottest return air, time used [h]."""
    heat = fan = 0.0
    hot, n, total = 0.0, int(round(hours * 3600 / st.dt)), int(round(hours * 3600 / st.dt))
    dz = st.L / st.nz
    if way == "air":
        st.turn()
    for i in range(total):
        if st.mean() >= full:
            n = i
            break
        if way == "sand":
            warm = min(power * st.dt / st.capacity, max(limit - float(st.T.max()), 0.0))
            st.commit(np.zeros(st.nz), warm)
            heat += warm * st.capacity
            continue
        if way == "pipe":
            q = -np.minimum(power / st.L, np.maximum((limit - st.Te) * st.D, 0.0))
        else:
            T1, T2 = limit, limit - 50.0
            To, q, P = st.march(m_air, cp, T1, p)
            Q1 = -q.sum() * dz
            if Q1 > power:                                  # heater at its limit: heat is linear in inlet temperature
                Q2 = -st.march(m_air, cp, T2, p)[1].sum() * dz
                To, q, P = st.march(m_air, cp, T1 - (Q1 - power) * (T1 - T2) / (Q1 - Q2), p)
            if P <= 0:
                raise ValueError("charging air cannot be pushed through")
            fan += fan_power(m_air, cp, To, p, (1 + extra) * (p - P), eff) * st.dt
            hot = max(hot, To)
        heat -= float(q.sum()) * dz * st.dt
        st.commit(q)
    if way == "air":
        st.turn()
    st.rest((total - n) * st.dt / 3600)
    return dict(heat=heat, fan=fan, hottest=hot, hours=n * st.dt / 3600)


def days(st: DayStore, sg, cp, way, limit, window, flow_cap=2.0, tol=0.02, most=40, rest_first=False, air_flow=2.0):
    """Repeat 8 h steam, `window` h charging and rest until the steam hours settle.  rest_first: charge just before the steam."""
    E0, steam, put = st.mean() * st.capacity, 0.0, 0.0
    m_x, out = sg.C_design / cp, []
    for _ in range(most):
        r = discharge(st, sg, cp, 1e5, 8 * 3600.0, flow_cap=flow_cap)
        used = len(r["rows"])
        Qs = sum(x["Q"] for x in r["rows"]) * st.dt
        W = sum(x["fan_W"] for x in r["rows"]) * st.dt
        st.rest(8.0 - used * st.dt / 3600)
        cold = st.mean()
        if rest_first:
            st.rest(16.0 - window)
        c = charge(st, way, limit, window, cp, air_flow * m_x)
        if not rest_first:
            st.rest(16.0 - window)
        steam, put = steam + Qs, put + c["heat"]
        out.append(dict(hours=r["t_end"] / 3600, reason=r["reason"], steam_kWh=Qs / 3.6e6, fan_kWh=W / 3.6e6, charge_kWh=c["heat"] / 3.6e6,
                        charge_fan_kWh=c["fan"] / 3.6e6, charge_h=c["hours"], hottest_return=c["hottest"], mean_cold=cold, mean_hot=st.mean()))
        if len(out) > 1 and abs(out[-1]["hours"] - out[-2]["hours"]) < tol and abs(out[-1]["mean_hot"] - out[-2]["mean_hot"]) < 0.5:
            break
    closure = (E0 + put - steam - st.lost - st.mean() * st.capacity) / steam
    return dict(first=out[0], last=out[-1], days=len(out), hours_each_day=[x["hours"] for x in out], closure=float(closure), UA=st.UA)
