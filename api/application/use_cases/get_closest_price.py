"""
Use case: Get closest price to timestamp
"""

from typing import Optional

from api.domain.entities.average_price import AveragePrice
from api.domain.repositories.average_price_repository import IAveragePriceRepository
from api.domain.value_objects.timestamp import Timestamp
from api.domain.value_objects.symbol import Symbol


class GetClosestPrice:
    """
    Caso de uso para obtener el precio más cercano a un timestamp.

    Este caso de uso encapsula la lógica de negocio para
    encontrar el registro más cercano a un momento específico.
    """

    def __init__(self, repository: IAveragePriceRepository):
        """
        Inicializa el caso de uso.

        Args:
            repository: Repositorio de precios
        """
        self._repository = repository

    async def execute(
        self, timestamp: Timestamp, symbol: Optional[Symbol] = None
    ) -> Optional[AveragePrice]:
        """
        Ejecuta el caso de uso.

        Args:
            timestamp: Timestamp de referencia
            symbol: Símbolo opcional para filtrar

        Retorna:
            Optional[AveragePrice]: Precio más cercano o None si no existe
        """
        # Obtener precio más cercano del repositorio
        price = await self._repository.get_closest_to_timestamp(timestamp, symbol)

        return price
