FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

# instala dependencias do uv.lock antes do codigo pra aproveitar cache do docker
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-dev --no-install-project

# copia o projeto e instala o pacote psidoc no /opt/venv
COPY README.md ./
COPY src ./src
RUN uv sync --locked --no-dev --no-editable

# expoe a porta 8000 e sobe a API fastapi
EXPOSE 8000
CMD ["fastapi", "run", "src/psidoc/api.py", "--port", "8000"]
