"""
Fixtures compartidos para todos los tests del módulo consumer.
"""
import pytest
from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import AsyncMock, Mock, MagicMock

from consumer.domain.value_objects.symbol import Symbol
from consumer.domain.value_objects.price import Price
from consumer.domain.entities.average_price import AveragePrice
from consumer.domain.events.price_updated_event import PriceUpdatedEvent
from consumer.application.dto.binance_dto import BinanceAveragePriceDTO


# ==================== FIXTURES DE DATOS ====================

@pytest.fixture
def payload_binance_valido():
    """Payload válido de Binance WebSocket."""
    return {
        "e": "avgPrice",
        "E": 1699564800000,  # timestamp en milisegundos
        "s": "BTCUSDT",
        "i": "5m",
        "w": "35000.50",
        "T": 1699564800000
    }


@pytest.fixture
def binance_dto_valido(payload_binance_valido):
    """DTO válido de Binance."""
    return BinanceAveragePriceDTO.from_binance_payload(payload_binance_valido)


@pytest.fixture
def entidad_average_price_valida():
    """Entidad AveragePrice válida."""
    return AveragePrice(
        event_type="avgPrice",
        event_time=datetime(2023, 11, 10, 12, 0, 0, tzinfo=timezone.utc),
        symbol="BTCUSDT",
        interval="5m",
        average_price=35000.50,
        last_trade_time=datetime(2023, 11, 10, 12, 0, 0, tzinfo=timezone.utc)
    )


@pytest.fixture
def evento_price_updated_valido():
    """Evento PriceUpdatedEvent válido."""
    return PriceUpdatedEvent(
        symbol="BTCUSDT",
        average_price=35000.50,
        interval="5m",
        event_time=datetime(2023, 11, 10, 12, 0, 0, tzinfo=timezone.utc)
    )


@pytest.fixture
def symbol_valido():
    """Symbol válido."""
    return Symbol(value="btcusdt")


@pytest.fixture
def price_valido():
    """Price válido."""
    return Price(amount=Decimal("35000.50"))


# ==================== MOCKS ====================

@pytest.fixture
def mock_event_publisher():
    """Mock del event publisher."""
    mock = AsyncMock()
    mock.publish = AsyncMock()
    mock.close = AsyncMock()
    mock.start = AsyncMock()
    return mock


@pytest.fixture
def mock_repository():
    """Mock del repositorio."""
    mock = AsyncMock()
    mock.save = AsyncMock()
    return mock


@pytest.fixture
def mock_logger():
    """Mock del logger."""
    mock = Mock()
    mock.get_logger = Mock(return_value=Mock())
    logger_instance = mock.get_logger()
    logger_instance.info = Mock()
    logger_instance.error = Mock()
    logger_instance.debug = Mock()
    logger_instance.warning = Mock()
    return mock


@pytest.fixture
def mock_database_session():
    """Mock de la sesión de base de datos."""
    mock = Mock()
    mock.add = Mock()
    mock.commit = Mock()
    mock.rollback = Mock()
    mock.close = Mock()
    mock.flush = Mock()
    return mock


@pytest.fixture
def mock_redis_broker():
    """Mock del broker de Redis."""
    mock = AsyncMock()
    mock.publish = AsyncMock(return_value=1)
    mock.start = AsyncMock()
    mock.stop = AsyncMock()
    return mock


@pytest.fixture
def mock_settings():
    """Mock de settings."""
    mock = Mock()
    mock.binance_wss_url = "wss://stream.binance.com:9443/ws"
    mock.binance_symbols_list = ["btcusdt", "ethusdt"]
    mock.binance_stream = "avgPrice"
    mock.reconnect_interval = 5
    mock.max_reconnect_attempts = 10
    mock.faststream_topic = "binance_prices"
    mock.redis_host = "localhost"
    mock.redis_port = 6379
    mock.redis_dsn = "redis://localhost:6379/0"
    mock.postgres_dsn = "postgresql+psycopg2://user:pass@localhost:5432/db"
    return mock


