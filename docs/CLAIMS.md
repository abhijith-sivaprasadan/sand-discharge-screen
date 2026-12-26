# Claim registry

Written by `make_claims.py`; do not edit by hand. Every number is compared with its result file by `tests/test_claims.py`.

**No claim here is a validated prediction of a real store.** The two tests against measurements (C05, C08) failed.

| Class | Meaning |
|---|---|
| N | Numerical check: the equations are solved correctly |
| R | Compared with an outside reference (a simulation or a measurement) |
| F | Fitted to published data |
| P | Prediction of measurements not used in a fit |
| D | Design conclusion inside the model, with stated inputs |

| ID | Claim | Class | Status | Holds for | Does not show |
|---|---|---|---|---|---|
| C01 | The finned-cell solver agrees with independent finite elements within 0.2 % | N | Passed | Linear conduction, constant properties | That the inputs describe real sand |
| C02 | The coupled sand and fluid model follows the published prototype CFD within 15 % | R | Passed | The prototype geometry, first 32 minutes | Agreement with the real prototype: the reference is a simulation |
| C03 | Oil heat transfer and pressure drop do not match that CFD | R | Failed | Small serpentine pipes | Which side is right |
| C04 | Starting from 500 C sand, the prototype pipe draws heat worth 5.6 kg/h of steam (4.0 kW) on average over 32 minutes, against 45.6 kg/h with the wall held hot. At the published air flow the outlet falls below 110 C after about 3 minutes | D | Supported in the model | Sand at 0.15 W/mK, 0.123 m3 | A steam rate, measured or modelled: 5.6 kg/h is heat divided by 2.59 MJ/kg |
| C05 | With borrowed sand properties the model predicts a measured store | P | Failed | 15 to 70 C, water pipe, copper fins | Why it failed (see C06, C07) |
| C06 | An extra resistance next to the pipe explains the plain-pipe curves; conductivity, heat capacity or heat loss alone do not | F | Supported for the plain pipe only | One experiment, 15 to 70 C | What the resistance is: contact, loose sand or a misplaced sensor |
| C07 | Published temperature curves alone cannot give the conductivity: 0.18 to 0.48 W/mK all fit | F | Supported | This experiment and this model | The conductivity of any sand |
| C08 | The plain-pipe fit predicts the held-out finned stores | P | Failed | 20 annular and 8 radial fins | What is missing from the fin model |
| C09 | Temperature is the strongest lever: 312 to 1000 C cuts the pipe per kilowatt about 7 times | D | Supported; survives Gate 16 | Pipe surface kept above 200 C for 8 h | That a 1000 C store is practical |
| C10 | Eight radial fins cut the pipe by about 30 % and raise the usable heat delivered from 58 to 82 % | D | Supported in the model; fin model unconfirmed (C05, C08) | 600 C, 0.30 W/mK, 150 mm spacing | The size of the benefit in a real store |
| C11 | An atmospheric air loop can raise 45.6 kg/h of 5 bar steam for 8 h with about 99 m of finned pipe, once | D | Supported in the model; survives Gate 16 | Uniform 600 C start, 0.30 W/mK, 3 m passes | A prediction of a unit |
| C12 | Fan and bypass control holds 5 bar steam through 60 to 130 % demand until the fan reaches its limit | D | Supported in simulation; survives Gate 16 | First 7 h of the worked case | Behaviour of real hardware |
| C13 | Temperature-dependent sand properties move discharge and charge times by only 3 to 5 % | N | Exploratory | Plain pipe, one property curve | Other property curves; anything measured |
| C14 | The planned bench rig could give conductivity within 3.4 % and separate it from the contact | N | Supported in simulation | Joint fit of rod and sand sensors | Any property: nothing has been measured |
| C15 | 5 % spare pipe is enough margin | D | Not supported: 11 of 24 cases | Unmeasured sand, one discharge | The odds of failure: the range is not a probability |
| C16 | The worked case gives 8 h of steam every day | D | Not supported: 7.0 h | 400 mm insulation, hot-air charging at 650 C | How a real store is charged |
| C17 | The discharge air loop can also charge the store | D | Not supported: 608 C at the fan | Fan in the return leg, up to twice the design flow | That charging is impossible: heating at the pipe avoids it |
| C18 | The bench prediction test would notice a wrong model: every doubled contact and every 30 % error in conductivity in 60 rehearsals | N | Supported in simulation; also rejects 12 % of good rigs | Made-up data with assumed errors | Any prediction of a real rig: nothing has been measured |

## Where each number comes from

| ID | Gate | Recorded in | Numbers checked |
|---|---|---|---|
| C01 | [spec](../gates/GATE10_SPEC.md), [result](GATE10_RESULT.md) | `31dbb6c` | 0.17: `gate10.json` criteria/V2 finite elements/value |
| C02 | [spec](../gates/GATE8_SPEC.md), [result](GATE8_RESULT.md) | `5dca180` | 15: `gate8.json` criteria/B2 outlet temperature rise/worst_pct |
| C03 | [spec](../gates/GATE8_SPEC.md), [result](GATE8_RESULT.md) | `5dca180` | 54: `gate8.json` criteria/A3 oil Nusselt/worst_pct<br>190: `gate8.json` criteria/A4 pressure drop/worst_pct |
| C04 | [spec](../gates/GATE8_SPEC.md), [result](GATE8_RESULT.md) | `5dca180` | 5.6: `gate8.json` steam/773K/mean_steam_formula_first_1899s<br>4: `gate8.json` steam/773K/mean_steam_formula_first_1899s<br>3.1: `gate8.json` steam/773K/outlet_below_383K_after_s |
| C05 | [spec](../gates/GATE9_SPEC.md), [result](GATE9_RESULT.md) | `def4fc0` | 6.8: `gate9.json` predicted/plain/discharge_h<br>17.6: `gate9.json` measured/plain/discharge_h<br>9.6: `gate14.json` end_conditions/plain/all_below_25_h |
| C06 | [spec](../gates/GATE14_SPEC.md), [result](GATE14_RESULT.md) | `cc34a58` | 1.6: `gate14.json` plain_fits/Rc/rms<br>3.6: `gate14.json` plain_fits/k/rms<br>3.6: `gate14.json` plain_fits/rho_c/rms<br>4.3: `gate14.json` plain_fits/loss/rms |
| C07 | [spec](../gates/GATE14_SPEC.md), [result](GATE14_RESULT.md) | `cc34a58` | 0.18: `gate14.json` profiles/k/low<br>0.48: `gate14.json` profiles/k/high |
| C08 | [spec](../gates/GATE14_SPEC.md), [result](GATE14_RESULT.md) | `cc34a58` | 8.3: `gate14.json` criteria/P2 held out 20 annular/value<br>6.6: `gate14.json` criteria/P2 held out 8 radial/value |
| C09 | [spec](../gates/GATE10_SPEC.md), [result](GATE10_RESULT.md) | `31dbb6c` | 14.9: `gate10.json` levers_600C_8h/start 312 C/m_per_kW<br>2.1: `gate10.json` levers_600C_8h/start 1000 C/m_per_kW<br>2.1: `gate16.json` span/none |
| C10 | [spec](../gates/GATE10_SPEC.md), [result](GATE10_RESULT.md) | `31dbb6c` | 4.2: `gate10.json` levers_600C_8h/base/m_per_kW<br>2.8: `gate10.json` levers_600C_8h/fins 8 radial/m_per_kW<br>58: `gate10.json` levers_600C_8h/base/share<br>82: `gate10.json` levers_600C_8h/fins 8 radial/share |
| C11 | [spec](../gates/GATE11_SPEC.md), [result](GATE11_RESULT.md) | `eee15ae` | 98.7: `gate11.json` added_after_first_run/3/L_m<br>2.4: `gate11.json` added_after_first_run/3/fan_share_mean<br>90: `gate11.json` added_after_first_run/1/L_m<br>24: `gate16.json` criteria/R2 atmospheric loop/value |
| C12 | [spec](../gates/GATE12_SPEC.md), [result](GATE12_RESULT.md) | `7c73233` | 4.91: `gate12.json` criteria/D1 pressure 0-6 h/value/0<br>5.06: `gate12.json` criteria/D1 pressure 0-6 h/value/1<br>24: `gate16.json` criteria/R4 controller, pipe sized for its sand/value |
| C13 | [spec](../gates/GATE13_SPEC.md), [result](GATE13_RESULT.md) | `1e9f7dc` | 4.17: `gate13.json` discharge/hours_nonlinear/50 %<br>4.34: `gate13.json` discharge/hours_constant/50 % |
| C14 | [spec](../gates/GATE15_SPEC.md), [result](GATE15_RESULT.md) | `0cd4f92` | 3.4: `gate15.json` criteria/D1 conductivity/value<br>12: `gate15.json` criteria/D4 planned slope method/value<br>80: `gate15.json` criteria/D5 hottest rod/value |
| C15 | [spec](../gates/GATE16_SPEC.md), [result](GATE16_RESULT.md) | `0cd4f92` | 11: `gate16.json` criteria/R3 five percent more pipe/value |
| C16 | [spec](../gates/GATE17_SPEC.md), [result](GATE17_RESULT.md) | `2a84501` | 7: `gate17.json` criteria/D1 steam hours every day/value |
| C17 | [spec](../gates/GATE17_SPEC.md), [result](GATE17_RESULT.md) | `2a84501` | 608: `gate17.json` criteria/D2 air at the charging fan/value<br>0.64: `gate17.json` criteria/D4 steam per electricity/value |
| C18 | [spec](../gates/GATE18_SPEC.md), [result](GATE18_RESULT.md) | `c79832a` | 100: `gate18.json` confirmation/criteria/E2 finds conductivity +30 %/value<br>100: `gate18.json` confirmation/criteria/E3 finds a doubled contact/value<br>12: `gate18.json` confirmation/found_pct/none |
