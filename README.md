# sand-discharge-screen

**How much steam can a hot sand store actually sustain, what limits it, and what fixes that?**

A sand store holds plenty of heat, but it has to reach the pipe by conducting through sand, which is a poor conductor. This repo puts numbers on that limit, starting from a published study of a 0.5 m prototype designed by Solstice AB.

![Steam rate from the sand against the published pipe capacity, and pipe needed against heat delivered](docs/headline.png)

## Findings
1. **The sand is the limit, by about 8 times.** The published study gives 45.6 kg/h of steam with the pipe wall held at 500 C. Starting from sand at 500 C, the same pipe averages 5.6 kg/h over the first 32 minutes, and 1.7 kg/h after 8 hours. This uses the study's own sand conductivity, 0.15 W/mK; at 0.30 the gap is still about 5.5 times.
2. **At the published air flow, the heat soon becomes too cool for steam.** Outlet air drops below 110 C after about 3 minutes. A real circuit needs less flow and warm return air.
3. **Temperature is the strongest lever, then conductivity and fins.** From 312 to 1000 C, the pipe needed per kilowatt falls about 7 times. Fins cut it by about 30 % and raise the share of heat delivered from 58 to 82 %. In the model, fins also make the length almost independent of a poor contact between pipe and sand (3 % longer, against 29 % for plain pipe).
4. **An air loop at atmospheric pressure looks workable.** For 45.6 kg/h of 5 bar steam over 8 hours, the model needs about 99 m of finned pipe, against 90 m with a 10 bar loop. The fan averages 0.7 kW, but needs four times that at the end.
5. **Fan and bypass control can hold the steam pressure, until the fan runs out.** In simulation, demand swings between 60 and 130 % stay within 0.1 bar of the 5 bar setpoint for 7 hours. Then a 130 % peak meets a cooling store and pressure is lost. A pipe sized for its own sand with 5 % to spare removes that. If the sand has not been measured, 5 % is not enough: the range tried needs about a quarter more.
6. **One good discharge is not a daily service.** Repeated every day, the same store gives about 7 hours of steam instead of 8, mainly because of heat loss. About 10 to 15 % more pipe restores it. The air loop as drawn cannot do the charging: air returns to its fan at 600 C.
7. **The model failed against a measured store.** With conductivity borrowed from another silica sand it predicted a 6.8 h discharge; the printed time was 17.6 h, and the plotted curves give about 9.6 h. A follow-up found that changing the sand conductivity or heat loss alone does not explain the miss: the data point to an extra resistance next to the pipe, and cannot give the conductivity itself. So the first thing to do on a real store is measure its sand, with the heat input, close to the pipe.

The one-page version, with what I would test first: [docs/DESIGN_NOTE.md](docs/DESIGN_NOTE.md). A plan to measure the conductivity of a real sand is in [docs/BENCH_TEST_PLAN.md](docs/BENCH_TEST_PLAN.md); nothing has been measured yet. What is supported, what failed and what is open is on one page: [docs/EVIDENCE.md](docs/EVIDENCE.md).

## How far to trust it
Each gate's question, inputs and pass limits were committed before its code was run. Failures are kept and never tuned away. Gate 13 is the exception: it is exploratory, with its limits written down alongside the code.

| Gate | Compared with | Result |
|---|---|---|
| [8](docs/GATE8_RESULT.md) | Published CFD of the Solstice prototype (Lund University, 2026) | **Failed overall.** Coupled sand and fluid model passes: outlet temperature rise within 15 %. Oil heat transfer and pressure drop do not match |
| [9](docs/GATE9_RESULT.md) | Measured sand store with plain and finned pipe, 15-70 C (Energies 2024, 17, 5402) | **Failed.** Discharge time, charge time and fin ranking all missed |
| [10](docs/GATE10_RESULT.md) | Closed form and independent finite elements | Passed. Compares design options; does not predict a unit |
| [11](docs/GATE11_RESULT.md) | Closed forms, Gate 8 and Gate 10 models, design limits | Passed. Air loop, steam generator, fan, pipe wall and pressure-rule screening for one worked case |
| [12](docs/GATE12_RESULT.md) | CoolProp, Gate 11, pressure limits | **Failed on one of nine:** constant demand lasts 5.8 % longer than Gate 11 (limit 5 %). Pressure, temperature, level and trip criteria pass |
| [13](docs/GATE13_RESULT.md), exploratory | Gates 7 and 8, a separate solver | Solver agrees within 0.4 %. Temperature-dependent sand properties shift discharge and charge times by only 3 to 5 % |
| [14](docs/GATE14_RESULT.md) | Temperature curves from the Gate 9 experiment | **Failed.** Fits the plain pipe within 1.4 K, but misses held-out fin cases by 7 to 8 K. Shows which causes the data can and cannot separate |
| [15](docs/GATE15_RESULT.md) | Simulated bench runs with realistic errors | **Failed on two of eight.** The rig can separate sand from contact, but not with the analysis and power first planned; the plan was changed |
| [16](docs/GATE16_RESULT.md) | Gates 10 to 12 rerun over the range of sand and contact | **Failed on one of five conclusions:** 5 % spare pipe is not enough. Fins, atmospheric loop, controller and temperature conclusions hold throughout |
| [17](docs/GATE17_RESULT.md) | Gate 11, mirrored discharge, daily targets | **Failed on three of eight.** Repeated days give 7.0 h of steam, not 8; the charging air is too hot for the fan and costs too much fan power |
| [4](docs/GATE4_RESULT.md), [6](docs/GATE6_RESULT.md), [7](docs/GATE7_RESULT.md) | Analytic series, finite elements, MATLAB, OpenModelica | Passed. The basic conduction solver agrees with four other methods within 0.1 % |
| [5](docs/GATE5_RESULT.md) | Analytic limits, steam tables | Passed: pressure drop, heat exchanger, steam duty, standby loss |
| 1, [2](docs/GATE2_RESULT.md), [3a](docs/GATE3A_RESULT.md), [3b](docs/GATE3B_RESULT.md) | Packed beds with gas blown through (Sandia/Planet A, DLR/RWTH) | **Failed.** Kept as a record; a different concept from a buried pipe |

- Gate 8 compares one simulation with another. No data from the prototype itself were available.
- Nothing here has been checked against measurements above 70 C for a buried pipe.
- Public information only. The prototype may have changed since the study, and nothing is claimed about Solstice's current design.
- A generic [flow sheet](docs/flowsheet.png) and pressure-equipment screening are in [docs/PID_PED_SCREENING.md](docs/PID_PED_SCREENING.md). It is screening, not compliance.

## Run it
Needs Python 3.10 and gcc.
```
pip install -r requirements.txt
python run_gate8.py
python run_gate9.py
python run_gate10.py
python run_gate11.py
python run_gate12.py
python run_gate13.py
python run_gate14.py    # several minutes
python run_gate15.py    # about 2 minutes
python run_gate16.py    # several minutes
python run_gate17.py    # about 2 minutes
python make_figure.py
python make_flowsheet.py
python -m pytest tests -n 4
```
The other scripts take under a minute each. Recorded gate failures show as `xfailed`; if one ever starts passing, the suite goes red. The Gate 2 test that reads the DLR data skips unless `SDS_DLR_DIR` points to the dataset (Mendeley 10.17632/3pp86gdvh4.2, not redistributed).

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
