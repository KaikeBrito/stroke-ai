import pytest
from unittest.mock import Mock
from fastapi import HTTPException

# Importar a função do router que queremos testar
# (Assumindo que 'routers' está em 'src/api' como os outros)
from routers.health_router import health

# Importar o loader para mockar a dependência
from entities.model_loader import ModelLoader

# Marcamos os testes como assíncronos, pois a rota é async
pytestmark = pytest.mark.asyncio

# --- Fixture para Model Assets ---

@pytest.fixture
def mock_model_assets():
    """
    Cria um mock de um objeto ModelLoader com todos os assets carregados.
    """
    assets = Mock(spec=ModelLoader)
    assets.model = Mock(name="MockModel")
    assets.features_expected = ["age", "bmi", "hypertension"]
    assets.scaler = Mock(name="MockScaler")
    assets.imputer = Mock(name="MockImputer")
    assets.encoder = Mock(name="MockEncoder")
    assets.explainer = Mock(name="MockExplainer")
    return assets

# --- Testes para health ---

async def test_health_happy_path(mock_model_assets):
    """
    Testa o caminho feliz: todos os assets estão carregados e o status é 'online'.
    """
    # Act
    response = await health(assets=mock_model_assets)
    
    # Assert
    assert response["status"] == "online"
    assert response["model_loaded"] is True
    assert response["features_loaded"] is True
    assert response["preprocessors_loaded"]["scaler"] is True
    assert response["preprocessors_loaded"]["imputer"] is True
    assert response["preprocessors_loaded"]["encoder"] is True
    assert response["preprocessors_loaded"]["explainer"] is True

async def test_health_assets_not_loaded():
    """
    Testa o caminho triste: a dependência de assets falha (retorna None).
    Deve levantar HTTPException 503.
    """
    # Arrange
    mock_assets = None
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        await health(assets=mock_assets)
        
    assert exc_info.value.status_code == 503
    assert "Model assets não foram carregados" in exc_info.value.detail

async def test_health_partial_assets_loaded(mock_model_assets):
    """
    Testa o caminho parcialmente triste: assets carregados, mas sub-modelos faltam.
    O status deve ser 'error'.
    """
    # Arrange
    # Simula que o modelo principal e o scaler falharam ao carregar
    mock_model_assets.model = None
    mock_model_assets.scaler = None
    
    # Act
    response = await health(assets=mock_model_assets)
    
    # Assert
    assert response["status"] == "error" # Porque o .model é None
    assert response["model_loaded"] is False
    assert response["features_loaded"] is True # Lista de features ainda existe
    assert response["preprocessors_loaded"]["scaler"] is False # Scaler falhou
    assert response["preprocessors_loaded"]["imputer"] is True # Imputer ainda existe
