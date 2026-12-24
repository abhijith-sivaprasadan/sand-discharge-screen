# Handover for Claude Code - sand-discharge-screen

Owner: Abhijith Sivaprasadan. Read README.md, docs/BASELINE_AUDIT.md and gates/ first.

## Non-negotiable method
1. **Pre-register.** Write gates/GATE<N>_SPEC.md (criteria, tolerances, inputs, claim boundaries) and commit it BEFORE any code or run for that gate.
2. **Report failures as measured.** Never tune a model or relax a tolerance to pass. A change after a failure is a NEW dated gate.
3. **Provenance.** Every physical input is either sourced (paper read in full, DOI checked) or labelled "illustrative placeholder". Sourced: conductivity 0.25-0.50 W/mK (Chung et al., arXiv 2105.02366, ceramic beds); silica sand k = 0.270 exp(0.00104 T[C]), cp = 694.8 + 1.484 T, 1625 kg/m3, below 200 C, and contact resistance 6.8e-4 m2K/W for moving sand (Maskalunas et al. 2022, OSTI 1977653); quartz sand k to 800 C and cp to 600 C (Baumann and Zunft, elib.dlr.de/96432). Placeholder: rho*c = 1.5e6 J/m3K. Do not use 1.40 W/mK as a bed value (docs/GATE4_RESULT.md).
4. **Claim boundaries.** Public information only. The Solstice prototype may be named, from Gate 8 on, strictly as the published benchmark in Nagentra (Lund, June 2026); no claim about the company's current or undisclosed design. Write "extends the published study"; say "benchmark against published CFD", not validation. Packed-bed experiments (DLR/RWTH alumina, Sandia/Planet A) do NOT validate embedded-tube silica geometry. 300-600 C is outside every dataset. MATLAB and OpenModelica cross-checks are done (Gate 6); ANSYS is NOT run.
5. Never write: "validated", "PED compliant", or anything about a product beyond the published benchmark. PED file is screening only.
6. AI-use sentence for the README, once: "I set the research questions, verification gates and claim boundaries and carried out the analysis; AI tools assisted with parts of the coding and with checking the implementation." Do not name an AI tool in project documents.
7. No personal identity numbers, addresses or personal documents anywhere in the repo.

## State (commit 35b9bc7 + later)
Gates 1, 2, 3a, 3b FAILED as pre-registered (kept). Gates 4, 5, 6, 7 passed (Gate 7: radial_nl.py, temperature-dependent k/cp and quartz term; inputs partly assumed, see gates/GATE7_SPEC.md). The 7 recorded failures (3 original first-order D cases, D2 N=400 NTU/3, D3 ratio x2, S sweep N=100 NTU x10) are strict expected failures, listed in tests/conftest.py. Tests: `SDS_DLR_DIR=<dlr data> python -m pytest tests -n 4`. DLR data (Mendeley 10.17632/3pp86gdvh4.2) is not in the repo; hashes in data/DLR_MANIFEST.sha256.
Install: `pip install -r requirements.txt`; the C core builds with gcc on first import.

## State after Phase A (24 Dec 2026)
Gate 8 FAILED overall (coupled model passes; oil Nusselt A3 and pressure drop A4 fail). Gate 9 FAILED (M1-M4; numerics pass). Gate 10 passed (verification only). Six more strict expected failures are in tests/conftest.py, 13 in total. README and docs/DESIGN_NOTE.md are built around the buried-pipe question.
Gate 11 passed (24 Dec 2026): air loop, steam generator, fan, pipe wall and pressure screening; flow-capped and atmospheric short-pass runs were added after the first results and are labelled so.
Gate 12 FAILED overall on D5 only (24 Dec 2026): fan, bypass and feedwater control holds pressure under load changes in simulation; constant demand lasts 5.8 % longer than Gate 11. 14 recorded failures in total.
Bench test planned, not run: docs/BENCH_TEST_PLAN.md, analyse_bench.py, run_bench_design.py. Commit its pass limits before the first run.
Next: run the bench test of sand conductivity, optional Fluent cell. The older milestones below on packed beds are stopped.

## Known gaps (roadmap, proposed milestones not tags)
v0.2 DONE as Gate 7 with illustrative inputs; next: read Tetteh 2024 and the DLR/Davenport sources in full, resolve possible double counting of the quartz peak in cp(600 C) | v0.3 bounded higher-order scheme (fix D3c ratio and one overshoot) | v0.4 axial-radial packed bed vs all nine DLR runs (core is near-adiabatic, outer region cooler; 1-D model applies lateral loss to the whole bed) | v0.5 embedded tubes, pitch, fins | v0.6 tube-network pressure drop (Darcy-Weisbach, bends; Ergun is packed bed only) and HTF | v0.7 full evaporator, steam | v0.8 controls (see HeatPumpTestBench-SL for the PI/Stateflow pattern) | v0.9 mechanical/instrumentation/safety | v1.0 release plus manuscript. Also: radial external-surface temperature solved consistently with convection and radiation; CI; pinned dependencies.
