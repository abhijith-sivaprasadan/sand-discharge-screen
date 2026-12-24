"""Gate 6 cross-check (gates/GATE6_SPEC.md): tools A (FV), B (analytic), C (FEM)."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sdscreen import radial, crosscheck as X  # noqa: E402

CASES = [("k0.5_Rc0", 0.5, 0.0), ("k0.5_Rc6.8e-4", 0.5, 6.8e-4)]


def t50_of(t, f):
    j = np.searchsorted(f, 0.5)
    return float(np.interp(0.5, f[j - 1:j + 1], t[j - 1:j + 1]))


def run_all():
    res = {}
    for name, k, Rc in CASES:
        A = radial.simulate(k, Rc=Rc, N=400, stop_fraction=0.95)
        fA = A["E"] / A["Etot"]; tA = A["t"]
        tA50 = t50_of(tA, fA)
        tg = np.concatenate([[0.0], np.linspace(0.05, 1.0, 20) * tA50])
        out = {"t50_A": tA50, "tgrid": tg.tolist(), "A": np.interp(tg, tA, fA).tolist()}
        tC, fC = X.fem_fraction(k, Rc, tg)
        out["C"] = fC.tolist()
        # t50 of C on a fine grid
        tf = np.linspace(0, 2 * tA50, 81)
        tC2, fC2 = X.fem_fraction(k, Rc, tf)
        out["t50_C"] = t50_of(tC2, fC2)
        if Rc == 0:
            fB, nm = X.analytic_fraction(k, tg)
            out["B"] = fB.tolist(); out["nmodes"] = int(nm)
            tf2 = np.linspace(0.5 * tA50, 1.5 * tA50, 4001)
            fb2, _ = X.analytic_fraction(k, tf2)
            out["t50_B"] = t50_of(tf2, fb2)
        res[name] = out
    return res


def report(res):
    lines = []
    for name, o in res.items():
        tA = o["t50_A"]
        line = f"{name}: t50_A {tA/3600:.4f} h; C {o['t50_C']/3600:.4f} h ({100*(o['t50_C']/tA-1):+.3f} %)"
        if "t50_B" in o:
            line += f"; B {o['t50_B']/3600:.4f} h ({100*(o['t50_B']/tA-1):+.3f} %), modes {o['nmodes']}"
        lines.append(line)
        A, C = np.array(o["A"][1:]), np.array(o["C"][1:])
        lines.append(f"   max|A-C| over 0.05-1.0 t50: {np.max(np.abs(A-C)):.5f}")
        if "B" in o:
            B = np.array(o["B"][1:])
            lines.append(f"   max|A-B| {np.max(np.abs(A-B)):.5f}; max|C-B| {np.max(np.abs(C-B)):.5f}")
    return "\n".join(lines)


def test_gate6():
    res = run_all()
    print(report(res))
    for name, o in res.items():
        tA = o["t50_A"]
        assert abs(o["t50_C"] / tA - 1) <= 0.01                                  # X1
        assert np.max(np.abs(np.array(o["A"][1:]) - np.array(o["C"][1:]))) <= 0.01   # X2
        if "B" in o:
            assert abs(o["t50_B"] / tA - 1) <= 0.005                              # X3
            assert np.max(np.abs(np.array(o["C"][1:]) - np.array(o["B"][1:]))) <= 0.01


def test_gate6_external_tools():
    """X1 and X2 for MATLAB pdepe and OpenModelica, from the exported curves in crosscheck/."""
    d = np.genfromtxt(Path(__file__).resolve().parents[1] / "crosscheck" / "external_curves.csv",
                      delimiter=",", names=True, dtype=None, encoding="utf8")
    seen = set()
    for _, k, Rc in CASES:
        A = radial.simulate(k, Rc=Rc, N=400, stop_fraction=0.7)
        fA = A["E"] / A["Etot"]
        tA = t50_of(A["t"], fA)
        tg = np.linspace(0.05, 1.0, 20) * tA
        for tool in np.unique(d["tool"]):
            x = d[(d["tool"] == tool) & np.isclose(d["Rc"], Rc)]
            tX = t50_of(x["t_s"], x["fraction"])
            diff = np.max(np.abs(np.interp(tg, x["t_s"], x["fraction"]) - np.interp(tg, A["t"], fA)))
            print(f"{tool} Rc={Rc}: t50 {tX/3600:.4f} h ({100*(tX/tA-1):+.3f} %), max curve difference {diff:.5f}")
            assert abs(tX / tA - 1) <= 0.01 and diff <= 0.01
            seen.add((str(tool), Rc))
    assert len(seen) == 4
