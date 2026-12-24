# Generic P&ID and PED screening - screening only, not compliance

Status: **a teaching-level sketch of a generic sand-bed heat-discharge circuit.** It is not any company's design, not an engineering drawing and not a compliance assessment. All pressures, volumes and sizes below are placeholders chosen to show how the screening works.

## 0. Worked case (Gate 11)

![Flow sheet of the worked case: sand store, bypass, steam generator and fan](flowsheet.png)

This circuit uses air inside buried pipes and real calculated values, and supersedes the placeholder packed-bed example below. Sizes, loop pressures and Annex II regions are in [GATE11_RESULT.md](GATE11_RESULT.md). `sdscreen.circuit.ped_table5` and `ped_table7` hold the regions, read from the charts in the Official Journal (L 189, 27.6.2014). They show where a size falls on the chart; they do not assign a category to a product.

Control of this circuit, simulated in [GATE12_RESULT.md](GATE12_RESULT.md): PT-201 (with steam flow) sets the fan, TT-102 sets the bypass, LT-201 sets the feed pump, and the fan stops at 5.25 bar. FT-201, the steam flow meter, is needed for the feedforward.

## 1. Generic circuit (block level)

Insulated sand bed (hot) -> gas circulation loop (blower) through the bed -> counterflow gas-to-water heat exchanger -> steam drum / steam outlet. Feedwater pump supplies the exchanger. Gas loop returns to the bed.

| Tag | Item | Purpose |
|---|---|---|
| TT-101 to TT-1xx | Thermocouples along the bed | Discharge front tracking (what `bed1d` and `radial` predict) |
| TT-201 / TT-202 | Gas temperature at exchanger inlet and outlet | Duty from enthalpy balance (checks `process.py` eps-NTU) |
| PDT-101 | Bed differential pressure | Compare with Ergun prediction |
| FT-301 | Gas flow | Sets bed Reynolds number |
| FT-401 | Feedwater flow | Steam duty |
| PT-401 | Steam pressure | Saturation temperature check |
| PSV-401 | Steam relief valve | Overpressure protection |
| LT-401 | Drum level | Dry-out protection |
| TT-301 | Gas return temperature | Standby and cool-down checks |

Control loops that would sit on this (blower speed on gas flow, feedwater valve on drum level, steam pressure control) are the kind of feedforward-plus-PI structure already demonstrated, in simulation only, in HeatPumpTestBench-SL. This repo does not include PLC code.

## 2. PED screening (Directive 2014/68/EU, Article 4 thresholds)

Source read for the thresholds: the Directive text on legislation.gov.uk (Article 4(1)). The directive applies above PS 0.5 bar. For fluids in Group 2 (non-dangerous, includes water, steam and air), items at or below these limits fall under sound engineering practice (Article 4(3)): vessels with V <= 1 L, or PS x V <= 50 bar.L; gas piping with DN <= 32, or PS x DN <= 1000 bar. Heated equipment generating steam above 110 C with V > 2 L is handled under Annex II Table 5 regardless of the Group 2 limits above.

`sdscreen.process.ped_article4_screen` encodes only these thresholds (tested at the boundary values). Examples with placeholder inputs:

| Item (placeholder) | Inputs | Screening result |
|---|---|---|
| Steam drum | PS 10 bar, V 50 L, heated, steam above 110 C | Table 5 applies: category must be assessed by the manufacturer |
| Gas piping | PS 2 bar, DN 200 | PS x DN = 400 bar, within sound engineering practice if gas only |
| Feedwater piping, liquid | not screened here: liquid piping uses a different table not checked in this repo |

## 3. What this does not do
- It does not assign a conformity category or module; the Annex II tables and a notified body decide that.
- It does not cover non-Group-2 fluids, liquid piping, safety accessories, assemblies, the Machinery Directive, ATEX, hot-surface and insulation requirements, or Swedish national rules (AFS, SS-EN 13445 and 12952 design codes).
- Whether the sand bed housing itself is pressure equipment depends on its design pressure and is not assumed here.

## Claim boundary
May say: "screened a generic steam-generating circuit against the Article 4 thresholds of the Pressure Equipment Directive, screening only". May not say: PED compliant, PED category assigned, or anything about a specific product.
