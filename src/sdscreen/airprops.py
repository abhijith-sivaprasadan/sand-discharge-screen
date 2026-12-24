"""Air transport and thermodynamic properties at 1 atm, 250-950 K, as polynomial fits.

The coefficients in airprops_fit.json were generated once from CoolProp (HEOS, "Air")
by `fit_and_save()`; `max_rel_error()` re-checks them against CoolProp when it is
installed (tests/test_bed1d.py does this, and skips if CoolProp is absent).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

_FIT = Path(__file__).with_name("airprops_fit.json")
T_MID, T_SCALE, DEG = 600.0, 350.0, 5
R_AIR = 287.058  # J/kg/K, ideal-gas constant of dry air
P_ATM = 101325.0


def fit_and_save(p: float = P_ATM) -> dict:
    import CoolProp.CoolProp as CP
    T = np.linspace(250.0, 950.0, 141)
    x = (T - T_MID) / T_SCALE
    out = {"T_mid": T_MID, "T_scale": T_SCALE, "deg": DEG, "p": p}
    for name, key in (("cp", "C"), ("k", "L"), ("mu", "V")):
        y = np.array([CP.PropsSI(key, "T", t, "P", p, "Air") for t in T])
        out[name] = np.polynomial.polynomial.polyfit(x, y, DEG).tolist()
    _FIT.write_text(json.dumps(out, indent=1))
    return out


def coeffs() -> dict:
    return json.loads(_FIT.read_text())


def _poly(c, T):
    x = (np.asarray(T, float) - T_MID) / T_SCALE
    return np.polynomial.polynomial.polyval(x, c)


def cp(T):
    return _poly(coeffs()["cp"], T)


def k(T):
    return _poly(coeffs()["k"], T)


def mu(T):
    return _poly(coeffs()["mu"], T)


def rho(T, p: float = P_ATM):
    return p / (R_AIR * np.asarray(T, float))


def max_rel_error() -> dict[str, float]:
    import CoolProp.CoolProp as CP
    T = np.linspace(280.0, 900.0, 63)
    res = {}
    for name, key, f in (("cp", "C", cp), ("k", "L", k), ("mu", "V", mu)):
        ref = np.array([CP.PropsSI(key, "T", t, "P", P_ATM, "Air") for t in T])
        res[name] = float(np.max(np.abs(f(T) / ref - 1.0)))
    ref = np.array([CP.PropsSI("D", "T", t, "P", P_ATM, "Air") for t in T])
    res["rho_ideal_gas"] = float(np.max(np.abs(rho(T) / ref - 1.0)))
    return res
