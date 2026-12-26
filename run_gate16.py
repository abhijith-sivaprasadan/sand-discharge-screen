"""Gate 16: do the conclusions of Gates 10 to 12 survive uncertain sand and contact? (gates/GATE16_SPEC.md)"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from math import pi
from pathlib import Path

import numpy as np
from scipy.stats import qmc

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import run_gate10 as g10  # noqa: E402
import run_gate11 as g11  # noqa: E402
import run_gate12 as g12  # noqa: E402
from sdscreen import circuit as cc, control as ct  # noqa: E402
from sdscreen.fins import surface_drop  # noqa: E402
from sdscreen.identify import ContactCell  # noqa: E402

BASE = dict(k=0.30, cap=1.0, Rj=0.0, Rc=0.0, faces=True)
FIN, L12, DT = "8 radial", g12.L, 5.0
G10_MESH = dict(Nr=80, Nt=16)
LOOPS = {"atmospheric": ((FIN, 5.0, 1.0, 3.0), 2.0), "10 bar": ((FIN, 5.0, 10.0, 6.0), 2.0)}


def hot(Rc):
    """A contact measured near 40 C, read as an air gap, at 400 C (assumed air conductivities and radiation)."""
    gap = Rc * 0.026
    return 1.0 / (0.051 / gap + 4 * 0.5 * 5.67e-8 * 673.0 ** 3)


def samples(n=32):
    u = qmc.Sobol(4, seed=16).random(n)
    out = []
    for level in "ABC":
        for i, (a, b, c, d) in enumerate(u):
            Rc = 0.010 + 0.020 * d
            out.append(dict(level=level, i=i, k=float(0.15 + 0.35 * a), cap=float(0.85 + 0.30 * b), Rj=float(1e-3 * c),
                            Rc=float({"A": 0.0, "B": hot(Rc), "C": Rc}[level]), faces=bool(i % 2)))
    return out


def cell(s, fins, mesh):
    """Gate 10/11 cell with the contact put between sand and pipe, and between sand and fin faces if `faces`."""
    c = ContactCell(g10.R_I, 0.075, s["k"], g10.RHOC * s["cap"], g10.FINS[fins], Rc=s["Rc"], Rj=s["Rj"], Rf=s["Rc"] if s["faces"] else 0.0, **mesh)
    add = np.full(c.shape[1], s["Rc"])
    if fins != "none":
        add[0] = s["Rj"]
    c._wall = (c._wall[0], c._wall[1] + add)               # read by surface_drop and Store
    return c


def ideal(s, fins, dt=120.0, mesh=G10_MESH):
    """Gate 10: metres per kW and share of usable heat, 600 C, 8 h."""
    c = cell(s, fins, mesh)
    r = surface_drop(c, g10.HOURS[-1] * 3600.0, dt)
    r["at"], r["capacity"] = {8: float(np.interp(8 * 3600.0, r["t"], r["theta"]))}, float(c.C.sum())
    return g10.rate(r, 600.0)


def loop(s, name):
    """Gate 11: finned pipe length for 8 h, by the same bisection, and fan power."""
    (fins, steam, p, L_pass), cap = LOOPS[name]
    sg = cc.SteamGenerator.size(g11.M_STEAM, steam * 1e5)
    c = cell(s, fins, g11.MESH)
    go = lambda L: cc.discharge(cc.Store(c, 600.0, 300.0, L, L_pass, 20), sg, g11.CP, p * 1e5, 8 * 3600.0, flow_cap=cap)
    lasts = lambda L: go(L)["t_end"] >= 8 * 3600.0 - 1e-6
    x = ideal(s, fins)["m_per_kW"] * sg.Q / 1e3
    lo, hi = 0.8 * x, 1.1 * x
    while lasts(lo):
        lo, hi = 0.7 * lo, lo
    while not lasts(hi):
        lo, hi = hi, 1.3 * hi
        if hi > 2000:
            return dict(L_m=None)
    while hi / lo > 1.002:
        mid = 0.5 * (lo + hi)
        lo, hi = (lo, mid) if lasts(mid) else (mid, hi)
    st = cc.Store(c, 600.0, 300.0, hi, L_pass, 20)
    rows = cc.discharge(st, sg, g11.CP, p * 1e5, 8 * 3600.0, flow_cap=cap)["rows"]
    fan = np.array([r["fan_W"] for r in rows])
    return dict(L_m=hi, fan_share=float(fan.mean() / sg.Q), fan_end_W=float(fan[-1]), share=st.heat_left(600.0) / (c.C.sum() * hi * 400.0),
                closure=float(st.heat_left(600.0) / (sg.Q * len(rows) * 300.0) - 1.0))


def control(s, L, dt=DT):
    sg = cc.SteamGenerator.size(g11.M_STEAM, 5e5)
    r = ct.simulate(cell(s, FIN, g11.MESH), sg, g11.CP, g12.batch, 8.0, L=L, dt=dt)
    return dict(L_m=L, lost_h=r["lost_h"], why=r["why"], P_min=r["P_min"], P_max=r["P_max"], closure=float(r["closure"]))


def full(s):
    a, b = loop(s, "atmospheric"), loop(s, "10 bar")
    return s | dict(atmospheric=a, bar10=b, fixed=control(s, 1.05 * L12), sized=control(s, 1.05 * a["L_m"]))


def simple(s):
    return s | {f: ideal(s, f) for f in ("none", FIN)}


def checks():
    worst = BASE | dict(Rc=0.030)
    v2 = (ideal(BASE | dict(Rc=0.02), "none")["m_per_kW"] - ideal(BASE, "none")["m_per_kW"]) * 0.4 / (0.02 / (2 * pi * g10.R_I)) - 1
    fine = dict(Nr=160, Nt=32, grade_r=1.015, grade_t=1.06)
    b = ideal(worst, FIN)["m_per_kW"]
    v4 = [100 * (ideal(worst, FIN, mesh=fine)["m_per_kW"] / b - 1), 100 * (ideal(worst, FIN, dt=60.0)["m_per_kW"] / b - 1)]
    v1 = max(abs(ideal(BASE, f)["m_per_kW"] / g10.rate(g10.theta(0.075, 0.30, f), 600.0)["m_per_kW"] - 1) for f in ("none", FIN))
    return dict(V1a=v1, V2=abs(v2), V4=max(map(abs, v4)))


def one_at_a_time():
    mid = BASE | dict(Rc=hot(0.020))
    ends = {"conductivity": (dict(k=0.15), dict(k=0.50)), "heat capacity": (dict(cap=0.85), dict(cap=1.15)), "fin joint": (dict(Rj=0.0), dict(Rj=1e-3)),
            "contact, none to level B": (dict(Rc=0.0), dict(Rc=hot(0.030))), "contact, none to level C": (dict(Rc=0.0), dict(Rc=0.030)),
            "contact on fin faces too": (dict(faces=False), dict(faces=True))}
    return {n: {f: [ideal(mid | e, f)["m_per_kW"] for e in lohi] for f in ("none", FIN)} for n, lohi in ends.items()}


def verdict(flags):
    share = float(np.mean(flags))
    return dict(value=share, limit=1.0, verdict="robust" if share == 1 else "conditional" if share >= 0.5 else "not supported", passed=share == 1)


def main():
    cc.air(500.0), ct.sat(5.0)
    S = samples()
    with ProcessPoolExecutor(4) as ex:
        ref = ex.submit(loop, BASE, "atmospheric"), ex.submit(control, BASE, L12), ex.submit(checks), ex.submit(one_at_a_time)
        deep = ex.map(full, [s for s in S if s["i"] < 8])
        rows, deep = list(ex.map(simple, S, chunksize=8)), list(deep)
        ref_loop, ref_control, chk, single = (f.result() for f in ref)
    lost2 = json.loads((ROOT / "results" / "gate12.json").read_text())["summary"]["B"]["lost_h"]
    ok = lambda v, l: dict(value=float(v), limit=l, passed=bool(v <= l))
    held = lambda c: c["lost_h"] is None
    kW = cc.SteamGenerator.size(g11.M_STEAM, 5e5).Q / 1e3
    span = {f: max(r[f]["m_per_kW"] for r in rows) / min(r[f]["m_per_kW"] for r in rows) for f in ("none", FIN)}
    crit = {"V1 no contact, Gate 10": ok(chk["V1a"], 1e-6), "V1 no contact, Gate 11": ok(abs(100 * (ref_loop["L_m"] / L12 - 1)), 0.3),
            "V2 contact on plain pipe": ok(chk["V2"], 1e-6),
            "V3 energy balance": ok(max(abs(d[a]["closure"]) for d in deep for a in ("atmospheric", "bar10", "fixed", "sized")), 1e-6),
            "V4 grid and step": ok(chk["V4"], 1.0), "V5 control step": ok(abs(ref_control["lost_h"] - lost2), 0.05),
            "R1 fins save pipe": verdict([r[FIN]["m_per_kW"] <= 0.85 * r["none"]["m_per_kW"] for r in rows]),
            "R2 atmospheric loop": verdict([d["atmospheric"]["L_m"] <= 1.25 * d["bar10"]["L_m"] and d["atmospheric"]["fan_share"] <= 0.05 for d in deep]),
            "R3 five percent more pipe": verdict([held(d["fixed"]) for d in deep]),
            "R4 controller, pipe sized for its sand": verdict([held(d["sized"]) for d in deep])}
    t = 800.0 / 112.0
    crit["R5 temperature strongest"] = dict(value=max(span.values()), limit=t, verdict="robust" if max(span.values()) < t else "not supported", passed=max(span.values()) < t)
    lengths = {lv: {f: [float(g([r[f]["m_per_kW"] for r in rows if r["level"] == lv])) * kW for g in (min, np.median, max)] for f in ("none", FIN)}
               | {f"share {f}": [float(g([r[f]["share"] for r in rows if r["level"] == lv])) for g in (min, max)] for f in ("none", FIN)}
               | {"saving by fins": [float(g([1 - r[FIN]["m_per_kW"] / r["none"]["m_per_kW"] for r in rows if r["level"] == lv])) for g in (min, max)]}
               for lv in "ABC"}
    return dict(criteria=crit, hot_contact={str(c): hot(c) for c in (0.010, 0.020, 0.030)}, steam_kW=kW, ideal_length_m=lengths, one_at_a_time_m_per_kW=single, span=span,
                reference=dict(loop=ref_loop, control=ref_control), deep=deep, rows=rows)


if __name__ == "__main__":
    r = main()
    (ROOT / "results" / "gate16.json").write_text(json.dumps(r, indent=1) + "\n")
    for n, v in r["criteria"].items():
        print(n, v)
    print(r["hot_contact"], r["steam_kW"], r["span"], r["reference"])
    for lv, v in r["ideal_length_m"].items():
        print(lv, {a: np.round(b, 2).tolist() for a, b in v.items()})
    for n, v in r["one_at_a_time_m_per_kW"].items():
        print(n, {a: np.round(b, 2).tolist() for a, b in v.items()})
    for d in r["deep"]:
        a, b = d["atmospheric"], d["bar10"]
        print(d["level"], d["i"], "k %.2f cap %.2f Rc %.4f Rj %.4f faces %d" % (d["k"], d["cap"], d["Rc"], d["Rj"], d["faces"]), "| L %.0f / %.0f m, fan %.1f %%" % (a["L_m"], b["L_m"], 100 * a["fan_share"]),
              "| fixed lost", d["fixed"]["lost_h"], d["fixed"]["why"], "| sized lost", d["sized"]["lost_h"], d["sized"]["why"], round(d["sized"]["P_min"], 2), round(d["sized"]["P_max"], 2))
