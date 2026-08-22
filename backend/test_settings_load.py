"""Test if settings load correctly."""
import sys
from pathlib import Path

backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.utils.config import settings

print(f"GEMINI_API_KEY configured: {bool(settings.GEMINI_API_KEY)}")
print(f"GEMINI_API_KEY length: {len(settings.GEMINI_API_KEY) if settings.GEMINI_API_KEY else 0}")
print(f"GEMINI_API_KEY starts with: {settings.GEMINI_API_KEY[:10] if settings.GEMINI_API_KEY else 'NONE'}")
print(f"GEMINI_MODEL: {settings.GEMINI_MODEL}")
print(f"Supabase configured: {settings.is_supabase_configured}")
