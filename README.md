# Prevenção de AVC com Modelos Preditivos de IA

[![Python-3.x](https://img.shields.io/badge/Python-3.x-blue)](https://www.python.org/)
[![Jupyter-Notebook](https://img.shields.io/badge/Jupyter-Notebook-orange)](https://jupyter.org/)
[![VSCode-1.XX](https://img.shields.io/badge/VSCode-1.XX-green)](https://code.visualstudio.com/)
[![Docker](https://img.shields.io/badge/Docker-Compose-blue?logo=docker)](https://www.docker.com/)

---

## 🌟 Visão Geral

O **Projeto Prevenção de AVC** utiliza algoritmos de inteligência artificial para identificar precocemente pacientes com risco de Acidente Vascular Cerebral (AVC). A partir de um conjunto de características clínicas e demográficas, construímos um pipeline completo de:

1. **Pré-processamento de Dados**: limpeza, tratamento de valores faltantes, engenharia de atributos (codificação e escalonamento).
2. **Seleção e Avaliação de Features**: correlação, VIF (Variance Inflation Factor) para multicolinearidade e PCA para redução de dimensionalidade.
3. **Treinamento e Validação de Modelos**: Random Forest, XGBoost e Regressão Logística, com busca de hiperparâmetros usando Optuna.
4. **Avaliação de Desempenho**: métricas de classificação (AUC-ROC, F1-Score, Matriz de Confusão) e análise de calibração de probabilidades.
5. **Implantação**: API em FastAPI para previsões em tempo real e testes automatizados com pytest.
6. **Conteinerização**: Docker Compose para execução isolada e escalável.

Nosso objetivo é traduzir o processo de tomada de decisão médica em um fluxo de machine learning, garantindo reproducibilidade, interpretabilidade e facilidade de uso em produção.

---

## 🗂 Estrutura do Repositório

```text
├── notebooks/                         # Notebooks de análise exploratória e pré-processamento
│   ├── 01_correlação_vif_pca.ipynb    # Correlação, VIF e PCA passo a passo
│   └── 02_modelagem_comparativa.ipynb # Testes iniciais com RF, XGB e Regressão Logística
├── data/                              # Diretório de datasets (versões brutas e processadas)
│   ├── raw/                           # Dados originais recebidos
│   └── processed/                     # Dados após limpeza e transformação
├── models/                            # Artefatos de modelagem e pré-processamento
│   ├── xgb_model.pkl                  # Modelo XGBoost treinado (melhor desempenho)
│   ├── rf_model.pkl                   # Modelo Random Forest (baseline)
│   ├── logreg_model.pkl               # Regressão Logística
│   ├── imputer.pkl                    # Imputer para BMI e demais faltantes
│   ├── numeric_scaler.pkl             # Scaler para features numéricas
│   └── onehot_encoder.pkl             # Encoder para variáveis categóricas
├── app/                               # API de predição com FastAPI
│   └── app.py                         # Lógica de carregamento, pré-processamento e endpoints
├── tests/                             # Testes unitários e de integração
│   ├── test_client.py                 # Testes via TestClient e requests
│   └── test_app.py                    # Testes de validação de lógica e erros
├── docker-compose.yml                 # Orquestração Docker para API e dependências
├── requirements.txt                   # Dependências Python pinadas
├── README.md                          # Documentação principal (você está aqui)
└── LICENSE                            # Licença MIT
```

---

## 🧪 Processamento de Dados

### 1. Limpeza e Imputação

* Utilizamos `SimpleImputer(strategy='median')` para preencher valores ausentes de **BMI** e outras features numéricas.
* Remoção de colunas vazias e substituição de valores infinitos por `NaN`.

### 2. Codificação e Escalonamento

* **One-Hot Encoding** para variáveis categóricas (`gender`, `work_type`, `smoking_status`).
* **Binary Encoding** para `ever_married` e `Residence_type` (0 = No/Rural, 1 = Yes/Urban).
* **StandardScaler** para normalizar `age`, `avg_glucose_level` e `bmi`.

### 3. Seleção de Features

* **Correlação** com a variável alvo (`stroke`) para identificar fortes associações.
* **VIF** para detectar multicolinearidade entre features: explicamos em analogia que VIF se comporta como um "detector de redundância" comum em estatística.
* **PCA** reduz a dimensionalidade, comparável a comprimir uma imagem mantendo a maior parte da informação.

---

## 📊 Modelagem e Avaliação

### Modelos Treinados

| Modelo              | Descrição                                                                          |
| ------------------- | ---------------------------------------------------------------------------------- |
| Random Forest       | Floresta de árvores de decisão para baseline robusto a ruídos                      |
| XGBoost             | Boosting de gradiente para alta performance e controle de overfitting              |
| Regressão Logística | Modelo probabilístico interpretável, similar a regressão linear para classificação |

### Hiperparâmetros

O ajuste foi feito com **Optuna**, buscando combinações de `n_estimators`, `max_depth`, `learning_rate`, entre outros. Analogia: é como ajustar o ponto ideal de tempero em uma receita — cada parâmetro muda o sabor final do modelo.

### Métricas de Desempenho

* **AUC-ROC**: capacidade de rankear pacientes por risco.
* **Balanced Accuracy**: lida com classes desbalanceadas.
* **Precision/Recall/F1-Score**: foco em reduzir falsos negativos (pacientes de alto risco não identificados).
* **Matriz de Confusão**: mapa de erros reais vs. previstos.
* **Curva de Calibração e Brier Score**: avalia confiabilidade das probabilidades.

Os resultados indicam que o **XGBoost** alcançou melhor AUC e equilíbrio entre precisão e recall.

---

## 🚀 Implantação com FastAPI e Docker

### API Endpoints

* **GET /health**: status da aplicação e carregamento dos artefatos.
* **POST /predict**: recebe JSON com features do paciente e retorna:

  * `stroke_probability` (0–1)
  * `stroke_risk` ("Baixo" / "Alto")
  * `prediction` (0 ou 1)

### Fluxo de Previsão

1. API recebe dados e valida via **Pydantic**.
2. Executa **imputação** de BMI ausente.
3. Codifica e escala features.
4. Realiza predição em modelo carregado.
5. Retorna resposta JSON.

### Docker Compose

* Serviço `api` expõe porta **8000**.
* Variáveis de ambiente configuráveis (`MODEL_PATH`, `LOG_PATH`, `PORT`).
* Fácil escalabilidade e isolamento de dependências.

---

## 🤝 Contribuição

Contribuições são bem-vindas! Siga estes passos:

1. Fork do repositório.
2. Crie uma branch com nova feature ou correção.
3. Abra um Pull Request descrevendo a mudança.
4. Aguarde revisão e fusão.

---

## 📝 Licença

Este projeto está licenciado sob a **MIT License**. Consulte o arquivo `LICENSE` para mais detalhes.

---

> Desenvolvido com ❤️ para apoiar profissionais de saúde na prevenção de AVC.
