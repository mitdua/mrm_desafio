"""
Database configuration with reflection
"""
import asyncio
from contextlib import asynccontextmanager
from re import S
from typing import Optional, Generator
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy import create_engine, Engine
from sqlalchemy.pool import QueuePool
from sqlalchemy import MetaData
from abc import ABC, abstractmethod
from api.infra.config.settings import Settings

Base = declarative_base()

class IDatabaseManager(ABC):
    """
    Interfaz abstracta para gestionar conexiones y sesiones de base de datos.
    """
    
    @abstractmethod
    def init_db(self) -> None:
        """
        Inicializa el motor de base de datos.
        
        Args:
            database_url: URL de conexión a la base de datos
        """
        pass
    
    @abstractmethod
    async def reflect_tables(self, schema: Optional[str] = None) -> None:
        """
        Refleja las tablas existentes en la base de datos.
        
        Args:
            schema: Schema específico a reflejar (opcional)
        """
        pass
    
    @abstractmethod
    async def get_session(self) -> Generator[Session, None, None]:
        """
        Genera una sesión de base de datos.
        
        Yields:
            AsyncSession: Sesión de base de datos
        """
        pass
    
    @abstractmethod
    async def close(self) -> None:
        """
        Cierra las conexiones de base de datos.
        """
        pass
    
    @abstractmethod
    def get_table(self, table_name: str):
        """
        Obtiene una tabla reflejada por nombre.
        
        Args:
            table_name: Nombre de la tabla
            
        Returns:
            Table: Objeto Table de SQLAlchemy
        """
        pass
    
    @property
    @abstractmethod
    def engine(self) -> Optional[Engine]:
        """Retorna el engine de base de datos."""
        pass
    
    @property
    @abstractmethod
    def metadata(self) -> Optional[MetaData]:
        """Retorna el metadata con las tablas reflejadas."""
        pass
    
    @property
    @abstractmethod
    def tables(self):
        """Retorna todas las tablas reflejadas."""
        pass

class DatabaseManager:
    """
    Gestor de conexiones y sesiones de base de datos con reflection.
    """
    
    def __init__(self, settings: Settings):

        self._engine: Optional[Engine] = None
        self._session_factory: Optional[sessionmaker[Session]] = None
        self._metadata: Optional[MetaData] = None
        self._settings = settings
    
    def init_db(self):
        """
        Inicializa el motor de base de datos.
        
        Args:
            database_url: URL de conexión a la base de datos
        """
        self._engine = create_engine(
            url=self._settings.postgres_dsn,
            echo=self._settings.db_echo,
            pool_size=self._settings.db_pool_size,
            max_overflow=self._settings.db_max_overflow,
            poolclass=QueuePool,
            pool_pre_ping=True,
            pool_recycle=3600
        )
        
        self._session_factory = sessionmaker(
            self._engine,
            class_=Session,
            autocommit=False,
        )
                
        # Inicializar metadata para reflection
        self._metadata = MetaData()
    
    async def reflect_tables(self, schema: Optional[str] = None):
        """
        Refleja las tablas existentes en la base de datos.
        
        Args:
            schema: Schema específico a reflejar (opcional)
        """
        if not self._engine:
            raise RuntimeError("Database engine not initialized. Call init_db() first.")
        
        # Ejecutar la reflexión de forma síncrona en un thread separado
        def _reflect():
            self._metadata.reflect(
                bind=self._engine,
                schema=schema,
                views=False
            )
        
        await asyncio.to_thread(_reflect)
    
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


    
    async def close(self):
        """
        Cierra las conexiones de base de datos.
        """
        if self._engine:
            await self._engine.dispose()
            self._engine = None
            self._async_session_maker = None
            self._metadata = None
    
    def get_table(self, table_name: str):
        """
        Obtiene una tabla reflejada por nombre.
        
        Args:
            table_name: Nombre de la tabla
            
        Returns:
            Table: Objeto Table de SQLAlchemy
        """
        if not self._metadata:
            raise RuntimeError("Metadata not initialized. Call init_db() first.")
        
        if table_name not in self._metadata.tables:
            raise ValueError(f"Table '{table_name}' not found in reflected metadata.")
        
        return self._metadata.tables[table_name]
    
    @property
    def engine(self) -> Optional[Engine]:
        """Retorna el engine de base de datos."""
        return self._engine
    
    @property
    def metadata(self) -> Optional[MetaData]:
        """Retorna el metadata con las tablas reflejadas."""
        return self._metadata
    
    @property
    def tables(self):
        """Retorna todas las tablas reflejadas."""
        if not self._metadata:
            return {}
        return self._metadata.tables

