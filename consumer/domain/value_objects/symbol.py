from pydantic import BaseModel, field_validator


class Symbol(BaseModel):
    """
    Value Object que representa un símbolo de trading.
    Usa Pydantic para validación inmutable.
    """
    value: str
    
    class Config:
        """Hace el value object inmutable."""
        frozen = True
        validate_assignment = True
    
    @field_validator('value', mode="before")
    def validate_and_normalize(cls, v: str):
        """
        Valida, limpia y normaliza el símbolo.
        
        Limpia espacios, guiones, guiones bajos y otros caracteres especiales.
        Ejemplos:
            " BTC-USDT " -> "btcusdt"
            "BTC_USDT" -> "btcusdt"
            "BTC USDT" -> "btcusdt"
        
        Parámetros:
            v: Valor del símbolo
            
        Retorna:
            str: Símbolo normalizado
            
        Raises:
            ValueError: Si el símbolo está vacío o solo contiene caracteres especiales
        """
        if not v:
            raise ValueError("Symbol cannot be empty")
        
        # Limpiar espacios al inicio y final
        cleaned = v.strip()
        
        # Remover caracteres especiales comunes (guiones, guiones bajos, espacios, puntos, etc.)
        special_chars = ['-', '_', ' ', '.', '/', '\\', ':', ',']
        for char in special_chars:
            cleaned = cleaned.replace(char, '')
        
        # Validar que después de limpiar no esté vacío
        if not cleaned:
            raise ValueError("Symbol cannot be empty after removing special characters")
        
        # Normalizar a minúsculas
        normalized = cleaned.lower()
        
        return normalized
    
    def __str__(self) -> str:
        """
        Representa el símbolo como string.
        
        Retorna:
            str: Valor del símbolo
        """
        return self.value
