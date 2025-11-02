from decimal import Decimal
from pydantic import BaseModel, Field


class Price(BaseModel):
    """
    Value Object que representa un precio.
    Usa Decimal para evitar problemas de precisión con floats.
    """
    amount: Decimal = Field(ge=0, description="El monto no puede ser negativo")
    
    def __str__(self) -> str:
        """
        Representa el precio como string.
        
        Retorna:
            str: Precio formateado
        """
        return f"{self.amount}"