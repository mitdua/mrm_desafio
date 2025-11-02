from abc import ABC, abstractmethod

from consumer.domain.entities.average_price import AveragePrice
from consumer.domain.events.price_updated_event import PriceUpdatedEvent
from consumer.domain.exceptions.domain_exceptions import InvalidPriceError
from consumer.application.dto.binance_dto import BinanceAveragePriceDTO
from consumer.application.services.event_publisher import IEventPublisher




class IProcessAveragePriceUseCase(ABC):
    """Interface para procesar precios promedio."""
    
    @abstractmethod
    async def execute(self, binance_dto: BinanceAveragePriceDTO) -> AveragePrice:
        """
        Procesa el precio promedio de Binance.
        
        Parámetros:
            binance_dto: DTO con datos de Binance
            
        Retorna:
            AveragePrice: Entidad de dominio creada
        """
        raise NotImplementedError




class ProcessAveragePriceUseCase(IProcessAveragePriceUseCase):
    """
    Caso de uso para procesar datos de precio promedio desde Binance.
    """
    
    def __init__(
        self,
        event_publisher: IEventPublisher,        
    ):
        """
        Inicializa el caso de uso.
        
        Parámetros:
            event_publisher: Publicador de eventos
        """
        self.event_publisher = event_publisher

    async def execute(self, binance_dto: BinanceAveragePriceDTO) -> AveragePrice:
        """
        Procesa el precio promedio de Binance y publica evento.
        
        Parámetros:
            binance_dto: DTO con datos de Binance
            
        Retorna:
            AveragePrice: Entidad de dominio creada
        """
        try:
            average_price = AveragePrice(
                **binance_dto.to_entity_params()
            )
                        
            event = PriceUpdatedEvent(               
                symbol=average_price.symbol,
                average_price=average_price.average_price,
                interval=average_price.interval,
                event_time=average_price.event_time
            )
            
            await self.event_publisher.publish(event)
           
            return average_price
            
        except Exception as e:        
            raise InvalidPriceError(f"Error processing price: {str(e)}")