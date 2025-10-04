# api/model_loader.py
import joblib
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder

from configuration.app_config import MODEL_DIR, MODEL_FILE, SCALER_FILE, IMPUTER_FILE, ENCODER_FILE, FEATURES_FILE, SHAP_FILE

class ModelLoader:
    """
    Classe para carregar e manter o modelo e os pré-processadores.
    """
    def __init__(self):
        self.model = None
        self.scaler = None
        self.imputer = None
        self.encoder = None
        self.explainer = None
        self.features_expected = []
        self._load_all()

    def _load_all(self):
        """Carrega todos os artefatos necessários."""
        try:
            self.model = joblib.load(MODEL_DIR / MODEL_FILE)
            print("✅ Modelo carregado com sucesso.")

            self.explainer = joblib.load(MODEL_DIR / SHAP_FILE)
            print("✅ Explainer SHAP carregado com sucesso.")

            self.scaler = joblib.load(MODEL_DIR / SCALER_FILE)
            print("✅ Scaler carregado com sucesso.")

            try:
                self.imputer = joblib.load(MODEL_DIR / IMPUTER_FILE)
                print("✅ Imputer carregado com sucesso.")
            except FileNotFoundError:
                print("⚠️  Arquivo do imputer não encontrado. Usando SimpleImputer com estratégia 'median'.")
                self.imputer = SimpleImputer(strategy="median")

            try:
                self.encoder = joblib.load(MODEL_DIR / ENCODER_FILE)
                print("✅ Encoder carregado com sucesso.")
            except FileNotFoundError:
                print("⚠️  Arquivo do encoder não encontrado. Usando OneHotEncoder padrão.")
                self.encoder = OneHotEncoder(sparse_output=False, handle_unknown="ignore")

            if hasattr(self.model, 'feature_names_in_'):
                self.features_expected = list(self.model.feature_names_in_)
            elif hasattr(self.model, 'get_booster') and hasattr(self.model.get_booster(), 'feature_names'):
                self.features_expected = self.model.get_booster().feature_names
            else:
                self.features_expected = joblib.load(MODEL_DIR / FEATURES_FILE)

            if self.features_expected:
                print(f"✅ Features esperadas ({len(self.features_expected)} colunas) carregadas.")
            else:
                 print("❌ Não foi possível carregar as features esperadas pelo modelo.")

        except Exception as e:
            print(f"❌ Erro crítico ao carregar arquivos do modelo: {e}")
            self.model = self.scaler = self.imputer = self.encoder = self.explainer = None
            self.features_expected = []

