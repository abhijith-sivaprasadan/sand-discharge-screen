"""1-D two-phase packed-bed model: Python interface, C core, dense-matrix reference.

See gates/GATE2_SPEC.md for the model definition.  `simulate` calls the C core
(compiled on first use); `simulate_py` is an independent implementation that
assembles the full matrix and solves it with numpy.linalg (used only for tests).
"""
from __future__ import annotations

import ctypes
import os
import subprocess
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

from . import airprops

_HERE = Path(__file__).parent
_SO = _HERE / "_bed1d.so"
_lib = None

RHO_ST, C_ST = 7850.0, 500.0


def _load():
    global _lib
    if _lib is None:
        src = _HERE / "bed1d.c"
        if (not _SO.exists()) or _SO.stat().st_mtime < src.stat().st_mtime:
            # Build under a private name, then rename: parallel test workers may all get here at once.
            tmp = _HERE / f"_bed1d.{os.getpid()}.so"
            subprocess.check_call(["gcc", "-O3", "-march=native", "-shared", "-fPIC",
                                   "-o", str(tmp), str(src), "-lm"])
            try:
                os.replace(tmp, _SO)
            except PermissionError:      # Windows: another worker has already installed and loaded it
                tmp.unlink()
                if _SO.stat().st_mtime < src.stat().st_mtime:
                    raise
        _lib = ctypes.CDLL(str(_SO))
        dp = ctypes.POINTER(ctypes.c_double)
        ip = ctypes.POINTER(ctypes.c_int)
        _lib.bed1d_run.argtypes = [dp, dp, dp, ctypes.c_int, dp, dp, ctypes.c_int, ip, dp, dp, dp, dp]
        _lib.bed1d_run.restype = ctypes.c_int
    return _lib


@dataclass(frozen=True)
class Bed:
    N: int = 200
    H: float = 0.100
    D: float = 0.205
    eps: float = 0.377
    dp: float = 2.130e-3
    rho_p: float = 3600.0
    cp_mult: float = 1.0
    k_eff: float = 1.75
    h_mult: float = 1.0
    U_w: float = 5.0
    t_w: float = 3.0e-3
    rho_N: float = 1.2485
    dt: float = 5.0
    # constant-property switch (tests): const=True uses cpg, cps, kg, mu, rho_g below
    const: bool = False
    cpg_c: float = 1000.0
    cps_c: float = 1000.0
    kg_c: float = 0.05
    mu_c: float = 3.0e-5
    rho_g_c: float = 0.5
    h_fixed: float = 0.0  # W/m3K volumetric if > 0 (tests)
    order: int = 1  # 1: upwind + backward Euler (Gate 2); 2: BDF2 + Fromm deferred correction (Gate 3a)

    @property
    def area(self) -> float:
        return np.pi * self.D ** 2 / 4.0

    def mass_flux(self, Q_Nm3h):
        return np.asarray(Q_Nm3h, float) * self.rho_N / 3600.0 / self.area


def _pvec(b: Bed, Tamb: float, T0: float) -> np.ndarray:
    return np.array([b.N, b.H, b.D, b.eps, b.dp, b.rho_p, b.cp_mult, b.k_eff, b.h_mult, b.U_w,
                     b.t_w, b.dt, Tamb, T0, 1.0 if b.const else 0.0, b.cpg_c, b.cps_c, b.h_fixed,
                     b.rho_g_c, b.kg_c, b.mu_c, float(b.order)], float)


def _cf():
    c = airprops.coeffs()
    return (np.array(c["cp"] + c["k"] + c["mu"], float), np.array([c["T_mid"], c["T_scale"]], float))


def probe_cells(b: Bed, heights_m) -> np.ndarray:
    return np.minimum(b.N - 1, np.maximum(0, np.floor(np.asarray(heights_m) / b.H * b.N).astype(int)))


def simulate(b: Bed, Tin_K, G, T0_K, Tamb_K, heights_m=(0.025, 0.048, 0.075, 0.098)):
    """Run the C core.  Tin_K, G: arrays at the end of each dt step.

    Returns dict(Tg, Ts: arrays [nsteps, nprobe]; diag: (E_in, E_out, dE_store, E_loss) J per m2;
    Tg_final, Ts_final).
    """
    lib = _load()
    Tin = np.ascontiguousarray(Tin_K, float)
    Gc = np.ascontiguousarray(G, float)
    n = len(Tin)
    pr = probe_cells(b, heights_m).astype(np.int32)
    out = np.zeros((n, len(pr), 2))
    diag = np.zeros(4)
    Tgf, Tsf = np.zeros(b.N), np.zeros(b.N)
    cf, tg = _cf()
    pv = _pvec(b, Tamb_K, T0_K)
    d = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_double))
    rc = lib.bed1d_run(d(pv), d(cf), d(tg), n, d(Tin), d(Gc), len(pr),
                       pr.ctypes.data_as(ctypes.POINTER(ctypes.c_int)), d(out), d(diag), d(Tgf), d(Tsf))
    if rc != 0:
        raise RuntimeError("bed1d_run failed")
    return {"Tg": out[:, :, 0], "Ts": out[:, :, 1], "diag": diag, "Tg_final": Tgf, "Ts_final": Tsf}


def _cp_alumina(T):
    T = np.asarray(T, float)
    return np.where(T <= 500.0, 775.0 + (940.0 - 775.0) * (T - 298.0) / 202.0,
                    940.0 + (1090.0 - 940.0) * (T - 500.0) / 300.0)


def simulate_py(b: Bed, Tin_K, G, T0_K, Tamb_K, heights_m=(0.025, 0.048, 0.075, 0.098)):
    """Independent dense-matrix implementation (small N only)."""
    N, dz = b.N, b.H / b.N
    as_ = 6.0 * (1.0 - b.eps) / b.dp
    Lv = b.U_w * 4.0 / b.D
    Cst = RHO_ST * C_ST * 4.0 * b.t_w / b.D
    c = airprops.coeffs()
    Tg = np.full(N, float(T0_K))
    Ts = np.full(N, float(T0_K))
    pr = probe_cells(b, heights_m)
    outg, outs = [], []
    Tgp, Tsp = Tg.copy(), Ts.copy()
    for n in range(len(Tin_K)):
        g = float(G[n])
        bdf2 = b.order >= 2 and n >= 1
        a1 = 1.5 if bdf2 else 1.0
        Tgx = 2.0 * Tg - Tgp if bdf2 else Tg.copy()
        Tf = 0.5 * (Tg + Ts)
        if b.const:
            cpg = np.full(N, b.cpg_c); kg = np.full(N, b.kg_c); mu = np.full(N, b.mu_c)
            rhog = np.full(N, b.rho_g_c); cps = np.full(N, b.cps_c)
        else:
            cpg = airprops._poly(c["cp"], Tg); kg = airprops._poly(c["k"], Tf); mu = airprops._poly(c["mu"], Tf)
            rhog = airprops.P_ATM / (airprops.R_AIR * Tg); cps = _cp_alumina(Ts) * b.cp_mult
        if b.h_fixed > 0:
            Hv = np.full(N, b.h_fixed)
        else:
            Re = g * b.dp / mu; Pr = cpg * mu / kg
            Hv = b.h_mult * (2.0 + 1.1 * Pr ** (1 / 3) * Re ** 0.6) * kg / b.dp * as_
        Cg = b.eps * rhog * cpg
        Cs = (1.0 - b.eps) * b.rho_p * cps + Cst
        a_up = g * cpg / dz
        kd = b.k_eff / dz ** 2
        M = np.zeros((2 * N, 2 * N)); r = np.zeros(2 * N)
        for i in range(N):
            ig, is_ = 2 * i, 2 * i + 1
            M[ig, ig] = a1 * Cg[i] / b.dt + a_up[i] + Hv[i]; M[ig, is_] = -Hv[i]
            r[ig] = Cg[i] / b.dt * ((2.0 * Tg[i] - 0.5 * Tgp[i]) if bdf2 else Tg[i])
            if b.order == 2:
                dR = 0.25 * (Tgx[i + 1] - Tgx[i - 1]) if 1 <= i <= N - 2 else 0.0
                dL = 0.25 * (Tgx[i] - Tgx[i - 2]) if i >= 2 else 0.0
                r[ig] -= a_up[i] * (dR - dL)
            if i == 0:
                r[ig] += a_up[i] * Tin_K[n]
            elif b.order == 3:
                if i == 1:
                    M[ig, ig] += 0.5 * a_up[i]; M[ig, 2 * (i - 1)] = -1.5 * a_up[i]
                else:
                    M[ig, ig] += 0.5 * a_up[i]; M[ig, 2 * (i - 1)] = -2.0 * a_up[i]; M[ig, 2 * (i - 2)] = 0.5 * a_up[i]
            else:
                M[ig, 2 * (i - 1)] = -a_up[i]
            nb = 1.0 if i in (0, N - 1) else 2.0
            M[is_, is_] = a1 * Cs[i] / b.dt + nb * kd + Hv[i] + Lv; M[is_, ig] = -Hv[i]
            r[is_] = Cs[i] / b.dt * ((2.0 * Ts[i] - 0.5 * Tsp[i]) if bdf2 else Ts[i]) + Lv * Tamb_K
            if i > 0:
                M[is_, 2 * (i - 1) + 1] = -kd
            if i < N - 1:
                M[is_, 2 * (i + 1) + 1] = -kd
        x = np.linalg.solve(M, r)
        Tgp, Tsp = Tg, Ts
        Tg, Ts = x[0::2].copy(), x[1::2].copy()
        outg.append(Tg[pr]); outs.append(Ts[pr])
    return {"Tg": np.array(outg), "Ts": np.array(outs), "Tg_final": Tg, "Ts_final": Ts}


def anzelius_schumann_outlet(ntu: float, tau: np.ndarray) -> np.ndarray:
    """Gas outlet temperature (0..1) for a step inlet into an initially cold bed.

    theta_g(xi, tau) = 1 - exp(-tau) * int_0^xi exp(-eta) I0(2 sqrt(tau eta)) d eta,
    with xi = NTU = h a_s H / (G c_g) and tau = h a_s (t - eps rho_g H / G) / C_s.
    (Gas heat capacity negligible except for the transport delay.)
    """
    from scipy.integrate import quad
    from scipy.special import ive

    out = np.empty_like(np.asarray(tau, float))
    for j, t in enumerate(np.asarray(tau, float)):
        if t <= 0:
            out[j] = np.exp(-ntu)
            continue
        f = lambda eta: ive(0, 2.0 * np.sqrt(t * eta)) * np.exp(-(np.sqrt(t) - np.sqrt(eta)) ** 2)
        out[j] = 1.0 - quad(f, 0.0, ntu, limit=200)[0]
    return out
