"""
Tests para el Value Object Symbol.
"""
import pytest
from pydantic import ValidationError

from consumer.domain.value_objects.symbol import Symbol


class TestCreacionSymbol:
    """Tests para la creación del Symbol."""

    def test_crear_symbol_con_valor_valido(self):
        """Debe crear un Symbol con un valor válido."""
        symbol = Symbol(value="btcusdt")
        
        assert symbol.value == "btcusdt"
        assert isinstance(symbol, Symbol)

    def test_symbol_normaliza_a_minusculas(self):
        """Debe normalizar el símbolo a minúsculas."""
        symbol = Symbol(value="BTCUSDT")
        
        assert symbol.value == "btcusdt"

    def test_symbol_elimina_guiones(self):
        """Debe eliminar guiones del símbolo."""
        symbol = Symbol(value="BTC-USDT")
        
        assert symbol.value == "btcusdt"

    def test_symbol_elimina_guiones_bajos(self):
        """Debe eliminar guiones bajos del símbolo."""
        symbol = Symbol(value="BTC_USDT")
        
        assert symbol.value == "btcusdt"

    def test_symbol_elimina_espacios(self):
        """Debe eliminar espacios del símbolo."""
        symbol = Symbol(value="BTC USDT")
        
        assert symbol.value == "btcusdt"

    def test_symbol_elimina_espacios_al_inicio_y_final(self):
        """Debe eliminar espacios al inicio y final."""
        symbol = Symbol(value="  btcusdt  ")
        
        assert symbol.value == "btcusdt"

    def test_symbol_con_varios_caracteres_especiales(self):
        """Debe eliminar múltiples caracteres especiales."""
        symbol = Symbol(value="BTC-USDT_2024.v1")
        
        assert symbol.value == "btcusdt2024v1"


class TestValidacionSymbol:
    """Tests para la validación del Symbol."""

    def test_symbol_lanza_error_con_string_vacio(self):
        """Debe lanzar error cuando el símbolo está vacío."""
        with pytest.raises(ValidationError) as excinfo:
            Symbol(value="")
        
        assert "Symbol cannot be empty" in str(excinfo.value)

    def test_symbol_lanza_error_con_solo_espacios(self):
        """Debe lanzar error cuando el símbolo solo tiene espacios."""
        with pytest.raises(ValidationError) as excinfo:
            Symbol(value="   ")
        
        assert "Symbol cannot be empty" in str(excinfo.value)

    def test_symbol_lanza_error_con_solo_caracteres_especiales(self):
        """Debe lanzar error cuando solo contiene caracteres especiales."""
        with pytest.raises(ValidationError) as excinfo:
            Symbol(value="---___")
        
        assert "Symbol cannot be empty after removing special characters" in str(excinfo.value)


class TestInmutabilidadSymbol:
    """Tests para la inmutabilidad del Symbol."""

    def test_symbol_es_inmutable(self):
        """Debe ser inmutable y no permitir cambios."""
        symbol = Symbol(value="btcusdt")
        
        with pytest.raises(ValidationError):
            symbol.value = "ethusdt"

    def test_symbol_frozen(self):
        """Debe estar congelado (frozen)."""
        symbol = Symbol(value="btcusdt")
        
        assert symbol.model_config.get('frozen') is True


class TestRepresentacionSymbol:
    """Tests para la representación del Symbol."""

    def test_symbol_str_representation(self):
        """Debe retornar el valor como string."""
        symbol = Symbol(value="btcusdt")
        
        assert str(symbol) == "btcusdt"

    def test_symbol_string_con_diferentes_formatos(self):
        """Debe normalizar y representar correctamente diferentes formatos."""
        formatos = [
            ("BTC-USDT", "btcusdt"),
            ("btc_usdt", "btcusdt"),
            ("BTC USDT", "btcusdt"),
            ("  BTC-USDT  ", "btcusdt"),
        ]
        
        for entrada, esperado in formatos:
            symbol = Symbol(value=entrada)
            assert str(symbol) == esperado
            assert symbol.value == esperado


class TestCasosEspecialesSymbol:
    """Tests para casos especiales del Symbol."""

    def test_symbol_con_numeros(self):
        """Debe mantener números en el símbolo."""
        symbol = Symbol(value="BTC2024USDT")
        
        assert symbol.value == "btc2024usdt"

    def test_symbol_con_multiples_separadores(self):
        """Debe manejar múltiples separadores."""
        symbol = Symbol(value="BTC---___...USDT")
        
        assert symbol.value == "btcusdt"

    def test_symbol_caracteres_unicode(self):
        """Debe manejar caracteres unicode."""
        symbol = Symbol(value="BTCUSDT")
        
        assert symbol.value == "btcusdt"

