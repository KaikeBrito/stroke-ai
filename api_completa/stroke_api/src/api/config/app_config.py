# ==============================================================================
#                      CONFIGURAÇÃO CENTRAL DA STROKE API
# ==============================================================================
import os
from pathlib import Path
from dotenv import load_dotenv

# ------------------------------------------------------------------------------
# 1. DEFINIÇÃO DE CAMINHOS (PATHS)
# ------------------------------------------------------------------------------
SRC_DIR = Path(__file__).resolve().parent.parent

PROJECT_ROOT = SRC_DIR.parent.parent

MODEL_DIR = SRC_DIR / "models"

# ------------------------------------------------------------------------------
# 2. CARREGAMENTO DE VARIÁVEIS DE AMBIENTE (.env)
# ------------------------------------------------------------------------------
load_dotenv(dotenv_path=PROJECT_ROOT / ".env")

# ------------------------------------------------------------------------------
# 3. CONFIGURAÇÃO DO BANCO DE DADOS (POSTGRESQL)
# ------------------------------------------------------------------------------
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "stroke_api_db")

if not POSTGRES_PASSWORD:
    raise ValueError("ERRO: A variável de ambiente POSTGRES_PASSWORD não foi definida no arquivo .env")

DATABASE_URL = f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"


# ------------------------------------------------------------------------------
# 4. CONFIGURAÇÕES DE SEGURANÇA E AUTENTICAÇÃO (JWT)
# ------------------------------------------------------------------------------
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise ValueError("ERRO: A variável de ambiente SECRET_KEY não foi definida no arquivo .env")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # O token de acesso expira em 24 horas

# ------------------------------------------------------------------------------
# 5. CONFIGURAÇÕES DOS MODELOS DE MACHINE LEARNING
# ------------------------------------------------------------------------------
DETECTION_MODEL_FILE = "modelo_detector_avc_efficientNet.h5"
IMG_HEIGHT = 260
IMG_WIDTH = 260
CLASS_NAMES = ["Bleeding", "Ischemia", "Normal"]

MODEL_FILE = "xgb_model_classification_real.pkl"
SCALER_FILE = "numeric_scaler.pkl"
IMPUTER_FILE = "imputer_median_numeric.pkl"
ENCODER_FILE = "onehot_encoder.pkl"
FEATURES_FILE = "final_feature_columns.pkl"
SHAP_FILE = "shap_explainer.pkl"


# ------------------------------------------------------------------------------
# 6. DIAGNÓSTICO DE INICIALIZAÇÃO
# ------------------------------------------------------------------------------
print(f"INFO: Diretório de modelos configurado para: {MODEL_DIR.resolve()}")
if not MODEL_DIR.exists():
    print(f"WARNING: O diretório de modelos NÃO foi encontrado em: {MODEL_DIR.resolve()}")
