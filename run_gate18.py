"""Gate 18: rehearsal of the bench prediction test on made-up data (gates/GATE18_SPEC.md).  Nothing here is measured.

python run_gate18.py             everything, about 25 min on 4 cores
python run_gate18.py --confirm   only the confirming campaigns; the recorded first run is kept
"""
import copy
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

import predict_bench as pb
from sdscreen import bench

ROOT = Path(__file__).resolve().parent
TRUTHS = [(k, Rc) for k in (0.15, 0.28) for Rc in (0.001, 0.020)]
RHOC, N, NEW = 1.28e6, 15, 100          # campaigns per truth; first seed of the confirming campaigns
FIRST_B4 = 15.0                         # the plan's limit when the gate was written
META = json.loads((ROOT / "bench" / "rig.json").read_text())
STEPS = json.loads((ROOT / "bench" / "run5_plan.json").read_text())["steps"]
RP = np.array(META["thermocouple_radius_m"])
FINE = dict(dt=30.0, Nr=60, Nz=24)
CHANGES = {"none": (1, 1, 1), "k +30 %": (1.3, 1, 1), "k +15 %": (1.15, 1, 1), "heat capacity +30 %": (1, 1.3, 1), "contact doubled": (1, 1, 2)}


def log(rig, k, c, rp, steps, g=None, scale=1.0, off=np.zeros(4), mesh=pb.MESH):
    """One made-up run as the logger would write it, one line a minute.  g: random numbers, or None for no errors."""
    hours, plan = sum(s["hours"] for s in steps), pb.profile(steps)
    setting = 1 + (g.normal(0, 0.01) if g else 0.0)
    r = bench.simulate(rig, k, c, lambda t: scale * setting * plan(t), hours, rp, **mesh)
    j = int(round(60.0 / mesh["dt"]))
    t, T = r["t"][j - 1::j], r["T"].reshape(-1, j, 4).mean(axis=1)
    watts = np.array([setting * plan(s - 30.0) for s in t])
    T = 22.0 + T + off
    if g:
        T = T + g.normal(0, 0.1, T.shape) + g.normal(0, 0.3) * (t / t[-1])[:, None]
    return dict(time_s=t, T_rod=T[:, 0], T_1=T[:, 1], T_2=T[:, 2], T_3=T[:, 3], T_room=np.full(len(t), 22.0), volts=np.full(len(t), 10.0), amps=watts / 10.0)


def campaign(job):
    """Three fillings, a frozen prediction, then run 5 on filling 3 as it was and as changed."""
    i, seed = job
    k, Rc = TRUTHS[i]
    g = np.random.default_rng([i, seed])
    base = pb.ab.rig_from(META)
    base = replace(base, rc_rod=base.rc_rod * (1 + g.normal(0, 0.05)), U_end=float(np.exp(g.normal(0, 0.5))))
    rp, off, scale = RP + g.normal(0, 5e-4, 3), g.normal(0, 0.1, 4), 1 + g.normal(0, 0.014)
    fill = [(replace(base, Rc=Rc * np.exp(g.normal(0, 0.2))), k * np.exp(g.normal(0, 0.03)), RHOC * np.exp(g.normal(0, 0.03))) for _ in range(3)]
    five = [{"hours": 5, "watts": 3.0}]
    runs = [log(r, kk, c, rp, five, g, scale, off) for r, kk, c in fill]
    frozen = pb.freeze(runs, [META] * 3, STEPS)
    r, kk, c = fill[-1]
    out = {}
    for name, (a, b, d) in CHANGES.items():
        s = pb.score(frozen, log(replace(r, Rc=d * r.Rc), a * kk, b * c, rp, STEPS, np.random.default_rng([i, seed, 5]), scale, off))
        out[name] = dict(valid=s["valid"], sand=max(s["worst_pct_of_peak"][x] for x in pb.SENSORS[1:]), rod=s["worst_pct_of_peak"]["T_rod"], inside=s["inside_band_pct"])
    return dict(truth=i, seed=seed, fitted_k=[f["k"] for f in frozen["fillings"]], scores=out)


def exact(i):
    """V1: worst difference in % of peak rise, prediction with the true unknowns against a finer model."""
    k, Rc = TRUTHS[i]
    rig = replace(pb.ab.rig_from(META), Rc=Rc)
    d = log(rig, k, RHOC, RP, STEPS, mesh=FINE)
    y = pb.ten_minutes(d["time_s"], np.column_stack([d[s] for s in pb.SENSORS]) - 22.0, 30)
    p = pb.curve(rig, np.r_[np.log([k, RHOC, Rc, rig.h_side]), np.zeros(9)], RP, pb.profile(STEPS), 5.0)
    return float((100 * np.abs(p - y).max(axis=0) / y.max(axis=0)).max())


def refusals():
    rig = replace(pb.ab.rig_from(META), Rc=0.02)
    d = log(rig, 0.28, RHOC, RP, STEPS)
    changed = dict(steps=STEPS, limits=copy.deepcopy(pb.LIMITS))
    changed["seal"] = pb.seal(changed)
    changed["limits"]["sand_sensors_pct_of_peak"] = 50.0
    done = []
    for call in (lambda: pb.ab.analyse(d, META), lambda: pb.score(changed, d)):
        try:
            call(); done.append(False)
        except ValueError:
            done.append(True)
    return all(done)


def poor(r):
    return TRUTHS[r["truth"]][1] == 0.020


def low(v, l):
    return dict(value=v, limit=l, passed=bool(v <= l))


def high(v, l):
    return dict(value=v, limit=l, passed=bool(v >= l))


def campaigns(first_seed):
    with ProcessPoolExecutor(4) as ex:
        return list(ex.map(campaign, [(i, s) for s in range(first_seed, first_seed + N) for i in range(len(TRUTHS))]))


def confirm():
    res = campaigns(NEW)
    fails = lambda s: s["sand"] > pb.LIMITS["sand_sensors_pct_of_peak"] or s["inside"] < pb.LIMITS["points_inside_band_pct"]
    found = lambda name, sel=lambda r: True: float(np.mean([100.0 * fails(r["scores"][name]) for r in res if sel(r)]))
    return dict(limits=pb.LIMITS, campaigns=res, found_pct={n: found(n) for n in CHANGES}, criteria={
        "E1 good rig passes B4 and B5": high(100.0 - found("none"), 95.0), "E2 finds conductivity +30 %": high(found("k +30 %"), 80.0),
        "E3 finds a doubled contact": high(found("contact doubled", poor), 80.0), "E4 finds heat capacity +30 %": high(found("heat capacity +30 %"), 80.0)})


def first():
    res = campaigns(0)
    share = lambda name, f, sel=lambda r: True: float(np.mean([100.0 * f(r["scores"][name]) for r in res if sel(r)]))
    limit = FIRST_B4
    v1 = max(map(exact, range(4)))
    missed = lambda s: s["sand"] > limit
    crit = {"V1 prediction without errors": low(v1, 1.0), "V2 refusals": dict(value=refusals(), limit=True, passed=refusals()),
            "D1 good rig passes B4": high(share("none", lambda s: not missed(s)), 95.0), "D2 points inside the band": high(share("none", lambda s: s["inside"] / 100), 90.0),
            "D3 finds conductivity +30 %": high(share("k +30 %", missed), 80.0), "D4 finds a doubled contact": high(share("contact doubled", missed, poor), 80.0)}
    pct = lambda name, key, sel: [float(np.percentile([r["scores"][name][key] for r in res if sel(r)], q)) for q in (5, 50, 95)]
    spread = {name: {g: dict(sand=pct(name, "sand", sel), rod=pct(name, "rod", sel)) for g, sel in (("all", lambda r: True), ("poor contact", poor))} for name in CHANGES}
    return dict(criteria=crit, percentiles_5_50_95=spread, all_valid=all(s["valid"] for r in res for s in r["scores"].values()), campaigns=res)


if __name__ == "__main__":
    r = json.loads((ROOT / "results" / "gate18.json").read_text()) if "--confirm" in sys.argv else first()
    r["confirmation"] = confirm()
    (ROOT / "results" / "gate18.json").write_text(json.dumps(r, indent=1) + "\n")
    for n, v in [*r["criteria"].items(), *r["confirmation"]["criteria"].items()]:
        print(n, v)
    print(r["confirmation"]["found_pct"])
    print("all runs valid:", r["all_valid"])
    for n, v in r["percentiles_5_50_95"].items():
        print(n, {g: {s: np.round(q, 1).tolist() for s, q in w.items()} for g, w in v.items()})
