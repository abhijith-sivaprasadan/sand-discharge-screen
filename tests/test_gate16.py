"""Gate 16 (gates/GATE16_SPEC.md): design conclusions under uncertain sand and contact.  R3 failed.  Full run: run_gate16.py."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_gate16 as g  # noqa: E402

REC = json.loads((ROOT / "results" / "gate16.json").read_text())


@pytest.mark.parametrize("name", list(REC["criteria"]))
def test_G16(name):
    assert REC["criteria"][name]["passed"]


def test_G16_checks_and_samples_are_current():
    c = g.checks()
    assert c["V1a"] < 1e-6 and c["V2"] < 1e-6 and c["V4"] < 1.0
    S = g.samples()
    for i in (5, 40, 69, 95):
        rec = REC["rows"][i]
        assert np.isclose(S[i]["k"], rec["k"]) and np.isclose(S[i]["Rc"], rec["Rc"])
        assert np.isclose(g.ideal(S[i], g.FIN)["m_per_kW"], rec[g.FIN]["m_per_kW"], rtol=1e-6)


def test_G16_worst_loop_case_is_current():
    rec = max(REC["deep"], key=lambda d: d["atmospheric"]["L_m"])
    s = {k: rec[k] for k in ("k", "cap", "Rj", "Rc", "faces")}
    now = g.loop(s, "atmospheric")
    assert np.isclose(now["L_m"], rec["atmospheric"]["L_m"], rtol=3e-3) and abs(now["closure"]) < 1e-6


def test_G16_pressure_is_lost_with_five_percent_more_pipe():
    """The counterexample behind R3: ordinary contact, sand near Gate 14's lower end."""
    s = g.samples()[5]
    assert s["Rc"] == 0.0 and g.control(s, 1.05 * g.L12)["lost_h"] == pytest.approx(REC["deep"][5]["fixed"]["lost_h"], abs=0.02)
