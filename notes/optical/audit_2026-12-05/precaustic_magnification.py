"""Independent re-derivation of Chang-Refsdal pre-caustics and the |γ|>1 magnification
PDF, compared with An & Evans 2006 (MNRAS 369, 317; astro-ph/0601457), Sect. 5.2
eqs. 61-66 and eqs. 59-60, 78-86 (eq. 79 is the PDF).

Lens (An & Evans eq. 2, γ real and positive):  zeta = z - gamma*conj(z) - 1/conj(z).

Run unbuffered, single-thread, niced:
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    nice -n 19 /workspace/cusp-audit/v/bin/python -u precaustic_magnification.py

Algebra and formula checks print first; the Monte Carlo (N=200_000 sources
inside one deltoid, for gamma=1.5 and 2.5) runs last.
"""
from __future__ import annotations
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np
import sympy as sp
from scipy.special import hyp2f1
from scipy.integrate import quad
from matplotlib.path import Path

# line-buffer even if the interpreter was not started with -u
try:
    sys.stdout.reconfigure(line_buffering=True)
    sys.stderr.reconfigure(line_buffering=True)
except Exception:
    pass

print("start: imports ok (numpy, sympy, scipy, matplotlib.path)", flush=True)
rng = np.random.default_rng(20261205)

# ---------------------------------------------------------------------------
# 1. SymPy imaging polynomial
# ---------------------------------------------------------------------------
z, zeta, zetab, g = sp.symbols("z zeta zetab gamma")
# On an image, conj(z) = conj(zeta) + gamma*z + 1/z.
w = (zetab * z + g * z**2 + 1) / z
# Lens: zeta = z - gamma*w - 1/w  =>  zeta*w - (z*w - gamma*w**2 - 1) = 0.
eq = sp.expand(sp.together(zeta * w - (z * w - g * w**2 - 1)) * z**2)
P = sp.Poly(sp.expand(eq), z)
print("SymPy imaging polynomial in z (degree %d):" % P.degree(), flush=True)
print("  ", P.as_expr(), flush=True)
print("  coefficients, highest degree first:", P.all_coeffs(), flush=True)
coef_fns = [sp.lambdify((zeta, zetab, g), c, "numpy") for c in P.all_coeffs()]


def quartic_coeffs(zt, gam):
    """Coefficient array of the monic-possible imaging quartic at source zt."""
    return np.array([f(zt, np.conj(zt), gam) for f in coef_fns], dtype=complex)


def crit(phi, gam):
    """Critical curve, An & Evans: 1/z^2 = gamma + exp(-2 i phi).

    For gamma<1 the form z = e^{i phi}/sqrt(1+gamma e^{2i phi}) is used because
    gamma + e^{-2i phi} winds around 0 and the principal square root would jump.
    The two forms are algebraically equal on a consistent branch.
    """
    if gam < 1:
        return np.exp(1j * phi) / np.sqrt(1 + gam * np.exp(2j * phi))
    return 1.0 / np.sqrt(gam + np.exp(-2j * phi))


def lens(zz, gam):
    return zz - gam * np.conj(zz) - 1.0 / np.conj(zz)


def mu(zz, gam):
    return 1.0 / (1.0 - np.abs(1.0 / np.conj(zz) ** 2 - gam) ** 2)


def remaining_quadratic(zt, gam, zc):
    """Divide the imaging quartic by (z - zc)^2; return monic quadratic and remainder."""
    c = quartic_coeffs(zt, gam)
    q, rem = np.polydiv(c, np.poly([zc, zc]))
    q = q / q[0]
    return q, rem, c


# ---------------------------------------------------------------------------
# 2. Paper formulae (two typographic readings of the pre-caustic brackets)
# ---------------------------------------------------------------------------
def paper_quadratic(phi, gam, p1_sign=-1):
    """Eqs. 61 (gamma<1) and 62 (gamma>1). p1_sign is the overall sign of p1
    in eq. 62 (printed as ∓); eq. 61 has a fixed form."""
    e2 = np.exp(2j * phi)
    em = np.exp(-2j * phi)
    if gam < 1:
        p2 = gam * (1 - gam**2)
        p1 = np.exp(-1j * phi) * (
            (1 + gam * e2) / np.sqrt(1 + gam * em)
            - (1 - 2 * gam**2) * np.sqrt(1 + gam * e2)
        )
        p0 = -gam * em * (1 + gam * e2)
    else:
        p2 = gam * (gam**2 - 1)
        p1 = p1_sign * (
            (2 * gam**2 - 1) * np.sqrt(gam + em)
            + (1 + gam * e2) / np.sqrt(gam + e2)
        )
        p0 = gam * (gam + em)
    return p2, p1, p0


def rfun(phi, gam):
    """Eq. 66: r^2 / 2 = 1 + gamma cos 2phi - (1-2 gamma^2) (1+gamma^2+2 gamma cos 2phi)^{1/2}."""
    rhs = 1 + gam * np.cos(2 * phi) - (1 - 2 * gam**2) * np.sqrt(1 + gam**2 + 2 * gam * np.cos(2 * phi))
    return np.sqrt(2 * rhs + 0j)


def zp_readings(phi, gam):
    """Return a dict of typographic readings of eqs. 63-65, each a list of points.

    gamma < 1, eqs. 63-64 (two curves, + and -):
      reading A: r sits outside the fraction,
        pre * [ 1-2γ² - (1+γ e^{2iφ})^{1/2}/(1+γ e^{-2iφ})^{1/2}  ± r ]
      reading B: r sits inside the numerator (as the typeset page 9 actually shows),
        pre * [ 1-2γ² - ( (1+γ e^{2iφ})^{1/2} ± r ) / (1+γ e^{-2iφ})^{1/2} ]

    gamma > 1, eq. 65 (two mirror curves, overall ±):
      reading A: r e^{iφ} sits outside the fraction,
        pre * [ 2γ²-1 + (γ+e^{-2iφ})^{1/2} e^{2iφ} / (γ+e^{2iφ})^{1/2}  + r e^{iφ} ]
      reading B: r e^{iφ} sits inside the numerator (as the typeset page 9 shows),
        pre * [ 2γ²-1 + ( (γ+e^{-2iφ})^{1/2} e^{2iφ} + r e^{iφ} ) / (γ+e^{2iφ})^{1/2} ]
    Principal square-root branches of numpy are used; signs of the three square
    roots are varied in the matcher below, not here.
    """
    e2 = np.exp(2j * phi)
    em = np.exp(-2j * phi)
    r = rfun(phi, gam)
    out = {}
    if gam < 1:
        pre = np.exp(-1j * phi) * np.sqrt(1 + gam * e2) / (2 * gam * (1 - gam**2))
        Sp = np.sqrt(1 + gam * e2)
        Sm = np.sqrt(1 + gam * em)
        out["A_r_outside_fraction"] = [pre * (1 - 2 * gam**2 - Sp / Sm + s * r) for s in (1, -1)]
        out["B_r_inside_numerator"] = [pre * (1 - 2 * gam**2 - (Sp + s * r) / Sm) for s in (1, -1)]
    else:
        pre = np.sqrt(gam + em) / (2 * gam * (gam**2 - 1))
        sa = np.sqrt(gam + em)
        sb = np.sqrt(gam + e2)
        A = pre * (2 * gam**2 - 1 + sa * e2 / sb + r * np.exp(1j * phi))
        B = pre * (2 * gam**2 - 1 + (sa * e2 + r * np.exp(1j * phi)) / sb)
        out["A_r_outside_fraction"] = [A, -A]
        out["B_r_inside_numerator"] = [B, -B]
    return out


def reading_with_branches(phi, gam, name, signs):
    """Re-evaluate one typographic reading with square-root sign flips.

    signs = (s_first, s_second, s_r) each ±1.
    For gamma<1: (sign of Sp, sign of Sm, sign of r).
    For gamma>1: (sign of sqrt(gamma+e^{-2iφ}), sign of sqrt(gamma+e^{2iφ}), sign of r).
    """
    s1, s2, sr = signs
    e2 = np.exp(2j * phi)
    em = np.exp(-2j * phi)
    r = sr * rfun(phi, gam)
    if gam < 1:
        Sp = s1 * np.sqrt(1 + gam * e2)
        Sm = s2 * np.sqrt(1 + gam * em)
        pre = np.exp(-1j * phi) * Sp / (2 * gam * (1 - gam**2))
        if name.startswith("A"):
            pts = [pre * (1 - 2 * gam**2 - Sp / Sm + s * r) for s in (1, -1)]
        else:
            pts = [pre * (1 - 2 * gam**2 - (Sp + s * r) / Sm) for s in (1, -1)]
    else:
        sa = s1 * np.sqrt(gam + em)
        sb = s2 * np.sqrt(gam + e2)
        pre = sa / (2 * gam * (gam**2 - 1))
        if name.startswith("A"):
            A = pre * (2 * gam**2 - 1 + sa * e2 / sb + r * np.exp(1j * phi))
        else:
            A = pre * (2 * gam**2 - 1 + (sa * e2 + r * np.exp(1j * phi)) / sb)
        pts = [A, -A]
    return pts


SIGN_COMBOS = [(s1, s2, sr) for s1 in (1, -1) for s2 in (1, -1) for sr in (1, -1)]


def set_distance(pts, roots):
    """Hausdorff-like: max over paper points of min distance to a derived root.
    (Each paper point must land on some remaining image.)"""
    return max(min(abs(p - r) for r in roots) for p in pts)


# ---------------------------------------------------------------------------
# 3. Algebra checks (print early)
# ---------------------------------------------------------------------------
print("\n== A. derived quadratic factor vs An & Evans eqs. 61/62 ==", flush=True)
print("    (coefficient ratios p1/p2, p0/p2; eq. 62 tested at both overall signs of p1)", flush=True)
for gam in (0.3, 0.7, 1.5, 2.5):
    worst_rem = 0.0
    worst_match = np.inf
    worst_img = 0.0
    best_sign = None
    nphi = 24
    for phi in rng.uniform(0.05, np.pi - 0.05, nphi):
        zc = crit(phi, gam)
        zt = lens(zc, gam)
        q, rem, c = remaining_quadratic(zt, gam, zc)
        worst_rem = max(worst_rem, np.max(np.abs(rem)) / max(np.max(np.abs(c)), 1e-30))
        for zz in np.roots(q):
            worst_img = max(worst_img, abs(np.conj(zz) - (np.conj(zt) + gam * zz + 1 / zz)))
        local = np.inf
        local_sign = None
        for sgn in ((-1,) if gam < 1 else (-1, 1)):
            p2, p1, p0 = paper_quadratic(phi, gam, p1_sign=sgn)
            # also allow an overall constant factor, and a z -> -z (p1 -> -p1) already via sgn
            d = abs(q[1] - p1 / p2) + abs(q[2] - p0 / p2)
            if d < local:
                local, local_sign = d, sgn
        if local < worst_match:
            pass
        worst_match = max(worst_match, local) if worst_match != np.inf else local
        if best_sign is None:
            best_sign = local_sign
    eqno = 61 if gam < 1 else 62
    print(
        f"gamma={gam}: max |(z-zc)^2 remainder|/|c| = {worst_rem:.2e}; "
        f"max monic-coeff mismatch vs eq.{eqno} = {worst_match:.2e}"
        + (f" (best overall p1 sign in eq.62 = {best_sign:+d})" if gam > 1 else "")
        + f"; max image-condition residual of remaining roots = {worst_img:.2e}",
        flush=True,
    )

print("\n== B. pre-caustic points: derived remaining roots vs eqs. 63-65 ==", flush=True)
print("    typographic readings of the printed brackets, plus all 8 square-root sign combinations", flush=True)
print("    distance = max over paper points of min distance to a derived remaining root", flush=True)
verdict = {}
for gam in (0.3, 0.7, 1.5, 2.5):
    names = ["A_r_outside_fraction", "B_r_inside_numerator"]
    # principal-branch distances, and best-over-branches distances
    dist_prin = {n: 0.0 for n in names}
    dist_best = {n: 0.0 for n in names}
    which_signs = {n: None for n in names}
    n_ok = {n: 0 for n in names}
    nphi = 60
    phis = rng.uniform(0.05, np.pi - 0.05, nphi)
    for phi in phis:
        zc = crit(phi, gam)
        zt = lens(zc, gam)
        q, rem, c = remaining_quadratic(zt, gam, zc)
        roots = np.roots(q)
        prin = zp_readings(phi, gam)
        for n in names:
            dist_prin[n] = max(dist_prin[n], set_distance(prin[n], roots))
            # best sign combination at this phi
            best = np.inf
            best_s = None
            for signs in SIGN_COMBOS:
                pts = reading_with_branches(phi, gam, n, signs)
                d = set_distance(pts, roots)
                if d < best:
                    best, best_s = d, signs
            dist_best[n] = max(dist_best[n], best)
            which_signs[n] = best_s
            if best < 1e-8:
                n_ok[n] += 1
    print(f"gamma={gam}:", flush=True)
    for n in names:
        print(
            f"  {n}: principal-branch max distance {dist_prin[n]:.2e}; "
            f"best-over-8-sign-flips max distance {dist_best[n]:.2e} "
            f"({n_ok[n]}/{nphi} phis below 1e-8)",
            flush=True,
        )
    winner = min(names, key=lambda n: dist_best[n])
    loser = [n for n in names if n != winner][0]
    verdict[gam] = (winner, dist_best[winner], dist_best[loser], dist_prin)
    print(
        f"  => matching reading at gamma={gam}: {winner} "
        f"(max distance {dist_best[winner]:.2e} vs {dist_best[loser]:.2e} for the other)",
        flush=True,
    )

print("\nBracket-ambiguity summary (the reading whose points land on the derived remaining roots is the correct typography):", flush=True)
for gam, (w, dw, dl, _) in verdict.items():
    eqs = "63-64" if gam < 1 else "65"
    print(f"  gamma={gam} (eqs. {eqs}): {w} matches (max dist {dw:.2e}); the other reading is at {dl:.2e}.", flush=True)


# ---------------------------------------------------------------------------
# 4. Areas from derived curves, and from the matching parametric reading
# ---------------------------------------------------------------------------
def shoelace(c):
    x, y = np.real(c), np.imag(c)
    return 0.5 * abs(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def continuous_precaustics(gam, phis):
    """Track the two remaining-root curves by nearest-neighbour continuation."""
    curves = [np.empty(len(phis), dtype=complex) for _ in range(2)]
    prev = None
    max_rem = 0.0
    for i, phi in enumerate(phis):
        zc = crit(phi, gam)
        zt = lens(zc, gam)
        q, rem, c = remaining_quadratic(zt, gam, zc)
        max_rem = max(max_rem, np.max(np.abs(rem)) / max(np.max(np.abs(c)), 1e-30))
        roots = np.roots(q)
        if prev is None:
            curves[0][i], curves[1][i] = roots[0], roots[1]
        else:
            # assign to minimise total distance to previous points
            d00 = abs(roots[0] - prev[0]) + abs(roots[1] - prev[1])
            d01 = abs(roots[0] - prev[1]) + abs(roots[1] - prev[0])
            if d00 <= d01:
                curves[0][i], curves[1][i] = roots[0], roots[1]
            else:
                curves[0][i], curves[1][i] = roots[1], roots[0]
        prev = (curves[0][i], curves[1][i])
    return curves, max_rem


print("\n== C. areas (shoelace on dense curves) ==", flush=True)
F = hyp2f1
for gam in (1.5, 2.0, 3.0):
    n = 8001
    phis = np.linspace(0.0, np.pi, n, endpoint=False)
    zc = crit(phis, gam)
    zeta_c = lens(zc, gam)
    A_cau = shoelace(zeta_c)
    A_cri = shoelace(zc)
    curves, max_rem = continuous_precaustics(gam, phis)
    A_pre = [shoelace(cv) for cv in curves]
    # parametric areas from both readings, principal branch, one component (the + curve)
    A_param = {}
    for name in ("A_r_outside_fraction", "B_r_inside_numerator"):
        # zp_readings is not fully vectorised (list comps); evaluate in a loop of arrays via np
        pts = np.array([zp_readings(phi, gam)[name][0] for phi in phis], dtype=complex)
        A_param[name] = shoelace(pts)
    S59 = np.pi / (4 * gam**3) * F(1.5, 1.5, 2, gam**-2)
    S60 = np.pi / (8 * gam**3) * F(1.5, 1.5, 3, gam**-2)
    Mtot = 4 * gam**2 / (gam**2 - 1) * F(0.5, 1.5, 2, gam**-2) / F(1.5, 1.5, 3, gam**-2)  # eq. 85
    S86 = np.pi / (2 * gam * (gam**2 - 1)) * F(0.5, 1.5, 2, gam**-2)
    print(
        f"gamma={gam}: critical-curve area {A_cri:.8f} vs eq.59 {S59:.8f} (rel {A_cri/S59-1:.2e}); "
        f"one-deltoid caustic area {A_cau:.8f} vs eq.60 {S60:.8f} (rel {A_cau/S60-1:.2e})",
        flush=True,
    )
    print(
        f"  derived pre-caustic areas (two remaining-root curves): {A_pre[0]:.8f}, {A_pre[1]:.8f}; "
        f"eq.86 S[z_p] = {S86:.8f}; <M_tot>(eq.85)*S[zeta_c] = {Mtot*A_cau:.8f}; "
        f"max (z-zc)^2 remainder = {max_rem:.2e}",
        flush=True,
    )
    print(
        f"  parametric eq.65 areas (principal branch, + component): "
        + ", ".join(f"{k} {v:.8f}" for k, v in A_param.items()),
        flush=True,
    )
    # mean magnification from areas: each pre-caustic should enclose the images of one deltoid
    # Report S_pre / S_cau for each curve and the sum, so the identification is visible.
    print(
        f"  area ratios: S_pre0/S_cau = {A_pre[0]/A_cau:.6f}, S_pre1/S_cau = {A_pre[1]/A_cau:.6f}, "
        f"sum/S_cau = {(A_pre[0]+A_pre[1])/A_cau:.6f}, eq.85 <M_tot> = {Mtot:.6f}",
        flush=True,
    )

for gam in (0.3, 0.5, 0.7):
    n = 8001
    phis = np.linspace(0.0, 2 * np.pi, n, endpoint=False)
    zc = crit(phis, gam)
    A_cau = shoelace(lens(zc, gam))
    A_cri = shoelace(zc)
    curves, max_rem = continuous_precaustics(gam, phis)
    A_pre = sorted(shoelace(cv) for cv in curves)
    # parametric, matching reading from section B (expect B)
    A_param = {}
    for name in ("A_r_outside_fraction", "B_r_inside_numerator"):
        pts = [
            np.array([zp_readings(phi, gam)[name][j] for phi in phis], dtype=complex)
            for j in (0, 1)
        ]
        A_param[name] = sorted(shoelace(p) for p in pts)
    Mmin = 1.0 / (gam * (1 - gam**2))  # An & Evans, stated in the text of Sect. 5.2
    print(
        f"gamma={gam} (<1): caustic area {A_cau:.8f}; critical-curve area {A_cri:.8f}; "
        f"derived pre-caustic areas (inner, outer) {A_pre[0]:.8f}, {A_pre[1]:.8f}; "
        f"max (z-zc)^2 remainder = {max_rem:.2e}",
        flush=True,
    )
    print(
        f"  (S_outer - S_inner)/S_caustic = {(A_pre[1]-A_pre[0])/A_cau:.6f}; "
        f"paper M_min^c = 1/(gamma(1-gamma^2)) = {Mmin:.6f}; "
        f"ratio of that mean to M_min^c = {(A_pre[1]-A_pre[0])/A_cau / Mmin:.4f}  "
        f"(P ~ M^{-3} would give <M> = 2 M_min; this is a measured ratio, not a paper formula)",
        flush=True,
    )
    for name, aa in A_param.items():
        print(f"  parametric {name} areas (sorted): {aa[0]:.8f}, {aa[1]:.8f}", flush=True)

print(
    "\nNote on |gamma|<1 magnification distribution: An & Evans 2006 Sect. 5.2 says "
    "the |gamma|<1 result 'is more complicated and is simply quoted in Appendix C' "
    "and give only the mean (and M_min^c) in the main text. No closed PDF analogous "
    "to eq. 79 is derived here; the |gamma|<1 distribution is left NOT FOUND in the main text.",
    flush=True,
)


# ---------------------------------------------------------------------------
# 5. Monte Carlo inverse ray shooting, |gamma|>1, N=200_000
# ---------------------------------------------------------------------------
def sample_inside(poly_c, N, chunk=20000):
    """Uniform samples inside a closed complex polygon, rejection from its bbox."""
    path = Path(np.c_[poly_c.real, poly_c.imag], closed=True)
    x0, x1 = poly_c.real.min(), poly_c.real.max()
    y0, y1 = poly_c.imag.min(), poly_c.imag.max()
    acc = []
    need = N
    # safety cap so a degenerate polygon cannot loop forever
    tries = 0
    while need > 0 and tries < 50:
        m = max(2 * need, chunk)
        u = rng.uniform(x0, x1, m) + 1j * rng.uniform(y0, y1, m)
        keep = u[path.contains_points(np.c_[u.real, u.imag])]
        acc.append(keep[:need])
        need -= len(keep[:need])
        tries += 1
    pts = np.concatenate(acc)[:N]
    if len(pts) < N:
        raise RuntimeError(f"only got {len(pts)} of {N} interior samples")
    return pts


def solve_images(zt, gam):
    """Vectorised companion-matrix roots of the imaging quartic, then drop non-images."""
    N = zt.size
    ztb = np.conj(zt)
    C = np.stack([f(zt, ztb, gam) * np.ones_like(zt) for f in coef_fns], axis=1)  # (N,5)
    a = C[:, 1:] / C[:, [0]]  # a3,a2,a1,a0
    comp = np.zeros((N, 4, 4), dtype=complex)
    comp[:, 1, 0] = 1
    comp[:, 2, 1] = 1
    comp[:, 3, 2] = 1
    comp[:, :, 3] = -a[:, ::-1]  # last column = -(a0,a1,a2,a3)
    roots = np.linalg.eigvals(comp)
    wr = np.conj(zt)[:, None] + gam * roots + 1.0 / roots
    genuine = np.abs(np.conj(roots) - wr) < 1e-6 * (1 + np.abs(roots))
    M = np.where(genuine, np.abs(mu(roots, gam)), 0.0).sum(axis=1)
    nimg = genuine.sum(axis=1)
    return M, nimg


def P79_unnormalized(Mv, gam):
    """dS[zeta_m]/dM from the second line of eq. 79 (source-plane area density)."""
    c = 1.0 / (gam**2 - 1.0)
    m2 = 1.0 - 2.0 / (Mv - c)
    return (np.pi / gam**3) * (Mv - c) ** -3 * hyp2f1(1.5, 1.5, 1.0, m2 / gam**2)


def ks_statistic(M, cdf_vals_of_M):
    """Two-sided KS statistic of a sample against a theoretically known CDF,
    evaluated at the sample points (no fitted parameters)."""
    order = np.argsort(M)
    F = cdf_vals_of_M[order]
    n = len(M)
    emp_hi = (np.arange(1, n + 1)) / n
    emp_lo = np.arange(0, n) / n
    D = max(np.max(np.abs(emp_hi - F)), np.max(np.abs(emp_lo - F)))
    # asymptotic p-value (Kolmogorov distribution), Stephens' approximation
    sig = D * (np.sqrt(n) + 0.12 + 0.11 / np.sqrt(n))
    p = 0.0
    for k in range(1, 80):
        p += 2 * (-1) ** (k - 1) * np.exp(-2 * k**2 * sig**2)
    p = float(max(0.0, min(1.0, p)))
    return D, p


print("\n== D. Monte Carlo inverse ray shooting, uniform sources inside ONE deltoid caustic ==", flush=True)
N = 200_000
for gam in (1.5, 2.5):
    print(f"-- gamma={gam}, drawing {N} sources --", flush=True)
    phis = np.linspace(0.0, np.pi, 8001, endpoint=False)
    cau = lens(crit(phis, gam), gam)
    A = shoelace(cau)
    zt = sample_inside(cau, N)
    print(f"   sampled {len(zt)} sources in deltoid of area {A:.8f}; solving images...", flush=True)
    M, nimg = solve_images(zt, gam)
    c = 1.0 / (gam**2 - 1.0)
    Mmin = (2 * gam**2 - 1.0) / (gam**2 - 1.0)  # eq. 81
    counts = ", ".join(f"{k}:{int((nimg == k).sum())}" for k in np.unique(nimg))
    print(
        f"gamma={gam}: sources {N}, deltoid area {A:.8f}; image counts {counts}; "
        f"min M_tot = {M.min():.6f} vs M_min^c (eq.81) = {Mmin:.6f}",
        flush=True,
    )

    def p_norm(Mv):
        return P79_unnormalized(Mv, gam) / A

    # total mass of the written eq. 79 density / caustic area (should be 1)
    mass, mass_err = quad(p_norm, Mmin, 1e7, limit=400, epsabs=1e-10)
    print(f"   eq.79 density / S[zeta_c] integrates to {mass:.6f} (quad est. err {mass_err:.1e})", flush=True)

    edges = np.array(
        [Mmin, Mmin * 1.05, Mmin * 1.2, Mmin * 1.5, 2 * Mmin, 3 * Mmin, 5 * Mmin, 10 * Mmin, 30 * Mmin, np.inf]
    )
    print("   bin [lo, hi)           MC fraction    eq.79 integral   (MC-eq)/sigma", flush=True)
    chi = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        hi_i = hi if np.isfinite(hi) else 1e7
        th, _ = quad(p_norm, lo, hi_i, limit=200, epsabs=1e-10)
        f = float(np.mean((M >= lo) & (M < hi)))
        sd = np.sqrt(th * (1 - th) / len(M))
        chi += ((f - th) / sd) ** 2
        hi_s = f"{hi:8.3f}" if np.isfinite(hi) else "     inf"
        print(f"   [{lo:8.3f}, {hi_s})  {f:.6f}       {th:.6f}         {(f-th)/sd:+.2f}", flush=True)
    nb = len(edges) - 1
    # survival function of chi^2(nb) by Wilson-Hilferty is unnecessary; report chi^2 and dof
    print(
        f"   chi^2 = {chi:.2f} on {nb} bins (no fitted parameters; "
        f"a chi^2({nb}) 95% critical value is about {nb + 1.96*np.sqrt(2*nb):.1f} under a naive iid-bin model)",
        flush=True,
    )

    # KS against a tabulated CDF of eq. 79
    # grid in 1/(M-c) which is bounded: at M=Mmin, M-c = 2, m^2=0; as M->inf, M-c -> 0+, m^2->1
    # use a dense grid in M from Mmin to a huge cutoff, plus the tail mass
    Mg = np.unique(np.concatenate([
        np.linspace(Mmin, Mmin + 2.0, 800),
        np.geomspace(Mmin + 2.0, 1e6, 4000),
    ]))
    # trapezoid CDF on the grid
    pg = p_norm(Mg)
    mid = 0.5 * (pg[1:] + pg[:-1]) * np.diff(Mg)
    cdf_g = np.concatenate([[0.0], np.cumsum(mid)])
    # renormalise to the mass up to 1e6 (almost 1) so the interpolant is a proper CDF on the grid;
    # the residual tail above 1e6 is added in the interpolant as 1 at +inf.
    # Evaluate CDF at sample points by interpolation, then add nothing if mass already ~1.
    # Better: integrate each sample via interpolation of the cumulative.
    cdf_at = np.interp(M, Mg, cdf_g, left=0.0, right=cdf_g[-1])
    # fold the tiny missing tail into the CDF so it ends at `mass` (or 1 if we cap)
    # Use cdf_g scaled by 1/cdf_g[-1] only if we also cap samples at 1e6. Prefer unscaled vs mass.
    # For KS we need a CDF that -> 1. Scale by 1/mass if mass is the integral to 1e7 ~ 1.
    cdf_at = cdf_at / mass
    D, p_ks = ks_statistic(M, np.clip(cdf_at, 0.0, 1.0))
    print(
        f"   KS statistic D = {D:.5f} (N={N}; 5% critical value ~ {1.36/np.sqrt(N):.5f}); "
        f"asymptotic p ~ {p_ks:.3f}",
        flush=True,
    )

    th_mean = 4 * gam**2 / (gam**2 - 1) * F(0.5, 1.5, 2, gam**-2) / F(1.5, 1.5, 3, gam**-2)
    # M^{-3} tails make Var(M) diverge (logarithmically); the SE is only indicative
    Mt = np.minimum(M, np.quantile(M, 0.999))
    print(
        f"   <M_tot>: eq.85 = {th_mean:.5f}; MC mean = {M.mean():.4f} "
        f"(indicative SE {M.std()/np.sqrt(len(M)):.4f}; variance diverges logarithmically). "
        f"MC mean after trimming the top 0.1% = {Mt.mean():.4f}",
        flush=True,
    )

print("\ndone.", flush=True)
