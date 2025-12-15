from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from supabase import create_client, Client
from typing import Optional
from pydantic import BaseModel

from .config import get_settings, Settings


# Security scheme
security = HTTPBearer()


class CurrentUser(BaseModel):
    """Current authenticated user from JWT."""
    user_id: str
    email: Optional[str] = None
    role: str = "user"


def get_supabase() -> Client:
    """Get Supabase client."""
    settings = get_settings()
    return create_client(settings.supabase_url, settings.supabase_key)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    settings: Settings = Depends(get_settings)
) -> CurrentUser:
    """
    Validate JWT token and extract user information.
    In dev mode, also accepts a simple user_id for testing.
    """
    token = credentials.credentials
    
    try:
        # Try to decode JWT
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            options={"verify_aud": False}
        )
        
        # Extract user info from Supabase JWT structure
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing user_id"
            )
        
        return CurrentUser(
            user_id=user_id,
            email=payload.get("email"),
            role=payload.get("role", "user")
        )
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except jwt.InvalidTokenError as e:
        # In dev mode, allow simple tokens for testing
        if settings.dev_mode and token.startswith("dev_"):
            # Format: dev_<user_id>
            user_id = token.replace("dev_", "")
            return CurrentUser(user_id=user_id, role="user")
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}"
        )
