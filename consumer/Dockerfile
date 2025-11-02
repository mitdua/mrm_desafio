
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
    --mount=type=bind,source=./consumer/uv.lock,target=/app/uv.lock \
    --mount=type=bind,source=./consumer/pyproject.toml,target=/app/pyproject.toml \
    uv sync --frozen --no-install-project --no-dev

# Copia el código fuente del proyecto
COPY ./consumer/ /app/consumer

# Coloca los ejecutables del entorno al principio del PATH
ENV PATH="/app/.venv/bin:$PATH"

# Ejecuta la aplicación
CMD ["python", "-m", "consumer.main"]