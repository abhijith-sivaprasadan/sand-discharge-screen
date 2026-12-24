"""Pre-registered calibrated variant of Gate 2 (gates/GATE2_SPEC.md, "Rules for reporting").

Fit ONLY U_w and the h multiplier to runs 1 and 2 (levels 1-4, minimising RMSE of the nominal
case), keep every other input at its nominal value, then evaluate on the held-out runs 3-9 with
the same M1-M3 definitions.  Labelled "calibrated, not validation of the nominal model".
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import run_gate2 as g  # noqa: E402
from sdscreen import dlr  # noqa: E402

CAL_RUNS = ["1_LowFlowTest1", "2_LowFlowTest2"]


def main(root=None):
    root = root or dlr.data_dir()
    inputs = {n: g.build_inputs(n, root) for n in dlr.RUNS}
    nom = g.nominal()

    def levels(name, p):
        r, _ = g.run_member(inputs[name], p)
        lev = g.model_levels(r, g.DT)[0]
        return lev, (np.arange(lev.shape[0]) + 0.5) * g.GRID / 60.0

    def objective(x):
        p = dict(nom, U_w=float(np.clip(x[0], 0.0, 10.0)), h_mult=float(np.clip(x[1], 0.7, 1.3)))
        sse, n = 0.0, 0
        for name in CAL_RUNS:
            lev, tgrid = levels(name, p)
            m = g.evaluate_run(inputs[name], lev, None, None, tgrid)
            for L in (1, 2, 3, 4):
                sse += m[L]["rmse_K"] ** 2
                n += 1
        return float(np.sqrt(sse / n))

    x0 = np.array([nom["U_w"], nom["h_mult"]])
    f0 = objective(x0)
    sol = minimize(objective, x0, method="Nelder-Mead", options={"xatol": 0.02, "fatol": 0.02, "maxiter": 120})
    p_cal = dict(nom, U_w=float(np.clip(sol.x[0], 0.0, 10.0)), h_mult=float(np.clip(sol.x[1], 0.7, 1.3)))
    out = {"fit": {"runs": CAL_RUNS, "U_w": p_cal["U_w"], "h_mult": p_cal["h_mult"],
                   "rmse_before_K": f0, "rmse_after_K": float(sol.fun), "n_eval": int(sol.nfev)},
           "pairs": {}}
    for name in dlr.RUNS:
        lev, tgrid = levels(name, p_cal)
        for L, v in g.evaluate_run(inputs[name], lev, None, None, tgrid).items():
            v["role"] = "calibration" if name in CAL_RUNS else "held-out"
            out["pairs"][f"{name}|L{L}"] = v
    ho = [v for v in out["pairs"].values() if v["role"] == "held-out"]
    fr = [f for v in ho for f in v["fronts"].values()]
    out["held_out_summary"] = {
        "pairs": len(ho), "pairs_rmse_le_25K": int(sum(v["rmse_K"] <= 25.0 for v in ho)),
        "max_rmse_K": float(max(v["rmse_K"] for v in ho)),
        "mean_bias_K": float(np.mean([v["bias_K"] for v in ho])),
        "fronts": len(fr), "fronts_ok": int(sum(f["ok"] for f in fr)),
    }
    (ROOT / "results" / "gate2_calibrated.json").write_text(json.dumps(out, indent=1, default=float))
    return out


if __name__ == "__main__":
    r = main(os.environ.get("SDS_DLR_DIR"))
    print(json.dumps({k: r[k] for k in ("fit", "held_out_summary")}, indent=1))
