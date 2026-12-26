# Gate 17 - can the store do it again tomorrow? (written 26 Dec 2026, committed before any Gate 17 code)

Question: Gates 10 to 12 and 16 all start from sand at an even 600 C and discharge once. A real store is recharged in a limited time, through some heater, and loses heat. Does the worked case still give 8 h of steam every day, and what does that need?

## Known when written
- All results of Gates 8 to 16. No repeated cycle and no charging has been run at this size.
- Sand that is slow to give heat is as slow to take it, so a shortfall is likely. Its size is not known.
- By hand: air that has passed through sand at 400-600 C returns at about that temperature. The Gate 11 loop puts the fan in that return leg, with a limit of 350 C. **D2 is expected to fail.**

## Worked case
Gate 11: 45.6 kg/h of 5 bar steam (30 kW) for 8 h, atmospheric loop, 3 m passes, 8 radial fins, half-spacing 75 mm, 0.30 W/mK, flow at most 2x design, 98.7 m of pipe. Same model and sand, no contact resistance.

Day: 8 h discharge, then charging for up to 8 h (base) or 16 h, then rest. Repeated until the steam hours of two days in a row differ by less than 0.02 h, at most 40 days. First day starts at 600 C throughout. Discharge ends early if the store cannot hold the rate.

## Charging, three ways
Electric heat, at most 60 kW (twice the steam heat, assumed), stopped when the sand averages 600 C.
| Way | Model |
|---|---|
| **Hot air** (base) | Same pipes, flow reversed, 2x design flow, heater outlet at most the limit temperature |
| Heated pipe | Heat put in at the pipe surface, evenly shared, surface at most the limit temperature |
| Heaters in the sand | Sand warmed evenly, hottest sand at most the limit temperature. An ideal, best case |

Limit temperature: 600, **650 (base)** or 700 C.

## Heat loss (new, assumed)
Sand as a cube, 400 mm insulation of 0.10 W/mK all round, room 20 C. Conductance = 0.10 x (area / 0.4 + 0.54 x edges + 0.15 x 8 x 0.4). Taken evenly from the sand: each step the sand moves towards 20 C at that rate. No loss from ducts or steam side.

## Cases
Base; the three ways x two limit temperatures (650, 700) x two windows (8, 16 h); hot air at 600 C, 8 h; base without heat loss. For each: pipe length x 1, 1.25, 1.5 and 2, and the length for 8 h a day by interpolation between them ("more than 2x" if none reaches it). Sand volume grows with pipe length.

## Pass/fail
| ID | Criterion | Limit |
|---|---|---|
| V1 | Energy balance over all days, every case | 1e-6 relative |
| V2 | First discharge with 98.7 m, no loss: same end time as Gate 11 | 0.05 h |
| V3 | Charging is discharging mirrored: fixed film and flow, cold sand and hot air against hot sand and cold air, heat moved | 1e-9 relative |
| V4 | Finer grid, more segments, half time step: daily steam hours, base | 0.1 h |
| D1 | Base, 98.7 m, repeated days: steam hours per day | at least 7.6 h |
| D2 | Hottest air at the fan while charging, base | 350 C |
| D3 | Pipe for 8 h every day, base | at most 1.25 x 98.7 m |
| D4 | Steam heat / all electricity (heater and fan), repeated days, base at the D3 length | at least 0.80 |

## Claim boundaries
May say: how repetition and charging change the worked case in this model. May not say: how any real store is charged, including Solstice's; that a unit would reach these figures; "validated". The sand and fin model carries the Gate 9 and 14 failures. Heater design, cost, electricity price and pipe life under daily cycling are not covered.
