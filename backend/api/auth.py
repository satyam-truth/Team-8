import os
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, List, Optional
import jwt
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from models.schemas import UserLogin, TokenResponse, UserProfile

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])

JWT_SECRET = os.getenv("JWT_SECRET", "super-secret-iot-jwt-key-2026-hackathon")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRATION_HOURS = int(os.getenv("JWT_EXPIRATION_HOURS", "8"))

# In-Memory Demo Users (accepting email or username prefix)
DEMO_USERS: Dict[str, Dict[str, Any]] = {
    "maintenance@example.ai": {
        "user_id": "USR-MAINT-01",
        "username": "maintenance",
        "email": "maintenance@example.ai",
        "password": "test123",
        "role": "MAINTENANCE_ENGINEER",
        "full_name": "Dave Miller (Senior Reliability Engineer)"
    },
    "operations@example.ai": {
        "user_id": "USR-OPS-02",
        "username": "operations",
        "email": "operations@example.ai",
        "password": "test123",
        "role": "OPERATIONS_MANAGER",
        "full_name": "Sarah Connor (Plant Operations Director)"
    },
    "support@example.ai": {
        "user_id": "USR-IT-03",
        "username": "support",
        "email": "support@example.ai",
        "password": "test123",
        "role": "IT_SUPPORT",
        "full_name": "Kenji Sato (OT/IoT Integration Specialist)"
    },
    "admin@example.ai": {
        "user_id": "USR-ADMIN-04",
        "username": "admin",
        "email": "admin@example.ai",
        "password": "test123",
        "role": "ADMINISTRATOR",
        "full_name": "System Administrator"
    }
}

# Alias by username as well
for u in list(DEMO_USERS.values()):
    DEMO_USERS[u["username"]] = u

security_scheme = HTTPBearer(auto_error=False)

def create_access_token(user_data: Dict[str, Any]) -> str:
    expires_delta = timedelta(hours=JWT_EXPIRATION_HOURS)
    expire = datetime.now(timezone.utc) + expires_delta
    payload = {
        "sub": user_data["user_id"],
        "email": user_data["email"],
        "role": user_data["role"],
        "full_name": user_data["full_name"],
        "exp": expire,
        "iat": datetime.now(timezone.utc)
    }
    encoded_jwt = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return encoded_jwt

def get_current_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme)) -> UserProfile:
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication credentials"
        )
    token = credentials.credentials
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return UserProfile(
            user_id=payload["sub"],
            email=payload["email"],
            role=payload["role"],
            full_name=payload["full_name"]
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token has expired. Please log in again."
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )

def require_roles(allowed_roles: List[str]):
    def role_checker(current_user: UserProfile = Depends(get_current_user)) -> UserProfile:
        if current_user.role not in allowed_roles and current_user.role != "ADMINISTRATOR":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access forbidden: requires one of {allowed_roles}. Current role: {current_user.role}"
            )
        return current_user
    return role_checker

@router.post("/login", response_model=TokenResponse)
def login(credentials: UserLogin):
    identifier = credentials.username_or_email.strip().lower()
    user = DEMO_USERS.get(identifier)

    if not user or user["password"] != credentials.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials. Available demo logins: maintenance@example.ai, operations@example.ai, support@example.ai, admin@example.ai (password: test123)"
        )

    token = create_access_token(user)
    return TokenResponse(
        access_token=token,
        user_id=user["user_id"],
        email=user["email"],
        role=user["role"],
        full_name=user["full_name"]
    )

@router.get("/me", response_model=UserProfile)
def get_my_profile(current_user: UserProfile = Depends(get_current_user)):
    return current_user
