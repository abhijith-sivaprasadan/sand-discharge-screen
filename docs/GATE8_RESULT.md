# Gate 8 result - benchmark against the published Solstice prototype study

Spec: gates/GATE8_SPEC.md (committed first). Code: src/sdscreen/pipe.py, src/sdscreen/coupled.py, run_gate8.py. Raw: results/gate8.json.
Reference: T. Nagentra Ramachandran, MSc thesis, Lund University, June 2026 (ISRN LUTMDN/TMHP-26/5689-SE). Published CFD, not measurements.

**Outcome: the coupled sand-and-fluid model passes. The gate as a whole FAILS on two pipe-side criteria (A3, A4).** Nothing was tuned.

| Criterion | Worst case | Limit | |
|---|---|---|---|
| A1 air heat rate | 1.3 % | 10 % | pass (weak test: outlet close to wall temperature) |
| A2 air film coefficient | 9.1 % | 25 % | pass |
| A3 oil Nusselt number | 54 % | 25 % | **FAIL** |
| A4 pressure drop | 190 % | 25 % | **FAIL** (expected, see spec) |
| B1 mean sand drop at 1899 s | 6.2 % | 20 % | pass (not blind) |
| B2 outlet temperature rise, 5 times, both fluids | 15.0 % | 20 % | pass |
| C1 energy balance / C2 convergence / C3 single cell | 4e-13 / 0.005 % / 0.004 % | 1e-9 / 1 % / 0.5 % | pass |

## Coupled model against the published transient
| | Mean sand drop at 1899 s | Outlet rise, model / published [K] at 200, 400, 800, 1200, 1890 s |
|---|---|---|
| Air, 20 bar | 17.0 K (published 16) | 48.4/50.1, 37.5/39.9, 29.6/30.4, 26.0/27.0, 22.6/23.5 |
| Oil | 14.8 K (published 15) | 23.3/21.2, 18.1/16.2, 14.3/12.5, 12.6/11.1, 11.0/9.7 |

The buried length matters: with 6.1 m air is 14 to 16 % low, with 7.3 m oil is up to 22 % high and would fail B2. The published oil figures also disagree with each other by about 15 % (outlet curve against mean sand temperature), so this is as close as the reference allows.

## Where the pipe side disagrees
- **Oil Nusselt number.** Within 25 % for 18 of 23 rows, and within 18 % for every row up to Re 2814. The five misses are the 12 mm pipe at Re 4221 and 5629 and the two-layer 16 mm pipe at Re 5629. Our correlations treat the straights as turbulent there; the CFD stays closer to laminar.
- **Pressure drop.** Our values are 55 to 190 % higher everywhere. The published laminar values are close to straight-pipe friction (64/Re) alone, and 1 bar air is below smooth straight-pipe friction. Bends should add to that, so we would measure this before sizing a fan. We cannot say from this comparison which is right.
- **Neither affects the conclusion below.** Halving the film coefficient lowers the heat delivered in 1900 s by 3 %; doubling it adds 1.5 %. Doubling the sand conductivity adds 49 %.

## What the sand can sustain
Three-layer pipe, 0.071 kg/s air entering at 300 K. Steam uses the thesis formula: heat divided by 2.59 MJ/kg. It is a steam-equivalent heat rate, not steam produced (point 2 below).

| Time | Sand from 585 K: heat, outlet, steam | Sand from 773 K: heat, outlet, steam |
|---|---|---|
| 1 min | 5.5 kW, 377 K, 7.7 kg/h | 9.2 kW, 428 K, 12.7 kg/h |
| 30 min | 1.6 kW, 323 K, 2.3 kg/h | 2.7 kW, 338 K, 3.8 kg/h |
| 1 h | 1.4 kW, 319 K, 1.9 kg/h | 2.2 kW, 331 K, 3.1 kg/h |
| 8 h | 0.7 kW, 310 K, 1.0 kg/h | 1.2 kW, 317 K, 1.7 kg/h |

1. **The published 45.6 kg/h is a pipe-side capacity**, with the wall held at 773 K. With sand starting at 773 K the average over the first 32 minutes is 4.0 kW, equivalent to 5.6 kg/h, about 8 times less, and it keeps falling. This uses the study's sand conductivity of 0.15 W/mK. At 0.30 W/mK the average rises by 49 % and the gap is about 5.5 times.
2. **At that air flow it is not steam at all.** The outlet drops below 110 C (boiling point plus a 10 K pinch) after about 3 minutes from 773 K sand, and within 1 minute from 585 K. The heat is there but too cool. A real circuit needs less flow and warm return air, which is what Gate 10 assumes.
3. The thesis identified slow conduction in sand as the bottleneck. This puts a number on it.

## Limit of the single-cell model
Against a 2-D section with all 15 pipes at fixed temperature, equal square cells over-predict the heat drawn by 1 % at 1 h, 5 % at 8 h and 11 % at 24 h; the round cell is up to 14 % high at 24 h. Later-time figures here are therefore optimistic.

## Claim boundaries
May say: extends the published study; our simple model reproduces its published transient within 15 %; the sand-side limit is about 8 times below the pipe-side figure for this geometry and these sand properties. May not say: that this has been checked against the real prototype; that the published pressure drops are wrong; anything about Solstice's current design.
