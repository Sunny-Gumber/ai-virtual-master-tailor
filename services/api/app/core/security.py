"""Argon2id password hashing, JWT token management, and RBAC permission rules."""

from datetime import UTC, datetime, timedelta
from enum import StrEnum
from typing import Any
from uuid import UUID

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

from app.core.config import get_settings

_password_hasher = PasswordHasher()


class UserRole(StrEnum):
    ADMIN = "admin"
    TAILOR = "tailor"
    BOUTIQUE_STAFF = "boutique_staff"
    LEARNER = "learner"


class SkillLevel(StrEnum):
    COMPLETE_BEGINNER = "complete_beginner"
    BASIC_CUTTING = "basic_cutting"
    BASIC_STITCHING = "basic_stitching"
    EXPERIENCED_TAILOR = "experienced_tailor"


class Permission(StrEnum):
    CUSTOMERS_READ = "customers:read"
    CUSTOMERS_WRITE = "customers:write"
    CUSTOMERS_DELETE = "customers:delete"
    MEASUREMENTS_READ = "measurements:read"
    MEASUREMENTS_WRITE = "measurements:write"
    CUSTOM_FIELDS_WRITE = "custom_fields:write"
    AUDIT_READ_OWN = "audit:read_own"
    AUDIT_READ_ALL = "audit:read_all"
    USERS_MANAGE = "users:manage"


ROLE_PERMISSIONS: dict[UserRole, set[Permission]] = {
    UserRole.ADMIN: set(Permission),
    UserRole.TAILOR: {
        Permission.CUSTOMERS_READ,
        Permission.CUSTOMERS_WRITE,
        Permission.CUSTOMERS_DELETE,
        Permission.MEASUREMENTS_READ,
        Permission.MEASUREMENTS_WRITE,
        Permission.CUSTOM_FIELDS_WRITE,
        Permission.AUDIT_READ_OWN,
    },
    UserRole.BOUTIQUE_STAFF: {
        Permission.CUSTOMERS_READ,
        Permission.CUSTOMERS_WRITE,
        Permission.MEASUREMENTS_READ,
        Permission.MEASUREMENTS_WRITE,
        Permission.AUDIT_READ_OWN,
    },
    UserRole.LEARNER: {
        Permission.CUSTOMERS_READ,
        Permission.CUSTOMERS_WRITE,
        Permission.MEASUREMENTS_READ,
        Permission.MEASUREMENTS_WRITE,
        Permission.CUSTOM_FIELDS_WRITE,
        Permission.AUDIT_READ_OWN,
    },
}


def has_permission(role: str | UserRole, permission: Permission) -> bool:
    try:
        resolved = UserRole(role)
    except ValueError:
        return False
    return permission in ROLE_PERMISSIONS.get(resolved, set())


def hash_password(plain_password: str) -> str:
    return _password_hasher.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    try:
        return _password_hasher.verify(password_hash, plain_password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def create_access_token(user_id: UUID, role: str, email: str) -> str:
    settings = get_settings()
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "sub": str(user_id),
        "role": role,
        "email": email,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=settings.access_token_expire_minutes)).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(user_id: UUID, role: str) -> str:
    settings = get_settings()
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "sub": str(user_id),
        "role": role,
        "type": "refresh",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(days=settings.refresh_token_expire_days)).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_token(token: str, expected_type: str = "access") -> dict[str, Any]:
    settings = get_settings()
    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )
    if payload.get("type") != expected_type:
        raise jwt.InvalidTokenError("Unexpected token type")
    return payload
