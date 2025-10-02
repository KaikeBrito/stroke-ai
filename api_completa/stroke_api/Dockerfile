# --- ESTÁGIO 1: BUILDER ---
FROM python:3.11-slim AS builder

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    libcairo2-dev \
    libpango1.0-dev \
    libgirepository1.0-dev \
    pkg-config \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --- ESTÁGIO 2: PRODUÇÃO ---
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libcairo2 \
    libpango-1.0-0 \
    libgirepository1.0-0 \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

COPY src/ .

EXPOSE 8000

# --- A CORREÇÃO FINAL ESTÁ AQUI ---
# Usamos o "shell form" (sem colchetes) para garantir que a variável $PORT seja interpretada
CMD uvicorn api.main:app --host 0.0.0.0 --port $PORT