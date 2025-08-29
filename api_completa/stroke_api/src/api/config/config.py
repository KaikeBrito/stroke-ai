# api/config.py
from pathlib import Path

API_DIR = Path(__file__).parent
BASE_DIR = API_DIR.parent

MODEL_DIR = BASE_DIR / "models"

DOCKER_MODEL_DIR = Path("/app/models")
if DOCKER_MODEL_DIR.exists():
    MODEL_DIR = DOCKER_MODEL_DIR

DETECTION_MODEL_FILE = "modelo_detector_avc_efficientNet_teste.h5"
IMG_HEIGHT = 260
IMG_WIDTH = 260
CLASS_NAMES = ["Bleeding", "Ischemia", "Normal"]

MODEL_FILE = "xgb_model_classification_original.pkl"
SCALER_FILE = "numeric_scaler.pkl"
IMPUTER_FILE = "imputer_median_numeric.pkl"
ENCODER_FILE = "onehot_encoder.pkl"
FEATURES_FILE = "model_features.pkl"
SHAP_FILE = "shap_explainer.pkl"

print(f"INFO: Diretório de modelos configurado para: {MODEL_DIR.resolve()}")
if not MODEL_DIR.exists():
    print(f"WARNING: O diretório de modelos não foi encontrado em: {MODEL_DIR.resolve()}")

