"""Signed, opaque session cookie helpers.

The cookie value is a signed token wrapping nothing but a random session id.
There is no plain 'stage' field a player could edit -- server-side state
(see state.py) is the sole source of truth for progression.
"""
import uuid

from itsdangerous import BadSignature, URLSafeSerializer

from . import config

_serializer = URLSafeSerializer(config.APP_SECRET_KEY, salt="ktorm-sla-session")


def new_session_id() -> str:
    return uuid.uuid4().hex


def sign(session_id: str) -> str:
    return _serializer.dumps({"sid": session_id})


def unsign(token: str):
    try:
        data = _serializer.loads(token)
        sid = data.get("sid")
        if isinstance(sid, str) and len(sid) == 32:
            return sid
    except BadSignature:
        pass
    return None
