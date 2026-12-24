"""Design and uncertainty of the sand conductivity bench test (docs/BENCH_TEST_PLAN.md).  Simulated data only."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from sdscreen import bench  # noqa: E402

RIG, R_PROBE, P0 = bench.Rig(), np.array([0.012, 0.025, 0.045]), 4.0
RHOC = 1600.0 * 800.0                      # assumed for the design; the test measures both
WINDOW = (600.0, 2700.0)
MESH = dict(dt=120.0, Nr=30, Nz=12)
# one standard deviation of each error source, assumed
SD = dict(position_mm=0.5, offset_K=0.1, noise_K=0.1, power_pct=1.0, length_pct=1.0, room_drift_K=0.3)


def heat(t):
    return P0


def profile(t):
    """Run 2: 2 h full power, 1 h half power, 2 h off."""
    return P0 if t < 7200 else 0.5 * P0 if t < 10800 else 0.0


def slope_bias(k, rig=RIG, rho_c=RHOC, mesh=dict(dt=10.0, Nr=60, Nz=12)):
    """Slope result / true k: the rod is not an ideal line, so the plain formula needs a small correction."""
    r = bench.simulate(rig, k, rho_c, heat, 0.8, R_PROBE, **mesh)
    return bench.k_slope(r["t"], r["T"][:, 0], P0 / RIG.H, WINDOW) / k


def draw(job):
    """One imagined test: true rig with errors, analysed as if there were none."""
    seed, k, sd = job
    g = np.random.default_rng(seed)
    rp = R_PROBE + g.normal(0, 1e-3 * sd["position_mm"], 3)
    scale = 1 + g.normal(0, 0.01 * sd["power_pct"]) + g.normal(0, 0.01 * sd["length_pct"])
    off, drift = g.normal(0, sd["offset_K"], 4), g.normal(0, sd["room_drift_K"])

    def measure(power, hours):
        r = bench.simulate(RIG, k, RHOC, lambda t: scale * power(t), hours, rp, **MESH)
        n = r["T"].shape
        return r["t"], r["T"] + off + g.normal(0, sd["noise_K"], n) + drift * (r["t"] / r["t"][-1])[:, None]

    t, T = measure(heat, 10.0)
    q, five = P0 / RIG.H, t <= 5 * 3600
    m = t > 9.5 * 3600
    f = _fit(t[five], T[five])
    k_a = bench.k_slope(t, T[:, 0], q, WINDOW)
    k_c = k_a
    for _ in range(4):
        k_c = k_a / np.interp(k_c, KS, BIAS)                 # same coarse grid as the imagined data
    k_b = bench.k_steady(T[m, 1].mean(), T[m, 3].mean(), R_PROBE[0], R_PROBE[2], q)
    # run 2 on the same rig, predicted from the fit
    drift = g.normal(0, sd["room_drift_K"])
    t2, T2 = measure(profile, 5.0)
    p = bench.simulate(replace(RIG, h_side=f["h_side"]), f["k"], f["rho_c"], profile, 5.0, R_PROBE, **MESH)["T"]
    p, T2 = (x.reshape(-1, 5, x.shape[1]).mean(axis=1) for x in (p, T2))     # 10 min means
    worst = max(np.abs(p[:, j] - T2[:, j]).max() / T2[:, j].max() for j in (1, 2, 3))
    return [100 * (x / y - 1) for x, y in ((f["k"], k), (k_c, k), (k_b, k), (f["rho_c"], RHOC))] + [100 * worst]


def _fit(t, T):
    from scipy.optimize import least_squares

    def err(x):
        p = np.exp(x)
        return (bench.simulate(replace(RIG, h_side=p[2]), p[0], p[1], heat, t[-1] / 3600, R_PROBE, **MESH)["T"][:, 1:] - T[:, 1:]).ravel()

    s = least_squares(err, np.log([0.25, 1.35e6, 8.0]), x_scale=0.1, diff_step=1e-3)
    return dict(zip(("k", "rho_c", "h_side"), np.exp(s.x)))


KS = np.array([0.12, 0.15, 0.19, 0.24, 0.30, 0.40, 0.60])
BIAS = np.array([slope_bias(k, mesh=MESH) for k in KS])


def main():
    size = []
    for R in (0.050, 0.0625, 0.080):
        for k in (0.15, 0.28):
            rp = np.array([0.012, 0.025, R - 0.0175])
            r = bench.simulate(bench.Rig(R=R), k, RHOC, heat, 14.0, rp)
            ks = bench.k_steady(r["T"][:, 1], r["T"][:, 3], rp[0], rp[2], P0 / RIG.H)
            size.append(dict(inside_mm=2e3 * R, k=k, rise_rod_K=float(r["T"][-1, 0]), rises_K=r["T"][-1, 1:].tolist(),
                             end_loss_bias_pct=float(100 * (ks[-1] / k - 1)), hours_to_1pct=float(r["t"][np.where(abs(ks / ks[-1] - 1) > 0.01)[0][-1]] / 3600)))
    names = ("fit 5 h", "slope", "steady 10 h", "rho c", "run 2 worst")
    jobs = {(k, "all"): [(i, k, SD) for i in range(100)] for k in (0.15, 0.28)}
    for s in SD:
        jobs[(0.28, s)] = [(i, 0.28, {x: (v if x == s else 0.0) for x, v in SD.items()}) for i in range(24)]
    with ProcessPoolExecutor(4) as ex:
        res = {key: np.array(list(ex.map(draw, j, chunksize=10))) for key, j in jobs.items()}
    mc = {f"k {k}, {s}": {n: dict(mean=float(v[:, i].mean()), sd=float(v[:, i].std()), p95=float(np.percentile(np.abs(v[:, i]), 95)))
                          for i, n in enumerate(names)} for (k, s), v in res.items()}
    both = {k: float(np.percentile(np.abs(res[(k, "all")][:, 0] - res[(k, "all")][:, 1]), 95)) for k in (0.15, 0.28)}
    b = {str(k): slope_bias(k) for k in KS}
    alt = {"step 5 s": slope_bias(0.28, mesh=dict(dt=5.0, Nr=60, Nz=12)), "nominal": slope_bias(0.28), "no contact resistance": slope_bias(0.28, replace(RIG, Rc=0.0)),
           "contact x3": slope_bias(0.28, replace(RIG, Rc=3e-3)), "rod heat capacity x0.7": slope_bias(0.28, replace(RIG, rc_rod=1.54e6)),
           "rod heat capacity x1.3": slope_bias(0.28, replace(RIG, rc_rod=2.86e6)), "sand heat capacity x0.8": slope_bias(0.28, rho_c=0.8 * RHOC),
           "sand heat capacity x1.2": slope_bias(0.28, rho_c=1.2 * RHOC)}
    return dict(size=size, slope_bias=b, slope_bias_changes=alt, error_sd=SD, monte_carlo_pct=mc, fit_minus_slope_p95_pct=both)


if __name__ == "__main__":
    r = main()
    (ROOT / "results" / "bench_design.json").write_text(json.dumps(r, indent=1) + "\n")
    for x in r["size"]:
        print(x)
    print(r["slope_bias"], r["slope_bias_changes"], r["fit_minus_slope_p95_pct"])
    for k, v in r["monte_carlo_pct"].items():
        print(k, {n: (round(x["mean"], 1), round(x["sd"], 1), round(x["p95"], 1)) for n, x in v.items()})
