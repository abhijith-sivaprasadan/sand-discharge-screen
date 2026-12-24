# sand-discharge-screen

Verification-first screening models for heat discharge from a sand-type particle thermal store.
Generic physics only. No knowledge of, and no claim to model, any company's proprietary design.
Pre-registered gates: each gate's specification was committed before its code or run, and failed gates are reported as failed, not tuned.

## What this repo is
- `bed1d`: 1-D two-phase packed-bed solver (finite volume, C core with a dense Python reference), three numerical orders.
- `radial`: tube-in-sand unit cell with optional contact resistance.
- `process`: Ergun pressure drop, counterflow effectiveness-NTU with LMTD cross-check, steam duty (CoolProp), layered standby loss and lumped cool-down, and a PED Article 4 threshold screen.
- `crosscheck`: analytic Bessel-series and finite-element solvers for the unit cell.
- `gates/`: the pre-registered specifications. `docs/`: result write-ups. `results/`: raw test output.

## Gate status
| Gate | Benchmark | Status |
|---|---|---|
| 1 | Sandia/Planet A testbed (Martell et al. 2023), Table 4 | FAILED as pre-registered (results/gate1.json) |
| 2 | DLR/RWTH packed bed to 773 K (Mendeley 10.17632/3pp86gdvh4.2) | FAILED as pre-registered (A: ensemble coverage, D: analytic accuracy); B, C, E passed (docs/GATE2_RESULT.md) |
| 3a | Second-order numerics (explicit correction) | FAILED as pre-registered: unstable at N=400, dt=2.5 s, NTU/3 (docs/GATE3A_RESULT.md) |
| 3b | Implicit second order, accuracy and stability | FAILED as pre-registered: observed order ratio 1.90-1.92 at two NTU factors, one of 20 stability cases overshoots 8.6 %; error at most 0.52 % at the production grid (docs/GATE3B_RESULT.md) |
| 4 | Radial unit cell | Verification V1-V4 passed; discharge time scales as 1/k (docs/GATE4_RESULT.md) |
| 5 | Process circuit and standby loss | All criteria passed (docs/GATE5_RESULT.md) |
| 6 | Unit-cell cross-check | Python finite volume, analytic series and finite elements agree within 0.04 % on t50. MATLAB, OpenModelica and ANSYS files are in `crosscheck/` and have NOT been run (docs/GATE6_RESULT.md) |
| 7 | Temperature-dependent properties and quartz transition, radial enthalpy model | All criteria passed; material assumptions move t50 up to 2.2x, quartz term about 1 %; inputs partly assumed (docs/GATE7_RESULT.md) |
| - | P&ID and PED screening | Generic sketch, Article 4 thresholds only; screening, not compliance (docs/PID_PED_SCREENING.md) |

## Claim boundaries
- The packed-bed model has not been validated: Gates 1 and 2 failed. A calibrated variant (fit on DLR runs 1-2, tested on 3-9) is reported as calibrated, not validation.
- The 300-600 C range of interest is outside every dataset used here (Sandia/Planet A is an analogue; DLR/RWTH reaches 773 K in a shallow bed).
- Conductivity: only 0.25-0.50 W/mK is sourced (Chung et al., arXiv 2105.02366, ceramic particle beds, not quartz sand). The 1.40 W/mK and 6.8e-4 m2K/W values that appear in Gate 4 are unsourced placeholders. Volumetric heat capacity in the radial model is a placeholder.
- The process modules are verified against analytic limits and a property library, not against any plant. No pressure drop, duty, area or loss figure for a real unit is claimed.
- The PED file screens thresholds only; it assigns no category and says nothing about compliance.

## Running
`pip install numpy scipy pandas scikit-fem CoolProp pytest`, the C core compiles itself with gcc on first import, then `python -m pytest tests/`. Gate 2 data are not redistributed: set `SDS_DLR_DIR` to the downloaded dataset (hashes in `data/DLR_MANIFEST.sha256`). Several tests (the original first-order Gate 2 accuracy cases) fail by design, because they record the pre-registered failures.

## Authorship
I set the research questions, verification gates and claim boundaries and carried out the analysis; AI tools assisted with parts of the coding and with checking the implementation.

## Related
Control-loop and requirement-based test evidence (Simulink/Stateflow, simulation only, synthetic heat pump) is in the separate HeatPumpTestBench-SL repository.

## Licence
MIT (see LICENSE).
