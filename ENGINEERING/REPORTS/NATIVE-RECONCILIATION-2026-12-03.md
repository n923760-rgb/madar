# MADAR native reconciliation · 2026-12-03

The task reconciles the four owner-supplied foundations on an isolated branch
and qualifies the available Flutter and PostgreSQL runtime. Acceptance requires
byte-preserved historical references, passing regression checks, traceable
package evidence and a fail-closed server.

## Source and branch

- Official MADAR main `f6620a7e03173a5b3d166f002830276071b2b9e3`, verified by
  GitHub and the public Git remote. Its
  [published push run](https://github.com/n923760-rgb/madar/actions/runs/41597470602)
  completed successfully.
- The only open PR observed was [draft #9](https://github.com/n923760-rgb/madar/pull/9),
  at `9ec3e0b02b36a70a87ce47194cb830f424c83f44`. Its
  [published CI](https://github.com/n923760-rgb/madar/actions/runs/41782892379)
  completed successfully. The diff reviewed includes focus restoration,
  large text, short widths and 44-pixel Calendar controls. A detached local
  checkout revalidated 24 Node tests, reference checks and 38 experiment tests.
  The PR stays independent; the Flutter regression suite covers its relevant
  short-width and text-scaling findings.
- The authorized GitHub branch create returned `403 Resource not accessible by
  integration` despite read metadata advertising push permission. There was
  no authorized writable credential in the workspace. Hosted CI for the local
  candidate is NOT RUN. The Git bundle reproduces the isolated branch and its
  exact commits from the official base.
- The central reference checkpoint advanced to
  `6c861cb6761148cb3912617279fa95fba4ddeb2f` and still reports
  `2.0.0-dev.1`. Its repository and readiness checks passed locally.
  This is reference-tool evidence. Adoption remains pending with the MADAR
  risk profile recorded in [governance/PROJECT_PROFILE.md](../../governance/PROJECT_PROFILE.md).

## Package reconciliation

| Archive | SHA-256 | Evidence and integration |
| --- | --- | --- |
| madar-v3-foundation.zip | `475d0f62c8532d5b27650445c59578b2ecdd58effe1a3c0568551a68d2809625` | 13 manifest entries matched. Integrated product, architecture and UX documents. Reconciled instructions and the sole roadmap to live source rather than executing the old apply script. |
| madar-native-ux-v3.zip | `57a17be0777b79a7ae11fcdb0c7fe0e08b466bc94c45b76be11340c767686979` | ZIP integrity and all six entries checked. No inner hash manifest. Imported interactive source and reproducible tests. Browser screenshots in the source archive are historical. |
| madar-flutter-foundation.zip | `91ff6284ac63c1a1441c4e7eb6dd8e79e69fc4579c73439ce0df0abfadf97c86` | 21 manifest entries matched. Imported application and tests and generated Android/iOS wrappers with the verified SDK. |
| madar-backend-foundation.zip | `8ca820464db8228dd00b10fa7695dd7fb82b5a1eb22c1034293def4543246b5c` | 15 manifest entries matched. Integrated source, migrations and tests. Kept original SQLite evidence as an input and recorded fresh PostgreSQL results below. |

The original v2.1 Product Master and UX v1 source documents match
`docs/references/SOURCE-MANIFEST.json` byte for byte. The v2.2 contract, synthetic
cases, legacy prototype and Python experiment remain in their existing paths.
No new application depends on Telegram.

## Qualification

| Check | Status | Observed result |
| --- | --- | --- |
| Current legacy regression suite | PASS | 19 capture/interaction tests, flow/design/reference checks, 46 fixture checks, 17 invalid-proposal checks and 38 Python experiment tests |
| Native UX in Chromium 151 / Playwright 1.62 | PASS | [11 groups and 120 viewport/theme/text cases](../EVIDENCE/NATIVE-UX-BROWSER-2026-12-03.json) |
| Flutter 3.50.1 / Dart 3.14.0 | PASS | SDK SHA-256 verified, dependencies resolved with lockfile, formatter clean, analyzer clean, 16 unit/widget tests passed |
| Android debug build | FAIL | SDK API 36, NDK and verified Gradle 9.5.0 reached Gradle project configuration. Gradle could not resolve the Flutter Kotlin DSL marker at version 6.5.7 in this environment. No APK produced. |
| iOS Simulator, devices, native assistive technology | NOT RUN | macOS/Xcode and physical device runtime were unavailable here. Simulator and Android jobs are prepared in the new workflow. |
| API tests with Python 3.12.16 and PostgreSQL 17.12 | PASS | 59 total. 27 on SQLite, 31 on PostgreSQL and 1 schema comparison. Includes real migration, cross-owner rejection, transaction rollback, source preservation, retries and concurrent requests. The test client emits a dependency deprecation notice. |
| PostgreSQL forced shutdown and restart | PASS | A disposable loopback cluster ran the initial migration. After immediate shutdown and restart, the original Arabic capture and committed receipt survived and a retry returned the same record ID. |
| Python dependencies | PASS | Initial audit identified outdated Starlette and pytest. Updated FastAPI and pytest, resolved Starlette through a hash-locked test dependency graph and reran the audit. The audit reported no known vulnerabilities for the lock at test time. |
| New hosted GitHub workflow | NOT RUN | YAML and read-only scope checked locally. GitHub write access blocked. |

The local Flutter checks use SDK archive SHA-256
`4ad17fc8462fbcef2ba19ff4a78c0a16b7147fde1add8578e267ea62cdb92678`.
Flutter 3.50 deprecates the SDK Material import. The application uses the
official `material_ui` 1.1.0 migration and a committed dependency lock.
The added Flutter test exposed a 32 logical-pixel overflow in the decorative
contents of the central circle under large text. Fitting the contained artwork
keeps the interaction target and accessible name. The test passes for
320×568 and 740×360 in both themes at 200% text scale and navigates all five
destinations.

On the API, malformed database text receives a redacted 422. Extreme temporal
conversion errors are handled and writes roll back on errors. The API keeps body
bounds, owner-inclusive foreign keys, stable retry keys, transactional receipts
and targeted reversal. Identity fails closed. The storage probe does not indicate
application readiness while identity is unconfigured.

## Remaining gates

- Hosted CI and an independent review of the isolated branch.
- Android toolchain resolution and debug artifact, iOS Simulator, and physical
  device checks for Arabic type scaling, keyboard, focus and assistive technology.
- An isolated native identity integration using synthetic accounts. The
  [candidate review](../../docs/privacy/IDENTITY-REVIEW.md) captures OIDC/PKCE
  and account boundary requirements. Provider configuration is pending.
- Mobile-to-API identity and ingestion, durable local drafts and progressive
  synchronization. The current client fixture queue is in memory.
