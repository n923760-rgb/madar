# Independent identity review · 2026-12-03

This review evaluates identity candidates. The API authentication dependency continues to
reject requests until an integration is qualified. This review does not select
a live provider, configure credentials, or establish privacy compliance.

## Native flow

Use an OIDC public native client and Authorization Code with PKCE S256 through
the platform authorization session. Prefer app-claimed HTTPS redirects after
the associated domain and confirmed app identifiers are available. Use state
and OIDC nonce through a maintained SDK. The API accepts only a reviewed API
access token contract with a configured issuer, API audience and expiry, and
resolves the active internal account using the exact issuer and subject pair.
Identity linking needs proof of control of both identities. Email is contact
data and may change or be relayed. Keep iOS Keychain and Android Keystore
storage, logout and refresh rotation behind explicit app and API seams.

[RFC 8252](https://datatracker.ietf.org/doc/html/rfc8252),
[RFC 9700](https://datatracker.ietf.org/doc/html/rfc9700).

## Candidates

| Candidate | Verified capability | Qualification before selection |
| --- | --- | --- |
| ZITADEL | Hosted sign-in supports OIDC and has dedicated Apple and Google provider setup | Validate self-hosted version/license, resource and backup overhead, provider callbacks and Apple key rotation |
| Keycloak | Maintained upstream guides cover OIDC securing and identity administration | Verify Apple broker interoperability and maintenance of its adapter, enrollment and session revocation |
| Flutter AppAuth | Flutter bridge to native AppAuth libraries | Check current license, supported OS versions, dependency tree, canceled flow and redirect behavior on non-GMS Android and iOS |

Start an isolated, synthetic identity proof with ZITADEL as the first candidate
because it documents both requested external providers. Compare restart,
revocation and required recovery flows before choosing a provider. No identity
provider dependency is added to this release candidate.

[ZITADEL](https://zitadel.com/docs),
[Apple setup](https://zitadel.com/docs/guides/integrate/identity-providers/apple),
[Google setup](https://zitadel.com/docs/guides/integrate/identity-providers/google),
[Keycloak](https://www.keycloak.org/documentation),
[Flutter AppAuth](https://pub.dev/packages/flutter_appauth).

## Acceptance gates

- Verify the native callback, rejected/expired/wrong-audience credentials, issuer key rotation, account links and revoked sessions. Test reinstall, logout, account switch and two device sessions.
- Support accessible account deletion initiation in the iOS app and the applicable Google Play in-app and web deletion entry points. Define deletion across the identity provider, MADAR data, devices, local cache and backups. Define export and account recovery separately.
- Record the processor, hosting location, transfers, retention and deletion for identity data before activating real accounts. Review the applicable Saudi PDPL and transfer rules against those data flows.

[Apple account deletion](https://developer.apple.com/go/?id=ar-ad-support),
[Google Play account deletion](https://support.google.com/googleplay/android-developer/answer/13327111),
[SDAIA PDPL](https://sdaia.gov.sa/en/SDAIA/about/Documents/Personal%20Data%20English%20V2-23April2023-%20Reviewed-.pdf),
[SDAIA implementing regulations](https://sdaia.gov.sa/en/SDAIA/about/Documents/ExecutiveRegulations.pdf).
