from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import inspect
from sqlalchemy.exc import ProgrammingError
from sqlalchemy.orm import Session

from madar.api import create_app
from madar.auth import principal
from madar.models import Account, Action, Capture, Record, Source

from conftest import INITIAL_MIGRATION, apply_migration
from test_api import confirm, count, ingest, post


@pytest.fixture
def postgres_api(migrated_postgres):
    engine = migrated_postgres
    with Session(engine) as db, db.begin():
        db.add(Account(id='alice', timezone='Asia/Riyadh', active=True))
    app = create_app(engine)
    app.dependency_overrides[principal] = lambda: 'alice'
    return app, engine


def race(app, left, right):
    barrier = Barrier(2, timeout=5)

    def run(operation):
        with TestClient(app) as client:
            barrier.wait()
            return operation(client)

    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(run, left)
        second = executor.submit(run, right)
        return first.result(), second.result()


def test_initial_migration_is_atomic_and_recoverable(postgres_schema):
    broken = INITIAL_MIGRATION.replace('COMMIT;', 'SELECT missing_column;\nCOMMIT;')
    with pytest.raises(ProgrammingError):
        apply_migration(postgres_schema, broken)
    assert inspect(postgres_schema).get_table_names() == []
    apply_migration(postgres_schema)
    assert set(inspect(postgres_schema).get_table_names()) == {
        'accounts',
        'captures',
        'sources',
        'actions',
        'records',
        'reminder_rules',
        'reminder_occurrences',
    }


def test_concurrent_ingest_retries_share_durable_source(postgres_api):
    app, engine = postgres_api
    first, second = race(app, ingest, ingest)
    assert first == second
    assert count(engine, Capture) == count(engine, Source) == 1
    engine.dispose()
    restarted = create_app(engine)
    restarted.dependency_overrides[principal] = lambda: 'alice'
    with TestClient(restarted) as client:
        assert ingest(client) == first


def test_concurrent_confirms_resolve_to_one_record(postgres_api):
    app, engine = postgres_api
    with TestClient(app) as client:
        capture = ingest(client)
    first, second = race(app, lambda c: confirm(c, capture), lambda c: confirm(c, capture))
    assert first == second
    assert count(engine, Action) == count(engine, Record) == 1


def test_concurrent_distinct_confirmations_and_reversals_keep_one_effect(postgres_api):
    app, engine = postgres_api
    with TestClient(app) as client:
        capture = ingest(client)
    confirm_path = f"/v1/captures/{capture['id']}/confirm"

    def save(client, key):
        return client.post(
            confirm_path,
            json={'key': key, 'expected_revision': 1, 'kind': 'task', 'title': 'مهمة تجريبية'},
        )

    a, b = race(app, lambda c: save(c, 'a'), lambda c: save(c, 'b'))
    assert sorted((a.status_code, b.status_code)) == [200, 409]
    receipt = next(response.json() for response in (a, b) if response.status_code == 200)
    path = f"actions/{receipt['action_id']}/reverse"

    def reverse(client, key):
        return client.post(f'/v1/{path}', json={'key': key})

    a, b = race(app, lambda c: reverse(c, 'undo-a'), lambda c: reverse(c, 'undo-b'))
    assert sorted((a.status_code, b.status_code)) == [200, 409]
    winning_key = 'undo-a' if a.status_code == 200 else 'undo-b'
    with TestClient(app) as client:
        result = post(client, path, {'key': winning_key})
        assert result['record_active'] is False
        assert client.get('/v1/records').json()['items'] == []
        assert client.get(f"/v1/captures/{capture['id']}").json()['sources'] == capture['sources']
    assert count(engine, Action) == 2
    assert count(engine, Record) == 1
