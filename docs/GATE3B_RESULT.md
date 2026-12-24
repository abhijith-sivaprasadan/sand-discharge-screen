# Gate 3b result — implicit second-order gas scheme (`order=3`)

Pre-registration: gates/GATE3B_SPEC.md (committed before the scheme was implemented). Raw output: results/gate3b_tests.txt.

| Criterion | Result |
|---|---|
| D3a, N=200, dt=5 s, RMS <= 2 % | PASS: 0.148 % (NTU/3), 0.222 % (x1), 0.517 % (x3) |
| D3b, N=400, dt=2.5 s, RMS <= 2 % | PASS: 0.077 %, 0.117 %, 0.173 % |
| D3c, error ratio e(200,5)/e(400,2.5) >= 2 | FAIL at NTU/3 (1.92) and x1 (1.90); PASS at x3 (2.99) |
| S, stability sweep (5 NTU factors x 4 grids = 20 runs): finite, outlet within [-0.05, 1.05] | FAIL: 19/20 pass; N=100, dt=10 s, NTU x10 overshoots to 1.086. All 20 finite (the Gate 3a divergence is gone) |
| E3, C core = dense Python reference to 1e-9 K | PASS |
| R, order=1 and order=2 unchanged | PASS: Gate 2 first-order errors and Gate 3a order-2 errors reproduce to printed digits |

**Gate 3b: FAILED as pre-registered (D3c at two NTU factors, S in one of 20 cases).**

## Reading
- The scheme is stable at every tested grid and 4-40x more accurate than the first-order scheme at the production grid (<= 0.52 % against 1.4-6.4 %).
- The measured convergence ratio is just under 2 at the lower NTU factors, i.e. the observed order is about 0.9 there, not 2. A plausible cause is the first-order treatment of the first two faces plus lagged properties and the transport-delay shift in the analytic comparison; this is a hypothesis, not tested.
- The only overshoot above 5 % is on the coarsest grid at the highest NTU factor; at the production grid (N=200) the worst overshoot is 4.9 % (NTU x10, within the limit by 0.1 percentage points).
- Nothing was changed after seeing results (no stencil, limiter, tolerance or grid change).

## Claim boundaries
May say: an implicit second-order option reproduces the analytic Anzelius-Schumann benchmark to <= 0.52 % at the production grid, and its convergence rate and monotonicity criteria were not fully met, as reported. May not say: second-order convergence is verified; Gate 2 is revised; the data comparison improves. Gate 2 A (coverage) stays FAILED; using order=3 on the DLR data needs its own pre-registered spec (Gate 3c).

## Next
Day 3 continues with the sand property band (k(T), cp(T), contact resistance, ~5x source spread), process-circuit sizing and standby loss, each pre-registered. Gate 3c (order=3 on the DLR runs) is optional and only worth doing if it will be reported either way.
