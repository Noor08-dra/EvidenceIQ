from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from ..schemas.auth import (
    UserRegisterRequest,
    UserLoginRequest,
    AuthResponse,
    UserProfileResponse,
    MessageResponse
)
from ..utils.auth import get_current_user, AuthenticatedUser
from ..utils.supabase import get_supabase_client, get_supabase_admin_client
from ..utils.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def signup(payload: UserRegisterRequest):
    """
    Register a new user account with Supabase Auth and synchronize profile.
    """
    if not settings.is_supabase_configured:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Supabase authentication is not configured on the server."
        )

    try:
        client = get_supabase_client()
        signup_options = {
            "email": payload.email,
            "password": payload.password,
        }
        if payload.full_name:
            signup_options["options"] = {"data": {"full_name": payload.full_name}}

        response = client.auth.sign_up(signup_options)

        if not response.user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Signup failed. Please verify the provided details."
            )

        user = response.user
        session = response.session

        # Ensure public.profiles record is created/synced (fallback in case DB trigger is deferred)
        try:
            admin_client = get_supabase_admin_client()
            admin_client.table("profiles").upsert({
                "id": str(user.id),
                "full_name": payload.full_name or "",
                "email": payload.email
            }).execute()
        except Exception:
            pass  # If trigger already handled it, ignore

        access_token = session.access_token if session else "signup_confirmation_pending"
        refresh_token = session.refresh_token if session else None

        return AuthResponse(
            access_token=access_token,
            token_type="bearer",
            refresh_token=refresh_token,
            user=UserProfileResponse(
                id=str(user.id),
                email=str(user.email),
                full_name=payload.full_name
            )
        )
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        if "already registered" in error_msg.lower() or "unique" in error_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email address already exists."
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Registration error: {error_msg}"
        )


@router.post("/login", response_model=AuthResponse)
async def login(payload: UserLoginRequest):
    """
    Authenticate user login credentials via Supabase Auth.
    """
    if not settings.is_supabase_configured:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Supabase authentication is not configured on the server."
        )

    try:
        client = get_supabase_client()
        response = client.auth.sign_in_with_password({
            "email": payload.email,
            "password": payload.password
        })

        if not response.session or not response.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password."
            )

        user = response.user
        session = response.session
        metadata = user.user_metadata or {}
        full_name = metadata.get("full_name") or metadata.get("name")

        return AuthResponse(
            access_token=session.access_token,
            token_type="bearer",
            refresh_token=session.refresh_token,
            user=UserProfileResponse(
                id=str(user.id),
                email=str(user.email),
                full_name=full_name
            )
        )
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        if "invalid" in error_msg.lower() or "credentials" in error_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password."
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Login failed: {error_msg}"
        )


@router.post("/logout", response_model=MessageResponse)
async def logout(current_user: AuthenticatedUser = Depends(get_current_user)):
    """
    Sign out user and invalidate the current session token.
    """
    try:
        client = get_supabase_client(current_user.access_token)
        client.auth.sign_out()
    except Exception:
        pass  # Gracefully proceed even if session is already expired
    return MessageResponse(message="Successfully logged out.")


@router.get("/me", response_model=UserProfileResponse)
async def get_me(current_user: AuthenticatedUser = Depends(get_current_user)):
    """
    Retrieve authenticated user profile.
    """
    return UserProfileResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name
    )
