# MADAR API foundation

FastAPI and SQLAlchemy implement versioned text capture, source retrieval,
clarification and explicit user confirmation for tasks, appointments and
reminders. Records and receipts commit transactionally. Targeted Undo retains
source history. Reminder records have no delivery worker. Identity fails closed
until a qualified provider is configured in a subsequent phase.

## Run checks

Use Python 3.12 and a disposable PostgreSQL 17 database called `madar_test`. The
test account must be able to create schemas in that database. Tests apply the
versioned SQL migrations to their own schemas and remove those schemas afterward.

```sh
python -m pip install --require-hashes -r requirements-test.lock
MADAR_TEST_POSTGRES_URL="$MADAR_LOCAL_TEST_DATABASE_URL" python -m pytest -q
```

Use a `postgresql+psycopg://` URL. The same API contract tests also run against
SQLite. An unset test URL explicitly skips the PostgreSQL cases. Legacy tests inject a synthetic principal. Identity tests exercise the actual
HTTP authentication dependency with a synthetic introspection transport.

The development entry point is `uvicorn madar.main:application --factory` with a
configured `MADAR_DATABASE_URL`. Apply `migrations/0001_initial.sql` then `migrations/0002_external_identities.sql`
to a new, disposable PostgreSQL database before testing storage through the app. The
factory neither creates nor migrates tables. `/health/live` checks process
liveness. `/health/ready` reports whether the storage probe can reach the account
table and returns HTTP 503 while identity is unconfigured or the opt-in candidate is unqualified. All capture and
record routes require a server-derived principal.

See the [identity proof report](../../ENGINEERING/REPORTS/IDENTITY-PROOF-2026-12-05.md). No environment variable activates the candidate in the default application.
