"""Generic process-circuit and standby-loss building blocks.  See gates/GATE5_SPEC.md."""
from __future__ import annotations

import numpy as np


def ergun_dp_per_length(u, rho, mu, d, eps):
    """Packed-bed pressure gradient [Pa/m], superficial velocity u [m/s]."""
    visc = 150.0 * mu * u * (1 - eps) ** 2 / (eps ** 3 * d ** 2)
    iner = 1.75 * rho * u ** 2 * (1 - eps) / (eps ** 3 * d)
    return visc + iner


def particle_reynolds(u, rho, mu, d, eps):
    return rho * u * d / (mu * (1 - eps))


def counterflow_eps_ntu(UA, C_hot, C_cold, T_hot_in, T_cold_in):
    """Counterflow exchanger by effectiveness-NTU.  Returns dict(Q, T_hot_out, T_cold_out, eps, NTU, Cr)."""
    Cmin, Cmax = min(C_hot, C_cold), max(C_hot, C_cold)
    ntu, cr = UA / Cmin, Cmin / Cmax
    if abs(1.0 - cr) < 1e-12:
        eps = ntu / (1.0 + ntu)
    else:
        e = np.exp(-ntu * (1.0 - cr))
        eps = (1.0 - e) / (1.0 - cr * e)
    Q = eps * Cmin * (T_hot_in - T_cold_in)
    return {"Q": Q, "T_hot_out": T_hot_in - Q / C_hot, "T_cold_out": T_cold_in + Q / C_cold,
            "eps": eps, "NTU": ntu, "Cr": cr}


def counterflow_lmtd_duty(UA, T_hot_in, T_hot_out, T_cold_in, T_cold_out):
    """Duty implied by U A x LMTD at the given terminal temperatures (counterflow)."""
    d1 = T_hot_in - T_cold_out
    d2 = T_hot_out - T_cold_in
    lmtd = d1 if abs(d1 - d2) < 1e-12 * max(abs(d1), 1.0) else (d1 - d2) / np.log(d1 / d2)
    return UA * lmtd


def steam_duty(m_dot, T_feed_K, p_Pa):
    """Feedwater at T_feed (liquid, pressure p) to saturated steam at p.  CoolProp (IAPWS)."""
    import CoolProp.CoolProp as CP

    h_in = CP.PropsSI("H", "T", T_feed_K, "P", p_Pa, "Water")
    h_out = CP.PropsSI("H", "P", p_Pa, "Q", 1, "Water")
    return {"Q": m_dot * (h_out - h_in), "h_in": h_in, "h_out": h_out,
            "T_sat": CP.PropsSI("T", "P", p_Pa, "Q", 1, "Water"),
            "h_fg": h_out - CP.PropsSI("H", "P", p_Pa, "Q", 0, "Water")}


def cylinder_layer_resistance(r1, r2, k, L):
    return np.log(r2 / r1) / (2.0 * np.pi * k * L)


def film_resistance(r_out, L, h_conv, eps_rad=0.0, T_s=None, T_inf=None):
    """External film: convection plus linearised radiation (sigma = 5.670374419e-8)."""
    h = h_conv
    if eps_rad > 0.0:
        sig = 5.670374419e-8
        h += eps_rad * sig * (T_s + T_inf) * (T_s ** 2 + T_inf ** 2)
    return 1.0 / (h * 2.0 * np.pi * r_out * L)


def standby_loss(T_in, T_inf, r_in, layers, L, h_conv=0.0, eps_rad=0.0, T_s=None):
    """Steady loss [W] through insulation layers [(thickness, k), ...] and an external film (if h given)."""
    R, r = 0.0, r_in
    for th, k in layers:
        R += cylinder_layer_resistance(r, r + th, k, L)
        r += th
    if h_conv > 0.0 or eps_rad > 0.0:
        R += film_resistance(r, L, h_conv, eps_rad, T_s if T_s is not None else T_in, T_inf)
    return (T_in - T_inf) / R, R


def lumped_cooldown(T0, T_inf, C, R, t):
    return T_inf + (T0 - T_inf) * np.exp(-np.asarray(t) / (C * R))


def lumped_cooldown_numeric(T0, T_inf, C, R, t_end, n=200000):
    """Backward-Euler march of C dT/dt = -(T - T_inf)/R (independent of the closed form)."""
    dt = t_end / n
    T = T0
    for _ in range(n):
        T = (C / dt * T + T_inf / R) / (C / dt + 1.0 / R)
    return T


def ped_article4_screen(item, PS_bar, V_L=None, DN=None, heated_steam_gen_above_110C=False):
    """Screening ONLY against the Art. 4(1) thresholds of Directive 2014/68/EU (fluid Group 2: non-dangerous gases/liquids, steam).
    Returns a text verdict; it does not assign a conformity category and is not a compliance assessment."""
    if PS_bar <= 0.5:
        return "outside PED scope (PS <= 0.5 bar)"
    if heated_steam_gen_above_110C and (V_L or 0) > 2:
        return "Art. 4(1)(b) heated steam generator, V > 2 L: Annex II Table 5 applies, category must be assessed"
    if item == "vessel":
        if V_L > 1 and (PS_bar * V_L > 50 or PS_bar > 1000):
            return "above Art. 4(1)(a) Group 2 limits: Annex II vessel table applies"
        return "within Art. 4(3) sound engineering practice (Group 2 vessel)"
    if item == "piping":
        if DN > 32 and PS_bar * DN > 1000:
            return "above Art. 4(1)(c) Group 2 gas piping limits: Annex II piping table applies"
        return "within Art. 4(3) sound engineering practice (Group 2 piping, gas)"
    raise ValueError(item)
