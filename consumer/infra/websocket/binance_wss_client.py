import json
import asyncio
import websockets
from abc import ABC, abstractmethod
from typing import AsyncGenerator, Callable, Optional, Awaitable
from websockets.exceptions import (
    ConnectionClosed,
    InvalidURI
)

from consumer.application.dto.binance_dto import BinanceAveragePriceDTO
from consumer.domain.exceptions.domain_exceptions import DomainException
from consumer.domain.value_objects.symbol import Symbol
from consumer.infra.config.logger import ILogger


class IBinanceWebSocketClient(ABC):
    """Interface para clientes WebSocket de Binance."""

    @abstractmethod
    async def connect(self) -> None:
        """
        Establece la conexión WebSocket.
        
        Retorna:
            None
        """
        raise NotImplementedError
    
    @abstractmethod
    async def disconnect(self) -> None:
        """
        Cierra la conexión WebSocket.
        
        Retorna:
            None
        """
        raise NotImplementedError
    
    @abstractmethod
    async def stream_messages(self) -> AsyncGenerator[BinanceAveragePriceDTO, None]:
        """
        Stream de mensajes del WebSocket.
        
        Retorna:
            AsyncGenerator: Generador de DTOs
        """
        raise NotImplementedError
    
    @abstractmethod
    async def consume_with_callback(self, callback: Callable[[BinanceAveragePriceDTO], Awaitable[None]]) -> None:
        """
        Consume mensajes y ejecuta callback.
        
        Parámetros:
            callback: Función async de procesamiento
            
        Retorna:
            None
        """
        raise NotImplementedError

class BinanceWebSocketClient(IBinanceWebSocketClient):
    """
    Cliente WebSocket para conectarse a Binance y consumir streams en tiempo real.
    Maneja reconexiones automáticas y errores.
    """
    
    def __init__(
        self,
        wss_url: str,
        symbol: Optional[Symbol] = None,
        stream: str = "avgPrice",
        reconnect_interval: int = 5,
        max_reconnect_attempts: int = 10,
        logger: Optional[ILogger] = None
    ):
        """
        Inicializa el cliente WebSocket.
        
        Parámetros:
            wss_url: URL base del WebSocket
            symbol: Símbolo de trading
            stream: Tipo de stream
            reconnect_interval: Intervalo de reconexión
            max_reconnect_attempts: Intentos máximos
            logger: Logger configurado
        """
        self.symbol = symbol
        self.wss_url = wss_url
        self.reconnect_interval = reconnect_interval
        self.max_reconnect_attempts = max_reconnect_attempts
        self.is_running = False
        self._ws: Optional[websockets.WebSocketClientProtocol] = None
        self.logger = logger.get_logger()
        self.stream = stream
    

    def set_wss_url(self) -> None:
        """
        Establece la URL del WebSocket.
        
        Retorna:
            None
        """
        if self.symbol:
            self.wss_url = f"{self.wss_url}/{self.symbol.value}@{self.stream}"
        else:
            self.wss_url = self.wss_url

    async def connect(self) -> None:
        """
        Establece la conexión WebSocket.
        
        Retorna:
            None
        """
        try:
            self.set_wss_url()
            self._ws = await websockets.connect(
                self.wss_url,
                ping_interval=20,
                ping_timeout=10
            )
            self.is_running = True
            self.logger.info(f"✅ Conectado a Binance WebSocket: {self.wss_url}")
        except InvalidURI as e:
            self.logger.error(f"❌ URL inválida: {self.wss_url}")
            raise DomainException(f"Invalid WebSocket URL: {e}")
        except Exception as e:
            self.logger.error(f"❌ Error al conectar: {e}")
            raise
    
    async def disconnect(self) -> None:
        """
        Cierra la conexión WebSocket.
        
        Retorna:
            None
        """
        self.is_running = False
        if self._ws:
            await self._ws.close()
            self.logger.info("🔌 Desconectado de Binance WebSocket")
    
    async def stream_messages(self) -> AsyncGenerator[BinanceAveragePriceDTO, None]:
        """
        Stream de mensajes del WebSocket.
        
        Retorna:
            AsyncGenerator: Generador de DTOs
        """
        reconnect_attempts = 0
        
        while reconnect_attempts < self.max_reconnect_attempts:
            try:
                if not self._ws or not self.is_running:
                    await self.connect()
                    reconnect_attempts = 0
                
                while self.is_running:
                    try:
                        message = await asyncio.wait_for(
                            self._ws.recv(),
                            timeout=30.0
                        )
                        
                        data = json.loads(message)
                        dto = BinanceAveragePriceDTO.from_binance_payload(data)
                        
                        self.logger.debug(f"📊 Precio recibido: {dto.symbol} = {dto.average_price}")
                        
                        yield dto
                        
                    except asyncio.TimeoutError:
                        self.logger.warning("⏱️ Timeout esperando mensaje, verificando conexión...")
                        if self._ws.closed:
                            raise ConnectionClosed(None, None)
                        continue                    
                        
            except ConnectionClosed as e:
                reconnect_attempts += 1
                self.logger.warning(
                    f"⚠️ Conexión cerrada. Intento de reconexión {reconnect_attempts}/"
                    f"{self.max_reconnect_attempts} en {self.reconnect_interval}s..."
                )
                await asyncio.sleep(self.reconnect_interval)
                
            except json.JSONDecodeError as e:
                self.logger.error(f"❌ Error parseando JSON: {e}")
                continue
                
            except Exception as e:
                self.logger.error(f"❌ Error inesperado: {e}")
                reconnect_attempts += 1
                await asyncio.sleep(self.reconnect_interval)
        
        self.logger.error(f"❌ Máximo de intentos de reconexión alcanzado ({self.max_reconnect_attempts})")
        raise DomainException("Max reconnection attempts reached")
    
    async def consume_with_callback(
        self,
        callback: Callable[[BinanceAveragePriceDTO], Awaitable[None]]
    ) -> None:
        """
        Consume mensajes y ejecuta callback.
        
        Parámetros:
            callback: Función async de procesamiento
            
        Retorna:
            None
        """
        async for message in self.stream_messages():
            try:
                await callback(message)
                
            except Exception as e:
                self.logger.error(f"❌ Error en callback: {e}")
                continue

            except asyncio.CancelledError:
                self.logger.info("🛑 Tarea cancelada durante shutdown")
                self.is_running = False
                return 


