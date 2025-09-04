# tests/test_detection_router.py

import pytest
from fastapi.testclient import TestClient
from fastapi import FastAPI
from unittest.mock import MagicMock, patch
import numpy as np
import io
from PIL import Image

# Importe o router que você quer testar
# Este import funcionará assim que o pytest for configurado corretamente
from api.routers.detection_router import router, get_image_model_assets

# --- Configuração do Ambiente de Teste ---

# 1. Crie uma aplicação FastAPI apenas para os testes, incluindo seu router.
app = FastAPI()
app.include_router(router)

# 2. Crie um mock para a classe ImageModelLoader.
#    Não queremos carregar o modelo real do TensorFlow nos testes.
mock_model = MagicMock()
# Simule a saída do model.predict(). Deve ser um array numpy aninhado.
# Ex: [[prob_normal, prob_ischemia, prob_bleeding]]
mock_model.predict.return_value = np.array([[0.1, 0.8, 0.1]]) # Ischemia é a classe mais provável

mock_model_assets = MagicMock()
mock_model_assets.model = mock_model
mock_model_assets.class_names = ["Normal", "Ischemia", "Bleeding"]

# 3. Use o sistema de injeção de dependência do FastAPI para substituir
#    a dependência real (get_image_model_assets) pelo nosso mock.
def override_get_image_model_assets():
    """Função que retorna nossos assets mockados."""
    return mock_model_assets

# Sobrescreve a dependência em toda a aplicação de teste
app.dependency_overrides[get_image_model_assets] = override_get_image_model_assets


# 4. Use o TestClient do FastAPI para fazer requisições à app de teste.
client = TestClient(app)

# --- Funções Auxiliares ---

def create_fake_image_bytes(file_format="jpeg") -> bytes:
    """Cria uma imagem falsa em memória e retorna seus bytes."""
    image = Image.new('RGB', (100, 100), color = 'red')
    buffer = io.BytesIO()
    image.save(buffer, format=file_format)
    buffer.seek(0)
    return buffer.getvalue()

# --- Testes para o Endpoint /detection/image ---

def test_predict_from_image_success():
    """
    Testa o caso de sucesso: envia uma imagem válida e espera uma predição correta.
    """
    fake_image = create_fake_image_bytes()
    files = {'file': ('test_image.jpg', fake_image, 'image/jpeg')}
    
    response = client.post("/detection/image", files=files)

    # Asserts
    assert response.status_code == 200
    data = response.json()
    assert data["predicted_class"] == "Ischemia" # Baseado no nosso mock_model.predict
    assert data["confidence"] == pytest.approx(0.8)
    assert data["has_stroke"] is True
    assert data["stroke_type"] == "Ischemia"
    assert "Normal" in data["all_probabilities"]
    assert data["all_probabilities"]["Ischemia"] == pytest.approx(0.8)

def test_predict_from_image_invalid_file_type():
    """
    Testa o caso de erro: envia um arquivo que não é uma imagem.
    """
    files = {'file': ('test.txt', b'this is not an image', 'text/plain')}
    
    response = client.post("/detection/image", files=files)
    
    assert response.status_code == 400
    assert "não é uma imagem válida" in response.json()["detail"]

def test_predict_from_image_model_not_available():
    """
    Testa o caso de erro: o modelo não está carregado/disponível.
    """
    # Temporariamente, sobrescrevemos a dependência para retornar None
    app.dependency_overrides[get_image_model_assets] = lambda: None
    
    fake_image = create_fake_image_bytes()
    files = {'file': ('test_image.jpg', fake_image, 'image/jpeg')}
    
    response = client.post("/detection/image", files=files)
    
    assert response.status_code == 503
    assert "Modelo de imagem não está disponível" in response.json()["detail"]
    
    # Restaura a dependência original para não afetar outros testes
    app.dependency_overrides[get_image_model_assets] = override_get_image_model_assets


# --- Testes para o Endpoint /detection/image/visualize ---

@patch('api.routers.detection_router.get_visual_analysis')
def test_visualize_prediction_success(mock_get_visual_analysis):
    """
    Testa o caso de sucesso do endpoint de visualização.
    """
    # Define o que a função mockada deve retornar: bytes de uma imagem falsa
    fake_result_image_bytes = b"fake_grad_cam_image"
    mock_get_visual_analysis.return_value = fake_result_image_bytes
    
    fake_upload_image_bytes = create_fake_image_bytes()
    files = {'file': ('test_image.jpg', fake_upload_image_bytes, 'image/jpeg')}
    
    response = client.post("/detection/image/visualize", files=files)
    
    # Asserts
    assert response.status_code == 200
    assert response.content == fake_result_image_bytes
    assert response.headers['content-type'] == 'image/jpeg'
    
    # Verifica se a função de análise foi chamada
    mock_get_visual_analysis.assert_called_once()


def test_visualize_prediction_model_not_available():
    """
    Testa o caso de erro onde o modelo não está disponível para visualização.
    """
    # Temporariamente, sobrescrevemos a dependência para retornar None
    app.dependency_overrides[get_image_model_assets] = lambda: None
    
    fake_image = create_fake_image_bytes()
    files = {'file': ('test_image.jpg', fake_image, 'image/jpeg')}
    
    response = client.post("/detection/image/visualize", files=files)
    
    assert response.status_code == 503
    assert "Modelo de imagem não está disponível" in response.json()["detail"]
    
    # Restaura a dependência
    app.dependency_overrides[get_image_model_assets] = override_get_image_model_assets
