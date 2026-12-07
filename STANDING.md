# STANDING: Grok-Ramage01 optical desk (draft 2026-12-06, local, for Thomas's review before freeze)
Scope: Chang–Refsdal / sheared point-mass lens, `notes/optical/` only. This ledger is parallel to the other Grok-Ramage ledgers (grade C2); no bridge exists and none is claimed. Nothing here is new; every result is known (An & Evans, MNRAS 369, 317 (2006), arXiv:astro-ph/0601457). Every check was done in the 2026-12-05 audit and is post hoc unless stated.

**Checked by us**
- κ = 0, |γ| < 1: critical curve and four cusps at ∓2γ/√(1+γ) and ±2iγ/√(1−γ), symbolically (SymPy, zero residual). `lens_verification.js` residual ≤ 1.1×10⁻¹⁵ on its own 9 γ values. It checks magnitudes and cusp angles, not the ± pairing, and has no κ ≠ 0 case.
- Completeness for 0 < γ < 1: analytic bound |F|max = arcsin γ (our derivation), plus numeric counts.
- Local magnification exponents at γ = 0.3: fold −0.498, cusp axis −1.000, cusp transverse −0.667.
- |γ| > 1 magnification PDF (their eq. 79): 200 000-source inverse ray shooting gives χ²(9) = 14.43 (γ = 1.5, p = 0.108) and 3.42 (γ = 2.5, p = 0.945), against the 95% critical value 16.9 (threshold chosen post hoc).

**Replicates the literature (An & Evans 2006)**
- The four-cusp positions (eq. 42); the topology change at |γ| = 1 (eqs. 34–39, 43); the reduced shear g = γ/|1−κ| and the κ > 1 swallowtail threshold g = √3/2 (Sect. 7; counts 0 for g ≤ 0.8659 and 8 for g ≥ 0.8661); the pre-caustics (eqs. 61–66, with reading B matching to ≤ 5.3×10⁻¹⁵); eq. 79.
- The fold (−1/2) and cusp (−1, −2/3) exponents are the standard catastrophe-optics values.

**Failed:** none recorded. A KS statistic printed in the eq. 79 run is invalid (normalisation error) and is not used.
**Unresolved:** the attribution of pre-caustics to Witt & Petters (1993) is unconfirmed.
**Ill-posed:** none identified.
**Open**
- The |γ| < 1 magnification *distribution* was not found in An & Evans, which give only the mean.
- The JS verifier lacks a signed-pairing assertion and a κ > 1 case.
