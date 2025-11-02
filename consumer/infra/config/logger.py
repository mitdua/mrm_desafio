import sys
import os
from pathlib import Path
from loguru import logger
from abc import ABC, abstractmethod


class ILogger(ABC):
    """Interface para loggers."""
    
    @abstractmethod
    def get_logger(self):
        """
        Obtiene el logger configurado.
        
        Retorna:
            Logger: Instancia del logger
        """
        raise NotImplementedError
    
    @abstractmethod
    def configure(self) -> "LoggerConfig":
        """
        Configura el logger.
        
        Retorna:
            LoggerConfig: Instancia configurada
        """
        raise NotImplementedError


class LoggerConfig(ILogger):
    """
    Configuración centralizada del logger usando Loguru.
    Configura handlers para consola y archivo con rotación automática.
    """
    
    def __init__(self, settings = None):
        """
        Inicializa la configuración del logger.
        
        Args:
            settings: Instancia de Settings. Si es None, crea una nueva.
        """
        self.settings = settings 
        self._logger = logger
        self._configured = False
    
    def configure(self) -> "LoggerConfig":
        """
        Configura el logger con handlers.
        
        Retorna:
            LoggerConfig: Self para method chaining
        """
        if self._configured:
            return self
        
        self._logger.remove()
        
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        console_level = "DEBUG" if self.settings.debug else "INFO"
        file_level = "DEBUG"
        
        self._logger.add(
            sys.stderr,
            format=(
                "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | "
                "Worker:{process} | {module}:{function}:{line} | {message}"
            ),
            level=console_level,
            colorize=True,
        )
        
        self._logger.add(
            os.path.join(log_dir, "app_{time:YYYY-MM-DD}.log"),
            rotation="5 MB",
            retention="10 days",
            format=(
                "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | "
                "Worker:{process}[{thread}] | "
                "{module}:{function}:{line} | {message}"
            ),
            level=file_level,
            compression="zip",
            enqueue=True,
            backtrace=True,
            diagnose=True,
        )
        
        self._logger.add(
            os.path.join(log_dir, "errors_{time:YYYY-MM-DD}.log"),
            rotation="10 MB",
            retention="30 days",
            level="ERROR",
            format=(
                "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | "
                "Worker:{process}[{thread}] | "
                "{module}:{function}:{line} | {message}"
            ),
            compression="zip",
            enqueue=True,
            backtrace=True,
            diagnose=True,
        )
        
        self._configured = True
        self._logger.info(
            f"Logger configurado - Entorno: {self.settings.environment}, "
            f"Debug: {self.settings.debug}"
        )
        
        return self
    
    def get_logger(self):
        """
        Obtiene la instancia del logger.
        
        Retorna:
            Logger: Instancia de loguru
        """
        if not self._configured:
            self.configure()
        return self._logger
    
    @classmethod
    def create_default(cls):
        """
        Crea instancia con configuración por defecto.
        
        Retorna:
            LoggerConfig: Instancia configurada
        """
        return cls().configure()


