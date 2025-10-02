# Dockerfile

# --- ESTÁGIO 1: Base do Sistema e Instalação de Dependências de Sistema ---
# Usamos uma imagem oficial do Python 3.11 baseada em Debian (Linux)
FROM python:3.11-slim

# Define o diretório de trabalho dentro do contêiner
WORKDIR /app

# Atualiza os pacotes do sistema operacional e instala o "motor" Cairo e suas peças
# Esta é a etapa que substitui o apt.txt de forma garantida
RUN apt-get update && apt-get install -y \
    build-essential \
    libcairo2-dev \
    libpango1.0-dev \
    libgobject-2.0-dev \
    pkg-config \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

# --- ESTÁGIO 2: Instalação das Dependências Python ---
# Copia o arquivo de requisitos para dentro do contêiner
COPY requirements.txt .

# Instala todas as bibliotecas Python do seu projeto
RUN pip install --no-cache-dir -r requirements.txt

# --- ESTÁGIO 3: Cópia e Execução da Aplicação ---
# Copia todo o código da sua aplicação para dentro do contêiner
COPY . .

# Expõe a porta que o Uvicorn irá usar
EXPOSE 8000

# O comando final para iniciar a sua API
# Este comando substitui o "Start Command" que configuramos na Railway
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]