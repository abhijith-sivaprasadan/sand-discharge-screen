# Gate 8 - benchmark against the published Solstice prototype study (pre-registered 24 Dec 2026, before the Gate 8 code)

Question: a 0.5 m sand cube with a serpentine pipe holds plenty of heat. How fast can it actually deliver that heat, and what limits it?

Reference: Nagentra, Lund University, June 2026, a CFD study (Fluent 2022) of a prototype store designed by Solstice AB. Public document.
The geometry is as published there and may have changed since. This is a **benchmark against published CFD**, not a comparison with measurements.

## Reference data (data/nagentra2026.json)
- Fixed-wall study: thermal oil, two- and three-layer serpentine, 12/16/20 mm, Re 1407-5629 (24 rows); air at 1 and 20 bar, 20 mm (4 rows).
- Transient study, three-layer, 20 mm, sand at 585 K: oil 0.24 m/s from 333.15 K; air 9.7 m/s at 20 bar from 300 K; 1899 s; outer walls adiabatic.
  Mean sand temperature at the end 570 K (oil) and 569 K (air). Outlet temperature curves read from Figures 5.2 and 5.5 (about +/-1 K).

Checks on the reference itself, done before any model run:
- Q against m cp dT: air rows within 1 %; oil rows +3 to +10 %, except three-layer 16 mm Re 4221 at -14 %, which is excluded.
- Transient: the outlet curves integrate to a mean sand drop of 17.4 K (air) and 12.8 K (oil), against the stated 16 K and 15 K. The reference therefore carries about +9 / -15 % of its own.
- The text gives a settled air outlet of about 340 K; the figure ends at 323.5 K. The figure is used because it matches the energy balance.

## Model
- Pipe side, thesis constant properties. Straight runs: Gnielinski with Petukhov friction for Re >= 3000; Hausen developing flow, restarted after each bend, below 3000; the larger of the two is used from 2300 to 5700. Bends (d/D from the centreline diameter): Xin-Ebadian laminar below the Schmidt critical Re, else straight-pipe Nu x [1 + 3.6 (1 - d/D)(d/D)^0.8]. Length-weighted average.
- Pressure drop: laminar 64/Re or Petukhov in straights; bends White (laminar) or Ito, f = f_s [Re (d/D)^2]^0.05 (turbulent). 20 bar air: density varies along the pipe with ideal gas, including acceleration.
- Coupled: the pipe is marched in 40 segments, each with its own radial sand cell (finite volume, backward Euler), fluid quasi-steady. Pipe wall resistance and contact resistance zero, because the thesis reports neither.
- Buried pipe length 6.9 m (7.3 m less 0.2 m of each 0.6 m leg outside the cube: our reading of the drawing). Band 6.1 to 7.3 m reported. Cell radius from equal sand volume.
- Sand as in the thesis: 1700 kg/m3, 1300 J/kgK, 0.15 W/mK.

## Pass/fail
| ID | Criterion | Tolerance |
|---|---|---|
| G8-A1 | Air heat rate, 4 rows | 10 % |
| G8-A2 | Air heat transfer coefficient, 4 rows | 25 % |
| G8-A3 | Oil average Nusselt number, 23 rows | 25 % |
| G8-A4 | Pressure drop, all 27 rows | 25 % |
| G8-B1 | Mean sand temperature drop at 1899 s, both fluids | 20 % |
| G8-B2 | Outlet temperature rise at 200, 400, 800, 1200, 1890 s, both fluids | 20 % |
| G8-C1 | Energy balance of the coupled model | 1e-9 relative |
| G8-C2 | Heat delivered at 1899 s, on halving cell size, segment length and time step | 1 % |
| G8-C3 | One segment with very high flow against `radial.simulate` | 0.5 % |

## What was already known when this was written
- **B1 is not blind.** `radial.simulate` with a uniform fluid temperature gave a drop of 13.7 to 19.0 K during planning. B2 has not been computed.
- **A4 is expected to fail.** Hand estimates of single rows gave straight-pipe friction alone at about 600 Pa for three-layer 1 bar air, against 369 Pa published, and about 200 Pa against 129 Pa for one oil row. The criterion stays as first proposed.
- A1 is weak: the published air outlet is within 14 to 47 K of the wall at 20 bar, so the heat rate is mostly fixed by the flow. A2 is the real test.

## Reported, not pass/fail
- Heat rate and steam against time, by two measures: (a) the thesis formula, heat divided by 2.59 MJ/kg; (b) only heat above steam temperature plus a 10 K pinch, for 1 and 5 bar steam.
- Run (a) from 773 K sand too, beside the published fixed-wall 45.6 kg/h, which used a 773 K wall.
- A 2-D cross-section of the cube with 15 pipes (100 mm x 120 mm pitch) against the single-cell model over 24 h at fixed pipe temperature, since neighbouring cells and the outer sand matter later on.

## Claim boundaries
May say: extends the published study by putting a number on the sand-side limit it identified; agreement or disagreement with published CFD.
May not say: that either model is right about the real prototype; anything about Solstice's current or undisclosed design; "validated".
