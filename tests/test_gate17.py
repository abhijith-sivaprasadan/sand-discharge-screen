"""Gate 17 (gates/GATE17_SPEC.md): repeated days.  D1, D2 and D4 failed and are recorded as such.  Full run: run_gate17.py."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_gate17 as g  # noqa: E402
from sdscreen import cycle  # noqa: E402

REC = json.loads((ROOT / "results" / "gate17.json").read_text())


@pytest.mark.parametrize("name", list(REC["criteria"]))
def test_G17(name):
    assert REC["criteria"][name]["passed"]


def test_G17_first_day_and_mirror():
    assert abs(g.first_day() - 8.0) <= 0.05 and g.mirror() <= 1e-9


@pytest.mark.parametrize("name", ["base", "pipe, 650 C, 8 h", "sand, 650 C, 8 h"])
def test_G17_recorded_runs_are_current(name):
    now, rec = g.run(**g.CASES[name]), REC["cases"][name][0]
    assert abs(now["closure"]) < 1e-6
    assert np.isclose(now["last"]["hours"], rec["last"]["hours"], atol=0.01) and np.isclose(now["last"]["charge_kWh"], rec["last"]["charge_kWh"], rtol=1e-3)


def test_resting_store_cools_towards_the_room():
    st = g.store(g.L0)
    st.rest(24.0)
    fall = 580.0 * (1 - np.exp(-st.UA * 86400 / st.capacity))
    assert np.isclose(600.0 - st.mean(), fall, rtol=1e-6) and np.isclose(st.lost, fall * st.capacity, rtol=1e-6)


def test_cube_loss_without_edges_is_a_flat_wall():
    big = 1e9
    assert np.isclose(cycle.cube_loss(big), 0.10 * 6 * big ** (2 / 3) / 0.4, rtol=1e-2)
