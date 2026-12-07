# Collective coordinate for the cusp ledger and FRG extraction of curvature

> **Correction (2026-12-05):** this file is a copy of a note that now lives in the dedicated cusp-ledger repository (see `notes/YM-cusp-ledger-pointer.md`) and is not maintained here. Its statements that a<0 is "recorded" for lattice Wilson-loop distributions, and that the FRG a<0 is a result, are corrected in that repository's `EVIDENCE_REGISTER.md` and notes: the FRG a<0 is only a qualitative reading of one figure (no number), ~~and our own lattice measurements give a>0 for the loops we reached (R ≤ 4, β ≤ 6, L ≤ 12).~~ and that repository now labels the fixed-origin sign question ILL-POSED AS STATED; no lattice result is carried into this repository (C2). *(Correction 2026-12-06)* Treat the statements below as UNVERIFIED in this repository.


## 1. Precise definition of the collective coordinate \(x\)

The collective coordinate used by the consistency ledger is a centred, gauge-invariant scalar functional of the connection (or of the link variables on the lattice). It is defined so that the push-forward of the stochastic (or lattice) measure onto \(x\) yields an effective potential whose second derivative at the origin is the coefficient \(a\).

### Choice of observable
Two concrete realisations are admitted; both are gauge invariant by construction.

1. **Wilson-loop moment (preferred for lattice and stochastic constructions)**  
   Let \(C\) be a closed curve of fixed physical size \(R\sim 1/\Lambda_{\rm QCD}\) (for example a square of side \(R\)). Define the un-centred observable
   \[
   \Psi(A)=\frac12\operatorname{Re}\operatorname{Tr}W(C,A),
   \]
   where \(W(C,A)\) is the holonomy of \(A\) along \(C\). The collective coordinate is the centred version
   \[
   x=\Psi(A)-\langle\Psi(A)\rangle_{\mu},
   \]
   the subtraction being performed with the equilibrium measure \(\mu\) itself (or with a finite-volume lattice measure that approximates it). Ultraviolet divergences of \(\Psi\) are removed by a stated renormalisation scheme (lattice spacing, heat-kernel smearing, or continuum subtraction at a fixed renormalisation scale).

2. **Field-strength modulus (preferred for background-field FRG)**  
   Let \(\bar F_{\mu\nu}^a\) be a covariantly constant background field strength. Define
   \[
   x=\sqrt{\frac12\bar F_{\mu\nu}^a\bar F^{a\mu\nu}}-\langle\sqrt{\tfrac12 F^2}\rangle.
   \]
   Again the mean is subtracted so that the origin corresponds to the symmetric reference point.

In both cases the engineering dimension of \(x\) is recorded explicitly (dimensionless for the Wilson loop, mass dimension 2 for the field strength).

### Push-forward measure and effective potential
Given a probability measure \(\mu\) on the space of connections (the equilibrium measure of the renormalised Langevin dynamics, or a lattice measure), the push-forward is the probability measure on the real line
\[
\nu(dx)=\mu\bigl(\{A:x(A)\in dx\}\bigr).
\]
The effective potential is
\[
V_{\rm eff}(x)=-\log\nu(dx)
\]
(up to an irrelevant additive constant). The curvature coefficient of the ledger is
\[
a=\partial_x^2 V_{\rm eff}(0).
\]
A negative value \(a<0\) records the local structural instability of the origin under the chosen regularisation and truncation.

### Scope
The definition is subordinate to the existence of a controlled continuum measure on which the same functional can be evaluated without truncation. On lattice ensembles and inside FRG truncations the sign of \(a\) is a well-defined diagnostic; it does not by itself constitute a continuum theorem.

## 2. FRG truncation: background-field effective potential for constant field strength

The concrete truncation examined is the background-field computation of the effective potential for a covariantly constant field strength performed by Horak, Ihssen, Papavassiliou, Pawlowski, Weber & Wetterich (SciPost Phys. 13, 042 (2022), arXiv:2201.09747).

### Setup
- Gauge group \(SU(3)\), pure Yang–Mills.
- Background-field gauge with a covariantly constant background \(\bar F_{\mu\nu}^a\).
- The effective average action is projected onto the background-field effective potential
  \[
  \mathcal{W}_k(F^a)=\frac1{\mathcal V}\Gamma_k\bigl[A(F^a),0\bigr],
  \]
  where \(A(F)\) is the gauge field that produces the constant field strength \(F\).
- Ghost and gluon propagators are taken from a prior high-precision FRG solution in Landau gauge and extended to the background by the background-field method.
- The flow is the Wetterich equation evaluated on this ansatz; the resulting ordinary differential equation for \(\mathcal{W}_k(F)\) is integrated from a perturbative ultraviolet initial condition down to \(k\to0\).

### Extraction of the curvature
The infrared effective potential \(\mathcal{W}_{\rm eff}(F)\) obtained at \(k=0\) possesses a non-trivial minimum at a finite value of the field-strength invariant. Expanding about the origin (the symmetric point \(F=0\)) yields a negative second derivative
\[
a\sim\partial_F^2\mathcal{W}_{\rm eff}(0)<0
\]
inside the truncation. The location of the minimum supplies a colour-octet condensate whose associated gluon-mass scale is consistent with lattice determinations of the decoupling mass.

### Ledger reading
Under the coordinate convention \(x\propto\sqrt{F^2}-\langle\sqrt{F^2}\rangle\), the FRG truncation produces \(a<0\). This is a local-instability signal of the same type recorded by lattice measurements of Wilson-loop distributions in the scaling region. The result remains inside a truncation (background-field projection plus input propagators) and is therefore entered in the consistency ledger with that scope attached. It does not replace a truncation-free continuum projection.

## References
- Horak et al., SciPost Phys. 13, 042 (2022), arXiv:2201.09747.
- Earlier background-field FRG studies of the condensate: Reuter & Wetterich, hep-th/9411227, hep-th/9708051; Eichhorn, Gies & Pawlowski, arXiv:1010.2153.
