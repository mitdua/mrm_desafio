from abc import ABC, abstractmethod
from consumer.domain.events.price_updated_event import PriceUpdatedEvent


class IEventPublisher(ABC):
    """
    Interface abstracta para publicar eventos.
    Reemplaza el Protocol con ABC.
    """
    
    @abstractmethod
    async def publish(self, event: PriceUpdatedEvent) -> None:
        """
        Publica un evento al broker.
        
        Parámetros:
            event: Evento a publicar
            
        Retorna:
            None
        """
        raise NotImplementedError
    
    @abstractmethod
    async def close(self) -> None:
        """
        Cierra la conexión con el broker.
        
        Retorna:
            None
        """
        raise NotImplementedError

    @abstractmethod
    async def start(self) -> None:
        """
        Inicia el publisher.
        
        Retorna:
            None
        """
        raise NotImplementedError