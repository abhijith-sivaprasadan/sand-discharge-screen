# Gate 5 result — process-circuit and standby-loss modules

Pre-registration: gates/GATE5_SPEC.md (committed before the code). Code: src/sdscreen/process.py, tests/test_process.py. Raw: results/gate5_tests.txt.

| Criterion | Measured | Result |
|---|---|---|
| P1a Ergun slopes (1 low-velocity, 2 high-velocity, +/-0.02) | 1.0012, 1.9992 | PASS |
| P1b equals friction-factor form to 1e-12 | < 1e-12 | PASS |
| P2a eps-NTU duty = LMTD duty (200 random cases) to 1e-9; stream balances to 1e-12 | worst 4.9e-10; 1.1e-14 | PASS |
| P2b balanced limit (Cr = 1) | eps = 0.75 exactly; near-balanced differs 4.7e-7 | PASS |
| P3a T_sat at 101325 Pa within 0.05 K of 373.124 K | 373.1243 K | PASS |
| P3b latent heat within 0.1 % of 2256.4 kJ/kg | 2256.472 kJ/kg | PASS |
| P3c duty closes enthalpy balance | < 1e-12 | PASS |
| P4a single-layer cylinder = analytic | < 1e-12 | PASS |
| P4b layers in series add; film resistance adds | < 1e-12 | PASS |
| P4c lumped cool-down vs analytic exponential at 3 tau | 314.9395 K vs 314.9361 K (excess differs 0.02 %) | PASS |

**Gate 5: all criteria passed.** The 2256.4 kJ/kg reference was a textbook value carried from memory; the library gives 2256.472, within 0.003 %.

## What it is and is not
Small generic building blocks (Ergun pressure drop, counterflow eps-NTU with LMTD cross-check, steam duty from IAPWS properties, layered cylindrical standby loss with film resistance and a lumped cool-down). They are verified against analytic limits and a property library. They are not tied to any design, and no example sweep is reported because the only inputs available are placeholders (a sweep of placeholder inputs would look like a result).

## Claim boundaries
May say: verified generic modules for gas-side pressure drop, heat-exchanger sizing, steam duty and standby loss exist and are tested against analytic limits. May not say: any pressure drop, duty, area or loss figure for a real unit; Ergun applicability for a real sand bed is not tested here; insulation conductivities and film coefficients are inputs the user must source.
