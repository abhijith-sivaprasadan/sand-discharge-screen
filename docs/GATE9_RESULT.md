# Gate 9 result - measured sand, pipe and fins

Spec: gates/GATE9_SPEC.md (committed first). Code: src/sdscreen/fins.py, run_gate9.py. Raw: results/gate9.json.
Reference: Energies 2024, 17, 5402. Measurements: silica sand, embedded water pipe, copper fins, 15 to 70 C.

**Outcome: FAILED. With sand properties borrowed from another silica sand, the model does not predict this experiment.** The solver itself passes its checks; the inputs and assumptions are what fail.

| Criterion | Result | Limit | |
|---|---|---|---|
| M1 plain discharge | 6.8 h predicted, 17.6 h measured (-61 %) | 25 % | **FAIL** |
| M2 plain charge | never reaches 57 C predicted, 11.9 h measured | 25 % | **FAIL** |
| M3 ranking | annular predicted faster than radial; measured the other way | exact | **FAIL** |
| M4 fin benefit | annular within 9 points, radial 23 and 28 points too low | 10 points | **FAIL** |
| V1 energy balance / V2 convergence / V3 plain cell | 1.5e-11 / 0.6 % / 0.04 % | 1e-9 / 2 % / 0.5 % | pass |

| Hours | Plain | 10 annular | 20 annular | 4 radial | 8 radial |
|---|---|---|---|---|---|
| Discharge, measured | 17.58 | 6.61 | 5.58 | 5.42 | 3.78 |
| Discharge, predicted | 6.82 | 3.20 | 2.66 | 4.03 | 3.03 |
| Charge, measured | 11.86 | 6.81 | 5.19 | 4.86 | 4.30 |
| Charge, predicted | never | 2.07 | 1.64 | 3.76 | 2.25 |

No sensitivity in the spec rescues it: conductivity 0.24 to 0.33 W/mK gives 7.3 to 6.3 h plain discharge, contact resistance changes it by 0.5 %, bare end plates make it worse.

One slip on our side: the first run used a side loss of 1.37 W/m2K instead of the 1.10 in the spec. It was corrected to the spec before recording. Every criterion failed either way.

## Diagnosis (a fit, not a prediction)
> **Withdrawn on 25 Dec 2026.** The paper's plotted curves show the plain store at about 48 C, not 57 C, when charging ended, so the case below for a smaller heat loss and 0.19 W/mK no longer holds. See [Gate 14](GATE14_RESULT.md). The outcome above is unchanged; the original text is kept.

- **Heat loss was over-estimated.** The real store did reach 57 C, so it lost much less heat than foam-and-acrylic handbook values imply, or the thermocouples read warm along their steel sheaths. The paper does not let us separate the two.
- **The sand conducts less than the borrowed value.** With no loss, one apparent conductivity, 0.19 W/mK (diffusivity 1.5e-7 m2/s), matches both plain-pipe times within 6 %: 12.1 h and 16.6 h. The borrowed value was 0.28. Only the diffusivity is identified, since density was not reported either.
- **It does not carry over to the fins.** With the fitted values the annular cases still charge about 2.7 times too fast (2.4 h against 6.8 h), while the radial cases discharge 33 to 35 % too slowly. Imperfect fin joints and the unreported thermocouple angle relative to the fins could both do this. We have no evidence to choose.

## What it means for design
1. **Sand conductivity must be measured for the sand actually used, packed as it is packed.** Borrowing it cost a factor of 2.6 in discharge time here (with the loss assumption). The apparent 0.19 W/mK is also closer to the 0.15 in the published Solstice study than to the 0.28 we borrowed.
2. **The measured benefit of fins is real and large**, 62 to 79 % shorter discharge for the same copper. That comes from the experiment, not from our model.
3. **Our fin model is not confirmed.** Gate 10 may use it to compare options, but any fin figure must carry this failure with it.

## Claim boundaries
May say: tested against measurements and failed; the apparent conductivity that fits the plain pipe. May not say: validated; that 0.19 W/mK is a measured property of that sand; anything above 70 C.
