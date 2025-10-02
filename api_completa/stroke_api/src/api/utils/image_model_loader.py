# utils/image_model_loader.py
import tensorflow as tf
from configuration.app_config import MODEL_DIR, DETECTION_MODEL_FILE, CLASS_NAMES
from configuration.logging_config import logger
import os

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2' 
tf.get_logger().setLevel('ERROR')

class ImageModelLoader:
    """
    Carrega o modelo de detecção da forma mais simples e direta possível
    para garantir a máxima estabilidade na predição.
    """
    def __init__(self):
        self.model = None
        self.class_names = []
        self._load_all()

    def _load_all(self):
        """Carrega o modelo .h5 e a lista de nomes das classes."""
        try:
            model_path = MODEL_DIR / DETECTION_MODEL_FILE
            
            logger.info(f"Carregando modelo de detecção de: {model_path}")
            self.model = tf.keras.models.load_model(model_path)
            self.class_names = CLASS_NAMES
            
            logger.info("✅ Modelo de Detecção por Imagem carregado com sucesso.")
            logger.info(f"   - Classes do modelo: {self.class_names}")

        except Exception as e:
            logger.error(f"❌ Erro crítico ao carregar o modelo de imagem (.h5): {e}", exc_info=True)
            self.model = None
            self.class_names = []