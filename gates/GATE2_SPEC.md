# GATE 2 - pre-registration (written 2026-12-24, BEFORE any model-vs-DLR comparison was computed)

Purpose: test whether an independent 1-D two-phase packed-bed model, built from
first principles and run with **measured boundary conditions and no tuning**,
reproduces real heating and cooling fronts in a shallow packed bed of ceramic
spheres at 15 and 38 Nm3/h between ambient and about 770 K.  The bed is
alumina, not sand; the gate tests the *thermal-front physics* that a sand
discharge model also relies on (solid-gas exchange, axial conduction, wall
loss), not sand properties.

## Benchmark data
DLR/RWTH, Data in Brief 61 (2025) 111743; Mendeley Data doi
10.17632/3pp86gdvh4.2 (doi as cited by the data paper, not machine-verified
here).  The copy used was uploaded by the repository owner; files are listed with
SHA-256 in `data/DLR_MANIFEST.sha256`.  The raw data are not redistributed.
Nine runs: low-flow 1-3 (heat 38 Nm3/h for ~210 min, cool at 15), 4 (heat ~83
min, cool at 15), 5 (D50 particle batch, cool at 15), high-flow 6-8 (heat and
cool at 38), 9 (D50 batch, high flow).  Sampling 1 Hz.  Thermocouples: type N,
1 mm; bed levels at 25, 48, 75, 98 mm above the bed inlet plane, five per
level, plus headspace level 5 at 150 mm and 13 inlet-plane channels 15 mm
below the bed.

## What was looked at before this spec was written (data only, no model)
1. Channel ranges, spikes and flatlines.  Seven channels (TR402-337d,
   TR402-000e, TR403-153a/198b/243c/265d/288e) show electrical spikes up to
   1,870 C in runs 4, 6, 7, 8 (module fault, as stated by the data paper).
2. Heater and flow signals -> event times; "low/high flow" is the *cooling* flow.
3. Plateau temperature by channel letter: the letter a..e is a radial position
   (inferred from the data: temperature falls monotonically a>=b>=c>d>e, e is
   about 40 K colder than the core while the steel wall stays near 425 C).
   Radii of a..e are NOT in the supplied files and are not assumed.
4. Inlet plane: centre, r = 35 mm and r = 70 mm channels agree (480-489 C);
   the r = 95 mm ring is about 50-100 K colder.
5. Plateau of the core channels agrees across repeat runs within a few K
   (runs 1-3: 480-485 C; run-to-run differences between flow groups up to ~15 K).

## Model under test (`src/sdscreen/bed1d.py`, to be written after this spec)
Gas and solid temperatures Tg(z,t), Ts(z,t), bed height 0.100 m, cross-section
from diameter D.  Gas: storage + advection = h a_s (Ts - Tg); gas axial
conduction neglected.  Solid: (1-eps) rho_s c_s dTs/dt = d/dz(k_eff dTs/dz) +
h a_s (Tg - Ts) - lateral loss U_w (4/D)(Ts - T_amb), with the steel wall
(rho 7850, c 500 J/kgK, thickness t_w) lumped into the solid heat capacity.
h from Wakao-Kaguei, Nu = 2 + 1.1 Pr^(1/3) Re^0.6 (Re on particle diameter and
superficial velocity), times a multiplier.  Air properties from CoolProp at
1 atm (polynomial fits checked against CoolProp in the tests).  Alumina
c_p(T): linear interpolation of 775 (298 K), 940 (500 K), 1090 (800 K) J/kgK,
times a multiplier (handbook values of alpha-alumina; to be re-checked against a
primary source before any number from this gate is quoted outside the repository).
Numerics: finite volume, first-order upwind for the gas, backward Euler,
N = 200 cells, dt = 5 s (verification in C below).

## Inputs - measured, not tuned
* inlet gas temperature: mean of the eight inlet-plane channels at centre,
  r = 35 mm and r = 70 mm (flagged samples excluded), 30 s grid;
* mass flux: FRC101 (Nm3/h) times rho_N / A, 5 s median;
* T_amb and initial bed temperature: mean of all in-bed channels in the first 60 s.

## Uncertain inputs - sampled, never tuned (uniform, 200 draws, seed 2)
| input | range | nominal |
|---|---|---|
| porosity eps | 0.352-0.402 | 0.377 (measured value from the data paper; to be re-confirmed against the paper) |
| particle (Sauter) diameter | 2.06-2.20 mm | 2.130 mm (ParticleSizeAnalysis.xlsx) |
| particle density | 3300-3900 kg/m3 | 3600 (not in supplied files) |
| c_p multiplier | 0.90-1.10 | 1.0 |
| k_eff, solid axial | 0.5-3.0 W/mK | 1.75 |
| h multiplier | 0.7-1.3 | 1.0 |
| lateral loss U_w | 0-10 W/m2K (on the lateral surface) | 5 |
| steel wall thickness | 0-6 mm | 3 |
| rho_N (definition of "Nm3" unknown: 0 C or 20 C) | 1.204-1.293 kg/m3 | 1.2485 |
| bed diameter D | 0.190-0.220 m (the r = 95 mm inlet ring requires D > 0.19 m) | 0.205 |
Nominal = midpoint of each range except eps and d_p (measured).  Bed height is fixed at 0.100 m.

## Comparison targets
Per run and per level 1-4: the mean of channels a, b, c with flagged samples
removed (>= 2 channels required per 30 s cell).  Channels d, e, the steel/insulation
channels and level 5 are diagnostics only and never enter a pass criterion.
QA rules R1-R3 are in `src/sdscreen/dlr.py` (range, 31 s rolling-median spike rule at 25 K,
+/-2 sample dilation; flagged samples are excluded, never interpolated).
Windows: from heater-on to min(heater-off + 120 min, end of record), 30 s grid.
Pairs: 9 runs x 4 levels = 36 (run, level) pairs; 72 fronts (one heating, one cooling per pair).

## Metrics
* M1 RMSE (K) of the nominal case vs the measured level mean over the window.
* M2 band coverage = fraction of valid 30 s cells in which the measurement lies
  inside the [min, max] envelope of the 200-member ensemble.
* M3 front timing error (minutes) of the nominal case: t50 = time at which the curve
  crosses the midpoint between its pre-front value and its post-front plateau
  (heating: value at heater-on vs mean of the last 10 min before heater-off;
  cooling: that plateau vs the mean of the last 10 min of the window).
  Allowed error: max(2 min, 10 % of the time elapsed since the event).

## PASS criteria (all must hold; if any fails the gate FAILS)
* A: M2 >= 0.80 in at least 29 of 36 pairs, and M2 >= 0.50 in every pair.
* B: M1 <= 25 K in at least 29 of 36 pairs and <= 50 K in every pair; M3 within the
  allowed error in at least 58 of 72 fronts.
* C (numerics): nominal case, runs 1 and 6: RMS change of all four level curves
  between (N=200, dt=5 s) and (N=400, dt=2.5 s) < 2 K; energy closure of the
  adiabatic, loss-free, constant-property variant < 1e-3 relative.
* D (analytic): constant properties, no loss, k_eff = 0, step inlet, 200 -> 400 cells:
  RMS error of the gas outlet temperature against the Anzelius-Schumann series
  <= 2 % of the step height, for the nominal NTU and for NTU/3 and 3 x NTU.
* E (implementation): C core agrees with the pure-Python reference to 1e-9 K on a
  short case; QA tests (synthetic spike, ramp preserved) pass.

## Rules for reporting
* Results are reported whether or not the gate passes; failed criteria are named.
* No input is adjusted after the first model-vs-data comparison.  Any later
  variant is labelled "calibrated, not validation".
* Pre-registered calibrated variant (reported only if requested by the owner of the
  repository or if the gate fails): fit **only** U_w and the h multiplier to runs 1 and 2
  (levels 1-4, minimising RMSE), keep all other inputs nominal, and evaluate on the
  held-out runs 3-9 with the same M1-M3 definitions.  This tests whether the model
  structure, not just a tuned model, generalises across flows and particle batches.
* Claims allowed after this gate: only "reproduces/does not reproduce the DLR bed
  fronts at the stated tolerance with measured boundary conditions".  Nothing about
  sand, about any company's design or about scale-up.

## Addendum A1 (written before any model-vs-data comparison, same day)
* Model quantity compared with a thermocouple: arithmetic mean of the gas and solid
  temperatures in the model cell nearest the sensor height (a 1 mm junction among
  2.1 mm beads is neither purely gas nor purely solid).  Gas-only and solid-only curves
  are reported as diagnostics and never selected after the fact.
* Sensor heights are the nominal level heights 25, 48, 75, 98 mm above the bed inlet plane.
* The lateral loss acts on the solid phase only.
* Level 5 (150 mm) lies above the bed and is not modelled.
