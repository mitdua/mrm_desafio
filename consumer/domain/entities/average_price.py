from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class AveragePrice(BaseModel):
    """
    Entidad de dominio que representa el precio promedio de un símbolo.
    Usa Pydantic para validación automática.
    """
    event_type: str
    event_time: datetime
    symbol: str
    interval: str
    average_price: float = Field(gt=0, description="Precio promedio debe ser mayor que 0")
    last_trade_time: datetime
    created_at: Optional[datetime] = Field(default_factory=lambda: datetime.now())
    
    
    @field_validator('symbol', mode="before")
    def normalize_symbol(cls, v):
        """
        Normaliza el símbolo a mayúsculas.
        
        Parámetros:
            v: Valor del símbolo
            
        Retorna:
            str: Símbolo en mayúsculas
        """
        if not v:
            raise ValueError("Symbol cannot be empty")
        return v.upper()
    
 
        
