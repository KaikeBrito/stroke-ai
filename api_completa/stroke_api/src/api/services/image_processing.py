import numpy as np
from PIL import Image
import io
from tensorflow.keras.applications.efficientnet import preprocess_input

def preprocess_image(image_bytes: bytes, target_width: int, target_height: int) -> np.ndarray:
    """
    Pré-processa a imagem em bytes para o formato exato esperado pelo modelo EfficientNet.
    """
    try:
        image = Image.open(io.BytesIO(image_bytes))
        
        if image.mode != "RGB":
            image = image.convert("RGB")
            
        image = image.resize((target_width, target_height))
        
        image_array = np.array(image)
        
        image_batch = np.expand_dims(image_array, axis=0)
        
        processed_image = preprocess_input(image_batch)
        
        return processed_image
        
    except Exception as e:
        raise ValueError(f"Não foi possível processar a imagem. Erro: {e}")