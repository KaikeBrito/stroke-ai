# Dockerfile para o Frontend React com PNPM

# --- ESTÁGIO 1: Build ---
# Usa uma imagem do Node.js para instalar as dependências e construir o projeto
FROM node:20-alpine AS builder

WORKDIR /app

# Copia os arquivos de definição de dependências
COPY package.json pnpm-lock.yaml ./

# Instala o pnpm e depois as dependências
RUN npm install -g pnpm
RUN pnpm install --frozen-lockfile

# Copia o resto do código-fonte do frontend
# O .dockerignore garantirá que a node_modules local seja ignorada
COPY . .

# Executa o build de produção
RUN pnpm run build

# --- ESTÁGIO 2: Serve ---
# Usa uma imagem super leve do Nginx para servir os arquivos estáticos
FROM nginx:1.27-alpine

# Copia os arquivos de build do estágio anterior para a pasta pública do Nginx
COPY --from=builder /app/dist /usr/share/nginx/html

# Copia a configuração customizada do Nginx para o roteamento do React
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expõe a porta 80 (padrão do Nginx)
EXPOSE 80