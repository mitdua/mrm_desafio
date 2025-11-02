import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.infra.config.logger import ILogger
from api.infra.persistence.database import IDatabaseManager
from api.infra.config.settings import Settings
from api.infra.api.routes import router



class App:
    def __init__(
        self,
        settings: Settings,
        logger: ILogger,
        database_manager: IDatabaseManager,
       
    ):
        self.settings = settings
        self.logger = logger
        self.database_manager = database_manager

    @asynccontextmanager
    async def lifespan(self, app: FastAPI):
        """
        Lifecycle manager para la aplicación.
        
        Maneja la inicialización y cierre de recursos.
        """
        # Startup
        self.logger.info("Starting API application...")
        # Esperar a que el consumer se inicie para evitar errores de conexión
        await asyncio.sleep(10) 

        # Inicializar base de datos
        self.logger.info(f"Connecting to database: {self.settings.postgres_host}:{self.settings.postgres_port}")
        self.database_manager.init_db()
        await self.database_manager.reflect_tables() 

        self.logger.info("API application started successfully")

        yield

        # Shutdown
        self.logger.info("Shutting down API application...")
        await self.database_manager.close()
        self.logger.info("API application stopped")

    def create_app(self) -> FastAPI:
        """
        Crea y configura la aplicación FastAPI.
        
        Returns:
            FastAPI: Aplicación configurada
        """

        # Crear aplicación
        app = FastAPI(
            title=self.settings.api_title,
            version=self.settings.api_version,
            description=self.settings.api_description,
            lifespan=self.lifespan,
        )

        # Configurar CORS
        app.add_middleware(
            CORSMiddleware,
            allow_origins=self.settings.cors_origins_list,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

        # Registrar rutas
        app.include_router(router)

        # Health check
        @app.get("/health", tags=["health"])
        async def health_check():
            """
            Health check endpoint.
            """
            return {
                "status": "healthy",
                "service": "mrm-api",
                "version": self.settings.api_version
            }

        return app

    