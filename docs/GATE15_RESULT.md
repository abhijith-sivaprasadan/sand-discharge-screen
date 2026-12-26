# Gate 15 result - can the bench test tell the sand from the contact?

Spec: gates/GATE15_SPEC.md (committed first). Code: run_gate15.py. Raw: results/gate15.json. **Simulation only; nothing has been measured.**

**Outcome: the rig can do it, but the analysis as planned could not. FAILED on two of eight criteria (D4, D5), and the bench plan was changed because of it.**

| Criterion | Result | Limit | |
|---|---|---|---|
| V1 quick estimate against 40 full fits | 20 % | 30 % | pass |
| V2 derivative steps / V3 mesh and time step | 0.03 % / 1.5 % | 5 % | pass |
| D1 conductivity, rod and sand sensors together | 3.4 % | 10 % | pass |
| D2 heat capacity | 5.3 % | 10 % | pass |
| D3 contact: at 0.020 / upper end at 0.001 m2K/W | 4.6 % / 0.0018 | 25 % / 0.005 | pass |
| **D4 planned slope method with a poor contact** | **12 % low** | 5 % | **FAIL** |
| **D5 hottest rod at 4 W, poor sand and poor contact** | **80 C** | 75 C | **FAIL** (expected, see spec) |

Uncertainties are 95 %, worst of four assumed sands.

## What each measurement is worth
Conductivity 0.28 W/mK, contact 0.020 m2K/W:

| Design | Conductivity | Heat capacity | Contact |
|---|---|---|---|
| **Rod and three sand sensors, 5 h** | 3.4 % | 5.3 % | 3.9 % |
| Sand sensors only (the old fit) | 5.2 % | 5.6 % | 70 % |
| Rod only | 5.4 % | 34 % | 6.5 % |
| Heater power not known | 10 % | 11 % | 11 % |
| 1 h / 10 h instead of 5 h | 4.3 / 3.0 % | 9.9 / 4.3 % | 5.1 / 3.4 % |
| Any one sand sensor lost | up to 3.6 % | up to 7.8 % | up to 4.0 % |

1. **The rod sensor separates the contact; the sand sensors separate the heat capacity.** Neither set does both.
2. **Power makes the difference Gate 14 lacked.** Without it the conductivity is 3 to 5 times less certain, and even that relies on knowing the rod's heat capacity.
3. **More hours add little.** One hour already gives the conductivity within 4.3 %. One failed sand sensor does not spoil a run.
4. **A good contact cannot be measured precisely** (57 to 85 % at 0.001), only shown to be small. That is enough here.

## Changes to the bench plan
- **D4:** the main result is now a joint fit of rod and sand sensors, which also returns the contact. The slope is a cross-check, corrected with the fitted contact. `analyse_bench.py` does both; a test with a poor contact, a sensor 0.4 mm out of place and power 1 % off recovers the conductivity within 4 %.
- **D5:** runs start at 3 W. The hottest case then reaches 66 C, and the conductivity stays within 3.7 % (worked out after the failure, not a criterion).

## Claim boundaries
May say: what this rig could separate if the model and the assumed errors are right. May not say: that it will; anything about real sand; "validated". Uneven filling, moisture and a rod sensor that reads between rod and sand are not in the error list, and the last would look like contact.
