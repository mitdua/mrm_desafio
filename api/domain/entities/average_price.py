"""
Average Price entity
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class AveragePrice(BaseModel):
    """
    Entidad de dominio que representa un precio promedio.
    
    Esta entidad es inmutable y representa el concepto de negocio
    de un precio promedio en un momento determinado.
    """
    model_config = ConfigDict(frozen=True)
    
    id: Optional[int] = None
    event_type: str
    event_time: datetime
    symbol: str
    interval: str
    average_price: float
    last_trade_time: datetime
    created_at: datetime
    


