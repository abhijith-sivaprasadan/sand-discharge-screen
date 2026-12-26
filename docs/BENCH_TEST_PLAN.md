# Bench test plan - how well does dry sand conduct heat?

Status: **plan only, nothing measured yet.** Freeze the "Pass limits" section with a commit before the first run.

**Why:** published values for dry sand run from 0.15 to about 0.30 W/mK near room temperature, and Gate 9 failed with a borrowed one. This test measures one real sand, then checks whether the repo's conduction model predicts a second run on the same rig.

**Method:** a thin heated rod stands in a tube of dry sand. How fast the rod warms gives the conductivity. This is the needle-probe principle of ASTM D5334, but not a test to that standard: the rod is larger and shop-made.

> **Changed on 26 Dec 2026 after [Gate 15](GATE15_RESULT.md), before any measurement.** Gate 14 suggests the contact between metal and sand may be far worse than first assumed. The run now starts at 3 W instead of 4 W, and the main result is a joint fit of rod and sand sensors, because the slope alone could read 12 % low.

> **Changed again on 26 Dec 2026 after [Gate 18](GATE18_RESULT.md), before any measurement.** Rehearsed on made-up data, the old limit for run 5 rejected up to 1 good rig in 5 and nearly always missed a doubled contact. It is replaced by B4 and B5 below, and the prediction is now written, sealed and scored by `predict_bench.py`.

![Build drawing of the rig](bench_rig.png)

## What to expect
Room at 22 C, sand at 1600 kg/m3 (simulated, results/gate15.json). "Poor contact" is 0.020 m2K/W, in the range Gate 14 found.

| Sand conductivity | Rod after 5 h at 3 W, good / poor contact | Rod after 5 h at 4 W, good / poor contact |
|---|---|---|
| 0.15 W/mK | 56 / 66 C | 67 / **80 C, over the 75 C stop** |
| 0.28 W/mK | 42 / 52 C | 49 / 63 C |

| Method | Uses | Expected uncertainty (95 %) |
|---|---|---|
| **Joint fit (main result)** | Rod and three sand thermocouples over 5 h; also gives heat capacity and contact | about 4 % |
| Slope (cross-check) | Rod temperature from 10 to 45 min, corrected with the fitted contact | about 5 % |

The rod reading is what separates the sand from the contact, so **the rod thermocouple matters most**. Both methods need the rod's heat capacity, so **weigh the rod**.

The uncertainties assume typical errors: 0.5 mm position, 0.1 K offset after zeroing, 1 % each on power and length, 0.3 K room drift. They cover one filling; refilling the tube adds its own spread, which the test measures.

## Parts
Prices marked * were seen online on 24 Dec 2026, others are my estimates. **Try to borrow the logger, supply and multimeter first**: a university lab, makerspace or workplace is likely to have all three.

| Part | Detail | SEK |
|---|---|---|
| Sand | Quartz filter sand 0.4-0.8 mm, 25 kg (Hornbach); 6 kg per filling | 99* |
| Tube | Ventilation duct, 125 mm, at least 340 mm long, plus end cap | 150 |
| End insulation | 30 mm foam (XPS), top and bottom | 50 |
| Rod | Stainless tube 6 x 0.5 mm, 360 mm | 80 |
| Heater wire | Kanthal A-1, 0.25 mm: four passes of 300 mm = 1.2 m, about 35 ohm | 80 |
| Sleeving | Glass-fibre or PTFE, over every pass | 60 |
| Supply | 12 V DC, 1 A, enclosed and CE marked, with a 1 A fuse in the lead | 150 |
| Cut-off | Thermal fuse, 77 C, tied to the rod about 20 mm below the sand surface and wired in series | 30 |
| Thermocouples | 5 x type K, glass-fibre, thin wire (0.2-0.3 mm) | 500 |
| Logger, option A | 5 x MAX31856 board (Electrokit, Malmo, 269* each) and a small microcontroller | 1 450 |
| Logger, option B | PicoLog TC-08, ready made | GBP 349* |
| Multimeter | Volts at the rod ends, amps in the lead | 300 |
| Scales, calipers | 1 g and 0.1 mm | 300 |
| Spacers | Two thin plastic discs with drilled holes | 20 |
| Check material | Agar powder, 5 g per litre of water; plastic pipe with a glued bottom | 150 |
| Mask, goggles | P3 mask | 200 |

About **3 600 SEK** with option A and nothing borrowed; about 1 400 SEK if logger, supply, multimeter and scales are borrowed.

## Safety
- **Power is limited by design.** 35 ohm on 12 V gives 4 W, whatever goes wrong with the control. Do not use a stronger supply.
- **Set the supply before connecting the rod.** With an adjustable supply, set 10.2 V and a current limit of 0.35 A with nothing connected, then switch off and connect. Never go above 12 V and 0.4 A.
- **Stop at 75 C on the rod.** In open air the rod can pass 80 C, so never power it outside the sand.
- **Never leave it on unattended.** Put it on a non-flammable surface.
- **Quartz dust harms lungs.** The Swedish limit is 0.1 mg/m3 of respirable quartz. Buy washed, coarse sand, pour slowly outdoors or with good ventilation, wear the P3 mask, and clean up damp: no dry sweeping.
- **Drying:** thin layer in an oven at 105-110 C, with ventilation. Wet sand can spit if heated quickly.
- Unplug before touching the wiring. Check that heater and steel tube are insulated from each other (no reading on the highest ohm range).

## Build
1. Thread four sleeved passes of heater wire through the steel tube. The part inside the sand must be 300 mm. Crimp copper leads on and fill the tube with fine dry sand.
2. **Weigh the finished rod and measure its length.** Heat capacity over the sand height = mass within 300 mm x about 500 J/kgK.
3. Attach two voltage-sensing wires where the heater leaves the tube.
4. Drill the two spacers at 0, 12, 25 and 45 mm, 120 degrees apart. Fit them 60 mm above and below mid-height.
5. Stretch a thin nylon thread between the spacers at each radius. Tie a thermocouple to it with the tip at mid-height and its wire running straight up. Vertical wires follow the temperature lines and carry away little heat.
6. Tie one thermocouple to the rod at mid-height, insulated from the steel.
7. Measure the real thermocouple radii with calipers at both spacers. Put all values in `bench/rig.json`.

## Runs
| # | Run | How | Time |
|---|---|---|---|
| 0 | Zero | All five sensors in the filled tube, heater off, overnight, then log 1 h. Differences from the average become `zero_offset_K` | 1 night |
| 1 | Known material | Agar gel, heater on for 1 h. Expect 0.606 W/mK at 25 C | half a day |
| 2 | Dry sand, filling 1 | Dry until two weighings an hour apart differ by under 0.1 %; cool in a closed box; pour evenly; weigh what goes in. Heat 5 h at constant **3 W** (10.2 V on 35 ohm). Use 4 W in later runs only if the rod stayed below 60 C | 1 day |
| 3, 4 | Fillings 2 and 3 | Empty, refill the same way, repeat run 2 | 2 days |
| 5 | Prediction test | Filling 3, back at room temperature. 2 h at 3 W, 1 h at 1.5 W, 2 h off, switching within a minute of the plan. **Freeze and commit the prediction before switching on** (below) | 1 day |
| 6 | Sand as bought | Not dried, weighed for moisture, 1 h | half a day |

Between runs, wait until all sensors agree within 0.2 K; allow one night. Power goes with voltage squared: 3 W needs 10.2 V and 1.5 W needs 7.2 V on 35 ohm. Use an adjustable supply, or 12 V with a 6 ohm resistor in series for 3 W and 23 ohm for 1.5 W (5 W types).
For run 1, use a separate plastic pipe and seal the lower end of the rod. Dry the rod fully afterwards.

**Log** every 10 s: the columns of `bench/log_template.csv`. Note volts and amps at the start, after 10 min and each hour. Keep the room steady: no sun, no fan, no open window.

**Analyse** runs 1-4: `python analyse_bench.py run2.csv bench/rig.json`. For run 1, use a second copy of `rig.json` holding that pipe's radius and the gel mass. Keep one `rig.json` per filling, with its own sand mass and sensor radii.

**Predict run 5** after run 4:
```
python predict_bench.py freeze frozen.json --runs run2.csv run3.csv run4.csv --rigs rig2.json rig3.json rig4.json
git add frozen.json run2.csv run3.csv run4.csv rig2.json rig3.json rig4.json
git commit -m "Prediction of run 5"        # push it too: the date on GitHub is the evidence
```
**Score run 5** afterwards. This step never fits anything, and stops if the frozen file was changed or not committed:
```
python predict_bench.py score frozen.json run5.csv --figure run5.png
```
If the power was more than 5 % of 3 W away from the plan, the sand did not start at room temperature, or the log has gaps, the answer is "not a valid test": repeat the run with the same frozen file.

![Example of the run 5 figure, drawn from made-up data](run5_rehearsal.png)
*Example with made-up data. Nothing here is measured.*

## Pass limits (freeze before run 1)
| ID | Check | Limit | If it fails |
|---|---|---|---|
| B1 | Agar gel against 0.606 W/mK | 10 % | Stop. Check power, length and rod heat capacity before any sand result |
| B2 | Fit against slope, each filling | 10 % | Check positions and offsets; report both values |
| B3 | Spread of the three fillings, highest to lowest | 10 % | Report the range as the result, not the mean |
| B4 | Run 5 predicted from fillings 1-3, three sand sensors, 10 min means | 20 % of each sensor's peak rise | Report as a model failure, as in Gate 9 |
| B5 | Same run, rod and sand sensors: points inside the prediction's 95 % band | at least 90 % | As B4. Rod only: suspect the contact |

In simulated tests with realistic errors, 95 % came within 8 % on B2 (at the 4 W first planned). For run 5, B4 and B5 found every doubled contact and every 30 % error in conductivity, but **also rejected about 1 good rig in 9** ([Gate 18](GATE18_RESULT.md)). So if run 5 fails, repeat it once with the same frozen file and report both.

## What the result can and cannot say
**Can:** the conductivity of this sand, dry, packed this way, at roughly 25-60 C, with an uncertainty; whether it is nearer the 0.15 used in the published Solstice study, or the 0.28 borrowed in Gate 9; how much moisture matters; whether the model predicts a second run on the same rig and filling, with changing power.

**Cannot:** anything at 600 C, where radiation between grains matters; the sand in Gate 9 or in Solstice's store; "validated".

**Next step if it works:** put four aluminium strips on the rod and repeat. Gate 9 could not explain how fins behave in sand, and this rig could.

## Sources
- ASTM D5334, thermal needle probe: method and check materials (agar water 0.606 W/mK, glycerine 0.285 W/mK at 25 C).
- Quartz dust: Arbetsmiljoverket, "Kvartsdamm" (av.se). The 0.1 mg/m3 figure is from secondary Swedish guides quoting the rules.
- PicoLog TC-08 datasheet: +/-(0.2 % of reading + 0.5 C), which is why the zero run is needed.
- Assumed: contact between rod and sand, still-air cooling, end losses, sand heat capacity 800 J/kgK. The test measures the last one.
