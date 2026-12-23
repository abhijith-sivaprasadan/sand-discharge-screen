"""Independent 1-D (vertical) finite-volume model of the Planet A / Sandia heat-extraction testbed.

Everything not given in the paper is an explicit, sampled uncertainty (see GATE1_SPEC.md).
Phases: charge (bottom heat flux), hold (no source), discharge (air over the bed surface).
Backward Euler, fully linear in T, so energy accounting closes to round-off.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import numpy as np
from scipy.linalg import solve_banded

IN = 0.0254

@dataclass(frozen=True)
class Bench:
    # geometry (inner, inferred; see spec)
    Lx: float = 60 * IN
    Ly: float = 18 * IN
    H_in: float = 11 * IN
    t_ins: float = 6 * IN
    # sand (Table 1)
    rho_s: float = 1500.0
    cp_s: float = 800.0
    k_s: float = 0.2
    # steel (not in paper: sampled)
    rho_st: float = 7850.0
    cp_st: float = 502.0
    t_st: float = 0.002
    # insulation / outside (Table 1, CFD boundary)
    k_ins: float = 0.04
    h_out: float = 5.0
    T_amb: float = 25.0
    h_gap: float = 10.0      # sand surface -> lid, conv + rad, not in paper
    # air (Table 1 / discharge)
    mdot: float = 0.000233
    cp_air: float = 1006.43
    k_air: float = 0.033
    Nu: float = 4.4
    # heater
    P: float = 700.0
    N: int = 40
    dt: float = 30.0

    @property
    def area(self): return self.Lx * self.Ly
    @property
    def perim(self): return 2 * (self.Lx + self.Ly)
    @property
    def Hs(self): return self.H_in / 2
    @property
    def dh(self):
        gap = self.H_in - self.Hs
        return 4 * self.Ly * gap / (2 * (self.Ly + gap))


def run_phase(b: Bench, T0, hours, power=0.0, air=False):
    """Advance bed temperatures. Returns (T, mean-history, energy ledger in J)."""
    N, dt = b.N, b.dt
    dz = b.Hs / N
    A = b.area
    C = np.full(N, b.rho_s * A * dz * b.cp_s)
    C = C + b.perim * dz * b.t_st * b.rho_st * b.cp_st            # side steel
    C[0] += A * b.t_st * b.rho_st * b.cp_st                       # floor steel
    U = 1.0 / (b.t_ins / b.k_ins + 1.0 / b.h_out)                 # W/m2K, wall
    Gs = U * b.perim * dz                                         # side loss per cell
    Gb = U * A                                                    # bottom loss
    Gt = A / (1.0 / b.h_gap + 1.0 / U)                            # top via gap + lid + insulation
    Gc = b.k_s * A / dz                                           # inter-cell conduction
    Gair = 0.0
    if air:
        h = b.Nu * b.k_air / b.dh
        ntu = h * A / (b.mdot * b.cp_air)
        Gair = b.mdot * b.cp_air * (1 - np.exp(-ntu))
    Gloss = np.full(N, Gs); Gloss[0] += Gb; Gloss[-1] += Gt + Gair
    n = int(round(hours * 3600 / dt))
    T = np.array(T0, float).copy()
    ab = np.zeros((3, N))
    diag = C / dt + Gloss
    diag[:-1] += Gc; diag[1:] += Gc
    ab[1] = diag; ab[0, 1:] = -Gc; ab[2, :-1] = -Gc
    q = np.zeros(N); q[0] = power
    ledger = dict(in_=0.0, loss=0.0, air=0.0, dE=0.0)
    E0 = float((C * T).sum())
    means = np.empty(n + 1); means[0] = T.mean()
    amb = b.T_amb
    for i in range(n):
        rhs = C / dt * T + q + Gloss * amb
        Tn = solve_banded((1, 1), ab, rhs)
        Tm = Tn  # implicit: fluxes evaluated at new temperature
        ledger['in_'] += power * dt
        loss_pass = (Gs * (Tm - amb)).sum() + Gb * (Tm[0] - amb) + Gt * (Tm[-1] - amb)
        ledger['loss'] += loss_pass * dt
        ledger['air'] += Gair * (Tm[-1] - amb) * dt
        T = Tn
        means[i + 1] = T.mean()
    ledger['dE'] = float((C * T).sum()) - E0
    ledger['closure'] = abs(ledger['in_'] - ledger['loss'] - ledger['air'] - ledger['dE']) / max(ledger['in_'], abs(ledger['dE']), 1.0)
    return T, means, ledger


def three_phases(b: Bench):
    N = b.N
    T = np.full(N, b.T_amb)
    T, m_ch, l_ch = run_phase(b, T, 7.0, power=b.P)
    T_charge = T.mean()
    T, m_h, l_h = run_phase(b, T, 10.0)
    T_hold = T.mean()
    T2, m_d, l_d = run_phase(b, np.full(N, 250.0), 15.0, air=True)
    return dict(charge=T_charge, hold=T_hold, discharge=T2.mean(),
                E_air_kWh=l_d['air'] / 3.6e6, E_in_kWh=l_ch['in_'] / 3.6e6,
                closure=max(l_ch['closure'], l_h['closure'], l_d['closure']),
                hist=(m_ch, m_h, m_d))
