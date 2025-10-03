# ==============================================================================
#      CONFIGURAÇÃO CENTRAL DA STROKE API (VERSÃO UNIVERSAL - LOCAL E NUVEM)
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
# 2. CARREGAMENTO DE VARIÁVEIS DE AMBIENTE
# ------------------------------------------------------------------------------
# Esta linha procura por um arquivo .env no diretório do projeto e o carrega.
# Em produção (Railway), o arquivo .env não existirá, e esta linha não fará nada.
# Em desenvolvimento local, ele carregará as suas variáveis do arquivo .env.
load_dotenv(dotenv_path=PROJECT_ROOT / ".env")

# ------------------------------------------------------------------------------
# 3. CONFIGURAÇÃO DO BANCO DE DADOS (POSTGRESQL)
# ------------------------------------------------------------------------------
# Agora, os.getenv() encontrará as variáveis:
# - Do Railway, quando estiver na nuvem.
# - Do seu arquivo .env, quando estiver na sua máquina.
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("ERRO: A variável de ambiente DATABASE_URL não foi definida (nem no ambiente, nem no arquivo .env).")

# ------------------------------------------------------------------------------
# 4. CONFIGURAÇÕES DE SEGURANÇA E AUTENTICAÇÃO (JWT)
# ------------------------------------------------------------------------------
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise ValueError("ERRO: A variável de ambiente SECRET_KEY não foi definida.")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24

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

