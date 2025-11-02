"""
FastAPI Application Entry Point
"""
import uvicorn
from api.infra.config.di import container

app = container.app().create_app()

if __name__ == "__main__":
    settings = container.config()    
    uvicorn.run(
        "api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.environment == "development",
    )

