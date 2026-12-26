"""Shared test set-up: import path, compiled core, and the register of recorded gate failures."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

# Pre-registered criteria that FAILED and are kept as failures. strict=True: if one ever starts to
# pass, the suite goes red, so a recorded result cannot change unnoticed. Do not add an entry to
# hide a new failure; a new failure belongs in its gate's result file first.
RECORDED_FAILURES = {
    "test_D_anzelius_schumann[200-5.0-1.0]": "Gate 2 D: first-order error above 2 %",
    "test_D_anzelius_schumann[200-5.0-3.0]": "Gate 2 D: first-order error above 2 %",
    "test_D_anzelius_schumann[400-2.5-3.0]": "Gate 2 D: first-order error above 2 %",
    "test_D2_second_order[0.3333333333333333]": "Gate 3a D2b/D2c: unstable at N=400, NTU/3",
    "test_D3_implicit_second_order[0.3333333333333333]": "Gate 3b D3c: order ratio below 2.0",
    "test_D3_implicit_second_order[1.0]": "Gate 3b D3c: order ratio below 2.0",
    "test_S_stability_sweep_order3[100-10.0-10.0]": "Gate 3b S: 8.6 % overshoot",
    "test_G8[A3 oil Nusselt]": "Gate 8 A3: up to 54 % above the published CFD",
    "test_G8[A4 pressure drop]": "Gate 8 A4: 55 to 190 % above the published CFD",
    "test_G9[M1 plain discharge]": "Gate 9 M1: predicted 6.8 h, measured 17.6 h",
    "test_G9[M2 plain charge]": "Gate 9 M2: with the assumed losses the model never reaches 57 C",
    "test_G9[M3 ranking]": "Gate 9 M3: annular and radial fins ranked the wrong way round",
    "test_G14[P2 held out 20 annular]": "Gate 14 P2: 8.3 K against 3 K",
    "test_G14[P2 held out 8 radial]": "Gate 14 P2: 6.6 K against 3 K",
    "test_G15[D4 planned slope method]": "Gate 15 D4: 12 % low against 5 %",
    "test_G15[D5 hottest rod]": "Gate 15 D5: 80 C against 75 C",
    "test_G16[R3 five percent more pipe]": "Gate 16 R3: holds in 11 of 24 cases",
    "test_G17[D1 steam hours every day]": "Gate 17 D1: 7.0 h against 7.6 h",
    "test_G17[D2 air at the charging fan]": "Gate 17 D2: 608 C against 350 C",
    "test_G17[D4 steam per electricity]": "Gate 17 D4: 0.64 against 0.80",
    "test_G18[D1 good rig passes B4]": "Gate 18 D1: 92 % against 95 %",
    "test_G18[D4 finds a doubled contact]": "Gate 18 D4: 7 % against 80 %",
    "test_G18_replacement_limits[E1 good rig passes B4 and B5]": "Gate 18 E1: 88 % against 95 %",
    "test_G12[D5 constant demand]": "Gate 12 D5: 8.46 h against 8 h, limit 5 %",
    "test_G9[M4 reduction by fins]": "Gate 9 M4: radial fins under-predicted by 23 to 28 points",
}


def pytest_collection_modifyitems(items):
    for item in items:
        if item.name in RECORDED_FAILURES:
            item.add_marker(pytest.mark.xfail(reason=RECORDED_FAILURES[item.name], strict=True))
