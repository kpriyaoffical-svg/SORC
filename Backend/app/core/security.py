
"""
SOGR - Security Module
Handles password hashing and JWT authentication.
"""

from datetime import datetime, timedelta, timezone

import jwt

from jwt.exceptions import InvalidTokenError

from pwdlib import PasswordHash

from app.core.config import settings


# --------------------------------------------------
# 1. PASSWORD HASHING CONFIGURATION
# --------------------------------------------------

password_hash = PasswordHash.recommended()


# --------------------------------------------------
# 2. HASH PASSWORD
# --------------------------------------------------

def get_password_hash(password: str) -> str:

    return password_hash.hash(password)


# --------------------------------------------------
# 3. VERIFY PASSWORD
# --------------------------------------------------

def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    return password_hash.verify(
        plain_password,
        hashed_password
    )


# --------------------------------------------------
# 4. CREATE JWT ACCESS TOKEN
# --------------------------------------------------

def create_access_token(
    data: dict,
    expires_delta: timedelta | None = None
) -> str:

    to_encode = data.copy()

    if expires_delta is None:
        expires_delta = timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    expire = datetime.now(timezone.utc) + expires_delta

    to_encode.update({
        "exp": expire,
        "iat": datetime.now(timezone.utc)
    })

    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    return encoded_jwt


# --------------------------------------------------
# 5. VERIFY AND DECODE JWT TOKEN
# --------------------------------------------------

def decode_access_token(token: str):
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload

    except jwt.ExpiredSignatureError:
        print("JWT ERROR: Token has expired.")
        return None

    except jwt.InvalidSignatureError:
        print("JWT ERROR: Invalid token signature. Check SECRET_KEY.")
        return None

    except jwt.InvalidTokenError as error:
        print(f"JWT ERROR: {error}")
        return None