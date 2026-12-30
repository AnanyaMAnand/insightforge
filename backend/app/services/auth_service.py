from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import datetime, timedelta

from fastapi import Cookie, Depends, Header, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.auth import AccessSession, User


PBKDF2_ITERATIONS = 600_000
LEGACY_PBKDF2_ITERATIONS = 200_000
ACCESS_COOKIE_NAME = "insightforge_session"


def hash_password(password: str) -> str:
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters.")
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        parts = encoded.split("$")
        if len(parts) == 3:
            algorithm, salt, digest = parts
            iterations = LEGACY_PBKDF2_ITERATIONS
        elif len(parts) == 4:
            algorithm, rounds, salt, digest = parts
            iterations = int(rounds)
        else:
            return False
        if algorithm != "pbkdf2_sha256":
            return False
        if iterations < LEGACY_PBKDF2_ITERATIONS or iterations > 2_000_000:
            return False
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), iterations).hex()
        return hmac.compare_digest(actual, digest)
    except (TypeError, ValueError):
        return False


def create_access_session(db: Session, user: User) -> tuple[str, datetime]:
    now = datetime.utcnow()
    db.execute(
        delete(AccessSession).where(
            (AccessSession.revoked == True) | (AccessSession.expires_at <= now)  # noqa: E712
        )
    )
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    expires_at = now + timedelta(hours=12)
    db.add(AccessSession(user_id=user.id, token_hash=token_hash, expires_at=expires_at))
    db.commit()
    return token, expires_at


def revoke_access(db: Session, token: str) -> None:
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    session = db.scalar(select(AccessSession).where(AccessSession.token_hash == token_hash))
    if session:
        session.revoked = True
        db.commit()


def get_optional_user(
    authorization: str | None = Header(default=None),
    session_cookie: str | None = Cookie(default=None, alias=ACCESS_COOKIE_NAME),
    db: Session = Depends(get_db),
) -> User | None:
    if not authorization and not session_cookie:
        return None
    if authorization:
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer" or not token:
            return None
    else:
        token = session_cookie or ""
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    session = db.scalar(
        select(AccessSession).where(
            AccessSession.token_hash == token_hash,
            AccessSession.revoked == False,  # noqa: E712
        )
    )
    if not session or session.expires_at <= datetime.utcnow():
        return None
    user = db.get(User, session.user_id)
    if not user or not user.is_active:
        return None
    return user


def get_current_user(user: User | None = Depends(get_optional_user)) -> User:
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication required.")
    return user


def get_owned_dataset(
    db: Session,
    dataset_id: str,
    user: User | None,
):
    """Resolve a dataset only when the authenticated user owns it."""
    from app.models.dataset import Dataset

    dataset = db.get(Dataset, dataset_id)
    if dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    if user is None or dataset.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    return dataset
