"""Gate 10 (gates/GATE10_SPEC.md): verification of the steady-rate cell model, and the recorded design map."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_gate10 as g10  # noqa: E402


@pytest.fixture(scope="module")
def ver():
    return g10.verification()


@pytest.mark.parametrize("name,limit", [("V1", 0.5), ("V2", 2.0), ("V3", 1.0), ("V4", 1e-9)])
def test_G10(ver, name, limit):
    assert abs(ver[name]) <= limit


def test_G10_recorded_map_is_current():
    ref = json.loads((ROOT / "results" / "gate10.json").read_text())
    for x in [y for y in ref["design_map"] if y["R_mm"] in (40.0, 75.0) and y["k"] == 0.30 and y["T0_C"] == 600 and y["hours"] == 8]:
        now = g10.rate(g10.theta(x["R_mm"] / 1e3, x["k"], x["fins"]), 600.0)
        assert np.isclose(now["m_per_kW"], x["m_per_kW"], rtol=1e-6)
