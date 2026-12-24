# Gate 6 tools run outside the sandbox (NOT run by the author of this repo)

Inputs and tolerances: see gates/GATE6_SPEC.md. Report the numbers as they come out. No tool is tuned to match another.

- **D, MATLAB:** run `matlab_pdepe_unitcell.m`; it writes `crosscheck_D.csv` (Rc, t_s, delivered_fraction).
- **E, OpenModelica:** open `openmodelica_unitcell.mo`, simulate 0 to 14400 s for Rc = 6.8e-4 and for Rc = 1e-9, export `frac` against time as CSV.
- **E, ANSYS Mechanical (student licence):** transient thermal, 2-D axisymmetric, annulus 0.020 to 0.100 m, k 0.5 W/mK, density 1500 kg/m3 with specific heat 1000 J/kgK (rho c = 1.5e6), initial 600 C, inner edge 300 C (Rc = 0) or convection to 300 C with h = 1/6.8e-4 = 1470.6 W/m2K, outer edge adiabatic, 4 h, time step at most 10 s. Export heat flow reaction at the inner edge against time (or the mean temperature) and compute the delivered fraction = 1 - (volume-average T - 300)/300.
