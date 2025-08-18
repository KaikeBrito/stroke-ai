import os
import numpy as np
import cv2
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import tensorflow as tf
from tensorflow.keras.applications.densenet import preprocess_input
from PIL import Image
import io
import traceback # <-- IMPORTANTE: Adicione esta linha no início

detection_bp = Blueprint('detection', __name__)

# Configurações
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'}
IMG_SIZE = (260, 260)

# Carregar modelo globalmente
MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models', 'modelo_detector_avc_efficientNet.h5')
model = None

# A função load_model está ótima, imprime o erro inicial no console
def load_model():
    global model
    if model is None:
        try:
            model = tf.keras.models.load_model(MODEL_PATH)
            print(f"Modelo de detecção carregado com sucesso de: {MODEL_PATH}")
        except Exception as e:
            print(f"!!! ERRO AO CARREGAR O MODELO DE DETECÇÃO !!!")
            print(f"Erro: {e}")
            model = None
    return model

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def preprocess_image(image_data):
    """Preprocessa a imagem para o modelo"""
    try:
        image = Image.open(io.BytesIO(image_data))
        if image.mode != 'RGB':
            image = image.convert('RGB')
        image = image.resize(IMG_SIZE)
        img_array = np.array(image)
        img_array = preprocess_input(img_array)
        img_array = np.expand_dims(img_array, axis=0)
        return img_array
    except Exception as e:
        raise ValueError(f"Erro no preprocessamento da imagem: {str(e)}")

@detection_bp.route('/health', methods=['GET'])
def health():
    # ... (seu código de health check está bom, sem alterações)
    model_status = load_model() is not None
    return jsonify({
        'status': 'online' if model_status else 'error',
        'model_loaded': model_status,
        'message': 'API de Detecção de AVC funcionando' if model_status else 'Erro ao carregar modelo'
    })

# --- ROTA /detect MODIFICADA PARA DEPURAÇÃO ---
@detection_bp.route('/detect', methods=['POST'])
def detect_stroke():
    """Detecta AVC em imagem de tomografia cerebral"""
    try:
        print("\n--- ROTA /api/detection/detect ACIONADA ---")
        
        print("--- PASSO 1: Carregando modelo de detecção ---")
        current_model = load_model()
        if current_model is None:
            return jsonify({'error': 'Falha ao carregar o modelo. Verifique o console do servidor para o erro original.'}), 503
        print("Modelo carregado com sucesso para esta requisição.")
        
        print("\n--- PASSO 2: Validando o arquivo de imagem ---")
        if 'image' not in request.files:
            return jsonify({'error': 'Nenhuma imagem foi enviada'}), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({'error': 'Nenhum arquivo selecionado'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Formato de arquivo não suportado'}), 400
        print("Arquivo de imagem validado com sucesso.")

        print("\n--- PASSO 3: Pré-processando a imagem ---")
        image_data = file.read()
        processed_image = preprocess_image(image_data)
        print("Imagem pré-processada com sucesso.")
        
        print("\n--- PASSO 4: Fazendo a predição ---")
        predictions = current_model.predict(processed_image)
        print("Predição realizada com sucesso.")
        
        print("\n--- PASSO 5: Interpretando e retornando resultados ---")
        class_names = ['Bleeding', 'Ischemia', 'Normal']
        predicted_class_idx = np.argmax(predictions[0])
        predicted_class = class_names[predicted_class_idx]
        confidence = float(predictions[0][predicted_class_idx])
        
        has_stroke = predicted_class in ['Bleeding', 'Ischemia']
        stroke_type = predicted_class if has_stroke else None
        
        response = {
            'has_stroke': has_stroke,
            'stroke_type': stroke_type,
            'predicted_class': predicted_class,
            'confidence': round(confidence, 4),
            'all_probabilities': {
                class_names[i]: round(float(predictions[0][i]), 4) 
                for i in range(len(class_names))
            }
        }
        print("Resposta preparada:", response)
        return jsonify(response)
        
    except Exception as e:
        # ESTA É A PARTE MAIS IMPORTANTE PARA A DEPURAÇÃO
        print("\n--- !!! OCORREU UMA EXCEÇÃO INESPERADA NA ROTA DETECT !!! ---")
        print(f"Tipo de erro: {type(e).__name__}")
        print(f"Mensagem de erro: {str(e)}")
        print("--- Traceback completo ---")
        traceback.print_exc() # Imprime o stack trace completo no terminal
        print("--------------------------")
        
        return jsonify({'error': f'Erro interno no servidor: {str(e)}'}), 500

# ... (seu código da rota /info continua aqui, sem alterações)
@detection_bp.route('/info', methods=['GET'])
def get_info():
    """Retorna informações sobre a API de detecção"""
    return jsonify({
        'name': 'API de Detecção de AVC',
        'version': '1.0.0',
        'description': 'API para detecção de AVC em imagens de tomografia cerebral',
        'supported_formats': list(ALLOWED_EXTENSIONS),
        'classes': ['Normal', 'Ischemia (AVC Isquêmico)', 'Bleeding (AVC Hemorrágico)'],
        'image_size': IMG_SIZE
    })

