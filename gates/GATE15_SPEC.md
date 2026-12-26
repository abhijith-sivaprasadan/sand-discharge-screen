# Gate 15 - can the bench test tell the sand from the contact? (written 26 Dec 2026, committed before any Gate 15 code)

Question: Gate 14 found that temperatures alone cannot separate sand conductivity from a resistance next to the pipe. The bench test also measures heater power and rod temperature. Is that enough, and does the planned analysis still work if the contact is as poor as Gate 14 suggests? Simulation only; nothing is measured here.

## Known when written
- docs/BENCH_TEST_PLAN.md and results/bench_design.json. They assumed a contact of 0.001 m2K/W and tried 0 and 0.003. Gate 14's plain-pipe fits lie between 0.010 and 0.030.
- By hand: at 4 W (13.3 W/m) a contact of 0.020 adds about 14 K to the rod. In sand of 0.15 W/mK the rod would pass 80 C, above the plan's 75 C stop. **D5 is expected to fail.**
- Not computed: any uncertainty with the rod included, or the slope method with a large contact.

## Method
Model: src/sdscreen/bench.py, unchanged. Unknowns: conductivity k, heat capacity, contact Rc, outside film. Four assumed truths: k 0.15 and 0.28 W/mK, each with Rc 0.001 and 0.020 m2K/W; heat capacity 1.28 MJ/m3K.

Errors, one standard deviation, all assumed: sensor radius 0.5 mm each, offset 0.1 K each, power and length together 1.4 %, rod heat capacity 5 % (weighed), end loss 50 %, room drift 0.3 K, reading 0.1 K. They enter as unknowns with those spreads (linearised least squares). Readings at 24 times per sensor, spaced evenly in log time from 2 min to the end. Uncertainty = 1.96 standard deviations, in % of the true value.

Designs compared: rod and three sand sensors for 5 h (base); sand sensors only (the plan's fit); rod only; power unknown (the situation in Gate 9); 1, 2 and 10 h; heater on 3 h then off 2 h; each sand sensor left out.

Also reported: singular values and correlations for the base design.

## Pass/fail
| ID | Criterion | Limit |
|---|---|---|
| V1 | Linearised spread of k and Rc against 40 full non-linear fits to made-up data, k 0.28, Rc 0.020 | 30 % |
| V2 | Uncertainties with derivative steps halved | 5 % relative |
| V3 | Uncertainties on a finer mesh and half the time step | 5 % relative |
| D1 | k, base design, all four truths | 10 % |
| D2 | Heat capacity, base design, all four truths | 10 % |
| D3 | Rc: at 0.020 uncertainty of 25 % or less; at 0.001 upper end below 0.005 | both |
| D4 | The plan's slope result, corrected as if Rc were 0.001, when it is 0.020; noise-free, both k | 5 % error in k |
| D5 | Hottest rod in the planned 5 h run at 4 W, room 22 C, k 0.15, Rc 0.020 | 75 C |

If D4 or D5 fails, docs/BENCH_TEST_PLAN.md is changed before any measurement, and the change is named in the result.

## Claim boundaries
May say: what this rig could separate if the model and the assumed errors are right. May not say: that it will; anything about real sand; "validated". Uneven filling and moisture are not in the error list.
