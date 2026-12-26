"""Rerun the recorded gates in a temporary copy and compare every number with results/.  See docs/REPRODUCE.md.

python reproduce.py            all of Gates 8 to 18
python reproduce.py 10 12      only these
The recorded files are never changed.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GATES = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]
REL, ABS = 0.005, 1e-6              # 0.5 %, or 1e-6 for rounding-level numbers such as energy balances


def differences(new, old, where=""):
    """Every place where two results differ by more than the tolerance."""
    if isinstance(old, dict) and isinstance(new, dict):
        if old.keys() != new.keys():
            return [(where, sorted(new), sorted(old))]
        return [d for k in old for d in differences(new[k], old[k], f"{where}/{k}")]
    if isinstance(old, list) and isinstance(new, list):
        if len(old) != len(new):
            return [(where, len(new), len(old))]
        return [d for i, (a, b) in enumerate(zip(new, old)) for d in differences(a, b, f"{where}/{i}")]
    number = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
    if number(old) and number(new):
        return [] if abs(new - old) <= max(REL * abs(old), ABS) else [(where, new, old)]
    return [] if new == old else [(where, new, old)]


def count(x):
    return sum(map(count, x.values())) if isinstance(x, dict) else sum(map(count, x)) if isinstance(x, list) else 1


def main(gates):
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "repo"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache", "dlr_raw"))
        for g in gates:
            t = time.time()
            p = subprocess.run([sys.executable, f"run_gate{g}.py"], cwd=copy, capture_output=True, text=True)
            if p.returncode:
                bad += 1
                print(f"Gate {g}: did not run\n{p.stderr[-1500:]}", flush=True)
                continue
            old, new = (json.loads((r / "results" / f"gate{g}.json").read_text()) for r in (ROOT, copy))
            d = differences(new, old)
            verdicts = [x for x in d if x[0].endswith("/passed")]
            bad += bool(d)
            print(f"Gate {g}: {count(old)} values, {len(d)} differ, {len(verdicts)} verdicts changed, {time.time() - t:.0f} s", flush=True)
            for x in d[:8]:
                print("   ", *x)
    return bad


if __name__ == "__main__":
    sys.exit(1 if main([int(a) for a in sys.argv[1:]] or GATES) else 0)
