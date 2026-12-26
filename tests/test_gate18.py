"""Gate 18 (gates/GATE18_SPEC.md): the bench prediction test, rehearsed on made-up data.  Full run: run_gate18.py."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import predict_bench as pb  # noqa: E402
import run_gate18 as g  # noqa: E402

REC = json.loads((ROOT / "results" / "gate18.json").read_text())
RIG = g.replace(pb.ab.rig_from(g.META), Rc=0.02)


@pytest.fixture(scope="module")
def frozen():
    """Prediction written from known parameters, without the slow fits."""
    x = np.r_[np.log([0.28, g.RHOC, 0.02, RIG.h_side]), np.zeros(9)]
    p = pb.curve(RIG, x, g.RP, pb.profile(g.STEPS), 5.0)
    out = json.loads(json.dumps(dict(sensors=pb.SENSORS, steps=g.STEPS, time_s=[600.0 * (i + 1) for i in range(30)], rise_K=p.tolist(), band95_K=np.full(p.shape, 0.6).tolist(),
                                     fillings=[dict(k=0.28, x=x.tolist())], rigs=[g.META], limits=pb.LIMITS, valid=pb.VALID)))
    return out | dict(seal=pb.seal(out))


def run5(**kw):
    return g.log(RIG, 0.28, g.RHOC, g.RP, g.STEPS, **kw)


@pytest.mark.parametrize("name", list(REC["criteria"]))
def test_G18(name):
    assert REC["criteria"][name]["passed"]


@pytest.mark.parametrize("name", list(REC["confirmation"]["criteria"]))
def test_G18_replacement_limits(name):
    assert REC["confirmation"]["limits"] == pb.LIMITS and REC["confirmation"]["criteria"][name]["passed"]


def test_G18_recorded_campaign_is_current():
    now, rec = g.campaign((3, 0)), next(r for r in REC["campaigns"] if r["truth"] == 3 and r["seed"] == 0)
    assert np.allclose(now["fitted_k"], rec["fitted_k"], rtol=1e-3)
    assert all(np.isclose(now["scores"][n][s], rec["scores"][n][s], atol=0.05) for n in rec["scores"] for s in ("sand", "rod"))


def test_refusals():
    assert g.refusals()


def test_perfect_run_passes(frozen):
    s = pb.score(frozen, run5())
    assert s["valid"] and s["passed"] and max(s["worst_pct_of_peak"].values()) < 0.01


def test_wrong_power_is_not_a_valid_test_and_is_diagnosed(frozen):
    d = run5()
    hot = g.log(RIG, 0.28, g.RHOC, g.RP, [dict(s, watts=1.2 * s["watts"]) for s in g.STEPS])
    s = pb.score(frozen, hot)
    assert not s["valid"] and s["passed"] is None and "power" in s["reasons"][0]
    assert s["worst_pct_of_peak"]["T_1"] > 10 and s["diagnosis_with_measured_power_pct"]["T_1"] < 1
    warm = d | {c: d[c] + 1.0 for c in pb.SENSORS}
    assert pb.score(frozen, warm)["passed"] is None


def test_incomplete_logs_are_not_scored(frozen):
    d = run5()
    assert pb.score(frozen, {n: v[:-30] for n, v in d.items()})["valid"] is False
    d["T_2"][40] = np.nan
    assert pb.score(frozen, d)["valid"] is False


def test_command_line_needs_a_commit_and_never_overwrites(frozen, tmp_path):
    f, run = tmp_path / "frozen.json", tmp_path / "run5.csv"
    f.write_text(json.dumps(frozen, indent=1), encoding="utf-8")
    d = run5()
    np.savetxt(run, np.column_stack(list(d.values())), delimiter=",", header=",".join(d), comments="")
    git = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a], cwd=tmp_path, check=True, capture_output=True)
    git("init")
    with pytest.raises(SystemExit, match="not committed"):
        pb.main(["score", str(f), str(run)])
    git("add", "frozen.json"); git("commit", "-m", "prediction")
    pb.main(["score", str(f), str(run), "--figure", str(tmp_path / "run5.png")])
    assert (tmp_path / "run5.png").stat().st_size > 10_000
    f.write_text(json.dumps(frozen), encoding="utf-8")
    with pytest.raises(SystemExit, match="not committed"):
        pb.main(["score", str(f), str(run)])
    with pytest.raises(SystemExit, match="never overwritten"):
        pb.main(["freeze", str(f), "--runs", str(run), "--rigs", str(run)])
