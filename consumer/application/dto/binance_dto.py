from datetime import datetime
from typing import Dict, Any
from pydantic import BaseModel, Field, field_validator


class BinanceAveragePriceDTO(BaseModel):
    """
    DTO para mapear la respuesta de Binance WebSocket.
    Usa Pydantic para validación automática de datos externos.
    """
    event_type: str = Field(alias="e")
    event_time: int = Field(alias="E", description="Timestamp en milisegundos")
    symbol: str = Field(alias="s")
    interval: str = Field(alias="i")
    average_price: str = Field(alias="w")
    last_trade_time: int = Field(alias="T", description="Timestamp en milisegundos")
    
    class Config:
        """Permite usar alias para mapear campos de Binance."""
        populate_by_name = True
        allow_population_by_field_name = True

    @field_validator("event_time", 'last_trade_time', mode="before")
    def validate_timestamp(cls, v):
        """
        Valida que el timestamp sea positivo.
        
        Parámetros:
            v: Valor del timestamp a validar
            
        Retorna:
            int: Timestamp validado
        """
        if v < 0:
            raise ValueError("Timestamp must be positive")
        return v
    
    @classmethod
    def from_binance_payload(cls, payload: Dict[str, Any]) -> "BinanceAveragePriceDTO":
        """
        Crea un DTO desde el payload de Binance.
        
        Parámetros:
            payload: Diccionario con datos de Binance
            
        Retorna:
            BinanceAveragePriceDTO: DTO creado desde el payload
        """
        return cls(**payload)
    
    def to_entity_params(self) -> Dict[str, Any]:
        """
        Convierte el DTO a parámetros para crear una entidad de dominio.
        
        Retorna:
            Dict[str, Any]: Diccionario con parámetros para la entidad
        """
        return {
            "event_type": self.event_type,
            "event_time": datetime.fromtimestamp(self.event_time / 1000),
            "symbol": self.symbol,
            "interval": self.interval,
            "average_price": float(self.average_price),
            "last_trade_time": datetime.fromtimestamp(self.last_trade_time / 1000)
        }
