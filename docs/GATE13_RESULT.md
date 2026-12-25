# Gate 13 result - temperature-dependent sand coupled to the flowing fluid (exploratory)

Text of the plan: gates/GATE13_SPEC.md. Code: src/sdscreen/coupled_nl.py, run_gate13.py. Raw: results/gate13.json.

**Status: exploratory.** Unlike Gates 8 to 12, the pass limits were not committed before the code. Read this as a solver check, not a pre-registered result.

**Outcome: the solver is right, and the effect is small.** Letting conductivity and heat capacity vary with temperature changes discharge and charge times by 3 to 5 % against constant values taken at mid-range. The level of conductivity matters about ten times more.

## Does the solver solve its equations?
| Check | Result |
|---|---|
| Constant properties against Gate 8 | within 1e-8 |
| Perfect film and unlimited flow against Gate 7, time to half discharge | 0.005 % |
| Separate formulation (enthalpy unknown, uniform grid, BDF), 1 to 6 h, both directions | within 0.06 % |
| Same, at 10 min | 0.31 % |
| Finer grid and time step, 600 s case | 0.13 % |
| Energy balance | 6e-13 |

Changed in review:
- The first set of checks passed even with conductivity falling with temperature instead of rising. The Gate 7 comparison was added and catches that.
- The 600 s case removes only 4 % of the store's heat, so runs of 6 h were added.
- Rounding could add an empty last time step. Steps are now counted.

## What it changes
5 m plain pipe, 600 C sand, 300 C fluid. Hours until a share of the store's heat has moved:

| | 10 % | 50 % | 80 % |
|---|---|---|---|
| Discharge, properties vary | 0.48 | 4.17 | 10.08 |
| Charge, properties vary | 0.52 | 4.49 | 10.95 |
| Either, constant at mid-range (0.52 W/mK) | 0.50 | 4.34 | 10.39 |
| Discharge, constant 0.50 W/mK | 0.51 | 4.47 | 10.71 |
| Discharge, constant 0.30 W/mK | 0.69 | 6.55 | 15.85 |

- Charging is about 8 % slower than discharging to the half-way point, because the sand next to the pipe is the part that sets the pace.
- Going from 0.50 to 0.30 W/mK, both values used in Gate 10, adds 47 % to the time to half discharge.
- So a nonlinear fin model is not the next step. Knowing the conductivity of the actual sand is.

## Claim boundaries
The property curves are those of Gate 7: endpoints from other papers, straight line between them, assumed. The 3 to 5 % holds for that curve and one geometry; a steeper curve would give more. Plain pipe, constant film and flow, no heat loss, no contact resistance. Nothing here is compared with a measurement, and it does not change the outcome of Gate 9.
