# Gate 14 - what can the Gate 9 measurements tell apart? (written 25 Dec 2026, committed before any Gate 14 code or curve reading)

Question: Gate 9 failed. Which explanations do the published measurements support, which do they rule out, and which can they not separate? Gate 9 itself stays failed whatever comes out here.

Reference: Energies 2024, 17, 5402 (CC BY 4.0), as in Gate 9. Gate 9 used only the printed charge and discharge times. This gate uses the plotted temperature curves: figures 5, 8, 9, 11 and 13, fine sand, five cases.

## Known when written
- All Gate 9 results, and the figures looked at by eye. Nothing has been digitised or fitted.
- By eye, the plain-pipe curves do not meet the end conditions stated in the text: the nine sensors average about 48 C at the printed end of charge (text: 57 C), and the discharge curves pass 25 C well before the printed 17.6 h. The sand starts nearer 25 than 21 C, and the discharge water is nearer 16 than 15 C.
- Gate 9 concluded that heat loss had been over-estimated because "the real store did reach 57 C". If the curves are right, that argument falls.
- The three sensor sets are 90 degrees apart (figure 2), so in the radial-fin cases all sit at the same angle to a fin. That angle is not given.

## Data
Read off the figures: nine sensors and the inlet water, at fixed times, charge and discharge. The three heights at each radius are averaged, because the model has no height. Error of each averaged curve: the larger of 1 K and half the spread between the three heights. Neighbouring points on a curve are not independent, so each curve counts as **three** independent points however many are read.

| ID | Check | Limit |
|---|---|---|
| D1 | Same curve read twice with different window widths | 0.5 K, 95 % of points |
| D2 | Report, no limit: average at printed end of charge, highest at printed end of discharge, time at which all sensors pass 25 C | - |

## Model
Gate 9 equations and geometry. Start temperature and water temperature from the plots; charge runs for the printed time, then discharge from that field. Unknowns, with the ranges searched:

| Unknown | Range | Gate 9 value |
|---|---|---|
| Sand conductivity k | 0.08-0.60 W/mK | 0.282 |
| Sand heat capacity | 0.9-1.7 MJ/m3K | 1.23 |
| Heat loss, multiple of Gate 9 | 0-5 | 1 |
| Contact resistance, sand to metal (pipe and fin faces) | 0-0.03 m2K/W | 0 |
| Sheath length: a sensor reads the sand temperature averaged outwards along its steel sheath, weight exp(-s/length), room temperature beyond the wall | 0-30 mm | 0 |
| Fin joint resistance, fin to pipe | 0-0.01 m2K/W | 0 |
| Sensor place between fins, 0 at the fin, 1 mid-way; one value per fin case | 0-1 | 1 |

**Expected before any run:** scaling k, heat capacity, loss, film and 1/contact together leaves every temperature unchanged. Temperatures alone can therefore give k / heat capacity and loss / k, but not k itself, except weakly through the known water film.

## Steps
1. **Plain pipe, one cause at a time.** From Gate 9 values, free one unknown only; then pairs; then all five.
2. **Profiles.** For each unknown, and for k / heat capacity and loss / k, the range that raises chi-squared by at most 3.84 with all others refitted.
3. **Fins, predicted.** The step 1 fit, joints perfect, sensors mid-way, against all four fin cases.
4. **Fins, explained.** Sand values held at step 1. Free joint resistance, sensor place, or both, on **10 annular and 4 radial** only. Joint resistance is one value for both.
5. **Held out.** Predict **20 annular and 8 radial** with nothing refitted. Sensor place cannot carry over between cases, so it is reported as the band from 0 to 1, and the test uses the value fitted to the case of the same fin type.

## Rules for the verdicts
- *Explains the plain pipe:* RMS error at most 2 K. *Ruled out as sole cause:* RMS above 3 K.
- *Cannot be told apart:* two explanations with the same number of unknowns within 4 in chi-squared.
- *Identified:* the step 2 range spans less than a factor of 1.5 and touches no search limit. Otherwise not identified.

## Pass/fail
| ID | Criterion | Limit |
|---|---|---|
| V1 | Energy balance, all cases | 1e-9 relative |
| V2 | New options off: same result as Gate 9 `cycle` | 1e-6 relative |
| V3 | Finer grid and half time step, every compared temperature, plain and one of each fin type | 0.3 K |
| V4 | Made-up data from known values plus 0.5 K noise: k / heat capacity recovered | 10 % |
| P1 | Plain pipe, all five unknowns free | RMS 2 K |
| P2 | Held-out fin cases (step 5), each | RMS 3 K |

## Claim boundaries
May say: which causes fit these curves under this model. May not say: validated; that a fitted value is a measured property; anything above 70 C. A cause that is not in the table (height effects, moist sand, uneven filling) cannot be ruled out. Reading curves off a figure adds error that the authors' raw data would not have. A failure is reported as measured.
