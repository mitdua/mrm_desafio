"""
Price Response DTOs
"""
from datetime import datetime
from typing import List
from pydantic import BaseModel, Field


class PriceResponse(BaseModel):
    """
    DTO para respuesta de precio individual.
    """
    id: int = Field(..., description="ID del registro")
    event_type: str = Field(..., description="Tipo de evento")
    event_time: datetime = Field(..., description="Timestamp del evento")
    symbol: str = Field(..., description="Símbolo del par (ej: BTCUSDT)")
    interval: str = Field(..., description="Intervalo de tiempo")
    average_price: float = Field(..., description="Precio promedio")
    last_trade_time: datetime = Field(..., description="Tiempo del último trade")
    created_at: datetime = Field(..., description="Timestamp de creación")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "event_type": "avgPrice",
                "event_time": "2025-10-31T12:00:00Z",
                "symbol": "BTCUSDT",
                "interval": "1m",
                "average_price": 50000.50,
                "last_trade_time": "2025-10-31T12:00:00Z",
                "created_at": "2025-10-31T12:00:01Z"
            }
        }


class PriceListResponse(BaseModel):
    """
    DTO para respuesta de lista de precios.
    """
    count: int = Field(..., description="Número de registros")
    prices: List[PriceResponse] = Field(..., description="Lista de precios")
    
    class Config:
        json_schema_extra = {
            "example": {
                "count": 2,
                "prices": [
                    {
                        "id": 1,
                        "event_type": "avgPrice",
                        "event_time": "2025-10-31T12:00:00Z",
                        "symbol": "BTCUSDT",
                        "interval": "1m",
                        "average_price": 50000.50,
                        "last_trade_time": "2025-10-31T12:00:00Z",
                        "created_at": "2025-10-31T12:00:01Z"
                    }
                ]
            }
        }


class ErrorResponse(BaseModel):
    """
    DTO para respuesta de error.
    """
    error: str = Field(..., description="Mensaje de error")
    detail: str = Field(None, description="Detalle del error")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "Not Found",
                "detail": "No se encontraron registros"
            }
        }

