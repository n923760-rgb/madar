"""Synthetic RFC 7662 provider exercises the real API dependency and SQL links."""

from dataclasses import replace
import time
import gzip
from pathlib import Path
from urllib.parse import parse_qs

from fastapi.testclient import TestClient
import httpx
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from conftest import apply_migration
from madar.api import create_app
from madar.auth import IntrospectionClient, IntrospectionConfig
from madar.models import Account, Base, ExternalIdentity

CONFIG = IntrospectionConfig(
    issuer='https://identity.example.test',
    endpoint='https://identity.example.test/introspect',
    audience='madar-api',
    native_client_id='madar-mobile',
    resource_client_id='madar-server',
    resource_secret='synthetic-test-secret',
)


def claims(subject='subject-alice'):
    return {
        'active': True, 'iss': CONFIG.issuer, 'sub': subject,
        'aud': [CONFIG.audience], 'client_id': CONFIG.native_client_id,
        'token_type': 'Bearer', 'exp': int(time.time()) + 120,
        'scope': CONFIG.required_scope,
    }


@pytest.fixture(params=['sqlite', 'postgresql'])
def identity_app(request, tmp_path):
    if request.param == 'postgresql':
        engine = request.getfixturevalue('migrated_postgres')
    else:
        engine = create_engine(f'sqlite:///{tmp_path / "identity.db"}')

        @event.listens_for(engine, 'connect')
        def foreign_keys(connection, _record):
            connection.execute('PRAGMA foreign_keys=ON')

        Base.metadata.create_all(engine)
    with Session(engine) as db, db.begin():
        db.add_all([Account(id=owner, timezone='Asia/Riyadh', active=owner != 'disabled')
                    for owner in ('alice', 'bob', 'disabled')])
        db.flush()
        db.add_all([
            ExternalIdentity(issuer=CONFIG.issuer, subject='subject-' + owner,
                             account_id=owner, active=True)
            for owner in ('alice', 'bob', 'disabled')
        ])
        db.add(ExternalIdentity(issuer='https://other.example.test', subject='subject-alice',
                                account_id='bob', active=True))

    results = {'alice-token': claims(), 'bob-token': claims('subject-bob')}
    calls = []

    def introspect(request):
        assert str(request.url) == CONFIG.endpoint
        assert request.method == 'POST'
        assert request.headers['authorization'].startswith('Basic ')
        body = parse_qs(request.content.decode())
        assert body['token_type_hint'] == ['access_token']
        token = body['token'][0]
        calls.append(token)
        result = results.get(token, {'active': False})
        if isinstance(result, Exception):
            raise result
        if isinstance(result, httpx.Response):
            return result
        return httpx.Response(200, json=result)

    verifier = IntrospectionClient(CONFIG, transport=httpx.MockTransport(introspect))
    with TestClient(create_app(engine, identity=verifier)) as client:
        yield client, engine, results, calls
    engine.dispose()


def headers(token='alice-token'):
    return {'Authorization': f'Bearer {token}'}


def test_real_dependency_owner_isolation_and_revocation(identity_app):
    client, engine, results, calls = identity_app
    created = client.post('/v1/captures', headers=headers(),
                          json={'key': 'one', 'text': 'موعد تجريبي'})
    assert created.status_code == 200
    url = '/v1/captures/' + created.json()['id']
    assert client.get(url, headers=headers()).status_code == 200
    assert client.get(url, headers=headers('bob-token')).status_code == 404
    results['alice-token']['active'] = False
    assert client.get(url, headers=headers()).status_code == 401
    results['alice-token']['active'] = True
    with Session(engine) as db, db.begin():
        db.get(ExternalIdentity, (CONFIG.issuer, 'subject-alice')).active = False
    assert client.get(url, headers=headers()).status_code == 401
    assert calls == ['alice-token', 'alice-token', 'bob-token', 'alice-token', 'alice-token']


@pytest.mark.parametrize('change', [
    {'active': 'true'}, {'iss': 'https://other.example.test'}, {'aud': ['other-api']},
    {'aud': {'madar-api': True}}, {'client_id': 'other-client'}, {'exp': 1},
    {'exp': True}, {'nbf': 9999999999}, {'scope': 'other:access'},
    {'token_type': 'refresh_token'}, {'token_type': None}, {'sub': 'unknown'},
    {'sub': 'subject-disabled'}, {'sub': 'غير صالح'}, {'sub': 'bad\x00subject'},
])
def test_reject_invalid_identity(identity_app, change):
    client, _, results, _ = identity_app
    results['alice-token'].update(change)
    response = client.get('/v1/records', headers=headers())
    assert response.status_code == 401
    assert response.json() == {'detail': {'code': 'authentication_required'}}


@pytest.mark.parametrize('result', [
    httpx.Response(302, headers={'Location': 'https://other.example.test/'}),
    httpx.Response(429), httpx.Response(503),
    httpx.Response(200, headers={'Content-Encoding': 'gzip'}, content=gzip.compress(b'{}')),
    httpx.Response(200, content=b'not-json'),
    httpx.Response(200, content=b'x' * 32769),
    httpx.ConnectError('synthetic network failure'),
])
def test_provider_failure_has_no_authority(identity_app, result):
    client, _, results, _ = identity_app
    results['alice-token'] = result
    response = client.get('/v1/records', headers=headers())
    assert response.status_code == 503
    assert response.json() == {'detail': {'code': 'identity_unavailable'}}


def test_missing_duplicate_or_untrusted_header(identity_app):
    client, _, _, calls = identity_app
    for supplied in ({'X-Owner': 'alice'}, {'Authorization': 'Basic secret'},
                     [('Authorization', 'Bearer alice-token'), ('Authorization', 'Bearer bob-token')],
                     {'Authorization': 'Bearer ' + 'x' * 8193}):
        assert client.get('/v1/records', headers=supplied).status_code == 401
    assert calls == []


def test_identity_link_is_unique(identity_app):
    _, engine, _, _ = identity_app
    with pytest.raises(IntegrityError):
        with Session(engine) as db, db.begin():
            db.add(ExternalIdentity(issuer=CONFIG.issuer, subject='subject-alice',
                                    account_id='bob', active=True))


def test_insecure_config_rejected():
    for endpoint in ('http://identity.example.test', 'https://user:pass@identity.example.test',
                     'https://identity.example.test/?url=other'):
        with pytest.raises(ValueError):
            replace(CONFIG, endpoint=endpoint)
    assert CONFIG.resource_secret not in repr(CONFIG)


def test_candidate_remains_unready(identity_app):
    client, _, _, _ = identity_app
    assert client.get('/health/live').json()['identity'] == 'candidate_unqualified'
    response = client.get('/health/ready')
    assert response.status_code == 503
    assert response.json()['identity'] == 'candidate_unqualified'


def test_authenticated_arabic_capture_and_undo(identity_app):
    client, _, _, _ = identity_app

    def post(path, body, token='alice-token', status=200):
        response = client.post('/v1/' + path, json=body, headers=headers(token))
        assert response.status_code == status, response.text
        return response.json()

    body = {'key': 'capture', 'text': 'شراء أغراض البيت'}
    capture = post('captures', body)
    assert post('captures', body) == capture
    path = 'captures/' + capture['id']
    clarification = post(path + '/clarifications',
                         {'key': 'clarify', 'text': 'بدون موعد', 'expected_revision': capture['revision']})
    proposal = {'key': 'confirm', 'expected_revision': clarification['revision'],
                'kind': 'task', 'title': 'شراء أغراض البيت'}
    post(path + '/confirm', proposal, token='bob-token', status=404)
    receipt = post(path + '/confirm', proposal)
    assert receipt['status'] == 'committed'
    assert post(path + '/confirm', proposal) == receipt
    record_path = '/v1/records/' + receipt['record_id']
    assert client.get(record_path, headers=headers()).status_code == 200
    assert client.get(record_path, headers=headers('bob-token')).status_code == 404
    reverse_path = 'actions/' + receipt['action_id'] + '/reverse'
    post(reverse_path, {'key': 'undo'}, 'bob-token', 404)
    undone = post(reverse_path, {'key': 'undo'})
    assert not undone['record_active']
    assert post(reverse_path, {'key': 'undo'}) == undone
    assert client.get('/v1/records', headers=headers()).json()['items'] == []
    assert client.get('/v1/' + path, headers=headers()).json()['sources'] == clarification['sources']


def test_external_identity_migration_preserves_accounts(postgres_schema):
    apply_migration(postgres_schema)
    with Session(postgres_schema) as db, db.begin():
        db.add(Account(id='existing', timezone='Asia/Riyadh', active=True))
    migration = Path(__file__).resolve().parents[1] / 'migrations' / '0002_external_identities.sql'
    apply_migration(postgres_schema, migration.read_text())
    with Session(postgres_schema) as db, db.begin():
        assert db.get(Account, 'existing').active
        db.add(ExternalIdentity(issuer=CONFIG.issuer, subject='existing-subject',
                                account_id='existing', active=True))
    with pytest.raises(IntegrityError):
        with Session(postgres_schema) as db, db.begin():
            db.add(ExternalIdentity(issuer=CONFIG.issuer, subject='orphan',
                                    account_id='missing', active=True))
