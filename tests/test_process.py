"""Gate 5 verification tests (gates/GATE5_SPEC.md)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sdscreen import process as P  # noqa: E402

RHO, MU, D, EPS = 0.6, 3.0e-5, 2.0e-3, 0.38


def _slope(u1, u2):
    a, b = P.ergun_dp_per_length(u1, RHO, MU, D, EPS), P.ergun_dp_per_length(u2, RHO, MU, D, EPS)
    return np.log(b / a) / np.log(u2 / u1)


def test_P1a_slopes():
    u_lo = 0.1 * MU * (1 - EPS) / (RHO * D)          # Re_p = 0.1
    u_hi = 1e5 * MU * (1 - EPS) / (RHO * D)          # Re_p = 1e5
    s_lo, s_hi = _slope(u_lo, 1.1 * u_lo), _slope(u_hi, 1.1 * u_hi)
    print(f"P1a slope low {s_lo:.4f} high {s_hi:.4f}")
    assert abs(s_lo - 1) <= 0.02 and abs(s_hi - 2) <= 0.02


def test_P1b_friction_factor_form():
    for u in (0.01, 0.1, 1.0, 5.0):
        Re = P.particle_reynolds(u, RHO, MU, D, EPS)
        f = 150.0 / Re + 1.75
        ref = f * RHO * u ** 2 * (1 - EPS) / (EPS ** 3 * D)
        assert abs(P.ergun_dp_per_length(u, RHO, MU, D, EPS) / ref - 1) < 1e-12


def test_P2a_eps_ntu_vs_lmtd():
    rng = np.random.default_rng(5)
    worst_q, worst_b = 0.0, 0.0
    for _ in range(200):
        Cmax = rng.uniform(500, 5000)
        Cmin = Cmax * rng.uniform(0.05, 1.0)
        hot_is_min = rng.random() < 0.5
        Ch, Cc = (Cmin, Cmax) if hot_is_min else (Cmax, Cmin)
        UA = rng.uniform(0.1, 20) * Cmin
        Th, Tc = rng.uniform(450, 800), rng.uniform(280, 400)
        r = P.counterflow_eps_ntu(UA, Ch, Cc, Th, Tc)
        q2 = P.counterflow_lmtd_duty(UA, Th, r["T_hot_out"], Tc, r["T_cold_out"])
        worst_q = max(worst_q, abs(q2 / r["Q"] - 1))
        worst_b = max(worst_b, abs(Ch * (Th - r["T_hot_out"]) / r["Q"] - 1), abs(Cc * (r["T_cold_out"] - Tc) / r["Q"] - 1))
    print(f"P2a worst LMTD-vs-eps-NTU {worst_q:.2e}, worst balance {worst_b:.2e}")
    assert worst_q < 1e-9 and worst_b < 1e-12


def test_P2b_balanced_limit():
    a = P.counterflow_eps_ntu(3000.0, 1000.0, 1000.0, 700.0, 300.0)
    b = P.counterflow_eps_ntu(3000.0, 1000.0, 1000.0 * (1 - 1e-6), 700.0, 300.0)
    print(f"P2b balanced eps {a['eps']:.8f} vs near-balanced {b['eps']:.8f}")
    assert abs(a["eps"] - 3.0 / 4.0) < 1e-12 and abs(a["eps"] - b["eps"]) < 1e-5


def test_P3_steam():
    r = P.steam_duty(1.0, 293.15, 101325.0)
    print(f"P3 Tsat {r['T_sat']:.4f} K, hfg {r['h_fg'] / 1e3:.3f} kJ/kg")
    assert abs(r["T_sat"] - 373.124) <= 0.05
    assert abs(r["h_fg"] / 1e3 / 2256.4 - 1) <= 0.001
    assert abs(r["Q"] / (r["h_out"] - r["h_in"]) - 1) < 1e-12


def test_P4_standby():
    r1, L, k = 1.0, 3.0, 0.1
    q, R = P.standby_loss(600.0, 300.0, r1, [(0.4, k)], L)
    ana = 2 * np.pi * k * L * 300.0 / np.log(1.4 / 1.0)
    assert abs(q / ana - 1) < 1e-12                                     # P4a
    q2, R2 = P.standby_loss(600.0, 300.0, r1, [(0.2, k), (0.2, 0.05)], L)
    Rsum = np.log(1.2 / 1.0) / (2 * np.pi * k * L) + np.log(1.4 / 1.2) / (2 * np.pi * 0.05 * L)
    assert abs(R2 / Rsum - 1) < 1e-12                                   # P4b series
    q3, R3 = P.standby_loss(600.0, 300.0, r1, [(0.4, k)], L, h_conv=10.0)
    assert R3 > R and abs((R3 - R) / P.film_resistance(1.4, L, 10.0) - 1) < 1e-12   # film adds
    C = 1.2e9
    tau = C * R
    T_ana = P.lumped_cooldown(600.0, 300.0, C, R, 3 * tau)
    T_num = P.lumped_cooldown_numeric(600.0, 300.0, C, R, 3 * tau, n=20000)
    print(f"P4c cool-down at 3 tau: analytic {T_ana:.4f} K numeric {T_num:.4f} K tau {tau / 3600:.1f} h")
    assert abs(T_num - T_ana) / (T_ana - 300.0) <= 1e-3                 # 0.1 % of the remaining excess


def test_P5_ped_screen_thresholds():
    s = P.ped_article4_screen
    assert "outside" in s("vessel", 0.5, V_L=100)
    assert "sound engineering" in s("vessel", 10, V_L=5)          # PS*V = 50, not above
    assert "Annex II" in s("vessel", 10, V_L=5.1)
    assert "sound engineering" in s("piping", 10, DN=100)         # PS*DN = 1000, not above
    assert "Annex II" in s("piping", 10, DN=101)
    assert "sound engineering" in s("piping", 40, DN=32)          # DN not above 32
    assert "Table 5" in s("vessel", 6, V_L=3, heated_steam_gen_above_110C=True)
