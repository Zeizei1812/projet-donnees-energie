# Image de l'appli « Électricité propre »
# Construire : docker build -t electricite-propre .
# Lancer     : docker run -p 8501:8501 electricite-propre

FROM python:3.13-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl gawk ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev

COPY . .

ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8501

CMD ["bash", "-c", "bash bin/pipeline.sh && streamlit run webapp/app.py --server.address=0.0.0.0 --server.port=8501 --server.headless=true"]
