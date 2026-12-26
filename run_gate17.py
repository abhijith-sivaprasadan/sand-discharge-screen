"""Gate 17: can the store repeat its discharge every day? (gates/GATE17_SPEC.md)"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import run_gate11 as g11  # noqa: E402
import run_gate16 as g16  # noqa: E402
from sdscreen import circuit as cc, cycle  # noqa: E402

FIN, L0, LENGTHS = "8 radial", 98.742, (1.0, 1.25, 1.5, 2.0)
BASE = dict(way="air", limit=650.0, window=8.0)
CASES = {"base": BASE}
for w in ("air", "pipe", "sand"):
    for t in (650.0, 700.0):
        for h in (8.0, 16.0):
            if dict(way=w, limit=t, window=h) != BASE:
                CASES[f"{w}, {t:.0f} C, {h:.0f} h"] = dict(way=w, limit=t, window=h)
CASES |= {"air, 600 C, 8 h": BASE | dict(limit=600.0), "base, no heat loss": BASE | dict(loss=False)}

# Added after a first look at three runs; not in the spec, not pass/fail
ADDED = {"air, charged just before the steam": BASE | dict(rest_first=True),
         "air at design flow, 16 h": BASE | dict(window=16.0, air_flow=1.0),
         "air at half design flow, 700 C, 16 h": BASE | dict(limit=700.0, window=16.0, air_flow=0.5),
         "heated pipe, charged just before the steam": dict(way="pipe", limit=650.0, window=8.0, rest_first=True)}

FINER = (1.05, 1.10, 1.15, 1.20)                            # also added: base and heated pipe between 1 and 1.25
POOR = (1.0, 1.25, 1.35, 1.5, 1.75)                         # also added: the longest-pipe sand of Gate 16, sample 5, levels A and C


def store(L, T0=600.0, dt=300.0, nz=20, loss=True, sand=None, **mesh):
    """sand: index of a Gate 16 sample, or None for the worked case."""
    c = g11.cell(FIN, **mesh) if sand is None else g16.cell(g16.samples()[sand], FIN, g11.MESH)
    return cycle.DayStore(c, T0, dt, L, 3.0, nz, loss)


def run(way, limit, window, factor=1.0, dt=300.0, nz=20, loss=True, rest_first=False, air_flow=2.0, **mesh):
    sg = cc.SteamGenerator.size(g11.M_STEAM, 5e5)
    return dict(factor=factor) | cycle.days(store(factor * L0, dt=dt, nz=nz, loss=loss, **mesh), sg, g11.CP, way, limit, window, rest_first=rest_first, air_flow=air_flow)


def job(a):
    return run(**a)


def first_day():
    sg = cc.SteamGenerator.size(g11.M_STEAM, 5e5)
    return cc.discharge(store(L0, loss=False), sg, g11.CP, 1e5, 16 * 3600.0, flow_cap=2.0)["t_end"] / 3600


def mirror():
    """Same film and flow: heat taken from hot sand by cold air against heat given to cold sand by hot air."""
    heat = []
    for sand, air in ((600.0, 20.0), (20.0, 600.0)):
        st, E = store(60.0, T0=sand, loss=False), 0.0
        for _ in range(48):
            q = st.march(0.2, g11.CP, air, 1e6, h=60.0)[1]
            st.commit(q)
            E += q.sum()
        heat.append(E)
    return abs(heat[0] / heat[1] + 1.0)


def length_for_8h(rows):
    h = [r["last"]["hours"] for r in rows]
    for i, x in enumerate(h):
        if x >= 8.0 - 1e-6:
            return LENGTHS[0] if i == 0 else float(np.interp(8.0, h[i - 1:i + 1], LENGTHS[i - 1:i + 1]))
    return None


def main():
    cc.air(500.0)
    fine = [dict(Nr=80, Nt=16, grade_r=1.03, grade_t=1.12), dict(nz=40), dict(dt=150.0)]
    with ProcessPoolExecutor(4) as ex:
        checks = [ex.submit(run, **BASE, **f) for f in fine]
        flat = list(ex.map(job, [c | dict(factor=f) for c in (CASES | ADDED).values() for f in LENGTHS]))
        checks = [c.result() for c in checks]
        extra = {f"{n}, {s}": list(ex.map(job, [w | dict(factor=f) | k for f in fs])) for n, w in (("hot air", BASE), ("heated pipe", CASES["pipe, 650 C, 8 h"]))
                 for s, fs, k in (("worked sand", FINER, {}), ("poor sand", POOR, dict(sand=5)), ("poor sand and contact", POOR, dict(sand=69)))}
    rows = {n: flat[4 * i:4 * i + 4] for i, n in enumerate(CASES | ADDED)}
    base = rows["base"]
    need = {n: length_for_8h(r) for n, r in rows.items()}
    ratio = lambda r: r["last"]["steam_kWh"] / (r["last"]["charge_kWh"] + r["last"]["fan_kWh"] + r["last"]["charge_fan_kWh"])
    eff = [ratio(r) for r in base]
    at = float(np.interp(need["base"] or 2.0, LENGTHS, eff))
    le = lambda v, l: dict(value=float(v), limit=l, passed=bool(v <= l))
    ge = lambda v, l: dict(value=float(v), limit=l, passed=bool(v >= l))
    crit = {"V1 energy balance": le(max(abs(r["closure"]) for r in flat), 1e-6), "V2 first day as Gate 11": le(abs(first_day() - 8.0), 0.05),
            "V3 charging mirrors discharging": le(mirror(), 1e-9),
            "V4 grid, segments, step": le(max(abs(c["last"]["hours"] - base[0]["last"]["hours"]) for c in checks), 0.1),
            "D1 steam hours every day": ge(base[0]["last"]["hours"], 7.6), "D2 air at the charging fan": le(base[0]["last"]["hottest_return"], 350.0),
            "D3 pipe for 8 h every day": le(need["base"] or 99.0, 1.25), "D4 steam per electricity": ge(at, 0.80)}
    return dict(criteria=crit, pipe_factor_for_8h=need, steam_per_electricity={n: [ratio(r) for r in v] for n, v in rows.items()}, added_after_first_look=list(ADDED), cases=rows, added_lengths=extra, checks=[c["last"] for c in checks])


def show(r):
    x = r["last"]
    return "x%.2f days %d h %.2f %s | cold %.0f hot %.0f | charge %.0f kWh in %.1f h, fan %.1f + %.1f, return %.0f | UA %.1f" % (
        r["factor"], r["days"], x["hours"], x["reason"], x["mean_cold"], x["mean_hot"], x["charge_kWh"], x["charge_h"], x["fan_kWh"], x["charge_fan_kWh"], x["hottest_return"], r["UA"])


if __name__ == "__main__":
    r = main()
    (ROOT / "results" / "gate17.json").write_text(json.dumps(r, indent=1) + "\n")
    for n, v in r["criteria"].items():
        print(n, v)
    print(r["pipe_factor_for_8h"])
    for n, v in r["added_lengths"].items():
        print(n, [(x["factor"], round(x["last"]["hours"], 2), x["days"]) for x in v])
    for n, v in r["cases"].items():
        print(n, np.round(r["steam_per_electricity"][n], 2))
        for x in v:
            print("   ", show(x))
