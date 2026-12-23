# Gate 1 specification (written BEFORE the model was run)

Benchmark: Martell, McLaughlin and Armijo (Sandia), SolarPACES 2023, doi:10.52825/solarpaces.v2i848.
Planet A Energy heat-extraction testbed: sand-like bed, resistive heating below, air flowed over the surface.

Measured end-of-phase mean bed temperatures (their Table 4):
- charge (700 W, 7 h, from ambient): 173.46 C
- hold (10 h after charge):          151.09 C
- discharge (separate run, from 250 C, 15 h, 12 L/min air at 25 C): 189.98 C

Inputs taken from the paper only: Table 1 properties (sand rho 1500, cp 800, k 0.2;
insulation k 0.04; air), 6 in insulation, h_out 5 W/m2K, T_amb 25 C, heater 700 W over
0.678 m2 (700 W / 1032 W/m2), sand height = half the box height, flow 0.000233 kg/s.
Geometry inference: the 72x30x23 in dimensions are OUTER; inner = 60x18x11 in
(heated area 0.697 m2 vs 0.678 m2 implied by the paper, 3 % apart).

Uncertain inputs (not in the paper) are sampled, not tuned:
steel wall thickness, insulation k, sand k, sand rho, sand cp, gap heat-transfer
coefficient, laminar Nusselt number, outer h.

PASS criteria, fixed now:
 A. Each measured end-of-phase temperature lies inside the min-max band of the ensemble.
 B. The nominal case is within 5 % (charge, hold) and 10 % (discharge) of the measured
    value in degrees Celsius as reported.
 C. Energy closure better than 1e-6 relative; grid and time-step change below 0.5 K.
 D. Lumped-capacitance analytic test passes to 1e-3 relative.
If A fails, the gate FAILS and is reported as failed. No post-hoc retuning counts as a pass;
a calibrated variant may be shown, labelled "calibrated, not validation".

## Ensemble ranges (declared before the ensemble run; the nominal case had been run once first)
steel wall 0-3 mm; insulation k 0.03-0.05 W/mK; sand k 0.15-0.35 W/mK; sand rho 1400-1600 kg/m3;
sand cp 750-900 J/kgK; gap h 5-20 W/m2K; laminar Nu 3.5-6; outer h 3-10 W/m2K.
Uniform sampling, 400 draws, seed 1. Geometry (inner 60x18x11 in, sand depth = half) is NOT sampled.
