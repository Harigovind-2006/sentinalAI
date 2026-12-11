from functools import lru_cache
from typing import Optional

from supabase import Client, create_client

from app.core.config import get_settings


@lru_cache
def get_supabase_client(use_service_role: bool = False) -> Client:
    """Return a cached Supabase client using either the anon or service-role key."""
    settings = get_settings()
    if not settings.supabase_url:
        raise RuntimeError("SUPABASE_URL is not configured.")

    key: Optional[str] = (
        settings.supabase_service_role_key if use_service_role else settings.supabase_anon_key
    )
    if not key:
        raise RuntimeError(
            "Supabase key is not configured for the requested role."
        )
    return create_client(settings.supabase_url, key)
