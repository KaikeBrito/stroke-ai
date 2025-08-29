import tensorflow as tf
from config.config import MODEL_DIR, DETECTION_MODEL_FILE, CLASS_NAMES

class ImageModelLoader:
    """
    Classe para carregar e manter o modelo de detecção por imagem e seus metadados.
    """
    def __init__(self):
        self.model = None
        self.class_names = []
        self._load_all()

    def _load_all(self):
        """Carrega o modelo .h5 e a lista de nomes das classes."""
        try:
            model_path = MODEL_DIR / DETECTION_MODEL_FILE
            self.model = tf.keras.models.load_model(model_path)
            self.class_names = CLASS_NAMES
            print("✅ Modelo de Detecção por Imagem carregado com sucesso.")
            print(f"   - Classes do modelo: {self.class_names}")

        except Exception as e:
            print(f"❌ Erro crítico ao carregar o modelo de imagem (.h5): {e}")
            self.model = None
            self.class_names = []