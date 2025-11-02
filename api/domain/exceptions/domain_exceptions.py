from typing import Optional



class DomainException(Exception):
    """Excepción base para el dominio."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)



class RedisConnectionError(DomainException):
    """Se lanza cuando no se puede conectar a Redis."""
    
    def __init__(self, message: str):
        self.message = message
        super().__init__(
            message=f"Redis connection error: {message}",
        )   
    

class RedisGetError(DomainException):
    """Se lanza cuando no se puede obtener un valor de Redis."""
    
    def __init__(self, message: str):
        self.message = message
        super().__init__(
            message=f"Redis get error: {message}",
        )

class RedisSetError(DomainException):
    """Se lanza cuando no se puede establecer un valor en Redis."""
    
    def __init__(self, message: str):
        self.message = message
        super().__init__(
            message=f"Redis set error: {message}",
        )