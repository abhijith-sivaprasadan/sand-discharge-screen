# Bench test plan - how well does dry sand conduct heat?

Status: **plan only, nothing measured yet.** Freeze the "Pass limits" section with a commit before the first run.

**Why:** published values for dry sand run from 0.15 to about 0.30 W/mK near room temperature, and Gate 9 failed with a borrowed one. This test measures one real sand, then checks whether the repo's conduction model predicts a second run on the same rig.

**Method:** a thin heated rod stands in a tube of dry sand. How fast the rod warms gives the conductivity. This is the needle-probe principle of ASTM D5334, but not a test to that standard: the rod is larger and shop-made.

![Build drawing of the rig](bench_rig.png)

## What to expect
Room at 22 C, 4 W, sand at 1600 kg/m3 (simulated, results/bench_design.json).

| Sand conductivity | Rod, highest | Sand at 12 / 25 / 45 mm |
|---|---|---|
| 0.15 W/mK | 70 C | 49 / 39 / 31 C |
| 0.28 W/mK | 50 C | 39 / 33 / 29 C |

| Method | Uses | Expected uncertainty (95 %) |
|---|---|---|
| **Slope (main result)** | Rod temperature from 10 to 45 min | about 5 % |
| Fit | Three sand thermocouples over 5 h; also gives heat capacity | about 8 % |

The slope is the main result because it does not depend on where the thermocouples sit. A position error of 0.5 mm alone costs the fit about 7 %. The rod is not an ideal line, so its slope reads about 3 % low; the script corrects this. That correction needs the rod's heat capacity, so **weigh the rod**: a 30 % error there moves the result by 3 %.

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
| 2 | Dry sand, filling 1 | Dry until two weighings an hour apart differ by under 0.1 %; cool in a closed box; pour evenly; weigh what goes in. Heat 5 h at constant power | 1 day |
| 3, 4 | Fillings 2 and 3 | Empty, refill the same way, repeat run 2 | 2 days |
| 5 | Prediction test | Filling 3, back at room temperature. 2 h at full power, 1 h at half, 2 h off. **Write down the model's prediction before switching on** | 1 day |
| 6 | Sand as bought | Not dried, weighed for moisture, 1 h | half a day |

Between runs, wait until all sensors agree within 0.2 K; allow one night. Half power in run 5 needs 8.5 V, so use an adjustable supply or add a second 15 ohm, 5 W resistor in series.
For run 1, use a separate plastic pipe and seal the lower end of the rod. Dry the rod fully afterwards.

**Log** every 10 s: the columns of `bench/log_template.csv`. Note volts and amps at the start, after 10 min and each hour. Keep the room steady: no sun, no fan, no open window.

**Analyse** runs 1-4: `python analyse_bench.py run2.csv bench/rig.json`. Run 1 lasts only 1 h, so use its slope result alone, with a second copy of `rig.json` holding that pipe's radius and the gel mass.

## Pass limits (freeze before run 1)
| ID | Check | Limit | If it fails |
|---|---|---|---|
| B1 | Agar gel against 0.606 W/mK | 10 % | Stop. Check power, length and rod heat capacity before any sand result |
| B2 | Fit against slope, each filling | 10 % | Check positions and offsets; report both values |
| B3 | Spread of the three fillings, highest to lowest | 10 % | Report the range as the result, not the mean |
| B4 | Run 5 predicted from fillings 1-3, three sand sensors, 10 min means | 15 % of each sensor's peak rise | Report as a model failure, as in Gate 9 |

In simulated tests with realistic errors, 95 % came within 8 % on B2 and within 15 % on B4. Tighter limits would often fail a good rig.

## What the result can and cannot say
**Can:** the conductivity of this sand, dry, packed this way, at roughly 25-60 C, with an uncertainty; whether it is nearer the 0.15 used in the published Solstice study, the 0.19 that fitted Gate 9, or 0.28; how much moisture matters; whether the model predicts a real rig.

**Cannot:** anything at 600 C, where radiation between grains matters; the sand in Gate 9 or in Solstice's store; "validated".

**Next step if it works:** put four aluminium strips on the rod and repeat. Gate 9 could not explain how fins behave in sand, and this rig could.

## Sources
- ASTM D5334, thermal needle probe: method and check materials (agar water 0.606 W/mK, glycerine 0.285 W/mK at 25 C).
- Quartz dust: Arbetsmiljoverket, "Kvartsdamm" (av.se). The 0.1 mg/m3 figure is from secondary Swedish guides quoting the rules.
- PicoLog TC-08 datasheet: +/-(0.2 % of reading + 0.5 C), which is why the zero run is needed.
- Assumed: contact between rod and sand, still-air cooling, end losses, sand heat capacity 800 J/kgK. The test measures the last one.
