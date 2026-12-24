# Gate 6 — multi-tool cross-check of the tube-in-sand unit cell (pre-registered before any comparison)

Question: do independent tools and methods give the same 50 % discharge time t50 and delivered-energy curve
for the Gate 4 unit cell? Purpose: show the Gate 4 result does not depend on one solver or one discretisation.
Same geometry and properties as Gate 4 (r_i 20 mm, R 100 mm, rho c 1.5e6 J/m3K, T0 600 C, fluid 300 C,
outer boundary adiabatic). Cases: k = 0.5 W/mK with R_c = 0 (Dirichlet) and R_c = 6.8e-4 m2K/W (Robin).

## Tools
- A: sdscreen.radial (finite volume, backward Euler, N=400). Already verified in Gate 4.
- B: analytic eigenfunction series (Bessel J0/Y0 annulus solution), R_c = 0 only. Different mathematics.
- C: 1-D axisymmetric finite elements (scikit-fem, P2 elements, Crank-Nicolson), both cases. Different code and discretisation.
- D (run by the user on MATLAB R2024b, files provided, NOT run here): pdepe with m = 1, both cases.
- E (run by the user, files provided, NOT run here): OpenModelica radial finite-volume model; ANSYS Mechanical
  transient thermal axisymmetric model (student licence). Either or both.

## Tolerances (fixed now)
- X1: |t50_X - t50_A| / t50_A <= 1 % for every tool X that is run, per case.
- X2: delivered-energy fraction curves agree within 0.01 absolute at every t in [0.05, 1.0] x t50_A (tools B, C, and D/E if run).
- X3: tool B is the reference for R_c = 0; tool A must be within 0.5 % of B on t50 (tighter, because B has no discretisation).
- A tool that is not run is reported as NOT RUN, never as passed.

## Rules
- Disagreement is reported as measured; no tool is tuned to match another. If C disagrees with A and B, the first
  suspect is C's boundary condition handling and that is reported before it is fixed (fix = new dated entry).
- Tools D and E can only change what is claimed once the user returns their outputs in the provided CSV format.
