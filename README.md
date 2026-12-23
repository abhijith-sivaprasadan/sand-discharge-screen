# sand-discharge-screen (work in progress, day 1 of 5)

Verification-first screening models for sand-type particle thermal storage discharge.
Generic physics only. No knowledge of, and no claim to model, any company's proprietary design.

## Gate status
| Gate | Benchmark | Status |
|---|---|---|
| 1 | Sandia/Planet A testbed (Martell et al. 2023), Table 4 | FAILED as pre-registered (see results/gate1.json) |
| 2 | DLR/RWTH packed bed to 773 K (Mendeley 10.17632/3pp86gdvh4.2) | not started: data needed |

Gate 1: all three measured temperatures lie inside the declared-uncertainty band (criterion A), but the
nominal model misses charge by -14.8 % and hold by -8.2 % (criterion B: 5 %). Energy closure 4e-13,
grid/time-step change < 0.5 K, analytic lumped-decay test passes.
Diagnostic only (not validation): scaling bed depth to match the charge temperature leaves hold ~9 K
high, so the planar-insulation loss model likely under-predicts heat loss (edges/bridging untested).
Surface-flow extraction in the model (0.50-0.62 kWh) is about twice the paper's CFD value (0.27 kWh).
