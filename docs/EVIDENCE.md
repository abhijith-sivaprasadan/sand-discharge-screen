# What is supported, what failed, and what is still open

Kept short on purpose. Details and limits are in each gate's result file.

## Claims and their support
| Claim | Kind of support | Gate | Limit of the claim |
|---|---|---|---|
| Conduction solver is numerically right | Verified against four other methods | 4, 6, 7 | Says nothing about real sand |
| Coupled sand and air model follows the published prototype CFD | Compared with a simulation, not a measurement | 8 | Oil heat transfer and pressure drop do not match |
| Model predicts a measured store | **Not supported** | 9, 14 | Failed on time, ranking and held-out fins |
| The plain-pipe miss points to a resistance near the pipe | Fitted to published curves | 14 | Could also be loose sand or a misplaced sensor |
| The published curves can give the sand's conductivity | **Not supported:** 0.18-0.48 W/mK all fit | 14 | Needs measured heat input |
| The bench rig can separate sand from contact | Simulated | 15 | Nothing measured yet |
| Fins save pipe; atmospheric loop is workable; temperature is the strongest lever | Holds over the whole range of sand and contact tried | 10, 11, 16 | Rests on the fin model that failed Gates 9 and 14 |
| Fan and bypass control holds steam pressure | Simulated; holds if the pipe suits the sand | 12, 16 | No hardware |
| 5 % more pipe is enough margin | **Not supported:** fails in 13 of 24 cases | 16 | About a quarter more covers one discharge; repeated daily with hot-air charging, up to half more (Gate 17) |
| The worked case gives 8 h of steam every day | **Not supported:** about 7 h | 17 | 10 to 15 % more pipe restores it for the sand assumed |
| The Gate 11 air loop can also charge the store | **Not supported:** 600 C at the fan | 17 | Heating at the pipe avoids it |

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

Gate 2 also failed criterion A (its uncertainty band missed the measurements). It needs the DLR data and is reported in its result file, not in this suite.
