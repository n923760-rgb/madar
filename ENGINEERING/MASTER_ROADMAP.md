# MADAR Master Roadmap

Checkpoint 2026-12-05. Official main `f5dd9031f48cf7c1d1c80a80a76b9eb6317c8af4`.
Local integration branch `architecture/madar-v3-native-foundation`.
The official repository and Git history are preserved. [PR #9](https://github.com/n923760-rgb/madar/pull/9) has merged into main. Its responsive and accessibility changes and dated reports are integrated into the local foundation branch.

## Current progress

| Phase | Status | Evidence or next gate |
| --- | --- | --- |
| 0 Recovery and reconciliation | PASS locally | Four archives recovered and reconciled against official main. New remote branch BLOCKED by integration HTTP 403. |
| 1 Product v3.0 and re-baseline | READY FOR REVIEW | Native Master, architecture, UX and HIGH risk boundaries recorded. Central development reference reviewed. Formal adoption remains pending. |
| 2 Native UX review | PASS for browser simulation | 11 groups including 120 viewport/theme/text cases. Physical usability and accessibility NOT RUN. |
| 3 Flutter foundation | PASS for local analyze and 16 unit/widget tests | Android build and iOS simulator/device qualification tracked in the dated report. |
| 4 API foundation | PASS for local PostgreSQL 17.12 | 59 API/schema tests, including 31 cases on real PostgreSQL, with concurrent requests and migration/transaction rollback. |
| 5 Independent identity | NOT STARTED implementation | [Standards and provider candidate review](../docs/privacy/IDENTITY-REVIEW.md). Qualify a synthetic provider with sealed app redirects and fail-closed API. |
| 6–7 Authenticated Arabic text and durable sync | NOT STARTED | Existing explicit-confirmation API is a component. The client is a synthetic in-memory review app. |
| 8–11 Capture modalities, understanding, objects, retrieval and notifications | NOT STARTED | Qualify the first text slice and progressive sync first. |
| 12–15 Operation, acceptance, beta and release | NOT STARTED | Requires product integration, privacy review, real devices, backup/restore and release authorization. |

## Current evidence and decisions

- [PR #9 responsive and accessibility evidence](REPORTS/ACCESSIBILITY-REVIEW-2026-11-04.md)
- [Reconciliation and qualification report](REPORTS/NATIVE-RECONCILIATION-2026-12-03.md)
- [Product Master v3.0](../docs/product/MADAR_MASTER_v3.0.md)
- [Native architecture](../docs/architecture/NATIVE_ARCHITECTURE_v3.0.md) and [native UX](../docs/ux/NATIVE_UX_v3.0.md)
- [Project governance profile](../governance/PROJECT_PROFILE.md)
- [Reference integrity manifest](../docs/references/SOURCE-MANIFEST.json) and [UX decision log](../docs/ux/DECISION_LOG.md)

Next eligible work is Android/iOS build and real-device qualification and the
foundation draft PR when authorized write access is available. Follow with the
bounded synthetic identity flow. Keep the API closed until identity is qualified.
The initial text slice includes durable local drafts, an account-scoped operation
queue, revision and receipt reconciliation, source retrieval and targeted Undo.

Previous checkpoints and decisions remain in Git history and the dated reports
under this folder. The two original product and UX source files, v2.2 fixtures,
legacy prototype and capture experiment remain regression references. Update
this roadmap from actual evidence.
