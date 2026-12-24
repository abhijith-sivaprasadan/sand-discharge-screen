# Gate 3b — fully implicit second-order gas scheme (pre-registered before it was implemented or run)

Follows Gate 3a (docs/GATE3A_RESULT.md): the explicit deferred correction diverged at N=400, dt=2.5 s, NTU/3.
This gate changes only the numerics; it makes no comparison with measured data.

## Scheme under test: option `order=3` ("implicit second order")
- Time: BDF2 (first step backward Euler), as in order=2.
- Gas advection: linear upwind (Beam-Warming) face value T_{i+1/2} = 1.5 T_i - 0.5 T_{i-1}, treated
  IMPLICITLY in the matrix (stencil T_i, T_{i-1}, T_{i-2}). Face 1/2 (inlet side) and face 3/2
  stay first-order upwind: row 0 = a (T_0 - T_in), row 1 = a (1.5 T_1 - 1.5 T_0), rows i >= 2 =
  a (1.5 T_i - 2 T_{i-1} + 0.5 T_{i-2}). No deferred correction, no limiter, no tuning constant.
- Solid conduction, exchange, losses, lagged properties: unchanged. N, dt, tolerance unchanged.
- Linear system: 2N x 2N banded (kl=4, ku=2) LU without pivoting in C; dense numpy.linalg.solve
  as the independent reference.

## Criteria (all must hold)
- D3a: RMS error vs Anzelius-Schumann <= 0.02 at N=200, dt=5 s for NTU factors 1/3, 1, 3.
- D3b: same at N=400, dt=2.5 s.
- D3c: e(200,5)/e(400,2.5) >= 2.0 for each factor.
- S (stability sweep): NTU factors {1/10, 1/3, 1, 3, 10} x (N,dt) in {(100,10),(200,5),(400,2.5),(800,1.25)}:
  every run finite, and the outlet normalised temperature stays within [-0.05, 1.05]
  (linear upwind is not monotone; an overshoot above 5 % of the step is reported as a failure).
- E3: C core equals the dense Python reference to 1e-9 K (N=24, variable properties).
- R: order=1 and order=2 outputs unchanged (Gate 2 and Gate 3a numbers reproduce).
- C (energy closure) is not claimed for order 2 or 3.

## Rules
- Any failure is reported as measured; no change to the stencil, limiter, N, dt or tolerance to pass.
- A pass changes nothing about Gate 2 (A: coverage remains FAILED). Using order=3 on the DLR data
  needs a separate pre-registered spec (Gate 3c) and would be reported as a re-run, not a revision.
- Prediction recorded now: implicit linear upwind should remove the instability; a small
  overshoot at the high-NTU sharp front is plausible and is what criterion S is for.
