> **Status: exploratory, not pre-registered.** This text arrived together with the code and results, so nothing shows it came first. It was first committed with them. The checks added in review are listed in docs/GATE13_RESULT.md.

# Gate 13 — nonlinear coupled plain-pipe transport

Prospective local specification; written before implementation, not independently preregistered or committed remotely.
Extend Gate 8's quasi-steady axial fluid march with Gate 7 material enthalpy and conductivity. Insulated outer radius, constant fluid capacity rate and film coefficient, no pipe thermal mass. Signed heat transfer permits charging and discharge. No fin or plant validation claim.

Acceptance: constant-property recovery against Gate 8 at identical grid and time step (heat-rate and outlet-temperature relative error <= 1e-8); energy closure <= 1e-8 of absolute exchanged energy; uniform equilibrium unchanged within 1e-8 K; charge and discharge bounded by initial and inlet temperatures; final partial time step exact; nonlinear case crossing quartz transition has positive heat extraction and closes energy. Grid/time refinement of cumulative heat within 3% for the illustrative nonlinear case. No tuning to Gate 9 data. Existing gates and archived results remain unchanged.
