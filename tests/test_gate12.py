"""Gate 12 (gates/GATE12_SPEC.md): dynamic circuit under control.  D5 failed and is recorded as such."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_gate12 as g12  # noqa: E402
from sdscreen import control as ct  # noqa: E402

REC = json.loads((ROOT / "results" / "gate12.json").read_text())


@pytest.mark.parametrize("name", list(REC["criteria"]))
def test_G12(name):
    assert REC["criteria"][name]["passed"]


def test_G12_drum_against_coolprop():
    assert g12.drum_check() <= 0.5


def test_G12_recorded_runs_are_current():
    for name, hours in (("B 4 h", 4.0), ("C", 1.5)):
        r, ref = g12.job(name), REC["summary"][name]
        assert abs(r["closure"]) < 1e-6
        assert np.isclose(r["P_min"], ref["P_min"], atol=1e-4) and np.isclose(r["P_max"], ref["P_max"], atol=1e-4)


def test_fan_limit_does_not_slow_the_fan_when_power_is_low():
    """The first version limited flow growth to 5 % per step, so results changed with the time step."""
    r = g12.run(g12.batch, 1.1)
    rows = r["rows"]
    after = rows[(rows[:, 0] > 1.0) & (rows[:, 0] < 1.02)]
    assert after[:, 3].max() > 0.17


def test_integral_stops_at_the_limit():
    pi = ct.PI(1.0, 10.0)
    for _ in range(1000):
        assert pi(1.0, 0.0, 0.0, 1.5, 1.0) <= 1.5
    assert pi.I <= 0.6
