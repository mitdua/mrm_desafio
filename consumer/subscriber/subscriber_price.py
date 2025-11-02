from faststream import FastStream
from faststream.redis import StreamSub
from consumer.domain.events.price_updated_event import PriceUpdatedEvent
from consumer.domain.entities.average_price import AveragePrice
from consumer.domain.exceptions.domain_exceptions import ErrorInTask
from consumer.infra.persistence.repositories.postgres_average_price_repository import (
    PostgresAveragePriceRepository,
)
from consumer.application.use_cases.store_average_price import StoreAveragePriceUseCase
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)
from consumer.infra.config.di import container

logger = container.logger().get_logger()

broker = container.redis_broker()
app = FastStream(broker)

config = container.config()


@broker.subscriber(
    stream=StreamSub(
        config.faststream_topic, group="consumer", consumer="price_subscriber"
    )
)
@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=2, min=10, max=120),
    retry=retry_if_exception_type(ErrorInTask),
)
async def process_message(
    message: PriceUpdatedEvent,
) -> None:
    """
    Procesa mensajes de eventos de precio.
    
    Parámetros:
        message: Evento de precio actualizado
        
    Retorna:
        None
    """
    try:
        async with container.database_manager().get_session() as session:
            repository = PostgresAveragePriceRepository(
                session=session, logger=container.logger()
            )
            use_case = StoreAveragePriceUseCase(repository=repository)
            average_price = AveragePrice(
                symbol=message.symbol,
                average_price=message.average_price,
                interval=message.interval,
                event_time=message.event_time,
                event_type="avgPrice",
                created_at=message.occurred_on,
                last_trade_time=message.event_time,
            )
            await use_case.execute(average_price=average_price)

        logger.info(
            f"✅ Precio guardado en la base de datos: {message.symbol} | {message.average_price}"
        )
    except Exception as e:
        raise ErrorInTask(f"Error in task: {e}", original_error=e)
