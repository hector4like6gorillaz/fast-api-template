FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8080
# src-layout: the importable package is `app` under /app/src.
# Compose also sets this; kept here so a bare `docker run` resolves imports too.
ENV PYTHONPATH=/app/src

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential gcc python3-dev && \
    rm -rf /var/lib/apt/lists/*

# 👇 copiar metadata
COPY pyproject.toml .

# 👇 copiar src SOLO para que pip no muera
COPY src ./src

# 👇 instalar editable
RUN pip install --no-cache-dir -e .

# 👇 esto se sobrescribe con volumen en runtime

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080", "--reload", "--reload-dir", "/app/src"]