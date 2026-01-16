"""
Configurações da aplicação
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Configurações carregadas do .env"""
    
    DATABASE_URL: str = "sqlite:///./security_logs.db"
    DEBUG: bool = True
    
    class Config:
        env_file = ".env"


settings = Settings()
