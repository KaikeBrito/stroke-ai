# --- ESTÁGIO 1: BUILDER ---
# Este estágio instala todas as dependências pesadas
FROM python:3.11-slim as builder

# Define variáveis de ambiente para otimizar o Python
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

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
RUN pip install --no-cache-dir -r requirements.txt


# --- ESTÁGIO 2: PRODUÇÃO ---
# Este estágio cria a imagem final, que será muito menor e mais limpa
FROM python:3.11-slim

WORKDIR /app

# Apenas instala as bibliotecas de sistema necessárias para RODAR, não para compilar
RUN apt-get update && apt-get install -y \
    libcairo2 \
    libpango-1.0-0 \
    libgobject-2.0-0 \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

# =======================================================================
#               A CORREÇÃO PRINCIPAL ESTÁ AQUI
# =======================================================================
# Em vez de tentar copiar a pasta '/wheels', copiamos a pasta 'site-packages'
# inteira, que contém todas as bibliotecas que o pip instalou no estágio anterior.
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
# Também copiamos os executáveis, como o 'uvicorn'
COPY --from=builder /usr/local/bin /usr/local/bin
# =======================================================================

# Copia APENAS a pasta 'src' com o código-fonte da sua API
COPY src/ .

EXPOSE 8000

# O comando para iniciar a aplicação (usando o shell form para a variável $PORT)
CMD uvicorn api.main:app --host 0.0.0.0 --port $PORT