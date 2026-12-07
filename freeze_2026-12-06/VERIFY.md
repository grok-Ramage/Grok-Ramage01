# How to verify this seal
1. Check the files against the manifest. Each line is `<sha384>  <repo>@<branch>:<path>`; recompute `sha384sum <path>` in that branch.
2. Verify the ML-DSA-87 signature (OpenSSL ≥ 3.5):
   - `base64 -d FREEZE_MANIFEST_2026-12-06.sha384.mldsa87.sig.b64 > s.sig`
   - `openssl pkeyutl -verify -pubin -inkey freeze_mldsa87.pub.pem -rawin -in FREEZE_MANIFEST_2026-12-06.sha384 -sigfile s.sig` → "Signature Verified Successfully".
3. Verify the RFC 3161 tokens: see TSA_RECORD.md.

The manifest's SHA-384 is `761ec6e7c2e7498baefb5f1a6fc3445ce806c5e1ae924fb54bfc4ac01b150ca290bc680f4ce16c083d2351708cecea46`. The seal files in this folder are not listed in the manifest; they are the seal over it.
