"""Authentication, registration, token refresh, and profile routes."""

from uuid import UUID

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.audit import record_audit_event
from app.core.database import get_db
from app.core.rate_limit import enforce_auth_rate_limit
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.schemas.auth import (
    AuthTokenResponse,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    UserProfileUpdate,
    UserResponse,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> AuthTokenResponse:
    enforce_auth_rate_limit(request, "register")
    existing = db.scalar(select(User).where(User.email == payload.email))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        role=payload.role,
        skill_level=payload.skill_level.value,
        preferred_unit=payload.preferred_unit,
        preferred_language=payload.preferred_language,
        business_name=payload.business_name.strip() if payload.business_name else None,
    )
    db.add(user)
    db.flush()

    record_audit_event(
        db,
        action="auth.register",
        resource_type="user",
        resource_id=user.id,
        user_id=user.id,
        request=request,
        metadata={"role": user.role, "skill_level": user.skill_level},
    )
    db.commit()
    db.refresh(user)

    return AuthTokenResponse(
        access_token=create_access_token(user.id, user.role, user.email),
        refresh_token=create_refresh_token(user.id, user.role),
        user=UserResponse.model_validate(user),
    )


@router.post("/login", response_model=AuthTokenResponse)
def login(
    payload: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> AuthTokenResponse:
    enforce_auth_rate_limit(request, "login")
    user = db.scalar(select(User).where(User.email == payload.email))
    if user is None or not verify_password(payload.password, user.password_hash):
        record_audit_event(
            db,
            action="auth.login_failed",
            resource_type="user",
            resource_id=user.id if user else None,
            user_id=user.id if user else None,
            request=request,
            metadata={"email": payload.email},
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account has been deactivated.",
        )

    record_audit_event(
        db,
        action="auth.login",
        resource_type="user",
        resource_id=user.id,
        user_id=user.id,
        request=request,
    )
    db.commit()

    return AuthTokenResponse(
        access_token=create_access_token(user.id, user.role, user.email),
        refresh_token=create_refresh_token(user.id, user.role),
        user=UserResponse.model_validate(user),
    )


@router.post("/refresh", response_model=AuthTokenResponse)
def refresh_tokens(
    payload: RefreshRequest,
    db: Session = Depends(get_db),
) -> AuthTokenResponse:
    try:
        decoded = decode_token(payload.refresh_token, expected_type="refresh")
        user_id = UUID(decoded["sub"])
    except (jwt.PyJWTError, ValueError, KeyError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token.",
        ) from None

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive.",
        )

    return AuthTokenResponse(
        access_token=create_access_token(user.id, user.role, user.email),
        refresh_token=create_refresh_token(user.id, user.role),
        user=UserResponse.model_validate(user),
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse.model_validate(current_user)


@router.patch("/me", response_model=UserResponse)
def update_me(
    payload: UserProfileUpdate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    changes: dict[str, object] = {}
    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
        changes["full_name"] = current_user.full_name
    if payload.skill_level is not None:
        current_user.skill_level = payload.skill_level.value
        changes["skill_level"] = current_user.skill_level
    if payload.preferred_unit is not None:
        current_user.preferred_unit = payload.preferred_unit
        changes["preferred_unit"] = current_user.preferred_unit
    if payload.preferred_language is not None:
        current_user.preferred_language = payload.preferred_language
        changes["preferred_language"] = current_user.preferred_language
    if payload.business_name is not None:
        current_user.business_name = payload.business_name.strip() or None
        changes["business_name"] = current_user.business_name

    record_audit_event(
        db,
        action="user.profile_updated",
        resource_type="user",
        resource_id=current_user.id,
        user_id=current_user.id,
        request=request,
        metadata={"changed_fields": sorted(changes.keys())},
    )
    db.commit()
    db.refresh(current_user)
    return UserResponse.model_validate(current_user)
