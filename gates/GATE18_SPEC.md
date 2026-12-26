# Gate 18 - is the prediction test ready to run, and would it catch a wrong model? (written 26 Dec 2026, committed before any Gate 18 code)

Question: run 5 of the bench plan predicts a changing-power run from parameters fixed beforehand. `analyse_bench.py` cannot do that: it averages the power and refits. Build the missing steps, then rehearse them on made-up data. Does B4 pass a good rig, and does it fail when the model is wrong? Simulation only; nothing is measured here.

## Known when written
- The plan's basis for B4 ("95 % within 15 %") came from results/bench_design.json: 4 W, contact 0.001, sand sensors only, one filling. Gate 15 later changed the power to 3 W and the fit to rod plus sand. So B4 has not been tested for the plan as it stands.
- By hand: near steady state the heat reaching the sand sensors does not depend on the contact. B4 uses only sand sensors, so **D4 is expected to fail**. For D3, 30 % more conductivity should lower the inner sensor's rise by roughly 17 %, close to the limit; the outcome is not known.
- Not computed: any prediction, band or score.

## What is built
1. `analyse_bench.py` refuses a run whose power changes, instead of averaging it.
2. `predict_bench.py freeze`: fits each filling, predicts run 5 from the planned power, and writes one file holding parameters, prediction, band, limits and the SHA-256 of every input. It never overwrites a file.
3. `predict_bench.py score`: compares run 5 with that file. It never fits. It stops if the file is not committed to git, or was changed since.
4. A figure: predicted and measured temperatures at all sensors, with band and residuals.

**Prediction:** each filling's complete fit (including its fitted sensor radii, offsets and power factor) gives one curve; the prediction is their mean. 10 min means.
**95 % band:** 1.96 x root of (mean fit variance + variance between fillings + 0.3 K room drift squared).
**Score:** B4 as in the plan: largest difference at each sand sensor, 15 % of that sensor's peak rise. The rod is shown too.
**Valid run:** measured power within 5 % of the planned full power in every 10 min mean, complete log, sensors within 0.5 K of the room at the start. Otherwise the result is "not a valid test", neither pass nor fail.
**Diagnosis, not the score:** the same parameters with the measured power, to separate a power error from a model error.

## Rehearsal
Made-up campaigns: runs 2-4 (3 W, 5 h) and run 5 (3 W 2 h, 1.5 W 1 h, off 2 h), sent through the real functions as log columns. Four truths as in Gate 15 (k 0.15 and 0.28, contact 0.001 and 0.020), 15 campaigns each.

Errors, one standard deviation, assumed: sensor radii 0.5 mm, offsets 0.1 K, power and length 1.4 %, rod heat capacity 5 %, end loss 50 %, all fixed for a campaign; k and heat capacity 3 % and contact 20 % between fillings; room drift 0.3 K and power setting 1 % per run; reading noise 0.1 K per minute. Run 5 uses filling 3.

Each frozen prediction is also scored against altered runs 5: conductivity +30 % and +15 %, heat capacity +30 %, contact doubled.

## Pass/fail
| ID | Criterion | Limit |
|---|---|---|
| V1 | No errors: prediction against a run made on a finer mesh and half the time step | 1 % of peak rise, all four sensors |
| V2 | A changing-power run is refused by the constant-power analysis, a changed frozen file is refused by the score | both |
| D1 | Good rig passes B4 | 95 % of campaigns |
| D2 | 10 min means inside the 95 % band, all sensors, good rig | 90 % of points |
| D3 | B4 fails when conductivity has risen 30 % | 80 % of campaigns |
| D4 | B4 fails when the contact has doubled from 0.020 | 80 % of those campaigns |

If D1, D3 or D4 fails, the plan's pass limits are changed before any measurement, and the change is named in the result.

## Claim boundaries
May say: the prediction test is ready to run, and what it could and could not detect if the assumed errors are right. May not say: that the model predicts a real rig. Run 5 uses the same rig, sensors and filling as run 4, so it tests the model over time and power, not on new sand or another geometry.

## Added after the first run, committed before the confirming run
First run: D1 failed (91.7 % of good rigs pass, limit 95 %) and D4 failed (7 %, limit 80 %); the rest passed. Those verdicts stand. The replacement below was chosen by looking at those 60 campaigns, so it is tested on 60 new ones (seeds 100 to 114).

New pass limits for run 5, both needed:
- **B4:** largest difference at each sand sensor at most **20 %** of that sensor's peak rise (was 15 %).
- **B5:** at least **90 %** of the 10 min means, rod included, inside the 95 % band.

| ID | Criterion, new campaigns only | Limit |
|---|---|---|
| E1 | Good rig passes B4 and B5 | 95 % of campaigns |
| E2 | Conductivity +30 % is found | 80 % |
| E3 | Contact doubled from 0.020 is found | 80 % |
| E4 | Heat capacity +30 % is found | 80 % |

If one fails it is reported and the limits are not tuned again.
