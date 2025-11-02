"""
PostgreSQL implementation of AveragePriceRepository using reflected tables
"""
import asyncio
from typing import List, Optional
from sqlalchemy import select, and_
from sqlalchemy import func
from api.domain.entities.average_price import AveragePrice
from api.domain.repositories.average_price_repository import IAveragePriceRepository
from api.domain.value_objects.timestamp import Timestamp
from api.domain.value_objects.symbol import Symbol
from api.infra.persistence.database import IDatabaseManager

class PostgresAveragePriceRepository(IAveragePriceRepository):
    """
    Implementación PostgreSQL del repositorio de precios promedio.

    Esta clase implementa la interfaz del repositorio usando SQLAlchemy
    y PostgreSQL como base de datos con tablas reflejadas.
    """

    def __init__(self, database_manager: IDatabaseManager):
        """
        Inicializa el repositorio.

        Args:
            session: Sesión de base de datos
            table: Tabla reflejada de average_prices
        """
        self.database_manager = database_manager
        self._table = self.database_manager.get_table("average_prices")

    async def get_by_time_range(
        self, start: Timestamp, end: Timestamp, symbol: Optional[Symbol] = None
    ) -> List[AveragePrice]:
        """
        Obtiene precios entre dos timestamps.

        Args:
            start: Timestamp de inicio
            end: Timestamp de fin
            symbol: Símbolo opcional para filtrar

        Retorna:
            List[AveragePrice]: Lista de precios en el rango
        """
        # Construir query base
        async with self.database_manager.get_session() as session:
            query = select(self._table).where(
                and_(
                    self._table.c.event_time >= start.timestamp,
                    self._table.c.event_time <= end.timestamp,
                )
            )
            # Agregar filtro por símbolo si se proporciona
            if symbol:
               
                query = query.where(func.lower(self._table.c.symbol) == symbol.value)

            # Ordenar por event_time ascendente
            query = query.order_by(self._table.c.event_time.asc())

            # Ejecutar query
            result = await asyncio.to_thread(session.execute, query)
            rows = result.fetchall()

            # Convertir a entidades de dominio
            return [self._to_entity(row) for row in rows]

    async def get_closest_to_timestamp(
        self, timestamp: Timestamp, symbol: Optional[Symbol] = None
    ) -> Optional[AveragePrice]:
        """
        Obtiene el registro más cercano a un timestamp.

        Args:
            timestamp: Timestamp de referencia
            symbol: Símbolo opcional para filtrar

        Retorna:
            Optional[AveragePrice]: Precio más cercano o None
        """
        # Buscar el registro más cercano antes del timestamp
        async with self.database_manager.get_session() as session:
            query_before = select(self._table).where(self._table.c.event_time <= timestamp.timestamp)
            if symbol:
                query_before = query_before.where(self._table.c.symbol == symbol.value)
            query_before = query_before.order_by(self._table.c.event_time.desc()).limit(1)

            # Buscar el registro más cercano después del timestamp
            query_after = select(self._table).where(self._table.c.event_time > timestamp.timestamp)
            if symbol:
                query_after = query_after.where(func.lower(self._table.c.symbol) == symbol.value)
            query_after = query_after.order_by(self._table.c.event_time.asc()).limit(1)

            # Ejecutar ambas queries
            result_before = await asyncio.to_thread(session.execute, query_before)
            result_after = await asyncio.to_thread(session.execute, query_after)

            row_before = result_before.fetchone()
            row_after = result_after.fetchone()

            # Si no hay registros, retornar None
            if not row_before and not row_after:
                return None

            # Si solo hay un registro, retornarlo
            if not row_before:
                return self._to_entity(row_after)
            if not row_after:
                return self._to_entity(row_before)

            # Calcular diferencias de tiempo
            diff_before = abs((timestamp - row_before.event_time).total_seconds())
            diff_after = abs((row_after.event_time - timestamp).total_seconds())

            # Retornar el más cercano
            if diff_before <= diff_after:
                return self._to_entity(row_before)
            else:
                return self._to_entity(row_after)

    async def get_latest(
        self, symbol: Optional[Symbol] = None
    ) -> Optional[AveragePrice]:
        """
        Obtiene el precio más reciente.

        Args:
            symbol: Símbolo opcional para filtrar

        Retorna:
            Optional[AveragePrice]: Precio más reciente o None
        """
        # Construir query
        async with self.database_manager.get_session() as session:
            query = select(self._table)

            # Agregar filtro por símbolo si se proporciona
            if symbol:
                query = query.where(func.lower(self._table.c.symbol) == symbol.value)

            # Ordenar por event_time descendente y tomar el primero
            query = query.order_by(self._table.c.event_time.desc()).limit(1)

            # Ejecutar query
            result = await asyncio.to_thread(session.execute, query)
            row = result.fetchone()

            # Convertir a entidad de dominio
            if row:
                return self._to_entity(row)
            return None

    def _to_entity(self, row) -> AveragePrice:
        """
        Convierte una fila de base de datos a entidad de dominio.

        Args:
            row: Fila de la base de datos (RowProxy o Row)

        Retorna:
            AveragePrice: Entidad de dominio
        """
        return AveragePrice(
            id=row.id,
            event_type=row.event_type,
            event_time=row.event_time,
            symbol=row.symbol,
            interval=row.interval,
            average_price=float(row.average_price),
            last_trade_time=row.last_trade_time,
            created_at=row.created_at,
        )
