"""Gate 8 (gates/GATE8_SPEC.md): benchmark against published CFD.  A3 and A4 failed and are recorded as such."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_gate8 as g8  # noqa: E402
from sdscreen import pipe  # noqa: E402


@pytest.fixture(scope="module")
def res():
    return g8.main()


@pytest.mark.parametrize("name", ["A1 air heat rate", "A2 air film coefficient", "A3 oil Nusselt", "A4 pressure drop",
                                  "B1 mean sand drop", "B2 outlet temperature rise", "C1 energy balance",
                                  "C2 convergence", "C3 single cell"])
def test_G8(res, name):
    c = res["criteria"][name]
    assert c["worst_pct"] <= c["limit_pct"]


def test_G8_recorded_result_is_current(res):
    ref = json.loads((ROOT / "results" / "gate8.json").read_text())
    for name in ("A1 air heat rate", "A3 oil Nusselt", "A4 pressure drop", "B1 mean sand drop", "B2 outlet temperature rise"):
        assert np.isclose(res["criteria"][name]["worst_pct"], ref["criteria"][name]["worst_pct"], rtol=1e-6)


def test_pipe_correlations_at_known_points():
    assert np.isclose(pipe.friction_straight(1000.0), 0.064)
    assert np.isclose(pipe.friction_straight(1e5), 0.0180, rtol=0.01)          # Moody chart, smooth pipe
    assert np.isclose(pipe.nu_gnielinski(1e5, 0.7), 179.0, rtol=0.03)          # Dittus-Boelter gives 199, Gnielinski about 10 % lower
    assert pipe.friction_bend(1000.0, 1e-6) == pytest.approx(0.064)            # no curvature, no change
