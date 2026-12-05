import os
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

INITIAL_MIGRATION = (
    Path(__file__).resolve().parents[1] / 'migrations' / '0001_initial.sql'
).read_text()


@pytest.fixture
def postgres_schema():
    raw_url = os.environ.get('MADAR_TEST_POSTGRES_URL')
    if not raw_url:
        pytest.skip('MADAR_TEST_POSTGRES_URL is required for actual PostgreSQL tests')
    url = make_url(raw_url)
    if url.drivername != 'postgresql+psycopg' or url.database != 'madar_test':
        pytest.fail('Use a disposable madar_test PostgreSQL database with psycopg')

    schema = f'madar_test_{uuid4().hex}'
    admin = create_engine(url, hide_parameters=True)
    with admin.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA {schema}'))
    engine = create_engine(
        url,
        connect_args={'options': f'-c search_path={schema}'},
        hide_parameters=True,
    )
    try:
        yield engine
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(text(f'DROP SCHEMA {schema} CASCADE'))
        admin.dispose()


def apply_migration(engine, migration=INITIAL_MIGRATION):
    with engine.connect().execution_options(isolation_level='AUTOCOMMIT') as connection:
        connection.exec_driver_sql(migration)


@pytest.fixture
def migrated_postgres(postgres_schema):
    apply_migration(postgres_schema)
    migration = Path(__file__).resolve().parents[1] / 'migrations' / '0002_external_identities.sql'
    apply_migration(postgres_schema, migration.read_text())
    return postgres_schema
