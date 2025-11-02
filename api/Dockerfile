
FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim

WORKDIR /app

# Instala las dependencias
RUN apt-get update && \
    apt-get install -y tzdata   

# Define variables de entorno
ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Instala las dependencias del proyecto usando el lockfile y la configuración
RUN --mount=type=cache,target=/app/.cache/uv \
    --mount=type=bind,source=./api/uv.lock,target=/app/uv.lock \
    --mount=type=bind,source=./api/pyproject.toml,target=/app/pyproject.toml \
    uv sync --frozen --no-install-project --no-dev

# Copia el código fuente del proyecto
COPY ./api/ /app/api

# Coloca los ejecutables del entorno al principio del PATH
ENV PATH="/app/.venv/bin:$PATH"

# Expone el puerto 8000
EXPOSE 8000

# Ejecuta la aplicación
CMD ["python", "-m", "api.main"]