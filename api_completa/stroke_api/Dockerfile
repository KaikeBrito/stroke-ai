# Dockerfile

# --- ESTÁGIO 1: BUILDER ---
# Instala todas as dependências pesadas de compilação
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

# Copia o arquivo de requisitos (agora da raiz do contexto) e instala as dependências
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


# --- ESTÁGIO 2: PRODUÇÃO ---
# Cria a imagem final, muito mais leve
FROM python:3.11-slim

WORKDIR /app

# Apenas instala as bibliotecas de sistema necessárias para RODAR
RUN apt-get update && apt-get install -y \
    libcairo2 \
    libpango-1.0-0 \
    libgobject-2.0-0 \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

# Copia o ambiente virtual com as bibliotecas já instaladas do estágio anterior
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copia APENAS a pasta 'src' com o código-fonte da sua API
COPY src/ .

# Expõe a porta que a API irá rodar
EXPOSE 8000

# Comando para iniciar a API (o caminho para o 'main:app' agora está correto)
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]