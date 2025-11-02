"""
Tests para el Value Object Price.
"""
import pytest
from decimal import Decimal
from pydantic import ValidationError

from consumer.domain.value_objects.price import Price


class TestCreacionPrice:
    """Tests para la creación del Price."""

    def test_crear_price_con_valor_valido(self):
        """Debe crear un Price con un valor válido."""
        price = Price(amount=Decimal("100.50"))
        
        assert price.amount == Decimal("100.50")
        assert isinstance(price.amount, Decimal)

    def test_crear_price_desde_entero(self):
        """Debe crear un Price desde un entero."""
        price = Price(amount=100)
        
        assert price.amount == Decimal("100")

    def test_crear_price_desde_float(self):
        """Debe crear un Price desde un float."""
        price = Price(amount=100.50)
        
        assert price.amount == Decimal("100.50")

    def test_crear_price_desde_string(self):
        """Debe crear un Price desde un string."""
        price = Price(amount="100.50")
        
        assert price.amount == Decimal("100.50")

    def test_crear_price_con_cero(self):
        """Debe crear un Price con valor cero."""
        price = Price(amount=0)
        
        assert price.amount == Decimal("0")

    def test_crear_price_con_alta_precision(self):
        """Debe mantener alta precisión decimal."""
        price = Price(amount=Decimal("100.123456789"))
        
        assert price.amount == Decimal("100.123456789")


class TestValidacionPrice:
    """Tests para la validación del Price."""

    def test_price_lanza_error_con_valor_negativo(self):
        """Debe lanzar error cuando el precio es negativo."""
        with pytest.raises(ValidationError) as excinfo:
            Price(amount=-100)
        
        assert "greater than or equal to 0" in str(excinfo.value).lower()

    def test_price_lanza_error_con_decimal_negativo(self):
        """Debe lanzar error con Decimal negativo."""
        with pytest.raises(ValidationError) as excinfo:
            Price(amount=Decimal("-50.25"))
        
        assert "greater than or equal to 0" in str(excinfo.value).lower()


class TestRepresentacionPrice:
    """Tests para la representación del Price."""

    def test_price_str_representation(self):
        """Debe retornar el valor como string."""
        price = Price(amount=Decimal("100.50"))
        
        assert str(price) == "100.50"

    def test_price_str_con_entero(self):
        """Debe representar enteros sin decimales."""
        price = Price(amount=100)
        
        assert str(price) == "100"

    def test_price_str_con_cero(self):
        """Debe representar cero correctamente."""
        price = Price(amount=0)
        
        assert str(price) == "0"


class TestPrecisionPrice:
    """Tests para la precisión del Price."""

    def test_price_mantiene_precision_decimal(self):
        """Debe mantener la precisión decimal exacta."""
        price = Price(amount=Decimal("0.00000001"))
        
        assert price.amount == Decimal("0.00000001")

    def test_price_precision_alta_con_float(self):
        """Debe manejar floats con precisión."""
        # Los floats pueden tener problemas de precisión,
        # pero Decimal los maneja correctamente
        price = Price(amount=0.1)
        
        assert isinstance(price.amount, Decimal)

    def test_price_con_muchos_decimales(self):
        """Debe manejar precios con muchos decimales."""
        price = Price(amount=Decimal("35000.12345678"))
        
        assert price.amount == Decimal("35000.12345678")


class TestOperacionesPrice:
    """Tests para operaciones con Price."""

    def test_price_comparacion_igualdad(self):
        """Debe comparar precios por igualdad."""
        price1 = Price(amount=Decimal("100"))
        price2 = Price(amount=Decimal("100"))
        
        assert price1.amount == price2.amount

    def test_price_diferentes_valores(self):
        """Debe distinguir precios diferentes."""
        price1 = Price(amount=Decimal("100"))
        price2 = Price(amount=Decimal("200"))
        
        assert price1.amount != price2.amount

    def test_price_con_string_y_decimal_equivalentes(self):
        """Debe reconocer valores equivalentes desde string y Decimal."""
        price1 = Price(amount="100.50")
        price2 = Price(amount=Decimal("100.50"))
        
        assert price1.amount == price2.amount


class TestCasosEspecialesPrice:
    """Tests para casos especiales del Price."""

    def test_price_muy_grande(self):
        """Debe manejar precios muy grandes."""
        price = Price(amount=Decimal("999999999999.99"))
        
        assert price.amount == Decimal("999999999999.99")

    def test_price_muy_pequeño(self):
        """Debe manejar precios muy pequeños (satoshis)."""
        price = Price(amount=Decimal("0.00000001"))
        
        assert price.amount == Decimal("0.00000001")

    def test_price_notacion_cientifica(self):
        """Debe manejar notación científica."""
        price = Price(amount=Decimal("1E+6"))
        
        assert price.amount == Decimal("1000000")

