FROM python:3.13-slim

LABEL org.opencontainers.image.title="wine-etl" \
      org.opencontainers.image.description="ETL pipeline for the UCI wine quality data" \
      org.opencontainers.image.source="https://github.com/AndrewSimon07/wine-etl"

COPY --from=ghcr.io/astral-sh/uv:0.12.18 /uv /bin/uv

WORKDIR /app

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-install-project --no-cache

COPY src/ ./src/
COPY tests/ ./tests/
COPY data/ ./data/
COPY expected/ ./expected/

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONPATH=/app/src \
    DATA_DIR=/app/data \
    OUTPUT_DIR=/app/output

CMD ["python", "-m", "wine_etl.pipeline"]
