# Gate 3a result — second-order scheme, criterion D only

Pre-registration: gates/GATE3A_SPEC.md (commit 40ae3b4, written before the scheme existed).
Raw test output: results/gate3a_tests.txt. Scheme: BDF2 in time + Fromm deferred correction (gas), option `order=2`.

| Criterion | Result |
|---|---|
| D2a, N=200, dt=5 s, RMS <= 2 % | PASS for all three NTU factors: 0.040 % (x1/3), 0.184 % (x1), 0.801 % (x3) |
| D2b, N=400, dt=2.5 s, RMS <= 2 % | FAIL: x1 0.046 % and x3 0.205 % pass; x1/3 diverged (RMS ~2e18) |
| D2c, error ratio >= 2 | x1 3.99 and x3 3.91 pass; x1/3 fails (diverged) |
| E2, C core = dense Python reference to 1e-9 K | PASS |
| R, order=1 unchanged | PASS: all six Gate 2 first-order errors reproduce to the printed digits (1.40 / 3.39 / 6.42 % and 0.74 / 1.91 / 4.04 %) |

**Gate 3a: FAILED as pre-registered (D2b and D2c at NTU/3).**

## Interpretation
- Where the scheme is stable it is second order (error ratio ~4 per halving) and 8-30x more accurate than the first-order scheme at the production grid.
- The divergence is a property of the pre-registered design: an explicit, unlimited deferred correction on a gas phase with negligible heat capacity (very large Courant number) is not unconditionally stable. It appeared at the finer grid and weakest coupling. It is a numerical instability, not a physical result.
- Per the spec nothing was patched (no limiter, no change of N, dt or tolerance).

## Claim boundaries
May say: a second-order option exists, reproduces the analytic Anzelius-Schumann solution to <1 % at the production grid for the tested NTU range, and is unstable in one tested corner, which is reported. May not say: the production model is second-order verified, or that Gate 2 (A: coverage) is changed in any way. Gate 2 still stands as FAILED on A and D.

## Next step (needs its own pre-registered spec, Gate 3b)
Replace the explicit correction with a fully implicit second-order gas scheme (e.g. implicit Fromm / third-order upwind-biased stencil in a pentadiagonal gas row) or a limited correction with a stated Courant bound; re-test D at N=200 and N=400 plus a stability sweep over NTU factors and dt before any data comparison.
