"""Gate 13 (exploratory): conservative nonlinear radial cells coupled to quasi-steady axial flow.

Temperatures in C, SI otherwise.  Positive Q and E: heat leaving the sand.  See docs/GATE13_RESULT.md.
"""
import numpy as np
from scipy.linalg import solve_banded


def simulate(p, *, h, mcp, Tin, r_i, R, L, T0, t_end, dt, nz=20, N=60, grade=1.03, tol=1e-12, max_iter=100):
    if not (0 < r_i < R and min(h,mcp,L,t_end,dt,grade,p.rho_b)>0 and N>=2 and nz>=1):
        raise ValueError('invalid geometry, properties or time grid')
    w=grade**np.arange(N); rf=r_i+(R-r_i)*np.r_[0,np.cumsum(w)/w.sum()]
    rc=(rf[1:]+rf[:-1])/2; V=np.pi*np.diff(rf**2); dz=L/nz
    T=np.full((N,nz),float(T0)); H0=p.Hv(T); E=0.; rows=[]
    # Whole steps plus one shorter last step; counting them keeps rounding from adding an empty step.
    n=max(1,int(np.ceil(t_end/dt-1e-9))); times=np.r_[dt*np.arange(1,n),t_end]
    for t,step in zip(times,np.diff(np.r_[0.,times])):
        old=p.Hv(T); inlet=float(Tin); Q=0.
        for j in range(nz):
            x=T[:,j].copy()
            for it in range(max_iter):
                k=p.k(x); G=2*np.pi/(np.log(rf[1:-1]/rc[:-1])/k[:-1]+np.log(rc[1:]/rf[1:-1])/k[1:])
                gin=1/(1/(2*np.pi*r_i*h)+np.log(rc[0]/r_i)/(2*np.pi*k[0]))
                K=-mcp/dz*np.expm1(-gin*dz/mcp)
                q=K*(x[0]-inlet)
                F=V*(p.Hv(x)-old[:,j])/step
                F[:-1]+=G*(x[:-1]-x[1:]); F[1:]+=G*(x[1:]-x[:-1]); F[0]+=q
                scale=max(1.,abs(q),np.max(np.abs(V*old[:,j]/step)))
                if np.max(np.abs(F)) <= tol*scale: break
                diag=V*p.rho_b*p.cp_eff(x)/step; diag[:-1]+=G; diag[1:]+=G; diag[0]+=K
                ab=np.zeros((3,N)); ab[1]=diag; ab[0,1:]=-G; ab[2,:-1]=-G
                x+=solve_banded((1,1),ab,-F)
            else: raise RuntimeError('nonlinear iteration failed')
            T[:,j]=x; inlet+=q*dz/mcp; Q+=q*dz
        E+=Q*step; rows.append((t,inlet,Q,E))
    a=np.array(rows); stored=float(np.sum(V[:,None]*(p.Hv(T)-H0))*dz)
    return dict(t=a[:,0],Tout=a[:,1],Q=a[:,2],E=a[:,3],T=T,closure=E+stored)
