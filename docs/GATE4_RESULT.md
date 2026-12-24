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

| k [W/mK] | R_c = 0 | R_c = 6.8e-4 m2K/W (unsourced placeholder) | Fo50 (R_c = 0) | contact Biot |
|---|---|---|---|---|
| 0.25 (low, Chung ceramic bed) | 5.20 | 5.25 | 0.487 | 0.002 |
| 0.50 (high end of Chung range) | 2.60 | 2.65 | 0.487 | 0.004 |
| 1.40 (unsourced illustrative value; could not be verified on Day 5) | 0.93 | 0.98 | 0.487 | 0.012 |

- Discharge time is inversely proportional to k (Fo50 is constant at 0.487). The sourced range (0.25-0.50 W/mK, ceramic particle beds) gives a 2x spread in t50. The 5.6x spread (R_c = 0; 5.4x with R_c) appears only if the unsourced 1.40 W/mK is admitted, so treat it as an illustration of sensitivity, not a literature range.
- The carried wall contact resistance changes t50 by 1-5 %, so for this geometry conductivity, not contact resistance, is the first-order uncertainty.
- rho c does not change the Fourier-number result; it only scales the time axis.

## Claim boundaries
May say: for a generic radial unit cell the conduction-limited 50 % discharge time scales as 1/k, so a 2x spread in conductivity (0.25-0.50 W/mK, the range measured for ceramic particle beds by Chung et al., arXiv 2105.02366) gives a 2x spread in discharge time; the solver is verified against analytic limits. May not say: anything about a specific sand, a specific vendor design, or measured values; that 1.40 W/mK or 6.8e-4 m2K/W are literature values (Day 5: neither could be traced to a source, so both are placeholders); anything about the Maskalunas fit (not found, not used). Near-wall resistance as an effective air gap is described by Adapa et al. (arXiv 2403.19892, abstract only read), which would be the place to look for a sourced value. No dependence of k on temperature is modelled.

## Next
Process-circuit sizing (gas-side pressure drop, effectiveness-NTU, steam duty) and standby/insulation loss, each pre-registered; re-verify the carried values before they appear in any claim.

## Day 5 re-verification note
Searched again for sources of 1.40 W/mK and 6.8e-4 m2K/W: none found. Candidates not read in full: Tetteh et al., J. Energy Storage 86 (2024) 111350 (sand-bed conductivity; abstract only seen) and Adapa et al., arXiv 2403.19892 (near-wall resistance of particle beds; abstract only seen). Until read, both values remain placeholders.

## Correction after external review (24 Dec)
The closure value returned by `radial.simulate` ignored heat leaving through the outer face when `outer="dirichlet"`. It is now included (`E_outer`), with a new test V3b (closure 6.6e-6 J/m on 1.36e7 J/m, outer flux -6.98e6 J/m). The adiabatic V3 result and every reported Gate 4 and Gate 6 number are unchanged, because those runs use the adiabatic boundary. The install line in the README now includes pandas.

## Provenance update (24 Dec 2026, sources now read)
No Gate 4 number changes; only the status of three inputs does.
- **6.8e-4 m2K/W is sourced.** Maskalunas et al. 2022 (OSTI 1977653) report it as the average over their measurements, with "substantial scatter". It was measured for sand *moving* past a heated plate, so for a static bed it is an indication, not a property.
- **k = 0.270 exp(0.00104 T[C]) W/mK is sourced**, same paper: 99.6 % silica sand, 75-425 um, bulk density 1625 kg/m3, measured in a static rig with 5 % uncertainty; specific heat 694.8 + 1.484 T J/kgK, fitted below 200 C.
- **1.40 W/mK should not be read as a bed conductivity.** Ma et al. (OSTI 1902648) list 1.402 W/mK as a bulk value but use the same number as the single-particle input of their particle model, so it is most likely a grain value (our inference). The high case in the table above is therefore not a realistic sand bed.
