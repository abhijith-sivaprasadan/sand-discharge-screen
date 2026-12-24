"""Gate 2 driver: 1-D packed-bed model vs DLR/RWTH measurements (see gates/GATE2_SPEC.md).

Usage: SDS_DLR_DIR=/path/to/dlr_raw python run_gate2.py
Writes results/gate2.json and results/gate2_*.png.  No input is tuned: nominal = spec midpoints,
ensemble = 200 uniform draws (seed 2) from the spec ranges.
"""
from __future__ import annotations

import json
import os
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from sdscreen import bed1d, dlr  # noqa: E402
from sdscreen.bed1d import Bed  # noqa: E402

DT = 5.0
GRID = 30.0
NDRAW, SEED = 200, 2
HEIGHTS = (0.025, 0.048, 0.075, 0.098)
RANGES = {  # name: (lo, hi, nominal)
    "eps": (0.352, 0.402, 0.377), "dp": (2.06e-3, 2.20e-3, 2.130e-3), "rho_p": (3300.0, 3900.0, 3600.0),
    "cp_mult": (0.90, 1.10, 1.0), "k_eff": (0.5, 3.0, 1.75), "h_mult": (0.7, 1.3, 1.0),
    "U_w": (0.0, 10.0, 5.0), "t_w": (0.0, 6e-3, 3e-3), "rho_N": (1.204, 1.293, 1.2485),
    "D": (0.190, 0.220, 0.205),
}
INLET_CORE = ["TR302-00", "TR302-350", "TR302-351", "TR302-352", "TR302-353",
              "TR302-701", "TR302-702", "TR302-703"]


def draws():
    rng = np.random.default_rng(SEED)
    names = list(RANGES)
    u = rng.random((NDRAW, len(names)))
    out = []
    for row in u:
        out.append({n: RANGES[n][0] + r * (RANGES[n][1] - RANGES[n][0]) for n, r in zip(names, row)})
    return out


def nominal():
    return {n: v[2] for n, v in RANGES.items()}


def fill_nan(t, y):
    ok = ~np.isnan(y)
    return np.interp(t, t[ok], y[ok])


def build_inputs(name, root):
    df = dlr.load_run(name, root)
    fl = dlr.flag_run(df)
    ev = dlr.events(df)
    t_stop = min(ev["t_off"] + 120.0, ev["t_end"])
    tm = df[dlr.TIME].values
    # inlet gas temperature: mean of inner inlet channels on a 5 s grid
    cols = []
    for c in INLET_CORE:
        tg, v = dlr.to_grid(tm, df[c].values, fl[c], DT, t_stop)
        cols.append(v)
    M = np.vstack(cols)
    with np.errstate(all="ignore"):
        tin = np.nanmean(M, axis=0)
    tg = tg  # centres
    tin = fill_nan(tg, tin)
    # flow
    _, q = dlr.to_grid(tm, df["FRC101"].values, None, DT, t_stop)
    q = fill_nan(tg, q)
    t_end_steps = (np.arange(int(t_stop * 60.0 / DT)) + 1) * DT / 60.0
    Tin = np.interp(t_end_steps, tg, tin) + 273.15
    Q = np.interp(t_end_steps, tg, q)
    # initial / ambient temperature: all in-bed channels, first 60 s, unflagged
    vals = []
    for L in (1, 2, 3, 4):
        for c in dlr.LEVELS[L][1]:
            m = (tm < 1.0) & (~fl[c])
            vals.append(df[c].values[m])
    T0 = float(np.mean(np.concatenate(vals))) + 273.15
    return {"df": df, "flags": fl, "events": ev, "t_stop": t_stop, "Tin": Tin, "Q": np.maximum(Q, 0.0),
            "T0": T0, "t_steps": t_end_steps}


def run_member(inp, p, N=200, dt=DT):
    b = Bed(N=N, dt=dt, eps=p["eps"], dp=p["dp"], rho_p=p["rho_p"], cp_mult=p["cp_mult"], k_eff=p["k_eff"],
            h_mult=p["h_mult"], U_w=p["U_w"], t_w=p["t_w"], rho_N=p["rho_N"], D=p["D"])
    Tin, Q = inp["Tin"], inp["Q"]
    if dt != DT:  # finer step: interpolate the 5 s inputs
        k = int(round(DT / dt))
        tt = inp["t_steps"] * 60.0
        t_new = (np.arange(len(Tin) * k) + 1) * dt
        Tin = np.interp(t_new, tt, Tin)
        Q = np.interp(t_new, tt, Q)
    r = bed1d.simulate(b, Tin, b.mass_flux(Q), inp["T0"], inp["T0"], HEIGHTS)
    return r, b


def block_mean(x, k):  # x: [n, ...] -> mean over blocks of k steps
    n = (x.shape[0] // k) * k
    return x[:n].reshape(n // k, k, *x.shape[1:]).mean(axis=1)


def model_levels(r, dt):
    k = int(round(GRID / dt))
    Tg = block_mean(r["Tg"] - 273.15, k)
    Ts = block_mean(r["Ts"] - 273.15, k)
    return 0.5 * (Tg + Ts), Tg, Ts


def t50(t, y, t_from, pre, post, rising):
    mid = 0.5 * (pre + post)
    s = (t >= t_from) & ~np.isnan(y)
    tt, yy = t[s], y[s]
    hit = np.where(yy >= mid)[0] if rising else np.where(yy <= mid)[0]
    if len(hit) == 0:
        return np.nan
    j = hit[0]
    if j == 0:
        return float(tt[0])
    y0, y1 = yy[j - 1], yy[j]
    return float(tt[j - 1] + (mid - y0) / (y1 - y0) * (tt[j] - tt[j - 1])) if y1 != y0 else float(tt[j])


def evaluate_run(inp, lev_nom, lo, hi, tgrid):
    """Per-level metrics M1-M3 (and M2 if an ensemble envelope lo/hi is given) for one run."""
    ev = inp["events"]
    w = (tgrid >= ev["t_on"]) & (tgrid <= inp["t_stop"])
    out = {}
    for L in (1, 2, 3, 4):
        tm_, meas, nch = dlr.level_signal(inp["df"], inp["flags"], L, step_s=GRID)
        n = min(len(tm_), len(tgrid))
        tm_, meas = tm_[:n], meas[:n]
        ww = w[:n] & ~np.isnan(meas)
        mod = lev_nom[:n, L - 1]
        rmse = float(np.sqrt(np.mean((mod[ww] - meas[ww]) ** 2)))
        bias = float(np.mean(mod[ww] - meas[ww]))
        cov = (float(np.mean((meas[ww] >= lo[:n, L - 1][ww]) & (meas[ww] <= hi[:n, L - 1][ww])))
               if lo is not None else float("nan"))
        plat_m = float(np.nanmean(meas[(tm_ >= ev["t_off"] - 10) & (tm_ <= ev["t_off"])]))
        plat_s = float(np.nanmean(mod[(tm_ >= ev["t_off"] - 10) & (tm_ <= ev["t_off"])]))
        first = tm_ >= ev["t_on"]
        pre_m = float(np.nanmean(meas[first][:2])); pre_s = float(np.nanmean(mod[first][:2]))
        last = (tm_ > inp["t_stop"] - 10) & (tm_ <= inp["t_stop"])
        post_m = float(np.nanmean(meas[last])); post_s = float(np.nanmean(mod[last]))
        h_m = t50(tm_, meas, ev["t_on"], pre_m, plat_m, True)
        h_s = t50(tm_, mod, ev["t_on"], pre_s, plat_s, True)
        c_m = t50(tm_, meas, ev["t_off"], plat_m, post_m, False)
        c_s = t50(tm_, mod, ev["t_off"], plat_s, post_s, False)
        fronts = {}
        for lab, tm50, ts50, t_ev in (("heat", h_m, h_s, ev["t_on"]), ("cool", c_m, c_s, ev["t_off"])):
            err = ts50 - tm50
            allowed = max(2.0, 0.10 * (tm50 - t_ev)) if not np.isnan(tm50) else np.nan
            fronts[lab] = {"t50_meas": tm50, "t50_model": ts50, "err_min": err, "allowed_min": allowed,
                           "ok": bool(abs(err) <= allowed) if not (np.isnan(err) or np.isnan(allowed)) else False}
        out[L] = {"rmse_K": rmse, "bias_K": bias, "band_coverage": cov, "plateau_meas_C": plat_m,
                  "plateau_model_C": plat_s, "n_cells": int(ww.sum()), "fronts": fronts}
    return out


def main(root=None):
    root = root or dlr.data_dir()
    D = draws()
    nom = nominal()
    res = {"settings": {"N": 200, "dt_s": DT, "n_draws": NDRAW, "seed": SEED, "grid_s": GRID, "ranges": RANGES},
           "pairs": {}, "numerics": {}}
    curves = {}
    for name in dlr.RUNS:
        inp = build_inputs(name, root)
        ev = inp["events"]
        r_nom, _ = run_member(inp, nom)
        lev_nom, tg_nom, ts_nom = model_levels(r_nom, DT)
        ens = np.stack([model_levels(run_member(inp, p)[0], DT)[0] for p in D])  # [draw, t, level]
        tgrid = (np.arange(lev_nom.shape[0]) + 0.5) * GRID / 60.0
        lo, hi = ens.min(axis=0), ens.max(axis=0)
        w = (tgrid >= ev["t_on"]) & (tgrid <= inp["t_stop"])
        curves[name] = {"t": tgrid, "nom": lev_nom, "lo": lo, "hi": hi, "tg": tg_nom, "ts": ts_nom}
        for L, v in evaluate_run(inp, lev_nom, lo, hi, tgrid).items():
            res["pairs"][f"{name}|L{L}"] = v
        # diagnostics: outer channels vs core model (radial loss), saved as measured plateaus
        diag = {}
        for L in (1, 2, 3, 4):
            for lab, which in (("core_abc", "abc"), ("outer_d", "d"), ("outer_e", "e")):
                tm_, m_, _ = dlr.level_signal(inp["df"], inp["flags"], L, which=which, step_s=GRID, min_valid=1)
                sel = (tm_ >= ev["t_off"] - 10) & (tm_ <= ev["t_off"])
                diag[f"L{L}_{lab}_plateau_C"] = float(np.nanmean(m_[sel]))
        res["pairs"][f"{name}|diag"] = diag
        print(name, "done", flush=True)

    # criteria A, B
    keys = [k for k in res["pairs"] if not k.endswith("diag")]
    nA = sum(res["pairs"][k]["band_coverage"] >= 0.80 for k in keys)
    minA = min(res["pairs"][k]["band_coverage"] for k in keys)
    nB1 = sum(res["pairs"][k]["rmse_K"] <= 25.0 for k in keys)
    maxB1 = max(res["pairs"][k]["rmse_K"] for k in keys)
    fr = [res["pairs"][k]["fronts"][f] for k in keys for f in ("heat", "cool")]
    nB3 = sum(x["ok"] for x in fr)
    crit = {
        "A": {"pairs_cov_ge_0.80": int(nA), "of": len(keys), "min_cov": float(minA),
              "pass": bool(nA >= 29 and minA >= 0.50)},
        "B": {"pairs_rmse_le_25K": int(nB1), "max_rmse_K": float(maxB1), "fronts_ok": int(nB3), "fronts": len(fr),
              "pass": bool(nB1 >= 29 and maxB1 <= 50.0 and nB3 >= 58)},
    }
    # criterion C: grid / time-step change on runs 1 and 6, nominal case
    chg = {}
    for name in ("1_LowFlowTest1", "6_HighFlowTest1"):
        inp = build_inputs(name, root)
        a, _ = run_member(inp, nom, 200, DT)
        b, _ = run_member(inp, nom, 400, DT / 2)
        la = model_levels(a, DT)[0]
        lb = model_levels(b, DT / 2)[0]
        n = min(len(la), len(lb))
        chg[name] = float(np.sqrt(np.mean((la[:n] - lb[:n]) ** 2)))
    crit["C_grid_dt_rms_change_K"] = {**chg, "pass": bool(max(chg.values()) < 2.0)}
    res["criteria"] = crit
    res["_notes"] = ("Criteria D (analytic) and E (implementation) are evaluated by tests/test_bed1d.py; "
                     "see results/gate2_tests.txt.")
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    (out / "gate2.json").write_text(json.dumps(res, indent=1, default=float))
    np.savez_compressed(out / "gate2_curves.npz", **{f"{n}__{k}": v for n, c in curves.items() for k, v in c.items()})
    return res, curves


if __name__ == "__main__":
    r, _ = main(os.environ.get("SDS_DLR_DIR"))
    print(json.dumps(r["criteria"], indent=1))
