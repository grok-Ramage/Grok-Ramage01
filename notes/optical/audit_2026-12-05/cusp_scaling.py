"""Measure magnification scaling at the astroid cusp of the point lens + shear (kappa=0):
fold: mu ~ d^-1/2 ; cusp axis: mu ~ d^-1 ; cusp transverse: mu ~ d^-2/3 (A3 normal-form predictions)."""
import numpy as np
P=np.polynomial.polynomial
def images(zeta,g):
    zc=np.conj(zeta)
    # z-bar = zc + g z + 1/z ; lens: zeta = z - g zbar - 1/zbar ; zbar = (g z^2 + zc z + 1)/z
    # zeta = z - g*(g z^2+zc z+1)/z - z/(g z^2+zc z+1)
    # multiply by z*Q, Q=g z^2+zc z+1
    Q=np.array([1,zc,g])        # ascending powers
    zQ=P.polymul([0,1],Q)
    lhs=P.polymul([zeta],zQ)
    t1=P.polymul([0,1],zQ)                                  # z * zQ
    t2=P.polymul([g],P.polymul(Q,Q))                         # g*Q*Q
    t3=P.polymul([0,1],[0,1])                                # z*z
    poly=P.polysub(lhs,P.polysub(P.polysub(t1,t2),t3))
    r=P.polyroots(poly)
    out=[]
    for z in r:
        if abs(z)<1e-12: continue
        zb=(g*z**2+zc*z+1)/z
        res=abs(z-g*zb-1/zb-zeta)
        if res<1e-7*max(1,abs(zeta)) and abs(zb-np.conj(z))<1e-6*max(1,abs(z)):
            out.append(z)
    return out
def mu_total(zeta,g):
    zs=images(zeta,g); m=0; mx=0
    for z in zs:
        det=1-abs(1/np.conj(z)**2-g)**2
        m+=1/abs(det); mx=max(mx,1/abs(det))
    return len(zs),m,mx
g=0.3
xc=2*g/np.sqrt(1+g)   # horizontal cusp at +xc
yc=2*g/np.sqrt(1-g)
def slope(ds,ms):
    return np.polyfit(np.log(ds),np.log(ms),1)[0]
ds=np.logspace(-6,-3.5,12)
for name,cusp,dirs in [("horizontal cusp +x",xc+0j,{"axis outward (+x)":1,"axis inward (-x)":-1,"transverse (+i)":1j}),
                       ("vertical cusp +iy",1j*yc,{"axis outward (+i)":1j,"axis inward (-i)":-1j,"transverse (+1)":1})]:
    for lab,dv in dirs.items():
        ms=[];ns=[]
        for d in ds:
            n,m,mx=mu_total(cusp+d*dv,g); ms.append(mx); ns.append(n)
        print(f"{name:20s} {lab:20s} n_images={sorted(set(ns))} slope of max single-image mu vs d = {slope(ds,ms):+.3f}")
# fold: take generic caustic point: critical curve point theta=1.0 ; normal direction
th=1.0; U=g+np.exp(1j*th); z=U**-0.5
zc_=z-g*np.conj(z)-1/np.conj(z)
h=1e-6; d1=(( (lambda t:(lambda Z: Z-g*np.conj(Z)-1/np.conj(Z))((g+np.exp(1j*t))**-0.5))(th+h) - (lambda t:(lambda Z: Z-g*np.conj(Z)-1/np.conj(Z))((g+np.exp(1j*t))**-0.5))(th-h))/(2*h))
nrm=1j*d1/abs(d1)
for sgn in (+1,-1):
    ms=[];ns=[]
    for d in np.logspace(-7,-4,12):
        n,m,mx=mu_total(zc_+sgn*d*nrm,g); ms.append(mx); ns.append(n)
    print(f"fold at theta=1.0 side {sgn:+d} n_images={sorted(set(ns))} slope = {slope(np.logspace(-7,-4,12),ms):+.3f}")
