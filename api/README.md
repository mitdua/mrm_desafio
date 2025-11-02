# API Microservice

Microservicio API REST para consultar precios promedio de criptomonedas almacenados en PostgreSQL.

## Arquitectura

Este proyecto sigue los principios de **Clean Architecture** con las siguientes capas:

```
api/
├── domain/              # Capa de dominio (entidades, repositorios)
│   ├── entities/        # Entidades de negocio
│   └── repositories/    # Interfaces de repositorios
├── application/         # Capa de aplicación (casos de uso, DTOs)
│   ├── dto/            # Data Transfer Objects
│   └── use_cases/      # Casos de uso
├── infra/              # Capa de infraestructura
│   ├── api/            # Rutas y controladores FastAPI
│   ├── config/         # Configuración y DI
│   └── persistence/    # Base de datos y repositorios
└── main.py             # Punto de entrada
```

## Endpoints

### 1. GET /prices?start=...&end=...

Obtiene todos los precios entre dos timestamps.

**Parámetros:**
- `start` (datetime, required): Timestamp de inicio (ISO 8601)
- `end` (datetime, required): Timestamp de fin (ISO 8601)
- `symbol` (string, optional): Símbolo para filtrar (ej: BTCUSDT)

**Ejemplo:**
```bash
curl "http://localhost:8000/prices?start=2025-10-31T00:00:00Z&end=2025-10-31T23:59:59Z&symbol=BTCUSDT"
```

**Respuesta:**
```json
{
  "count": 2,
  "prices": [
    {
      "id": 1,
      "event_type": "avgPrice",
      "event_time": "2025-10-31T12:00:00Z",
      "symbol": "BTCUSDT",
      "interval": "1m",
      "average_price": 50000.50,
      "last_trade_time": "2025-10-31T12:00:00Z",
      "created_at": "2025-10-31T12:00:01Z"
    }
  ]
}
```

### 2. GET /prices/{timestamp}

Obtiene el registro más cercano a un timestamp específico.

**Parámetros:**
- `timestamp` (datetime, required): Timestamp de referencia (ISO 8601)
- `symbol` (string, optional): Símbolo para filtrar (ej: BTCUSDT)

**Ejemplo:**
```bash
curl "http://localhost:8000/prices/2025-10-31T12:30:00Z?symbol=BTCUSDT"
```

**Respuesta:**
```json
{
  "id": 1,
  "event_type": "avgPrice",
  "event_time": "2025-10-31T12:29:58Z",
  "symbol": "BTCUSDT",
  "interval": "1m",
  "average_price": 50000.50,
  "last_trade_time": "2025-10-31T12:29:58Z",
  "created_at": "2025-10-31T12:30:00Z"
}
```

### 3. GET /prices/latest

Obtiene el precio más reciente almacenado.

**Parámetros:**
- `symbol` (string, optional): Símbolo para filtrar (ej: BTCUSDT)

**Ejemplo:**
```bash
curl "http://localhost:8000/prices/latest?symbol=BTCUSDT"
```

**Respuesta:**
```json
{
  "id": 100,
  "event_type": "avgPrice",
  "event_time": "2025-10-31T14:00:00Z",
  "symbol": "BTCUSDT",
  "interval": "1m",
  "average_price": 51000.75,
  "last_trade_time": "2025-10-31T14:00:00Z",
  "created_at": "2025-10-31T14:00:01Z"
}
```

### Health Check

**Endpoint:** GET /health

```bash
curl http://localhost:8000/health
```

**Respuesta:**
```json
{
  "status": "healthy",
  "service": "mrm-api",
  "version": "1.0.0"
}
```

## Variables de Entorno

```bash
# Database
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=mrm_db

# API
API_HOST=0.0.0.0
API_PORT=8000

# CORS
CORS_ORIGINS=*

# Environment
ENVIRONMENT=development
```

## Instalación Local

### Prerequisitos

- Python 3.11+
- PostgreSQL
- uv package manager

### Configuración

1. Instalar dependencias:
```bash
uv sync
```

2. Configurar variables de entorno:
```bash
cp ../env.example .env
# Editar .env con tus configuraciones
```

3. Ejecutar la aplicación:
```bash
uv run uvicorn main:app --reload
```

La API estará disponible en `http://localhost:8000`

## Docker

### Construcción

```bash
docker build -t mrm-api .
```

### Ejecución

```bash
docker run -p 8000:8000 \
  -e POSTGRES_HOST=host.docker.internal \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  mrm-api
```

## Documentación Interactiva

FastAPI genera automáticamente documentación interactiva:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Tecnologías

- **FastAPI**: Framework web asíncrono
- **SQLAlchemy 2.0**: ORM con soporte asyncio
- **asyncpg**: Driver PostgreSQL asíncrono
- **Pydantic**: Validación de datos
- **uvicorn**: Servidor ASGI

## Testing

```bash
# Ejecutar tests
uv run pytest

# Con coverage
uv run pytest --cov=. --cov-report=html
```

## Características

- ✅ Clean Architecture
- ✅ Inyección de dependencias
- ✅ Validación de datos con Pydantic
- ✅ Documentación automática (OpenAPI)
- ✅ CORS configurable
- ✅ Logging estructurado
- ✅ Queries optimizadas con índices
- ✅ Manejo de errores robusto
- ✅ Asíncrono end-to-end

