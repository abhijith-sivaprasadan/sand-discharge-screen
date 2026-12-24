"""Gate 9: finned pipe in real silica sand, prediction against measurement (gates/GATE9_SPEC.md)."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from sdscreen import pipe, radial  # noqa: E402
from sdscreen.fins import Cell, Fins  # noqa: E402

R_I, R_O, H, T_ROOM = 0.0127, 0.09525, 0.3058, 21.0
TC = R_O - np.array([0.0762, 0.0413, 0.0066])
CASES = {"plain": Fins(), "10 annular": Fins("annular", pitch=0.0263, t=1.59e-3, length=0.040),
         "20 annular": Fins("annular", pitch=0.0131, t=0.79e-3, length=0.040),
         "4 radial": Fins("radial", n=4, t=1.59e-3, length=0.040), "8 radial": Fins("radial", n=8, t=0.79e-3, length=0.040)}
MEASURED = {"plain": (11.86, 17.58), "10 annular": (6.81, 6.61), "20 annular": (5.19, 5.58),
            "4 radial": (4.86, 5.42), "8 radial": (4.30, 3.78)}
K_SAND, RHOC_SAND = 0.282, 1625.0 * 757.0
U_SIDE = 1.10                                        # W/m2K on the inner surface, as fixed in the spec
U_END = 1.0 / (0.0127 / 0.19 + 0.0254 / 0.035 + 1 / 8.0)
U_END_BARE = 1.0 / (0.0127 / 0.19 + 1 / 8.0)


def film(lpm, mu, k, cp):
    d = 2 * R_I
    Re = 4 * lpm / 60000.0 * 1000.0 / (np.pi * d * mu)
    return pipe.nu_straight(Re, cp * mu / k, d, H) * k / d


H_CHARGE = film(7.57, 4.04e-4, 0.660, 4190.0)       # water at 70 C
H_DISCHARGE = film(3.79, 1.138e-3, 0.589, 4186.0)   # water at 15 C


def cycle(fins, k=K_SAND, rho_c=RHOC_SAND, Rc=0.0, u_end=U_END, loss=1.0, dt=60.0, **grid):
    c = Cell(R_I, R_O, k, rho_c, fins, **grid)
    T = np.full(c.shape, T_ROOM)
    E0, Epipe, Eroom, times = float((c.C * T).sum()), 0.0, 0.0, []
    for Tf, h, done in ((70.0, H_CHARGE, lambda p: p.mean() - 57.0), (15.0, H_DISCHARGE, lambda p: 25.0 - p.max())):
        op = c.operator(dt, h, loss * U_SIDE, loss * u_end, H, Rc)
        t, last = 0.0, done(c.probe(T, TC))
        while True:
            T, qp, qr = c.step(op, T, Tf, T_ROOM)
            t += dt; Epipe += qp * dt; Eroom += qr * dt
            now = done(c.probe(T, TC))
            if now >= 0:
                times.append((t - dt * now / (now - last)) / 3600.0)
                break
            if t > 100 * 3600.0:
                times.append(None); break                 # never reaches the end condition
            last = now
    stored = float((c.C * T).sum()) - E0
    scale = float((c.C * 49.0).sum())
    return {"charge_h": times[0], "discharge_h": times[1], "closure": (stored + Epipe + Eroom) / scale}


def diagnostic():
    """NOT a prediction: conductivity and loss multiplier that best match the plain pipe, then the fins with them."""
    best = None
    for loss in (0.0, 0.1, 0.25):
        for k in np.arange(0.14, 0.261, 0.01):
            r = cycle(Fins(), k=float(k), loss=loss, Nr=60)
            if r["charge_h"] is None:
                continue
            e = max(abs(np.log(r["charge_h"] / MEASURED["plain"][0])), abs(np.log(r["discharge_h"] / MEASURED["plain"][1])))
            if best is None or e < best[0]:
                best = (e, float(k), loss)
    _, k, loss = best
    return dict(k=k, loss_multiplier=loss, diffusivity_m2_s=k / RHOC_SAND, all_cases=table(k=k, loss=loss),
                with_contact_resistance=table(k=k, loss=loss, Rc=6.8e-4))


def table(**kw):
    out = {n: cycle(f, **kw) for n, f in CASES.items()}
    for n, v in out.items():
        v["reduction_pct"] = 100 * (1 - v["discharge_h"] / out["plain"]["discharge_h"])
    return out


def fmt(t):
    return {n: tuple(None if v[a] is None else round(float(v[a]), 2) for a in ("charge_h", "discharge_h")) for n, v in t.items()}


def verification():
    base = {n: cycle(CASES[n])["discharge_h"] for n in ("plain", "20 annular", "8 radial")}
    out = {}
    for n, b in base.items():
        out[n] = dict(cells=100 * (cycle(CASES[n], Nr=200, Nt=48, grade_r=1.015, grade_t=1.06)["discharge_h"] / b - 1),
                      step=100 * (cycle(CASES[n], dt=30.0)["discharge_h"] / b - 1))
    c = Cell(0.02, 0.1, 0.5, 1.5e6, Nr=200, grade_r=1.01)
    op, T, t, E = c.operator(20.0, 1e9), np.full(c.shape, 600.0), 0.0, 0.0
    ref = radial.simulate(0.5, N=400, stop_fraction=0.5)
    while True:
        T, q, _ = c.step(op, T, 300.0)
        if E + q * 20.0 >= 0.5 * ref["Etot"]:
            t += (0.5 * ref["Etot"] - E) / q; break
        E += q * 20.0; t += 20.0
    out["t50_vs_radial_pct"] = 100 * (t / ref["t_stop"] - 1)
    return out


def main():
    nom = table()
    m_red = {n: 100 * (1 - v[1] / MEASURED["plain"][1]) for n, v in MEASURED.items()}
    err = {n: dict(charge_pct=None if nom[n]["charge_h"] is None else 100 * (nom[n]["charge_h"] / MEASURED[n][0] - 1),
                   discharge_pct=100 * (nom[n]["discharge_h"] / MEASURED[n][1] - 1),
                   reduction_points=nom[n]["reduction_pct"] - m_red[n]) for n in CASES}
    d = {n: nom[n]["discharge_h"] for n in CASES}
    ranking = d["8 radial"] < min(d["4 radial"], d["20 annular"]) and max(d["4 radial"], d["20 annular"]) < d["10 annular"] < d["plain"]
    ver = verification()
    worst_fin = max(abs(err[n]["reduction_points"]) for n in CASES if n != "plain")
    conv = max(abs(v[k]) for v in ver.values() if isinstance(v, dict) for k in v)
    crit = {"M1 plain discharge": (abs(err["plain"]["discharge_pct"]), 25), "M2 plain charge": (None if err["plain"]["charge_pct"] is None else abs(err["plain"]["charge_pct"]), 25),
            "M3 ranking": (0.0 if ranking else 1.0, 0), "M4 reduction by fins": (worst_fin, 10),
            "V1 energy balance": (max(abs(v["closure"]) for v in nom.values()), 1e-9), "V2 convergence": (conv, 2),
            "V3 against radial": (abs(ver["t50_vs_radial_pct"]), 0.5)}
    band = {f"k {k}": {x: v for x, v in cycle(Fins(), k=k).items() if x != "closure"} for k in (0.24, 0.33)}
    return dict(criteria={k: dict(value=None if v is None else float(v), limit=l, passed=bool(v is not None and v <= l)) for k, (v, l) in crit.items()},
                predicted=nom, measured={n: dict(charge_h=v[0], discharge_h=v[1], reduction_pct=m_red[n]) for n, v in MEASURED.items()},
                error=err, plain_band=band, contact_resistance=table(Rc=6.8e-4), bare_ends=table(u_end=U_END_BARE),
                diagnostic=diagnostic(), verification=ver, film=dict(charge=H_CHARGE, discharge=H_DISCHARGE), U=dict(side=U_SIDE, end=U_END, end_bare=U_END_BARE))


if __name__ == "__main__":
    r = main()
    (ROOT / "results" / "gate9.json").write_text(json.dumps(r, indent=1) + "\n")
    for k, v in r["criteria"].items():
        print(k, v)
    print("measured ", {n: (v["charge_h"], v["discharge_h"], round(v["reduction_pct"], 1)) for n, v in r["measured"].items()})
    print("predicted", fmt(r["predicted"]), {n: round(v["reduction_pct"], 1) for n, v in r["predicted"].items()})
    print("error", {n: {a: b and round(float(b), 1) for a, b in v.items()} for n, v in r["error"].items()})
    print("band", r["plain_band"]); print("Rc", fmt(r["contact_resistance"])); print("bare", fmt(r["bare_ends"]))
    dg = r["diagnostic"]
    print("diagnostic k", dg["k"], "loss x", dg["loss_multiplier"], fmt(dg["all_cases"]), "with Rc", fmt(dg["with_contact_resistance"]))
    print({n: round(v["reduction_pct"], 1) for n, v in dg["all_cases"].items()})
    print(r["verification"], r["film"], r["U"])
