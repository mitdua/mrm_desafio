"""
Use case: Get prices by time range
"""
from typing import List, Optional

from api.domain.entities.average_price import AveragePrice
from api.domain.repositories.average_price_repository import IAveragePriceRepository
from api.domain.value_objects.timestamp import Timestamp
from api.domain.value_objects.symbol import Symbol


class GetPricesByRange:
    """
    Caso de uso para obtener precios en un rango de tiempo.
    
    Este caso de uso encapsula la lógica de negocio para
    consultar precios entre dos timestamps.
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
        start: Timestamp,
        end: Timestamp,
        symbol: Optional[Symbol] = None
    ) -> List[AveragePrice]:
        """
        Ejecuta el caso de uso.
        
        Args:
            start: Timestamp de inicio
            end: Timestamp de fin
            symbol: Símbolo opcional para filtrar
            
        Retorna:
            List[AveragePrice]: Lista de precios en el rango
            
        Raises:
            ValueError: Si el rango de tiempo es inválido
        """
        # Validar rango de tiempo
        if start >= end:
            raise ValueError("El timestamp de inicio debe ser anterior al de fin")
        
        # Obtener precios del repositorio
        prices = await self._repository.get_by_time_range(start, end, symbol)
        
        return prices

