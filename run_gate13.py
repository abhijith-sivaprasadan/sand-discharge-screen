"""Gate 13 (exploratory): nonlinear sand coupled to the fluid.  Checks and what the nonlinearity changes."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.sparse import lil_matrix

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from sdscreen import coupled_nl, radial_nl  # noqa: E402
from sdscreen.radial_nl import Props  # noqa: E402

CASE = dict(h=80.0, mcp=100.0, Tin=300.0, r_i=0.02, R=0.1, L=5.0, T0=600.0)
MODES = {"discharge": dict(T0=600.0, Tin=300.0), "charge": dict(T0=300.0, Tin=600.0)}


def method_of_lines(p, T0, Tin, out, N=80, nz=10):
    """Heat drawn [J] at times `out`, from a separate formulation: enthalpy as unknown, uniform grid, BDF."""
    ri, R, L, h, mcp = (CASE[x] for x in ("r_i", "R", "L", "h", "mcp"))
    Tg = np.linspace(0, 700, 140001)
    Hg = p.Hv(Tg)
    rf = np.linspace(ri, R, N + 1)
    V, dr, dz = np.pi * np.diff(rf ** 2), rf[1] - rf[0], L / nz

    def rhs(t, y):
        T = np.interp(y, Hg, Tg).reshape(nz, N)
        k = p.k(T)
        f = 2 * np.pi * rf[1:-1] / dr * 0.5 * (k[:, 1:] + k[:, :-1]) * (T[:, :-1] - T[:, 1:])
        d = np.zeros((nz, N))
        d[:, :-1] -= f
        d[:, 1:] += f
        g = 1 / (1 / (2 * np.pi * ri * h) + (dr / 2) / (2 * np.pi * (ri + dr / 4) * k[:, 0]))
        Tf = Tin
        for j in range(nz):
            To = T[j, 0] + (Tf - T[j, 0]) * np.exp(-g[j] * dz / mcp)
            d[j, 0] -= mcp * (To - Tf) / dz
            Tf = To
        return (d / V).ravel()

    S = lil_matrix((N * nz, N * nz))
    for j in range(nz):
        for i in range(N):
            for m in range(max(i - 1, 0), min(i + 2, N)):
                S[j * N + i, j * N + m] = 1
        for m in range(j):
            S[j * N, m * N] = 1
    s = solve_ivp(rhs, (0, out[-1]), np.full(N * nz, float(p.Hv(T0))), method="BDF", rtol=1e-6, atol=1e2,
                  jac_sparsity=S.tocsr(), t_eval=out, max_step=120)
    return ((p.Hv(T0) - s.y.reshape(nz, N, -1)) * V[None, :, None]).sum((0, 1)) * dz


def main():
    p, r = Props(), {"case": CASE}
    H = lambda T: float(p.Hv(T))  # noqa: E731
    total = CASE["L"] * np.pi * (CASE["R"] ** 2 - CASE["r_i"] ** 2) * (H(600.0) - H(300.0))

    a = coupled_nl.simulate(p, **CASE, t_end=600.0, dt=15.0, nz=10, N=60)
    b = coupled_nl.simulate(p, **CASE, t_end=600.0, dt=7.5, nz=20, N=120)
    r["short_case_600s"] = dict(E_J=a["E"][-1], E_fine_J=b["E"][-1], refinement=abs(a["E"][-1] / b["E"][-1] - 1),
                                closure=abs(a["closure"] / a["E"][-1]), share_of_store=a["E"][-1] / total)

    n = radial_nl.simulate(p, N=240, dt=30.0, stop_fraction=0.5)
    c = coupled_nl.simulate(p, **(CASE | dict(h=1e7, mcp=1e8, L=1.0)), t_end=n["t"][-1] + 60, dt=30.0, nz=1, N=120)
    r["gate7_limit_t50"] = dict(gate7_s=n["t_stop"], gate13_s=float(np.interp(0.5 * n["Etot"], c["E"], c["t"])))

    out = np.array([600.0, 3600.0, 7200.0, 21600.0])
    const = Props(k_mode="const", k_const=float(p.k(450.0)), cp_mode="const",
                  cp_const=(H(600.0) - H(300.0)) / 300.0 / p.rho_b, latent=False)
    levels = {f"constant k {k}": Props(k_mode="const", k_const=k, cp_mode="const", cp_const=const.cp_const, latent=False)
              for k in (0.30, 0.50)}
    r["constant_equivalent"] = dict(k=const.k_const, cp=const.cp_const)
    hours = lambda q, kw: {f"{int(100 * f)} %": float(np.interp(f, np.abs(q_["E"]) / total, q_["t"]) / 3600)  # noqa: E731
                           for q_ in [coupled_nl.simulate(q, **(CASE | kw), t_end=60000.0, dt=60.0, nz=10, N=60)]
                           for f in (0.1, 0.25, 0.5, 0.8)}
    for name, kw in MODES.items():
        g = coupled_nl.simulate(p, **(CASE | kw), t_end=out[-1], dt=20.0, nz=10, N=80)
        ref = method_of_lines(p, kw["T0"], kw["Tin"], out)
        r[name] = dict(t_s=out.tolist(), against_method_of_lines=(np.interp(out, g["t"], g["E"]) / ref - 1).tolist(),
                       hours_nonlinear=hours(p, kw), hours_constant=hours(const, kw))
    r["discharge_hours_by_level"] = {n_: hours(q, MODES["discharge"]) for n_, q in levels.items()}
    (ROOT / "results" / "gate13.json").write_text(json.dumps(r, indent=1) + "\n", newline="\n")
    print(json.dumps(r, indent=1))


if __name__ == "__main__":
    main()
