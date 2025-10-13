# Dockerfile para o Frontend React com PNPM (Versão Corrigida)

# --- ESTÁGIO 1: Build ---
FROM node:20-alpine AS builder

WORKDIR /app

# --- ALTERAÇÃO 1: Recebe o argumento do docker-compose ---
ARG VITE_API_BASE_URL

# Define a variável de ambiente para que o build do Vite a utilize
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL

COPY package.json pnpm-lock.yaml ./
RUN npm install -g pnpm
RUN pnpm install --frozen-lockfile
COPY . .

# O comando de build agora usará a variável de ambiente
RUN pnpm run build

# --- ESTÁGIO 2: Serve (sem alterações) ---
FROM nginx:1.27-alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80