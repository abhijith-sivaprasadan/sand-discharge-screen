"""Gate 12: holding steam pressure under load changes, simulation only (gates/GATE12_SPEC.md)."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import partial
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import run_gate10 as g10  # noqa: E402
import run_gate11 as g11  # noqa: E402
from sdscreen import circuit as cc, control as ct  # noqa: E402
from sdscreen.fins import Cell  # noqa: E402

M, L = g11.M_STEAM, 98.742
PATTERN = (1.0, 0.6, 1.3, 0.8, 1.2, 0.7, 1.3, 1.1) * 2
KEYS = ("h", "steam_kg_h", "P_bar", "air_kg_s", "bypass", "T_store_out", "T_hot", "T_return", "fan_W", "level")


def steady(t):
    return M


def batch(t):
    """A new demand every 30 min, reached in 10 s."""
    i = min(int(t // 1800), 15)
    a, b = PATTERN[max(i - 1, 0)], PATTERN[i]
    return M * (a + (b - a) * min((t - 1800 * i) / 10.0, 1.0))


def stop(t):
    return M * min(max(3601.0 - t, 0.0), 1.0)


def run(demand, hours, k=0.30, length=L, dt=2.0, **setup):
    cell = Cell(0.010, 0.075, k, g10.RHOC, g10.FINS["8 radial"], **g11.MESH)
    sg = cc.SteamGenerator.size(M, 5e5)
    return ct.simulate(cell, sg, g11.CP, demand, hours, L=length, dt=dt, setup=replace(ct.Setup(), **setup))


CHANGES = {"drum steel x0.5": dict(steel_kg=75.0), "drum steel x2": dict(steel_kg=300.0), "exchanger UA x0.8": dict(ua=0.8),
           "ducts x2": dict(ducts=2.0), "sensor lags x2": dict(lags=2.0), "sand 0.19 W/mK": dict(k=0.19), "sand 0.50 W/mK": dict(k=0.50)}
JOBS = {"A": (steady, 9.0, {}), "B": (batch, 8.0, {}), "C": (stop, 1.5, {}), "B no feedforward": (batch, 8.0, dict(feedforward=False)),
        "B sand 0.19 W/mK, 8 h": (batch, 8.0, dict(k=0.19)), "A without pipe steel": (steady, 9.0, dict(pipe_steel=1e-6)), "B 4 h": (batch, 4.0, {}), "B 4 h half step": (batch, 4.0, dict(dt=1.0)), **{n: (batch, 4.0, c) for n, c in CHANGES.items()}}


def job(name):
    d, h, kw = JOBS[name]
    return run(d, h, **kw)


def longer(f):
    r = run(batch, 8.0, length=f * L)
    return f, r["lost_h"], r["P_min"]


def drum_check():
    """Heat, feed and draw the drum, then ask CoolProp for the pressure at the same mass and energy."""
    import CoolProp.CoolProp as CP

    worst = 0.0
    for Q, mf, ms in ((3e4, 0.0, 0.0), (-2e4, 0.0, 0.0), (3e4, 0.02, 0.012), (0.0, 0.0, 0.01)):
        d = ct.Drum(C_steel=0.0)
        for _ in range(60):
            d.step(Q, mf, 377e3, ms, 1.0)
        P = CP.PropsSI("P", "D", d.M / d.V, "U", d.U / d.M, "Water") / 1e5
        worst = max(worst, abs(d.P / P - 1) * 100)
    return worst


def upto(r, h):
    P = r["rows"][:, 2][r["rows"][:, 0] <= h + 1e-9]
    return float(P.min()), float(P.max())


def main():
    cc.air(500.0), ct.sat(5.0)
    with ProcessPoolExecutor(4) as ex:
        extra = ex.map(longer, (1.01, 1.02, 1.03, 1.05, 1.10))
        res = dict(zip(JOBS, ex.map(job, JOBS)))
        extra = list(extra)
    A, B, C = res["A"], res["B"], res["C"]
    ok = lambda v, l, p: dict(value=v, limit=l, passed=bool(p))
    held = lambda r, h: r["lost_h"] is None or r["lost_h"] > h
    half = max(abs(res["B 4 h half step"][k] - res["B 4 h"][k]) for k in ("P_min", "P_max"))
    v2 = drum_check()
    crit = {
        "V1 energy balance": ok(abs(B["closure"]), 1e-6, abs(B["closure"]) <= 1e-6),
        "V2 drum against CoolProp": ok(v2, 0.5, v2 <= 0.5),
        "V3 half time step": ok(half, 0.02, half <= 0.02),
        "D1 pressure 0-6 h": ok(upto(B, 6.0), [4.5, 5.4], held(B, 6.0)),
        "D2 air to steam generator": ok(B["T_hot_max"], 360.0, B["T_hot_max"] <= 360.0),
        "D3 drum level": ok([B["L_min"], B["L_max"]], [0.3, 0.7], B["L_min"] >= 0.3 and B["L_max"] <= 0.7),
        "D4 customer stops": ok(C["P_max"], 5.4, C["P_max"] < 5.4),
        "D5 constant demand": ok(A["lost_h"], [7.6, 8.4], A["lost_h"] is not None and abs(A["lost_h"] / 8 - 1) <= 0.05),
        "D6 changed plant": ok({n: [res[n]["P_min"], res[n]["P_max"], res[n]["lost_h"], res[n]["why"]] for n in CHANGES}, [4.5, 5.4],
                               all(res[n]["lost_h"] is None for n in CHANGES)),
    }
    summary = {n: {k: r[k] for k in ("P_min", "P_max", "T_hot_max", "L_min", "L_max", "lost_h", "why", "closure", "t_end")} for n, r in res.items()}
    for n, r in res.items():                                 # first time the fan runs at its power limit
        at = r["rows"][r["rows"][:, 8] > 2990.0]
        summary[n]["fan_limit_h"] = float(at[0, 0]) if len(at) else None
    traces = {n: dict(columns=KEYS, rows=np.round(res[n]["rows"][1::2], 4).tolist()) for n in ("A", "B", "B no feedforward")}
    traces["C"] = dict(columns=KEYS, rows=np.round(C["rows"][C["rows"][:, 0] > 0.9], 4).tolist())
    return dict(criteria=crit, summary=summary, tuning=B["tuning"], longer_pipe=[dict(factor=f, lost_h=l, P_min=p) for f, l, p in extra], traces=traces)


if __name__ == "__main__":
    r = main()
    (ROOT / "results" / "gate12.json").write_text(json.dumps(r) + "\n")
    for k, v in r["criteria"].items():
        print(k, v)
    print(r["tuning"], r["longer_pipe"])
    for k, v in r["summary"].items():
        print(k, {a: round(b, 4) if isinstance(b, float) else b for a, b in v.items()})
