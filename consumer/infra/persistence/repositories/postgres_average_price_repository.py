from sqlalchemy.orm import Session
from consumer.domain.entities.average_price import AveragePrice
from consumer.domain.repositories.average_price_repository import (
    IAveragePriceRepository,
)
from consumer.domain.exceptions.domain_exceptions import RepositoryError
from consumer.infra.persistence.models import AveragePriceModel
from consumer.infra.config.logger import ILogger


class PostgresAveragePriceRepository(IAveragePriceRepository):
    """
    Implementación concreta del repositorio usando PostgreSQL.
    """

    def __init__(self, session: Session, logger: ILogger):
        """
        Inicializa el repositorio.
        
        Parámetros:
            session: Sesión de base de datos
            logger: Logger configurado
        """
        self.session = session
        self.logger = logger.get_logger()

    def _entity_to_model(self, entity: AveragePrice) -> AveragePriceModel:
        """
        Convierte entidad a modelo SQLAlchemy.
        
        Parámetros:
            entity: Entidad de dominio
            
        Retorna:
            AveragePriceModel: Modelo SQLAlchemy
        """
        return AveragePriceModel(
            event_type=entity.event_type,
            event_time=entity.event_time,
            symbol=entity.symbol,
            interval=entity.interval,
            average_price=entity.average_price,
            last_trade_time=entity.last_trade_time,
            created_at=entity.created_at,
        )

    async def save(self, average_price: AveragePrice) -> None:
        """
        Guarda un precio promedio.
        
        Parámetros:
            average_price: Entidad de precio promedio
            
        Retorna:
            None
        """
        try:
            model = self._entity_to_model(average_price)
            self.session.add(model)
            self.session.flush()

            self.logger.debug(
                f"💾 Precio guardado: {average_price.symbol} = "
                f"{average_price.average_price} at {average_price.event_time}"
            )
        except Exception as e:
            self.logger.error(f"❌ Error guardando precio: {e}")
            raise RepositoryError(
                message=f"Failed to save average price for {average_price.symbol}",
                original_error=e,
            )
