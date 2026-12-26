# Gate 17 result - can the store do it again tomorrow?

Spec: gates/GATE17_SPEC.md (committed first). Code: src/sdscreen/cycle.py, run_gate17.py. Raw: results/gate17.json. **Simulation only.**

**Outcome: FAILED on three of eight criteria. The 98.7 m of pipe that gives 8 h of steam once gives about 7 h a day when repeated.** About 10 to 15 % more pipe brings back the 8 h. Heat loss is the main reason, not slow charging.

| Criterion | Result | Limit | |
|---|---|---|---|
| V1 energy balance | 2e-13 | 1e-6 | pass |
| V2 first day against Gate 11 | 0.01 h | 0.05 h | pass |
| V3 charging mirrors discharging | 1e-14 | 1e-9 | pass |
| V4 grid, segments, time step | 0.03 h | 0.1 h | pass |
| **D1 steam hours, repeated days** | **7.0 h** | 7.6 h | **FAIL** |
| **D2 hottest air at the fan while charging** | **608 C** | 350 C | **FAIL** (expected, see spec) |
| D3 pipe for 8 h every day | 1.25 x at most | 1.25 x | pass, at the limit of the tested steps |
| **D4 steam heat per electricity** | **0.64** | 0.80 | **FAIL** |

Worked case: 30 kW of steam for 8 h, then up to 8 h of charging with hot air at 650 C, then rest. It settles within three days.

## Steam hours a day with 98.7 m of pipe
| Charging | 8 h window | 16 h window |
|---|---|---|
| Hot air, 600 / 650 / 700 C | 5.9 / **7.0** / 7.3 h | - / 7.3 / 7.3 h |
| Heated pipe, 650 / 700 C | 7.1 / 7.2 h | 7.1 / 7.2 h |
| Heaters in the sand, 650 / 700 C | 6.0 / 7.2 h | 6.5 / 7.7 h |
| Hot air at 650 C, no heat loss | 8.0 h | - |

1. **Heat loss takes the missing hour.** About 35 to 40 kWh a day leaks through 400 mm of insulation, a sixth of the steam heat. The store starts each day at about 574 C instead of 600 C. Without loss it does 8.0 h.
2. **The heater must run hotter than the store.** With air at 600 C the store never gets back to 600 C, and steam drops to 5.9 h.
3. **Even heating is not the ideal the spec called it.** Discharge leaves the sand near the pipe cold and the sand far from it hot. Warming everything equally overheats the far sand, so charging has to stop early. Heating at the pipe puts the heat back where it was taken.

## The charging problem is the air loop
Gate 11 put the fan in the cool return leg. While charging, that leg is not cool: air comes back at 600 C, far above what the fan was assumed to stand. Hot, thin air at twice the design flow also takes 12 to 19 kW of fan power, against 3 kW installed.

- D4 counts all fan power as lost. Much of it would heat the air and so the sand. If all of it did, the figure would be 0.85 instead of 0.64, close to the 0.85 of a heated pipe.
- Less air helps: at half the design flow, 700 C and 16 h, the charging fan needs 0.2 to 0.3 kW. The return air is still above 550 C.
- **So the loop as drawn cannot charge the store.** It needs a heater at the pipe or in the sand, or a way to cool the return air before the fan and recover that heat.

## Added after first results (not in the spec, not pass/fail)
| Pipe needed for 8 h every day, as a multiple of 98.7 m | Hot air, 650 C | Heated pipe, 650 C |
|---|---|---|
| Worked sand | 1.10-1.15 | 1.05-1.10 |
| Gate 16's poorest sand of those run through the loop | 1.25-1.35 | 1.0-1.25 |
| The same with its poorest contact | 1.35-1.5 | 1.0-1.25 |

- Charging just before the steam instead of just after gives 0.4 h more, for free: 7.4 h with hot air, 7.6 h with a heated pipe.
- Gate 16's "about a quarter more pipe" for unmeasured sand covered a single discharge. **Repeated daily, a quarter is enough with a heated pipe, but hot air needs up to half more.**

A few runs never fully settled, because charging switches off in whole 5 min steps. Besides steam hours, the code also waits for the store temperature to settle within 0.5 K, which the spec did not ask for. This made runs longer, not shorter.

## Claim boundaries
May say: how repetition and charging change the worked case in this model. May not say: how any real store is charged, including Solstice's; that a unit would reach these figures; "validated". Insulation, heater power and temperature limits are assumed. The sand and fin model carries the Gate 9 and 14 failures. Heater design, cost, electricity price and pipe life under daily cycling are not covered.
