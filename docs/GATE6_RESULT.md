# Gate 6 result - cross-check of the tube-in-sand unit cell

Pre-registration: gates/GATE6_SPEC.md (committed before the code). Code: src/sdscreen/crosscheck.py, tests/test_crosscheck.py. Raw: results/gate6_tests.txt.

| Case | t50 tool A (FV, N=400) | t50 C (P2 FEM) | t50 B (Bessel series) | max curve difference |
|---|---|---|---|---|
| k 0.5, Rc 0 | 2.5990 h | 2.5982 h (-0.033 %) | 2.5982 h (-0.033 %) | A-C 0.00016; A-B 0.00016; C-B < 5e-6 |
| k 0.5, Rc 6.8e-4 | 2.6481 h | 2.6473 h (-0.032 %) | not available (no closed form used) | A-C 0.00016 |

Criteria: X1 (t50 within 1 %) PASS; X2 (delivered fraction within 0.01 at 0.05-1.0 t50) PASS; X3 (A within 0.5 % of B) PASS.
The finite-element and analytic results agree with each other far more closely than with A, so the 0.03 % offset is A's discretisation error, consistent with Gate 4's convergence checks.

Tools D (MATLAB pdepe) and E (OpenModelica, ANSYS) are **NOT RUN**: files are in crosscheck/ for the author to run locally. Until then, say "cross-checked against an analytic series and an independent finite-element code in Python"; do not say MATLAB, OpenModelica or ANSYS agree.

Scope: same placeholder rho c and conductivity as Gate 4; this checks the numerics of the unit cell, not the properties of any real sand.

## External tools run (24 Dec 2026)
Both prepared files were run unmodified, on the same PC, and compared with the criteria fixed in the spec. Curves: crosscheck/external_curves.csv; check: `test_gate6_external_tools`.

| Tool | Case | t50 | against tool A | max curve difference |
|---|---|---|---|---|
| D, MATLAB R2024b `pdepe` | Rc 0 | 2.5982 h | -0.033 % | 0.00016 |
| D, MATLAB R2024b `pdepe` | Rc 6.8e-4 | 2.6455 h | -0.098 % | 0.00031 |
| E, OpenModelica 1.27.0 | Rc 0 (1e-9) | 2.5982 h | -0.032 % | 0.00016 |
| E, OpenModelica 1.27.0 | Rc 6.8e-4 | 2.6473 h | -0.031 % | 0.00015 |

X1 and X2 PASS for both tools. ANSYS Mechanical is still NOT RUN. This checks the numerics only; it says nothing about real sand.
