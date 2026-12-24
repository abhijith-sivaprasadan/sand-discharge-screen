# Gate 7 result - temperature-dependent properties, enthalpy-based radial conduction

Pre-registration: gates/GATE7_SPEC.md (committed before the code). Code: src/sdscreen/radial_nl.py, tests/test_radial_nl.py. Raw: results/gate7_tests.txt, results/gate7_matrix.json.

## Verification (all pass)
| Criterion | Measured |
|---|---|
| G7-A constant-property recovery vs Gate 4 solver (t50 within 0.1 %, curve within 0.002) | t50 identical to 0.0000 %, max curve difference 6.4e-14 |
| G7-B enthalpy closure <= 1e-9 (full model: variable k, variable cp, latent term) | -3.4e-16 relative |
| G7-C convergence <= 1 % (N 200 to 400; dt halved) | -0.002 %; -0.014 % |
| G7-D latent step equals rho_b x 10.7 J/g within 1 % | 16 970 200 J/m3 both, 0.0000 % |
| G7-E H(T) strictly increasing, k > 0 on 20-700 C | pass |

## Reported results (inputs and their status are in the spec; several are assumptions)
Time to deliver 50 % of the stored heat, R = 100 mm cell, 600 C to 300 C fluid, hours:

| k model | cp model | latent off | latent on |
|---|---|---|---|
| const 0.30 | const 1062 | 4.863 | 4.910 |
| const 0.30 | linear 850-1187 | 4.935 | 4.990 |
| const 0.65 | const 1062 | 2.245 | 2.267 |
| const 0.65 | linear 850-1187 | 2.278 | 2.303 |
| linear 0.30-0.65 (20-700 C) | const 1062 | 2.917 | 2.935 |
| linear 0.30-0.65 (20-700 C) | linear 850-1187 | 2.953 | 2.977 |

- Range across the 12 cases: 2.245 to 4.990 h (ratio 2.22). Almost all of it comes from the conductivity assumption (endpoints, constant versus temperature-dependent), not from cp.
- The quartz latent term lengthens t50 by 0.64 to 1.11 %. The cp choice moves t50 by about 1 to 1.5 %.
- Temperature-dependent k (linear) lands between the two constant-k bounds, as expected: during 300-600 C its value runs about 0.44 to 0.60 W/mK.
- Tube spacing (full model; discharge power per metre of tube is 0.5 x stored energy / t50):

| outer radius R | t50 [h] | power, first half [W/m] | stored energy [kWh/m] |
|---|---|---|---|
| 60 mm | 0.575 | 1312 | 1.509 |
| 80 mm | 1.502 | 942 | 2.829 |
| 100 mm | 2.977 | 760 | 4.526 |
| 130 mm | 6.352 | 612 | 7.779 |

Closer spacing gives much higher power per metre of tube and less stored energy per metre: the conduction-limited trade-off. Numbers are specific to these placeholder inputs.

## Claim boundaries
May say: for a generic radial unit cell with sourced-endpoint, linearly interpolated properties, material assumptions change the discharge time by up to about 2.2x, the quartz transition by about 1 %, and the nonlinear solver recovers the constant-property result exactly and closes its enthalpy balance. May not say: anything about a specific sand; that the k endpoints are verified (Tetteh et al. was seen at abstract level only, for coated sand); that DLR cp values were read in the original paper (read through a fetch tool's account); that the quartz term is not double counted in the 1187 J/kgK endpoint; anything about a vendor design. Contact resistance and radiation are not in this gate.
