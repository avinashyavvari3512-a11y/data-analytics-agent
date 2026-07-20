"""Security utilities for authentication and authorization."""
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from enum import Enum

from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from src.config.settings import get_settings
from src.models.schemas import Role


# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__truncate_error=True)
security_scheme = HTTPBearer(auto_error=False)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def hash_password(password: str) -> str:
    """Hash a password."""
    return pwd_context.hash(password)


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token."""
    settings = get_settings()
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_access_token_expire_minutes)

    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return encoded_jwt


def create_refresh_token(data: Dict[str, Any]) -> str:
    """Create JWT refresh token."""
    settings = get_settings()
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=settings.jwt_refresh_token_expire_days)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return encoded_jwt


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    """Decode and validate JWT token."""
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        return payload
    except JWTError:
        return None


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security_scheme)) -> Dict[str, Any]:
    """Get current user from JWT token."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_token(credentials.credentials)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {
        "id": int(user_id),
        "email": payload.get("email"),
        "role": payload.get("role", "viewer"),
    }


def require_role(required_roles: list[Role]):
    """Dependency to require specific roles."""
    async def role_checker(current_user: Dict[str, Any] = Depends(get_current_user)):
        user_role = Role(current_user.get("role", "viewer"))
        if user_role not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {[r.value for r in required_roles]}"
            )
        return current_user
    return role_checker


# Predefined role requirements
require_admin = require_role([Role.ADMIN])
require_analyst = require_role([Role.ADMIN, Role.ANALYST])
require_viewer = require_role([Role.ADMIN, Role.ANALYST, Role.VIEWER])


class SQLInjectionDetector:
    """Detect and prevent SQL injection attempts."""

    DANGEROUS_KEYWORDS = [
        "DROP", "DELETE", "TRUNCATE", "ALTER", "CREATE",
        "EXEC", "EXECUTE", "UNION", "INSERT", "UPDATE",
        "GRANT", "REVOKE", "SHUTDOWN", "--", ";/*", "*/",
        "xp_", "sp_", "sysobjects", "syscolumns"
    ]

    @classmethod
    def is_safe(cls, query: str) -> tuple[bool, Optional[str]]:
        """Check if SQL query is safe."""
        upper_query = query.upper()
        for keyword in cls.DANGEROUS_KEYWORDS:
            if keyword.upper() in upper_query:
                return False, f"Potentially dangerous keyword detected: {keyword}"
        return True, None

    @classmethod
    def sanitize_identifier(cls, identifier: str) -> str:
        """Sanitize SQL identifier (table/column name)."""
        # Remove any non-alphanumeric characters except underscores
        sanitized = "".join(c for c in identifier if c.isalnum() or c == "_")
        # Prevent empty identifiers
        if not sanitized:
            raise ValueError("Invalid SQL identifier")
        return sanitized


class SecretEncryptor:
    """Encrypt/decrypt sensitive data like database passwords."""

    def __init__(self, key: Optional[str] = None):
        from cryptography.fernet import Fernet
        settings = get_settings()

        encryption_key = key or settings.encryption_key
        if not encryption_key:
            # Generate a key for development (NOT for production)
            encryption_key = Fernet.generate_key().decode()

        # Ensure key is 32 bytes base64-encoded
        if len(encryption_key) < 32:
            encryption_key = encryption_key.ljust(32, "0")

        import base64
        key_bytes = base64.urlsafe_b64encode(encryption_key[:32].encode())
        self.cipher = Fernet(key_bytes)

    def encrypt(self, data: str) -> str:
        """Encrypt data."""
        return self.cipher.encrypt(data.encode()).decode()

    def decrypt(self, encrypted_data: str) -> str:
        """Decrypt data."""
        return self.cipher.decrypt(encrypted_data.encode()).decode()
