import asyncio
from consumer.infra.config.di import container
from consumer.subscriber.subscriber_price import app as subscriber_app

logger = container.logger().get_logger()
settings = container.config()


async def run_producer():
    """
    Ejecuta el producer de Binance.
    
    Retorna:
        None
    """
    producer = container.binance_price_producer()
    try:
        await producer.start()
    except Exception as e:
        logger.error(f"❌ Error en producer: {e}")
        raise


async def run_subscriber():
    """
    Ejecuta el subscriber de FastStream.
    
    Retorna:
        None
    """
    try:
        await asyncio.sleep(5)
        await subscriber_app.run()
    except Exception as e:
        logger.error(f"❌ Error en subscriber: {e}")
        raise


async def main():
    """
    Función principal que ejecuta ambos servicios concurrentemente.
    
    Retorna:
        None
    """
    try:
        await asyncio.gather(
            run_producer(),
            run_subscriber(),
        )
    except KeyboardInterrupt:
        logger.info("⚠️ Interrupción manual, deteniendo...")
    except Exception as e:
        logger.error(f"❌ Error en main: {e}")        
 


if __name__ == "__main__":
    asyncio.run(main())
