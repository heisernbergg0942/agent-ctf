"""In-memory, server-side session and credential state.

Nothing about challenge progression ever lives in the cookie itself -- the
cookie only carries a signed, opaque session id (see security.py). All stage
transitions, WebAuthn challenges, and credential bindings are tracked here,
keyed by that id, so a player editing the cookie has nothing to edit.
"""
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Dict, Optional

from . import config


@dataclass
class SessionState:
    session_id: str
    stage: int = config.STAGE_START
    username: Optional[str] = None
    created_at: float = field(default_factory=time.time)

    # Stage 2 bookkeeping
    totp_attempts: int = 0

    # Stage 3 (WebAuthn) bookkeeping -- one-time, session-bound challenges
    webauthn_reg_state: Optional[Any] = None
    webauthn_auth_state: Optional[Any] = None

    def invalidate(self) -> None:
        """Wipe progress back to the start. Used as the automation-detection
        penalty (see botcheck.py) -- deliberately soft, not a hard block."""
        self.stage = config.STAGE_START
        self.username = None
        self.totp_attempts = 0
        self.webauthn_reg_state = None
        self.webauthn_auth_state = None


@dataclass
class Credential:
    attested: Any  # fido2.webauthn.AttestedCredentialData
    sign_count: int
    owner_username: str
    owner_handle: bytes
    nickname: str

    @property
    def credential_id(self) -> bytes:
        return self.attested.credential_id


class Store:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._sessions: Dict[str, SessionState] = {}
        # Credential id (bytes) -> Credential. Global, since WebAuthn
        # credential ids are looked up independently of any one session.
        self._credentials: Dict[bytes, Credential] = {}

    # -- sessions ------------------------------------------------------
    def get_or_create(self, session_id: str) -> SessionState:
        with self._lock:
            state = self._sessions.get(session_id)
            if state is None:
                state = SessionState(session_id=session_id)
                self._sessions[session_id] = state
            return state

    # -- credentials -----------------------------------------------------
    def add_credential(self, cred: Credential) -> None:
        with self._lock:
            self._credentials[cred.credential_id] = cred

    def get_credential(self, credential_id: bytes) -> Optional[Credential]:
        with self._lock:
            return self._credentials.get(credential_id)

    def credentials_for(self, username: str):
        with self._lock:
            return [c for c in self._credentials.values() if c.owner_username == username]

    def all_credentials(self):
        with self._lock:
            return list(self._credentials.values())


store = Store()
