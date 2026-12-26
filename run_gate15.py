"""Gate 15: can the bench test separate sand conductivity, heat capacity and contact? (gates/GATE15_SPEC.md)  Simulated data only."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from sdscreen import bench  # noqa: E402

RP, P0, RHOC, WINDOW = np.array([0.012, 0.025, 0.045]), 4.0, 1.28e6, (600.0, 2700.0)
TRUTHS = [(k, Rc) for k in (0.15, 0.28) for Rc in (0.001, 0.020)]
MESH, FINE = dict(dt=60.0, Nr=30, Nz=12), dict(dt=30.0, Nr=60, Nz=24)
WIDE = 5.0                                                 # spread of an unknown nothing is assumed about (logarithm)
# name, spread, derivative step.  The first six are logarithms, positions in m, power relative, the rest in K.
PARS = [("k", WIDE, 0.02), ("rho_c", WIDE, 0.02), ("Rc", WIDE, 0.05), ("h_side", WIDE, 0.05), ("rod capacity", 0.05, 0.05), ("U_end", 0.5, 0.1),
        ("r1", 5e-4, 2e-4), ("r2", 5e-4, 2e-4), ("r3", 5e-4, 2e-4), ("power", 0.014, 0.01), ("drift", 0.3, 0.1),
        ("o0", 0.1, 0.1), ("o1", 0.1, 0.1), ("o2", 0.1, 0.1), ("o3", 0.1, 0.1)]
NAMES, SD = [p[0] for p in PARS], np.array([p[1] for p in PARS])
NOISE, MAIN = 0.1, 4


def on(t):
    return P0


def on_off(t):
    return P0 if t < 3 * 3600 else 0.0


def readings(x, truth, hours=5.0, power=on, mesh=MESH):
    """Rod and three sand sensors at 24 log-spaced times; x: departures from the truth in the order of PARS."""
    k, Rc = truth
    e = np.exp(x[:6])
    rig = bench.Rig(Rc=Rc * e[2], h_side=8.0 * e[3], rc_rod=2.2e6 * e[4], U_end=e[5])
    r = bench.simulate(rig, k * e[0], RHOC * e[1], power, hours, RP + x[6:9], **mesh)
    t = np.geomspace(120.0, hours * 3600.0, 24)
    T = np.column_stack([np.interp(t, np.r_[0.0, r["t"]], np.r_[0.0, r["T"][:, j]]) for j in range(4)])
    return ((1 + x[9]) * T + x[10] * (t / t[-1])[:, None] + x[11:15]).T.ravel()        # sensor by sensor


def jacobian(truth, steps=1.0, x0=None, **kw):
    x0 = np.zeros(len(PARS)) if x0 is None else x0
    J = np.empty((96, len(PARS)))
    for i, (_, _, d) in enumerate(PARS):
        e = np.zeros(len(PARS)); e[i] = d * steps
        J[:, i] = (readings(x0 + e, truth, **kw) - readings(x0 - e, truth, **kw)) / (2 * d * steps)
    return J


def spread(J, sensors=(0, 1, 2, 3), sd=SD):
    """1.96 standard deviations in % for the four main unknowns, and their correlations."""
    rows = np.concatenate([np.arange(24) + 24 * s for s in sensors])
    A = np.vstack([J[rows] / NOISE, np.diag(1.0 / sd)])
    cov = np.linalg.inv(A.T @ A)
    s = np.sqrt(np.diag(cov))
    return dict(zip(NAMES[:MAIN], 196 * s[:MAIN])), cov[:MAIN, :MAIN] / np.outer(s[:MAIN], s[:MAIN])


def designs(truth):
    """Uncertainty of every design for one assumed truth."""
    J, free = jacobian(truth), SD.copy()
    free[NAMES.index("power")] = WIDE
    out = {"base": spread(J), "sand sensors only": spread(J, (1, 2, 3)), "rod only": spread(J, (0,)), "power unknown": spread(J, sd=free)}
    for s in (1, 2, 3):
        out[f"without sensor at {1e3 * RP[s - 1]:.0f} mm"] = spread(J, [i for i in range(4) if i != s])
    out["3 W"] = spread(J * np.where(np.arange(len(PARS)) < 10, 0.75, 1.0))          # signals scale with power, offsets and drift do not
    for h in (1.0, 2.0, 10.0):
        out[f"{h:.0f} h"] = spread(jacobian(truth, hours=h))
    out["3 h on, 2 h off"] = spread(jacobian(truth, power=on_off))
    # scaled so that each column is the change in K for the unknown's size: main unknowns only
    sv = np.linalg.svd(J[:, :MAIN] / NOISE, compute_uv=False)
    half, fine = spread(jacobian(truth, 0.5))[0], spread(jacobian(truth, mesh=FINE))[0]
    b = out["base"][0]
    return dict(truth=dict(k=truth[0], Rc=truth[1]), designs={n: v[0] for n, v in out.items()}, correlation_base=out["base"][1].tolist(),
                correlation_power_unknown=out["power unknown"][1].tolist(), singular_values=sv.tolist(),
                V2=max(abs(100 * (half[n] / b[n] - 1)) for n in b), V3=max(abs(100 * (fine[n] / b[n] - 1)) for n in b))


def full_fit(seed, truth=(0.28, 0.020)):
    """One made-up run with every error drawn, fitted from a wrong start; returns log errors of the main unknowns."""
    g = np.random.default_rng(seed)
    x = np.r_[np.zeros(MAIN), g.normal(0, SD[MAIN:])]
    y = readings(x, truth) + g.normal(0, NOISE, 96)
    err = lambda u: np.r_[(readings(u, truth) - y) / NOISE, u / SD]
    jac = lambda u: np.vstack([jacobian(truth, x0=u) / NOISE, np.diag(1 / SD)])
    s = least_squares(err, np.r_[0.3, -0.2, -1.0, 0.3, np.zeros(len(PARS) - MAIN)], jac=jac, x_scale=np.minimum(SD, 0.3), xtol=1e-6, ftol=1e-6)
    return s.x[:MAIN].tolist()


def slope_error(k, Rc=0.020, assumed=0.001, window=WINDOW):
    """Error in % of the plan's slope result when the contact is Rc but the correction assumes another value."""
    mesh = dict(dt=10.0, Nr=60, Nz=12)
    sl = lambda kk, c: (lambda r: bench.k_slope(r["t"], r["T"][:, 0], P0 / 0.3, window))(bench.simulate(bench.Rig(Rc=c), kk, RHOC, on, window[1] / 3600 + 0.05, RP, **mesh))
    raw = sl(k, Rc)
    est = raw
    for _ in range(8):
        est = raw * est / sl(est, assumed)
    return 100 * (est / k - 1)


def hottest_rod(k, Rc, P=P0, hours=5.0):
    return 22.0 + P / P0 * float(bench.simulate(bench.Rig(Rc=Rc), k, RHOC, on, hours, RP)["T"][:, 0].max())


def main():
    with ProcessPoolExecutor(4) as ex:
        fits = ex.map(full_fit, range(40), chunksize=2)
        slopes = {f"k {k}, Rc {c}": ex.submit(slope_error, k, c) for k in (0.15, 0.28) for c in (0.0, 0.003, 0.010, 0.020, 0.030)}
        res = list(ex.map(designs, TRUTHS))
        fits, slopes = np.array(list(fits)), {n: f.result() for n, f in slopes.items()}
    base = [r["designs"]["base"] for r in res]
    lin = base[TRUTHS.index((0.28, 0.020))]
    mc = dict(zip(NAMES[:MAIN], 196 * fits.std(axis=0, ddof=1)))
    rod = {f"k {k}, Rc {c}, {P:.0f} W": hottest_rod(k, c, P) for k, c in TRUTHS for P in (3.0, 4.0)}
    ok = lambda v, l: dict(value=float(v), limit=l, passed=bool(v <= l))
    big = max(b["Rc"] for b, t in zip(base, TRUTHS) if t[1] == 0.020)
    small = max(0.001 * (1 + b["Rc"] / 100) for b, t in zip(base, TRUTHS) if t[1] == 0.001)
    crit = {"V1 against full fits": ok(max(abs(100 * (lin[n] / mc[n] - 1)) for n in ("k", "Rc")), 30.0),
            "V2 derivative steps": ok(max(r["V2"] for r in res), 5.0), "V3 mesh and time step": ok(max(r["V3"] for r in res), 5.0),
            "D1 conductivity": ok(max(b["k"] for b in base), 10.0), "D2 heat capacity": ok(max(b["rho_c"] for b in base), 10.0),
            "D3 contact": dict(value=[big, small], limit=[25.0, 0.005], passed=bool(big <= 25 and small < 0.005)),
            "D4 planned slope method": ok(max(abs(slopes[f"k {k}, Rc 0.02"]) for k in (0.15, 0.28)), 5.0),
            "D5 hottest rod": ok(rod["k 0.15, Rc 0.02, 4 W"], 75.0)}
    return dict(criteria=crit, truths=res, full_fits=dict(spread_pct=mc, linear_pct=lin, mean_error_pct=(100 * fits.mean(axis=0)).tolist()),
                slope_error_pct=slopes, hottest_rod_C=rod)


if __name__ == "__main__":
    r = main()
    (ROOT / "results" / "gate15.json").write_text(json.dumps(r, indent=1) + "\n")
    for n, v in r["criteria"].items():
        print(n, v)
    print(r["full_fits"]), print(r["slope_error_pct"]), print(r["hottest_rod_C"])
    for x in r["truths"]:
        print(x["truth"], "V2", x["V2"], "V3", x["V3"], "sv", np.round(x["singular_values"], 1), "corr k-Rc, k-rho_c", round(x["correlation_base"][0][2], 2), round(x["correlation_base"][0][1], 2))
        for n, d in x["designs"].items():
            print("   ", n, {a: round(b, 1) for a, b in d.items()})
