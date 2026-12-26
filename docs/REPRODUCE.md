# How to reproduce this work

## Set up
Python 3.10 and gcc (for the packed-bed core of Gates 2 and 3).
```
git clone https://github.com/abhijith-sivaprasadan/sand-discharge-screen
cd sand-discharge-screen
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt      # Linux: .venv/bin/python
```
Use that Python for the commands below. Library versions are fixed in `requirements.txt`.

## Check
| Command | What it does | Time, 4 cores |
|---|---|---|
| `python -m pytest tests -n 4` | All tests. Recorded gate failures show as `xfailed` and turn the suite red if they ever pass | about 3 min |
| `python reproduce.py` | Reruns Gates 8 to 18 in a temporary copy and compares every number with `results/` | about 1 h, of which Gates 14 and 18 take 20 to 25 min each |
| `python reproduce.py 11 17` | The same for chosen gates | |

`reproduce.py` accepts 0.5 % difference per number, or 1e-6 for rounding-level values. It never changes the recorded files.

**Last full run, 26 December 2026, version 1.0.0:** a fresh clone with a newly installed environment reproduced all 34,330 recorded values of Gates 8 to 17 within that tolerance, and no verdict changed. It ran on the same Windows PC as the original work, so it shows the instructions are complete, not that every machine agrees. The test suite also runs on Linux at each push.

## Redraw
| File | Made by |
|---|---|
| `docs/headline.png` | `make_figure.py` |
| `docs/findings.png` | `make_report_figure.py` |
| `docs/control.png` | `make_figure12.py` |
| `docs/flowsheet.png` | `make_flowsheet.py` |
| `docs/bench_rig.png` | `make_rig_drawing.py` |
| `docs/run5_rehearsal.png` | `make_rehearsal_figure.py` |
| `docs/CLAIMS.md` | `make_claims.py` |

## What needs something extra
- **Gate 2** needs the DLR/RWTH dataset (Mendeley 10.17632/3pp86gdvh4.2, not redistributed here). Set `SDS_DLR_DIR` to its folder; `data/DLR_MANIFEST.sha256` checks the files. Without it one test skips.
- **Gate 6** also used MATLAB R2024b and OpenModelica 1.27. Their files and curves are in `crosscheck/`; the comparison runs from the recorded curves.
- **Gates 8, 9 and 14** use numbers read from published papers, stored in `data/` with their sources. The reading itself was done by hand and is not scripted.
- **Gates 1 to 7** are not covered by `reproduce.py`; the test suite checks their models.
- **The bench test** has not been run. `analyse_bench.py` will process runs 1-4 and `predict_bench.py` will predict and score run 5.
