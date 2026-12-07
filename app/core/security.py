from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError
from passlib.hash import pbkdf2_sha256

from app.config import settings


password_hasher = pbkdf2_sha256.using(rounds=600_000)


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return password_hasher.verify(password, password_hash)
    except (ValueError, TypeError):
        return False


def create_access_token(data: dict, expires_delta: int = None):

    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.JWT_EXPIRE_MINUTES if expires_delta is None else expires_delta
    )

    to_encode.update({"exp": expire, "type": "access"})

    token = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

    return token


def verify_token(token: str):

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={"require_exp": True, "require_sub": True},
        )

        if payload.get("type") != "access":
            return None
        return payload

    except JWTError:
        return None
