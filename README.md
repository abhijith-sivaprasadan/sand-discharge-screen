# sand-discharge-screen (work in progress, day 2 of 5)

Verification-first screening models for sand-type particle thermal storage discharge.
Generic physics only. No knowledge of, and no claim to model, any company's proprietary design.

## Gate status
| Gate | Benchmark | Status |
|---|---|---|
| 1 | Sandia/Planet A testbed (Martell et al. 2023), Table 4 | FAILED as pre-registered (see results/gate1.json) |
| 2 | DLR/RWTH packed bed to 773 K (Mendeley 10.17632/3pp86gdvh4.2) | FAILED as pre-registered (A: ensemble coverage, D: analytic accuracy); B, C, E passed. See docs/GATE2_RESULT.md |
| Gate 3a (second-order numerics, D only) | FAILED as pre-registered: second order and <1% at N=200 where stable, but unstable at N=400/dt=2.5 s, NTU/3 (docs/GATE3A_RESULT.md) |
| Gate 3b (implicit second order, D + stability) | FAILED as pre-registered (D3c ratio 1.90-1.92 at two NTU factors; one of 20 stability cases overshoots 8.6%); <=0.52% error at the production grid (docs/GATE3B_RESULT.md) |
| Gate 4 (radial unit cell, conductivity band) | Verification V1-V4 passed; t50 scales as 1/k, carried k band (0.25-1.40 W/mK) gives 5.6x spread; generic, no sand data (docs/GATE4_RESULT.md) |
| Gate 5 (process circuit, standby loss) | All criteria passed; generic verified building blocks, no design claims (docs/GATE5_RESULT.md) |
| Gate 6 (unit-cell cross-check) | Python FV, analytic series and FEM agree within 0.04 % on t50; MATLAB, OpenModelica, ANSYS files prepared, NOT RUN (docs/GATE6_RESULT.md) |
| P&ID and PED screening (docs/PID_PED_SCREENING.md) | Generic sketch; Article 4 thresholds encoded and boundary-tested; screening only, not compliance |

Gate 1: all three measured temperatures lie inside the declared-uncertainty band (criterion A), but the
nominal model misses charge by -14.8 % and hold by -8.2 % (criterion B: 5 %). Energy closure 4e-13,
grid/time-step change < 0.5 K, analytic lumped-decay test passes.
Diagnostic only (not validation): scaling bed depth to match the charge temperature leaves hold ~9 K
high, so the planar-insulation loss model likely under-predicts heat loss (edges/bridging untested).
Surface-flow extraction in the model (0.50-0.62 kWh) is about twice the paper's CFD value (0.27 kWh).

Gate 2: with measured inlet conditions and no tuning, front timing is reproduced to about one minute
(70 of 72 fronts in tolerance, 35 of 36 pairs within 25 K), but the nominal model plateau is 8-12 K low because the
core of this bed is close to adiabatic while the pre-registered nominal lateral loss is not.  The ensemble band
therefore misses the data (criterion A) and the first-order scheme misses the analytic benchmark (criterion D).
A pre-registered calibrated variant (fit on runs 1-2, tested on 3-9) lands both fitted parameters on their bounds
and is reported as calibrated, not validation.  Data are not redistributed: set SDS_DLR_DIR (see data/DLR_MANIFEST.sha256).
