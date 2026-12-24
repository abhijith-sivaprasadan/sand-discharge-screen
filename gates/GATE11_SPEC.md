# Gate 11 - from sand to 5-10 bar steam (pre-registered 24 Dec 2026, before the Gate 11 code)

Question: Gate 10 gave metres of pipe per steady kilowatt for an ideal pipe at one temperature. Does that hold once real air has to carry the heat to a steam generator, and what do the fan, the pipe wall and the pressure rules then allow?

## Worked case
45.6 kg/h of saturated steam for 8 h, from 90 C feedwater, at 5 and at 10 bar absolute. The rate is the published pipe capacity used in the design note. The customer is a generic food plant, not a real one.

## Circuit
Closed air loop: store pipes in parallel -> steam generator -> fan -> store. A bypass round the store mixes return air into the hot air.
- The fan sits in the cool return leg.
- Air reaches the steam generator at 350 C or less. While the store is hotter than that, the bypass is open. Assumed limit, so that the exchanger is sized at one point and sees no 600 C air.
- Control: fan speed and bypass are set at every step so that steam is exactly 45.6 kg/h.
- The discharge ends when no flow can hold the rate, or when the fan would need more than 10 % of the steam heat (assumed).

## Model
- Sand: the Gate 10 cell (plain, or 8 radial fins), one per pipe segment, marched with the air. Base case of Gate 10: 600 C start, 0.30 W/mK, 75 mm half-spacing.
- Pipe 20 mm outside, 2 mm wall. Straight passes 6 m long. Inside film and friction: Gate 8 correlations with local viscosity and conductivity of air (CoolProp).
- One mean air heat capacity for the whole loop; the real value moves about +/-5 % over the range.
- Pressure drop: pipe friction and acceleration, plus 50 % for headers and exchanger (assumed). Fan and motor efficiency together 0.60 (assumed). Fan heat is not credited.
- Steam generator: evaporator plus economiser, counterflow, sized for 350 C air and a 10 K pinch. UA then scales with flow^0.6 (gas side controls).
- No heat losses from the store or the piping.

## Pass/fail
| ID | Criterion | Tolerance |
|---|---|---|
| G11-V1 | Heat out of the sand against heat into the water, whole discharge | 1e-6 relative |
| G11-V2 | Plain store at fixed flow and film coefficient against the Gate 8 model | 0.5 % of heat at 8 h |
| G11-V3 | Very high flow, fixed heat rate: pipe surface against Gate 10 | 0.5 % of the temperature drop at 8 h |
| G11-V4 | Exchanger duty against U A x LMTD, both sections | 1e-9 relative |
| G11-V5 | Pressure drop against the closed form for isothermal gas flow | 1 % |
| G11-V6 | Discharge time on finer cells, segments and time step | 1 % |
| **G11-D1** | **Pipe needed for 8 h at 5 bar steam, 10 bar air loop, plain and finned, against the Gate 10 metres per kW** | **25 %** |
| G11-D2 | Same two cases: fan electricity over the discharge | 5 % of steam heat |
| G11-D3 | Same two cases: air at the fan never above 350 C | limit |
| G11-D4 | Same two cases: pipe wall stress at 600 C below the allowable | limit |

V1 to V6 test the model. D1 tests Gate 10's claim. D2 to D4 test whether the circuit is workable. D1 to D4 have not been estimated beforehand.

## Reported
1. Pipe length, fan share, flow range and end-of-discharge reason for steam at 5 and 10 bar, air loop at 1, 5, 10 and 20 bar, plain and finned. Pass length 3 and 12 m for one case.
2. Exchanger: UA, and area for an overall coefficient of 30 to 100 W/m2K (assumed range).
3. Highest wall temperature for each loop pressure, and highest pressure at 600, 800 and 1000 C, for the 20 x 2 mm pipe.
4. Pressure Equipment Directive categories: steam generator against volume (Annex II Table 5), loop headers (Table 7).

## Sources
- Directive 2014/68/EU, Official Journal L 189, 27.6.2014: Article 4 and Annex II Tables 5 and 7, limits read from the charts, and the rule that category II piping above 350 C becomes category III.
- Creep rupture strength of 253 MA (1.4835) after 100 000 h, mean values to EN 10095, Outokumpu Therma range datasheet, May 2015: 88 MPa at 600 C, 55 (650), 35 (700), 22 (750), 15 (800), 11 (850), 8 (900), 5.5 (950), 4 (1000). A steel chosen by us as an example.
- Allowable stress = mean rupture strength / 1.5. **Assumed**; no design code was consulted. Hoop stress from the mean diameter. No allowance for corrosion, bending, thermal stress or welds.
- Hot fans: one supplier's catalogue (Luftberg) lists standard ranges to 350 C and special ones to 500 C. These are atmospheric fans; a pressurised casing is a special design.

## Claim boundaries
- Gates 9 and 10 carry over: the conduction model failed against a measured store and the fin model is not confirmed. Lengths compare options.
- Screening only. No conformity category is assigned, nothing is compliant, and whether a hot-air steam generator carries the "risk of overheating" named in Article 4(1)(b) is for the manufacturer to judge. We assume it does.
- Nothing here describes Solstice's circuit.
