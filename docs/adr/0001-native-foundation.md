# ADR 0001 · Independent mobile foundation

Accepted by the owner on 2026-12-02. The implementation branch retains the
public repository's history and the original product and UX references.

Use Flutter for native iOS and Android, FastAPI and PostgreSQL for the modular
monolith, and local-first drafts with progressive synchronization. Preserve the
central circle, hold/release and configurable physical shortcuts. Keep Telegram
optional through a later adapter. The API owns committed state and validates
actions. The client owns local drafts and treats a server receipt as authoritative.

Maintain the earlier browser prototype and v2.2 evaluation fixtures as regression
references. Keep draft PR #9 available for review and use its measured layout
and focus behavior as inputs for the native qualification.
