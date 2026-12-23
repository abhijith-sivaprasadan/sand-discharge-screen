import sys, numpy as np
sys.path.insert(0, 'src')
from dataclasses import replace
from sdscreen.martell import Bench, run_phase, three_phases

def test_lumped_decay_matches_analytic():
    # huge sand k -> uniform bed; only side/bottom/top losses -> exponential decay
    b = Bench(k_s=1e6, t_st=0.0, dt=10.0)
    T0 = np.full(b.N, 150.0)
    T, m, led = run_phase(b, T0, 5.0)
    U = 1.0 / (b.t_ins / b.k_ins + 1.0 / b.h_out)
    dz = b.Hs / b.N
    UA = U * b.perim * b.Hs + U * b.area + b.area / (1 / b.h_gap + 1 / U)
    C = b.rho_s * b.cp_s * b.area * b.Hs
    exact = b.T_amb + (150 - b.T_amb) * np.exp(-UA * 5 * 3600 / C)
    # backward Euler is first order in dt; tolerance accordingly
    assert abs(T.mean() - exact) / (150 - b.T_amb) < 1e-3

def test_isothermal_ambient_stays():
    b = Bench()
    T, m, led = run_phase(b, np.full(b.N, b.T_amb), 3.0)
    assert np.allclose(T, b.T_amb, atol=1e-9)

def test_energy_closure():
    r = three_phases(Bench())
    assert r['closure'] < 1e-6

def test_grid_and_timestep_change_small():
    a = three_phases(Bench(N=40, dt=30.0))
    c = three_phases(Bench(N=80, dt=15.0))
    for k in ('charge', 'hold', 'discharge'):
        assert abs(a[k] - c[k]) < 0.5, (k, a[k], c[k])
