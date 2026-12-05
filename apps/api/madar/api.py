"""Review candidate API. No live identity provider and no anonymous writes."""

from typing import Annotated
from fastapi import FastAPI, Depends, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker
from .auth import principal, IdentityBoundary, IntrospectionClient
from .contracts import Ingest, Clarify, Confirm, Reverse
from .models import Account, Capture, Record
from . import service as s


class BodyLimit:
    """Bound buffered request bodies before JSON parsing, even without Content-Length."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http' or scope['method'] not in ('POST', 'PUT', 'PATCH'):
            return await self.app(scope, receive, send)
        buf = bytearray()
        while True:
            m = await receive()
            if m['type'] == 'http.disconnect':
                return
            chunk = m.get('body', b'')
            if len(buf) + len(chunk) > 131072:
                return await JSONResponse({'detail': {'code': 'body_too_large'}}, 413)(
                    scope, receive, send
                )
            buf.extend(chunk)
            if not m.get('more_body'):
                break
        delivered = False

        async def replay():
            nonlocal delivered
            if delivered:
                return await receive()
            delivered = True
            return {'type': 'http.request', 'body': bytes(buf), 'more_body': False}

        return await self.app(scope, replay, send)


def create_app(engine, *, identity: IntrospectionClient | None = None):
    factory = sessionmaker(engine, expire_on_commit=False)
    app = FastAPI(
        title='MADAR backend review candidate',
        version='0.1.0',
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    app.state.identity_boundary = IdentityBoundary(factory, identity) if identity else None
    identity_status = 'candidate_unqualified' if identity is not None else 'not_configured'
    app.add_middleware(BodyLimit)

    def session():
        with factory() as db:
            yield db

    DB = Annotated[Session, Depends(session)]
    Owner = Annotated[str, Depends(principal)]

    @app.exception_handler(s.Failure)
    async def fail(request: Request, exc: s.Failure):
        return JSONResponse({'detail': {'code': exc.code}}, exc.status)

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, exc: RequestValidationError):
        return JSONResponse({'detail': {'code': 'invalid_request'}}, 422)

    @app.exception_handler(SQLAlchemyError)
    async def db_error(request: Request, exc: SQLAlchemyError):
        return JSONResponse({'detail': {'code': 'storage_unavailable_retry_same_key'}}, 503)

    @app.get('/health/live')
    def live():
        return {'status': 'alive', 'identity': identity_status, 'delivery': 'not_implemented'}

    @app.get('/health/ready')
    def ready(db: DB):
        try:
            db.execute(select(Account.id).limit(0))
        except SQLAlchemyError:
            return JSONResponse({'status': 'unready', 'storage': 'unavailable'}, status_code=503)
        return JSONResponse(
            {'status': 'unready', 'storage': 'reachable', 'identity': identity_status},
            status_code=503,
        )

    @app.post('/v1/captures')
    def ingest(p: Ingest, owner: Owner, db: DB):
        with db.begin():
            result = s.ingest(db, owner, p)
        return result

    @app.get('/v1/captures/{cid}')
    def get_capture(cid: str, owner: Owner, db: DB):
        with db.begin():
            # Serialize snapshot reads against per-owner writes until a dedicated snapshot design exists.
            s.account(db, owner, True)
            return s.capture_view(db, s.owned(db, Capture, owner, cid))

    @app.post('/v1/captures/{cid}/clarifications')
    def clarify(cid: str, p: Clarify, owner: Owner, db: DB):
        with db.begin():
            result = s.clarify(db, owner, cid, p)
        return result

    @app.post('/v1/captures/{cid}/confirm')
    def confirm(cid: str, p: Confirm, owner: Owner, db: DB):
        with db.begin():
            result = s.confirm(db, owner, cid, p)
        return result

    @app.post('/v1/actions/{aid}/reverse')
    def reverse(aid: str, p: Reverse, owner: Owner, db: DB):
        with db.begin():
            result = s.reverse(db, owner, aid, p)
        return result

    @app.get('/v1/records')
    def records(
        owner: Owner,
        db: DB,
        after: Annotated[str, Query(max_length=36)] = '',
        limit: Annotated[int, Query(ge=1, le=100)] = 50,
    ):
        with db.begin():
            s.account(db, owner)
            rows = db.scalars(
                select(Record)
                .where(Record.owner == owner, Record.active.is_(True), Record.id > after)
                .order_by(Record.id)
                .limit(limit + 1)
            ).all()
            return {
                'items': [s.record_view(r) for r in rows[:limit]],
                'next_after': rows[limit - 1].id if len(rows) > limit else None,
            }

    @app.get('/v1/records/{rid}')
    def record(rid: str, owner: Owner, db: DB):
        with db.begin():
            s.account(db, owner)
            return s.record_view(s.owned(db, Record, owner, rid))

    return app
