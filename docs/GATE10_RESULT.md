# Gate 10 result - what fixes the sand-side limit

Spec: gates/GATE10_SPEC.md (committed first). Code: `surface_drop` in src/sdscreen/fins.py, run_gate10.py. Raw: results/gate10.json.

**Outcome: all verification criteria PASS. This is a comparison of options, not a prediction: Gate 9 showed the same conduction model failing against a measured store with borrowed sand properties.**

| Criterion | Measured | Limit |
|---|---|---|
| V1 plain cell against closed form | 0.001 % | 0.5 % |
| V2 annular fins against independent finite elements | 0.17 % | 2 % |
| V3 convergence | 0.07 % | 1 % |
| V4 energy balance | 1.5e-12 | 1e-9 |

## Levers, one at a time
Largest constant heat rate for 8 h with the pipe surface staying above 200 C. Base: 75 mm half-spacing, 0.30 W/mK, 600 C start, plain 20 mm pipe.

| Case | Metres per kW | Share of usable heat delivered |
|---|---|---|
| Base | 4.2 | 58 % |
| Start 312 C / 1000 C | 14.9 / 2.1 | 58 % |
| Conductivity 0.15 / 0.50 W/mK | 5.9 / 3.5 | 41 % / 69 % |
| 4 radial fins / 8 radial / annular every 20 mm | 3.1 / 2.8 / 2.9 | 76 % / 82 % / 82 % |
| Half-spacing 40 mm / 110 mm | 9.9 / 3.3 | 89 % / 33 % |

1. **Temperature is the strongest lever**: 312 to 1000 C cuts the pipe needed about 7 times, before counting that sand also conducts better when hot. With conductivity tied to temperature it is 14.9 m/kW at 312 C, 3.7 at 600 C and 1.7 at 1000 C.
2. **Spacing is a trade, not a gain.** Wide spacing uses less pipe per kW but leaves most of the heat behind; close spacing empties the store but needs more pipe.
3. **Fins move both numbers the right way.** They cut pipe by about 30 % and raise the delivered share from 58 % to about 82 %. A poor fin joint costs 3 to 5 % here. The fin model is not confirmed by Gate 9, where measured fins helped, but not in the order the model gave.
4. **Better sand helps about as much as fins** over the range found in the literature, and it is the input we know least about.
5. **Moving the sand** past a surface gives roughly 160 W/m2K against about 10 for this static case, an order of magnitude more per square metre (different geometry, assumed 10 mm gap). It costs moving parts, which are not assessed here.

## The published prototype size
0.123 m3 of sand at 500 C with 6.9 m of plain pipe and 0.15 W/mK: about **1.0 kW steady for 8 h, or 1.5 kg/h of 5 bar steam**, delivering 34 % of its usable heat.
It holds 23 kWh above 200 C, so even with perfect heat transfer it could feed 45.6 kg/h for only 45 minutes. At this size both the pipe and the store are too small for that rate; it is a prototype, and that is expected.

For scale: 45.6 kg/h of 5 bar steam for 8 h is 30 kW. The base case would need about 125 m of pipe in 2.2 m3 of sand; with 8 radial fins, about 85 m in 1.5 m3.

## Claim boundaries
May say: for these inputs, temperature matters most, fins and conductivity follow, spacing trades pipe against used heat. May not say: that a real unit would reach these figures; that Solstice uses or should use any of this. No cost, stress, corrosion or expansion was considered. The 200 C limit is an assumption; the heat rate scales with (start temperature - 200 C).
