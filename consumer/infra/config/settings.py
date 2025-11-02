from typing import Optional, List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """
    Configuración de la aplicación usando Pydantic Settings.
    Lee variables de entorno y archivo .env
    """

    # Aplicación
    app_name: str = Field(
        default="Binance Price Consumer", description="Nombre de la aplicación"
    )
    environment: str = Field(
        default="development", description="Entorno: development, staging, production"
    )
    debug: bool = Field(default=False, description="Modo debug")

    # WebSocket de Binance
    binance_wss_url: str = Field(
        default="wss://stream.binance.com:9443/ws",
        description="URL base del WebSocket de Binance",
    )
    binance_symbols: str = Field(
        default="btcusdt", description="Símbolos de trading separados por comas"
    )
      
    binance_stream: str = Field(
        default="avgPrice", description="Tipo de stream: avgPrice, trade, kline, etc"
    )
    reconnect_interval: int = Field(
        default=5, description="Segundos entre reconexiones"
    )
    max_reconnect_attempts: int = Field(
        default=10, description="Máximo de intentos de reconexión"
    )

    # Redis
    redis_host: str = Field(default="localhost", description="Host de Redis")
    redis_port: int = Field(default=6379, description="Puerto de Redis")
    redis_db: int = Field(default=0, description="Database de Redis")
    redis_url: Optional[str] = Field(default=None, description="URL completa de Redis")
    # FastStream
    faststream_topic: str = Field(
        default="binance_prices", description="Topic/channel de Redis para eventos"
    )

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

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )

    @property
    def binance_symbols_list(self) -> List[str]:
        """
        Retorna la lista de símbolos de trading.
        
        Retorna:
            List[str]: Lista de símbolos de trading
        """
        if not self.binance_symbols:
            return []
        return [symbol.strip() for symbol in self.binance_symbols.split(",")]

    @property
    def redis_dsn(self) -> str:
        """
        Genera la URL de conexión a Redis.
        
        Retorna:
            str: URL de conexión
        """
        if self.redis_url:
            return self.redis_url
        
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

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

    def is_production(self) -> bool:
        """
        Verifica si está en producción.
        
        Retorna:
            bool: True si es producción
        """
        return self.environment.lower() == "production"

    def is_development(self) -> bool:
        """
        Verifica si está en desarrollo.
        
        Retorna:
            bool: True si es desarrollo
        """
        return self.environment.lower() == "development"
