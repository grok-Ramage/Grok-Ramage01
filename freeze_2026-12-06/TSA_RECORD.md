# RFC 3161 timestamps: freeze 2026-12-06
- Manifest: `FREEZE_MANIFEST_2026-12-06.sha384`, SHA-384 = `761ec6e7c2e7498baefb5f1a6fc3445ce806c5e1ae924fb54bfc4ac01b150ca290bc680f4ce16c083d2351708cecea46`.
- Query (`manifest.tsq.b64`): SHA-384 message imprint, nonce, certificate requested.
- Requested 2026-12-06 at about 23:24 EST, at zero cost.

| TSA | endpoint | token time (genTime, UTC) | = EST | signer | chain verification |
|---|---|---|---|---|---|
| Sectigo | https://timestamp.sectigo.com | 2026-12-07 04:24:12 GMT | 2026-12-06 23:24:12 EST | Sectigo Public Time Stamping Signer R37 → CA R41 → Root R46 → USERTrust RSA CA | `openssl ts -verify` against the system CA bundle: OK (with -data and with -queryfile) |
| DigiCert (relayed by rfc3161.ai.moda) | https://rfc3161.ai.moda | 2026-12-07 04:24:22 GMT | 2026-12-06 23:24:22 EST | DigiCert SHA384 RSA4096 Timestamp Responder 2026 1 → DigiCert Trusted G4 TimeStamping RSA4096 SHA256 2025 CA1 → DigiCert Trusted Root G4 | OK (with -data and with -queryfile) |

## Not obtained
- **freetsa.org:** rejected 3 times with "Error during serial number generation" (server side).
- **DigiCert direct** (http://timestamp.digicert.com), **ssl.com** and **Apple** (plain HTTP): HTTP 500 from the box's egress proxy (Server: Pingora). DigiCert over HTTPS: no response.

## Verify
- Decode the token: `base64 -d sectigo.tsr.b64 > sectigo.tsr`.
- Check it: `openssl ts -verify -data FREEZE_MANIFEST_2026-12-06.sha384 -in sectigo.tsr -CAfile <system CA bundle>`.
