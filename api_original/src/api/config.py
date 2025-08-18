# api/config.py
from pathlib import Path
import os

# --- Diretório de modelos ---
# Esta abordagem é mais robusta para evitar erros de importação.
# Assumimos que o diretório 'models' está no mesmo nível que o diretório 'api'.
# Ex: /src/api e /src/models

# O diretório base é o diretório do pacote 'api'
API_DIR = Path(__file__).parent
BASE_DIR = API_DIR.parent  # Sobe um nível para /src

MODEL_DIR = BASE_DIR / "models"

# Verifica se está em um ambiente Docker como alternativa
DOCKER_MODEL_DIR = Path("/app/models")
if DOCKER_MODEL_DIR.exists():
    MODEL_DIR = DOCKER_MODEL_DIR

# Nomes dos arquivos do modelo e pré-processadores
MODEL_FILE = "xgb_model_classification_real.pkl"
SCALER_FILE = "numeric_scaler.pkl"
IMPUTER_FILE = "imputer_median_numeric.pkl"
ENCODER_FILE = "onehot_encoder.pkl"
FEATURES_FILE = "model_features.pkl"

# Imprime o caminho do modelo para depuração
print(f"INFO: Diretório de modelos configurado para: {MODEL_DIR.resolve()}")
if not MODEL_DIR.exists():
    print(f"WARNING: O diretório de modelos não foi encontrado em: {MODEL_DIR.resolve()}")

