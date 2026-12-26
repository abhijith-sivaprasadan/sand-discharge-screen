# sand-discharge-screen

**How much steam can a hot sand store actually sustain, what limits it, and what fixes that?**

Version 1.0.1: a computational study. No measurements of its own yet.

A sand store holds plenty of heat, but it has to reach the pipe by conducting through sand, which is a poor conductor. This repo puts numbers on that limit, starting from a published study of a 0.5 m prototype designed by Solstice AB.

![Heat from the sand, as equivalent steam, against the published pipe capacity, and pipe needed against heat delivered](docs/headline.png)

## Findings
1. **The sand is the limit, by about 8 times.** The published study gives 45.6 kg/h of steam with the pipe wall held at 500 C. Starting from sand at 500 C, the same pipe draws 4.0 kW on average over the first 32 minutes. That is heat worth 5.6 kg/h by the study's own conversion, falling to 1.7 kg/h after 8 hours. This uses the study's own sand conductivity, 0.15 W/mK; at 0.30 the gap is still about 5.5 times.
2. **At the published air flow, most of that heat is too cool to make steam.** Outlet air drops below 110 C, the assumed minimum for boiling water, after about 3 minutes. So 5.6 kg/h is a heat rate, not steam produced. A real circuit needs less flow and warm return air.
3. **Temperature is the strongest lever, then conductivity and fins.** From 312 to 1000 C, the pipe needed per kilowatt falls about 7 times. Fins cut it by about 30 % and raise the share of heat delivered from 58 to 82 %. In the model, fins also make the length almost independent of a poor contact between pipe and sand (3 % longer, against 29 % for plain pipe).
4. **An air loop at atmospheric pressure looks workable.** For 45.6 kg/h of 5 bar steam over 8 hours, the model needs about 99 m of finned pipe, against 90 m with a 10 bar loop. The fan averages 0.7 kW, but needs four times that at the end.
5. **Fan and bypass control can hold the steam pressure, until the fan runs out.** In simulation, demand swings between 60 and 130 % stay within 0.1 bar of the 5 bar setpoint for 7 hours. Then a 130 % peak meets a cooling store and pressure is lost. A pipe sized for its own sand with 5 % to spare removes that. If the sand has not been measured, 5 % is not enough: the range tried needs about a quarter more.
6. **One good discharge is not a daily service.** Repeated every day, the same store gives about 7 hours of steam instead of 8, mainly because of heat loss. About 10 to 15 % more pipe restores it. The air loop as drawn cannot do the charging: air returns to its fan at 600 C.
7. **The model failed against a measured store.** With conductivity borrowed from another silica sand it predicted a 6.8 h discharge; the printed time was 17.6 h, and the plotted curves give about 9.6 h. A follow-up found that changing the sand conductivity or heat loss alone does not explain the miss: the data point to an extra resistance next to the pipe, and cannot give the conductivity itself. So the first thing to do on a real store is measure its sand, with the heat input, close to the pipe.

## Read more
| | |
|---|---|
| [Technical report](docs/REPORT.md) | The whole study: model, checks, failures, design advice |
| [Design note](docs/DESIGN_NOTE.md) | One page, with what I would test first |
| [Claim registry](docs/CLAIMS.md) | Each claim, its limits, and the result file behind each number |
| [Bench test plan](docs/BENCH_TEST_PLAN.md) | How to measure one real sand; **nothing measured yet** |
| [Flow sheet and pressure rules](docs/PID_PED_SCREENING.md) | Generic, screening only, not compliance |

## How far to trust it
**The numerics are checked. The physics is not validated.**

| | Result |
|---|---|
| Solver against closed forms, finite elements, MATLAB and OpenModelica | Agrees within 0.2 % |
| Coupled model against published CFD of the prototype | Outlet temperature rise within 15 %; oil heat transfer and pressure drop do not match |
| Model against a measured sand store, 15-70 C | **Failed** on discharge time, charge time and fin ranking |
| Fit to that store's plain pipe, tried on its fins | **Failed** by 7 to 8 K |
| Design conclusions over a range of sand and contact | Four of five hold; 5 % spare pipe does not |

- Pass limits were committed before each gate's code was run (Gate 13, exploratory, is the exception). Failures are kept and never tuned away: [all gates and failures](docs/EVIDENCE.md).
- Nothing here has been checked against measurements above 70 C for a buried pipe.
- Public information only. The prototype may have changed since the study, and nothing is claimed about Solstice's current design.

## Run it
Needs Python 3.10 and gcc.
```
pip install -r requirements.txt
python -m pytest tests -n 4
python run_gate11.py       # any single gate, 8 to 17
python reproduce.py        # reruns Gates 8 to 17 and compares every number
```
Recorded gate failures show as `xfailed`; if one ever starts passing, the suite goes red. Times, data and figures: [docs/REPRODUCE.md](docs/REPRODUCE.md).

## Main sources
- T. Nagentra Ramachandran, *Numerical Study of Charging and Discharging in a Sand Battery*, MSc thesis, Lund University, 2026, ISRN LUTMDN/TMHP-26/5689-SE. This work extends that study.
- *Experimental Study of a Silica Sand Sensible Heat Storage System Enhanced by Fins*, Energies 2024, 17, 5402.
- Directive 2014/68/EU, Annex II (pressure equipment); Outokumpu Therma range datasheet, 2015 (creep strength of 253 MA steel).
- Maskalunas et al. 2022, OSTI 1977653: silica sand conductivity, heat capacity, wall contact.
- Baumann and Zunft, elib.dlr.de/96432: quartz sand properties to 800 C.
- Campanale and Moro, Sci. Rep. 2025, 15, 8352: conductivity of 43 natural sands.

## Authorship
I set the research questions, verification gates and claim boundaries and carried out the analysis; AI tools assisted with parts of the coding and with checking the implementation.

More control work (also simulation only) is in the separate HeatPumpTestBench-SL repository. MIT licence.
