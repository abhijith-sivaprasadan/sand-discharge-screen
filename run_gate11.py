"""Gate 11: from sand to 5-10 bar steam (gates/GATE11_SPEC.md)."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from math import log, pi
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import run_gate10 as g10  # noqa: E402
from sdscreen import circuit as cc, coupled, pipe  # noqa: E402
from sdscreen.fins import Cell  # noqa: E402

M_STEAM, HOURS, T0 = 45.6 / 3600.0, 8.0, 600.0
CP = cc.air_cp_mean(150.0, 500.0)
MESH = dict(Nr=40, Nt=8, grade_r=1.06, grade_t=1.25)
REFERENCE = [("none", 5.0, 10.0, 6.0), ("8 radial", 5.0, 10.0, 6.0)]            # fins, steam bar, loop bar, pass length m
CASES = REFERENCE + [(f, s, p, 6.0) for f in ("none", "8 radial") for s in (5.0, 10.0) for p in (1.0, 5.0, 10.0, 20.0)
                     if (f, s, p, 6.0) not in REFERENCE] + [("8 radial", 5.0, 10.0, l) for l in (3.0, 12.0)]
# Added after the first run had been seen; not in the spec, and not pass/fail
ADDED = [((f, 5.0, 10.0, 6.0), 2.0) for f in ("none", "8 radial")] + [((f, 5.0, 1.0, 3.0), 2.0) for f in ("none", "8 radial")] \
    + [(("8 radial", 10.0, 1.0, 3.0), 2.0)]


def cell(fins="none", **mesh):
    return Cell(0.010, 0.075, 0.30, g10.RHOC, g10.FINS[fins], **(MESH | mesh))


def run(fins, steam, loop, L_pass, L, dt=300.0, nz=20, hours=16.0, flow_cap=None, **mesh):
    sg = cc.SteamGenerator.size(M_STEAM, steam * 1e5)
    st = cc.Store(cell(fins, **mesh), T0, dt, L, L_pass, nz)
    r = cc.discharge(st, sg, CP, loop * 1e5, hours * 3600.0, flow_cap=flow_cap)
    return r | dict(sg=sg, store=st)


def solve_length(case, flow_cap=None):
    """Pipe length for exactly 8 h, or None if 2 km is not enough."""
    sg = cc.SteamGenerator.size(M_STEAM, case[1] * 1e5)
    ideal = g10.rate(g10.theta(0.075, 0.30, case[0]), T0)["m_per_kW"] * sg.Q / 1e3
    f = lambda L: run(*case, L, flow_cap=flow_cap)["t_end"] / 3600.0 - HOURS
    lo, hi = 0.6 * ideal, ideal
    while f(hi) < 0:
        lo, hi = hi, 1.4 * hi
        if hi > 2000:
            return dict(case=case, ideal_m=ideal, L_m=None)
    for _ in range(12):                                      # end time is slightly stepped, so bisect
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
        if hi / lo < 1.002:
            break
    r = run(*case, hi, hours=HOURS, flow_cap=flow_cap)
    longer = run(*case, hi, flow_cap=flow_cap)
    rows, sg = r["rows"], r["sg"]
    a = lambda k: np.array([x[k] for x in rows])
    left = r["store"].heat_left(T0)
    cap = r["store"].c.C.sum() * hi * (T0 - 200.0)
    G = max(a("m_store")) / r["store"].n / (pi * 0.016 ** 2 / 4)
    return dict(case=case, flow_cap=flow_cap, ideal_m=ideal, L_m=hi, ratio=hi / ideal, passes=hi / case[3], sand_m3=hi * pi * (0.075 ** 2 - 0.010 ** 2),
                reason=longer["reason"], fan_share_mean=float(a("fan_W").mean() / sg.Q), fan_share_end=float(a("fan_W")[-1] / sg.Q),
                flow_start=float(a("m_store")[0]), flow_end=float(a("m_store")[-1]), loop_flow_start=float(a("m_loop")[0]),
                dp_end_bar=float(a("dp")[-1] / 1e5), T_fan_max=float(a("T_return").max()), T_hot_end=float(a("T_hot")[-1]),
                T_out_start=float(a("T_store_out")[0]), hours_bypass=float(a("bypass").sum() * r["store"].dt / 3600),
                pipe_min_end=float(a("Tp_min")[-1]), Re_end=float(G * 0.016 / cc.air(200 + cc.K0)[0]),
                share_of_usable=left / cap, closure=float(left / (sg.Q * len(rows) * r["store"].dt) - 1.0),
                trace=[{k: float(x[k]) for k in ("t", "m_store", "m_loop", "T_store_out", "T_return", "fan_W")} for x in rows[::4] + rows[-1:]])


def verification():
    out = {}
    # V2: fixed flow and film against the Gate 8 marching model
    st = cc.Store(cell(Nr=120, grade_r=1.03), T0, 60.0, 6.0, 6.0, nz=40, d_i=0.020)
    m, h, E = 0.004, 60.0, 0.0
    for _ in range(480):
        To, q, _ = st.march(m, CP, 160.0, 1e6, h=h)
        st.commit(q)
        E += q.sum() * 6.0 / 40 * 60.0
    ref = coupled.discharge(h, m * CP, 160.0, 0.30, g10.RHOC, 0.010, 0.075, 6.0, T0, 8 * 3600.0, 60.0)
    out["V2"] = 100 * (E / ref["E"][-1] - 1)
    # V3: very high flow, fixed heat rate: every segment gives the same heat, pipe surface as in Gate 10
    v3 = []
    for f in ("none", "8 radial"):
        st = cc.Store(cell(f), T0, 300.0, 6.0, 6.0, nz=2)
        for _ in range(96):
            st.commit(np.full(2, 100.0))
        v3.append(100 * ((T0 - st.Tp[0]) / 100.0 / g10.theta(0.075, 0.30, f)["at"][8] - 1))
    out["V3"] = max(v3, key=abs)
    # V4: duty against UA x LMTD at design and off design
    v4 = []
    for p in (5e5, 10e5):
        sg = cc.SteamGenerator.size(M_STEAM, p)
        for c in (0.7, 1.0, 1.6):
            C = c * sg.C_design
            Th, Tr, Tp = sg.required(C)
            s, Qv, Qe = c ** 0.6, C * (Th - Tp), C * (Tp - Tr)
            Two = sg.T_feed + Qe / (sg.Q_econ / (sg.T_sat - sg.T_feed))
            v4.append(Qv / (sg.UA_evap * s * (Th - Tp) / log((Th - sg.T_sat) / (Tp - sg.T_sat))) - 1)
            if Two < sg.T_sat - 1e-6 or c == 1.0:
                d1, d2 = Tp - Two, Tr - sg.T_feed
                v4.append(Qe / (sg.UA_econ * s * (d1 - d2) / log(d1 / d2)) - 1)
            v4.append((Qv + Qe) / sg.Q - 1)
    out["V4"] = max(v4, key=abs)
    # V5: isothermal compressible flow, p1^2 - p2^2 = G^2 R T (f L / d + 2 ln(p1/p2))
    st = cc.Store(cell(), 250.0, 300.0, 6.0, 6.0, nz=20)
    m5, p1, Tk, d = 0.012, 5e5, 250.0 + cc.K0, 0.016
    p2m = st.march(m5, CP, 250.0, p1)[2]
    G = m5 / (pi * d ** 2 / 4)
    fr, p2 = float(pipe.friction_straight(G * d / cc.air(Tk)[0])), p1
    for _ in range(100):
        p2 = np.sqrt(p1 ** 2 - G ** 2 * pipe.R_AIR * Tk * (fr * 6.0 / d + 2 * np.log(p1 / p2)))
    out["V5"], out["V5_drop_pct_of_p"] = 100 * ((p1 - p2m) / (p1 - p2) - 1), 100 * (p1 - p2) / p1
    return {k: float(v) for k, v in out.items()}


def convergence(job):
    case, L, kw = job
    return run(*case, L, **kw)["t_end"]


def screening():
    sig = {p: cc.hoop_stress((p - 1.0) * 1e5, 0.020, 0.002) for p in (1.0, 5.0, 10.0, 20.0)}
    Ts = np.arange(600, 1001)
    allow = np.array([cc.allowable_stress(t) for t in Ts])
    out = {"hoop_MPa": sig, "allowable_MPa": {t: cc.allowable_stress(t) for t in (600, 800, 1000)},
           "max_wall_C": {p: int(Ts[allow >= s].max()) for p, s in sig.items()},
           "max_gauge_bar": {t: 10 * cc.allowable_stress(t) * 2 * 0.002 / 0.018 for t in (600, 800, 1000)}}
    out["steam_generator"] = {}
    for p in (5.0, 10.0):
        PS = 1.1 * (p - 1.0)
        out["steam_generator"][p] = dict(PS_barg=PS, max_litres={"Art. 4(3)": 2.0, "I": 50 / PS, "II": 200 / PS, "III": min(1000.0, 3000 / PS)},
                                         category_50_L=cc.ped_table5(PS, 50.0))
    return out


def headers(rows):
    """Hot header sized for 20 m/s (assumed) at the largest store flow; PS is loop gauge pressure plus 10 %."""
    out = []
    for r in rows:
        if r["L_m"] is None:
            continue
        p, PS = r["case"][2], 1.1 * (r["case"][2] - 1.0)
        need = max((x["m_store"] * pipe.R_AIR * (x["T_store_out"] + cc.K0) / (p * 1e5)) for x in r["trace"])
        D = 1e3 * (4 * need / 20.0 / pi) ** 0.5
        DN = next((d for d in (25, 32, 40, 50, 65, 80, 100, 125, 150, 200, 250, 300, 350, 400, 500, 600, 800, 1000) if d >= D), None)
        out.append(dict(case=r["case"], bore_mm=D, DN=DN, PS_barg=PS, category=cc.ped_table7(PS, DN, 600.0) if DN else None))
    return out


def main():
    cc.air(500.0)
    with ProcessPoolExecutor(4) as ex:
        rows = list(ex.map(solve_length, CASES))
        added = list(ex.map(solve_length, *zip(*ADDED)))
        ver = verification()
        fine = (dict(), dict(Nr=80, Nt=16, grade_r=1.03, grade_t=1.12), dict(nz=40), dict(dt=150.0))
        t = list(ex.map(convergence, [(c, r["L_m"], k) for c, r in zip(REFERENCE, rows) for k in fine]))
    v6 = [100 * (t[4 * i + j] / t[4 * i] - 1) for i in range(2) for j in (1, 2, 3)]
    ref, scr = rows[:2], screening()
    ok = lambda v, l: dict(value=float(v), limit=l, passed=bool(v <= l))
    crit = {
        "V1 energy balance": ok(max(abs(r["closure"]) for r in rows if r["L_m"]), 1e-6),
        "V2 against Gate 8 model": ok(abs(ver["V2"]), 0.5),
        "V3 against Gate 10": ok(abs(ver["V3"]), 0.5),
        "V4 exchanger duty": ok(abs(ver["V4"]), 1e-9),
        "V5 pressure drop": ok(abs(ver["V5"]), 1.0),
        "V6 convergence": ok(max(map(abs, v6)), 1.0),
        "D1 pipe length": ok(max(abs(100 * (r["ratio"] - 1)) for r in ref), 25.0),
        "D2 fan share": ok(max(100 * r["fan_share_mean"] for r in ref), 5.0),
        "D3 fan temperature": ok(max(r["T_fan_max"] for r in ref), 350.0),
        "D4 wall stress": ok(scr["hoop_MPa"][10.0], scr["allowable_MPa"][600]),
    }
    ex_ = {}
    for p in (5.0, 10.0):
        s = cc.SteamGenerator.size(M_STEAM, p * 1e5)
        UA = s.UA_evap + s.UA_econ
        ex_[p] = dict(Q_kW=s.Q / 1e3, T_sat_C=s.T_sat, air_kg_s=s.C_design / CP, T_return_C=s.required(s.C_design)[1], UA_evap=s.UA_evap,
                      UA_econ=s.UA_econ, area_m2_U30=UA / 30, area_m2_U100=UA / 100)
    return dict(criteria=crit, verification=ver, convergence_pct=v6, cp_air=CP, steam_generator_size=ex_, cases=rows, added_after_first_run=added, screening=scr, headers=headers(rows + added))


if __name__ == "__main__":
    r = main()
    (ROOT / "results" / "gate11.json").write_text(json.dumps(r, indent=1) + "\n")
    for k, v in r["criteria"].items():
        print(k, v)
    print(r["verification"], r["convergence_pct"], r["cp_air"])
    print(r["steam_generator_size"])
    for x in r["cases"][:2] + r["added_after_first_run"]:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in x.items() if k != "trace"})
    print(r["screening"])
    for x in r["headers"][-5:]:
        print(x)
