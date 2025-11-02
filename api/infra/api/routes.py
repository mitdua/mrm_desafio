"""
API Routes
"""
import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from api.application.dto.price_response import (
    PriceResponse,
    PriceListResponse,
    ErrorResponse,
)
from api.infra.config.di import container

from api.domain.value_objects.timestamp import Timestamp
from api.domain.value_objects.symbol import Symbol

router = APIRouter(prefix="/prices", tags=["prices"])


def get_logger():
    """
    Dependency para obtener el logger.
    """
    return container.logger().get_logger()


async def get_prices_by_range_use_case():
    """
    Dependency para obtener el caso de uso de precios por rango de tiempo.
    """
    return container.get_prices_by_range_use_case()


async def get_latest_price_use_case():
    """
    Dependency para obtener el caso de uso de precios más recientes.
    """
    return container.get_latest_price_use_case()


async def get_closest_price_use_case():
    """
    Dependency para obtener el caso de uso de precios más cercanos.
    """
    return container.get_closest_price_use_case()


async def get_redis_service_cache():
    """
    Dependency para obtener el servicio de caché de Redis.
    """
    return container.redis_service_cache()


async def get_settings():
    """
    Dependency para obtener la configuración.
    """
    return container.config()


@router.get(
    "",
    response_model=PriceListResponse,
    summary="Obtener precios por rango de tiempo",
    description="Retorna todos los precios entre dos timestamps",
    responses={
        200: {"description": "Lista de precios encontrados"},
        400: {"model": ErrorResponse, "description": "Parámetros inválidos"},
        404: {"model": ErrorResponse, "description": "No se encontraron registros"},
    },
)
async def get_prices_by_range(
    start: str = Query(
        ...,
        description="Timestamp de inicio (ISO 8601)",
        example="2025-10-31T00:00:00Z",
    ),
    end: str = Query(
        ..., description="Timestamp de fin (ISO 8601)", example="2025-10-31T23:59:59Z"
    ),
    symbol: Optional[str] = Query(
        default="BTCUSDT",
        description="Símbolo para filtrar (ej: BTCUSDT)",
        example="BTCUSDT",
    ),
    use_case= Depends(get_prices_by_range_use_case),
    logger = Depends(get_logger),
    redis_service_cache = Depends(get_redis_service_cache),
    settings = Depends(get_settings),
):
    """
    Obtiene precios entre dos timestamps.

    Args:
        start: Timestamp de inicio
        end: Timestamp de fin
        symbol: Símbolo opcional para filtrar
        repository: Repositorio de precios
        logger: Logger
        redis_service_cache: Servicio de caché de Redis
        settings: Configuración
    Returns:
        PriceListResponse: Lista de precios encontrados

    Raises:
        HTTPException: Si hay errores de validación o no hay datos
    """
    try:
        logger.info(f"GET /prices?start={start}&end={end}&symbol={symbol}")

        key_cache = f"prices_by_range_{start}_{end}_{symbol}"
        value_cache = redis_service_cache.get(key_cache)
        if value_cache:
            logger.info(f"Found prices in cache")
            return PriceListResponse(**json.loads(value_cache))

        _start = Timestamp(timestamp=start)
        _end = Timestamp(timestamp=end)
        _symbol = Symbol(value=symbol)

        # Ejecutar caso de uso
        prices = await use_case.execute(_start, _end, _symbol)

        # Validar que hay resultados
        if not prices:
            logger.warning(f"No prices found for range {start} to {end}")
            raise HTTPException(
                status_code=404,
                detail="No se encontraron registros en el rango especificado",
            )

        # Convertir a DTOs
        price_responses = [PriceResponse(**price.model_dump()) for price in prices]
        logger.info(f"Found {len(price_responses)} prices")        
        response = PriceListResponse(count=len(price_responses), prices=price_responses)
        
        # Almacenar en caché
        redis_service_cache.set(
            key=key_cache,
            value=response.model_dump_json(),
            ttl=settings.redis_cache_ttl,
        )

        return response

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.get(
    "/latest",
    response_model=PriceResponse,
    summary="Obtener precio más reciente",
    description="Retorna el precio más reciente almacenado",
    responses={
        200: {"description": "Precio más reciente"},
        404: {"model": ErrorResponse, "description": "No se encontraron registros"},
    },
)
async def get_latest_price(
    symbol: Optional[str] = Query(
        default="BTCUSDT", description="Símbolo para filtrar (ej: BTCUSDT)", example="BTCUSDT"
    ),
    use_case = Depends(get_latest_price_use_case),
    logger = Depends(get_logger),
):
    """
    Obtiene el precio más reciente.

    Args:
        symbol: Símbolo opcional para filtrar
        repository: Repositorio de precios

    Returns:
        PriceResponse: Precio más reciente

    Raises:
        HTTPException: Si no hay datos
    """
    try:
        logger.info(f"GET /prices/latest?symbol={symbol}")

        _symbol = Symbol(value=symbol)
        price = await use_case.execute(_symbol)

        # Validar que existe
        if not price:
            logger.warning("No latest price found")
            raise HTTPException(status_code=404, detail="No se encontraron registros")

        logger.info(f"Found latest price: {price.id}")

        return PriceResponse(**price.model_dump())

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Error interno del servidor")


@router.get(
    "/{timestamp}",
    response_model=PriceResponse,
    summary="Obtener precio más cercano a un timestamp",
    description="Retorna el registro más cercano a un timestamp específico",
    responses={
        200: {"description": "Precio más cercano"},
        404: {"model": ErrorResponse, "description": "No se encontraron registros"},
    },
)
async def get_closest_price(
    timestamp: str,
    symbol: Optional[str] = Query(
        default="BTCUSDT", description="Símbolo para filtrar (ej: BTCUSDT)", example="BTCUSDT"
    ),
    use_case = Depends(get_closest_price_use_case),
    logger = Depends(get_logger),
    redis_service_cache = Depends(get_redis_service_cache),
    settings = Depends(get_settings),
):
    """
    Obtiene el precio más cercano a un timestamp.

    Args:
        timestamp: Timestamp de referencia
        symbol: Símbolo opcional para filtrar
        repository: Repositorio de precios

    Returns:
        PriceResponse: Precio más cercano

    Raises:
        HTTPException: Si no hay datos
    """
    try:
        logger.info(f"GET /prices/{timestamp}?symbol={symbol}")
        _timestamp = Timestamp(timestamp=timestamp)
        _symbol = Symbol(value=symbol)

        key_cache = f"closest_price_{timestamp}_{symbol}"
        value_cache = redis_service_cache.get(key_cache)
        if value_cache:
            logger.info(f"Found closest price in cache")
            return PriceResponse(**json.loads(value_cache))

        # Ejecutar caso de uso
        price = await use_case.execute(_timestamp, _symbol)

        # Validar que existe
        if not price:
            logger.warning(f"No price found close to {timestamp}")
            raise HTTPException(status_code=404, detail="No se encontraron registros")

        logger.info(f"Found closest price: {price.id}")
        response = PriceResponse(**price.model_dump())

        # Almacenar en caché
        redis_service_cache.set(
            key=key_cache,
            value=response.model_dump_json(),
            ttl=settings.redis_cache_ttl,
        )

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Error interno del servidor")
