from consumer.domain.entities.average_price import AveragePrice
from consumer.domain.repositories.average_price_repository import (
    IAveragePriceRepository,
)
from consumer.domain.exceptions.domain_exceptions import RepositoryError


class StoreAveragePriceUseCase:
    """
    Caso de uso para almacenar el precio promedio en PostgreSQL.
    Este será ejecutado por el subscriber que consume de Redis.
    """

    def __init__(self, repository: IAveragePriceRepository):
        """
        Inicializa el caso de uso.
        
        Parámetros:
            repository: Repositorio de precios promedio
        """
        self.repository = repository

    async def execute(self, average_price: AveragePrice) -> None:
        """
        Guarda el precio promedio en la base de datos.
        
        Parámetros:
            average_price: Entidad de precio promedio
            
        Retorna:
            None
        """
        try:
            await self.repository.save(average_price)
        except Exception as e:
            raise RepositoryError(
                message=f"Failed to save average price for {average_price.symbol}",
                original_error=e,
            )
