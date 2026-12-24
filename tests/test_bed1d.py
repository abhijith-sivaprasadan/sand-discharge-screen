"""Gate 2 verification tests (criteria C, D, E of gates/GATE2_SPEC.md)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sdscreen import airprops, bed1d, dlr  # noqa: E402
from sdscreen.bed1d import Bed  # noqa: E402


def _const_bed(N, dt, ntu_factor=1.0):
    """Constant-property, loss-free, k_eff=0 bed with the nominal-case NTU (~130) scaled."""
    G0 = 38.0 * 1.2485 / 3600.0 / (np.pi * 0.205 ** 2 / 4.0)
    b = Bed(N=N, dt=dt, const=True, cpg_c=1100.0, cps_c=1000.0, rho_g_c=0.5, k_eff=0.0,
            U_w=0.0, t_w=0.0, h_fixed=5.7e5 * ntu_factor)
    return b, G0


def _ntu_tau(b, G):
    Hv = b.h_fixed
    Cs = (1 - b.eps) * b.rho_p * b.cps_c
    ntu = Hv * b.H / (G * b.cpg_c)
    shift = b.eps * b.rho_g_c * b.H / G
    return ntu, Hv / Cs, shift


def _analytic_error(N, dt, factor):
    b, G = _const_bed(N, dt, factor)
    ntu, rate, shift = _ntu_tau(b, G)
    t_end = (ntu + 8 * np.sqrt(ntu) + 40) / rate
    n = int(t_end / dt)
    t = (np.arange(n) + 1) * dt
    T0, Tin = 300.0, 400.0
    r = bed1d.simulate(b, np.full(n, Tin), np.full(n, G), T0, T0, heights_m=(b.H * (1 - 0.5 / N),))
    num = (r["Tg"][:, 0] - T0) / (Tin - T0)
    ana = bed1d.anzelius_schumann_outlet(ntu, rate * (t - shift))
    return float(np.sqrt(np.mean((num - ana) ** 2)))


@pytest.mark.parametrize("factor", [1 / 3, 1.0, 3.0])
@pytest.mark.parametrize("N,dt", [(200, 5.0), (400, 2.5)])
def test_D_anzelius_schumann(N, dt, factor):
    err = _analytic_error(N, dt, factor)
    print(f"Anzelius-Schumann RMS error N={N} dt={dt} NTUx{factor:.2f}: {err:.4f}")
    assert err <= 0.02


def test_C_energy_closure_adiabatic_constant_props():
    b, G = _const_bed(200, 5.0)
    n = 400
    r = bed1d.simulate(b, np.full(n, 420.0), np.full(n, G), 300.0, 300.0)
    ein, eout, dstore, eloss = r["diag"]
    assert eloss == 0.0
    assert abs((ein - eout) - dstore) / ein < 1e-3
    assert abs((ein - eout) - dstore) / ein < 1e-9  # the scheme is exactly conservative


def test_E_c_core_matches_python_reference():
    b = Bed(N=24, dt=10.0, H=0.1, U_w=4.0, t_w=0.004, k_eff=1.2)
    n = 60
    Tin = 300.0 + 150.0 * (1 - np.exp(-np.arange(n) / 15.0))
    G = np.linspace(0.35, 0.40, n)
    c = bed1d.simulate(b, Tin, G, 295.0, 293.0, heights_m=(0.02, 0.05, 0.09))
    p = bed1d.simulate_py(b, Tin, G, 295.0, 293.0, heights_m=(0.02, 0.05, 0.09))
    assert np.max(np.abs(c["Tg"] - p["Tg"])) < 1e-9
    assert np.max(np.abs(c["Ts"] - p["Ts"])) < 1e-9


def test_E_airprops_match_coolprop():
    pytest.importorskip("CoolProp")
    e = airprops.max_rel_error()
    assert max(e.values()) < 1e-3


def test_E_qa_spike_flagged_ramp_preserved():
    t = np.arange(3000.0)
    ramp = 20.0 + 0.5 * t  # 0.5 K/s, 1520 C at the end is out of range -> use a smaller ramp
    ramp = np.minimum(ramp, 500.0)
    x = ramp.copy()
    x[1000:1003] = 1800.0   # electrical spike
    x[2000] = 300.0         # single-sample dropout
    f, rng, sp = dlr.flag_channel(x, "TR401-045a")
    assert f[1000:1003].all() and f[2000]
    clean = np.delete(np.arange(3000), np.r_[998:1006, 1998:2003])
    assert not f[clean].any(), "a genuine monotone ramp must not be flagged"


def test_E_qa_range_rule():
    x = np.full(200, 100.0)
    x[50] = 560.0
    f, rng, sp = dlr.flag_channel(x, "TR401-045a")
    assert rng[50] and f[48:53].all()
    f2, rng2, _ = dlr.flag_channel(x, "TR200")
    assert not rng2[50]  # 560 C is inside the TR200 range (to 650 C)


# ---- Gate 3a (gates/GATE3A_SPEC.md): second-order option ------------------------------------
def _analytic_error_o2(N, dt, factor):
    b, G = _const_bed(N, dt, factor)
    from dataclasses import replace
    b = replace(b, order=2)
    ntu, rate, shift = _ntu_tau(b, G)
    t_end = (ntu + 8 * np.sqrt(ntu) + 40) / rate
    n = int(t_end / dt)
    t = (np.arange(n) + 1) * dt
    T0, Tin = 300.0, 400.0
    r = bed1d.simulate(b, np.full(n, Tin), np.full(n, G), T0, T0, heights_m=(b.H * (1 - 0.5 / N),))
    num = (r["Tg"][:, 0] - T0) / (Tin - T0)
    ana = bed1d.anzelius_schumann_outlet(ntu, rate * (t - shift))
    return float(np.sqrt(np.mean((num - ana) ** 2)))


@pytest.mark.parametrize("factor", [1 / 3, 1.0, 3.0])
def test_D2_second_order(factor):
    e1 = _analytic_error_o2(200, 5.0, factor)
    e2 = _analytic_error_o2(400, 2.5, factor)
    print(f"order2 NTUx{factor:.2f}: e(200,5)={e1:.5f} e(400,2.5)={e2:.5f} ratio={e1 / e2:.2f}")
    assert e1 <= 0.02   # D2a
    assert e2 <= 0.02   # D2b
    assert e1 / e2 >= 2.0  # D2c


def test_E2_c_core_matches_python_reference_order2():
    from dataclasses import replace
    b = replace(Bed(N=24, dt=10.0, H=0.1, U_w=4.0, t_w=0.004, k_eff=1.2), order=2)
    n = 60
    Tin = 300.0 + 150.0 * (1 - np.exp(-np.arange(n) / 15.0))
    G = np.linspace(0.35, 0.40, n)
    c = bed1d.simulate(b, Tin, G, 295.0, 293.0, heights_m=(0.02, 0.05, 0.09))
    p = bed1d.simulate_py(b, Tin, G, 295.0, 293.0, heights_m=(0.02, 0.05, 0.09))
    assert np.max(np.abs(c["Tg"] - p["Tg"])) < 1e-9
    assert np.max(np.abs(c["Ts"] - p["Ts"])) < 1e-9


# ---- Gate 3b (gates/GATE3B_SPEC.md): implicit second-order option (order=3) -----------------
def _run_o3(N, dt, factor, order=3):
    from dataclasses import replace
    b, G = _const_bed(N, dt, factor)
    b = replace(b, order=order)
    ntu, rate, shift = _ntu_tau(b, G)
    t_end = (ntu + 8 * np.sqrt(ntu) + 40) / rate
    n = int(t_end / dt)
    t = (np.arange(n) + 1) * dt
    T0, Tin = 300.0, 400.0
    r = bed1d.simulate(b, np.full(n, Tin), np.full(n, G), T0, T0, heights_m=(b.H * (1 - 0.5 / N),))
    num = (r["Tg"][:, 0] - T0) / (Tin - T0)
    ana = bed1d.anzelius_schumann_outlet(ntu, rate * (t - shift))
    return num, ana


@pytest.mark.parametrize("factor", [1 / 3, 1.0, 3.0])
def test_D3_implicit_second_order(factor):
    errs = []
    for N, dt in [(200, 5.0), (400, 2.5)]:
        num, ana = _run_o3(N, dt, factor)
        errs.append(float(np.sqrt(np.mean((num - ana) ** 2))))
    print(f"order3 NTUx{factor:.2f}: e(200,5)={errs[0]:.5f} e(400,2.5)={errs[1]:.5f} ratio={errs[0] / errs[1]:.2f}")
    assert errs[0] <= 0.02 and errs[1] <= 0.02   # D3a, D3b
    assert errs[0] / errs[1] >= 2.0              # D3c


@pytest.mark.parametrize("factor", [0.1, 1 / 3, 1.0, 3.0, 10.0])
@pytest.mark.parametrize("N,dt", [(100, 10.0), (200, 5.0), (400, 2.5), (800, 1.25)])
def test_S_stability_sweep_order3(N, dt, factor):
    num, _ = _run_o3(N, dt, factor)
    print(f"S order3 N={N} dt={dt} f={factor:.2f}: min={np.nanmin(num):.4f} max={np.nanmax(num):.4f}")
    assert np.all(np.isfinite(num))
    assert np.min(num) >= -0.05 and np.max(num) <= 1.05


def test_E3_c_core_matches_python_reference_order3():
    from dataclasses import replace
    b = replace(Bed(N=24, dt=10.0, H=0.1, U_w=4.0, t_w=0.004, k_eff=1.2), order=3)
    n = 60
    Tin = 300.0 + 150.0 * (1 - np.exp(-np.arange(n) / 15.0))
    G = np.linspace(0.35, 0.40, n)
    c = bed1d.simulate(b, Tin, G, 295.0, 293.0, heights_m=(0.02, 0.05, 0.09))
    p = bed1d.simulate_py(b, Tin, G, 295.0, 293.0, heights_m=(0.02, 0.05, 0.09))
    assert np.max(np.abs(c["Tg"] - p["Tg"])) < 1e-9
    assert np.max(np.abs(c["Ts"] - p["Ts"])) < 1e-9
