# 🧠 IA no Combate ao AVC: Previsão de Risco e Detecção por Imagem

[![Python-3.x](https://img.shields.io/badge/Python-3.x-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-teal)](https://fastapi.tiangolo.com/)
[![Scikit-learn](https://img.shields.io/badge/ML-Scikit--learn-orange)](https://scikit-learn.org/stable/)
[![TensorFlow-2.x](https://img.shields.io/badge/DL-TensorFlow-FF6F00?logo=tensorflow)](https://www.tensorflow.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-blue?logo=docker)](https://www.docker.com/)

---

## 🌟 Visão Geral do Ecossistema

Este projeto apresenta um ecossistema de Inteligência Artificial de ponta a ponta, projetado para atuar em duas frentes complementares e cruciais no combate ao Acidente Vascular Cerebral (AVC):

1.  **Frente 1: Previsão de Risco (Machine Learning)**
    Utiliza algoritmos para analisar dados clínicos e demográficos, identificando pacientes com alta propensão a sofrer um AVC. O foco é a **prevenção**, permitindo que profissionais de saúde atuem de forma proativa.

2.  **Frente 2: Detecção por Imagem (Deep Learning)**
    Emprega uma Rede Neural Convolucional (CNN) para analisar imagens de Tomografia Computadorizada (TC) do cérebro, visando um **diagnóstico rápido e preciso**. O foco é a **ação**, acelerando a tomada de decisão em cenários de emergência.

Construímos um pipeline MLOps unificado, que vai desde o pré-processamento de dados e imagens até o treinamento, avaliação e implantação de ambos os modelos através de uma única API conteinerizada, garantindo reproducibilidade, escalabilidade e facilidade de integração em sistemas hospitalares.

---

## 🗂 Estrutura do Repositório Unificado

```text
PROJETO-FINAL-IA/
│
├── .vscode/
├── data/
│   ├── clinical_data/              # Datasets para o modelo de previsão (CSV)
│   │   └── stroke_prediction_dataset.csv
│   └── ct_scan_data/               # Dataset para o modelo de detecção (Imagens)
│       ├── normal/
│       └── stroke/
│
├── notebooks/
│   ├── 1a_analise_dados_clinicos.ipynb
│   ├── 1b_treinamento_xgboost.ipynb
│   ├── 2a_analise_imagens_tc.ipynb
│   └── 2b_treinamento_cnn_resnet.ipynb
│
├── src/
│   └── api/                        # Código-fonte da API FastAPI unificada
│       ├── models_artifacts/       # Modelos, scalers e encoders salvos
│       │   ├── xgboost_risk_model.pkl
│       │   └── cnn_stroke_detector.h5
│       │
│       ├── main.py                 # Código principal com os dois endpoints
│       ├── schemas.py              # Esquemas Pydantic para validação
│       └── processing.py           # Funções de pré-processamento
│
├── .dockerignore
├── docker-compose.yml
├── Dockerfile
├── README.md                       # Este arquivo
└── requirements.txt
````

-----

## 🔬 Frente 1: Previsão de Risco com Dados Clínicos

### 1.1 Processamento de Dados e Engenharia de Features

  * **Imputação**: Valores ausentes (`bmi`) tratados com `SimpleImputer(strategy='median')`.
  * **Codificação**:
      * *One-Hot Encoding* para variáveis nominais (`work_type`, `smoking_status`).
      * *Binary Encoding* para variáveis binárias (`ever_married`, `Residence_type`).
  * **Escalonamento**: `StandardScaler` para normalizar features numéricas (`age`, `avg_glucose_level`, `bmi`) e garantir que todas tenham a mesma importância inicial.
  * **Seleção de Features**: Análise de Correlação e VIF (Variance Inflation Factor) para mitigar multicolinearidade.

### 1.2 Modelagem e Avaliação

  * **Modelo Principal**: **XGBoost**, escolhido pela sua alta performance e robustez, após comparação com Random Forest e Regressão Logística.
  * **Otimização**: Hiperparâmetros ajustados com **Optuna** para maximizar a performance.
  * **Métricas Chave**:
      * **AUC-ROC**: Principal métrica para medir a capacidade de discriminação do modelo.
      * **F1-Score e Recall**: Foco em minimizar **falsos negativos** — o erro mais crítico (não identificar um paciente de alto risco).
      * **Curva de Calibração**: Para garantir que as probabilidades de risco geradas sejam confiáveis.

-----

## 🧠 Frente 2: Detecção por Imagem com Tomografia

### 2.1 Processamento de Imagens

  * **Carregamento**: Imagens carregadas em lotes (batches) com TensorFlow.
  * **Normalização**: Valores de pixel reescalados do intervalo `[0, 255]` para `[0, 1]`, essencial para o treinamento de redes neurais.
  * **Redimensionamento**: Imagens padronizadas para `224x224` pixels para compatibilidade com a arquitetura da CNN.
  * **Data Augmentation**: Transformações aleatórias (rotação, zoom, flip) aplicadas em tempo real durante o treino para aumentar a diversidade do dataset e a robustez do modelo.

### 2.2 Modelagem e Avaliação

  * **Modelo Principal**: **Rede Neural Convolucional (CNN)** utilizando **Transfer Learning** com a arquitetura **EfficientNet** e **DenseNet121**.
  * **Metodologia**: A base da ResNet, já especialista em extrair features visuais, foi congelada, e adicionamos novas camadas de classificação que foram treinadas (fine-tuning) com as imagens de TC para especializar o modelo na detecção de AVC.
  * **Métricas Chave**:
      * **Acurácia e Matriz de Confusão**: Para uma visão clara do desempenho geral e dos tipos de erro.
      * **AUC-ROC**: Para medir a capacidade de distinguir entre um cérebro saudável e um com AVC.
      * **Grad-CAM**: Técnica de interpretabilidade usada para gerar *heatmaps* (mapas de calor) que mostram quais regiões da imagem o modelo "olhou" para fazer seu diagnóstico, aumentando a confiança na previsão.

-----

## 🚀 Implantação Unificada com FastAPI e Docker

A solução completa é servida por uma única API de alta performance com dois endpoints principais:

  * `POST /predict_risk`:

      * **Recebe**: Um JSON com os dados clínicos e demográficos do paciente.
      * **Retorna**: A probabilidade de risco de AVC (`stroke_probability`) e uma classificação de risco (`"Baixo"`, `"Médio"`, `"Alto"`).

  * `POST /predict_scan`:

      * **Recebe**: Um arquivo de imagem de Tomografia Computadorizada (`UploadFile`).
      * **Retorna**: O diagnóstico da imagem (`"AVC Detectado"` / `"Normal"`) e um score de confiança (`confidence_score`).

O **Docker Compose** orquestra o serviço da API, garantindo um ambiente de produção isolado, reprodutível e facilmente escalável.

-----

## 🤝 Contribuição

Contribuições para expandir este ecossistema são muito bem-vindas\!

1.  Faça um **Fork** deste repositório.
2.  Crie uma nova **Branch** para sua feature (`git checkout -b feature/minha-feature`).
3.  Faça o **Commit** das suas mudanças e o **Push** para a sua branch.
4.  Abra um **Pull Request** detalhando suas contribuições.

-----

## 📝 Licença

Desenvolvido com ❤️ por **Kaike\!**

> Este projeto foi concebido como um Trabalho de Conclusão de Curso em Ciência da Computação, com a missão de criar um conjunto de ferramentas de IA que possa, de fato, apoiar profissionais de saúde e salvar vidas através da prevenção e do diagnóstico ágil do AVC.

```
```
