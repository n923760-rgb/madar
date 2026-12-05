"""No credential format/provider approved. Production ingress fails closed.
Only tests override this dependency. Do not expose a header-based identity.
"""

from fastapi import HTTPException


def principal() -> str:
    raise HTTPException(401, detail={'code': 'authentication_required'})
