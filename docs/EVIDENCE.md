# What is supported, what failed, and what is still open

Kept short on purpose. Details and limits are in each gate's result file.

Each claim, with its status, limits and checked numbers, is in the [claim registry](CLAIMS.md).

## What each gate found
The question, inputs and pass limits of each gate were committed before its code was run. Gate 13 is the exception: it is exploratory, with its limits written down alongside the code.

| Gate | Compared with | Result |
|---|---|---|
| [8](GATE8_RESULT.md) | Published CFD of the Solstice prototype (Lund University, 2026) | **Failed overall.** Coupled sand and fluid model passes: outlet temperature rise within 15 %. Oil heat transfer and pressure drop do not match |
| [9](GATE9_RESULT.md) | Measured sand store with plain and finned pipe, 15-70 C (Energies 2024, 17, 5402) | **Failed.** Discharge time, charge time and fin ranking all missed |
| [10](GATE10_RESULT.md) | Closed form and independent finite elements | Passed. Compares design options; does not predict a unit |
| [11](GATE11_RESULT.md) | Closed forms, Gate 8 and Gate 10 models, design limits | Passed. Air loop, steam generator, fan, pipe wall and pressure-rule screening for one worked case |
| [12](GATE12_RESULT.md) | CoolProp, Gate 11, pressure limits | **Failed on one of nine:** constant demand lasts 5.8 % longer than Gate 11 (limit 5 %). Pressure, temperature, level and trip criteria pass |
| [13](GATE13_RESULT.md), exploratory | Gates 7 and 8, a separate solver | Solver agrees within 0.4 %. Temperature-dependent sand properties shift discharge and charge times by only 3 to 5 % |
| [14](GATE14_RESULT.md) | Temperature curves from the Gate 9 experiment | **Failed.** Fits the plain pipe within 1.4 K, but misses held-out fin cases by 7 to 8 K. Shows which causes the data can and cannot separate |
| [15](GATE15_RESULT.md) | Simulated bench runs with realistic errors | **Failed on two of eight.** The rig can separate sand from contact, but not with the analysis and power first planned; the plan was changed |
| [16](GATE16_RESULT.md) | Gates 10 to 12 rerun over the range of sand and contact | **Failed on one of five conclusions:** 5 % spare pipe is not enough. Fins, atmospheric loop, controller and temperature conclusions hold throughout |
| [17](GATE17_RESULT.md) | Gate 11, mirrored discharge, daily targets | **Failed on three of eight.** Repeated days give 7.0 h of steam, not 8; the charging air is too hot for the fan and costs too much fan power |
| [18](GATE18_RESULT.md) | 120 made-up bench campaigns | **Failed on three of ten.** The prediction test for the bench now exists. Its first pass limit could not see the contact and was replaced; the new limits find wrong models but still reject about 1 good rig in 9 |
| [4](GATE4_RESULT.md), [6](GATE6_RESULT.md), [7](GATE7_RESULT.md) | Analytic series, finite elements, MATLAB, OpenModelica | Passed. The basic conduction solver agrees with four other methods within 0.1 % |
| [5](GATE5_RESULT.md) | Analytic limits, steam tables | Passed: pressure drop, heat exchanger, steam duty, standby loss |
| 1, [2](GATE2_RESULT.md), [3a](GATE3A_RESULT.md), [3b](GATE3B_RESULT.md) | Packed beds with gas blown through (Sandia/Planet A, DLR/RWTH) | **Failed.** Kept as a record; a different concept from a buried pipe |

## Explanations for the Gate 9 miss
| Explanation | Status |
|---|---|
| Conductivity, heat capacity or heat loss alone | Contradicted for the plain pipe |
| Sensor sheath alone | Contradicted, only just |
| Resistance next to the pipe | Supported for the plain pipe; does not carry over to fins |
| Fin joint, or sensor place between fins | Inconclusive; neither repairs the fin cases |
| Stated end conditions differ from the plotted curves | Seen in the figures; cause unknown without the raw data |
| Height effects, moisture, uneven filling | Not investigated |

**Decision on the model: no change.** The contact that fits the plain pipe makes the finned predictions worse, so building it in would not be an improvement. It is carried as an uncertainty instead (Gate 16). The bench test, or the authors' raw data, could change this.

## Recorded failures
Each one runs as a strict expected failure in the test suite: if it ever starts to pass, the suite goes red.

| Gate | Failed criterion | Kind | What it affects | What would settle it |
|---|---|---|---|---|
| 2 | D: first-order scheme above 2 % (3 cases) | numerical | Packed-bed model only | Done differently in 3b; kept as a record |
| 3a | D2b, D2c: unstable on the fine grid (1 test) | numerical | Packed-bed model only | Replaced by 3b |
| 3b | D3c convergence rate (2 cases), S overshoot (1 case) | numerical | Packed-bed model only | Not pursued; different concept |
| 8 | A3 oil heat transfer | model against CFD | Oil circuits; not used later | A measurement |
| 8 | A4 pressure drop | model against CFD | Fan power, likely too high | Pressure drop of one serpentine |
| 9 | M1 discharge, M2 charge | model against measurement | Any absolute time or length | Bench test, or the authors' raw data |
| 9 | M3 fin ranking, M4 fin benefit | model against measurement | Choice of fin type | Bench test with fins |
| 12 | D5 constant demand 5.8 % longer | criterion too tight | Nothing further | Explained by heat in the pipe steel |
| 14 | P2 held-out fins (2 cases) | model against measurement | Fin predictions | Bench test with fins |
| 15 | D4 slope method, D5 rod temperature | bench design | The old bench plan | Plan changed before any measurement |
| 16 | R3 5 % pipe margin | design conclusion | Pipe sizing in Gate 12 | Measure the sand first |
| 17 | D1 daily steam hours | design conclusion | Pipe sizing in Gate 11 | More pipe or less heat loss |
| 17 | D2 fan air, D4 electricity | design conclusion | Charging through the air loop | Another way of charging |
| 18 | D1, D4 first limit for run 5 | bench design | The old bench plan | Limit replaced before any measurement |
| 18 | E1 good rig rejected too often | bench design | How a failed run 5 is read | Repeat the run; steadier room |

Gate 2 also failed criterion A (its uncertainty band missed the measurements). It needs the DLR data and is reported in its result file, not in this suite.
