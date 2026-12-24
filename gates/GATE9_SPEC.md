# Gate 9 - measured sand, pipe and fins (pre-registered 24 Dec 2026, before the Gate 9 code)

Question: can a conduction model with sand properties taken from other papers predict how long a real sand store takes to charge and discharge through a pipe, and what fins are worth?

Reference: "Experimental Study of a Silica Sand Sensible Heat Storage System Enhanced by Fins", Energies 2024, 17, 5402 (open access). One vertical water pipe through a sand cylinder. **Measured data, embedded pipe, real silica sand**, but only 15 to 70 C.

## The experiment
- Sand cylinder 190.5 mm inner diameter, 305.8 mm high; central copper pipe 25.4 mm; 25.4 mm foam round it; 12.7 mm acrylic end plates; room 21 C.
- Copper fins 40 mm long: 10 annular (1.59 mm thick, 26.3 mm spacing), 20 annular (0.79 mm, 13.1 mm), 4 radial (1.59 mm), 8 radial (0.79 mm).
- Charge: from 21 C, water 70 C at 7.57 L/min, until the average of nine thermocouples reaches 57 C. Discharge follows at once: water 15 C at 3.79 L/min, until every thermocouple is below 25 C.
- Thermocouples 76.2, 41.3 and 6.6 mm in from the container wall (radius 19.1, 54.0, 88.7 mm), three of each, +/-0.5 C.

| Measured, fine sand | Plain | 10 annular | 20 annular | 4 radial | 8 radial |
|---|---|---|---|---|---|
| Charge [h] | 11.86 | 6.81 | 5.19 | 4.86 | 4.30 |
| Discharge [h] | 17.58 | 6.61 | 5.58 | 5.42 | 3.78 |

Coarse sand, plain: 13.36 h charge, 16.55 h discharge, so the sand grade alone moves the plain result by 6 to 13 %.

## Inputs
**The paper reports no conductivity, density or specific heat for its sand.** We use another silica sand and change nothing afterwards:
- Maskalunas et al. 2022, 99.6 % silica, 75-425 um: 1625 kg/m3; at 42 C (mid-range) k = 0.282 W/mK, cp = 757 J/kgK. Nominal case.
- Band for the plain pipe: k 0.24 to 0.33 W/mK (measured range of 1.4-1.7 t/m3 natural sands in Campanale and Moro, Sci. Rep. 2025, 15, 8352, widened to their maximum), same heat capacity.
- Copper 390 W/mK, 8900 kg/m3, 385 J/kgK. Acrylic 0.19 W/mK, foam 0.035 W/mK, outside film 8 W/m2K: handbook-type values, assumed.
- Loss coefficient to the room: side 1.10 W/m2K on the inner surface with foam and 6.35 mm acrylic wall (wall thickness assumed); ends taken with the same foam. The paper does not say whether the ends were insulated; a bare-end case is reported.
- Water film: correlations of Gate 8 (straight pipe). No contact resistance between sand and metal in the nominal case; 6.8e-4 m2K/W reported as a sensitivity.
- Fin joints to the pipe perfect. Thermocouples between annular fins at mid-gap; for radial fins midway between fins.

## Model
Two-dimensional conduction, finite volume, backward Euler. Annular fins: r-z slice from fin mid-plane to mid-gap. Radial fins: r-theta slice from fin mid-plane to mid-angle. Plain: radial. End losses are spread over the height in all cases. Charge is run first and the discharge starts from that temperature field.

## Pass/fail
| ID | Criterion | Tolerance |
|---|---|---|
| G9-M1 | Plain pipe discharge time | 25 % |
| G9-M2 | Plain pipe charge time | 25 % |
| G9-M3 | Ranking of the five discharge times; 20 annular and 4 radial (3 % apart) count as a tie | exact |
| G9-M4 | Reduction in discharge time against plain, each fin case | 10 percentage points |
| G9-V1 | Energy balance, all cases | 1e-9 relative |
| G9-V2 | Discharge time on halving cells and time step | 2 % |
| G9-V3 | Solver without fins against `radial.simulate` | 0.5 % on t50 |

Known when written: the measured times above. No model has been run for this geometry.

## Claim boundaries
May say: comparison with measurements at 15-70 C, sand properties borrowed from another silica sand. May not say: validated; anything above 70 C, where radiation between grains raises conductivity; anything about air as the fluid.
A failure is reported as measured. Finding the conductivity that would fit is allowed as a clearly labelled diagnostic, never as a pass.
