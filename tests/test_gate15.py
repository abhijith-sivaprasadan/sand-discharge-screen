"""Gate 15 (gates/GATE15_SPEC.md): bench test identifiability.  D4 and D5 failed and are recorded as such.  Full run: run_gate15.py."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_gate15 as g  # noqa: E402

REC = json.loads((ROOT / "results" / "gate15.json").read_text())


@pytest.mark.parametrize("name", list(REC["criteria"]))
def test_G15(name):
    assert REC["criteria"][name]["passed"]


def test_G15_recorded_values_are_current():
    for i in (0, 3):
        now, rec = g.spread(g.jacobian(g.TRUTHS[i]))[0], REC["truths"][i]["designs"]["base"]
        assert all(np.isclose(now[n], rec[n], rtol=1e-3) for n in rec)
    assert np.isclose(g.slope_error(0.28), REC["slope_error_pct"]["k 0.28, Rc 0.02"], rtol=1e-3)
    assert np.isclose(g.hottest_rod(0.15, 0.020), REC["hottest_rod_C"]["k 0.15, Rc 0.02, 4 W"], atol=1e-3)


def test_changed_plan_stays_below_the_stop():
    assert g.hottest_rod(0.15, 0.020, 3.0) < 75.0
