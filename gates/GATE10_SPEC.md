# Gate 10 - what fixes the sand-side limit (pre-registered 24 Dec 2026, before the Gate 10 code)

Question: how many metres of buried pipe does one kilowatt of **steady** steam heat need, and which design change lowers that most?

Gate 8 showed heat output falling from the first minute. A customer wants a constant rate. So the measure here is: the largest constant heat rate per metre of pipe that can be held for the whole discharge before the pipe surface gets too cold.

## Definition
- Heat is drawn at a constant rate q' [W/m] for 8 h (4 and 12 h also reported). The pipe is at one temperature round its surface.
- Limit: pipe surface at 200 C at the end. Reason: 5 bar steam boils at 152 C; the air loop returns at 162 C (10 K pinch) and needs some margin to be heated. The 200 C is an **assumption**; q' scales with (T_start - 200 C), so other limits can be read off.
- Result: metres per kW = 1000 / q', and the share of the heat stored above 200 C that is delivered.

## Range studied
| Lever | Values | Basis |
|---|---|---|
| Half-spacing R (radius of sand per pipe) | 40, 50, 60, 75, 90, 110 mm | the published prototype layout is about 76 mm |
| Sand conductivity | 0.15, 0.30, 0.40, 0.50 W/mK | published Solstice study; Maskalunas; Baumann and Zunft at higher temperature |
| Start temperature | 312, 600, 1000 C | published transient study; mid; near the long-term goal of about 1200 C quoted in the thesis |
| Fins, stainless steel, 25 mm long, 2 mm thick | none; annular every 20 mm; 4 radial; 8 radial | our choice, not a proposal from any source |
Base case: R 75 mm, 0.30 W/mK, 600 C, no fins. Pipe 20 mm outside diameter. Sand heat capacity 1625 kg/m3 x 1062 J/kgK (Maskalunas; Baumann and Zunft mean). Stainless steel 22 W/mK and 4.3e6 J/m3K: typical hot values, assumed. Properties constant within a run, adiabatic outer edge, no contact resistance.

## Pass/fail (verification only; there are no measurements for these conditions)
| ID | Criterion | Tolerance |
|---|---|---|
| G10-V1 | Plain cell, constant heat rate, against the closed-form long-time solution for an annulus | 0.5 % of the surface temperature drop |
| G10-V2 | One annular-fin case against an independent finite-element solution | 2 % of the surface temperature drop at 8 h |
| G10-V3 | Base case and one fin case on halving cells and time step | 1 % |
| G10-V4 | Energy balance | 1e-9 relative |

## Reported
1. Design map: metres per kW against R for each conductivity and fin type.
2. Lever ranking: metres per kW with one lever moved at a time from the base case (R 110 to 40 mm; k 0.15 to 0.50; 312 to 1000 C; no fins to best fins).
3. Conductivity tied to temperature (Baumann and Zunft, read from their figure): 312 C with 0.30, 600 C with 0.40, 1000 C with 0.55.
4. The published prototype size (0.123 m3 sand, 6.9 m plain pipe, 0.15 W/mK) from 500 C: constant heat for 8 h, steam at 5 bar from 90 C feedwater, and how long the store could feed 45.6 kg/h even with perfect heat transfer.
5. A poor fin joint (1e-3 m2K/W at the fin root, assumed), because Gate 9 suggests joints may matter.
6. Moving sand as one comparison row: flat-plate coefficient h = 1 / (Rc + gap / (6 k)) with Rc = 6.8e-4 m2K/W and Nusselt number 6 (Maskalunas), 10 mm gap assumed. Different geometry, so an order of magnitude only.

## Claim boundaries
- **Gate 9 failed.** The conduction model did not predict a measured store with borrowed sand properties, and its fin model is not confirmed. This gate compares options; it does not predict a real unit. Every fin number must say so.
- No cost, stress, corrosion or thermal-expansion judgement. No claim that Solstice uses or should use any of these.
