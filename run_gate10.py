"""Gate 10: metres of buried pipe per steady kilowatt (gates/GATE10_SPEC.md)."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from sdscreen.fins import Cell, Fins, surface_drop, surface_drop_long_time  # noqa: E402
from sdscreen.process import steam_duty  # noqa: E402

R_I, RHOC, T_MIN, HOURS = 0.010, 1625.0 * 1062.0, 200.0, (4, 8, 12)
SS = dict(t=0.002, length=0.025, k=22.0, rho_c=4.3e6)
FINS = {"none": Fins(), "annular 20 mm": Fins("annular", pitch=0.020, **SS), "4 radial": Fins("radial", n=4, **SS),
        "8 radial": Fins("radial", n=8, **SS)}
RS, KS, T0S = (0.040, 0.050, 0.060, 0.075, 0.090, 0.110), (0.15, 0.30, 0.40, 0.50), (312.0, 600.0, 1000.0)
BASE = dict(R=0.075, k=0.30, fins="none")


def theta(R, k, fins="none", rho_c=RHOC, Rc_fin=0.0, dt=120.0, Nr=80, Nt=16, **grid):
    c = Cell(R_I, R, k, rho_c, FINS[fins], Nr=Nr, Nt=Nt, **grid)
    r = surface_drop(c, HOURS[-1] * 3600.0, dt, Rc_fin)
    r["at"] = {h: float(np.interp(h * 3600.0, r["t"], r["theta"])) for h in HOURS}
    r["capacity"] = float(c.C.sum())
    return r


def rate(th, T0, h=8):
    """Steady W/m, metres per kW, and share of the heat above the limit that is delivered."""
    q = (T0 - T_MIN) / th["at"][h]
    return dict(W_per_m=q, m_per_kW=1000.0 / q, share=q * h * 3600.0 / (th["capacity"] * (T0 - T_MIN)))


def fem_annular(R, k, f: Fins, hours=8, dt=240.0):
    """Independent check: axisymmetric bilinear finite elements, pipe surface tied to one temperature."""
    import skfem as fem
    from scipy.sparse import diags
    from scipy.sparse.linalg import splu
    from skfem.helpers import dot, grad

    tip = R_I + f.length
    r = np.concatenate([np.linspace(R_I, R_I + 0.004, 17), np.linspace(R_I + 0.004, tip, 29)[1:], np.linspace(tip, R, 41)[1:]])
    z = np.concatenate([np.linspace(0, f.t / 2, 3), np.linspace(f.t / 2, f.pitch / 2, 25)[1:]])
    basis = fem.Basis(fem.MeshQuad.init_tensor(r, z), fem.ElementQuad1())
    metal = lambda x: (x[0] < tip) & (x[1] < f.t / 2)
    copies = 2.0 / f.pitch * 2.0 * np.pi                   # half-cells per metre, full circle
    K = fem.BilinearForm(lambda u, v, w: copies * w.x[0] * np.where(metal(w.x), f.k, k) * dot(grad(u), grad(v))).assemble(basis)
    M = fem.BilinearForm(lambda u, v, w: copies * w.x[0] * np.where(metal(w.x), f.rho_c, RHOC) * u * v).assemble(basis)
    pipe = basis.get_dofs(lambda x: np.isclose(x[0], R_I)).all()
    free = np.setdiff1d(np.arange(K.shape[0]), pipe)
    A, one = (M / dt + K).tocsr(), np.ones(len(pipe))
    lu = splu(A[free][:, free].tocsc())
    s = np.zeros(K.shape[0]); s[pipe] = 1.0
    s[free] = lu.solve(-A[free][:, pipe] @ one)
    T = np.zeros(K.shape[0])
    for _ in range(int(hours * 3600 / dt)):
        b = M @ T / dt
        a = np.zeros_like(T); a[free] = lu.solve(b[free])
        # heat leaving through the pipe nodes = -(A T - b) summed there = 1 W/m
        ra, rs = float((A @ a - b)[pipe].sum()), float((A @ s)[pipe].sum())
        T = a + (-1.0 - ra) / rs * s
    return -float(T[pipe[0]])


def verification():
    p = theta(0.040, 0.50)                                 # established well before 12 h
    ref = surface_drop_long_time(0.50, RHOC, R_I, 0.040, 12 * 3600.0)
    fin = theta(0.075, 0.30, "annular 20 mm")
    fine = dict(Nr=160, Nt=32, grade_r=1.015, grade_t=1.06)
    out = {"V1": 100 * (p["at"][12] / ref - 1), "V2": 100 * (fin["at"][8] / fem_annular(0.075, 0.30, FINS["annular 20 mm"]) - 1)}
    v3 = []
    for f in ("none", "annular 20 mm"):
        b = theta(0.075, 0.30, f)["at"][8]
        v3 += [100 * (theta(0.075, 0.30, f, **fine)["at"][8] / b - 1), 100 * (theta(0.075, 0.30, f, dt=60.0)["at"][8] / b - 1)]
    out["V3"] = max(v3, key=abs)
    out["V4"] = max(abs(p["closure"]), abs(fin["closure"]))
    return out


def main():
    ver = verification()
    lim = {"V1": 0.5, "V2": 2.0, "V3": 1.0, "V4": 1e-9}
    names = {"V1": "V1 closed form", "V2": "V2 finite elements", "V3": "V3 convergence", "V4": "V4 energy balance"}
    crit = {names[v]: dict(value=abs(ver[v]), limit=lim[v], passed=bool(abs(ver[v]) <= lim[v])) for v in ver}
    grid = {(R, k, f): theta(R, k, f) for R in RS for k in KS for f in FINS}
    dmap = [dict(R_mm=1e3 * R, k=k, fins=f, T0_C=T0, hours=h, **rate(th, T0, h))
            for (R, k, f), th in grid.items() for T0 in T0S for h in HOURS]
    pick = lambda R=BASE["R"], k=BASE["k"], fins="none", T0=600.0, h=8: rate(grid[(R, k, fins)], T0, h)
    levers = {"base": pick(), "spacing 110 mm": pick(R=0.110), "spacing 40 mm": pick(R=0.040), "k 0.15": pick(k=0.15), "k 0.50": pick(k=0.50),
              "start 312 C": pick(T0=312.0), "start 1000 C": pick(T0=1000.0), **{"fins " + f: pick(fins=f) for f in FINS if f != "none"}}
    tied = {f"{T0:.0f} C, k {k}": rate(theta(0.075, k), T0) for T0, k in ((312.0, 0.30), (600.0, 0.40), (1000.0, 0.55))}

    V, L = 208.46 / 1700.0, 6.9
    Rp = float(np.sqrt(V / (np.pi * L) + R_I ** 2))
    pr = rate(theta(Rp, 0.15, rho_c=1700.0 * 1300.0), 500.0)
    per_kg = steam_duty(1.0, 363.15, 5e5)["Q"]
    kW = pr["W_per_m"] * L / 1e3
    stored = V * 1700.0 * 1300.0 * (500.0 - T_MIN)
    proto = dict(R_mm=1e3 * Rp, kW_8h=kW, steam_kg_h=kW * 1e3 / per_kg * 3600, stored_kWh_above_limit=stored / 3.6e6, share=pr["share"],
                 hours_at_45_6_kg_h_if_perfect=stored / (45.6 * per_kg), steam_J_per_kg=per_kg)
    joint = {f: dict(good=pick(fins=f)["m_per_kW"], poor=rate(theta(0.075, 0.30, f, Rc_fin=1e-3), 600.0)["m_per_kW"]) for f in FINS if f != "none"}
    h_mov = 1.0 / (6.8e-4 + 0.010 / (6 * 0.30))
    base_u = pick()["W_per_m"] / (np.pi * 2 * R_I) / 400.0
    moving = dict(h=h_mov, static_equivalent=base_u, ratio=h_mov / base_u)
    metal = {f: 1e3 * FINS[f].volume_per_m(R_I) for f in FINS}
    return dict(criteria=crit, levers_600C_8h=levers, conductivity_tied_to_temperature=tied, prototype_size=proto, fin_joint=joint,
                moving_sand_W_m2K=moving, fin_metal_litre_per_m=metal, design_map=dmap)


if __name__ == "__main__":
    r = main()
    (ROOT / "results" / "gate10.json").write_text(json.dumps(r, indent=1) + "\n")
    for k, v in r["criteria"].items():
        print(k, v)
    for sec in ("levers_600C_8h", "conductivity_tied_to_temperature"):
        for k, v in r[sec].items():
            print(k, {a: round(b, 3) for a, b in v.items()})
    for k in ("prototype_size", "fin_joint", "moving_sand_W_m2K", "fin_metal_litre_per_m"):
        print(k, r[k])
    for f in FINS:
        print(f, [[round(x["m_per_kW"], 2) for x in r["design_map"] if x["fins"] == f and x["k"] == k and x["T0_C"] == 600 and x["hours"] == 8] for k in KS])
        print("   share k .3", [round(x["share"], 2) for x in r["design_map"] if x["fins"] == f and x["k"] == .3 and x["T0_C"] == 600 and x["hours"] == 8])
