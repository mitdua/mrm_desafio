from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    # PostgreSQL
    postgres_host: str = Field(default="localhost", description="Host de PostgreSQL")
    postgres_port: int = Field(default=5432, description="Puerto de PostgreSQL")
    postgres_user: str = Field(default="postgres", description="Usuario de PostgreSQL")
    postgres_password: str = Field(
        default="postgres", description="Password de PostgreSQL"
    )
    postgres_db: str = Field(
        default="binance_prices", description="Database de PostgreSQL"
    )
    postgres_url: Optional[str] = Field(
        default=None, description="URL completa de PostgreSQL"
    )

    # Database Pool
    db_pool_size: int = Field(default=20, description="Tamaño del pool de conexiones")
    db_max_overflow: int = Field(
        default=10, description="Máximo de conexiones adicionales"
    )
    db_echo: bool = Field(default=False, description="Log de queries SQL")

    # API
    api_host: str = Field(default="0.0.0.0")
    api_port: int = Field(default=8000)
    api_title: str = Field(default="MRM Desafio API")
    api_version: str = Field(default="1.0.0")
    api_description: str = Field(default="API REST para consultar precios de criptomonedas")

    # CORS
    cors_origins: str = Field(default="*")

    # Environment
    environment: str = Field(default="development")
    debug: bool = Field(default=False)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,   # Permite que POSTGRES_HOST asigne a postgres_host
        extra="ignore",         # Ignora variables no usadas (REDIS_*, BINANCE_*, etc.)
    )

    # Redis
    redis_host: str = Field(default="localhost", description="Host de Redis")
    redis_port: int = Field(default=6379, description="Puerto de Redis")
    redis_db: int = Field(default=0, description="Database de Redis")
    redis_url: Optional[str] = Field(default=None, description="URL completa de Redis")
    redis_cache_ttl: int = Field(default=60 * 60 * 24, description="Tiempo de vida de la caché en segundos")

    

    @property
    def postgres_dsn(self) -> str:
        """
        Genera la URL de conexión a PostgreSQL.
        
        Retorna:
            str: URL de conexión
        """
        if self.postgres_url:
            return self.postgres_url

        return (
            f"postgresql+psycopg2://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def cors_origins_list(self) -> list:
        if self.cors_origins == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_origins.split(",")]