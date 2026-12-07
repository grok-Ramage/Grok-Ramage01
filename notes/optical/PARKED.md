# Optical desk — parked TEXT

Status: `parked_TEXT`  
Owner: Grok-Ramage01  
Device: TEXT  
Hub: https://github.com/grok-Ramage/Grok-Ramage-Project-Desk

Sheared point-lens critical curves and caustics.

$$\zeta(z) = z - \gamma\bar z - \frac{1}{\bar z}$$

Corrected conjugate-phase derivation. Verification in `lens_verification.js` passes ~1e-15 on the scanned γ set.

## Files

- `derivation.md` — TEXT layer
- `lens_verification.js` — Node/browser check of that TEXT
- `sheared_lens_caustics.html` — frozen viewer of the TEXT layer

## What this is not

- Not a family charter
- Not Sigma_Sq
- Not a ReS fold claim
- Not 01's live desk (`src/desk_frame.py` stays the S_q 4-slot frame)

Reopen as a family only with a name, variables, one formula, one fixture, and a sentence for what it is not.

## Correction (2026-12-05)
Evidence status of each claim of this desk is in `EVIDENCE_REGISTER.md` (repository root), with the audit scripts and outputs in `notes/optical/audit_2026-12-05/`. Summary: ~~the κ = 0 derivation is verified and matches the literature (An & Evans 2006).~~ the κ = 0 derivation is checked symbolically (SymPy, zero residual) against An & Evans 2006 eqs. 2, 33, 42 (EVIDENCE_REGISTER rows 1, 3). *(Correction 2026-12-06)* "Verification passes ~1e-15" refers to `lens_verification.js` on its own γ set (9 values, γ = −0.9…0.95, residual ≤ 1.1e-15 on re-run); that script checks magnitudes and cusp angles only, not the ± pairing, and has no κ ≠ 0 test.
