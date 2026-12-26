# Design note: getting steam heat out of a sand store

**Recommendation:** size the store on what the sand can supply, not on what the pipe can carry. Run hot, use fins, and measure the conductivity of the actual sand before fixing the pipe length.

## The problem
The published 0.5 m prototype study gives 45.6 kg/h of steam with the pipe wall held at 500 C. Sand cannot hold the wall there. As the sand next to the pipe cools, heat has to come from further away. Our model, which follows the study's own transient within 15 %, gives 4.0 kW on average over the first 32 minutes. That is heat worth 5.6 kg/h of steam, falling to 1.7 kg/h after 8 hours. At the published air flow it is not usable as steam for long: the outlet air drops below 110 C after about 3 minutes.

## What a customer needs
Steady steam for a shift. Example: 45.6 kg/h of 5 bar steam for 8 hours, which is 30 kW and 240 kWh. Pipe surface stays above 200 C (assumed) so the air loop can still boil water at 152 C.

| Option | Pipe | Sand | Usable heat delivered |
|---|---|---|---|
| Plain pipe, 600 C, 150 mm spacing | 125 m | 2.2 m3 | 58 % |
| Same with 8 radial steel fins | 85 m | 1.5 m3 | 82 % |
| Plain pipe, 1000 C, hotter sand conducting better | 51 m | 0.9 m3 | 71 % |

Pipe is 20 mm. Sand at 0.30 W/mK for the first two rows, 0.55 for the third.

## Getting the heat into steam
A closed air loop carries the heat to a small steam generator, with the fan in the cool return leg ([flow sheet](flowsheet.png)).

- **Start at atmospheric pressure.** With 3 m passes it needs about 99 m of finned pipe, against 90 m at 10 bar, and keeps the hot pipework out of the pressure rules.
- **Size the fan for the end of the discharge.** It averages 0.7 kW but climbs to 3 kW over the last 90 minutes.
- **Keep the steam generator small.** At 5 bar it stays in pressure category II only up to about 45 litres (screening, not an assessment).
- **Size for the last peak, not the average.** In a control simulation, pressure held through 60-130 % demand swings for 7 hours, then failed on a late peak. A pipe sized for its own sand plus 5 % fixes it. With unmeasured sand, allow about a quarter more ([Gate 16](GATE16_RESULT.md)).
- **Size for every day, not for one day.** Repeated daily with 400 mm of insulation, the 99 m case gives about 7 hours, not 8; 10 to 15 % more pipe restores it ([Gate 17](GATE17_RESULT.md)).
- **Do not charge through this air loop as drawn.** Air returns to the fan at about 600 C. Heating at the pipe avoids that.
- **A 1000 C store and a pressurised loop do not mix.** At 1000 C, creep limits a 20 x 2 mm heat-resistant steel pipe to about 6 bar.

## Why these numbers are not a design
The same type of model missed a measured store badly: 6.8 h predicted, 17.6 h printed in the paper (about 9.6 h on its own plotted curves, see [Gate 14](GATE14_RESULT.md)). The sand properties were borrowed and the heat losses assumed. The fin effect is real in that experiment (62 to 79 % shorter discharge by the printed times, 54 to 73 % by the curves), but the model did not rank the fins correctly. Treat the table as a comparison, with pipe length uncertain by a factor of about two.

## What I would test first
1. **Conductivity of the actual sand, packed and dried as in the store**, from room temperature up to working temperature. It is the largest unknown: published values run from 0.15 to 0.55 W/mK.
2. **One pipe in one drum of sand**, at constant heat rate, with thermocouples at three radii and the heat loss measured separately. This settles conductivity, wall contact and loss together.
3. **The same drum with one fin type**, including the fin joint after several hot cycles.
4. **Pressure drop of one serpentine** at working flow. Standard correlations give 1.5 to 2.9 times the published CFD values, which matters for the fan but not for the heat limit.

## Not covered
Cost, thermal stress, corrosion, expansion, pipe life under daily cycling, and heater design. Moving the sand could give roughly ten times more heat per square metre, at the price of moving parts.

Full report: [REPORT.md](REPORT.md). Basis: [Gate 8](GATE8_RESULT.md), [Gate 9](GATE9_RESULT.md), [Gate 10](GATE10_RESULT.md), [Gate 11](GATE11_RESULT.md), [Gate 12](GATE12_RESULT.md), [Gate 16](GATE16_RESULT.md), [Gate 17](GATE17_RESULT.md).
