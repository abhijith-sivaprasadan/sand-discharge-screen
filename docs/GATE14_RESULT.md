# Gate 14 result - what can the Gate 9 measurements tell apart?

Spec: gates/GATE14_SPEC.md (committed first). Code: src/sdscreen/identify.py, run_gate14.py. Data: data/fins2024_curves.csv. Raw: results/gate14.json.
Reference: Energies 2024, 17, 5402 (CC BY 4.0), temperature curves read off figures 5, 8, 9, 11 and 13. Where curves overlap, some were matched to their sensor by hand.

**Outcome: FAILED on the held-out fin cases. The plain pipe can be fitted, but the fit does not carry over to fins.** What fits the plain pipe is a large extra resistance next to the pipe. Changing only the sand or only the heat loss does not explain it.

| Criterion | Result | Limit | |
|---|---|---|---|
| V1 energy balance / V2 same as Gate 9 | 6e-12 / 7e-16 | 1e-9 / 1e-6 | pass |
| V3 grid and time step | 0.26 K | 0.3 K | pass |
| V4 made-up data, k / heat capacity | 3.0 % | 10 % | pass |
| D1 curves read twice | 0.07 K | 0.5 K | pass |
| P1 plain pipe, five unknowns | 1.4 K | 2 K | pass |
| P2 held out, 20 annular fins | 8.3 K | 3 K | **FAIL** |
| P2 held out, 8 radial fins | 6.6 K | 3 K | **FAIL** |

## The curves and the printed times do not match the stated end conditions
| | Average at printed end of charge (text: 57 C) | Highest at printed end of discharge (text: 25 C) | All below 25 C | Printed discharge |
|---|---|---|---|---|
| Plain | **47.8 C** | 22.2 C | 9.6 h | 17.6 h |
| 10 annular | 57.7 C | 23.2 C | 4.4 h | 6.6 h |
| 20 annular | 56.7 C | 22.1 C | 3.5 h | 5.6 h |
| 4 radial | 57.0 C | 22.0 C | 3.9 h | 5.4 h |
| 8 radial | 56.8 C | 22.0 C | 2.6 h | 3.8 h |

We cannot say why; only the authors' raw data could. It changes how Gate 9 should be read:
- Gate 9 said heat loss had been over-estimated because the store reached 57 C. The plotted plain-pipe store never did. **That diagnosis is withdrawn**, and so is the fitted 0.19 W/mK that rested on zero loss. The plain-pipe curves allow 0.5 to 1.35 times the handbook loss.
- Gate 9 predicted 6.8 h to 25 C. Against 9.6 h from the curves that is 29 % short instead of 61 %, still outside its 25 % limit. **Gate 9 stays failed.**

## Plain pipe: one cause at a time
| Freed, all else as Gate 9 | RMS error | Verdict |
|---|---|---|
| Nothing | 4.5 K | |
| Heat loss | 4.3 K | ruled out as sole cause |
| Heat capacity | 3.6 K, at the search limit | ruled out as sole cause |
| Sand conductivity | 3.6 K | ruled out as sole cause |
| Sensor sheath conduction | 3.005 K | ruled out by a hair (limit 3) |
| **Contact resistance at the pipe** | **1.6 K** | **explains the plain pipe** |

- Every pair within the 2 K limit includes contact resistance. Contact with conductivity and contact with heat capacity cannot be told apart (chi-squared 37.2 and 37.4).
- The best value, 0.025 m2K/W, is about 37 times the 6.8e-4 used as a sensitivity in Gate 9. It equals about 7 mm of extra sand. That is too large for simple contact. Read it as "something near the pipe", such as loose sand or an inner sensor further out than stated. Those would look the same here.

## What the plain-pipe curves pin down
| Quantity | Range | Identified? |
|---|---|---|
| k / heat capacity | 2.0-2.8e-7 m2/s | yes, narrowly |
| Loss / k | 2.4-3.6 (multiple of Gate 9 per W/mK) | yes, narrowly |
| Conductivity k | 0.18-0.48 W/mK | **no** |
| Heat capacity | 0.9-1.7 MJ/m3K, the whole search | **no** |
| Heat loss | 0.5-1.35 | **no** |
| Contact resistance | 0.010-0.030 m2K/W, upper search limit | **no**, but not zero |

This is what the spec expected: temperatures alone give ratios, not k itself. The two "yes" verdicts are fragile. The best fit is worse than the assumed errors (chi-squared 31 for 13 degrees of freedom). If the errors are enlarged to match, both ranges pass the factor of 1.5 and neither counts as identified.

## Fins
- With the plain-pipe fit, the finned stores discharge far too slowly: RMS 5.3 to 8.5 K. Gate 9 values, which miss the plain pipe, do better on fins (3.5 to 5.5 K). **No single set of sand and contact values here fits both.**
- Fin joint resistance and sensor place do not repair it. Even the two cases they were fitted to stay at 6.3 K (10 annular) and 3.2 K (4 radial). We therefore cannot say which of the two matters.

## After the fact (not in the spec, not counted)
All sensors start 3 to 4 K above the stated 21 C room and end the discharge about 4 K above the water. Two explanations were tried, plus contact resistance on the pipe but not on the fins:

| Assumption | Plain, contact only | Plain, five unknowns | Held out: 20 annular / 8 radial |
|---|---|---|---|
| As planned | 1.6 K | 1.4 K | 8.3 / 6.6 K |
| Sensors all read high by the starting difference | 2.6 K | 1.3 K | 6.9 / 5.5 K |
| Room as warm as the starting sand | 1.2 K | 1.0 K | 7.4 / 6.1 K |

Contact on the pipe only changes the held-out figures by at most 0.5 K. Nothing brings the fins within 3 K. In both variants k / heat capacity stays inside the range above, but loss / k does not, so that ratio depends on trusting the stated room temperature.

The first run of the fits stopped early in places: some fits with more unknowns came out worse than fits with fewer. The fitting step was corrected and everything rerun. No verdict on a criterion changed.

## What it means
1. **These data cannot give the sand's conductivity.** Anything from 0.18 to 0.48 W/mK fits. A test must also measure heat input, which the paper's power plot cannot supply: its water sensors are good to 0.29 K each, about 200 W, and the plotted charging power is about 300 W.
2. **Measure close to the pipe.** The largest mismatch sits between the water and the first sensor. The planned bench test measures heater power and rod temperature directly, so it can separate the sand from the contact.
3. **The fin model stays unconfirmed**, as Gate 10 already states.
4. The authors offer their raw data on request. That would settle the end conditions, and is the next step that costs least.

## Claim boundaries
May say: which causes fit these curves under this model. May not say: validated; that any fitted value is a measured property; that the paper is wrong; anything above 70 C. Height effects, moisture and uneven filling were not modelled and cannot be ruled out.
