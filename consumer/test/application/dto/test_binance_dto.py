"""
Tests para el DTO BinanceAveragePriceDTO.
"""
import pytest
from datetime import datetime
from pydantic import ValidationError

from consumer.application.dto.binance_dto import BinanceAveragePriceDTO


class TestCreacionBinanceDTO:
    """Tests para la creación del BinanceAveragePriceDTO."""

    def test_crear_dto_con_aliases_binance(self):
        """Debe crear DTO usando aliases de Binance."""
        dto = BinanceAveragePriceDTO(
            e="avgPrice",
            E=1699564800000,
            s="BTCUSDT",
            i="5m",
            w="35000.50",
            T=1699564800000
        )
        
        assert dto.event_type == "avgPrice"
        assert dto.event_time == 1699564800000
        assert dto.symbol == "BTCUSDT"
        assert dto.interval == "5m"
        assert dto.average_price == "35000.50"
        assert dto.last_trade_time == 1699564800000

    def test_crear_dto_con_nombres_campo(self):
        """Debe crear DTO usando nombres de campo."""
        dto = BinanceAveragePriceDTO(
            event_type="avgPrice",
            event_time=1699564800000,
            symbol="BTCUSDT",
            interval="5m",
            average_price="35000.50",
            last_trade_time=1699564800000
        )
        
        assert dto.event_type == "avgPrice"
        assert dto.symbol == "BTCUSDT"

    def test_crear_dto_desde_payload_binance(self, payload_binance_valido):
        """Debe crear DTO desde payload de Binance."""
        dto = BinanceAveragePriceDTO.from_binance_payload(payload_binance_valido)
        
        assert dto.event_type == "avgPrice"
        assert dto.symbol == "BTCUSDT"
        assert dto.interval == "5m"
        assert dto.average_price == "35000.50"


class TestValidacionBinanceDTO:
    """Tests para la validación del BinanceAveragePriceDTO."""

    def test_dto_lanza_error_con_timestamp_negativo_event_time(self):
        """Debe lanzar error cuando event_time es negativo."""
        with pytest.raises(ValidationError) as excinfo:
            BinanceAveragePriceDTO(
                e="avgPrice",
                E=-1000,
                s="BTCUSDT",
                i="5m",
                w="35000.50",
                T=1699564800000
            )
        
        assert "Timestamp must be positive" in str(excinfo.value)

    def test_dto_lanza_error_con_timestamp_negativo_last_trade_time(self):
        """Debe lanzar error cuando last_trade_time es negativo."""
        with pytest.raises(ValidationError) as excinfo:
            BinanceAveragePriceDTO(
                e="avgPrice",
                E=1699564800000,
                s="BTCUSDT",
                i="5m",
                w="35000.50",
                T=-1000
            )
        
        assert "Timestamp must be positive" in str(excinfo.value)

    def test_dto_acepta_timestamp_cero(self):
        """Debe aceptar timestamp en cero."""
        dto = BinanceAveragePriceDTO(
            e="avgPrice",
            E=0,
            s="BTCUSDT",
            i="5m",
            w="35000.50",
            T=0
        )
        
        assert dto.event_time == 0
        assert dto.last_trade_time == 0


class TestConversionBinanceDTO:
    """Tests para la conversión del BinanceAveragePriceDTO."""

    def test_dto_to_entity_params(self, binance_dto_valido):
        """Debe convertir DTO a parámetros de entidad."""
        params = binance_dto_valido.to_entity_params()
        
        assert "event_type" in params
        assert "event_time" in params
        assert "symbol" in params
        assert "interval" in params
        assert "average_price" in params
        assert "last_trade_time" in params

    def test_dto_convierte_timestamp_a_datetime(self, binance_dto_valido):
        """Debe convertir timestamps a datetime."""
        params = binance_dto_valido.to_entity_params()
        
        assert isinstance(params["event_time"], datetime)
        assert isinstance(params["last_trade_time"], datetime)

    def test_dto_convierte_precio_string_a_float(self, binance_dto_valido):
        """Debe convertir precio de string a float."""
        params = binance_dto_valido.to_entity_params()
        
        assert isinstance(params["average_price"], float)
        assert params["average_price"] == 35000.50

    def test_dto_conversion_timestamp_milisegundos(self):
        """Debe convertir correctamente timestamps en milisegundos."""
        dto = BinanceAveragePriceDTO(
            e="avgPrice",
            E=1699564800000,  # 2023-11-09 20:00:00 UTC
            s="BTCUSDT",
            i="5m",
            w="35000.50",
            T=1699564800000
        )
        params = dto.to_entity_params()
        
        # Verificar que el timestamp se convirtió correctamente
        assert params["event_time"].year == 2023
        assert params["event_time"].month == 11
        # El timestamp 1699564800 es 2023-11-09, no 2023-11-10
        assert params["event_time"].day == 9


class TestPayloadRealBinanceDTO:
    """Tests con payloads reales de Binance."""

    def test_dto_con_payload_real_btcusdt(self):
        """Debe manejar payload real de BTCUSDT."""
        payload = {
            "e": "avgPrice",
            "E": 1699564800123,
            "s": "BTCUSDT",
            "i": "5m",
            "w": "42350.75123456",
            "T": 1699564799999
        }
        dto = BinanceAveragePriceDTO.from_binance_payload(payload)
        
        assert dto.symbol == "BTCUSDT"
        assert dto.average_price == "42350.75123456"

    def test_dto_con_payload_real_ethusdt(self):
        """Debe manejar payload real de ETHUSDT."""
        payload = {
            "e": "avgPrice",
            "E": 1699564800123,
            "s": "ETHUSDT",
            "i": "1m",
            "w": "2250.50",
            "T": 1699564799999
        }
        dto = BinanceAveragePriceDTO.from_binance_payload(payload)
        
        assert dto.symbol == "ETHUSDT"
        assert dto.interval == "1m"

    def test_dto_con_precio_muy_pequeño(self):
        """Debe manejar precios muy pequeños (altcoins)."""
        payload = {
            "e": "avgPrice",
            "E": 1699564800123,
            "s": "DOGEUSDT",
            "i": "5m",
            "w": "0.085123",
            "T": 1699564799999
        }
        dto = BinanceAveragePriceDTO.from_binance_payload(payload)
        
        params = dto.to_entity_params()
        assert params["average_price"] == 0.085123

    def test_dto_con_precio_muy_grande(self):
        """Debe manejar precios muy grandes."""
        payload = {
            "e": "avgPrice",
            "E": 1699564800123,
            "s": "BTCUSDT",
            "i": "5m",
            "w": "99999.99",
            "T": 1699564799999
        }
        dto = BinanceAveragePriceDTO.from_binance_payload(payload)
        
        params = dto.to_entity_params()
        assert params["average_price"] == 99999.99


class TestIntervalosDTO:
    """Tests para diferentes intervalos en BinanceAveragePriceDTO."""

    @pytest.mark.parametrize("interval", [
        "1m", "3m", "5m", "15m", "30m",
        "1h", "2h", "4h", "6h", "8h", "12h",
        "1d", "3d", "1w", "1M"
    ])
    def test_dto_con_diferentes_intervalos(self, interval):
        """Debe aceptar diferentes intervalos válidos."""
        dto = BinanceAveragePriceDTO(
            e="avgPrice",
            E=1699564800000,
            s="BTCUSDT",
            i=interval,
            w="35000.50",
            T=1699564800000
        )
        
        assert dto.interval == interval


class TestCamposPrecioDTO:
    """Tests para el campo de precio en BinanceAveragePriceDTO."""

    def test_dto_precio_como_string(self):
        """Debe mantener el precio como string."""
        dto = BinanceAveragePriceDTO(
            e="avgPrice",
            E=1699564800000,
            s="BTCUSDT",
            i="5m",
            w="35000.50",
            T=1699564800000
        )
        
        assert isinstance(dto.average_price, str)
        assert dto.average_price == "35000.50"

    def test_dto_precio_con_muchos_decimales(self):
        """Debe mantener precisión de decimales en string."""
        dto = BinanceAveragePriceDTO(
            e="avgPrice",
            E=1699564800000,
            s="BTCUSDT",
            i="5m",
            w="35000.12345678",
            T=1699564800000
        )
        
        assert dto.average_price == "35000.12345678"
        
        # Al convertir a entidad, debe mantener precisión
        params = dto.to_entity_params()
        assert params["average_price"] == 35000.12345678

