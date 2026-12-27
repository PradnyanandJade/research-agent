from typing import Any

import jwt
from jwt import PyJWKClient
from jwt.exceptions import PyJWKClientConnectionError, PyJWTError

from app.core.config import settings


class InvalidAccessToken(Exception):
    pass


class KeycloakUnavailable(Exception):
    pass


_jwks_client = PyJWKClient(settings.keycloak_jwks_url, timeout=5)


def decode_access_token(token: str) -> dict[str, Any]:
    try:
        signing_key = _jwks_client.get_signing_key_from_jwt(token)
        claims = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            audience=settings.KEYCLOAK_AUDIENCE,
            issuer=settings.keycloak_issuer_url,
            options={"require": ["exp", "iss", "sub", "aud"]},
        )
    except PyJWKClientConnectionError as exc:
        raise KeycloakUnavailable from exc
    except PyJWTError as exc:
        raise InvalidAccessToken from exc

    if not isinstance(claims.get("sub"), str) or not claims["sub"]:
        raise InvalidAccessToken
    return claims
