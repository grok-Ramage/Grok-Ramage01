"""Direct check with unscaled lens eq zeta=(1-kappa) z - gamma zbar - 1/zbar. Count cusps by brute force on the critical curve (no reduction to g)."""
import numpy as np
def crit_curve(gam,kap,N=400001):
    s=1-kap
    # |1/zb^2 - gam| = |s|: param 1/z^2 = gam + |s| e^{i th}
    t=np.linspace(0,2*np.pi,N)
    U=gam+abs(s)*np.exp(1j*t)
    z=U**-0.5
    return t,z,s
def zeta(z,gam,s): return s*z-gam*np.conj(z)-1/np.conj(z)
def cusp_count(gam,kap):
    t,z,s=crit_curve(gam,kap)
    zt=zeta(z,gam,s); d=np.diff(zt)/np.diff(t)
    # cusps: dzeta/dt = 0 -> |d| local minima that go to ~0; use direction reversal of tangent
    ang=np.unwrap(np.angle(d)); 
    # tangent flips by pi at a cusp (jump), detect big jumps in raw angle
    raw=np.angle(d); jump=np.abs(np.angle(np.exp(1j*(raw[1:]-raw[:-1]))))
    return int(np.sum(jump>2.0))   # ~pi flips; smooth curves have tiny changes
print("cusps on theta in [0,2pi) (second half of curve = -z image; for |g|>1 it's a separate component):")
for kap in [0.0,0.3,-0.5,1.5,2.0,3.0]:
    s=abs(1-kap); gc=np.sqrt(3)/2*s
    row=[]
    for f in [0.8,0.86,0.8659,0.8661,0.87,0.9,0.99]:
        row.append(cusp_count(f*s,kap))
    print(f"kappa={kap:4.1f} (s={1-kap:+.1f}) gamma_crit=(sqrt3/2)|1-kappa|={gc:.4f}; g=0.8,.86,.8659,.8661,.87,.9,.99 -> {row}")
