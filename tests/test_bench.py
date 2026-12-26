"""Bench test tools (docs/BENCH_TEST_PLAN.md), checked on simulated data.  No real measurements yet."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import analyse_bench as ab  # noqa: E402
from sdscreen import bench  # noqa: E402

META = json.loads((ROOT / "bench" / "rig.json").read_text())


def test_energy_balance_and_steady_profile():
    r = bench.simulate(bench.Rig(U_end=1e-9), 0.25, 1.3e6, lambda t: 4.0, 40.0, np.array([0.012, 0.045]), dt=300.0)
    assert abs(r["closure"]) < 1e-9
    assert abs(bench.k_steady(r["T"][-1, 1], r["T"][-1, 2], 0.012, 0.045, 4.0 / 0.3) / 0.25 - 1) < 0.005


def test_slope_method_on_an_ideal_line_source():
    """Exponential-integral solution: the slope method must return the conductivity put in."""
    from scipy.special import exp1
    k, a, q, r = 0.25, 2e-7, 13.3, 0.0005
    t = np.arange(60.0, 3000.0, 10.0)
    assert abs(bench.k_slope(t, q / (4 * np.pi * k) * exp1(r ** 2 / (4 * a * t)), q, ab.WINDOW) / k - 1) < 0.002


def test_analysis_of_the_one_hour_agar_run():
    k, m = 0.606, META | {"sand_mass_kg": 3.68}
    rig = ab.rig_from(m)
    r = bench.simulate(rig, k, 4.18e6, lambda t: 4.0, 1.0, np.array(m["thermocouple_radius_m"]), dt=10.0)
    T, n = 21.0 + r["T"], len(r["t"])
    d = dict(time_s=r["t"], T_rod=T[:, 0], T_1=T[:, 1], T_2=T[:, 2], T_3=T[:, 3], T_room=np.full(n, 21.0), volts=np.full(n, 12.0), amps=np.full(n, 1 / 3))
    assert abs(ab.analyse(d, m)["k_slope"] / k - 1) < 0.03


def test_analysis_recovers_known_sand():
    k, cp = 0.21, 780.0
    rig = ab.rig_from(META)
    rho = META["sand_mass_kg"] / (np.pi * (rig.R ** 2 - rig.r_rod ** 2) * rig.H)
    r = bench.simulate(rig, k, rho * cp, lambda t: 4.0, 5.0, np.array(META["thermocouple_radius_m"]), dt=20.0)
    T = 21.0 + r["T"] + np.random.default_rng(1).normal(0, 0.05, r["T"].shape)
    n = len(r["t"])
    d = dict(time_s=r["t"], T_rod=T[:, 0], T_1=T[:, 1], T_2=T[:, 2], T_3=T[:, 3], T_room=np.full(n, 21.0), volts=np.full(n, 12.0), amps=np.full(n, 1 / 3))
    out = ab.analyse(d, META)
    assert abs(out["k_slope"] / k - 1) < 0.03 and abs(out["k_fit"] / k - 1) < 0.015 and abs(out["sand_J_per_kgK"] / cp - 1) < 0.02


def test_analysis_finds_a_poor_contact():
    """Gate 15: with a contact twenty times worse than designed for, a misplaced sensor and power 1 % off, k must still come out right."""
    from dataclasses import replace
    k, Rc = 0.18, 0.02
    rig = replace(ab.rig_from(META), Rc=Rc)
    r = bench.simulate(rig, k, 1.28e6, lambda t: 3.0, 5.0, np.array(META["thermocouple_radius_m"]) + [4e-4, 0.0, 0.0], dt=20.0)
    T = 21.0 + 1.01 * r["T"] + np.random.default_rng(2).normal(0, 0.05, r["T"].shape)
    n = len(r["t"])
    d = dict(time_s=r["t"], T_rod=T[:, 0], T_1=T[:, 1], T_2=T[:, 2], T_3=T[:, 3], T_room=np.full(n, 21.0), volts=np.full(n, 10.0), amps=np.full(n, 0.3))
    out = ab.analyse(d, META)
    assert abs(out["k_fit"] / k - 1) < 0.04 and abs(out["k_slope"] / k - 1) < 0.04 and abs(out["contact_m2K_W"] / Rc - 1) < 0.10
