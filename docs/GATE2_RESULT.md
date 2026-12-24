# Gate 2 result: 1-D packed-bed model vs DLR/RWTH measurements

Pre-registered in `gates/GATE2_SPEC.md` (commit edfc0bb + addendum A1) before any model-vs-data
comparison.  Production settings (N = 200, dt = 5 s), measured boundary conditions, nothing tuned.

**Overall: GATE 2 FAILED as pre-registered (criteria A and D).**  B, C, E passed.

| Criterion | Requirement | Result | Verdict |
|---|---|---|---|
| A  ensemble band coverage | >= 0.80 in >= 29 of 36 (run, level) pairs; >= 0.50 in all | 0 of 36 pairs reach 0.80; lowest 0.08 | **FAIL** |
| B  nominal accuracy | RMSE <= 25 K in >= 29/36 pairs and <= 50 K in all; front timing in >= 58/72 fronts | 35/36 pairs <= 25 K (max 27.9 K); 70/72 fronts in tolerance | PASS |
| C  numerics (data cases) | RMS change N200/dt5 -> N400/dt2.5 < 2 K; energy closure < 1e-3 | 0.46 K (run 1), 0.77 K (run 6); closure exact to round-off | PASS |
| D  analytic (Anzelius-Schumann) | RMS error <= 2 % of step at N = 200 and N = 400 for NTU/3, NTU, 3 NTU | N200: 1.4 / 3.4 / 6.4 %; N400: 0.7 / 1.9 / 4.0 % | **FAIL** (3 of 6 cases) |
| E  implementation | C core = dense-matrix reference to 1e-9 K; QA tests; property fits | all pass (12 passed, 3 failed = the D cases) | PASS |

## What the data show (all numbers from results/gate2.json)
* Front timing is reproduced well: mean timing error is mostly under 1 minute; the two failures are the
  cooling front at the top level (98 mm) of runs 4 and 5 (model cools 3.7 and 4.8 min early).
* The nominal model plateau is 8-12 K below the measured core at every level in all nine runs.
* The measured core is only about 2 K (0.7-2.9 K) above the mean of the inner inlet thermocouples and within
  about 1 K of the centre inlet thermocouple at the plateau: the core is close to adiabatic.  The plateau deficit
  therefore comes mainly from the nominal lateral-loss value (U_w = 5 W/m2K, the midpoint of the pre-registered
  0-10 range), which the core data do not support.  An adiabatic 1-D core cannot sit above the inlet, so the
  remaining ~2 K is outside the model (comparable to ordinary thermocouple uncertainty; the sensor class is not
  stated in the supplied files).
* Criterion A failed because the ensemble envelope is narrow and tightly centred on a curve that is offset from
  the data by those 8-12 K plateau offset; inlet-reading uncertainty was not sampled (a gap in the pre-registration,
  noted here rather than patched).
* Radial structure is large and is invisible to a 1-D model: at the plateau channel e (outermost) reads about
  40 K and d about 15 K below the core, and the steel wall stays near 425 C (diagnostics in results/gate2.json).
* Numerics: upwind + backward Euler converges at first order (the error roughly halves when resolution doubles).
  This is a verification finding about the scheme, not about the physics.

## Pre-registered calibrated variant (results/gate2_calibrated.json) - "calibrated, not validation"
Fit only U_w and the h multiplier to runs 1-2, evaluate on held-out runs 3-9:
fit U_w = 0 and h multiplier = 1.3, **both at the bounds of the pre-registered ranges**; RMSE on the fit runs
14.0 -> 10.6 K; held-out: all 28 pairs <= 25 K (max 23.3 K), mean bias -1.9 K, 53 of 56 fronts in tolerance.
Reading: a model with essentially no lateral loss on the core and faster solid-gas exchange tracks the held-out
runs (different flows and particle batches) to about 10-23 K.  Because both parameters sit on their bounds, the fit
is not an identification of those values; it shows that the core behaves as adiabatic on this bed.

## What may and may not be claimed
May: "A first-principles 1-D model with measured inlet conditions reproduces the timing of heating and cooling
fronts in a shallow ceramic packed bed (15 and 38 Nm3/h, up to ~770 K) to about one minute, but over-predicts
loss from the core; the pre-registered gate failed on ensemble coverage and on a numerical-accuracy test."
May not: any statement about sand, a company's design, scale-up, or that the model is validated.
The bed is alumina, 2.1 mm, 0.1 m deep; wall effects are radial and large at this scale.

## Next steps this result implies
1. Replace first-order upwind/backward-Euler by a second-order scheme and re-run only the data-independent
   criterion D (same tolerance) before using the model for sharp fronts.
2. Treat lateral loss as a radial/annular term rather than a core-wide U_w (relevant to any sand module
   whose surface-to-volume ratio is larger than this bed's).
3. Sample inlet-reading uncertainty in the ensemble in a revised, separately pre-registered gate.
