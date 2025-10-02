FROM python:3.11.9-slim-bookworm AS builder

# Define variáveis de ambiente para otimizar o Python em contêineres
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

# Instala as dependências de sistema para COMPILAÇÃO (os pacotes -dev)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libcairo2-dev \
    libgirepository1.0-dev \
    libpango1.0-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Copia APENAS o arquivo de requisitos para otimizar o cache
COPY requirements.txt .

# Instala as dependências Python
RUN pip install --no-cache-dir -r requirements.txt


# --- ESTÁGIO 2: "A APLICAÇÃO FINAL" ---
# Começamos de novo com uma imagem limpa e leve
FROM python:3.11.9-slim-bookworm

WORKDIR /app

# Instala apenas as bibliotecas de sistema para EXECUÇÃO (sem os -dev)
# CORREÇÃO FINAL: Usando os nomes de pacote de runtime corretos
RUN apt-get update && apt-get install -y --no-install-recommends \
    libcairo2 \
    libgirepository-1.0-1 \
    libpango-1.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copia o ambiente virtual com as bibliotecas já instaladas do estágio "builder"
# Esta é a etapa de "transplante" que acelera o build
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copia APENAS a pasta 'src' com o código-fonte da sua API
COPY src/ .

# Expõe a porta que a aplicação irá rodar
EXPOSE 8000

# O comando final para iniciar a aplicação, garantindo que $PORT seja interpretado
CMD ["sh", "-c", "PYTHONPATH=src uvicorn api.main:app --host 0.0.0.0 --port $PORT"]
