from datetime import datetime, timezone
from sqlalchemy import String, Float, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column


from .database import Base


class AveragePriceModel(Base):
    """
    Modelo SQLAlchemy para almacenar precios promedio.
    """
    __tablename__ = "average_prices"
 
    # Clave primaria
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        index=True
    )
    
    # Información del evento
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    event_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    
    # Información de trading
    symbol: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    interval: Mapped[str] = mapped_column(String(10), nullable=False)
    average_price: Mapped[float] = mapped_column(Float, nullable=False)
    last_trade_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    
    # Metadatos
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.now(timezone.utc),
        index=True
    )
    
    # Índices compuestos para consultas eficientes
    __table_args__ = (
        Index('idx_symbol_event_time', 'symbol', 'event_time'),
        Index('idx_symbol_created_at', 'symbol', 'created_at'),
        Index('idx_event_time_desc', event_time.desc()),
    )
    
    def __repr__(self) -> str:
        """
        Representa el modelo como string.
        
        Retorna:
            str: Representación del modelo
        """
        return (
            f"<AveragePriceModel("
            f"id={self.id}, "
            f"symbol={self.symbol}, "
            f"price={self.average_price}, "
            f"time={self.event_time}"
            f")>"
        )
    
    def to_dict(self) -> dict:
        """
        Convierte el modelo a diccionario.
        
        Retorna:
            dict: Diccionario con datos del modelo
        """
        return {
            "id": str(self.id),
            "event_type": self.event_type,
            "event_time": self.event_time.isoformat(),
            "symbol": self.symbol,
            "interval": self.interval,
            "average_price": self.average_price,
            "last_trade_time": self.last_trade_time.isoformat(),
            "created_at": self.created_at.isoformat()
        }