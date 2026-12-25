"""Gate 14 (gates/GATE14_SPEC.md): recomputes each criterion from the recorded fits.  The fits themselves take minutes: run_gate14.py."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_gate14 as g  # noqa: E402

REC = json.loads((ROOT / "results" / "gate14.json").read_text())
SAND = g.G9 | REC["sand"]
FIN = REC["fins"]["joint + place"]


def held_out(case, like):
    return g.rms(g.compare(case, SAND | dict(Rj=FIN["Rj"], place=FIN["place"][like]))[0])


CHECKS = {
    "V1 energy balance": lambda: max(abs(g.compare(c, SAND)[2]) for c in g.g9.CASES),
    "V2 same as Gate 9": g.same_as_gate9,
    "V3 grid and step": lambda: max(g.grid_check(c, SAND | dict(Rj=FIN["Rj"]))["worst_K"] for c in ("plain", "10 annular", "8 radial")),
    "V4 made-up data": lambda: abs(g.synthetic(0)["a_error_pct"]),
    "P1 plain pipe": lambda: g.rms(g.compare("plain", SAND)[0]),
    "P2 held out 20 annular": lambda: held_out("20 annular", "10 annular"),
    "P2 held out 8 radial": lambda: held_out("8 radial", "4 radial"),
}


@pytest.mark.parametrize("name", list(CHECKS))
def test_G14(name):
    assert CHECKS[name]() <= REC["criteria"][name]["limit"]


def test_recorded_failures_reproduce():
    for case, like in (("20 annular", "10 annular"), ("8 radial", "4 radial")):
        assert held_out(case, like) == pytest.approx(FIN["held_out"][case]["rms"], rel=1e-3)


def test_only_ratios_matter():
    """Scaling k, heat capacity, loss, film and 1/contact together must not change any temperature."""
    import numpy as np
    s, th = 1.4, SAND | dict(Rc=0.02)
    a = g.compare("plain", th)[0]
    film = g.g9.H_CHARGE, g.g9.H_DISCHARGE
    side, end = g.g9.U_SIDE, g.g9.U_END
    try:
        g.g9.H_CHARGE, g.g9.H_DISCHARGE = film[0] * s, film[1] * s
        b = g.compare("plain", th | dict(k=th["k"] * s, rho_c=th["rho_c"] * s, loss=th["loss"] * s, Rc=th["Rc"] / s))[0]
    finally:
        g.g9.H_CHARGE, g.g9.H_DISCHARGE = film
    assert max(np.abs(x - y).max() for x, y in zip(a, b)) < 1e-6 and (side, end) == (g.g9.U_SIDE, g.g9.U_END)
