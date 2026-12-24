"""Gate 6 independent solvers for the tube-in-sand unit cell (gates/GATE6_SPEC.md).
B: analytic Bessel eigenfunction series (Rc = 0, adiabatic outer).  C: 1-D axisymmetric P2 finite elements."""
from __future__ import annotations

import numpy as np
from scipy import integrate, optimize, special as sp

RI, RO, RHOC, T0, TF = 0.020, 0.100, 1.5e6, 600.0, 300.0


def etot():
    return RHOC * np.pi * (RO ** 2 - RI ** 2) * (T0 - TF)


def analytic_fraction(k, t, nmodes=400):
    """Delivered-energy fraction E(t)/Etot, Dirichlet at RI, adiabatic at RO."""
    a, b, alpha = RI, RO, k / RHOC
    f = lambda l: sp.j1(l * b) * sp.y0(l * a) - sp.y1(l * b) * sp.j0(l * a)
    grid = np.linspace(1e-3, 3000.0, 300000)
    v = f(grid)
    idx = np.where(np.sign(v[:-1]) != np.sign(v[1:]))[0][:nmodes]
    lam = np.array([optimize.brentq(f, grid[i], grid[i + 1], xtol=1e-12) for i in idx])
    phi = lambda l, r: sp.j0(l * r) * sp.y0(l * a) - sp.y0(l * r) * sp.j0(l * a)
    dphi = lambda l, r: -l * (sp.j1(l * r) * sp.y0(l * a) - sp.y1(l * r) * sp.j0(l * a))     # phi'(r)
    # closed forms: int r Z0(lr) dr = r Z1(lr)/l ; int r Z0^2 = r^2/2 (Z0^2 + Z1^2), applied to the combination
    P = lambda l, r: r * (sp.j1(l * r) * sp.y0(l * a) - sp.y1(l * r) * sp.j0(l * a)) / l
    num = P(lam, b) - P(lam, a)
    Q = lambda l, r: 0.5 * r ** 2 * (phi(l, r) ** 2 + (dphi(l, r) / l) ** 2)
    den = Q(lam, b) - Q(lam, a)
    c = num / den                                  # theta0 = 1
    area = 0.5 * (b ** 2 - a ** 2)
    t = np.atleast_1d(np.asarray(t, float))
    rem = (c * num)[None, :] * np.exp(-alpha * lam[None, :] ** 2 * t[:, None])
    return 1.0 - rem.sum(1) / area, len(lam)


def fem_fraction(k, Rc, t_eval, nel=200, grade=1.04, n_rannacher=4):
    """P2 finite elements, graded mesh, Crank-Nicolson after Rannacher start-up (backward Euler half steps)."""
    from scipy.sparse import csc_matrix
    from scipy.sparse.linalg import splu
    import skfem as fem
    from skfem.helpers import dot, grad

    h = np.cumsum(grade ** np.arange(nel)); h = h / h[-1] * (RO - RI)
    x = RI + np.concatenate([[0.0], h])
    mesh = fem.MeshLine(x)
    basis = fem.Basis(mesh, fem.ElementLineP2())

    @fem.BilinearForm
    def stiff(u, v, w):
        return k * w.x[0] * dot(grad(u), grad(v))

    @fem.BilinearForm
    def mass(u, v, w):
        return RHOC * w.x[0] * u * v

    K, M = stiff.assemble(basis), mass.assemble(basis)
    n = K.shape[0]
    d_in = int(basis.get_dofs(lambda x: np.isclose(x[0], RI)).all()[0])
    K = K.tolil(); b = np.zeros(n)
    dirichlet = Rc <= 0
    if not dirichlet:
        K[d_in, d_in] += RI / Rc; b[d_in] += RI / Rc * TF
    K = csc_matrix(K); M = csc_matrix(M)
    T = np.full(n, T0)
    if dirichlet:
        T[d_in] = TF
    Etot_ = etot() / (2 * np.pi)                    # per radian: M already carries r, not 2 pi
    ones = np.ones(n)
    stored = lambda T: (M @ (T0 - T)).sum() * 2 * np.pi if False else float(ones @ (M @ (T0 - T))) * 2 * np.pi
    t_eval = np.asarray(t_eval, float)
    dt0 = t_eval[1] / 400.0
    out_t, out_E = [0.0], [0.0 if not dirichlet else stored(T) * 0.0]
    t = 0.0
    free = np.setdiff1d(np.arange(n), [d_in]) if dirichlet else np.arange(n)
    cache = {}

    def step(T, dt, theta):
        key = (round(dt, 12), theta)
        if key not in cache:
            A = (M + theta * dt * K)
            cache[key] = splu(csc_matrix(A[free][:, free]))
        A_exp = M - (1 - theta) * dt * K
        rhs = A_exp @ T + dt * b
        if dirichlet:
            rhs = rhs - np.asarray((M + theta * dt * K)[:, [d_in]].todense()).ravel() * T[d_in]
            Tn = T.copy(); Tn[d_in] = TF
            Tn[free] = cache[key].solve(rhs[free]); return Tn
        Tn = cache[key].solve(rhs); return Tn

    # time grid: geometric then uniform, hitting each t_eval exactly
    for tt in t_eval[1:]:
        span = tt - t
        nsub = max(8, int(np.ceil(span / max(dt0, 1e-9))))
        nsub = min(nsub, 400)
        dt = span / nsub
        for j in range(nsub):
            theta = 1.0 if (t < n_rannacher * dt0 * 2) else 0.5
            T = step(T, dt, theta); t += dt
        out_t.append(t); out_E.append(stored(T))
    E = np.array(out_E)
    return np.array(out_t), E / etot()
