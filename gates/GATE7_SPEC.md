# Gate 7 - temperature-dependent properties and enthalpy-based radial conduction (pre-registered 2026-12-24, before any code)

Question: how much do temperature-dependent conductivity, specific heat and the alpha-beta quartz transition change the discharge time and
sustained discharge power of the Gate 4 tube-in-sand unit cell, compared with constant properties? And does the nonlinear solver keep the
verification properties of Gate 4?

## Property inputs and provenance (fixed now; read this before the numbers)
| Property | Value used | Source and status |
|---|---|---|
| Bulk density rho_b | 1586 kg/m3 | DLR elib 96432, quartz sand, grain 0.80 mm, porosity 0.44. Read through a fetch tool's account of the text, not the paper itself. |
| cp, room temperature | 850 J/kgK at 20 C | same source, same caveat |
| cp, 600 C | 1187 J/kgK | same source, same caveat |
| cp, mean 45-600 C | 1062 J/kgK | same source, same caveat (this mean includes the quartz peak) |
| cp interpolation 20-600 C | LINEAR between the two endpoints | ASSUMPTION, not from the source |
| alpha-beta inversion | 573 C, enthalpy 10.7 J/g | Davenport et al. (OSTI 1996222), via fetch account; "approximately 10.7 J/g" |
| Transition width | 10 K, smoothed (cosine), centred on 573 C | ASSUMPTION for numerical smoothness |
| k, 20 C and 700 C | 0.30 and 0.65 W/mK | Tetteh et al., J. Energy Storage 86 (2024) 111350: abstract-level only, for COATED quartz sand stated comparable to uncoated; NOT read in full |
| k interpolation | LINEAR in T between those endpoints | ASSUMPTION |
| k, constant cases | 0.30, 0.65 W/mK | endpoints of the above |
| Geometry, fluid, T0 | as Gate 4: r_i 20 mm, R 100 mm, T0 600 C, fluid 300 C, adiabatic outer, Rc = 0 | as Gate 4 |
Possible double counting: DLR's 1187 J/kgK at 600 C may already include part of the quartz peak. Variants with and without the latent term are both reported.

## Model
Enthalpy form, per unit tube length: dH/dt = (1/r) d/dr ( r k(T) dT/dr ), H(T) = rho_b * (integral of cp) + latent term. Finite volume, backward Euler,
Newton iteration per step, face conductivity = arithmetic mean of the two cell values. Inner boundary: temperature fixed at the fluid temperature (Rc = 0).

## Pass/fail criteria
- G7-A (constant-property recovery): with constant k = 0.50, constant rho c = 1.5e6 J/m3K, no latent term, t50 equals Gate 4 `radial.simulate` t50 within 0.1 %, and the delivered fraction curve within 0.002 at 0.05-1.0 t50.
- G7-B (energy closure): relative enthalpy balance residual <= 1e-9 for the full model (variable k, variable cp, latent term on).
- G7-C (convergence): full-model t50 changes <= 1 % when N doubles (200 to 400) and <= 1 % when the time step is halved.
- G7-D (latent heat check): the enthalpy step across the transition from the property function equals rho_b * 10.7 J/g within 1 %.
- G7-E (property sanity): H(T) strictly increasing on 20-700 C; k(T) positive.

## Reported, not pass/fail
- t50 for the matrix: k in {0.30 const, 0.65 const, linear 0.30-0.65}, cp in {const 1062, linear 850-1187}, latent in {off, on}. 12 cases.
- Range of t50 across the matrix, and the change in t50 caused by the latent term alone.
- Discharge power per metre of tube, defined as 0.5 * E_total / t50, for R = 60, 80, 100, 130 mm, full model.

## Claim boundaries
Illustrative inputs with sourced endpoints, linear interpolations, one geometry. No claim about any company's sand or design. Extrapolation: inputs are used only inside 20-700 C (k) and 20-600 C (cp, extended flat above 600 C: ASSUMPTION; the discharge here spans 300-600 C so it stays inside).
Failures are reported as measured; any change of model after a failure is a new gate.
