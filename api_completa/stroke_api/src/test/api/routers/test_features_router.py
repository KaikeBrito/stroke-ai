import pytest
from unittest.mock import Mock
from fastapi import HTTPException

# Importar a função do router que queremos testar
# (Assumindo que 'routers' está em 'src/api' como os outros)
from routers.features_router import get_features

# Importar o loader para mockar a dependência
from entities.model_loader import ModelLoader

# Marcamos os testes como assíncronos, pois a rota é async
pytestmark = pytest.mark.asyncio

# --- Testes para get_features ---

async def test_get_features_happy_path():
    """
    Testa o caminho feliz: os assets existem e a lista de features é retornada.
    """
    # Arrange
    mock_assets = Mock(spec=ModelLoader)
    mock_assets.features_expected = ["age", "bmi", "hypertension"]
    
    # Act
    response = await get_features(assets=mock_assets)
    
    # Assert
    assert response == {"expected_features": ["age", "bmi", "hypertension"]}

async def test_get_features_assets_not_loaded():
    """
    Testa o caminho triste: os assets não foram carregados (são None).
    Deve levantar HTTPException 404.
    """
    # Arrange
    mock_assets = None
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        await get_features(assets=mock_assets)
        
    assert exc_info.value.status_code == 404
    assert "Lista de features não encontrada" in exc_info.value.detail

async def test_get_features_list_is_missing():
    """
    Testa o caminho triste: os assets existem, mas a lista de features está vazia/None.
    Deve levantar HTTPException 404.
    """
    # Arrange
    mock_assets = Mock(spec=ModelLoader)
    mock_assets.features_expected = None # Lista está ausente
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        await get_features(assets=mock_assets)
        
    assert exc_info.value.status_code == 404
    assert "Lista de features não encontrada" in exc_info.value.detail
