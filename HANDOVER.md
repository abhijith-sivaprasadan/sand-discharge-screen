# Handover for Claude Code - sand-discharge-screen

Owner: Abhijith Sivaprasadan. Read README.md, docs/BASELINE_AUDIT.md and gates/ first.

## Non-negotiable method
1. **Pre-register.** Write gates/GATE<N>_SPEC.md (criteria, tolerances, inputs, claim boundaries) and commit it BEFORE any code or run for that gate.
2. **Report failures as measured.** Never tune a model or relax a tolerance to pass. A change after a failure is a NEW dated gate.
3. **Provenance.** Every physical input is either sourced (paper read in full, DOI checked) or labelled "illustrative placeholder". Currently sourced: conductivity 0.25-0.50 W/mK (Chung et al., arXiv 2105.02366, ceramic beds, not quartz sand). Placeholders: 1.40 W/mK, contact resistance 6.8e-4 m2K/W, rho*c = 1.5e6 J/m3K.
4. **Claim boundaries.** Generic physics only. No claim to model any company's design. Packed-bed experiments (DLR/RWTH alumina, Sandia/Planet A) do NOT validate embedded-tube silica geometry. 300-600 C is outside every dataset. External MATLAB, OpenModelica and ANSYS runs are NOT done until the owner reports numbers (crosscheck/).
5. Never write: "validated", "PED compliant", or anything about a specific product. PED file is screening only.
6. AI-use sentence for the README, once: "I set the research questions, verification gates and claim boundaries and carried out the analysis; AI tools assisted with parts of the coding and with checking the implementation." Do not name an AI tool in project documents.
7. No personal identity numbers, addresses or personal documents anywhere in the repo.

## State (commit 35b9bc7 + later)
Gates 1, 2, 3a, 3b FAILED as pre-registered (kept). Gates 4, 5, 6, 7 passed (Gate 7: radial_nl.py, temperature-dependent k/cp and quartz term; inputs partly assumed, see gates/GATE7_SPEC.md). 7 failing tests are the recorded failures (3 original first-order D cases, D2 N=400 NTU/3, D3 ratio x2, S sweep N=100 NTU x10). Tests: `SDS_DLR_DIR=<dlr data> python -m pytest tests/`. DLR data (Mendeley 10.17632/3pp86gdvh4.2) is not in the repo; hashes in data/DLR_MANIFEST.sha256.
Install: numpy scipy pandas scikit-fem CoolProp pytest; the C core builds with gcc on first import.

## Known gaps (roadmap, proposed milestones not tags)
v0.2 DONE as Gate 7 with illustrative inputs; next: read Tetteh 2024 and the DLR/Davenport sources in full, resolve possible double counting of the quartz peak in cp(600 C) | v0.3 bounded higher-order scheme (fix D3c ratio and one overshoot) | v0.4 axial-radial packed bed vs all nine DLR runs (core is near-adiabatic, outer region cooler; 1-D model applies lateral loss to the whole bed) | v0.5 embedded tubes, pitch, fins | v0.6 tube-network pressure drop (Darcy-Weisbach, bends; Ergun is packed bed only) and HTF | v0.7 full evaporator, steam | v0.8 controls (see HeatPumpTestBench-SL for the PI/Stateflow pattern) | v0.9 mechanical/instrumentation/safety | v1.0 release plus manuscript. Also: radial external-surface temperature solved consistently with convection and radiation; CI; pinned dependencies.
