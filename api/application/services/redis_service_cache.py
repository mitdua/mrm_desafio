from abc import ABC, abstractmethod
from typing import Optional, Any
from api.infra.config.settings import Settings
from redis.client import Redis
from api.infra.config.logger import ILogger
from api.domain.exceptions.domain_exceptions import (
    RedisConnectionError,
    RedisGetError,
    RedisSetError,
)


class IRedisServiceCache(ABC):
    """
    Interfaz para el servicio de caché de Redis.
    """

    @abstractmethod
    def connect(self) -> None:
        """
        Conecta al servidor de Redis.

        Returns:
            None
        """
        pass

    @abstractmethod
    def get(self, key: str, ttl: int) -> Optional[Any]:
        """
        Obtiene un valor de la caché de Redis.

        Args:
            key: Clave del valor a obtener
            ttl: Tiempo de vida del valor en segundos

        Returns:
            Optional[Any]: Valor obtenido o None si no existe
        """
        pass

    @abstractmethod
    def set(self, key: str, value: Any, ttl: int) -> None:
        """
        Establece un valor en la caché de Redis.

        Args:
            key: Clave del valor a establecer
            value: Valor a establecer
            ttl: Tiempo de vida del valor en segundos

        Returns:
            None
        """
        pass


class RedisServiceCache(IRedisServiceCache):
    """
    Implementación concreta del servicio de caché de Redis.
    """

    def __init__(self, settings: Settings, logger: ILogger):
        self.settings = settings
        self.logger = logger.get_logger()
        self.is_connected = False

    def connect(self) -> None:
        """
        Conecta al servidor de Redis.
        """
        try:
            self.redis_client = Redis(
                host=self.settings.redis_host,
                port=self.settings.redis_port,
                db=self.settings.redis_db,
            )
            if not self.redis_client.ping():
                raise RedisConnectionError("No se pudo conectar al servidor de Redis")
            self.is_connected = True
        except Exception as e:
            self.logger.error(f"Error al conectar al servidor de Redis: {e}")
            raise RedisConnectionError(f"Error al conectar al servidor de Redis: {e}")

    def get(self, key: str) -> Optional[Any]:
        """
        Obtiene un valor de la caché de Redis.

        Args:
            key: Clave del valor a obtener
            ttl: Tiempo de vida del valor en segundos

        Returns:
            Optional[Any]: Valor obtenido o None si no existe
        """
        
        try:
            if not self.is_connected:
                self.connect()
            return self.redis_client.get(key)
        except Exception as e:
            self.logger.error(f"Error al obtener el valor de la caché de Redis: {e}")
            raise RedisGetError(f"Error al obtener el valor de la caché de Redis: {e}")

    def set(self, key: str, value: Any, ttl: int) -> None:
        """
        Establece un valor en la caché de Redis.

        Args:
            key: Clave del valor a establecer
            value: Valor a establecer
            ttl: Tiempo de vida del valor en segundos

        Returns:
            None
        """
        try:
            if not self.is_connected:
                self.connect()
            self.redis_client.set(key, value, ex=ttl)
        except Exception as e:
            self.logger.error(f"Error al establecer el valor en la caché de Redis: {e}")
            raise RedisSetError(
                f"Error al establecer el valor en la caché de Redis: {e}"
            )
