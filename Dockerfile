# Dockerfile (Versão Otimizada com Multi-Stage Build)

# --- ESTÁGIO 1: BUILDER ---
# Este estágio instala todas as dependências pesadas
FROM python:3.11-slim AS builder

WORKDIR /app

# Instala as dependências de sistema (o "motor" Cairo)
RUN apt-get update && apt-get install -y \
    build-essential \
    libcairo2-dev \
    libpango1.0-dev \
    libgirepository1.0-dev \
    pkg-config \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

# Copia e instala as dependências Python
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt


# --- ESTÁGIO 2: PRODUÇÃO ---
# Este estágio cria a imagem final, que será muito menor
FROM python:3.11-slim

WORKDIR /app

# Apenas instala o "motor" Cairo, sem as ferramentas de compilação
RUN apt-get update && apt-get install -y \
    libcairo2 \
    libpango-1.0-0 \
    libgobject-2.0-0 \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

# Copia as bibliotecas Python já instaladas do estágio "builder"
COPY --from=builder /wheels /wheels
RUN pip install --no-cache --find-links=/wheels /wheels/*

# Copia APENAS o código da aplicação (o .dockerignore já filtrou tudo)
COPY . .

EXPOSE 8000

# Comando para iniciar a API
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]