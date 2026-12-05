"""Optical audit: lens zeta = s z - gamma zbar - 1/zbar, s = 1-kappa (reduced shear g = gamma/|s|).
Run: ./v/bin/python optical_audit.py
"""
import numpy as np, sympy as sp
np.set_printoptions(precision=10)
out=[]
def P(*a):
    s=" ".join(str(x) for x in a); print(s); out.append(s)

# ---------- 1. SYMBOLIC ----------
P("== 1. SymPy checks (kappa=0, s=1) ==")
th=sp.symbols('theta',real=True); g=sp.symbols('gamma',real=True,positive=True)
z=sp.symbols('z'); zb=sp.symbols('zb')
# critical curve: |1/zb^2 - g| = 1.  With 1/z^2 = g+e^{i th} => 1/zb^2 = g+e^{-i th}
u=g+sp.exp(sp.I*th)
zt = u**sp.Rational(-1,2)        # z(theta)
zbt= sp.conjugate(u)**sp.Rational(-1,2)
zeta = zt - g*zbt - 1/zbt
dz = sp.diff(zt,th)
# Thomas: dz/dth = -(i/2) z^3 e^{i th}
chk1 = sp.simplify(dz - (-sp.I/2)*zt**3*sp.exp(sp.I*th))
P("dz/dtheta + (i/2) z^3 e^{i th} simplifies to:", chk1)
# general dzeta/dth formula (i/2)(zb^3 e^{-2i th} - z^3 e^{i th}); check numerically at random points
f = lambda gg,tt: (lambda U: (1j/2)*(np.conj(U)**-1.5*np.exp(-2j*tt) - U**-1.5*np.exp(1j*tt)))(gg+np.exp(1j*tt))
def zeta_num(gg,tt):
    U=gg+np.exp(1j*tt); Z=U**-0.5
    return Z-gg*np.conj(Z)-1/np.conj(Z)
mx=0
for gg in [0.1,0.3,0.7,0.9]:
    for tt in np.linspace(0.1,6.2,25):
        h=1e-6
        d=(zeta_num(gg,tt+h)-zeta_num(gg,tt-h))/(2*h)
        mx=max(mx,abs(d-f(gg,tt)))
P("max |numeric dzeta/dtheta - (i/2)(zb^3e^{-2ith}-z^3e^{ith})| over gamma in {.1,.3,.7,.9}, 25 theta each:", mx)
# cusp positions
zx=1/sp.sqrt(1+g); zy=sp.I/sp.sqrt(1-g)
zeta_x=sp.simplify((1-g)*zx-1/zx); zeta_y=sp.simplify((1+g)*zy+1/zy)
P("zeta(z=+1/sqrt(1+g)) =", sp.simplify(zeta_x))
P("zeta(z=+i/sqrt(1-g)) =", sp.simplify(zeta_y))
# direct from the lens equation with z real / imaginary (zb = z or -z)
zr=sp.symbols('zr',real=True)
P("direct zeta(z=x real):", sp.simplify((zr - g*zr - 1/zr)), "  direct zeta(z=i y):", sp.simplify((sp.I*zr - g*(-sp.I*zr) - 1/(-sp.I*zr))))
# convention check: zeta = z + gamma zbar - 1/zbar -> swaps roles
P("Alt convention zeta = z + g zb - 1/zb: x-cusp at z=1/sqrt(1-g):", sp.simplify((1+g)*(1/sp.sqrt(1-g)) - sp.sqrt(1-g)),
  "; y-cusp at z=i/sqrt(1+g):", sp.simplify((1-g)*(sp.I/sp.sqrt(1+g)) + sp.sqrt(1+g)/sp.I*(-1)*(-1)))
# worked example gamma=0.3
P("gamma=0.3: 2g/sqrt(1+g)=", float((2*g/sp.sqrt(1+g)).subs(g,0.3)), " 2g/sqrt(1-g)=", float((2*g/sp.sqrt(1-g)).subs(g,0.3)))

# ---------- 2. NUMERICAL cusp counting via F(theta)=alpha-theta ----------
P("\n== 2. Cusp counting. Cusp <=> d zeta/dtheta = 0 <=> 3(alpha-theta) = (0 if s>0 else pi) mod 2pi ==")
P("(reduced variables: 1/w^2 = g + e^{i th}, g=gamma/|s|; s>0 map zeta=w-g wb-1/wb, s<0 map zeta=-(w+g wb+1/wb))")
def cusp_count_param(gg, sgn, N=400000):
    """count zeros of dzeta/dtheta along the full critical curve, theta in [0,2pi) (+ its image under z->-z)."""
    t=np.linspace(0,2*np.pi,N,endpoint=False)
    U=gg+np.exp(1j*t)
    alpha=np.unwrap(np.angle(U)); alpha=np.concatenate([alpha,[alpha[0]+(2*np.pi if abs(gg)<1 else 0)]])
    # unwrapped alpha over closed loop; F=alpha-theta
    tt=np.concatenate([t,[2*np.pi]])
    F=alpha-tt
    phase=(3*F - (0 if sgn>0 else np.pi))/(2*np.pi)   # roots when integer
    k=np.floor(phase)
    nroots=int(np.sum(k[1:]!=k[:-1]))
    return nroots
# independent method: brute force |dzeta/dtheta| minima using the exact derivative formula
def cusp_count_direct(gg,sgn,N=200000):
    t=(np.arange(N)+0.5)*2*np.pi/N
    U=gg+np.exp(1j*t)
    Z=U**-0.5
    ph = np.conj(Z)**3*np.exp(-3j*t)/(sgn*Z**3)    # == 1 at a cusp (|ph|=1 always)
    ang=np.angle(ph); a2=np.roll(ang,-1)             # circular neighbour
    cross=((np.sign(ang)!=np.sign(a2))&(np.abs(ang)+np.abs(a2)<1.0))
    return int(cross.sum())
P(f"{'g':>6} | s>0 cusps (param-only, N=400k) | direct | s<0 cusps (param) | direct   [counts on theta in [0,2pi); for g<1 the other half is z->-z (x2)]")
for gg in [0.1,0.3,0.5,0.7,0.8,0.85,0.8659,0.8661,0.87,0.9,0.95,0.99,1.01,1.2,1.5,2.0]:
    P(f"{gg:6.4f} | {cusp_count_param(gg,+1):3d} | {cusp_count_direct(gg,+1):3d} | {cusp_count_param(gg,-1):3d} | {cusp_count_direct(gg,-1):3d}")
P("sqrt(3)/2 =", np.sqrt(3)/2)

# ---------- 3. extremum of F ----------
P("\n== 3. max|F| analytic: F'(theta)=0 <=> cos(theta)=-g, F = -arcsin(g) (theta in (0,pi)) ==")
gs=sp.symbols('g',positive=True)
Fe=sp.simplify(sp.acos(gs)-sp.pi/2)  # F at cos(th)=-g, sin>0 branch
P("F at extremum = acos(g)-pi/2 =", sp.simplify(sp.acos(gs)-sp.pi/2), " (== -asin(g))")
for gg in [0.3,0.7,np.sqrt(3)/2,0.95]:
    t=np.linspace(0,np.pi,2000001); a=np.arctan2(np.sin(t),gg+np.cos(t)); Fm=(a-t).min()
    P(f"g={gg:.6f}: numeric min F={Fm:.9f}  -asin(g)={-np.arcsin(gg):.9f}  (pi/3={np.pi/3:.9f}, pi/2={np.pi/2:.6f})")
P("F=-pi/3 reached iff asin(g)>=pi/3 <=> g>=sin(pi/3)=sqrt(3)/2 ; F=-2pi/3 never for g<1 since asin(g)<pi/2<2pi/3")
# With kappa: g = gamma/|1-kappa|
P("\n== 4. Threshold in (gamma,kappa): s<0 (kappa>1): gamma = (sqrt3/2)(kappa-1);  s>0 (kappa<1): no sqrt3/2 threshold, only gamma=1-kappa ==")

# ---------- 5. Local expansion at the degenerate point (g=sqrt3/2, s<0) ----------
P("\n== 5. Local type at g=sqrt3/2, s<0: expand zeta(theta) at the degenerate root ==")
gg=sp.sqrt(3)/2
tt=sp.symbols('t',real=True)
# find theta*: F=-pi/3 with cos th=-g, sin th>0  -> th = pi - acos(g) = pi - pi/6 = 5pi/6
th0=5*sp.pi/6
Ufun=lambda tv: gg+sp.exp(sp.I*tv)
# map in reduced variables for s<0: zeta = -(w + g wb + 1/wb); w=U^{-1/2}
w_=lambda tv: Ufun(tv)**sp.Rational(-1,2)
wb_=lambda tv: sp.conjugate(Ufun(tv))**sp.Rational(-1,2)
zeta_s = lambda tv: -(w_(tv)+gg*wb_(tv)+1/wb_(tv))
import mpmath as mp
mp.mp.dps=30
def zeta_mp(tv, s):
    U=mp.sqrt(3)/2+mp.e**(1j*tv)
    w=U**mp.mpf(-0.5); wb=mp.conj(U)**mp.mpf(-0.5)
    return (w-mp.sqrt(3)/2*wb-1/wb) if s>0 else -(w+mp.sqrt(3)/2*wb+1/wb)
t0=5*mp.pi/6
d=[mp.diff(lambda x: zeta_mp(x,-1), t0, n) for n in (1,2,3,4)]
for n,v in enumerate(d,1): P(f"d^{n}zeta/dtheta^{n} at theta=5pi/6, g=sqrt3/2, s<0: {mp.nstr(v,12)}")
P("=> zeta'=zeta''=0 and zeta''' != 0, zeta'''' not parallel to zeta''' ? cross(z3,z4) =", mp.nstr(mp.im(mp.conj(d[2])*d[3]),10))
d1=[mp.diff(lambda x: zeta_mp(x,+1), mp.mpf(0), n) for n in (1,2,3)]
P("(control) s>0 theta=0 (ordinary cusp) derivs 1,2,3:", [mp.nstr(v,8) for v in d1])
open('optical_audit_output.txt','w').write("\n".join(out))

# ---------- 6. caustic self-intersections (swallowtail tail) for s<0 ----------
def caustic(gg,sgn,N=6000):
    t=np.linspace(0,2*np.pi,N,endpoint=False)
    U=gg+np.exp(1j*t); Z=U**-0.5; Zb=np.conj(Z)
    return (Z-gg*Zb-1/Zb) if sgn>0 else -(Z+gg*Zb+1/Zb)
def seg_self_intersections(c):
    n=len(c); cnt=0
    a=c; b=np.roll(c,-1)
    for i in range(n):
        p,q=a[i],b[i]
        r=q-p
        # vectorised test vs j>i+1
        j=np.arange(i+2,n if i>0 else n-1)
        if len(j)==0: continue
        pj=a[j]; sj=b[j]-pj
        den=(r.real*sj.imag-r.imag*sj.real)
        d=pj-p
        with np.errstate(divide='ignore',invalid='ignore'):
            tt=(d.real*sj.imag-d.imag*sj.real)/den
            uu=(d.real*r.imag-d.imag*r.real)/den
        cnt+=int(np.sum((tt>0)&(tt<1)&(uu>0)&(uu<1)))
    return cnt
P("\n== 6. Self-intersections of the theta in [0,2pi) caustic arc (half curve; other half is its point reflection) ==")
for sg in (+1,-1):
    for gg in [0.5,0.8,0.86,0.87,0.9,0.95]:
        P(f"s{'>' if sg>0 else '<'}0 g={gg}: self-crossings of half-caustic = {seg_self_intersections(caustic(gg,sg))}")
open('optical_audit_output.txt','w').write("\n".join(out))
