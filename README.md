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
PROJETO-FINAL-IA
│
├── api_teste/
│   └── .pytest_cache/              # Cache de testes
│
├── src/
│   └── api/
│       ├── __init__.py
│       ├── main.py                 # Código principal da API FastAPI
│       ├── test_api.py             # Testes da API
│       ├── test_unitario.py        # Testes unitários
│       ├── tempCodeRunnerFile.py   # Arquivo temporário do VSCode
│       └── models/                 # Modelos e esquemas
│
├── dados/
│   ├── full_data.csv
│   ├── full_dataset.csv
│   ├── full_filled_data.csv
│   ├── PlanilhaNova.csv
│   └── stroke_prediction_dataset.csv
│
├── dados_processados/
│   ├── dataset_atualizado.csv
│   ├── dataset_overfitting_atualizado_big_data.csv
│   ├── dataset_overfitting_atualizado_full_data.csv
│   ├── dataset_overfitting_atualizado.csv
│   └── planilha_tratada.csv
│
├── modelagem_dataset/
│   ├── analiseDados.ipynb
│   ├── analiseDadosNovaDataset.ipynb
│   ├── analiseDadosOverfitting.ipynb
│   └── ModeloRegressaoLogistica.ipynb
│
├── random_forest/
│   ├── ModeloRandomForest_prototipo.ipynb
│   └── ModeloRandomForestDefinitivo.ipynb
│
├── Xgboost/
│   ├── ModeloXGBoostRegression.ipynb
│   └── ModeloXGBoostRegressionNor.ipynb
│
├── .dockerignore
├── docker-compose.yml
├── Dockerfile
├── README.md
├── requirements.txt
└── tempCodeRunnerFile.py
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
📫 Contato
Desenvolvido por Kaike!
---

> Desenvolvido com ❤️ para apoiar profissionais de saúde na prevenção de AVC.
