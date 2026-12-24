# Gate 4 — sand conduction band and tube-in-sand unit cell (pre-registered before any run)

Generic geometry, generic properties. No claim about any company's design. No measured sand data are
used here; the purpose is to carry the literature SPREAD of effective conductivity through a radial
unit cell and to say how much of the discharge-time uncertainty it explains.

## Model (src/sdscreen/radial.py)
Radial conduction in a cylindrical unit cell, finite volume, backward Euler, per unit tube length:
  rho c dT/dt = (1/r) d/dr (r k dT/dr),  r_i = 0.020 m (tube outer wall) to R = 0.100 m (cell edge).
Inner boundary: fluid at T_f = 300 C through a contact resistance R_c [m2K/W] (Robin); R_c = 0 means
Dirichlet. Outer boundary adiabatic (symmetry) unless a test says Dirichlet. Initial sand 600 C.
rho c = 1.5e3 kg/m3 x 1.0e3 J/kgK = 1.5e6 J/m3K (PLACEHOLDER, fixed, not a claim). k is the swept
quantity. Delivered energy E(t) = integral of boundary heat flow; t50 = time at which E reaches
50 % of the total available (rho c (T0 - T_f) volume).

## Conductivity band (provenance classes; values carried, not measured here)
- LOW  0.25 W/mK: lower end of the Chung et al. ceramic-particle-bed range 0.25 to ~0.50 W/mK,
  20 to 700 C (arXiv 2105.02366). Verified this session that the range is stated there; note it is a
  ceramic particle bed, not quartz sand.
- MID  0.50 W/mK: upper end of the same range.
- HIGH 1.40 W/mK: NREL bulk value carried from the earlier literature pass; NOT re-verified this session.
- Wall contact resistance 6.8e-4 m2K/W carried from the earlier literature pass; NOT re-verified.
- Maskalunas k = 0.270 exp(0.00104 T[C]) to ~170 C: carried from the earlier pass; not re-verified this
  session, and valid only to ~170 C, so it is NOT used to extrapolate. Not part of the band.
All unverified entries are re-checked on Day 5 or removed before any claim.

## Verification criteria
- V1 steady state: with Dirichlet inner (R_c = 0) and Dirichlet outer, N=400, the late-time profile
  matches the analytic ln(r) solution to <= 0.5 % of the temperature difference.
- V2 early time: cumulative delivered energy at t = (0.1 r_i)^2 / alpha matches the semi-infinite
  Dirichlet solution 2 k dT sqrt(t / (pi alpha)) x (2 pi r_i) within 8 % (curvature allowance).
- V3 closure: delivered energy + remaining stored change = 0 to relative 1e-9.
- V4 grid: t50 changes by <= 2 % between N=200 and N=400, and between dt and dt/2.

## Band result (reported, not pass/fail)
For R_c = 0 and R_c = 6.8e-4: t50 for k = 0.25, 0.50, 1.40; the ratio t50(0.25)/t50(1.40);
the Fourier number Fo50 = alpha t50 / (R - r_i)^2 for each; the Biot number
Bi = (r_i/k) / R_c-ish (R_c k / (R - r_i)) to say where contact resistance matters.
Statement allowed after the run: how many times longer the 50 % discharge takes at the low end of
the carried band than at the high end, under these generic assumptions.

## Rules
- A failed V criterion is reported as measured; nothing is tuned to pass.
- Results hold for the generic cell above. No claim about sand at 300-600 C in any real unit.
