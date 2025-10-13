# Stroke AI Platform - Plataforma de IA para Prevenção e Detecção de AVC

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React-61DAFB.svg?logo=react)](https://react.dev/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791.svg?logo=postgresql)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Container-Docker-2496ED.svg?logo=docker)](https://www.docker.com/)

---

## 🌟 Visão Geral

A **Stroke AI Platform** é uma solução de software full-stack de ponta a ponta, projetada como um sistema de apoio à decisão clínica para neurologistas e profissionais de saúde no combate ao Acidente Vascular Cerebral (AVC). A plataforma opera em duas frentes complementares e cruciais:

1.  **Prevenção (Machine Learning):** Utiliza um modelo XGBoost para analisar dados clínicos e demográficos, identificando pacientes com alta propensão a sofrer um AVC. O foco é permitir uma atuação médica proativa, baseada em fatores de risco quantificáveis e interpretáveis através da análise SHAP.

2.  **Detecção (Deep Learning):** Emprega uma Rede Neural Convolucional (baseada em EfficientNet) para analisar imagens de Tomografia Computadorizada (TC) do cérebro, visando um diagnóstico rápido e preciso de AVC hemorrágico e isquêmico.

A aplicação integra um frontend moderno em **React** com uma API de alta performance em **FastAPI**, um banco de dados relacional **PostgreSQL** para gerenciamento de usuários e histórico, e está totalmente conteinerizada com **Docker** para garantir portabilidade e escalabilidade em nuvem.

## ✨ Funcionalidades Principais

* **Autenticação Segura:** Sistema completo de registro e login de usuários (médicos) com tokens JWT.
* **Gerenciamento de Pacientes:** Criação e busca de pacientes por nome, CPF ou número de prontuário (MRN).
* **Avaliação de Risco Clínica:** Formulário detalhado para inserção de dados clínicos, com retorno instantâneo da probabilidade de AVC e dos principais fatores de risco (via SHAP).
* **Detecção por Imagem:** Upload e análise de imagens de TC com classificação em "Normal", "Isquemia" ou "Hemorragia".
* **Análise Visual (Grad-CAM):** Geração de um "mapa de calor" e contorno sobre a imagem da TC, destacando as áreas que o modelo de IA considerou mais importantes para o diagnóstico.
* **Histórico Completo:** Todas as avaliações (clínicas e de imagem) são salvas e vinculadas ao perfil do paciente, permitindo um acompanhamento longitudinal.
* **Geração de Relatórios em PDF:** Criação de relatórios profissionais em PDF para cada paciente, consolidando seu histórico de avaliações.
* **Dashboard de Métricas:** Painel de controle que exibe estatísticas de uso da plataforma, como número de avaliações, imagens analisadas e riscos detectados.

## 🛠️ Tecnologias Utilizadas

| Categoria | Tecnologia | Propósito |
| :--- | :--- | :--- |
| **Frontend** | React (com Vite), Tailwind CSS, shadcn/ui | Interface de usuário moderna, responsiva e interativa. |
| **Backend** | FastAPI (Python) | API de alta performance, assíncrona e com validação de dados. |
| **Banco de Dados**| PostgreSQL | Armazenamento relacional de usuários, pacientes e históricos. |
| **ORM** | SQLAlchemy | Mapeamento objeto-relacional para interagir com o banco de dados. |
| **Machine Learning**| XGBoost, Scikit-learn | Modelo de classificação para predição de risco clínico. |
| **Deep Learning**| TensorFlow, Keras (EfficientNet) | Modelo para classificação de imagens de TC. |
| **Interpretabilidade**| SHAP, Grad-CAM (via OpenCV) | Explicação das predições dos modelos de ML e DL. |
| **Autenticação** | JWT, Passlib, python-jose | Sistema de login seguro baseado em tokens. |
| **Geração de PDF** | xhtml2pdf, Jinja2 | Criação de relatórios dinâmicos em PDF a partir de templates HTML. |
| **Conteinerização**| Docker | Empacotamento da aplicação para deploy consistente e escalável. |
| **Hospedagem** | Railway (ou outra plataforma PaaS) | Ambiente de produção na nuvem. |

## 🏗️ Arquitetura Geral do Sistema
![Diagrama da Arquitetura Geral do Sistema](imagens_arquiteturais/ArquiteturaTCC.png)

## 💡 Fluxo de Usabilidade
![Fluxograma de Usabilidade da Plataforma](imagens_arquiteturais/FluxoUsabilidade.png)

## 🚀 Como Executar Localmente

### Pré-requisitos
* Python 3.11+
* Node.js e pnpm (ou npm/yarn)
* PostgreSQL instalado e rodando
* Docker Desktop (opcional, para rodar via contêiner)

### Configuração do Ambiente
1.  **Clone o repositório:**
    ```bash
    git clone [https://github.com/seu-usuario/seu-repositorio.git](https://github.com/seu-usuario/seu-repositorio.git)
    cd seu-repositorio
    ```
2.  **Backend (Python):**
    * Navegue até a pasta da API (ex: `api_completa/stroke_api/`).
    * Crie um arquivo `.env` na raiz do projeto (fora da pasta `src`) e configure as variáveis de ambiente (`DATABASE_URL`, `SECRET_KEY`).
    * Crie e ative um ambiente virtual:
        ```bash
        python -m venv venv
        # Windows
        .\\venv\\Scripts\\activate
        # macOS/Linux
        # source venv/bin/activate
        ```
    * Instale as dependências:
        ```bash
        pip install -r requirements.txt
        ```
    * Crie as tabelas no banco de dados (execute uma única vez):
        ```bash
        python create_tables.py
        ```

3.  **Frontend (React):**
    * Navegue até a pasta do frontend (ex: `api_completa/stroke-prevention-frontend/`).
    * Instale as dependências:
        ```bash
        npm install
        ```

### Execução em Modo de Desenvolvimento
1.  **Inicie o Backend:**
    * Na pasta raiz do projeto, execute o comando (ajuste o caminho se necessário):
        ```bash
        uvicorn api_completa.stroke_api.src.api.main:app --host 0.0.0.0 --port 8000 --reload
        ```
2.  **Inicie o Frontend:**
    * Na pasta do frontend, execute:
        ```bash
        npm run dev
        ```
    * A aplicação estará disponível em `http://localhost:5173`.


Desenvolvido com ❤️ por **Kaike Brito Leitao** como Trabalho de Conclusão de Curso em Ciência da Computação.