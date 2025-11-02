import asyncio
from typing import Dict
from consumer.domain.value_objects.symbol import Symbol
from consumer.infra.websocket.binance_wss_client import IBinanceWebSocketClient
from consumer.application.services.event_publisher import IEventPublisher
from consumer.application.use_cases.process_average_price import (
    IProcessAveragePriceUseCase,
)
from consumer.application.dto.binance_dto import BinanceAveragePriceDTO
from consumer.infra.config.logger import ILogger
from consumer.infra.config.settings import Settings
from consumer.infra.persistence.database import IDatabaseManager
from abc import ABC, abstractmethod


class IProducer(ABC):
    """Interface para producers de datos."""
    
    @abstractmethod
    async def start(self) -> None:
        """
        Inicia el producer.
        
        Retorna:
            None
        """
        raise NotImplementedError
    
    @abstractmethod
    async def stop(self) -> None:
        """
        Detiene el producer.
        
        Retorna:
            None
        """
        raise NotImplementedError

    @abstractmethod
    async def cleanup(self) -> None:
        """
        Limpia recursos.
        
        Retorna:
            None
        """
        raise NotImplementedError
    
    @abstractmethod
    async def setup(self) -> None:
        """
        Inicializa todos los componentes.
        
        Retorna:
            None
        """
        raise NotImplementedError

class BinancePriceProducer:
    """
    Producer principal que consume de Binance WebSocket y publica a Redis.
    """

    def __init__(
        self,
        event_publisher: IEventPublisher,
        use_case: IProcessAveragePriceUseCase,
        logger: ILogger,
        settings: Settings,
        database_manager: IDatabaseManager,
        binance_web_socket_client: IBinanceWebSocketClient,
    ):
        """
        Inicializa el producer de Binance.

        Parámetros:
            event_publisher: Publicador de eventos
            use_case: Caso de uso para procesar precios
            logger: Logger configurado
            settings: Configuración de la aplicación
            database_manager: Gestor de base de datos
            binance_web_socket_client: Cliente WebSocket de Binance
        """
        self.event_publisher = event_publisher
        self.use_case = use_case
        self.logger = logger.get_logger()
        self.settings = settings
        self.symbols = None
        self.is_running = False
        self.clients: Dict[str, IBinanceWebSocketClient] = {}
        self.database_manager = database_manager
        self.binance_web_socket_client = binance_web_socket_client

    async def setup(self) -> None:
        """
        Inicializa todos los componentes del producer.
        
        Retorna:
            None
        """
        await self.database_manager.create_tables()
        self.logger.info("✅ Tablas creadas en la base de datos")

        self.logger.info("🚀 Iniciando Binance Price Producer...")
        self.symbols = [
            Symbol(value=symbol) for symbol in self.settings.binance_symbols_list
        ]
        self.logger.info(
            f"📊 Configurando clientes para símbolos: {[s.value for s in self.symbols]}"
        )

        for index, symbol in enumerate(self.symbols):
            self.clients[f"client_{index}"] = self.binance_web_socket_client(
                symbol=symbol
            )
        await self.event_publisher.start()
        self.logger.info("✅ Producer inicializado correctamente")

    async def start(self) -> None:
        """
        Inicia el producer y comienza a consumir precios.
        
        Retorna:
            None
        """
        await asyncio.sleep(5)
        await self.setup()
        self.is_running = True

        self.logger.info(f"📊 Consumiendo precios de {self.symbols}...")

        try:
            tasks = [
                client.consume_with_callback(self._process_message)
                for client in self.clients.values()
            ]
            await asyncio.gather(*tasks)

        except Exception as e:
            self.logger.error(f"❌ Error en producer: {e}")
            raise
        finally:
            await self.cleanup()

    async def _process_message(self, dto: BinanceAveragePriceDTO) -> None:
        """
        Procesa cada mensaje del WebSocket.
        
        Parámetros:
            dto: DTO con datos de Binance
            
        Retorna:
            None
        """
        if not self.is_running:
            return

        try:
            await self.use_case.execute(binance_dto=dto)
            self.logger.info(f"📊 Precio recibido: {dto.symbol} = {dto.average_price}")
        except Exception as e:
            self.logger.error(f"❌ Error procesando mensaje: {e}")

    async def cleanup(self) -> None:
        """
        Limpia recursos y cierra conexiones.
        
        Retorna:
            None
        """
        self.logger.info("🧹 Limpiando recursos...")

        for client in self.clients.values():
            await client.disconnect()

        if self.event_publisher:
            await self.event_publisher.close()

        self.logger.info("✅ Limpieza completada")

    async def stop(self) -> None:
        """
        Detiene el producer.
        
        Retorna:
            None
        """
        self.is_running = False
        await self.cleanup()
