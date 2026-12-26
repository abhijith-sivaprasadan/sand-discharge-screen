# Changes

## Unreleased
- `predict_bench.py`: freezes a prediction of the bench's changing-power run, then scores the run without refitting. `analyse_bench.py` now refuses such a run instead of averaging its power.
- Gate 18 rehearses this on made-up data. The pass limit first planned failed and was replaced; the replacement still rejects about 1 good rig in 9 (recorded failure). The bench plan is changed to match. **Still nothing measured.**

## 1.0.1 - December 2026
Wording correction; no result changed. The 5.6 and 1.7 kg/h given for the prototype geometry are **heat rates expressed as steam** (heat divided by 2.59 MJ/kg), not steam produced. At the published air flow the outlet air falls below 110 C after about 3 minutes. Gate 8 said so, but the README, design note, report, claim C04 and first figure did not say it next to the number.

## 1.0.0 - December 2026
First numbered release: a **computational** study. Earlier work had no version numbers or tags.

Contains Gates 1 to 17 with their specs, results and recorded failures; a technical report; a claim registry whose numbers are tested; and a script that reruns Gates 8 to 17 and compares every number.

**Not in this release**

| Item | Why |
|---|---|
| Measured sand conductivity, contact and repeatability | Blocked: needs the bench rig. The plan and analysis code are ready |
| Prediction of an independent measurement by a calibrated model | Blocked by the same |
| A revised model | Not justified: the fitted change made the finned cases worse |
| Reason for the mismatch in the Gate 9 paper's end conditions | Needs the authors' raw data |

Bench results would come in a later minor release.
