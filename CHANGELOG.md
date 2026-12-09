# Changelog

## Unreleased · Phase 0

- Defined the modular FastAPI reference architecture, security invariants, tenant schema,
  verification policy and phased delivery gates.
- Resolved the Python/uv toolchain and dependency baseline. Recorded reference provider
  image digests and a separate MinIO source-build gate.

### Phase 0 review

- Reconciled the ten V2 §38 deliverables and explicitly scoped the gate.
- Clarified reserved usernames and transaction-local authorization, documented ASGI
  wrapping, and scheduled outbound OIDC protections before provider activation.
- Added evidence integrity checks for JUnit totals and full dependency audit coverage.
- Recorded MinIO as unverified and documented its Phase 8B resolution gate.
