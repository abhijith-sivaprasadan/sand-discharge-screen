"""Gate 14: which explanations can the Gate 9 measurements tell apart?  (gates/GATE14_SPEC.md)"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import run_gate9 as g9  # noqa: E402
from sdscreen.identify import ContactCell, run  # noqa: E402

START = {"plain": 24.9, "10 annular": 24.0, "20 annular": 23.6, "4 radial": 24.6, "8 radial": 23.7}   # plotted, at time zero
LOW = dict(k=0.08, rho_c=0.9e6, loss=0.0, Rc=0.0, sheath=0.0, Rj=0.0, place=0.0)
HIGH = dict(k=0.60, rho_c=1.7e6, loss=5.0, Rc=0.03, sheath=0.030, Rj=0.01, place=1.0)
G9 = dict(k=0.282, rho_c=1625.0 * 757.0, loss=1.0, Rc=0.0, sheath=0.0, Rj=0.0, place=1.0)
SAND = ("k", "rho_c", "loss", "Rc", "sheath")
STEP = 3.84


def read_curves():
    """{case: [(phase, sensor row, hours, mean, error)]}: one entry per averaged curve, printed duration only."""
    rows = list(csv.DictReader(l for l in open(ROOT / "data" / "fins2024_curves.csv") if l[0] != "#"))
    out = {}
    for case in g9.CASES:
        curves = []
        for p, phase in enumerate(("charge", "discharge")):
            sel = [r for r in rows if r["case"] == case and r["phase"] == phase and float(r["t_h"]) <= g9.MEASURED[case][p]]
            for q, names in enumerate((("tc1", "tc4", "tc7"), ("tc2", "tc5", "tc8"), ("tc3", "tc6", "tc9"))):
                v = [[float(r[n]) for n in names if r[n]] for r in sel]
                curves.append((p, q, np.array([float(r["t_h"]) for r in sel]), np.array([np.mean(x) for x in v]),
                               np.array([max(1.0, (max(x) - min(x)) / 2) for x in v])))
        water = [([float(r["t_h"]) for r in rows if r["case"] == case and r["phase"] == ph],
                  [float(r["water"]) for r in rows if r["case"] == case and r["phase"] == ph]) for ph in ("charge", "discharge")]
        out[case] = dict(curves=curves, water=water)
    return out


DATA = read_curves()


def grid_for(case, finer=False):
    """Finer grid: twice the cells over the same grading, half the time step."""
    dt, Nr, gr = (120.0, 50, 1.04) if case == "plain" else (30.0, 80, 1.025)
    return dict(dt=dt / 2, Nr=2 * Nr, Nt=24, grade_r=gr ** 0.5, grade_t=1.2 ** 0.5) if finer else dict(dt=dt, Nr=Nr, Nt=12, grade_r=gr, grade_t=1.2)


def model(case, th, **grid):
    fins = g9.CASES[case]
    grid = grid_for(case) | grid
    dt = grid.pop("dt")
    c = ContactCell(g9.R_I, g9.R_O, th["k"], th["rho_c"], fins, Rc=th["Rc"], Rj=th["Rj"], Rf=th.get("Rf"), **grid)
    w = DATA[case]["water"]
    phases = [(g9.MEASURED[case][p], (g9.H_CHARGE, g9.H_DISCHARGE)[p], lambda t, a=w[p]: np.interp(t, *a)) for p in (0, 1)]
    # After-the-fact variants: "offset": every thermocouple reads high by (plotted start - 21 C); "room": room at the plotted start.
    variant = th.get("variant")
    shift = START[case] - g9.T_ROOM if variant == "offset" else 0.0
    out, closure = run(c, c.sensors(g9.TC, th["sheath"], th["place"]), START[case] - shift, START[case] if variant == "room" else g9.T_ROOM, phases,
               th["loss"] * g9.U_SIDE, th["loss"] * g9.U_END, g9.H, dt)
    return [(t, y + shift) for t, y in out], closure


def compare(case, th, curves=None, **kw):
    """Residuals [K] per averaged curve, their weights, and the energy balance."""
    out, closure = model(case, th, **kw)
    curves = curves or DATA[case]["curves"]
    r = [np.interp(t, out[p][0], out[p][1][:, q]) - y for p, q, t, y, _ in curves]
    w = [np.sqrt(3.0 / len(t)) / e for _, _, t, _, e in curves]
    return r, w, closure


def rms(r):
    return float(np.sqrt(np.mean(np.concatenate(r) ** 2)))


def fit(cases, free, base=G9, starts=((0.5, 0.5, 0.2, 0.1, 0.3), (0.25, 0.4, 0.4, 0.4, 0.05), (0.4, 0.8, 0.1, 0.02, 0.8)), fixed=None, curves=None):
    """Least squares over `free` (names; 'place:case' is one value per case).  Returns parameters, chi2, rms per case."""
    base = base | (fixed or {})
    names = [f.split(":")[0] for f in free]
    lo, hi = (np.array([d[n] for n in names]) for d in (LOW, HIGH))

    def params(u, case):
        th = dict(base)
        for f, n, v in zip(free, names, lo + (hi - lo) * u):
            if ":" not in f or f.split(":")[1] == case:
                th[n] = v
        return tie(th)

    def res(u):
        out = []
        for c in cases:
            r, w, _ = compare(c, params(u, c), curves)
            out += [a * b for a, b in zip(r, w)]
        return np.concatenate(out)

    def jac(u):                                           # fixed step in the scaled unknown, pointing inwards
        f0, J = res(u), []
        for i in range(len(u)):
            d = np.zeros(len(u))
            d[i] = 0.004 if u[i] < 0.5 else -0.004
            J.append((res(u + d) - f0) / d[i])
        return np.column_stack(J)

    best = None
    for s in starts:
        u0 = np.resize(np.asarray(s, float), len(free)) if len(s) != len(free) else np.asarray(s, float)
        f = least_squares(res, np.clip(u0, 1e-4, 1 - 1e-4), jac=jac, bounds=(0, 1), xtol=1e-5, ftol=1e-6, max_nfev=40)
        if best is None or f.cost < best.cost:
            best = f
    ths = {c: params(best.x, c) for c in cases}
    return dict(free=list(free), chi2=float(2 * best.cost), rms={c: rms(compare(c, ths[c], curves)[0]) for c in cases},
                th=ths, u=[float(x) for x in best.x])


def tie(th):
    """Optional ratios used for the profiles: a = k / rho_c, b = loss / k."""
    th = dict(th)
    if "a" in th:
        th["k"] = th.pop("a") * th["rho_c"]
    if "b" in th:
        th["loss"] = th.pop("b") * th["k"]
    return th


def job(a):
    kind, *x = a
    if kind == "fit":
        return fit(*x)
    if kind == "profile":
        return profile(*x)
    if kind == "synthetic":
        return synthetic(*x)
    if kind == "grid":
        return grid_check(*x)


def profile(name, best, chi0, step=STEP):
    """Range of one quantity that keeps chi-squared within STEP of the best fit, all others refitted."""
    th = best["th"]["plain"]
    v0 = {"a": th["k"] / th["rho_c"], "b": th["loss"] / th["k"]}.get(name) or th.get(name, 0.0)
    drop = {"a": "k", "b": "loss"}.get(name, name)
    free = tuple(n for n in SAND if n != drop)
    lim = {"a": (LOW["k"] / HIGH["rho_c"], HIGH["k"] / LOW["rho_c"]), "b": (0.0, HIGH["loss"] / LOW["k"])}.get(name) or (LOW[name], HIGH[name])
    u0 = dict(zip(SAND, [(th[n] - LOW[n]) / (HIGH[n] - LOW[n]) for n in SAND]))

    def chi(v, u):
        f = fit(("plain",), free, starts=(u,), fixed={name: v})
        return f["chi2"] - chi0, f["u"]

    ends, trace, lowest = [], [], 0.0
    for limit in lim:
        # geometric steps outwards; linear for quantities that may be zero
        geo = lim[0] > 0
        path = (np.geomspace if geo else np.linspace)(max(v0, 1e-12) if geo else v0, limit, 9)[1:]
        u, last, end = [u0[n] for n in free], (v0, 0.0), None
        if abs(limit - v0) < 1e-3 * (lim[1] - lim[0]):
            path = []
        for v in path:
            d, u = chi(v, u)
            trace.append((float(v), float(d)))
            lowest = min(lowest, d)
            if d > step:
                lo_v, hi_v = last[0], v
                for _ in range(4):
                    mid = np.sqrt(lo_v * hi_v) if geo else 0.5 * (lo_v + hi_v)
                    if chi(mid, u)[0] > step:
                        hi_v = mid
                    else:
                        lo_v = mid
                end = 0.5 * (lo_v + hi_v)
                break
            last = (v, d)
        ends.append((float(limit), True) if end is None else (float(end), False))
    (lo, l0), (hi, h0) = ends
    return dict(name=name, best=float(v0), low=lo, high=hi, at_limit=bool(l0 or h0), lowest=float(lowest),
                identified=bool(not (l0 or h0) and hi / lo < 1.5), trace=sorted(trace))


TRUE = G9 | dict(k=0.25, rho_c=1.30e6, loss=1.2, Rc=0.002, sheath=0.008)


def synthetic(seed):
    rng = np.random.default_rng(seed)
    out, _ = model("plain", TRUE)
    cur = [(p, q, t, np.interp(t, out[p][0], out[p][1][:, q]) + rng.normal(0, 0.5, len(t)), np.ones(len(t)))
           for p, q, t, _, _ in DATA["plain"]["curves"]]
    th = fit(("plain",), SAND, curves=cur)["th"]["plain"]
    return dict(seed=seed, a_error_pct=100 * (th["k"] / th["rho_c"] / (TRUE["k"] / TRUE["rho_c"]) - 1), k=th["k"], loss=th["loss"])


def grid_check(case, th):
    a, _, closure = compare(case, th)
    b, _, _ = compare(case, th, **grid_for(case, finer=True))
    return dict(case=case, worst_K=float(max(np.abs(x - y).max() for x, y in zip(a, b))), closure=closure)


def same_as_gate9():
    """All new options off, with the end conditions and temperatures of Gate 9."""
    worst = 0.0
    for case in ("10 annular", "8 radial"):
        ref = g9.cycle(g9.CASES[case], Nr=60, Nt=12)
        c = ContactCell(g9.R_I, g9.R_O, G9["k"], G9["rho_c"], g9.CASES[case], Nr=60, Nt=12)
        n = int(np.ceil(ref["charge_h"] * 60 - 1e-9))
        out, _ = run(c, c.sensors(g9.TC), 21.0, 21.0, [(n / 60, g9.H_CHARGE, lambda t: 70.0), (8.0, g9.H_DISCHARGE, lambda t: 15.0)],
                     g9.U_SIDE, g9.U_END, g9.H, dt=60.0)
        for (t, y), done, want in zip(out, (lambda y: y.mean(1) - 57.0, lambda y: 25.0 - y.max(1)), (ref["charge_h"], ref["discharge_h"])):
            d = done(y)
            i = int(np.argmax(d >= 0))
            got = t[i] - (t[i] - t[i - 1]) * d[i] / (d[i] - d[i - 1])
            worst = max(worst, abs(got / want - 1))
    return worst


def end_conditions():
    out = {}
    for case, (tc, td) in g9.MEASURED.items():
        rows = [r for r in csv.DictReader(l for l in open(ROOT / "data" / "fins2024_curves.csv") if l[0] != "#") if r["case"] == case]
        val = lambda r: [float(r[f"tc{i}"]) for i in range(1, 10) if r[f"tc{i}"]]  # noqa: E731
        ch, di = ([r for r in rows if r["phase"] == p] for p in ("charge", "discharge"))
        # mean of the three radii, so that a hidden curve does not shift the average
        cur = DATA[case]["curves"]
        mean_end = float(np.mean([np.interp(tc, t, y) for p, q, t, y, _ in cur if p == 0]))
        t, top = np.array([float(r["t_h"]) for r in di]), np.array([max(val(r)) for r in di])
        out[case] = dict(printed_charge_h=tc, average_then_C=mean_end, printed_discharge_h=td, highest_then_C=float(np.interp(td, t, top)),
                         all_below_25_h=float(np.interp(-25.0, -top, t)))
    return out


def nested(ex, sets, base):
    """Fit growing sets of unknowns; each also starts from the best fits of the smaller sets it contains."""
    done = {}
    for size in sorted({len(s) for s in sets}):
        jobs = []
        for s in (s for s in sets if len(s) == size):
            starts = [tuple(0.3 if n in ("k", "loss") else 0.45 if n == "rho_c" else 0.05 for n in s), tuple(0.4 for _ in s)]
            near = sorted((f for q, f in done.items() if set(q) < set(s)), key=lambda f: f["chi2"])[:3]
            starts += [tuple(float(np.clip((f["th"]["plain"][n] - LOW[n]) / (HIGH[n] - LOW[n]), 0, 1)) for n in s) for f in near]
            jobs.append(("fit", ("plain",), s, base, tuple(starts)))
        for s, f in zip((s for s in sets if len(s) == size), ex.map(job, jobs)):
            done[s] = f
    return [done[s] for s in sets]


CAL = ("10 annular", "4 radial")
FIN_STARTS = {1: ((0.05,), (0.5,)), 2: ((0.5, 0.5), (0.9, 0.9), (0.1, 0.1)), 3: ((0.05, 0.5, 0.5), (0.5, 0.9, 0.9), (0.02, 0.1, 0.1))}


def held_out(th):
    out = {}
    for c, like in (("20 annular", "10 annular"), ("8 radial", "4 radial")):
        out[c] = dict(rms=rms(compare(c, th[like])[0]), band=[rms(compare(c, th[like] | dict(place=p))[0]) for p in (0.0, 0.5, 1.0)])
    return out


def after_the_fact(ex):
    """Not part of the plan: two explanations for sensors that start 3 to 4 K above the stated room."""
    out = {}
    sets = [(n,) for n in SAND] + [("k", "Rc"), ("loss", "Rc"), ("k", "rho_c"), ("k", "loss"), ("k", "sheath"), ("k", "loss", "sheath"), ("k", "loss", "Rc"), SAND]
    for v in ("offset", "room"):
        fits = nested(ex, sets, G9 | dict(variant=v))
        sand = fits[-1]["th"]["plain"]
        o = dict(gate9_values={c: rms(compare(c, G9 | dict(variant=v))[0]) for c in g9.CASES},
                 plain_fits={" + ".join(f["free"]): dict(rms=f["rms"]["plain"], chi2=f["chi2"], **{n: f["th"]["plain"][n] for n in f["free"]}) for f in fits})
        out[v] = (o, sand)
    out["as planned"] = ({}, None)
    return out


def main():
    r = {"end_conditions": end_conditions(), "V2 same as Gate 9": same_as_gate9()}
    with ProcessPoolExecutor(max_workers=4) as ex:
        sets = [(n,) for n in SAND] + list(combinations(SAND, 2)) + [SAND]
        syn = ex.map(job, [("synthetic", s) for s in range(5)])
        plain = nested(ex, sets, G9)
        nominal = compare("plain", G9)
        r["plain_gate9_values"] = dict(rms=rms(nominal[0]), chi2=float(sum(((a * b) ** 2).sum() for a, b in zip(*nominal[:2]))))
        r["plain_fits"] = {" + ".join(f["free"]): dict(rms=f["rms"]["plain"], chi2=f["chi2"], **{n: f["th"]["plain"][n] for n in f["free"]}) for f in plain}
        best = plain[-1]
        sand = best["th"]["plain"]
        r["sand"] = {n: sand[n] for n in SAND}
        prof = ex.map(job, [("profile", n, best, best["chi2"]) for n in SAND + ("a", "b")])

        fins = [c for c in g9.CASES if c != "plain"]
        r["fins_predicted"] = {c: rms(compare(c, sand)[0]) for c in fins}
        place = tuple(f"place:{c}" for c in CAL)
        opts = {"joint": ("Rj",), "place": place, "joint + place": ("Rj",) + place}
        fitted = dict(zip(opts, ex.map(job, [("fit", CAL, f, sand, FIN_STARTS[len(f)]) for f in opts.values()])))
        r["fins"] = {name: dict(Rj=f["th"][CAL[0]]["Rj"], place={c: f["th"][c]["place"] for c in CAL}, chi2=f["chi2"], fitted_rms=f["rms"],
                                held_out=held_out(f["th"])) for name, f in fitted.items()}
        joint = fitted["joint + place"]["th"]["10 annular"]["Rj"]
        grid = list(ex.map(job, [("grid", c, sand | dict(Rj=joint)) for c in ("plain", "10 annular", "8 radial")]))
        late = after_the_fact(ex)
        late["as planned"] = ({}, sand)
        jobs = {(v, face): th | ({} if face == "fins as pipe" else dict(Rf=0.0)) for v, (_, th) in late.items() for face in ("fins as pipe", "pipe only")}
        ff = dict(zip(jobs, ex.map(job, [("fit", CAL, opts["joint + place"], th, FIN_STARTS[3]) for th in jobs.values()])))
        r["after_the_fact"] = {v: o | {face: dict(predicted={c: rms(compare(c, jobs[v, face])[0]) for c in fins}, Rj=ff[v, face]["th"][CAL[0]]["Rj"],
                                                  place={c: ff[v, face]["th"][c]["place"] for c in CAL}, fitted_rms=ff[v, face]["rms"],
                                                  held_out=held_out(ff[v, face]["th"])) for face in ("fins as pipe", "pipe only")}
                               for v, (o, _) in late.items()}
        # Same profiles with the step scaled so that the best fit has chi-squared equal to its degrees of freedom (18 - 5).
        wide = list(ex.map(job, [("profile", n, best, best["chi2"], STEP * max(1.0, best["chi2"] / 13)) for n in ("a", "b")]))
        r["profiles_scaled"] = {p["name"]: p for p in wide}
        r["profiles"] = {p["name"]: p for p in prof}
        r["synthetic"] = list(syn)
    r["grid"] = grid
    hold = r["fins"]["joint + place"]["held_out"]
    crit = {"V1 energy balance": (max(abs(compare(c, sand)[2]) for c in g9.CASES), 1e-9), "V2 same as Gate 9": (r["V2 same as Gate 9"], 1e-6),
            "V3 grid and step": (max(g["worst_K"] for g in grid), 0.3), "V4 made-up data": (max(abs(s["a_error_pct"]) for s in r["synthetic"]), 10),
            "P1 plain pipe": (best["rms"]["plain"], 2.0), "P2 held out 20 annular": (hold["20 annular"]["rms"], 3.0), "P2 held out 8 radial": (hold["8 radial"]["rms"], 3.0)}
    r["criteria"] = {k: dict(value=float(v), limit=l, passed=bool(v <= l)) for k, (v, l) in crit.items()}
    return r


if __name__ == "__main__":
    out = main()
    (ROOT / "results" / "gate14.json").write_text(json.dumps(out, indent=1) + "\n", newline="\n")
    print(json.dumps({k: v for k, v in out.items() if k != "profiles"}, indent=1))
    for p in out["profiles"].values():
        print({k: v for k, v in p.items() if k != "trace"})
