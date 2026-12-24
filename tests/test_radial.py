"""Gate 4 verification tests V1-V4 (gates/GATE4_SPEC.md)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sdscreen import radial  # noqa: E402

K = 0.5
RC = 1.5e6


def test_V1_steady_log_profile():
    # large dt_factor reaches steady state quickly; backward Euler is unconditionally stable
    r = radial.simulate(K, Rc=0.0, N=400, outer="dirichlet", T_out=600.0, T0=450.0, t_end=1e9, dt_factor=0.5)
    ri, R = 0.020, 0.100
    ana = 300.0 + 300.0 * np.log(r["r"] / ri) / np.log(R / ri)
    err = np.max(np.abs(r["T_final"] - ana)) / 300.0
    print(f"V1 steady log-profile max error = {100 * err:.4f} % of dT")
    assert err <= 0.005


def test_V2_early_time_semi_infinite():
    ri = 0.020
    alpha = K / RC
    t = (0.1 * ri) ** 2 / alpha
    r = radial.simulate(K, Rc=0.0, N=2000, dt=0.1, t_end=t)
    E_num = r["E"][-1]
    tt = r["t"][-1]
    E_ana = 2.0 * K * 300.0 * np.sqrt(tt / (np.pi * alpha)) * 2.0 * np.pi * ri
    rel = abs(E_num - E_ana) / E_ana
    print(f"V2 early-time energy: numeric {E_num:.3f} analytic {E_ana:.3f} J/m rel diff {100 * rel:.2f} %")
    assert rel <= 0.08


def test_V3_closure():
    r = radial.simulate(K, Rc=6.8e-4, N=200, t_end=3.0e4)
    print(f"V3 closure residual = {r['closure']:.3e} J/m (Etot {r['Etot']:.3e})")
    assert abs(r["closure"]) / r["Etot"] < 1e-9


def test_V4_grid_and_dt():
    base = radial.simulate(K, Rc=6.8e-4, N=200, stop_fraction=0.5)["t_stop"]
    fineN = radial.simulate(K, Rc=6.8e-4, N=400, stop_fraction=0.5)["t_stop"]
    fineT = radial.simulate(K, Rc=6.8e-4, N=200, stop_fraction=0.5, dt_factor=2.5e-4)["t_stop"]
    dN, dT = abs(fineN - base) / fineN, abs(fineT - base) / fineT
    print(f"V4 t50: N200 {base:.1f} s, N400 {fineN:.1f} s ({100 * dN:.3f} %), dt/2 {fineT:.1f} s ({100 * dT:.3f} %)")
    assert dN <= 0.02 and dT <= 0.02


def test_V3b_closure_with_outer_dirichlet():
    r = radial.simulate(K, Rc=6.8e-4, N=200, outer="dirichlet", T_out=500.0, t_end=3.0e4)
    print(f"V3b closure (outer Dirichlet) = {r['closure']:.3e} J/m, outer flux energy {r['E_outer']:.3e} J/m")
    assert r["E_outer"] != 0.0
    assert abs(r["closure"]) / r["Etot"] < 1e-9
