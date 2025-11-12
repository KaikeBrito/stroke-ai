import pytest
from unittest.mock import Mock
from fastapi import Request, HTTPException

# Importa as funções a serem testadas
# Assumindo que o pytest.ini tem '.../src/api' no pythonpath
from utils.dependencies import get_model_assets, get_image_model_assets

# --- Fixture ---

class SimpleState:
    """
    Um objeto de estado simples. Usamos uma classe real
    para que 'hasattr' funcione como esperado (diferente de um Mock).
    """
    pass

@pytest.fixture
def mock_request():
    """
    Cria um mock de um objeto Request do FastAPI, 
    incluindo uma simulação de 'request.app.state'.
    """
    request = Mock(spec=Request)
    request.app = Mock()
    request.app.state = SimpleState()
    return request

# --- Testes para get_model_assets ---

def test_get_model_assets_happy_path(mock_request):
    """
    Testa o caminho feliz: os assets existem no estado e são retornados.
    """
    # Arrange
    dummy_assets = {"model": "XGBoost", "imputer": "Imputer123"}
    # Adiciona os assets ao estado
    setattr(mock_request.app.state, 'model_assets', dummy_assets)
    
    # Act
    result = get_model_assets(mock_request)
    
    # Assert
    assert result == dummy_assets

def test_get_model_assets_sad_path(mock_request):
    """
    Testa o caminho triste: os assets não existem, levanta HTTPException 503.
    """
    # Arrange
    # (Nenhum asset é adicionado ao estado, 'hasattr' será Falso)
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        get_model_assets(mock_request)
        
    assert exc_info.value.status_code == 503
    assert "Assets do modelo de predição não foram carregados" in exc_info.value.detail

# --- Testes para get_image_model_assets ---

def test_get_image_model_assets_happy_path(mock_request):
    """
    Testa o caminho feliz: os assets do modelo de imagem existem e são retornados.
    """
    # Arrange
    dummy_image_assets = {"model": "EfficientNet", "class_names": ["Normal", "Stroke"]}
    # Adiciona os assets ao estado
    setattr(mock_request.app.state, 'image_model_assets', dummy_image_assets)
    
    # Act
    result = get_image_model_assets(mock_request)
    
    # Assert
    assert result == dummy_image_assets

def test_get_image_model_assets_sad_path(mock_request):
    """
    Testa o caminho triste: os assets de imagem não existem, levanta HTTPException 503.
    """
    # Arrange
    # (Nenhum asset é adicionado ao estado, 'hasattr' será Falso)
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        get_image_model_assets(mock_request)
        
    assert exc_info.value.status_code == 503
    assert "Assets do modelo de imagem não foram carregados" in exc_info.value.detail
