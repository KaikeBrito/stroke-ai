# 1) Imagem base leve
FROM python:3.11-slim-bookworm

# 2) Diretório de trabalho
WORKDIR /app

# 3) Atualiza sistema e limpa cache
RUN apt-get update \
    && apt-get upgrade -y \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# 4) Copia e instala dependências Python
COPY requirements.txt ./
RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# 5) Copia o código da API
#    api_teste/src/api → /app/api
COPY api_teste/src/api ./api

# 6) Copia o diretório de modelos
#    api_teste/src/models → /app/models
COPY api_teste/src/models ./models

# 7) (Opcional) copia o log
#    api_teste/api.log → /app/api.log
COPY api_teste/api.log ./api.log

# 8) Define variáveis de ambiente
ENV MODEL_PATH=/app/models/xgb_model.pkl
ENV LOG_PATH=/app/api.log
ENV PORT=8000

# 9) Expõe a porta da API
EXPOSE ${PORT}

# 10) Inicializa a aplicação (FastAPI + Uvicorn)
CMD ["uvicorn", "api.main:app", "--reload","--host", "0.0.0.0", "--port", "8000"]
