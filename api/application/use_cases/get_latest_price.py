"""
Use case: Get latest price
"""
from typing import Optional

from api.domain.entities.average_price import AveragePrice
from api.domain.repositories.average_price_repository import IAveragePriceRepository
from api.domain.value_objects.symbol import Symbol


class GetLatestPrice:
    """
    Caso de uso para obtener el precio más reciente.
    
    Este caso de uso encapsula la lógica de negocio para
    consultar el precio más reciente almacenado.
    """
    
    def __init__(self, repository: IAveragePriceRepository):
        """
        Inicializa el caso de uso.
        
        Args:
            repository: Repositorio de precios
        """
        self._repository = repository
    
    async def execute(
        self,
        symbol: Optional[Symbol] = None
    ) -> Optional[AveragePrice]:
        """
        Ejecuta el caso de uso.
        
        Args:
            symbol: Símbolo opcional para filtrar
            
        Retorna:
            Optional[AveragePrice]: Precio más reciente o None si no existe
        """
        # Obtener precio más reciente del repositorio
        price = await self._repository.get_latest(symbol)
        
        return price

