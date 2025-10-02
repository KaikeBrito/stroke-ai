FROM python:3.11-slim as builder

WORKDIR /app

# Instala as dependências de sistema para a geração de PDF (o "motor" Cairo)
RUN apt-get update && apt-get install -y \
    build-essential \
    libcairo2-dev \
    libpango1.0-dev \
    libgirepository1.0-dev \
    pkg-config \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

# Copia e instala as dependências Python
COPY src/requirements.txt .
# Usamos a versão -cpu do TensorFlow que é muito menor e ideal para servidores
RUN pip install --no-cache-dir -r requirements.txt


# --- ESTÁGIO 2: Imagem Final de Produção ---
FROM python:3.11-slim

WORKDIR /app

# Apenas instala as bibliotecas de sistema necessárias para RODAR, não para compilar
RUN apt-get update && apt-get install -y \
    libcairo2 \
    libpango-1.0-0 \
    libgobject-2.0-0 \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

# Copia o ambiente virtual com as bibliotecas já instaladas do estágio anterior
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copia APENAS o código-fonte da sua API
COPY src/ .

# Expõe a porta que a API irá rodar
EXPOSE 8000

# Comando para iniciar a API (agora o caminho é mais simples)
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]