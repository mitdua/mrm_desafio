from typing import Optional


class DomainException(Exception):
    """Excepción base para el dominio."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class InvalidSymbolError(DomainException):
    """Se lanza cuando un símbolo no es válido."""

    def __init__(self, symbol: str):
        self.symbol = symbol
        super().__init__(message=f"Invalid symbol: {symbol}", code="INVALID_SYMBOL")


class InvalidPriceError(DomainException):
    """Se lanza cuando un precio no es válido."""

    def __init__(self, message: str):
        super().__init__(message=f"Invalid price: {message}", code="INVALID_PRICE")


class AveragePriceNotFoundError(DomainException):
    """Se lanza cuando no se encuentra un precio promedio."""

    def __init__(self, identifier: str):
        super().__init__(
            message=f"Average price not found: {identifier}",
            code="AVERAGE_PRICE_NOT_FOUND",
        )


class RepositoryError(DomainException):
    """Se lanza cuando hay un error en el repositorio."""

    def __init__(self, message: str, original_error: Optional[Exception] = None):

        super().__init__(
            message=f"Repository error: {message}", code="REPOSITORY_ERROR"
        )


class EventPublishError(DomainException):
    """Se lanza cuando hay un error al publicar un evento."""

    def __init__(self, event_type: str, reason: str):

        super().__init__(
            message=f"Failed to publish event {event_type}: {reason}",
            code="EVENT_PUBLISH_ERROR",
        )


class ErrorInTask(DomainException):
    """Se lanza cuando hay un error en una tarea."""

    def __init__(self, message: str, original_error: Optional[Exception] = None):
        super().__init__(message=f"Error in task: {message}", code="ERROR_IN_TASK")
