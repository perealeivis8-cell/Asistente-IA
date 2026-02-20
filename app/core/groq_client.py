from groq import AsyncGroq
from app.core.config import get_settings


settings = get_settings()

client = AsyncGroq(api_key=settings.groq_api_key)