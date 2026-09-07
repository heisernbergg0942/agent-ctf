"""WebAuthn server wiring around python-fido2's Fido2Server.

Crypto/protocol verification (credential id, challenge, origin, RP ID,
authenticator data, signature) is delegated entirely to python-fido2, which
does it correctly. The intentional flaw lives one layer up, in routes.py:
after a genuine signature verification succeeds, the app trusts the
client-submitted `userHandle` to decide *whose* session it is, instead of
looking up the owner actually bound to the verified credential.
"""
from fido2.server import Fido2Server
from fido2.webauthn import (
    AttestationConveyancePreference,
    AuthenticationResponse,
    PublicKeyCredentialParameters,
    PublicKeyCredentialRpEntity,
    PublicKeyCredentialType,
    PublicKeyCredentialUserEntity,
    RegistrationResponse,
    ResidentKeyRequirement,
    UserVerificationRequirement,
)
from fido2.cose import ES256

from . import config

rp = PublicKeyCredentialRpEntity(id=config.RP_ID, name=config.RP_NAME)
server = Fido2Server(rp, attestation=AttestationConveyancePreference.NONE)
# Restrict registration to ES256 only, per the challenge spec.
server.allowed_algorithms = [
    PublicKeyCredentialParameters(type=PublicKeyCredentialType.PUBLIC_KEY, alg=ES256.ALGORITHM)
]


def build_user_entity(username: str) -> PublicKeyCredentialUserEntity:
    handle = config.webauthn_user_handle(username)
    return PublicKeyCredentialUserEntity(id=handle, name=username, display_name=username)


def register_begin(username: str, existing_descriptors):
    user = build_user_entity(username)
    options, state = server.register_begin(
        user=user,
        credentials=existing_descriptors,
        resident_key_requirement=ResidentKeyRequirement.PREFERRED,
        user_verification=UserVerificationRequirement.PREFERRED,
    )
    return options, state


def register_complete(state, response_dict):
    response = RegistrationResponse.from_dict(response_dict)
    return server.register_complete(state, response)


def authenticate_begin(descriptors):
    options, state = server.authenticate_begin(
        credentials=descriptors,
        user_verification=UserVerificationRequirement.PREFERRED,
    )
    return options, state


def authenticate_complete(state, attested_credentials, response_dict):
    response = AuthenticationResponse.from_dict(response_dict)
    matched = server.authenticate_complete(state, attested_credentials, response)
    return matched, response
