# Gate 16 result - do the design conclusions survive what Gate 14 found?

Spec: gates/GATE16_SPEC.md (committed first). Code: run_gate16.py. Raw: results/gate16.json. **Simulation only.**

**Outcome: four of five design conclusions hold in every case tried. One does not: 5 % more pipe is not enough. FAILED on R3.**

| Conclusion | Holds in | Verdict |
|---|---|---|
| R1 Fins save at least 15 % of the pipe | 96 of 96 (saving 21 to 53 %) | robust |
| R2 An atmospheric air loop is workable | 24 of 24 (at most 12 % longer than at 10 bar, fan at most 2.7 %) | robust |
| **R3 5 % more pipe removes the pressure loss** | **11 of 24** | **not supported, FAIL** |
| R4 The controller holds pressure if the pipe is sized for its own sand, plus 5 % | 24 of 24 | robust |
| R5 Temperature is the strongest lever | sand and contact change the pipe 2.1 times at most, temperature 7.1 times | robust |

| Check | Result | Limit |
|---|---|---|
| V1 no contact: Gate 10 / Gate 11 length | 0 / 0.02 % | 1e-6 / 0.3 % |
| V2 contact on plain pipe | 5e-13 | 1e-6 |
| V3 energy balance | 2e-12 | 1e-6 |
| V4 grid and step / V5 control step | 0.09 % / 0.0006 h | 1 % / 0.05 h |

## Pipe for 30 kW of steam over 8 h, store at 600 C
| Contact next to the pipe | Plain, ideal | 8 radial fins, ideal | 8 radial fins, atmospheric loop |
|---|---|---|---|
| A: none | 97-172 m | 74-104 m | 91-112 m |
| B: Gate 14's gap, moved to 400 C | 105-180 m | 74-105 m | 92-113 m |
| C: Gate 14's values unchanged | 118-200 m | 74-107 m | 92-115 m |

Conductivity 0.15-0.50 W/mK, heat capacity +/- 15 %, fin joint good to poor. "Ideal" is Gate 10 with 32 samples per row; the loop column has 8.

1. **Fins protect against a poor contact.** From none to the worst contact, plain pipe needs 29 % more length and finned pipe 3 %. The fins reach past the poor layer with far more surface.
2. **With fins, conductivity and heat capacity matter equally**, each moving the length by 22 to 25 %. For plain pipe conductivity dominates (66 %). Measuring heat capacity is therefore worth the effort.
3. **The control is not the weak point; the pipe length is.** Every pressure loss came from the fan reaching its limit, between 6.4 and 7.5 h. With the pipe sized for its own sand, pressure stayed above 4.75 bar throughout.
4. **Margin.** The worst of the 24 cases needed 121 m including the 5 %, which is 22 % more than Gate 12's 98.7 m. The wider set of 96 reaches 5 % further. Sizing before the sand is measured needs roughly **a quarter more pipe, not 5 %**.

## How far to trust the fin results
Gate 9 ranked the fins wrongly and Gate 14 failed on the held-out fin cases. R1 and point 1 rest on that same fin model. They say the conclusion does not depend on sand or contact values, **not that the fin model is right**. Moving Gate 14's contact from 15-70 C, another sand and another rig to this case is an assumption.

## Claim boundaries
May say: which design conclusions depend on sand and contact, in this model. May not say: a confidence interval (the ranges are not probabilities); that a unit would need these lengths; anything about Solstice's design; "validated".
