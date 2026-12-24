"""Gate 9 (gates/GATE9_SPEC.md): finned pipe in real sand.  M1 to M4 failed and are recorded as such."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_gate9 as g9  # noqa: E402
from sdscreen.fins import Fins  # noqa: E402


@pytest.fixture(scope="module")
def res():
    return g9.main()


@pytest.mark.parametrize("name", ["M1 plain discharge", "M2 plain charge", "M3 ranking", "M4 reduction by fins",
                                  "V1 energy balance", "V2 convergence", "V3 against radial"])
def test_G9(res, name):
    assert res["criteria"][name]["passed"]


@pytest.mark.parametrize("fins", [Fins("annular", pitch=0.0263, t=1.59e-3, length=0.040, k=0.6, rho_c=g9.RHOC_SAND),
                                  Fins("radial", n=8, t=0.79e-3, length=0.040, k=0.6, rho_c=g9.RHOC_SAND)])
def test_fin_made_of_sand_equals_plain_pipe(fins):
    a, b = g9.cycle(fins, k=0.6), g9.cycle(Fins(), k=0.6)
    for key in ("charge_h", "discharge_h"):
        assert np.isclose(a[key], b[key], rtol=0.005)
