from datetime import datetime, timezone
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select, func
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, OperationalError
from madar.api import create_app
from madar.auth import principal
from madar.models import Base, Account, Capture, Source, Record, Action, Rule, Occurrence
from madar import service


@pytest.fixture(params=['sqlite', 'postgresql'])
def env(request, tmp_path, monkeypatch):
    monkeypatch.setattr(service, 'now', lambda: datetime(2026, 12, 2, 12, tzinfo=timezone.utc))
    if request.param == 'postgresql':
        eng = request.getfixturevalue('migrated_postgres')
    else:
        eng = create_engine('sqlite:///' + str(tmp_path / 'test.db'), hide_parameters=True)

        @event.listens_for(eng, 'connect')
        def enable_sqlite_foreign_keys(db, _record):
            db.execute('PRAGMA foreign_keys=ON')

        Base.metadata.create_all(eng)
    with Session(eng) as db, db.begin():
        db.add_all(
            [
                Account(id='alice', timezone='Asia/Riyadh', active=True),
                Account(id='bob', timezone='Asia/Riyadh', active=True),
                Account(id='disabled', timezone='Asia/Riyadh', active=False),
            ]
        )
    app = create_app(eng)
    app.dependency_overrides[principal] = lambda: 'alice'
    try:
        with TestClient(app) as c:
            yield c, app, eng
    finally:
        eng.dispose()


def post(c, path, body, status=200):
    r = c.post('/v1/' + path, json=body)
    assert r.status_code == status, r.text
    return r.json()


def ingest(c, key='i', text='شراء أغراض البيت'):
    return post(c, 'captures', {'key': key, 'text': text})


def confirm(c, cap, key='a', status=200, **kw):
    return post(
        c,
        'captures/' + cap['id'] + '/confirm',
        {
            'key': key,
            'expected_revision': cap['revision'],
            'kind': 'task',
            'title': 'شراء أغراض البيت',
            **kw,
        },
        status,
    )


def count(eng, cls):
    with Session(eng) as db:
        return db.scalar(select(func.count()).select_from(cls))


def test_fail_closed(env):
    c, app, e = env
    app.dependency_overrides.clear()
    r = c.post(
        '/v1/captures',
        json={'key': 'i', 'text': 'test'},
        headers={'X-Owner': 'alice', 'Authorization': 'Bearer fake'},
    )
    assert r.status_code == 401
    assert count(e, Capture) == 0


def test_inactive_account(env):
    c, app, e = env
    app.dependency_overrides[principal] = lambda: 'disabled'
    post(c, 'captures', {'key': 'i', 'text': 'test'}, 401)


def test_durable_ingest_retry_conflict(env):
    c, app, e = env
    a = ingest(c)
    assert ingest(c) == a
    post(c, 'captures', {'key': 'i', 'text': 'different'}, 409)
    assert count(e, Capture) == count(e, Source) == 1
    restarted = create_app(e)
    restarted.dependency_overrides[principal] = lambda: 'alice'
    with TestClient(restarted) as fresh:
        assert fresh.get('/v1/captures/' + a['id']).json() == a


def test_cross_owner(env):
    c, app, e = env
    a = ingest(c)
    r = confirm(c, a)
    app.dependency_overrides[principal] = lambda: 'bob'
    assert c.get('/v1/captures/' + a['id']).status_code == 404
    assert c.get('/v1/records/' + r['record_id']).status_code == 404
    assert c.get('/v1/records').json()['items'] == []
    confirm(c, a, status=404)
    post(c, 'actions/' + r['action_id'] + '/reverse', {'key': 'r'}, 404)
    assert ingest(c)['id'] != a['id']


def test_undated_task_no_reminder(env):
    c, _, e = env
    a = ingest(c)
    r = confirm(c, a)
    assert r['status'] == 'committed' and not r['reminder_configured']
    assert count(e, Rule) == count(e, Occurrence) == 0
    record = c.get('/v1/records/' + r['record_id']).json()
    assert record['due_at'] is None and record['day'] is None
    assert confirm(c, a) == r
    confirm(c, a, key='other', status=409)


def test_appointment_all_day(env):
    c, _, e = env
    a = ingest(c)
    r = confirm(c, a, kind='appointment', day='2027-01-01', all_day=True)
    row = c.get('/v1/records/' + r['record_id']).json()
    assert row['day'] == '2027-01-01' and row['due_at'] is None


def test_reminder_undo_and_replay(env):
    c, _, e = env
    a = ingest(c)
    r = confirm(c, a, kind='reminder', day='2027-01-01', clock='09:00')
    assert r['reminder_configured'] and r['delivery'] == 'not_implemented'
    assert confirm(c, a, kind='reminder', day='2027-01-01', clock='09:00') == r
    other = confirm(c, ingest(c, 'second'), key='secondaction')
    rev = post(c, 'actions/' + r['action_id'] + '/reverse', {'key': 'undo'})
    assert not rev['record_active'] and not rev['reminder_configured']
    assert post(c, 'actions/' + r['action_id'] + '/reverse', {'key': 'undo'}) == rev
    post(c, 'actions/' + r['action_id'] + '/reverse', {'key': 'undo2'}, 409)
    assert confirm(c, a, kind='reminder', day='2027-01-01', clock='09:00')['status'] == 'reversed'
    assert [x['id'] for x in c.get('/v1/records').json()['items']] == [other['record_id']]
    assert c.get('/v1/captures/' + a['id']).json()['sources'] == a['sources']
    with Session(e) as db:
        assert db.scalar(select(Occurrence)).status == 'cancelled'


@pytest.mark.parametrize(
    'params',
    [
        {'kind': 'reminder'},
        {'kind': 'appointment', 'day': '2027-01-01'},
        {'day': '2026-02-30'},
        {'clock': '03:00'},
        {'kind': 'reminder', 'day': '2026-01-01', 'clock': '00:00'},
        {'day': '2027-01-01', 'clock': '09:00', 'all_day': True},
        {'day': '0001-01-01', 'clock': '00:00'},
    ],
)
def test_invalid_temporal_no_partial(env, params):
    c, _, e = env
    a = ingest(c)
    confirm(c, a, status=422, **params)
    assert count(e, Record) == count(e, Action) == 0
    assert count(e, Source) == 1


def test_clarification_stale_and_replay(env):
    c, _, e = env
    a = ingest(c)
    path = 'captures/' + a['id'] + '/clarifications'
    p = {'key': 'clarify', 'text': 'غداً', 'expected_revision': 1}
    b = post(c, path, p)
    assert b['revision'] == 2 and len(b['sources']) == 2
    assert post(c, path, p) == b
    post(c, path, {**p, 'expected_revision': 2}, 409)
    confirm(c, a, status=409)
    confirm(c, b)


def test_timezone_change(env):
    c, _, e = env
    a = ingest(c)
    with Session(e) as db, db.begin():
        db.get(Account, 'alice').timezone = 'UTC'
    confirm(c, a, status=409)


def test_injected_owner_and_validation_redacted(env):
    c, _, e = env
    r = post(c, 'captures', {'key': 'i', 'text': 'private-secret', 'owner': 'bob'}, 422)
    assert 'private-secret' not in str(r)
    assert count(e, Capture) == 0


def test_body_limit(env):
    c, _, e = env
    assert c.post('/v1/captures', content='x' * 131073).status_code == 413
    assert count(e, Capture) == 0


def test_action_key_conflict(env):
    c, _, e = env
    a = ingest(c)
    confirm(c, a)
    confirm(c, a, status=409, title='changed')
    confirm(c, ingest(c, 'i2'), status=409)
    assert count(e, Record) == 1


def test_transaction_rollback(env, monkeypatch):
    c, _, e = env
    a = ingest(c)
    original = service.receipt

    def fail(*args):
        raise OperationalError('synthetic', {}, Exception('synthetic'))

    monkeypatch.setattr(service, 'receipt', fail)
    confirm(c, a, status=503, kind='reminder', day='2027-01-01', clock='09:00')
    assert all(count(e, m) == 0 for m in (Record, Action, Rule, Occurrence))
    assert count(e, Source) == 1
    monkeypatch.setattr(service, 'receipt', original)
    confirm(c, a, kind='reminder', day='2027-01-01', clock='09:00')


def test_db_owner_foreign_key(env):
    c, _, e = env
    a = ingest(c)
    with pytest.raises(IntegrityError):
        with Session(e) as db, db.begin():
            db.add(
                Source(id='bad', owner='bob', capture_id=a['id'], key='bad', text='x', revision=2)
            )


def test_dst_ambiguous(env):
    c, _, e = env
    with Session(e) as db, db.begin():
        db.get(Account, 'alice').timezone = 'America/New_York'
    a = ingest(c)
    confirm(c, a, status=422, kind='appointment', day='2027-11-07', clock='01:30')


def test_utc_conversion_and_pagination(env):
    c, _, e = env
    a = confirm(c, ingest(c), kind='reminder', day='2027-01-01', clock='09:00')
    assert c.get('/v1/records/' + a['record_id']).json()['due_at'] == '2027-01-01T06:00:00+00:00'
    b = confirm(c, ingest(c, 'other'), key='other')
    page = c.get('/v1/records?limit=1').json()
    page2 = c.get('/v1/records', params={'limit': 1, 'after': page['next_after']}).json()
    assert {page['items'][0]['id'], page2['items'][0]['id']} == {a['record_id'], b['record_id']}
    assert page2['next_after'] is None


def test_original_source_key_not_clarification(env):
    c, _, e = env
    a = ingest(c)
    post(
        c,
        'captures/' + a['id'] + '/clarifications',
        {'key': 'i', 'text': a['sources'][0]['text'], 'expected_revision': 1},
        409,
    )
    assert count(e, Source) == 1


@pytest.mark.parametrize('invalid', ['contains\x00nul', 'unpaired\ud800surrogate'])
def test_invalid_database_text_returns_redacted_validation_error(env, invalid):
    client, _, engine = env
    import json

    response = client.post(
        '/v1/captures',
        content=json.dumps({'key': 'invalid', 'text': invalid}),
        headers={'Content-Type': 'application/json'},
    )
    assert response.status_code == 422
    assert response.json() == {'detail': {'code': 'invalid_request'}}
    capture = ingest(client)
    response = client.post(
        f"/v1/captures/{capture['id']}/confirm",
        content=json.dumps({'key': 'a', 'expected_revision': 1, 'kind': 'task', 'title': invalid}),
        headers={'Content-Type': 'application/json'},
    )
    assert response.status_code == 422
    assert count(engine, Source) == 1
    assert count(engine, Record) == 0


def test_readiness_requires_identity_even_when_storage_is_reachable(env):
    client, _, _ = env
    response = client.get('/health/ready')
    assert response.status_code == 503
    assert response.json() == {
        'status': 'unready',
        'storage': 'reachable',
        'identity': 'not_configured',
    }


def test_postgres_schema_matches_frozen_migration():
    from sqlalchemy.schema import CreateTable, CreateIndex
    from sqlalchemy.dialects import postgresql
    from pathlib import Path

    d = postgresql.dialect()

    def normalize(value):
        return '\n'.join(line.rstrip() for line in value.strip().splitlines())

    migrations = Path(__file__).resolve().parents[1] / 'migrations'
    sql = normalize('\n'.join(path.read_text() for path in sorted(migrations.glob('*.sql'))))
    for t in Base.metadata.sorted_tables:
        assert normalize(str(CreateTable(t).compile(dialect=d))) + ';' in sql
        for i in t.indexes:
            assert str(CreateIndex(i).compile(dialect=d)).strip() + ';' in sql
    assert 'CREATE UNIQUE INDEX uq_actions_one_create' in sql
