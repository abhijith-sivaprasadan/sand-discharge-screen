# Gate 4 result — sand conduction band, tube-in-sand unit cell

Pre-registration: gates/GATE4_SPEC.md (committed before the solver existed). Code: src/sdscreen/radial.py, tests/test_radial.py.
Raw: results/gate4_tests.txt, results/gate4_band.json. Generic geometry (r_i 20 mm, cell radius 100 mm), placeholder rho c = 1.5e6 J/m3K.

## Verification (all pass)
| Criterion | Measured |
|---|---|
| V1 steady log profile <= 0.5 % of dT | 0.0008 % |
| V2 early-time energy vs semi-infinite solution <= 8 % | 4.26 % |
| V3 closure <= 1e-9 relative | residual -6.9e-6 J/m on 1.36e7 J/m (about 5e-13) |
| V4 t50 grid and time-step change <= 2 % | 0.003 % (N 200 to 400), 0.016 % (dt halved) |

## Band result (reported, not pass/fail)
Time to deliver 50 % of the stored heat, hours:

| k [W/mK] | R_c = 0 | R_c = 6.8e-4 m2K/W | Fo50 (R_c = 0) | contact Biot |
|---|---|---|---|---|
| 0.25 (low, Chung ceramic bed) | 5.20 | 5.25 | 0.487 | 0.002 |
| 0.50 (high end of Chung range) | 2.60 | 2.65 | 0.487 | 0.004 |
| 1.40 (carried NREL value, unverified) | 0.93 | 0.98 | 0.487 | 0.012 |

- Discharge time is inversely proportional to k (Fo50 is constant at 0.487): the whole carried conductivity band maps one-to-one onto discharge time. Low versus high end of the band: 5.6x longer (R_c = 0), 5.4x (R_c = 6.8e-4).
- The carried wall contact resistance changes t50 by 1-5 %, so for this geometry conductivity, not contact resistance, is the first-order uncertainty.
- rho c does not change the Fourier-number result; it only scales the time axis.

## Claim boundaries
May say: for a generic radial unit cell the conduction-limited 50 % discharge time scales as 1/k, so a literature k spread of about 5.6x gives a spread of the same size in discharge time; the solver is verified against analytic limits. May not say: anything about a specific sand, a specific vendor design, or measured values. The 0.25-0.50 W/mK range is for ceramic particle beds (Chung et al., arXiv 2105.02366), the 1.40 and 6.8e-4 values are carried and not re-verified, Maskalunas is not used. No dependence of k on temperature is modelled.

## Next
Process-circuit sizing (gas-side pressure drop, effectiveness-NTU, steam duty) and standby/insulation loss, each pre-registered; re-verify the carried values before they appear in any claim.
