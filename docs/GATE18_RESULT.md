# Gate 18 result - is the prediction test ready to run, and would it catch a wrong model?

Spec: gates/GATE18_SPEC.md (committed first; addendum committed before the confirming run). Code: predict_bench.py, run_gate18.py. Raw: results/gate18.json. **Made-up data only; nothing has been measured.**

**Outcome: the steps now exist and work. The pass limit first planned did not: FAILED on two of six criteria (D1, D4). Its replacement finds wrong models but FAILED one of four (E1): it still rejects about 1 good rig in 9.**

| Criterion, 60 campaigns | Result | Limit | |
|---|---|---|---|
| V1 prediction without errors, against a finer model | 0.6 % of peak | 1 % | pass |
| V2 refuses a changing-power run in the fit, and a changed frozen file | both | both | pass |
| **D1 good rig passes B4 (15 % of peak, sand sensors)** | **92 %** | 95 % | **FAIL** |
| D2 points inside the 95 % band, good rig | 99.5 % | 90 % | pass |
| D3 B4 finds conductivity 30 % higher | 88 % | 80 % | pass |
| **D4 B4 finds a doubled contact** | **7 %** | 80 % | **FAIL** (expected, see spec) |

Replacement limits: 20 % of peak at the sand sensors **and** at least 90 % of all points, rod included, inside the band. Tested on 60 new campaigns:

| Criterion | Result | Limit | |
|---|---|---|---|
| **E1 good rig passes** | **88 %** (53 of 60) | 95 % | **FAIL** |
| E2 finds conductivity 30 % higher | 100 % | 80 % | pass |
| E3 finds a doubled contact | 100 % | 80 % | pass |
| E4 finds heat capacity 30 % higher | 93 % | 80 % | pass |

## What this means
1. **The gap was real.** `analyse_bench.py` would have averaged run 5's power and refitted, which is not a prediction. It now refuses such a run. `predict_bench.py` freezes a prediction, and scores it without fitting.
2. **Without the rod, the test cannot see the contact.** Near steady state the heat reaching the sand is the same whatever the contact. The old limit found a doubled contact in 2 of 30 cases.
3. **The new limits are better, not good enough.** On the same 60 new campaigns the old limit rejects 12 good rigs and the new ones 7. As promised in the addendum, they were not tuned again. On the first 60, where they were chosen, they had looked better (2 rejected).
4. **All seven rejections break the peak-rise limit, four of them that limit alone.** It divides by a sensor's own rise, and the outer sensor warms only a few kelvin, so room drift and offset weigh heavily there.
5. **A 15 % change in conductivity is missed in about 1 case in 4.** Passing would not show the conductivity is right within 15 %. That comes from the fits, not from this test.

## Changes to the bench plan
- Run 5 is predicted, committed and scored with `predict_bench.py`; B4 is now 20 %, and B5 (points inside the band) is new.
- One failed run is not treated as proof of a wrong model: run 5 is repeated once with the same frozen file, and both results are reported. This rule was not part of the rehearsal.
- The old basis for B4 (95 % within 15 %) is withdrawn. It was worked out for 4 W, a good contact and a fit without the rod.

## Claim boundaries
May say: the prediction test is ready to run, and what it could detect if the assumed errors are right. May not say: that the model predicts a real rig. The band assumes 0.3 K of room drift, the same as the made-up data; a worse room means more false alarms. Run 5 shares its rig, sensors and filling with run 4, so it tests the model over time and power, not on new sand or another geometry. Moisture and uneven filling are not included.
