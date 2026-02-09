import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app import schemas
from app.core.security import (
    create_access_token,
    create_refresh_token,
    verify_password,
    decode_token,
)
from app.crud import create_refresh_token as persist_refresh_token
from app.crud import create_user, revoke_refresh_token
from app.db import get_db
from app.dependencies import rate_limiter
from app.models import RefreshToken, User

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=schemas.UserOut, dependencies=[Depends(rate_limiter(5, 60))])
def register(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = create_user(db, payload.email, payload.full_name, payload.password, role_name="racer")
    return schemas.UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role.name,
        is_verified=user.is_verified,
    )


@router.post("/login", response_model=schemas.TokenPair, dependencies=[Depends(rate_limiter(10, 60))])
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    jti = str(uuid.uuid4())
    persist_refresh_token(db, jti, user)
    access = create_access_token(str(user.id), user.role.name)
    refresh = create_refresh_token(str(user.id), jti)
    return schemas.TokenPair(access_token=access, refresh_token=refresh)


@router.post("/refresh", response_model=schemas.TokenPair, dependencies=[Depends(rate_limiter(10, 60))])
def refresh(token: str, db: Session = Depends(get_db)):
    payload = decode_token(token)
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    jti = payload.get("jti")
    refresh_token = db.query(RefreshToken).filter(RefreshToken.jti == jti).first()
    if not refresh_token or refresh_token.revoked:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token revoked")
    user = refresh_token.user
    revoke_refresh_token(db, refresh_token)
    new_jti = str(uuid.uuid4())
    persist_refresh_token(db, new_jti, user)
    access = create_access_token(str(user.id), user.role.name)
    refresh = create_refresh_token(str(user.id), new_jti)
    return schemas.TokenPair(access_token=access, refresh_token=refresh)


@router.post("/logout")
def logout(token: str, db: Session = Depends(get_db)):
    payload = decode_token(token)
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    jti = payload.get("jti")
    refresh_token = db.query(RefreshToken).filter(RefreshToken.jti == jti).first()
    if refresh_token:
        revoke_refresh_token(db, refresh_token)
    return {"status": "logged_out"}
