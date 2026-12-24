"""Gate 8: benchmark against the published Solstice prototype study (gates/GATE8_SPEC.md)."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from sdscreen import coupled, pipe, radial  # noqa: E402

REF = json.loads((ROOT / "data" / "nagentra2026.json").read_text())
STEAM_J_PER_KG = 32834.0 / (45.6 / 3600.0)      # the thesis formula, from its own Q and steam rate
L_BURIED, L_BAND = 6.9, (6.1, 7.3)


def serpentine(layers, d_mm):
    d = d_mm / 1000.0
    if layers == 2:
        return pipe.Serpentine(d, 3.500, 1.4444)
    bend = 12 * np.pi * 0.05 + 2 * np.pi * 0.06
    return pipe.Serpentine(d, 0.462 / (np.pi * 0.020) - bend, bend)


def fixed_wall_rows():
    rows = []
    o, a = REF["oil_props"], REF["air_props"] | {"rho": REF["air_props"]["rho_1bar"]}
    for r in REF["oil_fixed_wall"]:
        s = serpentine(r["layers"], r["d_mm"])
        m = pipe.fixed_wall(s, o["rho"] * r["u"] * s.area, o, REF["oil_Tin"], REF["oil_Twall"])
        rows.append(dict(fluid="oil", layers=r["layers"], d_mm=r["d_mm"], Re=r["Re"], excluded=r["excluded"],
                         Nu=100 * (m["Nu"] / r["Nu"] - 1), Q=100 * (m["Q"] / r["Q"] - 1), dp=100 * (m["dp"] / r["dp"] - 1)))
    for r in REF["air_fixed_wall"]:
        m = pipe.fixed_wall(serpentine(r["layers"], 20), r["mdot"], a, REF["air_Tin"], REF["air_Twall"],
                            p_gas=20e5 if r["p_bar"] == 20 else None)
        rows.append(dict(fluid=f"air {r['p_bar']} bar", layers=r["layers"], d_mm=20, Re=m["Re"], excluded=False,
                         h=100 * (m["h"] / r["h"] - 1), Q=100 * (m["Q"] / r["Q"] - 1), dp=100 * (m["dp"] / r["dp"] - 1)))
    return rows


def case(fluid, L=L_BURIED, T0=None, t_end=1900.0, dt=2.0, **kw):
    s, sand = serpentine(3, 20), REF["sand"]
    if fluid == "air":
        p, mdot, Tin = REF["air_props"], REF["transient"]["air_mdot"], REF["air_Tin"]
    else:
        p, Tin = REF["oil_props"], REF["oil_Tin"]
        mdot = p["rho"] * REF["transient"]["oil_u"] * s.area
    Re = mdot / s.area * s.d / p["mu"]
    h = pipe.nu_mean(s, Re, p["cp"] * p["mu"] / p["k"]) * p["k"] / s.d
    R = coupled.cell_radius(sand["mass"] / sand["rho"], L, 0.010)
    r = coupled.discharge(h, mdot * p["cp"], Tin, sand["k"], sand["rho"] * sand["cp"], 0.010, R, L,
                          T0 or sand["T0"], t_end, dt, **kw)
    return r | dict(h=h, mcp=mdot * p["cp"], Tin=Tin, R=R)


def transient(L=L_BURIED):
    out = {}
    ref = REF["transient"]
    for f in ("oil", "air"):
        r = case(f, L)
        T0 = REF["sand"]["T0"]
        drop, dref = T0 - r["T_mean"][-1], T0 - ref["sand_mean_end"][f]
        pts = []
        for t in (200, 400, 800, 1200, 1890):
            m = np.interp(t, r["t"], r["Tout"]) - r["Tin"]
            x = ref["Tout_" + f][ref["t"].index(t)] - r["Tin"]
            pts.append(dict(t=t, model=m, ref=x, err_pct=100 * (m / x - 1)))
        out[f] = dict(drop=drop, drop_ref=dref, drop_err_pct=100 * (drop / dref - 1), outlet=pts, closure=r["closure"],
                      Q_mean_kW=r["E"][-1] / r["t"][-1] / 1e3, Q_end_kW=r["Q"][-1] / 1e3, h=r["h"], R_mm=1e3 * r["R"])
    return out


def verification():
    base = case("air")["E"][-1]
    out = {"cell": case("air", N=240, grade=1.015)["E"][-1] / base - 1,
           "segment": case("air", nz=80)["E"][-1] / base - 1, "step": case("air", dt=1.0)["E"][-1] / base - 1}
    a = coupled.discharge(545.0, 1e9, 300.0, 0.15, 2.21e6, 0.010, 0.075, 1.0, 585.0, 1900.0, 2.0, nz=1)
    b = radial.simulate(0.15, Rc=1 / 545.0, N=800, r_i=0.010, R=0.075, rho_c=2.21e6, T0=585.0, Tf=300.0, t_end=1900.0, dt=2.0)
    out["single_cell"] = a["E"][-1] / b["E"][-1] - 1
    return {k: 100 * float(v) for k, v in out.items()}


def steam():
    out = {}
    for name, T0 in (("585K", 585.0), ("773K", 773.15)):
        r = case("air", T0=T0, t_end=8 * 3600.0, dt=10.0)
        rows = []
        for t in (60, 300, 1800, 3600, 4 * 3600, 8 * 3600):
            Q = float(np.interp(t, r["t"], r["Q"])); To = float(np.interp(t, r["t"], r["Tout"]))
            rows.append(dict(t_s=t, Q_kW=Q / 1e3, Tout_K=To, steam_formula_kg_h=Q / STEAM_J_PER_KG * 3600,
                             kW_above_1bar_pinch=max(0.0, r["mcp"] * (To - 383.0)) / 1e3,
                             kW_above_5bar_pinch=max(0.0, r["mcp"] * (To - 435.0)) / 1e3))
        i = int(np.searchsorted(-r["Tout"], -383.0))
        out[name] = dict(rows=rows, outlet_below_383K_after_s=float(r["t"][i]),
                         mean_steam_formula_first_1899s=float(np.interp(1899, r["t"], r["E"]) / 1899 / STEAM_J_PER_KG * 3600))
    return out


def section():
    """24 h of the 15-pipe section against the equal-area single cell; both with stepped pipe outlines (2 mm cells)."""
    kw = dict(k=0.15, rho_c=2.21e6, r_i=0.010, T0=585.0, Tw=300.0, t_end=86400.0, dt=120.0)
    a = coupled.section_2d(**kw)
    side1 = 0.5 / np.sqrt(15)
    b = coupled.section_2d(**kw, side=side1, cols=1, rows=1, n=2 * int(round(side1 / 0.002 / 2)))
    full_a, full_b = a["sand_area"] * 2.21e6 * 285, b["sand_area"] * 2.21e6 * 285
    c = radial.simulate(0.15, N=400, r_i=0.010, R=np.sqrt(b["sand_area"] / np.pi + 0.010 ** 2), rho_c=2.21e6,
                        T0=585.0, Tf=300.0, t_end=86400.0, dt=60.0)
    return [dict(t_h=t / 3600, section=float(np.interp(t, a["t"], a["E"]) / full_a), square_cell=float(np.interp(t, b["t"], b["E"]) / full_b),
                 round_cell=float(np.interp(t, c["t"], c["E"]) / c["Etot"])) for t in (1800, 3600, 4 * 3600, 8 * 3600, 86400)]


def main():
    rows, tr = fixed_wall_rows(), transient()
    use = [r for r in rows if not r["excluded"]]
    worst = lambda key, sel: max((abs(r[key]) for r in use if sel(r)), default=None)
    air, oil = (lambda r: r["fluid"] != "oil"), (lambda r: r["fluid"] == "oil")
    ver = verification()
    crit = {
        "A1 air heat rate": (worst("Q", air), 10), "A2 air film coefficient": (worst("h", air), 25),
        "A3 oil Nusselt": (worst("Nu", oil), 25), "A4 pressure drop": (worst("dp", lambda r: True), 25),
        "B1 mean sand drop": (max(abs(v["drop_err_pct"]) for v in tr.values()), 20),
        "B2 outlet temperature rise": (max(abs(p["err_pct"]) for v in tr.values() for p in v["outlet"]), 20),
        "C1 energy balance": (100 * max(abs(v["closure"]) for v in tr.values()), 1e-7),
        "C2 convergence": (max(abs(ver[k]) for k in ("cell", "segment", "step")), 1), "C3 single cell": (abs(ver["single_cell"]), 0.5)}
    out = dict(criteria={k: dict(worst_pct=v, limit_pct=lim, passed=bool(v <= lim)) for k, (v, lim) in crit.items()},
               fixed_wall_error_pct=rows, transient=tr, verification_pct=ver,
               band={str(L): transient(L) for L in L_BAND}, steam=steam(), section_24h=section())
    return out


if __name__ == "__main__":
    res = main()
    (ROOT / "results" / "gate8.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "band"}, indent=1))
    for L, v in res["band"].items():
        print(L, {f: (round(x["drop"], 1), [round(p["err_pct"]) for p in x["outlet"]]) for f, x in v.items()})
