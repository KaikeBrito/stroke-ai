import os
import sys
from flask import Blueprint, request, jsonify, current_app
from werkzeug.exceptions import BadRequest
import json

# Adicionar o diretório pai ao path para importar os módulos da API original
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

try:
    from api.schemas import PatientData, PredictionResponse, HealthStatus, FeaturesResponse
    from api.model_loader import ModelLoader
    from api.processing import preprocess_data
except ImportError as e:
    print(f"Erro ao importar módulos da API: {e}")

prevention_bp = Blueprint('prevention', __name__)

# Instância global do carregador de modelos
model_assets = None

def get_model_assets():
    global model_assets
    if model_assets is None:
        model_assets = ModelLoader()
    return model_assets

@prevention_bp.route('/health', methods=['GET'])
def health():
    """Verifica a saúde da API de prevenção"""
    try:
        assets = get_model_assets()
        if not assets:
            return jsonify({
                'status': 'error',
                'model_loaded': False,
                'message': 'Model assets não foram carregados.'
            }), 503
        
        return jsonify({
            'status': 'online' if assets.model else 'error',
            'model_loaded': bool(assets.model),
            'features_loaded': bool(assets.features_expected),
            'preprocessors_loaded': {
                'scaler': bool(assets.scaler),
                'imputer': bool(assets.imputer),
                'encoder': bool(assets.encoder),
            },
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Erro ao verificar saúde da API: {str(e)}'
        }), 500

@prevention_bp.route('/features', methods=['GET'])
def get_features():
    """Retorna a lista de features que o modelo espera"""
    try:
        assets = get_model_assets()
        if not assets or not assets.features_expected:
            return jsonify({'error': 'Lista de features não encontrada.'}), 404
        
        return jsonify({'expected_features': assets.features_expected})
    except Exception as e:
        return jsonify({'error': f'Erro ao obter features: {str(e)}'}), 500

# Em: src/routes/prevention.py
# Não se esqueça de importar o traceback no início do arquivo, se já não estiver lá
import traceback

@prevention_bp.route('/predict', methods=['POST'])
def predict():
    """Recebe os dados do paciente, pré-processa e retorna a predição de risco de AVC"""
    try:
        print("\n--- PASSO 1: Carregando assets do modelo ---")
        assets = get_model_assets()
        if not assets or not assets.model:
            return jsonify({'error': 'Modelo não está disponível.'}), 503
        print("Assets carregados com sucesso.")

        print("\n--- PASSO 2: Recebendo e validando JSON ---")
        data_dict = request.get_json()
        if not data_dict:
            return jsonify({'error': 'Dados não fornecidos.'}), 400
        print("JSON recebido:", data_dict)
        
        # O Pydantic (ou outra classe) deveria validar aqui.
        # Se a validação falhar, ela levantará uma exceção que será capturada abaixo.
        patient_data = PatientData(**data_dict)
        print("Dados validados com sucesso no objeto PatientData.")

        print("\n--- PASSO 3: Pré-processando os dados ---")
        # Este é o ponto mais provável de falha agora.
        X = preprocess_data(patient_data, assets)
        print("Dados pré-processados com sucesso.")
        print(f"Shape do DataFrame final (X): {X.shape}")
        print(f"Colunas do DataFrame final: {X.columns.tolist()}")

        # Verificar se o número de colunas bate
        if X.shape[1] != len(assets.features_expected):
             print(f"ALERTA: O número de colunas geradas ({X.shape[1]}) não bate com o esperado ({len(assets.features_expected)})!")
             # Dependendo da sua lógica, isso pode ou não ser um erro fatal.

        print("\n--- PASSO 4: Fazendo a predição ---")
        raw_proba = assets.model.predict_proba(X)[0][1]
        proba = round(float(raw_proba), 4)
        print(f"Predição realizada com sucesso. Probabilidade Bruta: {proba}")

        threshold = 0.3
        prediction = 1 if proba >= threshold else 0
        risk = "Alto" if prediction == 1 else "Baixo"

        return jsonify({
            'stroke_probability': proba,
            'stroke_risk': risk,
            'prediction': prediction
        })

    except Exception as e:
        # ESTA É A PARTE MAIS IMPORTANTE PARA A DEPURAÇÃO
        print("\n--- !!! OCORREU UMA EXCEÇÃO INESPERADA !!! ---")
        print(f"Tipo de erro: {type(e).__name__}")
        print(f"Mensagem de erro: {str(e)}")
        print("--- Traceback completo ---")
        traceback.print_exc() # Imprime o stack trace completo no terminal
        print("--------------------------")
        
        # Retornamos 500 para indicar um erro interno do servidor, não um erro do cliente
        return jsonify({'error': f'Erro interno no servidor ao processar os dados: {str(e)}'}), 500

@prevention_bp.route('/info', methods=['GET'])
def get_info():
    """Retorna informações sobre a API de prevenção"""
    return jsonify({
        'name': 'API de Prevenção de AVC',
        'version': '1.3.0',
        'description': 'API para prever o risco de AVC com base nos dados do paciente',
        'model_accuracy': '98%',
        'features': [
            'gender', 'age', 'hypertension', 'heart_disease', 
            'ever_married', 'work_type', 'residence_type', 
            'avg_glucose_level', 'bmi', 'smoking_status'
        ]
    })

