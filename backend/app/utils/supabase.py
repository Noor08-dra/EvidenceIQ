from typing import Optional
from supabase import create_client, Client
from .config import settings

_supabase_anon_client: Optional[Client] = None
_supabase_anon_key: Optional[str] = None
_supabase_admin_client: Optional[Client] = None
_supabase_admin_key: Optional[str] = None


def get_supabase_client(access_token: Optional[str] = None) -> Client:
    """
    Get a standard Supabase client instance.
    If an access token is provided, sets the Authorization header to act as that user (respecting RLS).
    """
    global _supabase_anon_client, _supabase_anon_key
    if not settings.SUPABASE_URL or not settings.SUPABASE_ANON_KEY:
        raise RuntimeError("Supabase URL and Anon Key are not configured in environment.")

    if access_token:
        # Create a user-scoped client that executes queries as the authenticated user
        client = create_client(settings.SUPABASE_URL, settings.SUPABASE_ANON_KEY)
        client.postgrest.auth(access_token)
        return client

    if _supabase_anon_client is None or _supabase_anon_key != settings.SUPABASE_ANON_KEY:
        _supabase_anon_client = create_client(settings.SUPABASE_URL, settings.SUPABASE_ANON_KEY)
        _supabase_anon_key = settings.SUPABASE_ANON_KEY
    return _supabase_anon_client


def get_supabase_admin_client() -> Client:
    """
    Get a privileged Supabase client instance using the service-role key.
    This client bypasses Row Level Security and MUST ONLY be used on the backend for administrative operations.
    """
    global _supabase_admin_client, _supabase_admin_key
    if not settings.SUPABASE_URL or not settings.SUPABASE_SERVICE_ROLE_KEY:
        raise RuntimeError("Supabase URL and Service Role Key are not configured in environment.")

    if settings.SUPABASE_SERVICE_ROLE_KEY == settings.SUPABASE_ANON_KEY:
        raise RuntimeError(
            "Supabase service-role key is invalid or still set to the anonymous key. "
            "Use the actual project service-role secret for the backend admin client."
        )

    if _supabase_admin_client is None or _supabase_admin_key != settings.SUPABASE_SERVICE_ROLE_KEY:
        _supabase_admin_client = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_ROLE_KEY)
        _supabase_admin_key = settings.SUPABASE_SERVICE_ROLE_KEY
    return _supabase_admin_client
