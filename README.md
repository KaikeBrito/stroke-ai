🧠 Prevenção e Detecção de AVC com Inteligência Artificial
🌟 Visão Geral
O projeto AVC-IA é um ecossistema de inteligência artificial projetado para apoiar a decisão clínica em duas frentes cruciais no combate ao Acidente Vascular Cerebral (AVC):

Previsão de Risco (Machine Learning): Utiliza dados clínicos e demográficos para identificar pacientes com risco elevado de sofrer um AVC, permitindo intervenções preventivas.

Detecção por Imagem (Deep Learning): Analisa imagens de tomografia computadorizada (TC) do cérebro para classificar a presença de um AVC, visando acelerar o diagnóstico em cenários de emergência.

Construímos um pipeline MLOps completo, desde a análise exploratória e pré-processing de dados até o treinamento, avaliação e implantação dos modelos via uma API RESTful conteinerizada, garantindo reproducibilidade, escalabilidade e facilidade de integração.

🗂 Estrutura do Repositório
A estrutura foi organizada de forma modular para separar claramente as etapas do projeto, desde os dados brutos até os modelos específicos e a API de produção.

Plaintext

PROJETO-FINAL-IA/
│
├── .vscode/                  # Configurações do ambiente VSCode
├── api_teste/                # Testes de integração para a API
├── dados/                    # Datasets brutos (CSV)
├── dados_processados/        # Datasets limpos e pré-processados
├── dados_testes/             # Datasets para testes automatizados
├── images/                   # Imagens e logos para o README
│
├── modelagem_dataset/        # Notebooks de análise exploratória e feature engineering
│
├── knn_classification/       # Modelagem com K-Nearest Neighbors
├── lgbm/                     # Modelagem com LightGBM
├── random_forest/            # Modelagem com Random Forest
├── regressao_logistica/      # Modelagem com Regressão Logística
├── xgboost_classification/   # Modelagem com XGBoost (Classificação)
├── xgboost_regressor/        # Modelagem com XGBoost (Regressão - se aplicável)
│
├── src/
│   └── api/                  # Código-fonte da API em FastAPI
│       ├── models/           # Esquemas Pydantic para a API
│       ├── main.py           # Endpoint principal da API
│       ├── test_api.py       # Testes para os endpoints
│       └── ...
│
├── .dockerignore             # Arquivos a serem ignorados pelo Docker
├── docker-compose.yml        # Orquestração dos contêineres (API, etc.)
├── Dockerfile                # Definição do contêiner da aplicação
├── README.md                 # Documentação do projeto (este arquivo)
├── requirements.txt          # Dependências Python do projeto
└── ...
🧪 Processamento de Dados e Engenharia de Features
1. Limpeza e Imputação
Valores ausentes da feature bmi foram tratados utilizando SimpleImputer(strategy='median') para evitar o impacto de outliers.

Linhas com dados irrelevantes ou colunas vazias foram removidas.

2. Codificação e Escalonamento
One-Hot Encoding: Aplicado a variáveis categóricas nominais como work_type e smoking_status.

Binary Encoding: Usado para variáveis binárias como ever_married e Residence_type para representação numérica (0/1).

StandardScaler: As features numéricas (age, avg_glucose_level, bmi) foram normalizadas (média 0, desvio padrão 1) para que suas escalas não influenciassem indevidamente os modelos.

3. Seleção de Features
Análise de Correlação: Matriz de correlação para identificar a relação linear entre as features e a variável alvo (stroke).

VIF (Variance Inflation Factor): Utilizado para detectar e mitigar a multicolinearidade. VIF age como um "detector de redundância", identificando features que fornecem a mesma informação.

PCA (Principal Component Analysis): Empregado para reduzir a dimensionalidade, comprimindo as features em componentes principais que retêm a maior parte da variância, otimizando o treinamento.

📊 Modelo 1: Previsão de Risco com Dados Clínicos
Modelos Treinados
Comparamos diversos algoritmos para encontrar o de melhor performance para prever o risco de AVC.

Modelo	Arquitetura	Vantagem Principal
Regressão Logística	Linear	Alta interpretabilidade, ótimo baseline.
Random Forest	Ensemble (Bagging)	Robusto a overfitting e captura interações complexas.
XGBoost	Ensemble (Boosting)	Alta performance, velocidade e controle granular sobre o modelo.
LightGBM	Ensemble (Boosting)	Variação do GBM otimizada para velocidade e menor uso de memória.
KNN	Baseado em Instância	Simples e eficaz em espaços de features bem definidos.
Otimização de Hiperparâmetros
Utilizamos o framework Optuna para realizar uma busca Bayesiana eficiente pelos melhores hiperparâmetros (n_estimators, max_depth, learning_rate, etc.). Este processo é análogo a um chef experiente ajustando os temperos de uma receita para encontrar o "sabor" perfeito do modelo.

Métricas de Desempenho
AUC-ROC: Principal métrica, avalia a capacidade geral do modelo de discriminar entre pacientes de alto e baixo risco.

Precision, Recall & F1-Score: Foco em minimizar falsos negativos (não identificar um paciente de alto risco), que é o erro mais crítico neste contexto.

Acurácia Balanceada: Essencial para lidar com o forte desbalanceamento de classes no dataset de AVC.

Matriz de Confusão: Visualização clara dos acertos e erros do modelo.

Curva de Calibração & Brier Score: Avalia se as probabilidades previstas pelo modelo são confiáveis.

O XGBoost e o LightGBM apresentaram os melhores resultados, com um excelente balanço entre AUC, F1-Score e velocidade de treinamento.

🧠 Modelo 2: Detecção de AVC por Tomografia Computadorizada
Para complementar a previsão, desenvolvemos um modelo de Deep Learning que analisa imagens de Tomografia Computadorizada (TC) do cérebro.

Dataset: Brain Stroke CT Dataset

Arquitetura: Rede Neural Convolucional (CNN), utilizando Transfer Learning com o modelo ResNet50 pré-treinado na ImageNet.

Metodologia: Congelamos as camadas convolucionais base e realizamos um fine-tuning (ajuste fino) da camada de classificação final com o nosso dataset de tomografias. Isso especializa o modelo para a tarefa de detectar lesões de AVC.

Pré-processamento de Imagem:

Normalização de pixels para o intervalo [0, 1].

Redimensionamento para 224x224 pixels.

Data Augmentation: Aplicação de rotações, zooms e flips aleatórios para aumentar a robustez do modelo.

Interpretabilidade: Técnicas como Grad-CAM são utilizadas para gerar heatmaps (mapas de calor) que indicam visualmente as áreas da TC que o modelo considerou mais importantes para o seu diagnóstico.

🚀 Implantação com FastAPI e Docker
API Endpoints
A solução é disponibilizada através de uma API RESTful de alta performance.

GET /health: Verifica o status da API e se os artefatos (modelos, scalers) foram carregados.

POST /predict: Recebe um JSON com as features clínicas do paciente.

Retorna: stroke_probability, stroke_risk ("Baixo", "Médio", "Alto") e prediction (0 ou 1).

POST /predict_ct_scan: Recebe um arquivo de imagem (TC).

Retorna: stroke_detected (true/false) e confidence_score.

Conteinerização
O projeto utiliza Docker Compose para orquestrar os serviços:

Serviço api: Executa a aplicação FastAPI, expondo a porta 8000.

Isolamento: Garante que o ambiente de execução seja consistente e isolado.

Escalabilidade: Permite escalar facilmente o número de instâncias da API para lidar com alta carga.

🤝 Contribuição
Contribuições são muito bem-vindas! Se você tem ideias para melhorar o projeto, siga estes passos:

Faça um Fork deste repositório.

Crie uma nova Branch (git checkout -b feature/sua-feature).

Faça o Commit das suas mudanças (git commit -m 'Adiciona nova feature').

Faça o Push para a sua branch (git push origin feature/sua-feature).

Abra um Pull Request.

📝 Licença
Desenvolvido por Kaike!

Este projeto foi desenvolvido com ❤️ como um Trabalho de Conclusão de Curso em Ciência da Computação, com o objetivo de criar ferramentas que possam apoiar profissionais de saúde e melhorar os resultados dos pacientes.
