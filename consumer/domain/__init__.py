"""
Domain layer - Capa de dominio.
Contiene las entidades, value objects, eventos y reglas de negocio.
No debe tener dependencias de infraestructura.
"""

from .entities.average_price import AveragePrice
from .value_objects.symbol import Symbol
from .value_objects.price import Price
from .events.price_updated_event import PriceUpdatedEvent
from .repositories.average_price_repository import IAveragePriceRepository
from .exceptions.domain_exceptions import (
    DomainException,
    InvalidSymbolError,
    InvalidPriceError,
    AveragePriceNotFoundError,
    RepositoryError,
    EventPublishError
)

__all__ = [
    # Entidades
    "AveragePrice",
    
    # Value Objects
    "Symbol",
    "Price",
    
    # Eventos
    "PriceUpdatedEvent",
    
    # Repositorios
    "IAveragePriceRepository",
    
    # Excepciones
    "DomainException",
    "InvalidSymbolError",
    "InvalidPriceError",
    "AveragePriceNotFoundError",
    "RepositoryError",
    "EventPublishError",
]