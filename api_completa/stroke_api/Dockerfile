# Instala dependências de compilação e as dependências Python
FROM python:3.11.9-slim-bookworm AS builder

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

# Instala as dependências de sistema para COMPILAÇÃO
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libcairo2-dev \
    libgirepository1.0-dev \
    libpango1.0-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Copia e instala as dependências Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


# --- ESTÁGIO 2: "A APLICAÇÃO FINAL" ---
# Imagem final, leve, apenas com o necessário para rodar
FROM python:3.11.9-slim-bookworm

WORKDIR /app

# Instala apenas as bibliotecas de sistema para EXECUÇÃO
RUN apt-get update && apt-get install -y --no-install-recommends \
    libcairo2 \
    libgirepository-1.0-1 \
    libgl1-mesa-glx \
    libpango-1.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copia as bibliotecas Python já instaladas do estágio "builder"
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# --- MUDANÇAS PRINCIPAIS AQUI ---

# 1. Copia toda a pasta 'src' para dentro de uma pasta 'src' no contêiner.
#    Isso mantém a estrutura do seu projeto intacta.
COPY src/ /app/src

# 2. Define o PYTHONPATH para a raiz do projeto (/app).
#    Agora o Python vai procurar pacotes a partir daqui (ex: o pacote 'src').
ENV PYTHONPATH /app

EXPOSE 8000

# 3. Executa o Uvicorn com o caminho completo do módulo.
#    "Execute a app que está em src -> api -> main". Isso é 100% explícito.
CMD ["sh", "-c", "cd /app/src/api && uvicorn main:app --host 0.0.0.0 --port $PORT"]
