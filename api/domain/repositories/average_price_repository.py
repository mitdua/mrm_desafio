"""
Average Price Repository interface
"""
from abc import ABC, abstractmethod
from typing import List, Optional

from api.domain.entities.average_price import AveragePrice
from api.domain.value_objects.timestamp import Timestamp
from api.domain.value_objects.symbol import Symbol

class IAveragePriceRepository(ABC):
    """
    Interfaz del repositorio para acceder a precios promedio.
    
    Define los contratos que deben cumplir las implementaciones
    concretas del repositorio en la capa de infraestructura.
    """
    
    @abstractmethod
    async def get_by_time_range(
        self,
        start: Timestamp,
        end: Timestamp,
        symbol: Optional[Symbol] = None
    ) -> List[AveragePrice]:
        """
        Obtiene precios entre dos timestamps.
        
        Args:
            start: Timestamp de inicio
            end: Timestamp de fin
            symbol: Símbolo opcional para filtrar
            
        Retorna:
            List[AveragePrice]: Lista de precios en el rango
        """
        pass
    
    @abstractmethod
    async def get_closest_to_timestamp(
        self,
        timestamp: Timestamp,
        symbol: Optional[str] = None
    ) -> Optional[AveragePrice]:
        """
        Obtiene el registro más cercano a un timestamp.
        
        Args:
            timestamp: Timestamp de referencia
            symbol: Símbolo opcional para filtrar
            
        Retorna:
            Optional[AveragePrice]: Precio más cercano o None
        """
        pass
    
    @abstractmethod
    async def get_latest(
        self,
        symbol: Optional[str] = None
    ) -> Optional[AveragePrice]:
        """
        Obtiene el precio más reciente.
        
        Args:
            symbol: Símbolo opcional para filtrar
            
        Retorna:
            Optional[AveragePrice]: Precio más reciente o None
        """
        pass

