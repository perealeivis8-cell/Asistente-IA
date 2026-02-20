from pydantic_settings import BaseSettings
from functools import lru_cache
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv() 

class Settings(BaseSettings):
    groq_api_key: str
    
    class Config:
        env_file = ".env"
        
@lru_cache
def get_settings():
    return Settings()