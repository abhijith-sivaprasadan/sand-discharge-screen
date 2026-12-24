"""Gate 11 (gates/GATE11_SPEC.md): air loop, steam generator, pipe wall and pressure-rule screening."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_gate11 as g11  # noqa: E402
from sdscreen import circuit as cc  # noqa: E402

REC = json.loads((ROOT / "results" / "gate11.json").read_text())


@pytest.fixture(scope="module")
def ver():
    return g11.verification()


@pytest.mark.parametrize("name,limit", [("V2", 0.5), ("V3", 0.5), ("V4", 1e-9), ("V5", 1.0)])
def test_G11_verification(ver, name, limit):
    assert abs(ver[name]) <= limit


@pytest.mark.parametrize("i", [0, 1])
def test_G11_reference_case_holds_8_h_on_a_finer_model(i):
    r = REC["cases"][i]
    fine = g11.run(*r["case"], r["L_m"], dt=150.0, nz=40)
    assert abs(fine["t_end"] / 3600.0 / 8.0 - 1.0) < 0.01                    # V6
    sold = sum(x["Q"] for x in fine["rows"]) * 150.0
    assert abs(fine["store"].heat_left(g11.T0) / sold - 1.0) < 1e-6          # V1
    assert abs(sold / (fine["sg"].Q * len(fine["rows"]) * 150.0) - 1.0) < 1e-6


@pytest.mark.parametrize("name", list(REC["criteria"]))
def test_G11_recorded(name):
    assert REC["criteria"][name]["passed"]


def test_ped_regions_at_the_chart_lines():
    assert [cc.ped_table5(*a) for a in ((0.5, 100), (10, 2), (10, 5), (10, 5.1), (10, 20), (10, 20.1), (10, 300), (10, 301), (33, 3), (1, 1001))] == \
        ["outside scope", "Art. 4(3)", "I", "II", "II", "III", "III", "IV", "IV", "IV"]
    assert [cc.ped_table7(*a) for a in ((50, 32), (10, 100), (20, 80), (30, 150), (30, 150, 351), (25, 300))] == \
        ["Art. 4(3)", "Art. 4(3)", "I", "II", "III", "III"]


def test_creep_table_is_not_extrapolated():
    assert np.isclose(cc.allowable_stress(800), 10.0)
    with pytest.raises(ValueError):
        cc.allowable_stress(1100)
