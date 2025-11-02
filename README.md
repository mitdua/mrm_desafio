# Sistema de Monitoreo de Precios de Criptomonedas

Sistema distribuido en tiempo real para la captura, procesamiento y consulta de precios promedio de criptomonedas desde Binance.

## Arquitectura del Sistema

El proyecto está compuesto por dos módulos principales que trabajan de manera independiente pero coordinada:

- **Consumer**: Servicio de ingesta de datos en tiempo real desde Binance WebSocket
- **API**: Servicio REST para consulta de datos históricos

## Módulo Consumer

### Descripción

El módulo Consumer es un servicio de procesamiento de eventos en tiempo real que se conecta al WebSocket de Binance para recibir datos de precios promedio de criptomonedas. Procesa estos datos y los almacena en una base de datos PostgreSQL a través de un sistema de mensajería basado en Redis Streams.

### Arquitectura

El Consumer implementa una arquitectura basada en eventos con los siguientes componentes:

1. **Producer (WebSocket Client)**: Establece conexión con Binance WebSocket y recibe datos en tiempo real
2. **Publisher**: Publica eventos de precio en Redis Streams
3. **Subscriber**: Consume eventos desde Redis Streams
4. **Use Cases**: Procesa y almacena los datos en PostgreSQL


### Características Principales

#### 1. Conexión WebSocket Resiliente
- Reconexión automática en caso de desconexión
- Manejo de timeouts y errores de red
- Sistema configurable de reintentos (hasta 10 intentos por defecto)
- Ping/pong para mantener la conexión activa

#### 2. Sistema de Mensajería Asíncrona
- Utiliza Redis Streams para desacoplar la ingesta del almacenamiento
- Consumer groups para procesamiento distribuido
- Reintentos exponenciales en caso de fallo (Tenacity)

#### 3. Persistencia Transaccional
- Operaciones atómicas en PostgreSQL
- Connection pooling para mejor rendimiento
- Manejo de concurrencia y transacciones

#### 4. Monitoreo Multi-Símbolo en Paralelo
- Capacidad de monitorear múltiples criptomonedas simultáneamente
- Crea conexiones WebSocket independientes para cada símbolo
- Ejecución paralela usando asyncio.gather para máximo rendimiento
- Configuración simple mediante lista separada por comas
- Por defecto monitorea BTCUSDT si no se especifica configuración

**Ejemplo de configuración:**
```bash
# Monitorear un solo símbolo (por defecto)
BINANCE_SYMBOLS=btcusdt

# Monitorear múltiples símbolos en paralelo
BINANCE_SYMBOLS=btcusdt,ethusdt,solusdt,bnbusdt
```


## Módulo API

### Descripción

El módulo API es un servicio REST construido con FastAPI que proporciona endpoints para consultar los datos históricos de precios almacenados por el Consumer. Implementa un sistema de caché con Redis para optimizar las consultas frecuentes.

### Arquitectura

La API implementa Clean Architecture con las siguientes capas:

1. **Infra/API**: Controladores y rutas (FastAPI)
2. **Application**: Casos de uso y DTOs
3. **Domain**: Entidades, value objects y repositorios
4. **Infra/Persistence**: Implementaciones de repositorios



### Endpoints Disponibles

#### 1. Obtener Precio Más Reciente

**GET** `/prices/latest`

Retorna el precio promedio más reciente almacenado.

**Parámetros de consulta:**
- `symbol` (opcional): Símbolo de la criptomoneda (default: `BTCUSDT`)

**Ejemplo:**
```bash
curl -X GET "http://localhost:8000/prices/latest?symbol=BTCUSDT"
```

**Respuesta exitosa (200):**
```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "symbol": "BTCUSDT",
  "average_price": 68500.25,
  "interval": "5m",
  "event_time": "2025-11-02T10:30:00Z",
  "last_trade_time": "2025-11-02T10:30:00Z",
  "event_type": "avgPrice",
  "created_at": "2025-11-02T10:30:05Z"
}
```

---

#### 2. Obtener Precio por Timestamp

**GET** `/prices/{timestamp}`

Retorna el precio más cercano a un timestamp específico.

**Parámetros:**
- `timestamp` (path): Timestamp en formato ISO 8601
- `symbol` (query, opcional): Símbolo de la criptomoneda (default: `BTCUSDT`)

**Ejemplo:**
```bash
curl -X GET "http://localhost:8000/prices/2025-11-02T10:00:00Z?symbol=BTCUSDT"
```

**Respuesta exitosa (200):**
```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "symbol": "BTCUSDT",
  "average_price": 68450.50,
  "interval": "5m",
  "event_time": "2025-11-02T10:00:15Z",
  "last_trade_time": "2025-11-02T10:00:15Z",
  "event_type": "avgPrice",
  "created_at": "2025-11-02T10:00:20Z"
}
```

**Nota:** Este endpoint utiliza caché de Redis para mejorar el rendimiento.

---

#### 3. Obtener Precios por Rango de Tiempo

**GET** `/prices`

Retorna todos los precios entre dos timestamps.

**Parámetros de consulta:**
- `start` (requerido): Timestamp de inicio en formato ISO 8601
- `end` (requerido): Timestamp de fin en formato ISO 8601
- `symbol` (opcional): Símbolo de la criptomoneda (default: `BTCUSDT`)

**Ejemplo:**
```bash
curl -X GET "http://localhost:8000/prices?start=2025-11-02T00:00:00Z&end=2025-11-02T23:59:59Z&symbol=BTCUSDT"
```

**Respuesta exitosa (200):**
```json
{
  "count": 288,
  "prices": [
    {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "symbol": "BTCUSDT",
      "average_price": 68500.25,
      "interval": "5m",
      "event_time": "2025-11-02T00:00:00Z",
      "last_trade_time": "2025-11-02T00:00:00Z",
      "event_type": "avgPrice",
      "created_at": "2025-11-02T00:00:05Z"
    },
    ...
  ]
}
```

**Nota:** Este endpoint también utiliza caché de Redis.

---

### Documentación Interactiva

La API proporciona documentación interactiva automática en dos formatos:

#### Swagger UI
```http
http://localhost:8000/docs
```
Interfaz visual interactiva para probar todos los endpoints directamente desde el navegador.
#### ReDoc
```http
http://localhost:8000/redocs
```
Documentación alternativa con un diseño más limpio y orientado a lectura.



## Tecnologías Utilizadas

| Tecnología | Versión | Módulo | Propósito |
|-----------|---------|---------|-----------|
| Python | 3.13+ | API / Consumer | Lenguaje de programación principal |
| **Backend & API** |
| FastAPI | 0.115.5 | API | Framework web asíncrono |
| Uvicorn | 0.32.1 | API | Servidor ASGI de alto rendimiento |
| **Base de Datos & ORM** |
| PostgreSQL | 16.x | Ambos | Base de datos principal |
| SQLAlchemy | 2.0.36 / 2.0.44 | API / Consumer | ORM asíncrono |
| **Mensajería & Caché** |
| Redis | 7.x | Ambos | Sistema de caché (API) y mensajería (Consumer) |
| FastStream | 0.2.15 | Consumer | Framework de mensajería asíncrona |
| **Validación & Datos** |
| Pydantic | 2.10.3 / 2.12.3 | API / Consumer | Validación de datos y serialización |
| **Comunicación en Tiempo Real** |
| WebSockets | 15.0.1 | Consumer | Conexión en tiempo real con Binance |
| **Utilidades** |
| Loguru | 0.7.3 | Ambos | Sistema de logging |
| Tenacity | 9.1.2 | Consumer | Reintentos y manejo de fallos |
| Dependency Injector | 4.48.2 | Ambos | Inyección de dependencias |



# Despliegue con Docker Compose

## Arquitectura de Contenedores

El sistema despliega 4 servicios en contenedores:

1. **postgres**: Base de datos PostgreSQL 16
2. **redis**: Sistema de mensajería y caché Redis 7
3. **consumer**: Servicio de ingesta de datos
4. **api**: Servicio REST

## Configuración Inicial

1. **Clonar el repositorio:**
```bash
git clone <repository-url>
cd mrm_desafio
```

2. **Configurar variables de entorno:**
```bash
cp env.example .env
```

3. **Editar el archivo `.env`** según sus necesidades.

## Comandos Docker Compose

### Iniciar todos los servicios

```bash
docker compose up -d
```

Este comando:
- Construye las imágenes si no existen
- Crea los volúmenes persistentes
- Inicia todos los servicios en segundo plano

#### Ver logs en tiempo real

**Todos los servicios:**
```bash
docker compose logs -f
```

**Servicio específico:**
```bash
docker compose logs -f api
docker compose logs -f consumer
docker compose logs -f postgres
docker compose logs -f redis
```

### Acceso a los Servicios

Una vez iniciados los contenedores, los servicios estarán disponibles en:

| Servicio | URL/Puerto | Descripción |
|----------|------------|-------------|
| API | http://localhost:8000 | API REST |
| API Docs | http://localhost:8000/docs | Documentación Swagger |
| PostgreSQL | localhost:5432 | Base de datos |
| Redis | localhost:6379 | Mensajería y caché |

### Verificación del Sistema

1. **Verificar que la API está funcionando:**
```bash
curl http://localhost:8000/health
```

2. **Verificar que el Consumer está procesando datos:**
```bash
docker compose logs -f consumer | grep "✅"
```

3. **Conectar a PostgreSQL:**
```bash
docker exec -it mrm_postgres psql -U postgres -d binance_prices
```

4. **Conectar a Redis:**
```bash
docker exec -it mrm_redis redis-cli
```



### Troubleshooting

#### Los servicios no inician correctamente

```bash
# Ver logs detallados
docker compose logs

# Verificar estado
docker compose ps
```

#### Error de conexión a base de datos

```bash
# Verificar que PostgreSQL está listo
docker compose exec postgres pg_isready -U postgres
```

#### Error de conexión a Redis

```bash
# Verificar que Redis está funcionando
docker compose exec redis redis-cli ping
```

#### Reconstruir todo desde cero

```bash
docker compose down -v
docker compose build --no-cache
docker compose up -d
```

---

## Monitoreo y Logs

### Sistema de Logging

Ambos módulos utilizan Loguru para logging estructurado:

- Los logs se almacenan en el directorio `logs/`
- Archivos separados para logs generales y errores
- Rotación diaria automática
- Formato con colores en consola

### Logs Importantes

**Consumer:**
- ✅ Precio guardado en la base de datos
- 📊 Precio recibido del WebSocket
- ⚠️ Advertencias de reconexión
- ❌ Errores críticos

**API:**
- 📝 Solicitudes HTTP recibidas
- 💾 Hits de caché
- ⚠️ Advertencias de validación
- ❌ Errores de servidor

---
