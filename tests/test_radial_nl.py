"""Gate 7 tests (gates/GATE7_SPEC.md)."""
import itertools, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sdscreen import radial, radial_nl as NL  # noqa: E402

FULL = NL.Props()
MATRIX = list(itertools.product(["c030", "c065", "lin"], ["c1062", "lin"], [False, True]))


def mk(k, cp, lat):
    kw = dict(latent=lat)
    kw.update({"c030": dict(k_mode="const", k_const=0.30), "c065": dict(k_mode="const", k_const=0.65), "lin": dict(k_mode="linear")}[k])
    kw.update({"c1062": dict(cp_mode="const", cp_const=1062.0), "lin": dict(cp_mode="linear")}[cp])
    return NL.Props(**kw)


def test_G7A_constant_property_recovery():
    p = NL.Props(rho_b=1500.0, k_mode="const", k_const=0.5, cp_mode="const", cp_const=1000.0, latent=False)
    a = NL.simulate(p, N=200)
    b = radial.simulate(0.5, Rc=0.0, N=200, stop_fraction=0.5, dt=a["dt"])
    rel = abs(a["t_stop"] / b["t_stop"] - 1)
    tt = np.linspace(0.05, 1.0, 20) * b["t_stop"]
    d = np.max(np.abs(np.interp(tt, a["t"], a["E"] / a["Etot"]) - np.interp(tt, b["t"], b["E"] / b["Etot"])))
    print(f"G7A t50 NL {a['t_stop']:.2f} s vs radial {b['t_stop']:.2f} s ({100*rel:.4f} %), max curve diff {d:.2e}")
    assert rel <= 1e-3 and d <= 2e-3


def test_G7B_closure_full_model():
    r = NL.simulate(FULL, N=200, stop_fraction=0.95)
    print(f"G7B closure {r['closure'] / r['Etot']:.3e} (relative), newton max {r['newton_max']}")
    assert abs(r["closure"]) / r["Etot"] <= 1e-9


def test_G7C_convergence_full_model():
    base = NL.simulate(FULL, N=200)["t_stop"]
    fineN = NL.simulate(FULL, N=400)["t_stop"]
    fineT = NL.simulate(FULL, N=200, dt_factor=2.5e-4)["t_stop"]
    print(f"G7C t50 N200 {base:.1f} s, N400 {fineN:.1f} s ({100*(fineN/base-1):.3f} %), dt/2 {fineT:.1f} s ({100*(fineT/base-1):.3f} %)")
    assert abs(fineN / base - 1) <= 0.01 and abs(fineT / base - 1) <= 0.01


def test_G7D_latent_heat_step():
    on, off = NL.Props(latent=True), NL.Props(latent=False)
    step = (on.Hv(583.0) - on.Hv(563.0)) - (off.Hv(583.0) - off.Hv(563.0))
    ref = on.rho_b * 10.7e3
    print(f"G7D latent step {step:.1f} J/m3 vs rho_b*10.7 J/g {ref:.1f} J/m3 ({100*(step/ref-1):.4f} %)")
    assert abs(step / ref - 1) <= 0.01


def test_G7E_property_sanity():
    T = np.linspace(20, 700, 6801)
    for lat in (False, True):
        H = NL.Props(latent=lat).Hv(T)
        assert np.all(np.diff(H) > 0)
    assert np.all(FULL.k(T) > 0)


def test_G7_report_matrix_and_spacing():
    out = {}
    for k, cp, lat in MATRIX:
        r = NL.simulate(mk(k, cp, lat), N=200)
        out[f"{k}|{cp}|{'latent' if lat else 'nolatent'}"] = r["t_stop"] / 3600
    for key, v in out.items():
        print(f"matrix {key}: t50 {v:.3f} h")
    vals = np.array(list(out.values()))
    print(f"matrix range {vals.min():.3f}-{vals.max():.3f} h, ratio {vals.max()/vals.min():.3f}")
    d = {}
    for kk in ("c030", "c065", "lin"):
        for cp in ("c1062", "lin"):
            d[f"{kk}|{cp}"] = 100 * (out[f"{kk}|{cp}|latent"] / out[f"{kk}|{cp}|nolatent"] - 1)
    print("latent effect on t50 [%]:", {k: round(v, 3) for k, v in d.items()})
    sp = {}
    for Rm in (0.060, 0.080, 0.100, 0.130):
        r = NL.simulate(FULL, N=200, R=Rm)
        sp[Rm] = (r["t_stop"] / 3600, 0.5 * r["Etot"] / r["t_stop"])
        print(f"spacing R {Rm*1000:.0f} mm: t50 {sp[Rm][0]:.3f} h, power over first half {sp[Rm][1]:.1f} W per m of tube, stored per m {r['Etot']/3.6e6:.3f} kWh")
    # The recorded result is checked, not rewritten, so running the tests leaves the repository unchanged.
    ref = json.loads((Path(__file__).resolve().parents[1] / "results" / "gate7_matrix.json").read_text())
    for key, v in out.items():
        assert abs(v / ref["matrix_t50_h"][key] - 1) <= 1e-6, key
    for Rm, (t50, power) in sp.items():
        assert np.allclose((t50, power), ref["spacing"][str(Rm)], rtol=1e-6)
