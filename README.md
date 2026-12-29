# Stroke AI Platform - Plataforma de IA para Prevenção e Detecção de AVC

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React-61DAFB.svg?logo=react)](https://react.dev/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791.svg?logo=postgresql)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Container-Docker-2496ED.svg?logo=docker)](https://www.docker.com/)

[![Licença MIT](https://img.shields.io/badge/Licen%C3%A7a-MIT-555555.svg)](LICENSE)

> ⚠️ **Projeto acadêmico.** Não é um dispositivo médico, não foi validado clinicamente e não deve ser usado para diagnóstico ou decisão sobre pacientes.

---

## 🌟 Visão Geral

A **Stroke AI Platform** é uma aplicação full-stack que estuda o apoio à decisão clínica em Acidente Vascular Cerebral (AVC). Ela opera em duas frentes:

1.  **Prevenção (Machine Learning):** Utiliza um modelo XGBoost para analisar dados clínicos e demográficos para estimar o risco de AVC e mostra os fatores que mais pesaram, com SHAP.

2.  **Detecção (Deep Learning):** Emprega uma Rede Neural Convolucional (baseada em EfficientNet) para analisar imagens de Tomografia Computadorizada (TC) do cérebro e classifica em normal, isquêmico ou hemorrágico.

A aplicação integra um frontend em **React**, uma API em **FastAPI**, um banco **PostgreSQL** para usuários e histórico, e pode ser executada com **Docker Compose**.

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

## 🏗️ Arquitetura Geral do Sistema
![Diagrama da Arquitetura Geral do Sistema](imagens_arquiteturais/ArquiteturaTCC.png)

## 💡 Fluxo de Usabilidade
![Fluxograma de Usabilidade da Plataforma](imagens_arquiteturais/FluxoUsabilidade.png)

## 🚀 Como Executar Localmente

```bash
git clone https://github.com/KaikeBrito/stroke-ai.git
cd stroke-ai
cp .env.example .env   # preencha os valores
```

### Com Docker

```bash
docker compose up --build
```

Frontend em `http://localhost:5173` e API em `http://localhost:8000` (documentação em `/docs`).

### Sem Docker

Requer Python 3.11, Node.js 20, pnpm e PostgreSQL. Defina `DATABASE_URL` e `SECRET_KEY`.

```bash
# API
cd api_completa/stroke_api
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cd src/api
python create_tables.py   # apenas na primeira vez
uvicorn main:app --reload --port 8000

# Frontend (em outro terminal, a partir da raiz)
cd api_completa/stroke-prevention-frontend
pnpm install
pnpm run dev
```

## 📂 Dados e modelos

- **Os conjuntos de dados não estão neste repositório** (tabelas clínicas e imagens de tomografia). Os notebooks estão aqui como registro da modelagem, sem as saídas, e não executam sem os dados.
- Os modelos treinados usados pela API estão em `api_completa/stroke_api/src/api/models/`.
- Arquivos `.pkl` executam código ao serem carregados. Use apenas os deste repositório ou de fonte em que você confie.

## 📄 Licença

O código é distribuído sob a [licença MIT](LICENSE).

---

Desenvolvido por **Kaike Brito Leitão** como Trabalho de Conclusão de Curso em Ciência da Computação.
