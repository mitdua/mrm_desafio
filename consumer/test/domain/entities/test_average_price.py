"""
Tests para la entidad AveragePrice.
"""
import pytest
from datetime import datetime, timezone
from pydantic import ValidationError

from consumer.domain.entities.average_price import AveragePrice


class TestCreacionAveragePrice:
    """Tests para la creación de AveragePrice."""

    def test_crear_average_price_con_datos_validos(self):
        """Debe crear una entidad AveragePrice con datos válidos."""
        average_price = AveragePrice(
            event_type="avgPrice",
            event_time=datetime(2023, 11, 10, 12, 0, 0, tzinfo=timezone.utc),
            symbol="BTCUSDT",
            interval="5m",
            average_price=35000.50,
            last_trade_time=datetime(2023, 11, 10, 12, 0, 0, tzinfo=timezone.utc)
        )
        
        assert average_price.event_type == "avgPrice"
        assert average_price.symbol == "BTCUSDT"
        assert average_price.interval == "5m"
        assert average_price.average_price == 35000.50
        assert isinstance(average_price.event_time, datetime)
        assert isinstance(average_price.last_trade_time, datetime)

    def test_average_price_normaliza_symbol_a_mayusculas(self):
        """Debe normalizar el símbolo a mayúsculas."""
        average_price = AveragePrice(
            event_type="avgPrice",
            event_time=datetime.now(timezone.utc),
            symbol="btcusdt",
            interval="5m",
            average_price=35000.50,
            last_trade_time=datetime.now(timezone.utc)
        )
        
        assert average_price.symbol == "BTCUSDT"

    def test_average_price_created_at_por_defecto(self):
        """Debe asignar created_at automáticamente."""
        average_price = AveragePrice(
            event_type="avgPrice",
            event_time=datetime.now(timezone.utc),
            symbol="BTCUSDT",
            interval="5m",
            average_price=35000.50,
            last_trade_time=datetime.now(timezone.utc)
        )
        
        assert average_price.created_at is not None
        assert isinstance(average_price.created_at, datetime)

    def test_average_price_con_created_at_personalizado(self):
        """Debe permitir especificar created_at."""
        fecha_custom = datetime(2023, 1, 1, 12, 0, 0)
        average_price = AveragePrice(
            event_type="avgPrice",
            event_time=datetime.now(timezone.utc),
            symbol="BTCUSDT",
            interval="5m",
            average_price=35000.50,
            last_trade_time=datetime.now(timezone.utc),
            created_at=fecha_custom
        )
        
        assert average_price.created_at == fecha_custom

    def test_average_price_todos_los_campos_presentes(self):
        """Debe tener todos los campos requeridos."""
        average_price = AveragePrice(
            event_type="avgPrice",
            event_time=datetime.now(timezone.utc),
            symbol="ETHUSDT",
            interval="1m",
            average_price=2000.75,
            last_trade_time=datetime.now(timezone.utc)
        )
        
        assert hasattr(average_price, 'event_type')
        assert hasattr(average_price, 'event_time')
        assert hasattr(average_price, 'symbol')
        assert hasattr(average_price, 'interval')
        assert hasattr(average_price, 'average_price')
        assert hasattr(average_price, 'last_trade_time')
        assert hasattr(average_price, 'created_at')


class TestValidacionAveragePrice:
    """Tests para la validación de AveragePrice."""

    def test_average_price_lanza_error_con_symbol_vacio(self):
        """Debe lanzar error cuando el símbolo está vacío."""
        with pytest.raises(ValidationError) as excinfo:
            AveragePrice(
                event_type="avgPrice",
                event_time=datetime.now(timezone.utc),
                symbol="",
                interval="5m",
                average_price=35000.50,
                last_trade_time=datetime.now(timezone.utc)
            )
        
        assert "Symbol cannot be empty" in str(excinfo.value)

    def test_average_price_lanza_error_con_precio_negativo(self):
        """Debe lanzar error cuando el precio es negativo."""
        with pytest.raises(ValidationError) as excinfo:
            AveragePrice(
                event_type="avgPrice",
                event_time=datetime.now(timezone.utc),
                symbol="BTCUSDT",
                interval="5m",
                average_price=-100.0,
                last_trade_time=datetime.now(timezone.utc)
            )
        
        assert "greater than 0" in str(excinfo.value).lower()

    def test_average_price_lanza_error_con_precio_cero(self):
        """Debe lanzar error cuando el precio es cero (debe ser > 0)."""
        with pytest.raises(ValidationError) as excinfo:
            AveragePrice(
                event_type="avgPrice",
                event_time=datetime.now(timezone.utc),
                symbol="BTCUSDT",
                interval="5m",
                average_price=0.0,
                last_trade_time=datetime.now(timezone.utc)
            )
        
        assert "greater than 0" in str(excinfo.value).lower()


class TestIntervalosAveragePrice:
    """Tests para diferentes intervalos de AveragePrice."""

    @pytest.mark.parametrize("interval", [
        "1m", "3m", "5m", "15m", "30m",
        "1h", "2h", "4h", "6h", "8h", "12h",
        "1d", "3d", "1w", "1M"
    ])
    def test_average_price_con_diferentes_intervalos(self, interval):
        """Debe aceptar diferentes intervalos válidos."""
        average_price = AveragePrice(
            event_type="avgPrice",
            event_time=datetime.now(timezone.utc),
            symbol="BTCUSDT",
            interval=interval,
            average_price=35000.50,
            last_trade_time=datetime.now(timezone.utc)
        )
        
        assert average_price.interval == interval


class TestConversionFechasAveragePrice:
    """Tests para conversión de fechas en AveragePrice."""

    def test_average_price_con_datetime_timezone_aware(self):
        """Debe manejar datetime con timezone."""
        fecha = datetime(2023, 11, 10, 12, 0, 0, tzinfo=timezone.utc)
        average_price = AveragePrice(
            event_type="avgPrice",
            event_time=fecha,
            symbol="BTCUSDT",
            interval="5m",
            average_price=35000.50,
            last_trade_time=fecha
        )
        
        assert average_price.event_time == fecha
        assert average_price.last_trade_time == fecha

    def test_average_price_con_datetime_naive(self):
        """Debe manejar datetime sin timezone."""
        fecha = datetime(2023, 11, 10, 12, 0, 0)
        average_price = AveragePrice(
            event_type="avgPrice",
            event_time=fecha,
            symbol="BTCUSDT",
            interval="5m",
            average_price=35000.50,
            last_trade_time=fecha
        )
        
        assert average_price.event_time == fecha
        assert average_price.last_trade_time == fecha


class TestCasosRealesAveragePrice:
    """Tests con casos reales de AveragePrice."""

    def test_average_price_bitcoin_tipico(self):
        """Debe manejar un precio típico de Bitcoin."""
        average_price = AveragePrice(
            event_type="avgPrice",
            event_time=datetime.now(timezone.utc),
            symbol="BTCUSDT",
            interval="5m",
            average_price=42350.75,
            last_trade_time=datetime.now(timezone.utc)
        )
        
        assert average_price.symbol == "BTCUSDT"
        assert average_price.average_price > 0

    def test_average_price_ethereum_tipico(self):
        """Debe manejar un precio típico de Ethereum."""
        average_price = AveragePrice(
            event_type="avgPrice",
            event_time=datetime.now(timezone.utc),
            symbol="ETHUSDT",
            interval="1m",
            average_price=2250.50,
            last_trade_time=datetime.now(timezone.utc)
        )
        
        assert average_price.symbol == "ETHUSDT"
        assert average_price.average_price > 0

    def test_average_price_altcoin_precio_bajo(self):
        """Debe manejar precios bajos de altcoins."""
        average_price = AveragePrice(
            event_type="avgPrice",
            event_time=datetime.now(timezone.utc),
            symbol="DOGEUSDT",
            interval="5m",
            average_price=0.085,
            last_trade_time=datetime.now(timezone.utc)
        )
        
        assert average_price.symbol == "DOGEUSDT"
        assert average_price.average_price > 0
        assert average_price.average_price < 1

    def test_average_price_con_precision_alta(self):
        """Debe manejar precios con alta precisión decimal."""
        average_price = AveragePrice(
            event_type="avgPrice",
            event_time=datetime.now(timezone.utc),
            symbol="BTCUSDT",
            interval="5m",
            average_price=35000.123456,
            last_trade_time=datetime.now(timezone.utc)
        )
        
        assert average_price.average_price == 35000.123456

