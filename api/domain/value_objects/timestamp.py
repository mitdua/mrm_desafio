from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Union

class Timestamp(BaseModel):
    """
    Entidad de dominio que representa un timestamp.
    Acepta datetime, timestamps numéricos (int/float) o strings ISO 8601.
    """
    timestamp: datetime

    class Config:
        """Hace el value object inmutable."""
        frozen = True
        validate_assignment = True

    @field_validator('timestamp', mode='before')
    @classmethod
    def validate_timestamp(cls, v) -> datetime:
        """
        Valida y convierte el timestamp a datetime.
        
        Args:
            v: Puede ser datetime, int/float (timestamp Unix), o string ISO 8601
            
        Returns:
            datetime: El timestamp convertido a datetime
            
        Raises:
            ValueError: Si el valor no puede ser convertido a datetime válido
        """
        if isinstance(v, datetime):
            return v
        
        if isinstance(v, (int, float)):
            # Validar que el timestamp sea razonable (entre 1970 y 2100)
            if v < 0 or v > 4102444800:  # 4102444800 = 2100-01-01
                raise ValueError(
                    f"Timestamp {v} fuera de rango válido (1970-2100)"
                )
            return datetime.fromtimestamp(v)
        
        if isinstance(v, str):
            # Intentar parsear como ISO 8601 o timestamp numérico
            try:
                return datetime.fromisoformat(v.replace('Z', '+00:00'))
            except ValueError:
                # Intentar como timestamp numérico en string
                try:
                    timestamp_num = float(v)
                    if timestamp_num < 0 or timestamp_num > 4102444800:
                        raise ValueError(
                            f"Timestamp {timestamp_num} fuera de rango válido"
                        )
                    return datetime.fromtimestamp(timestamp_num)
                except (ValueError, OverflowError):
                    raise ValueError(
                        f"No se puede convertir '{v}' a datetime válido"
                    )
        
        raise ValueError(
            f"Tipo no soportado para timestamp: {type(v).__name__}. "
            f"Use datetime, int/float (Unix timestamp), o string ISO 8601"
        )
    def __eq__(self, other):
        """
        Compara si dos timestamps son iguales.
        """
        if isinstance(other, Timestamp):
            return self.timestamp == other.timestamp
        if isinstance(other, datetime):
            return self.timestamp == other
        return False
    
    def __lt__(self, other):
        """
        Compara si el timestamp es menor que otro.
        """
        if isinstance(other, Timestamp):
            return self.timestamp < other.timestamp
        if isinstance(other, datetime):
            return self.timestamp < other
        return NotImplemented
    
    def __le__(self, other):
        """
        Compara si el timestamp es menor o igual que otro.
        """
        if isinstance(other, Timestamp):
            return self.timestamp <= other.timestamp
        if isinstance(other, datetime):
            return self.timestamp <= other
        return NotImplemented
    
    def __gt__(self, other):
        """
        Compara si el timestamp es mayor que otro.
        """
        if isinstance(other, Timestamp):
            return self.timestamp > other.timestamp
        if isinstance(other, datetime):
            return self.timestamp > other
        return NotImplemented
    
    def __ge__(self, other):
        """
        Compara si el timestamp es mayor o igual que otro.
        """
        if isinstance(other, Timestamp):
            return self.timestamp >= other.timestamp
        if isinstance(other, datetime):
            return self.timestamp >= other
        return NotImplemented
    

