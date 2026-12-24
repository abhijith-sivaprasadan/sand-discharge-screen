"""Serpentine pipe: heat transfer and pressure drop from standard correlations.  See gates/GATE8_SPEC.md."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

R_AIR = 287.058


@dataclass(frozen=True)
class Serpentine:
    d: float                 # inner diameter [m]
    straight: float          # total straight length [m]
    bend: float              # total bend length [m]
    run: float = 0.300       # one straight run between bends [m]
    D: float = 0.100         # bend centreline diameter [m]

    @property
    def L(self):
        return self.straight + self.bend

    @property
    def area(self):
        return np.pi * self.d ** 2 / 4


def friction_straight(Re):
    """Darcy friction factor: 64/Re below 2300, Petukhov above."""
    return 64.0 / Re if Re < 2300 else (0.790 * np.log(Re) - 1.64) ** -2


def re_critical_bend(ratio):
    """Schmidt: curvature delays transition to turbulence."""
    return 2300.0 * (1.0 + 8.6 * ratio ** 0.45)


def friction_bend(Re, ratio):
    """White (laminar) or Ito (turbulent) curved-pipe friction factor, ratio = d/D."""
    if Re < re_critical_bend(ratio):
        x = 11.6 / (Re * np.sqrt(ratio))
        return 64.0 / Re * (1.0 / (1.0 - (1.0 - x ** 0.45) ** 2.2) if x < 1 else 1.0)
    return friction_straight(Re) * (Re * ratio ** 2) ** 0.05


def nu_gnielinski(Re, Pr):
    f8 = (0.790 * np.log(Re) - 1.64) ** -2 / 8.0
    return f8 * (Re - 1000.0) * Pr / (1.0 + 12.7 * np.sqrt(f8) * (Pr ** (2 / 3) - 1.0))


def nu_straight(Re, Pr, d, run):
    gz = d / run * Re * Pr
    hausen = 3.66 + 0.0668 * gz / (1.0 + 0.04 * gz ** (2 / 3))
    if Re < 2300:
        return hausen
    if Re > 5700:
        return nu_gnielinski(Re, Pr)
    return max(hausen, nu_gnielinski(Re, Pr))


def nu_bend(Re, Pr, ratio):
    if Re < re_critical_bend(ratio):
        return (2.153 + 0.318 * (Re * np.sqrt(ratio)) ** 0.643) * Pr ** 0.177      # Xin and Ebadian
    return nu_gnielinski(Re, Pr) * (1.0 + 3.6 * (1.0 - ratio) * ratio ** 0.8)


def nu_mean(s: Serpentine, Re, Pr):
    return (s.straight * nu_straight(Re, Pr, s.d, s.run) + s.bend * nu_bend(Re, Pr, s.d / s.D)) / s.L


def fixed_wall(s: Serpentine, mdot, props, Tin, Tw, p_gas=None, n=400):
    """Outlet temperature, heat rate, film coefficient and pressure drop for a wall at Tw.

    props: dict(rho, cp, mu, k).  With p_gas the density follows the ideal gas law along the pipe.
    """
    G = mdot / s.area
    Re = G * s.d / props["mu"]
    Pr = props["cp"] * props["mu"] / props["k"]
    h = nu_mean(s, Re, Pr) * props["k"] / s.d
    x = (np.arange(n) + 0.5) / n
    ntu = h * np.pi * s.d * s.L / (mdot * props["cp"])
    T = Tw - (Tw - Tin) * np.exp(-ntu * x)
    Tout = Tw - (Tw - Tin) * np.exp(-ntu)
    f = (s.straight * friction_straight(Re) + s.bend * friction_bend(Re, s.d / s.D)) / s.L
    rho = p_gas / (R_AIR * T) if p_gas else np.full(n, props["rho"])
    dp = float(np.mean(f * s.L / s.d * G ** 2 / (2.0 * rho)))
    if p_gas:
        dp += G ** 2 * R_AIR * (Tout - Tin) / p_gas                                 # acceleration
    return {"Re": Re, "Nu": h * s.d / props["k"], "h": h, "Tout": float(Tout),
            "Q": float(mdot * props["cp"] * (Tout - Tin)), "dp": dp}
