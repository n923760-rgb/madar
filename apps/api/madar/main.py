"""Explicit PostgreSQL config only. No SQLite fallback, no auto-migrations."""

import os
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError
from .api import create_app


def application():
    raw = os.environ.get('MADAR_DATABASE_URL')
    if not raw:
        raise RuntimeError('MADAR_DATABASE_URL is required')
    try:
        url = make_url(raw)
    except (ArgumentError, TypeError, ValueError):
        raise RuntimeError('Invalid MADAR_DATABASE_URL') from None
    if url.drivername != 'postgresql+psycopg':
        raise RuntimeError('MADAR_DATABASE_URL must use postgresql+psycopg')
    return create_app(create_engine(url, pool_pre_ping=True, hide_parameters=True))
