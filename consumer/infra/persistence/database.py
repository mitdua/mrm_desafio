from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, DeclarativeBase
from sqlalchemy.pool import QueuePool

import logging
import asyncio
from typing import Generator
from contextlib import contextmanager, asynccontextmanager

from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    """Base class para modelos SQLAlchemy."""
    pass

class IDatabaseManager(ABC):
    """Interface para gestores de base de datos."""
    
    @abstractmethod
    def create_engine(self):
        """
        Crea el engine de SQLAlchemy.
        
        Retorna:
            Engine: Motor de base de datos
        """
        raise NotImplementedError
    
    @abstractmethod
    def get_session_sync(self) -> Session:
        """
        Obtiene una sesión síncrona.
        
        Retorna:
            Session: Sesión de base de datos
        """
        raise NotImplementedError
    
    @abstractmethod
    async def get_session(self) -> Session:
        """
        Obtiene una sesión asíncrona.
        
        Retorna:
            Session: Sesión de base de datos
        """
        raise NotImplementedError
    
    @abstractmethod
    async def create_tables(self) -> None:
        """
        Crea todas las tablas.
        
        Retorna:
            None
        """
        raise NotImplementedError


class DatabaseManager:
    """
    Manager de la base de datos PostgreSQL.
    Maneja conexiones síncronas con interface asíncrona.
    """
    
    def __init__(
        self,
        database_url: str,
        echo: bool = False,
        pool_size: int = 20,
        max_overflow: int = 10
    ):
        """
        Inicializa el gestor de base de datos.
        
        Parámetros:
            database_url: URL de conexión
            echo: Activar logging SQL
            pool_size: Tamaño del pool
            max_overflow: Máximo de conexiones extra
        """
        self.database_url = database_url
        self.echo = echo
        self.pool_size = pool_size
        self.max_overflow = max_overflow
        self._engine = None
        self._session_factory: sessionmaker[Session] | None = None
    
    def create_engine(self):
        """
        Crea el engine de SQLAlchemy.
        
        Retorna:
            Engine: Motor de base de datos
        """
        self._engine = create_engine(
            self.database_url,
            echo=self.echo,
            pool_size=self.pool_size,
            max_overflow=self.max_overflow,
            poolclass=QueuePool,
            pool_pre_ping=True,
            pool_recycle=3600,
        )
        
        self._session_factory = sessionmaker(
            self._engine,
            class_=Session,
            autocommit=False,
        )
        
        logger.info(f"✅ Database engine creado (síncrono): {self.database_url}")
        return self._engine
    
    @property
    def engine(self):
        """
        Obtiene el engine.
        
        Retorna:
            Engine: Motor de base de datos
        """
        if not self._engine:
            return self.create_engine()
        return self._engine
    
    @property
    def session_factory(self) -> sessionmaker[Session]:
        """
        Obtiene la session factory.
        
        Retorna:
            sessionmaker: Factory de sesiones
        """
        if not self._session_factory:
            self.create_engine()
        return self._session_factory
    
    @contextmanager
    def get_session_sync(self) -> Generator[Session, None, None]:
        """
        Context manager síncrono para sesiones.
        
        Retorna:
            Session: Sesión de base de datos
        """
        if not self._session_factory:
            self.create_engine()
        
        session = self._session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    @asynccontextmanager
    async def get_session(self) -> Session:
        """
        Context manager asíncrono para sesiones.
        
        Retorna:
            Session: Sesión de base de datos
        """
        if not self._session_factory:
            self.create_engine()
        
        session = await asyncio.to_thread(self._session_factory)
        try:
            yield session
            await asyncio.to_thread(session.commit)
        except Exception:
            await asyncio.to_thread(session.rollback)
            raise
        finally:
            await asyncio.to_thread(session.close)
    
    async def create_tables(self) -> None:
        """
        Crea todas las tablas.
        
        Retorna:
            None
        """
        def _create_tables():
            Base.metadata.create_all(self.engine)
        
        await asyncio.to_thread(_create_tables)
        logger.info("✅ Tablas creadas en la base de datos")
    
    async def close(self) -> None:
        """
        Cierra el engine.
        
        Retorna:
            None
        """
        if self._engine:
            await asyncio.to_thread(self._engine.dispose)
            logger.info("🔌 Database engine cerrado")