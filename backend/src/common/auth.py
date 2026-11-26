import os
import jwt

from src.common.responses import error

SUPABASE_URL = os.environ["SUPABASE_URL"]
ALLOWED_EMAIL_DOMAIN = os.environ["ALLOWED_EMAIL_DOMAIN"]

jwks_client = jwt.PyJWKClient(f"{SUPABASE_URL}/auth/v1/.well-known/jwks.json")


def authenticate(event):
    headers = event.get("headers")
    auth = headers.get("authorization")
    if auth is None or not auth.startswith("Bearer "):
        return None, error("Missing or invalid Authorization header", 401)
    token = auth[7:]

    try:
        signing_key = jwks_client.get_signing_key_from_jwt(token)
        claims = jwt.decode(
            token,
            signing_key.key,
            algorithms=["ES256"],
            audience="authenticated",
            issuer=f"{SUPABASE_URL}/auth/v1",
        )
    except jwt.PyJWTError:
        return None, error("Invalid or expired token", 401)

    email = claims.get("email", "")
    email = email.lower()
    if not email.endswith("@" + ALLOWED_EMAIL_DOMAIN):
        return None, error("Access denied", 403)
    return claims, None