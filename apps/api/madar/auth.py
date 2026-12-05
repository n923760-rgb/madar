"""Candidate OAuth introspection boundary. The default application stays closed."""

from dataclasses import dataclass, field
import json
import re
import time
from urllib.parse import quote_plus

from fastapi import HTTPException, Request
import httpx
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from .models import Account, ExternalIdentity


def unauthorized():
    return HTTPException(401, detail={'code': 'authentication_required'},
                         headers={'WWW-Authenticate': 'Bearer'})


def unavailable():
    return HTTPException(503, detail={'code': 'identity_unavailable'})


def valid_identifier(value, maximum):
    return (isinstance(value, str) and bool(value.strip()) and len(value) <= maximum
            and all(ord(char) >= 32 and not 0xD800 <= ord(char) <= 0xDFFF for char in value))


@dataclass(frozen=True)
class IntrospectionConfig:
    issuer: str
    endpoint: str
    audience: str
    native_client_id: str
    resource_client_id: str
    resource_secret: str = field(repr=False)
    required_scope: str = 'madar:access'

    def __post_init__(self):
        for value in (self.issuer, self.endpoint):
            url = httpx.URL(value)
            if url.scheme != 'https' or not url.host or url.userinfo or url.query or url.fragment:
                raise ValueError('Identity URLs must be fixed HTTPS URLs')
        for value in (self.audience, self.native_client_id, self.resource_client_id,
                      self.resource_secret, self.required_scope):
            if not valid_identifier(value, 1024):
                raise ValueError('Invalid identity configuration')
        if len(self.issuer) > 512 or len(self.required_scope.split()) != 1:
            raise ValueError('Invalid identity configuration')


class IntrospectionClient:
    def __init__(self, config: IntrospectionConfig, *, transport=None):
        self.config = config
        self.transport = transport

    def subject(self, token: str) -> str:
        config = self.config
        auth = httpx.BasicAuth(quote_plus(config.resource_client_id),
                               quote_plus(config.resource_secret))
        try:
            with httpx.Client(transport=self.transport, trust_env=False,
                              follow_redirects=False, timeout=5.0) as client:
                with client.stream('POST', config.endpoint, auth=auth,
                                   headers={'Accept-Encoding': 'identity'},
                                   data={'token': token, 'token_type_hint': 'access_token'}) as response:
                    if (response.status_code != 200
                            or response.headers.get('content-encoding', 'identity') != 'identity'):
                        raise unavailable()
                    data = bytearray()
                    for chunk in response.iter_bytes():
                        if len(data) + len(chunk) > 32768:
                            raise unavailable()
                        data.extend(chunk)
                    claims = json.loads(data)
        except (httpx.HTTPError, ValueError, RecursionError):
            raise unavailable() from None

        if not isinstance(claims, dict) or claims.get('active') is not True:
            raise unauthorized()
        audience = claims.get('aud')
        audiences = [audience] if isinstance(audience, str) else audience
        expires = claims.get('exp')
        not_before = claims.get('nbf', 0)
        scope = claims.get('scope')
        subject = claims.get('sub')
        now = time.time()
        token_type = claims.get('token_type')
        if (
            claims.get('iss') != config.issuer
            or claims.get('client_id') != config.native_client_id
            or not isinstance(token_type, str) or token_type.lower() != 'bearer'
        ):
            raise unauthorized()
        if (
            not isinstance(audiences, list)
            or not all(isinstance(item, str) for item in audiences)
            or config.audience not in audiences
            or type(expires) is not int or expires <= now
            or type(not_before) is not int or not_before > now
            or not isinstance(scope, str) or config.required_scope not in scope.split()
            or not valid_identifier(subject, 255) or not subject.isascii()
        ):
            raise unauthorized()
        return subject


class IdentityBoundary:
    def __init__(self, sessions: sessionmaker, verifier: IntrospectionClient):
        self.sessions = sessions
        self.verifier = verifier

    def resolve(self, token: str) -> str:
        subject = self.verifier.subject(token)
        with self.sessions() as db:
            owner = db.scalar(
                select(Account.id)
                .join(ExternalIdentity, ExternalIdentity.account_id == Account.id)
                .where(
                    ExternalIdentity.issuer == self.verifier.config.issuer,
                    ExternalIdentity.subject == subject,
                    ExternalIdentity.active.is_(True),
                    Account.active.is_(True),
                )
            )
        if owner is None:
            raise unauthorized()
        return owner


def principal(request: Request) -> str:
    boundary = request.app.state.identity_boundary
    headers = request.headers.getlist('authorization')
    if boundary is None or len(headers) != 1 or len(headers[0]) > 8199:
        raise unauthorized()
    match = re.fullmatch(r'Bearer ([A-Za-z0-9._~+/-]+=*)', headers[0], re.IGNORECASE)
    if match is None or len(match[1]) > 8192:
        raise unauthorized()
    return boundary.resolve(match[1])
