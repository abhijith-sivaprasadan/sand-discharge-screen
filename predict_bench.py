"""Bench run 5: predict first, measure second, never refit.  (docs/BENCH_TEST_PLAN.md, gates/GATE18_SPEC.md)

  python predict_bench.py freeze frozen.json --runs run2.csv run3.csv run4.csv --rigs rig2.json rig3.json rig4.json [--plan bench/run5_plan.json]
  git add frozen.json; git commit                      before the heater is switched on
  python predict_bench.py score frozen.json run5.csv [--figure run5.png] [--rehearsal]

--rehearsal skips the check that the frozen file is committed, and marks the result and the figure as a rehearsal.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

import analyse_bench as ab
from sdscreen import bench

ROOT = Path(__file__).resolve().parent
SENSORS = ("T_rod", "T_1", "T_2", "T_3")
BIN, MESH = 600.0, dict(dt=60.0, Nr=30, Nz=12)
LIMITS = {"sand_sensors_pct_of_peak": 20.0, "points_inside_band_pct": 90.0}          # B4 and B5 of the bench plan
VALID = {"power_pct_of_full": 5.0, "start_K": 0.5}
DRIFT = 0.3                                                # room drift over a run, one standard deviation [K]


def digest(data):
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()      # git may change line endings


def seal(frozen):
    return digest(json.dumps({k: v for k, v in frozen.items() if k != "seal"}, sort_keys=True).encode())


def profile(steps):
    ends = np.cumsum([3600.0 * s["hours"] for s in steps])
    return lambda t: steps[min(int(np.searchsorted(ends, t, side="right")), len(steps) - 1)]["watts"]


def curve(rig, x, r_probe, power, hours):
    """10 min means of what the sensors would read."""
    _, T, off = bench.readings(rig, x, power, hours, r_probe, **MESH)
    return T.reshape(-1, int(BIN / MESH["dt"]), T.shape[1]).mean(axis=1) + off


def freeze(runs, rigs, steps):
    """Parameters from the fillings, then the prediction.  runs: log columns; rigs: rig.json contents, one per run."""
    hours, power = sum(s["hours"] for s in steps), profile(steps)
    fits, curves, var = [], [], []
    for d, m in zip(runs, rigs, strict=True):
        f, rig, _, _, _, _, rp = ab.joint(d, m)
        x, J = f["x"], []
        for i, sd in enumerate(np.sqrt(np.diag(f["cov"]))):
            e = np.zeros(len(x)); e[i] = 0.5 * sd
            J.append((curve(rig, x + e, rp, power, hours) - curve(rig, x - e, rp, power, hours)) / sd)
        curves.append(curve(rig, x, rp, power, hours))
        var.append(np.einsum("iab,ij,jab->ab", np.array(J), f["cov"], np.array(J)))
        fits.append({n: f[n] for n in ("k", "rho_c", "Rc", "h_side", "rms_K")} | dict(x=x.tolist()))
    curves = np.array(curves)
    between = curves.var(axis=0, ddof=1) if len(curves) > 1 else 0.0
    band = 1.96 * np.sqrt(np.mean(var, axis=0) + between + DRIFT ** 2)
    k = [f["k"] for f in fits]
    out = dict(sensors=SENSORS, steps=steps, time_s=(BIN * np.arange(1, len(band) + 1)).tolist(), rise_K=curves.mean(axis=0).tolist(), band95_K=band.tolist(),
               fillings=fits, k_spread_pct=100 * (max(k) / min(k) - 1), rigs=rigs, limits=LIMITS, valid=VALID)
    out = json.loads(json.dumps(out))
    return out | dict(seal=seal(out))


def ten_minutes(t, y, n):
    """Means of n bins; a bin with too few or missing readings makes the log incomplete."""
    b = np.ceil(t / BIN - 1e-9).astype(int) - 1
    want = 0.9 * BIN / np.median(np.diff(t))
    if any((b == i).sum() < want for i in range(n)) or not np.isfinite(y[(b >= 0) & (b < n)]).all():
        return None
    return np.array([y[b == i].mean(axis=0) for i in range(n)])


def score(frozen, d, m=None):
    """Compare run 5 with the frozen prediction.  m: rig.json of run 5; the last filling's by default."""
    if frozen.get("seal") != seal(frozen):
        raise ValueError("the frozen file was changed after it was written")
    m, n = m or frozen["rigs"][-1], len(frozen["time_s"])
    t, off = np.asarray(d["time_s"], float), m["zero_offset_K"]
    T = np.column_stack([np.asarray(d[c], float) - off[c] for c in SENSORS])
    room, watts = np.asarray(d["T_room"], float) - off["T_room"], np.asarray(d["volts"], float) * np.asarray(d["amps"], float)
    first = t <= max(60.0, t[0])
    start = float(np.mean(room[first]))
    rise, P = ten_minutes(t, T - start, n), ten_minutes(t, watts, n)
    if rise is None or P is None:
        return dict(valid=False, reasons=["log is incomplete"], passed=None)
    steps, pred, band = frozen["steps"], np.array(frozen["rise_K"]), np.array(frozen["band95_K"])
    plan, full = profile(steps), max(s["watts"] for s in steps)
    want = np.array([np.mean([plan(BIN * i + s) for s in np.arange(5.0, BIN, 10.0)]) for i in range(n)])
    checks = {"power differs from the plan [% of full power]": (100 * np.abs(P - want).max() / full, frozen["valid"]["power_pct_of_full"]),
              "sand not at room temperature at the start [K]": (np.abs(T[first, 1:].mean(axis=0) - start).max(), frozen["valid"]["start_K"])}
    reasons = [f"{name}: {v:.2f}, limit {lim}" for name, (v, lim) in checks.items() if not v <= lim]
    miss = lambda p: dict(zip(SENSORS, (100 * np.abs(p - rise).max(axis=0) / rise.max(axis=0)).tolist()))
    worst, limits, inside = miss(pred), frozen["limits"], float(100 * np.mean(np.abs(pred - rise) <= band))
    ok = {"B4 sand sensors": max(worst[s] for s in SENSORS[1:]) <= limits["sand_sensors_pct_of_peak"], "B5 points inside the band": inside >= limits["points_inside_band_pct"]}
    real = lambda s: float(np.interp(s, t, watts))
    same = np.mean([curve(ab.rig_from(g), np.array(f["x"]), np.array(g["thermocouple_radius_m"]), real, n * BIN / 3600) for f, g in zip(frozen["fillings"], frozen["rigs"])], axis=0)
    return dict(valid=not reasons, reasons=reasons, criteria=ok, passed=all(ok.values()) if not reasons else None, worst_pct_of_peak=worst,
                inside_band_pct=inside, diagnosis_with_measured_power_pct=miss(same), measured_rise_K=rise.tolist())


def figure(frozen, s, path, note=""):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    INK, MUTED, GRID, BLUE, ORANGE = "#191919", "#666666", "#e7e7e7", "#257de0", "#f47230"
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "text.color": INK,
                         "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})
    t = (np.array(frozen["time_s"]) - BIN / 2) / 3600
    p, w, y = np.array(frozen["rise_K"]), np.array(frozen["band95_K"]), np.array(s["measured_rise_K"])
    radii = frozen["rigs"][-1]["thermocouple_radius_m"]
    names = ["Rod"] + [f"Sand, {1e3 * r:.0f} mm from the axis" for r in radii]
    fig, ax = plt.subplots(2, 4, figsize=(13, 5.6), sharex=True, sharey="row", height_ratios=(2, 1))
    for j in range(4):
        a, b = ax[:, j]
        a.fill_between(t, p[:, j] - w[:, j], p[:, j] + w[:, j], color=BLUE, alpha=0.2, lw=0, label="95 % band")
        a.plot(t, p[:, j], color=BLUE, lw=2, label="Predicted, fixed before the run")
        a.plot(t, y[:, j], "o", ms=4.5, color=ORANGE, label="Run 5")
        b.fill_between(t, -w[:, j], w[:, j], color=BLUE, alpha=0.2, lw=0)
        b.axhline(0, color=BLUE, lw=1.5)
        b.plot(t, y[:, j] - p[:, j], "o", ms=4.5, color=ORANGE)
        a.set_title(f"{names[j]}\nworst miss {s['worst_pct_of_peak'][SENSORS[j]]:.0f} % of peak", loc="left", fontsize=10.5)
        b.set_xlabel("Time [h]")
        for c in (a, b):
            c.grid(axis="y", color=GRID, lw=0.8); c.set_axisbelow(True); c.tick_params(length=0)
            for side in ("top", "right", "left"):
                c.spines[side].set_visible(False)
            c.spines["bottom"].set_color(GRID)
    ax[0, 0].set_ylabel("Rise above the room [K]"); ax[1, 0].set_ylabel("Run 5 minus\nprediction [K]")
    fig.legend(*ax[0, 0].get_legend_handles_labels(), loc="upper right", ncol=3, frameon=False)
    verdict = "not a valid test" if not s["valid"] else "passed" if s["passed"] else "failed"
    fig.text(0.008, 0.955, f"Run 5 against its prediction: {verdict}", fontsize=12, fontweight="bold")
    fig.text(0.008, 0.012, note, color=MUTED, fontsize=9)
    fig.tight_layout(rect=(0, 0.035, 1, 0.94))
    fig.savefig(path, dpi=150, facecolor="#ffffff")
    plt.close(fig)


def commit_of(path):
    """Commit that holds exactly this file, or None."""
    git = lambda *a: subprocess.run(["git", *a, "--", path.name], cwd=path.parent, capture_output=True, text=True)
    try:
        log, clean = git("log", "-1", "--format=%H %cI"), git("status", "--porcelain")
    except FileNotFoundError:
        return None
    return log.stdout.strip() if log.returncode == 0 and log.stdout.strip() and not clean.stdout.strip() else None


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="do", required=True)
    f = sub.add_parser("freeze"); f.add_argument("out", type=Path)
    f.add_argument("--runs", nargs="+", type=Path, required=True); f.add_argument("--rigs", nargs="+", type=Path, required=True)
    f.add_argument("--plan", type=Path, default=ROOT / "bench" / "run5_plan.json")
    s = sub.add_parser("score"); s.add_argument("frozen", type=Path); s.add_argument("run", type=Path)
    s.add_argument("--figure", type=Path); s.add_argument("--rehearsal", action="store_true")
    a = p.parse_args(argv)
    if a.do == "freeze":
        if a.out.exists():
            sys.exit(f"{a.out} exists. A frozen prediction is never overwritten; use a new name and keep the old one.")
        if len(a.runs) != len(a.rigs):
            sys.exit("Give one rig file per run, in the same order.")
        out = freeze([ab.read_log(r) for r in a.runs], [json.loads(r.read_text()) for r in a.rigs], json.loads(a.plan.read_text())["steps"])
        code = [ROOT / "analyse_bench.py", ROOT / "predict_bench.py", ROOT / "src" / "sdscreen" / "bench.py"]
        out["inputs_sha256"] = {x.name: digest(x.read_bytes()) for x in [*a.runs, *a.rigs, a.plan, *code]}
        out["seal"] = seal(out)
        a.out.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
        print(f"k of each filling: {[round(x['k'], 3) for x in out['fillings']]}, spread {out['k_spread_pct']:.1f} %\nNow commit {a.out} before switching the heater on.")
        return
    commit = None if a.rehearsal else commit_of(a.frozen.resolve())
    if not a.rehearsal and not commit:
        sys.exit("The frozen file is not committed to git exactly as it is, so this would not be a prediction. (--rehearsal skips this check.)")
    frozen = json.loads(a.frozen.read_text(encoding="utf-8"))
    out = score(frozen, ab.read_log(a.run))
    if a.figure and "measured_rise_K" in out:
        figure(frozen, out, a.figure, "REHEARSAL, not a prediction test." if a.rehearsal else f"Prediction committed as {commit[:7]} on {commit.split()[1][:10]}.")
    print(json.dumps({"rehearsal": a.rehearsal, "frozen_commit": commit} | {k: v for k, v in out.items() if k != "measured_rise_K"}, indent=1))


if __name__ == "__main__":
    main()
