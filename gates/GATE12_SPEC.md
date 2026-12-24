# Gate 12 - holding steam under load changes (pre-registered 24 Dec 2026, before the Gate 12 code)

Question: the sand cools all day and the customer's demand moves. Can the fan and the bypass hold steam pressure, and when do they run out of room?

**Simulation only.** No PLC code, no hardware.

## Plant: the Gate 11 atmospheric case
5 bar steam, 8 radial fins, 98.7 m of pipe in 3 m passes, store at 600 C, nominal 45.6 kg/h. Gate 11 was a chain of steady states. Added here:
- Pipe wall heat capacity between the air and the sand (steel, 7800 kg/m3, 500 J/kgK).
- Hot duct 5 kJ/K and return duct with fan 10 kJ/K, each well mixed (assumed).
- Steam generator as one saturated volume: 45 litres (the Gate 11 category II limit), half full, 150 kg of steel at saturation temperature (assumed). Mass and energy conserved; no shrink and swell of the level.
- Exchanger as in Gate 11, at the current saturation temperature and feed flow.
- Fan: 5 s lag, at most 5 % of full flow per second, 20 % minimum flow, 2x the design flow and 3.0 kW maximum. Bypass valve: 60 s full stroke, flow share equal to position (assumed). Feed pump: 5 s lag, 2x nominal maximum.
- Sensors: temperature 10 s lag, pressure and flow 1 s. Time step 2 s.
- Customer: takes the steam flow it wants whatever the pressure is.

## Controllers
| Loop | Acts on | Law |
|---|---|---|
| Steam pressure, 5.0 bar | Fan flow | Feedforward (steam heat demand divided by the measured air temperature drop) plus PI |
| Air to the steam generator, 350 C | Bypass | Feedforward (mixing balance from measured temperatures) plus PI |
| Drum level, 50 % | Feed pump | Feedforward (steam flow) plus PI |
| Interlock | Fan | Stop above 5.25 bar, restart below 5.05 bar |

Tuning is fixed by rule at the design point, not by trial: SIMC for an integrating process, closed-loop time 60 s for pressure, 30 s for temperature, 120 s for level. Anti-windup by clamping.

## Scenarios
- **A** constant demand until pressure is lost.
- **B** demand changes every 30 min, over 10 s: 100, 60, 130, 80, 120, 70, 130, 110 % of nominal, twice. Mean 100 % over 8 h.
- **C** nominal demand, then the customer stops within 1 s after 1 h.

## Pass/fail
| ID | Criterion | Limit |
|---|---|---|
| G12-V1 | Energy: sand, pipe, ducts, drum and steam, scenario B | 1e-6 of the heat delivered |
| G12-V2 | Drum pressure against CoolProp at the same mass and energy | 0.5 % |
| G12-V3 | Half the time step: change in lowest and highest pressure, B, 0-4 h | 0.02 bar |
| G12-D1 | B, first 6 h: pressure | 4.5 to 5.4 bar |
| G12-D2 | B, 8 h: air to the steam generator | 360 C |
| G12-D3 | B, 8 h: drum level | 30 to 70 % |
| G12-D4 | C: pressure stays below the relief setting | 5.4 bar |
| G12-D5 | A: time until pressure leaves the band, against 8 h in Gate 11 | 5 % |
| G12-D6 | B, first 4 h, with each change below on its own: pressure as D1 | all pass |

5.4 bar absolute is the Gate 11 design pressure (4.4 bar gauge). 4.5 bar is an assumed customer minimum.
D6 changes: drum steel x0.5 and x2; exchanger UA x0.8; ducts x2; sensor lags x2; sand 0.19 W/mK (the Gate 9 fit); sand 0.50 W/mK. Controllers unchanged.

None of these results is known yet. D1 covers 6 h because Gate 11 showed the fan near its limit after that; what happens in hours 6 to 8 is reported, not judged.

## Reported
1. When B first leaves the band, and why.
2. B with feedforward switched off.
3. Pipe needed for B to hold for the full 8 h with the same fan.

## Claim boundaries
May say: in simulation, this control structure does or does not hold the pressure, and where it runs out of room. May not say: tested on hardware, a safety function (the interlock is a control action, not a rated one), or anything about Solstice's controls. Gates 9 to 11 caveats carry over.
