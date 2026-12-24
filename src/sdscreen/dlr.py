"""Loading and quality control of the DLR/RWTH shallow packed-bed dataset.

Dataset: "Experimental study of heating and cooling of a shallow packed bed
subjected to air temperatures between 300 and 773 K" (Data in Brief 61 (2025)
111743; Mendeley Data doi 10.17632/3pp86gdvh4.2, as cited by the data paper).
The raw files are NOT redistributed in this repository: set the environment
variable SDS_DLR_DIR to the folder that holds the run folders
(1_LowFlowTest1, ..., 9_HighFlowTest_D50), or place them in data/dlr_raw.
data/DLR_MANIFEST.sha256 lists the files that were used.

QA rules (fixed before any model was compared with these data, see
gates/GATE2_SPEC.md):
  R1  range: bed thermocouples (type N, 273-823 K) valid in [-10, 550] C;
      TR200 (type K, 273-923 K) valid in [-10, 650] C.
  R2  spike: |T - rolling median (31 s, centred)| > 25 K is flagged.
  R3  flags are dilated by +/-2 samples.  Flagged samples are EXCLUDED from
      every metric (never interpolated).
A rolling median leaves a monotone ramp unchanged, so genuine fronts are not
flagged; the largest observed genuine rate of change is about 1.5 K/s.
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd

RUNS = [
    "1_LowFlowTest1", "2_LowFlowTest2", "3_LowFlowTest3", "4_LowFlowTest4",
    "5_LowFlowTest_D50", "6_HighFlowTest1", "7_HighFlowTest2",
    "8_HighFlowTest3", "9_HighFlowTest_D50",
]
TIME = "Time since Start [min]"

# level -> (height above bed inlet in mm, channels ordered a..e = increasing radius)
LEVELS = {
    1: (25, ["TR401-045a", "TR401-090b", "TR401-135c", "TR401-157d", "TR401-180e"]),
    2: (48, ["TR402-225a", "TR402-270b", "TR402-315c", "TR402-337d", "TR402-000e"]),
    3: (75, ["TR403-153a", "TR403-198b", "TR403-243c", "TR403-265d", "TR403-288e"]),
    4: (98, ["TR404-333a", "TR404-018b", "TR404-063c", "TR404-085d", "TR404-108e"]),
    5: (150, ["TR405-081a", "TR405-171c", "TR405-216e"]),  # air outlet, above the bed
}
INLET = [  # 13 thermocouples 15 mm below the bed (centre + rings at r = 35, 70, 95 mm)
    "TR302-00", "TR302-350", "TR302-351", "TR302-352", "TR302-353",
    "TR302-701", "TR302-702", "TR302-703",
    "TR302-950", "TR302-951", "TR302-952", "TR302-953",
]
# NOTE: TR302-700 is listed in the device overview but is absent from MeasurementData.CSV.
WALL = ["TR501a", "TR502a", "TR504a", "TR506a", "TR501b", "TR502b", "TR504b", "TR506b", "TR502c"]
FAULT_MODULE = ["TR402-337d", "TR402-000e", "TR403-153a", "TR403-198b",
                "TR403-243c", "TR403-265d", "TR403-288e"]  # identified in the QA report
CORE = "abc"
HEATER_ON_MA = 4.5  # Heater_AO is 4-20 mA; 4 mA = off


def data_dir(root: str | os.PathLike | None = None) -> Path:
    if root is not None:
        return Path(root)
    env = os.environ.get("SDS_DLR_DIR")
    if env:
        return Path(env)
    return Path(__file__).resolve().parents[2] / "data" / "dlr_raw"


def load_run(name: str, root=None) -> pd.DataFrame:
    p = data_dir(root) / name / "MeasurementData.CSV"
    df = pd.read_csv(p, sep=";", decimal=",", encoding="latin-1")
    df.columns = [c.strip() for c in df.columns]
    return df


def valid_range(ch: str) -> tuple[float, float]:
    return (-10.0, 650.0) if ch == "TR200" else (-10.0, 550.0)


def flag_channel(x: np.ndarray, ch: str, window: int = 31, thresh: float = 25.0,
                 dilate: int = 2) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (flag, range_flag, spike_flag) boolean arrays for one channel."""
    lo, hi = valid_range(ch)
    rng = (x < lo) | (x > hi)
    med = pd.Series(x).rolling(window, center=True, min_periods=1).median().values
    spike = np.abs(x - med) > thresh
    f = rng | spike
    if dilate:
        k = np.ones(2 * dilate + 1)
        f = np.convolve(f.astype(float), k, mode="same") > 0
    return f, rng, spike


def flag_run(df: pd.DataFrame) -> dict[str, np.ndarray]:
    out = {}
    for c in df.columns:
        if c.startswith("TR"):
            out[c] = flag_channel(df[c].values, c)[0]
    return out


def events(df: pd.DataFrame) -> dict[str, float]:
    """Heater on/off and end times in minutes from the Heater_AO signal."""
    t = df[TIME].values
    on = df["Heater_AO"].values > HEATER_ON_MA
    idx = np.where(on)[0]
    return {"t_on": float(t[idx[0]]), "t_off": float(t[idx[-1]]), "t_end": float(t[-1])}


def to_grid(t_min: np.ndarray, x: np.ndarray, flag: np.ndarray | None, step_s: float = 30.0,
            t_end: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Median over blocks of step_s seconds; blocks with no valid sample are NaN."""
    ts = t_min * 60.0
    edges = np.arange(0.0, (t_end * 60.0 if t_end else ts[-1]) + step_s, step_s)
    b = np.digitize(ts, edges) - 1
    s = pd.Series(np.where(flag, np.nan, x) if flag is not None else x)
    g = s.groupby(b).median()
    vals = np.full(len(edges) - 1, np.nan)
    ok = (g.index >= 0) & (g.index < len(vals))
    vals[g.index[ok].astype(int)] = g.values[ok]
    return (edges[:-1] + step_s / 2) / 60.0, vals


def level_signal(df: pd.DataFrame, flags: dict, level: int, which: str = CORE,
                 step_s: float = 30.0, min_valid: int = 2):
    """Mean over the chosen channel letters (flagged samples dropped), 30 s grid.

    A grid cell is valid only if at least `min_valid` channels contribute.
    """
    chans = [c for c in LEVELS[level][1] if c[-1] in which]
    cols = []
    for c in chans:
        tg, v = to_grid(df[TIME].values, df[c].values, flags[c], step_s)
        cols.append(v)
    M = np.vstack(cols)
    n = np.sum(~np.isnan(M), axis=0)
    with np.errstate(all="ignore"):
        m = np.nanmean(M, axis=0)
    m[n < min_valid] = np.nan
    return tg, m, n


def qa_report(root=None) -> dict:
    rep = {}
    for r in RUNS:
        df = load_run(r, root)
        fl = {c: flag_channel(df[c].values, c) for c in df.columns if c.startswith("TR")}
        ev = events(df)
        per = {}
        for c, (f, rng, sp) in fl.items():
            if f.any():
                per[c] = {"flagged_frac": float(f.mean()), "n_range": int(rng.sum()),
                          "n_spike": int(sp.sum()), "max_abs_value": float(np.abs(df[c].values).max())}
        lvl = {}
        flags = {c: v[0] for c, v in fl.items()}
        for L in (1, 2, 3, 4):
            tg, m, n = level_signal(df, flags, L)
            lvl[str(L)] = {"core_valid_frac": float(np.mean(~np.isnan(m))),
                           "min_channels_core": int(np.nanmin(n))}
        rep[r] = {
            "rows": int(len(df)), "duration_min": float(df[TIME].iloc[-1]),
            "median_dt_s": float(np.median(np.diff(df[TIME].values)) * 60.0),
            "events_min": ev,
            "flow_heating_median_Nm3h": float(np.median(df["FRC101"].values[(df[TIME] > ev['t_on'] + 10) & (df[TIME] < ev['t_off'])])),
            "flow_cooling_median_Nm3h": float(np.median(df["FRC101"].values[(df[TIME] > ev['t_off'] + 10) & (df[TIME] < ev['t_off'] + 60)])),
            "flagged_channels": per,
            "core_levels": lvl,
        }
    return rep
