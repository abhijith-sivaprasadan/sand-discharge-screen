import numpy as np
import pytest
from sdscreen import coupled, coupled_nl, radial_nl
from sdscreen.radial_nl import Props

BASE=dict(h=80.,mcp=100.,Tin=300.,r_i=.02,R=.1,L=5.,T0=600.,t_end=600.,dt=30.,nz=5,N=30)

def run(p=None,**kw):
    return coupled_nl.simulate(p or Props(),**(BASE|kw))

def test_constant_recovery():
    p=Props(rho_b=1500,k_mode='const',k_const=.5,cp_mode='const',cp_const=1000,latent=False)
    a=run(p); b=coupled.discharge(k=.5,rho_c=1.5e6,**BASE)
    np.testing.assert_allclose(a['Q'],b['Q'],rtol=1e-8)
    np.testing.assert_allclose(a['Tout'],b['Tout'],rtol=1e-8)

@pytest.mark.parametrize('T0,Tin',[(600.,300.),(300.,600.)])
def test_bounds_and_closure(T0,Tin):
    a=run(T0=T0,Tin=Tin,t_end=607.)
    assert a['t'][-1]==607.
    assert np.all(a['T']>=min(T0,Tin)-1e-8) and np.all(a['T']<=max(T0,Tin)+1e-8)
    assert np.all(a['Q']*(T0-Tin)>0)
    assert abs(a['closure'])/abs(a['E'][-1])<1e-8

def test_equilibrium():
    a=run(T0=573.,Tin=573.)
    np.testing.assert_allclose(a['T'],573.,atol=1e-8,rtol=0)
    np.testing.assert_allclose(a['Q'],0.,atol=1e-8,rtol=0)

def test_refinement():
    a=run(N=60,dt=15.,nz=10); b=run(N=120,dt=7.5,nz=20)
    assert abs(a['E'][-1]/b['E'][-1]-1)<.03
    assert a['T'].min()<573 and a['T'].max()>573

# Added in review: none of the tests above fails if k(T) is wrong.
def test_gate7_limit():
    """With a perfect film and unlimited flow the pipe wall sits at the fluid temperature, as in Gate 7."""
    a=radial_nl.simulate(Props(),N=120,dt=60.,stop_fraction=.5)
    b=run(h=1e7,mcp=1e8,L=1.,t_end=a['t'][-1]+60.,dt=60.,nz=1,N=60)
    assert abs(np.interp(.5*a['Etot'],b['E'],b['t'])/a['t_stop']-1)<1e-3

@pytest.mark.parametrize('t_end,dt,n',[(1.,.1,10),(600.,30.,20),(607.,30.,21),(10.,30.,1)])
def test_step_count(t_end,dt,n):
    a=run(t_end=t_end,dt=dt,nz=1)
    assert len(a['t'])==n and a['t'][-1]==t_end
