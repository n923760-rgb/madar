# Independent identity server proof · 2026-12-05

Risk: HIGH. Review branch: `engineering/madar-v3-identity-proof`. Official main
`f5dd9031f48cf7c1d1c80a80a76b9eb6317c8af4` includes merged PR #9. Recovered
foundation commit `222f5fabbe39a023c834f292847929b053c6ee7d` was integrated
against that main, preserving PR #9 behavior and all original reference bytes.

## Implemented and acceptance criteria

- Explicitly injected server verifier with a fixed HTTPS OAuth introspection
  endpoint, confidential resource client, bounded response, no redirects,
  no environment proxies, no positive cache and a five-second HTTP timeout.
  Strict active/issuer/audience/client/expiry/not-before/scope/subject and bearer
  checks. Missing or invalid authorization denies the request; provider failures
  return a generic 503 without claims, response bodies or credentials.
- Exact issuer/subject to internal account mapping. Migration 0002 adds unique
  identity keys and a foreign key; existing account IDs and data are unchanged.
  Unknown, inactive or revoked links and inactive accounts cannot authenticate.
  No client-supplied owner, email linking or auto-provisioning.
- Default factory still installs no verifier; readiness is always 503 for the
  unqualified candidate. No provider credentials or activation mechanism.
- Arabic text capture, idempotent retry, clarification, explicit confirmation,
  receipt, retrieval and targeted Undo exercised through the real API dependency.
  Cross-account read, confirm and reverse denied. Original source preserved.

## Evidence

| Check | Status |
| --- | --- |
| Python API/schema suite including identity tests | PASS 115/115, zero skipped |
| Real PostgreSQL 17.12 (isolated test cluster and disposable schemas) | PASS 59/59 subset |
| New identity proof cases (SQLite and PostgreSQL plus config) | PASS 56/56 subset |
| Legacy browser DOM checks (capture, design, flow) | PASS 26/26 |
| Capture-core experiment | PASS 38/38 |
| v2.2 fixtures | PASS 46 golden outputs and 17 invalid proposals rejected |
| Dependency consistency (pip check) | PASS |
| Original approved product/UX file integrity | PASS |
| Flutter rerun, Android/iOS device qualification | NOT RUN in this iteration |
| Real OIDC provider, native login, production auth | NOT RUN |

The synthetic identity HTTP transport is a mock, not an actual identity server.
PostgreSQL was a real PostgreSQL 17.12 process, loopback-only, disposable.
The API proof uses synthetic data only. One Starlette TestClient/httpx
deprecation warning is tracked for a reviewed dependency update.

## Security review and remaining gates

[RFC 7662](https://www.rfc-editor.org/rfc/rfc7662) defines introspection; provider
support and required claim semantics must be proven with the selected version.
[ZITADEL introspection](https://zitadel.com/docs/apis/openidoauth/endpoints/introspection)
is a candidate, not a live selection. Verify that ID tokens and refresh tokens
cannot satisfy the API access-token profile, verify revocation/expiry and
provider claim availability, and qualify native PKCE with secure storage,
logout, device/account switch, token rotation and recovery. Introspection
occurs per request; revocation does not retroactively cancel already accepted
in-flight operations. Bound provider load with ingress limits and assess
availability/latency before activation. Provisioning/linking, account deletion,
audit and privacy qualification remain open. No live provider, production
secret, real user data or production infrastructure was accessed. No release
qualification is claimed.
