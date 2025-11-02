from datetime import datetime, timezone
from pydantic import BaseModel, Field


class PriceUpdatedEvent(BaseModel):
    """
    Evento de dominio que se dispara cuando se actualiza un precio.
    Usa Pydantic para validación y serialización automática.
    """   
    occurred_on: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    symbol: str
    average_price: float = Field(gt=0)
    interval: str
    event_time: datetime
    event_type: str = Field(default="PriceUpdatedEvent")
    
    class Config:
        """Configuración de Pydantic."""
        validate_assignment = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
        }
    
