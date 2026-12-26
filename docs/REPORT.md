# How much steam can a hot sand store sustain?
**Technical report, version 1.0.1, December 2026.** Computational study. No measurement was made for this work.

## Summary
A sand store is discharged through a buried pipe, and the heat has to reach that pipe through sand, a poor conductor. This report asks how much steam such a store can sustain, how sure we can be, and what a designer should do about it.

- **The sand sets the limit, not the pipe.** In the model, a published prototype geometry delivers about one eighth of its pipe-side heat rate over the first half hour, and at the published air flow most of that is too cool to make steam.
- **The model is numerically sound but not validated.** It failed both of its tests against measurements. Published temperature curves cannot show which sand property is wrong. They point to an extra resistance next to the pipe.
- **Some design conclusions survive that uncertainty.** Fins save pipe, an atmospheric air loop is workable for discharging, temperature is the strongest lever, and control works until the fan runs out.
- **Others do not.** A 5 % pipe margin is too small for unmeasured sand. A store sized for one 8-hour discharge gives about 7 hours when repeated daily. The discharge loop cannot also charge the store.
- **The next useful step is a measurement**, not a better model.

![Left: only a resistance at the pipe explains the measured plain-pipe curves. Right: pipe needed for the worked case, from 85 m ideal to 133-148 m](findings.png)

Every number below is in a recorded result file. The main ones are listed, and checked automatically, in the [claim registry](CLAIMS.md).

## 1. Problem
The worked case is 45.6 kg/h of steam at 5 bar absolute for 8 hours: 30 kW, 240 kWh. The steam rate comes from a Lund University thesis on a 0.5 m sand battery prototype designed by Solstice AB [1]. That study gives the rate the pipe can carry with its wall held at 500 C. This work extends it by letting the sand supply the heat. Only public information is used, and nothing is claimed about the company's present design.

## 2. What is known about the sand
| Property | Values used | Basis |
|---|---|---|
| Conductivity | 0.15 to 0.55 W/mK | 0.15 in [1]; silica sand [3]; quartz sand to 800 C [4]; 43 natural sands [5] |
| Volumetric heat capacity | 1.73 MJ/m3K, varied by 15 % | [3], [4] |
| Contact between pipe and sand | none to 0.030 m2K/W | [3] gives 0.00068; the high values are fitted here (section 5) |

The spread in conductivity is more than three times. It is the main reason for the uncertainty in this report.

## 3. Model
**Sand and fins.** Transient heat conduction in one repeating cell around the pipe, with no flow across the outer boundary: rho c dT/dt = div(k grad T). Radial for plain pipe, two-dimensional for fins. Finite volumes, implicit in time.

**Air.** Quasi-steady, marched along the pipe through a series of cells: m cp dT/dz = heat drawn from the sand. Film coefficients and friction come from standard correlations (Hausen, Gnielinski, Petukhov, with curved-pipe corrections).

**Steam side.** An evaporator and economiser with a 10 K pinch, a bypass that holds the air at 350 C, and a fan limited to 10 % of the steam heat.

**Control.** Feedforward plus PI on fan, bypass and feed pump, with sensor lags and the heat held in drum, ducts and pipe.

**Daily cycles.** Discharge, charge and rest are repeated until the days are alike. Heat leaks evenly from the sand through 400 mm of insulation.

Main simplifications: every pipe has the same share of sand; no heat flows along the pipe in the sand; properties are constant in the design cases; no moisture, settling or thermal stress. Letting the properties vary with temperature shifted times by 3 to 5 % ([Gate 13](GATE13_RESULT.md), exploratory). Treating each pipe alone over-predicts the heat drawn by 5 % at 8 hours in the prototype geometry ([Gate 8](GATE8_RESULT.md)).

Each step was written as a *gate*: question, inputs and pass limits were committed before the code was run. Failures are kept. Gate 13 is the one exception.

## 4. Is the model solved correctly?
Yes, to well within the differences that matter here.

| Check | Difference |
|---|---|
| Plain cell: Bessel series, finite elements, MATLAB, OpenModelica | within 0.1 % |
| Finned cell: independent finite elements | 0.17 % |
| Air loop: finer cells, segments and time steps | 0.17 % |
| Energy balance, all models | below 1e-9 |
| Charging as the mirror image of discharging | 1e-14 |

This says nothing about whether real sand behaves this way.

## 5. Does it match reality?
**Against a simulation, partly.** The coupled model follows the published transient of the prototype within 15 %. Oil heat transfer and pressure drop differ by up to 54 and 190 %. We cannot say which side is right ([Gate 8](GATE8_RESULT.md)).

**Against measurements, no.** Reference [2] measured a sand store from 15 to 70 C with a plain pipe and four fin designs. With conductivity borrowed from another silica sand, the model predicted a 6.8 h plain-pipe discharge. The paper prints 17.6 h, while its plotted curves cool below the stated end temperature after about 9.6 h. The model also ranked the fin designs wrongly ([Gate 9](GATE9_RESULT.md)).

**Why?** [Gate 14](GATE14_RESULT.md) refitted the published curves one cause at a time:

- Conductivity, heat capacity or heat loss alone cannot explain the plain pipe (3.6 to 4.3 K misfit). A resistance next to the pipe can (1.6 K). It equals about 7 mm of extra sand, too much for simple contact. Loose sand or a misplaced sensor would look the same.
- The curves cannot give the conductivity: anything from 0.18 to 0.48 W/mK fits, because temperatures without a heat input only give ratios.
- The fit does not carry over. Predictions for two fin designs kept out of the fit miss by 6.6 and 8.3 K, against a limit of 3 K.

**Decision:** the model was not changed. Building in the fitted resistance would have made the finned predictions worse. It is carried as an uncertainty instead.

## 6. What a bench test would have to measure
*Proposed, not done.* A heated rod in a tube of dry sand, below 75 C, would measure heat input and rod temperature directly, which reference [2] does not report well enough. In simulated runs with realistic errors, fitting the rod and three sand sensors together gives conductivity within 3.4 % and separates it from the contact. The analysis planned at first would have read 12 % low with a poor contact, and the rod could have reached 80 C, so both were changed before any test ([Gate 15](GATE15_RESULT.md), [plan](BENCH_TEST_PLAN.md)).

The last run is a prediction: parameters are fixed and committed first, then a run with changing power is scored without refitting. In 60 rehearsals on made-up data, the pass limits found every doubled contact and every 30 % error in conductivity, but also rejected 7 good rigs, so a failed run is to be repeated once ([Gate 18](GATE18_RESULT.md)).

## 7. What limits the steam rate
In the prototype geometry, sand starting at 500 C gives 4.0 kW on average over the first 32 minutes. By the conversion in [1] (2.59 MJ/kg) that heat is worth 5.6 kg/h of steam, and 1.7 kg/h after 8 hours, against a pipe-side 45.6 kg/h. These are heat rates, not steam produced: at the published air flow the outlet drops below 110 C, the assumed minimum for boiling water, after about 3 minutes ([Gate 8](GATE8_RESULT.md)). The worked case below uses less flow and warm return air to keep the heat usable. Halving the air-side heat transfer costs 3 %; doubling the sand's conductivity adds 49 %.

| Change ([Gate 10](GATE10_RESULT.md)) | Pipe per steady kW, 8 h |
|---|---|
| Base: 600 C, 0.30 W/mK, plain pipe, 150 mm spacing | 4.2 m |
| Start at 312 / 1000 C | 14.9 / 2.1 m |
| Conductivity 0.15 / 0.50 W/mK | 5.9 / 3.5 m |
| 8 radial fins | 2.8 m |

Fins also raise the usable heat delivered from 58 to 82 %. Closer spacing empties the store better but needs more pipe.

## 8. From sand to steam
**Circuit.** An atmospheric air loop with short passes needs 99 m of finned pipe, against 90 m at 10 bar, and keeps the hot pipework outside the pressure rules. Its fan averages 0.7 kW but needs 3 kW at the end ([Gate 11](GATE11_RESULT.md)).

**Control.** Pressure stays between 4.91 and 5.06 bar for the first 6 hours of demand swinging from 60 to 130 %. At 7.4 h, a 130 % peak meets a cooled store with the fan at its limit, and pressure is lost. No tuning can fix that ([Gate 12](GATE12_RESULT.md)).

**Unknown sand.** Over 24 combinations of sand and contact, the atmospheric loop needs 91 to 115 m for one discharge. A 5 % margin on the worked length holds the pressure in only 11 of them. With the pipe sized for its own sand, control holds in all 24 ([Gate 16](GATE16_RESULT.md)).

**Every day.** Repeated daily, the 99 m store settles at 7.0 h, mainly because of heat loss. It takes 10 to 15 % more pipe with hot-air charging, or 5 to 10 % with heating at the pipe, to restore 8 h. Charging through the discharge loop returns air at 608 C to a fan assumed to stand 350 C ([Gate 17](GATE17_RESULT.md)).

## 9. What a designer can take from this
| Decision | Advice | Confidence |
|---|---|---|
| Sizing basis | Size on what the sand can supply, over repeated days, for the last peak in demand | Holds throughout the model |
| Pipe length | Measure the sand first. Until then the worked case spans 91 to 148 m | Low in absolute terms: the model failed against measurements |
| Fins | Use them. They save 21 to 53 % of the pipe and make it insensitive to a poor contact | Direction also seen in the experiment [2]; size and fin type are not settled |
| Air loop | Atmospheric, short passes, fan in the cool leg, for discharging only | Holds in 24 of 24 cases |
| Charging | Heat at the pipe or in the sand, not through this loop | Follows from the air temperatures; no heater was designed |
| Store temperature | Hotter needs less pipe, but creep limits a 20 x 2 mm pipe to about 6 bar at 1000 C | Stress is a screening value only |
| Control | Feedforward on steam demand, with a store sized to keep the fan off its limit | Simulation only |

## 10. Questions and answers
| Question | Answer |
|---|---|
| What limits heat extraction? | Conduction through the sand around the pipe |
| Why did the model disagree with measurements? | A resistance near the pipe explains the plain pipe; the fins remain unexplained |
| Would changing the model help? | Not on present evidence |
| Which fin design is best? | Unresolved: the model and the experiment rank them differently |
| Can steam demand be sustained? | In the model, for 8 h once, about 7 h daily, and less if a peak comes late |
| When does control lose authority? | When the fan reaches its power limit |

## 11. Limits
- Nothing is checked against a buried pipe above 70 C. The design cases run at 600 C.
- The ranges of sand and contact are not probabilities, so no confidence interval is given for any design figure.
- The contact values come from one low-temperature experiment, another sand and another rig.
- Insulation, heater power, fan efficiency, drum and sensor data are assumed, as marked in each gate.
- Pressure rules are screened, not assessed. Cost, thermal stress, corrosion, moisture, settling and heater design are not covered.

## 12. What would change these conclusions
1. The bench test, for conductivity and contact of one real sand.
2. The raw data behind reference [2], which the authors offer on request. They could explain the mismatch in its end conditions.
3. One finned pipe in one drum of sand at constant heat rate, ideally above 300 C.
4. Pressure drop of one serpentine at working flow.

## Sources
1. T. Nagentra Ramachandran, *Numerical Study of Charging and Discharging in a Sand Battery*, MSc thesis, Lund University, 2026, ISRN LUTMDN/TMHP-26/5689-SE.
2. *Experimental Study of a Silica Sand Sensible Heat Storage System Enhanced by Fins*, Energies 2024, 17, 5402.
3. Maskalunas et al. 2022, OSTI 1977653.
4. Baumann and Zunft, elib.dlr.de/96432.
5. Campanale and Moro, Sci. Rep. 2025, 15, 8352.

Pressure rules: Directive 2014/68/EU. Creep strength of 253 MA steel: Outokumpu Therma range datasheet, 2015.

**More:** [claims and their numbers](CLAIMS.md), [evidence and failures](EVIDENCE.md), [how to reproduce](REPRODUCE.md).
