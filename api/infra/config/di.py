from dependency_injector import containers, providers
from api.infra.config.settings import Settings
from api.infra.config.logger import LoggerConfig
from api.infra.persistence.database import DatabaseManager
from api.infra.persistence.repositories.postgres_average_price_repository import (
    PostgresAveragePriceRepository,
)
from api.application.use_cases.get_prices_by_range import GetPricesByRange
from api.application.use_cases.get_closest_price import GetClosestPrice
from api.application.use_cases.get_latest_price import GetLatestPrice
from api.application.services.redis_service_cache import RedisServiceCache

class Container(containers.DeclarativeContainer):
    """Contenedor de inyección de dependencias."""

    # Settings
    config = providers.Singleton(Settings)

    # Logger
    logger = providers.Singleton(LoggerConfig, settings=config)

    # Redis Service Cache
    redis_service_cache = providers.Singleton(RedisServiceCache, settings=config, logger=logger)

    # Database
    database_manager = providers.Singleton(DatabaseManager, settings=config)

    # Average Price Repository
    average_price_repository = providers.Singleton(
        PostgresAveragePriceRepository,
        database_manager=database_manager,
    )

    # Get Prices By Range Use Case
    get_prices_by_range_use_case = providers.Singleton(
        GetPricesByRange,
        repository=average_price_repository,
    )

    # Get Closest Price Use Case
    get_closest_price_use_case = providers.Singleton(
        GetClosestPrice,
        repository=average_price_repository,
    )

    # Get Latest Price Use Case
    get_latest_price_use_case = providers.Singleton(
        GetLatestPrice,
        repository=average_price_repository,
    )

    # App - usando Factory con lazy import
    @staticmethod
    def create_app_instance(settings, logger, database_manager):
        from api.infra.api.app import App
        return App(settings, logger.get_logger(), database_manager)
        
    app = providers.Singleton(
        create_app_instance.__func__,
        settings=config,
        logger=logger,
        database_manager=database_manager,
    )


container = Container()