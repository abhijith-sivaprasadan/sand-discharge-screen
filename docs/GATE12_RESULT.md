# Gate 12 result - holding steam under load changes

Spec: gates/GATE12_SPEC.md (committed first). Code: src/sdscreen/control.py, run_gate12.py. Raw: results/gate12.json. **Simulation only.**

**Outcome: FAILED on one of nine criteria (D5).** The control criteria pass: pressure, air temperature, water level and the sudden stop all stay inside their limits. The miss is that constant demand lasts longer than Gate 11 said.

| Criterion | Result | Limit | |
|---|---|---|---|
| V1 energy balance | 1.3e-12 | 1e-6 | pass |
| V2 drum against CoolProp | below 0.001 % | 0.5 % | pass |
| V3 half the time step | 0.003 bar | 0.02 bar | pass |
| D1 pressure, first 6 h of changing demand | 4.91 to 5.06 bar | 4.5 to 5.4 | pass |
| D2 hottest air to the steam generator | 351 C | 360 C | pass |
| D3 water level | 49.8 to 50.1 % | 30 to 70 % | pass |
| D4 highest pressure when the customer stops | 5.32 bar | 5.4 bar | pass |
| **D5 constant demand against 8 h in Gate 11** | **8.46 h, +5.8 %** | 5 % | **FAIL** |
| D6 seven changes to the plant, first 4 h | 4.89 to 5.08 bar | 4.5 to 5.4 | pass |

![Demand, pressure and fan power over 8 hours of changing demand](control.png)

## Where control runs out
1. **Pressure is lost at 7.4 h.** Demand rises to 130 % at 7 h, the store has cooled, and the fan reaches 3.0 kW at 7.2 h. No tuning can fix that; the circuit has no more heat to give.
2. **A little more pipe does.** 2 % more only just holds the full 8 h (lowest 4.51 bar); 5 % more brings the lowest pressure back to 4.91 bar. (Added 26 Dec 2026: this holds only for the sand assumed here. Over the range of sand and contact in [Gate 16](GATE16_RESULT.md), 5 % is enough in 11 of 24 cases.)
3. **Size for the last peak, not for the average.** Mean demand here is exactly the design rate, and the store still falls short.
4. **Feedforward matters.** With PI alone at the same tuning, pressure leaves the band at the first rise to 130 %, and air to the steam generator peaks at 479 C.
5. **The customer-stop case is the tightest pass**, 0.08 bar below the relief setting. It relies on the interlock that stops the fan at 5.25 bar.
6. **Poorer sand shortens the day, it does not upset the control.** At 0.19 W/mK (added after the first results) the fan reaches its limit at 6.5 h and pressure is lost at 7.1 h. D6 covered only 4 h and could not show this.

## Why D5 failed
Gate 11 left out heat stored in the pipe steel and counted the end as the moment the fan hits its limit.
- Without pipe steel, the fan reaches its limit at 8.03 h, in line with Gate 11.
- With it, that comes at 8.20 h.
- Pressure then takes another 0.26 h to fall out of the band.

So the two models agree where they describe the same thing. The criterion was too tight for what it compared, and it stays recorded as a failure.

## An error found on the way
The first run also failed V3, D1 and D6, with pressure down to 4.24 bar. The cause was a coding error: the fan power limit also held flow growth to 5 % per time step, which is not in the spec. V3 exposed it, because halving the step changed the answer. It was corrected and rerun; tuning, limits and scenarios were not touched. A test now guards against it.

## Assumed, not sourced
Drum steel, duct heat capacity, sensor lags, fan and valve speeds, and a bypass whose flow share equals its position. Level swell when pressure drops is not modelled, so D3 is easier here than in a real drum. The customer's flow does not depend on pressure. Friction, exchanger and fan assumptions are those of Gate 11, and the sand model still carries the Gate 9 failure.

## Claim boundaries
May say: in simulation, feedforward plus PI on fan, bypass and feed pump holds 5 bar steam within 0.1 bar under 60 to 130 % demand until the fan reaches its limit. May not say: tested on hardware, a rated safety function, or anything about Solstice's controls.
