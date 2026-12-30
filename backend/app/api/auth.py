from datetime import datetime

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models.auth import User
from app.services.auth_service import (
    create_access_session,
    get_current_user,
    hash_password,
    revoke_access,
    verify_password,
    ACCESS_COOKIE_NAME,
)
from app.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


def _session_response(response: Response, user: User, token: str, expires_at):
    max_age = max(0, int((expires_at - datetime.utcnow()).total_seconds()))
    response.set_cookie(
        key=ACCESS_COOKIE_NAME,
        value=token,
        httponly=True,
        secure=settings.environment.lower() in {"production", "prod"},
        samesite="lax",
        max_age=max_age,
        path="/",
    )
    return {
        "expires_at": expires_at,
        "user": {"id": user.id, "name": user.name, "email": user.email},
    }


@router.post("/register")
def register(
    payload: RegisterRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    email = str(payload.email).lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    try:
        password_hash = hash_password(payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    user = User(name=payload.name.strip() or "InsightForge User", email=email, password_hash=password_hash)
    try:
        db.add(user)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists.",
        )
    db.refresh(user)
    token, expires_at = create_access_session(db, user)
    return _session_response(response, user, token, expires_at)


@router.post("/login")
def login(
    payload: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    user = db.scalar(select(User).where(User.email == str(payload.email).lower()))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    token, expires_at = create_access_session(db, user)
    return _session_response(response, user, token, expires_at)


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return {"id": user.id, "name": user.name, "email": user.email}


@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    token = ""
    if authorization:
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer":
            token = ""
    if not token:
        token = request.cookies.get(ACCESS_COOKIE_NAME, "")
    if token:
        revoke_access(db, token)
    response.delete_cookie(
        key=ACCESS_COOKIE_NAME,
        path="/",
        secure=settings.environment.lower() in {"production", "prod"},
        httponly=True,
        samesite="lax",
    )
    return {"status": "logged_out"}
