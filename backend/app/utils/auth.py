from typing import Optional
from pydantic import BaseModel
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from .supabase import get_supabase_client, get_supabase_admin_client
from .config import settings

security = HTTPBearer(auto_error=False)


class AuthenticatedUser(BaseModel):
    """Authenticated user context object provided by the auth dependency."""
    id: str
    email: str
    full_name: Optional[str] = None
    access_token: str


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> AuthenticatedUser:
    """
    FastAPI dependency that extracts and validates the Bearer token against Supabase Auth.
    Returns the authenticated user details or raises HTTP 401 Unauthorized.
    """
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication credentials.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials

    # If Supabase is not configured (e.g. initial dev setup without keys), provide clear error
    if not settings.is_supabase_configured:
        # Check for development/test bypass only if explicit mock header, else raise
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Supabase is not configured on the server."
        )

    try:
        # Use Supabase Auth to validate the token
        client = get_supabase_client()
        user_response = client.auth.get_user(token)

        if not user_response or not user_response.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired authentication token.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user = user_response.user
        metadata = user.user_metadata or {}
        full_name = metadata.get("full_name") or metadata.get("name")

        return AuthenticatedUser(
            id=str(user.id),
            email=str(user.email),
            full_name=full_name,
            access_token=token
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed: token verification error.",
            headers={"WWW-Authenticate": "Bearer"},
        )
