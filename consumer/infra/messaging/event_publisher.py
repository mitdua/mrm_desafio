from typing import Optional
from faststream.redis import RedisBroker

from consumer.application.services.event_publisher import IEventPublisher
from consumer.domain.events.price_updated_event import PriceUpdatedEvent
from consumer.domain.exceptions.domain_exceptions import EventPublishError
from consumer.infra.config.logger import ILogger



class RedisEventPublisher(IEventPublisher):
    """
    Implementación concreta del publisher de eventos usando Redis.
    """
    
    def __init__(self, redis_broker: RedisBroker, topic: str, logger: Optional[ILogger] = None):
        """
        Inicializa el publisher de Redis.
        
        Parámetros:
            redis_broker: Broker de Redis
            topic: Canal de publicación
            logger: Logger configurado
        """
        self.redis_broker = redis_broker
        self.topic = topic
        self.logger = logger.get_logger()
        
    async def publish(self, event: PriceUpdatedEvent) -> None:
        """
        Publica un evento a Redis.
        
        Parámetros:
            event: Evento de dominio
            
        Retorna:
            None
        """
        try:           
            subscribers = await self.redis_broker.publish(
                stream=self.topic,
                message=event.model_dump()
            )
            
            self.logger.info(
                f"📣 Evento publicado: {event.event_type} | "
                f"Symbol: {event.symbol} | Price: {event.average_price} | "
                f"Subscribers: {subscribers}"
            )
            
        except Exception as e:
            self.logger.error(f"❌ Error publicando evento: {e}")
            raise EventPublishError(
                event_type=event.event_type,
                reason=str(e)
            )
    
    
    async def close(self) -> None:
        """
        Cierra la conexión con Redis.
        
        Retorna:
            None
        """
        await self.redis_broker.stop()

    async def start(self) -> None:
        """
        Inicia el publisher.
        
        Retorna:
            None
        """
        await self.redis_broker.start()