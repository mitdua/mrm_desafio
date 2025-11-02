from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime
from consumer.domain.entities.average_price import AveragePrice


class IAveragePriceRepository(ABC):
    """
    Interface abstracta del repositorio de precios promedio.
    Define el contrato que debe implementar cualquier repositorio concreto.
    """

    @abstractmethod
    async def save(self, average_price: AveragePrice) -> None:
        """
        Guarda un precio promedio en el repositorio.
        
        Parámetros:
            average_price: Entidad de precio promedio
            
        Retorna:
            None
        """
        raise NotImplementedError

