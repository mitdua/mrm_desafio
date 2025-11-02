from faststream.redis import RedisBroker
from dependency_injector import containers, providers

from consumer.infra.config.settings import Settings
from consumer.infra.config.logger import LoggerConfig
from consumer.infra.messaging.event_publisher import RedisEventPublisher
from consumer.infra.websocket.binance_wss_client import BinanceWebSocketClient
from consumer.application.use_cases.process_average_price import (
    ProcessAveragePriceUseCase,
)
from consumer.infra.persistence.database import DatabaseManager
from consumer.application.services.binance_price_service import BinancePriceProducer
from consumer.domain.value_objects.symbol import Symbol

class Container(containers.DeclarativeContainer):
    """Contenedor de inyección de dependencias."""
    
    config = providers.Singleton(Settings)

    logger = providers.Singleton(LoggerConfig, settings=config)

    binance_web_socket_client = providers.Factory(
        BinanceWebSocketClient,
        wss_url=config.provided.binance_wss_url,
        reconnect_interval=config.provided.reconnect_interval,
        max_reconnect_attempts=config.provided.max_reconnect_attempts,
        stream=config.provided.binance_stream,
        logger=logger,
    )

    redis_broker = providers.Singleton(RedisBroker, url=config.provided.redis_dsn)

    event_publisher = providers.Singleton(
        RedisEventPublisher,
        redis_broker=redis_broker,
        topic=config.provided.faststream_topic,
        logger=logger,
    )

    process_average_price_use_case = providers.Singleton(
        ProcessAveragePriceUseCase, event_publisher=event_publisher
    )

    database_manager = providers.Singleton(
        DatabaseManager,
        database_url=config.provided.postgres_dsn,
        echo=config.provided.db_echo,
        pool_size=config.provided.db_pool_size,
        max_overflow=config.provided.db_max_overflow,
    )

    binance_price_producer = providers.Singleton(
        BinancePriceProducer,
        event_publisher=event_publisher,
        use_case=process_average_price_use_case,
        logger=logger,
        settings=config,
        database_manager=database_manager,
        binance_web_socket_client=binance_web_socket_client.provider,
    )

container = Container()
