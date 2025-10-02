# Dockerfile (Versão Final Otimizada para Caching)

# Usamos uma imagem base específica e estável do Python 3.11
FROM python:3.11.9-slim-bookworm

# Variáveis de ambiente para otimizar o Python em contêineres
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Define o diretório de trabalho
WORKDIR /app

# Instala as dependências de sistema (o "motor" Cairo).
# Esta camada será armazenada em cache e raramente precisará ser executada novamente.
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libcairo2-dev \
    libgirepository1.0-dev \
    libpango1.0-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Copia APENAS o arquivo de requisitos primeiro.
# Isso cria uma camada separada que só será invalidada se o requirements.txt mudar.
COPY requirements.txt .

# Instala as dependências Python.
# Esta é a camada mais pesada e que mais se beneficiará do cache.
RUN pip install --no-cache-dir -r requirements.txt

# Agora, com as dependências já em cache, copia o resto do código da sua aplicação.
# Se você alterar apenas seu código Python, o build começará a partir daqui,
# tornando o processo extremamente rápido.
COPY src/ .

# Expõe a porta em que a aplicação irá rodar
EXPOSE 8000

# O comando para iniciar a aplicação
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]