# Gate 3a — second-order numerics, criterion D only (pre-registered before any order-2 run)

Status: written and committed BEFORE the order-2 scheme was implemented or run.

## Why this exists
Gate 2 criterion D (Anzelius-Schumann analytic benchmark, RMS error <= 2 %) FAILED for the
production scheme (first-order upwind, backward Euler) at N=200, dt=5 s for NTU factors 1/3, 1, 3
(1.4 / 3.4 / 6.4 %), and at N=400, dt=2.5 s (0.7 / 1.9 / 4.0 %). Convergence was first order.
That failure stays on record (docs/GATE2_RESULT.md). This gate asks a narrower, data-independent
question: does a second-order scheme meet the SAME tolerance at the SAME production grid?

## Change under test (option `order=2`, default stays `order=1`, bit-identical to Gate 2)
- Time: BDF2 (variable-coefficient-free; first step backward Euler).
  (1.5 C/dt) T^{n+1} - ... with right-hand side C/dt (2 T^n - 0.5 T^{n-1}).
- Gas advection: implicit first-order upwind matrix + explicit deferred correction to the Fromm
  face value T_f = T_i + 0.25 (T_{i+1} - T_{i-1}) (no limiter), correction evaluated on the
  extrapolated state 2 T^n - T^{n-1}. Faces at the inlet, at cell 0/1 and at the outlet stay
  first-order upwind (correction = 0).
- Solid conduction, exchange term, losses, properties: unchanged (lagged one step).
- N, dt, tolerance, NTU cases: unchanged. No tuning parameter is introduced.

## Criteria (all must hold)
- D2a: RMS error <= 0.02 for each NTU factor in {1/3, 1, 3} at N=200, dt=5 s.
- D2b: RMS error <= 0.02 for each factor at N=400, dt=2.5 s.
- D2c: error ratio e(200,5)/e(400,2.5) >= 2.0 for each factor (convergence faster than first order).
- E2: C core equals the dense-matrix Python reference for order=2 to 1e-9 K (small N, variable properties).
- R: order=1 output on the Gate 2 nominal run is unchanged (regression against stored gate2 results).
- Reporting: C (energy closure) is NOT claimed for order=2 (the BDF2 balance has different
  weights than the accounting in the code); it remains a property of the order=1 scheme only.

## Rules
- If D2a or D2b fails, report the number and stop; do not alter the correction, add a limiter or
  change N/dt to pass.
- Passing this gate does not change the Gate 2 result. Gate 2 A (coverage) stays FAILED and is
  not re-evaluated here. Any re-run of Gate 2 with order=2 needs its own pre-registered spec.
- Prediction recorded now: second-order should pass D2a/D2b; unlimited Fromm may show small
  over/undershoot near the sharp front at the highest NTU factor, which would show as an
  RMS contribution, not as a failure by itself.
