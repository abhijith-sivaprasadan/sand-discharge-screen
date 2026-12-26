"""Analyse one bench run:  python analyse_bench.py run.csv [bench/rig.json]   (method: docs/BENCH_TEST_PLAN.md)

The log starts when the heater is switched on, at even time steps, with constant power.
"""
import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from sdscreen import bench  # noqa: E402

WINDOW = (600.0, 2700.0)


def rig_from(m):
    rod = m["rod_heat_capacity_J_per_K"] / (np.pi * m["rod_radius_m"] ** 2 * m["sand_height_m"])
    return bench.Rig(R=m["tube_inside_radius_m"], H=m["sand_height_m"], r_rod=m["rod_radius_m"], rc_rod=rod)


def analyse(d, m):
    """d: dict of arrays with the template's columns.  Returns conductivity by both methods, the sand heat capacity and the contact."""
    rig, off, rp = rig_from(m), m["zero_offset_K"], np.array(m["thermocouple_radius_m"])
    t = np.asarray(d["time_s"], float)
    T = {c: np.asarray(d[c], float) - off[c] for c in off}
    P = float(np.mean(np.asarray(d["volts"], float) * np.asarray(d["amps"], float)))
    q = P / rig.H
    start = T["T_room"][0]                                    # everything begins at room temperature
    n = max(int(round(60.0 / np.median(np.diff(t)))), 1)      # one-minute means
    cut = len(t) // n * n
    mean = lambda x: x[:cut].reshape(-1, n).mean(axis=1)
    tm, rod = mean(t), mean(T["T_rod"]) - start
    grid = 60.0 * np.arange(1, int(tm[-1] // 60) + 1)
    sand = np.column_stack([np.interp(grid, tm, mean(T[c]) - start) for c in ("T_1", "T_2", "T_3")])
    f = bench.fit_joint(rig, grid, np.column_stack([np.interp(grid, tm, rod), sand]), lambda _: P, rp)
    rig = replace(rig, Rc=f["Rc"])                            # Gate 15: the slope correction must know the contact
    raw = bench.k_slope(tm, rod, q, WINDOW)
    k = raw
    for _ in range(4):                                        # correction for a real rod instead of an ideal line
        s = bench.simulate(rig, k, f["rho_c"], lambda _: P, 0.8, rp, dt=10.0, Nz=12)
        k = raw * k / bench.k_slope(s["t"], s["T"][:, 0], q, WINDOW)
    rho = m["sand_mass_kg"] / (np.pi * (rig.R ** 2 - rig.r_rod ** 2) * rig.H)
    return dict(power_W=P, k_fit_uncertainty_pct=f["uncertainty_pct"]["k"], contact_m2K_W=f["Rc"], contact_uncertainty_pct=f["uncertainty_pct"]["Rc"],
                fit_rms_K=f["rms_K"], k_slope=float(k), k_slope_uncorrected=float(raw), k_fit=f["k"], difference_pct=100 * (f["k"] / float(k) - 1),
                density_kg_m3=float(rho), sand_J_per_kgK=f["rho_c"] / float(rho), room_change_K=float(np.ptp(T["T_room"])), rod_max_C=float(T["T_rod"].max()))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    x = np.genfromtxt(sys.argv[1], delimiter=",", names=True)
    meta = json.loads(Path(sys.argv[2] if len(sys.argv) > 2 else ROOT / "bench" / "rig.json").read_text())
    print(json.dumps(analyse({n: x[n] for n in x.dtype.names}, meta), indent=1))
