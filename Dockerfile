# Dockerfile

# --- ESTÁGIO 1: Base do Sistema e Instalação de Dependências de Sistema ---
FROM python:3.11-slim

WORKDIR /app

# Atualiza os pacotes e instala as dependências de sistema com o nome correto
RUN apt-get update && apt-get install -y \
    build-essential \
    libcairo2-dev \
    libpango1.0-dev \
    libgirepository1.0-dev \
    # --- A CORREÇÃO ESTÁ AQUI --- (Substituímos libgobject-2.0-dev pelo nome correto)
    pkg-config \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

# --- ESTÁGIO 2: Instalação das Dependências Python ---
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --- ESTÁGIO 3: Cópia e Execução da Aplicação ---
COPY . .

EXPOSE 8000

# O comando final para iniciar a sua API
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]