# Gate 11 result - from sand to 5-10 bar steam

Spec: gates/GATE11_SPEC.md (committed first). Code: src/sdscreen/circuit.py, run_gate11.py. Raw: results/gate11.json.

**Outcome: all criteria PASS. In the model, a real air loop needs about the same pipe as Gate 10's ideal one, if the fan can raise the air flow a lot near the end.** The sand model behind this still failed Gate 9, so the lengths compare options and do not predict a unit.

| Criterion | Result | Limit |
|---|---|---|
| V1 energy balance | 1.2e-13 | 1e-6 |
| V2 against the Gate 8 model | 0.003 % | 0.5 % |
| V3 against Gate 10 | 0.15 % | 0.5 % |
| V4 exchanger duty against U A x LMTD | 3e-15 | 1e-9 |
| V5 pressure drop against closed form | 0.24 % | 1 % |
| V6 finer cells, segments, time step | 0.17 % | 1 % |
| D1 pipe length against Gate 10 | 3 % (plain), 2 % (finned) shorter | 25 % |
| D2 fan electricity, average | 0.6 % of steam heat | 5 % |
| D3 hottest air at the fan | 157 C | 350 C |
| D4 pipe wall stress at 600 C, 10 bar loop | 4 MPa | 59 MPa |

## Worked case: 45.6 kg/h of steam (30 kW) for 8 h, store at 600 C
| Steam | Air loop | Plain pipe | Finned pipe | Fan, average share of steam heat |
|---|---|---|---|---|
| 5 bar | 1 bar | 154 m | 117 m | 5-7 % |
| 5 bar | 5 bar | 126 m | 87 m | 1 % |
| 5 bar | 10 bar | 121 m | 84 m | 0.6 % |
| 5 bar | 20 bar | 118 m | 81 m | 0.4 % |
| 10 bar | 1 bar | 166 m | 130 m | 6-7 % |
| 10 bar | 10 bar | 131 m | 90 m | 0.6 % |

Passes 6 m long. Going from 5 to 10 bar steam costs about 8 % more pipe at a 10 bar loop, because the air returns warmer.

**D1 passes partly by compensation.** The air empties the inlet end first, which costs pipe. But the coldest pipe ends at about 165 C, not the 200 C Gate 10 assumed, which saves pipe.

## What the pass hides: the last hours
As the sand cools, holding the steam rate takes more air. In the 10 bar cases the flow through the sand rises 8 to 11 times, and total fan flow 4 to 5 times. Fan power goes from almost nothing to the 10 % limit at the very end. Every case in the spec ended on the fan limit.

**Added after seeing those results, so not a test:** loop flow capped at twice its starting value.

| 5 bar steam, flow capped at 2x | Pipe, plain / finned | Fan average, finned | Pressure drop at the end, finned |
|---|---|---|---|
| 10 bar loop, 6 m passes | 133 / 90 m | 0.2 % | 0.07 bar |
| **Atmospheric loop, 3 m passes** | 140 / 99 m | 2.4 % (0.7 kW) | 0.06 bar |

A normal fan range costs only 7 to 10 % more pipe. An atmospheric loop with short passes costs about 10 % more finned pipe than a 10 bar loop. The finned atmospheric case still ends on the fan limit, at 3 kW.

## Steam generator
Sized at 350 C air and a 10 K pinch: UA 560 W/K at 5 bar steam and 610 W/K at 10 bar. That is 6 to 20 m2 for an overall coefficient of 100 to 30 W/m2K (assumed). At atmospheric pressure expect the larger end.

## Pipe wall
253 MA steel, 20 x 2 mm, 100 000 h, mean strength divided by an assumed 1.5:

| Wall temperature | 600 C | 800 C | 1000 C |
|---|---|---|---|
| Highest loop pressure (gauge) | 130 bar | 22 bar | 6 bar |

At 600 C pressure is no problem for the pipe. **Gate 10's strongest lever, a 1000 C store, works against a pressurised loop:** at 20 bar this pipe is limited to about 825 C, and at 10 bar to about 935 C. Thermal stress, oxidation, bends and welds are not included and may be worse.

## Pressure Equipment Directive, screening only
Design pressure taken as gauge pressure plus 10 %.

| Item | Result |
|---|---|
| Steam generator, 5 bar steam | Category II up to 45 litres, III up to 680 litres |
| Steam generator, 10 bar steam | Category II up to 20 litres, III up to 300 litres |
| Store pipes, DN 20 | At or below DN 32: sound engineering practice at any pressure |
| Loop headers, 5 or 10 bar loop | Sound engineering practice at DN 65-100 |
| Loop headers, 20 bar loop | Category I at DN 65-80 |
| Atmospheric air loop | Outside the Directive (0.5 bar or less) |

The steam generator drives the approval work, whatever the air loop does. Keeping its volume small matters most. We assumed it falls under Table 5 (heated, with a risk of overheating); the manufacturer has to judge that.

## What this suggests
> Added 26 Dec 2026: this covers discharging once. [Gate 17](GATE17_RESULT.md) shows the loop cannot also charge the store as drawn, and that daily use needs 10 to 15 % more pipe.

Start with an **atmospheric air loop, short parallel passes and the fan in the cool return leg.** It costs some pipe and fan power, but it avoids pressurised hot pipework and a special pressurised fan, and leaves the option of a hotter store. The [flow sheet](flowsheet.png) shows this case.

## Claim boundaries
May say: for these inputs, the ideal metres-per-kW figure survives a real air loop; the fan range and the steam generator volume are the practical limits. May not say: that a unit would reach these lengths, that anything is compliant or has a category, or that Solstice uses or should use this circuit.
Assumed, not sourced: fan efficiency 0.60, 50 % extra pressure drop, 350 C exchanger inlet, 10 % fan limit, exchanger coefficients, stress factor 1.5. No heat losses. Standard friction formulas gave 1.5 to 2.9 times the published CFD pressure drops in Gate 8, so fan power may be over-estimated.
