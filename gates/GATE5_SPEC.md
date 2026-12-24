# Gate 5 — process-circuit and standby-loss modules (pre-registered before any run)

Scope: small, generic, verified building blocks for a sand heat battery's gas-side circuit and its
standby loss. They are screening tools with analytic and property-library checks. No design is
modelled, no vendor data are used, and the example numbers are placeholders, not claims.

## Modules (src/sdscreen/process.py)
1. Packed-bed pressure drop (Ergun): dP/L = 150 mu u (1-e)^2/(e^3 d^2) + 1.75 rho u^2 (1-e)/(e^3 d).
2. Counterflow heat exchanger: effectiveness-NTU, with an independent LMTD evaluation of the same duty.
3. Steam duty: water at given feed temperature to saturated steam at pressure p, enthalpies from CoolProp
   (IAPWS-95 / IF97-consistent), duty = m (h_sat,v - h_feed).
4. Standby loss: steady cylindrical conduction through insulation layers in series, plus external
   film resistance (convection + linearised radiation); and a lumped cool-down of the stored mass.

## Criteria
- P1a: low-velocity slope d ln(dP)/d ln(u) = 1 +/- 0.02 at Re_p = 0.01-0.1; high-velocity slope 2 +/- 0.02 at Re_p = 1e5-1e6.
- P1b: the module equals an independently coded form in terms of the friction factor f = 150/Re + 1.75 to 1e-12 relative.
- P2a: for 200 random counterflow cases (UA, capacity rates, inlet temperatures, Cr from 0.05 to 1), duty by eps-NTU
  equals duty by LMTD at the resulting outlet temperatures to 1e-9 relative; both stream balances close to 1e-12.
- P2b: Cr = 1 (balanced) is handled without a singularity (eps = NTU/(1+NTU)) and agrees with Cr = 1 - 1e-6 to 1e-5.
- P3a: saturation temperature at 101325 Pa within 0.05 K of 373.124 K.
- P3b: latent heat at 101325 Pa within 0.1 % of 2256.4 kJ/kg (textbook reference value).
- P3c: duty closes the enthalpy balance m (h_out - h_in) to 1e-12 relative.
- P4a: single-layer, no film resistance: heat loss equals 2 pi k L dT / ln(r2/r1) to 1e-12 relative.
- P4b: two layers in series equal the sum of the layer resistances to 1e-12; the film resistance adds.
- P4c: lumped cool-down matches the analytic exponential T(t) = T_inf + (T0 - T_inf) exp(-t/tau), tau = C R, within 0.1 % at 3 tau.

## Reporting
A failed criterion is reported as measured. Example sweeps (loss per day against insulation thickness, pressure
drop against velocity) use placeholder inputs, are labelled generic, and carry no claim about any real unit.
Thermophysical reference values carried from memory are listed as unverified until checked against the library or a source.
