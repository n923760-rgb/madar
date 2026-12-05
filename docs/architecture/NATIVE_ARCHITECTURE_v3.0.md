# Native architecture v3.0

Approved platform direction: Flutter, FastAPI, PostgreSQL, local work + progressive sync, same monorepo. The foundation implementations live under `apps/mobile` and `apps/api`. See the Master Roadmap for qualification status. Future service design below remains proposed.

## Repository boundaries

- `apps/mobile/`: Flutter client. Organize `lib/app`, `lib/core`, `lib/design_system`, `lib/features/{auth,home,capture,inbox,things,calendar,ask,settings,sync}` as features are implemented, not empty folders. Separate presentation, application state, domain models and data adapters where useful; no duplicated business validation authority.
- `apps/api/`: FastAPI service. Create modules incrementally: auth, capture, understanding, actions, objects, tasks/appointments, reminders, documents, subscriptions, search, AI adapter, storage, notifications, audit. Shared transaction/session and configuration; no route-to-database shortcuts bypassing actions.
- `packages/contracts/`: future versioned JSON schema/OpenAPI and generated typed client where useful. Existing v2.2 proposal schema stays canonical until a tested migration; avoid duplicate hand-edited contracts.
- `infra/`: future reviewed Docker, migrations, deployment, monitoring and backup configuration; separate environment secrets. No infrastructure provisioned here.
- `tests/`: cross-layer integration/security/e2e as needed; unit tests alongside owning component. Preserve existing prototype and Python experiment checks.
- `docs/`, `experiments/`, `ENGINEERING/`: existing locations retained. Single roadmap; dated evidence/reports only.

## State ownership and proposed API

Client owns transient capture UI and durable local draft/outbox. Server owns identity, source receipt, proposal revision, execution receipt, domain projection and sync cursor. Provider output is data. The API foundation has capture ingest/read, explicit confirmation, clarification, targeted reversal and record reads. The proposal and sync endpoints remain planned. Candidate API surface: `/v1/captures` POST with stable key; `/v1/captures/{id}` GET; clarification POST; proposals read and execute by ID and expected revision; `/v1/actions/{id}/reverse`; `/v1/sync/changes?cursor=...`; authorized queries. No owner supplied by client. Stable structured error codes for retry, conflict, unauthorized, not-found and invalid input. Source/command fingerprint distinguishes identical retry from changed payload; authorization always rechecked. Use separate idempotency key for reversal and execution. Version OpenAPI before client generation.

## Database and action boundary

Model internal accounts, sessions/identity links as appropriate, captures, sources, proposals/context revisions, action ledger, record projections, objects/links, reminder rules/occurrences, delivery outbox, device registrations and sync change log. Use owner-inclusive foreign keys/unique constraints where applicable, explicit UTC instants + original timezone/date semantics. Migrations reviewed and tested; no production DB initialized. The foundation locks the account row before owner-scoped capture writes. Any future finer-grained design must use a stable lock order; check owner, context and revision, ledger and invariant inside transaction. Persist projections, receipt, audit/change events and outbox atomically. Keep slow inference and external send outside locks; late results rejected on revision mismatch. Undo is explicit and reverses eligible effects only; downstream conflicts require review. Outbox dispatch at-least-once; do not claim exactly-once external delivery. SQLite candidate for local storage; verify encryption/backup policy and data migration before selection.

## Boundary replacement

Old Telegram-specific ingress/auth/delivery clauses in v2.1/v2.2 are historical platform design only. Replace with native session verification, stable client operation keys, OS capture/share and device notification adapters. Existing capture core and proposal gate demonstrate rules, not authentication or persistence. Reuse tests and reviewed invariants; do not copy in-memory state as production database. Native share extensions/intents need size limits, handoff validation, lifecycle/permission checks and an app-group or platform-appropriate protected transfer mechanism. Add only after text slice.

## Next decisions (not approved technical selections)

Select supported OS/device matrix (including Huawei/non-GMS), Flutter/Dart/Python/PostgreSQL versions, identity provider and authentication flow, local database/storage encryption, API conventions, CI runner/toolchain pins, provider data policy, notification strategy, capacity/backup plan, app identifiers/signing. No purchase, secret creation, store registration, provider call or deploy authorized here. iOS build/signing/device qualification requires suitable macOS/Xcode and credentials; do not claim Linux-only evidence qualifies iOS. Development tools and packages must be version pinned and reviewed.

## First vertical slice acceptance

1. Native client signs in using approved identity and obtains a server-authorized account. Invalid, expired, revoked and wrong-audience tokens rejected; cross-owner reads/writes denied.
2. Text draft survives app restart; stable operation key syncs once; server commits source before receipt. No fake success on lost response.
3. Deterministic structured fixture exercises task, appointment, reminder, clarification, duplicate retry, read and targeted Undo with PostgreSQL transactions. Real AI is independently gated on held-out Arabic evaluation; fixture pass not provider pass.
4. Two devices, simultaneous retries/proposals, stale results, rollback and reversal contention preserve invariants. Pending delivery never implies delivery.
5. Android/iOS real-device UI, keyboard, interruption, RTL, text scaling, screen reader and privacy test evidence; no release until authorized.
