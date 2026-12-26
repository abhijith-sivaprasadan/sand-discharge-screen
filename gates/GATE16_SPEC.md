# Gate 16 - do the design conclusions survive what Gate 14 found? (written 26 Dec 2026, committed before any Gate 16 code)

Question: Gates 10 to 12 assumed 0.30 W/mK and perfect contact between sand and metal. Gate 14 could not pin the conductivity down and pointed to a large resistance next to the pipe. Which conclusions hold over that whole range, and how much pipe would the worked case need?

## Known when written
- All results of Gates 10 to 14. Gate 12 already showed that sand of 0.19 W/mK loses pressure at 7.1 h, so **R3 is expected to fail.**
- No Gate 10, 11 or 12 case has been run with contact resistance on the pipe.

## Model
Gates 10, 11 and 12 unchanged, plus a resistance between sand and metal on the pipe and, in half the samples, on the fin faces too. No new physics otherwise. The worked case stays: 45.6 kg/h of 5 bar steam (30 kW) for 8 h, store at 600 C, half-spacing 75 mm, plain pipe or 8 radial fins.

## Range
| Input | Range | Basis |
|---|---|---|
| Conductivity | 0.15-0.50 W/mK | Gate 10 literature range; covers Gate 14's 0.18-0.48 |
| Heat capacity | 0.85-1.15 x Gate 10 | assumed |
| Fin joint | 0-0.001 m2K/W | Gate 10 "poor joint" |
| Contact, level A | 0 | Gates 10 to 12 |
| Contact, level B | the Gate 14 range, 0.010-0.030 m2K/W at about 40 C, taken as an air gap and moved to 400 C | see below |
| Contact, level C | 0.010-0.030 m2K/W, unchanged | worst case |

Level B: gap width = Rc x 0.026 W/mK, about 0.26 to 0.78 mm. At 400 C the resistance is 1 / (0.051 / gap + 4 x 0.5 x 5.67e-8 x 673^3). Air conductivity and the 0.5 for radiation are handbook-type values, assumed.

**Moving Gate 14 to this case is an assumption**: other sand, other rig, 15-70 C. Levels B and C ask "what if", they do not predict.

Samples: 32 per level from one Sobol sequence (seed 16), the same for each level. All 96 go through the Gate 10 model. The first 8 of each level go through the Gate 11 loop and the Gate 12 control simulation.

## Conclusions tested
| ID | Conclusion | Holds in a sample if |
|---|---|---|
| R1 | Fins save pipe (Gates 10, 11) | 8 radial fins need at least 15 % less pipe than plain, Gate 10 model |
| R2 | An atmospheric loop is workable (Gate 11) | finned pipe at most 25 % longer than with a 10 bar loop, and fan average at most 5 % of steam heat; flow capped at 2x in both |
| R3 | 5 % more pipe removes the pressure loss (Gate 12) | 103.7 m keeps 4.5-5.4 bar for 8 h of changing demand |
| R4 | The controller is fine if the pipe is right | the length for that sample's own sand plus 5 % keeps 4.5-5.4 bar for 8 h |
| R5 | Temperature is the strongest lever (Gate 10) | tested over all 96: longest / shortest pipe at 600 C is below the 7.1 that 312 to 1000 C gives |

Verdict: **robust** if it holds in every sample tested; **conditional** if in at least half, naming what breaks it; **not supported** otherwise. For R5, robust or not supported.

Reported without a limit: pipe length range per level, share of usable heat delivered, fan power, hour at which pressure is lost, and which input moves the length most (each input low and high, others mid-range).

## Pass/fail
| ID | Criterion | Limit |
|---|---|---|
| V1 | Contact set to zero gives the Gate 10 metres per kW and the Gate 11 finned atmospheric length | 1e-6 and 0.3 % |
| V2 | Plain pipe: contact adds exactly Rc / (2 pi r) per W/m | 1e-6 relative |
| V3 | Energy balance, all loop and control runs | 1e-6 |
| V4 | Finer grid and half time step, finned pipe with level C contact, metres per kW | 1 % |
| V5 | Control runs use a 5 s step: hour of pressure loss against 2 s, Gate 12 case B | 0.05 h |
| R1-R5 | Verdict is "robust" | each |

A conclusion that is not robust counts as failed here, and is reworded in the README and design note.

## Claim boundaries
May say: which design conclusions depend on the sand and contact, and how strongly, in this model. May not say: a confidence interval (the ranges are not probabilities); that a unit would need these lengths; anything about Solstice's design; "validated".
