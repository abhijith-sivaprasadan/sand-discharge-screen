# Baseline audit — 2026-12-24

Parent: f43f3ed. Original research gates remain unchanged.

Fresh execution: `python -m pytest tests/ -q`: 46 passed, 7 reproduced historical numerical failures, 2 missing-dependency failures (CoolProp, scikit-fem), 1 skipped. Separate radial suite: 5 passed, including V3b fixed-temperature outer-boundary energy closure. Dependency installation was attempted but unavailable in this environment. No experimental rerun or external solver execution was performed.

Environment: NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, pytest 9.0.2. See baseline-audit.log for raw output. These versions describe the audit environment, not a fully validated dependency lock.

Next research gate: temperature-dependent material enthalpy and conductivity, with provenance, validity intervals, explicit extrapolation policy, quartz transition treatment, constant-property recovery and energy closure. Specify acceptance criteria before implementation. Then address axial-radial packed-bed physics and bounded transport discretization. Do not treat packed-bed experiments as validation of embedded-tube silica geometry.
