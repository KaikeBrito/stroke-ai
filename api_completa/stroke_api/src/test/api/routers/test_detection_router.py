import pytest
from unittest.mock import Mock, patch, AsyncMock, ANY
from fastapi import HTTPException, UploadFile, Response
from sqlalchemy.orm import Session
from datetime import date
import numpy as np
import io

# Importar as entidades e schemas necessários para os testes
# (Pré-carregamento para resolver dependências do SQLAlchemy)
from entities.user import User
from entities.patient import Patient
from entities.clinical_prediction import ClinicalPrediction
from entities.image_analysis import ImageAnalysis
from entities.image_model_loader import ImageModelLoader
from schemas.schemas import ImagePredictionResponse

# Importar as funções do router que queremos testar
from routers.detection_router import (
    predict_from_image_and_save,
    visualize_prediction
)

# Marcamos todos os testes como assíncronos
pytestmark = pytest.mark.asyncio


# --- Fixtures ---

@pytest.fixture
def mock_db_session():
    """Mock da sessão do DB e do objeto query."""
    session = Mock(spec=Session)
    query_mock = Mock()
    filter_mock = Mock()
    
    session.query.return_value = query_mock
    query_mock.filter.return_value = filter_mock
    # .first() será definido em cada teste
    
    return session, query_mock, filter_mock

@pytest.fixture
def mock_current_user():
    """Mock de um usuário autenticado."""
    return Mock(spec=User, id=1, username="testdoc")

@pytest.fixture
def mock_image_model_assets():
    """Mock dos assets do modelo de imagem carregados."""
    assets = Mock(spec=ImageModelLoader)
    assets.model = Mock()
    # Simula a predição do modelo (classe 1 - Hemorragia - é a mais alta)
    assets.model.predict.return_value = np.array([[0.1, 0.9, 0.0]])
    assets.class_names = ["Normal", "Hemorragia", "Isquemia"]
    return assets

@pytest.fixture
def mock_upload_file():
    """Mock de um UploadFile válido."""
    mock_file = Mock(spec=UploadFile)
    mock_file.content_type = "image/jpeg"
    mock_file.filename = "test_scan.jpg"
    # Mockamos a função async read()
    mock_file.read = AsyncMock(return_value=b"fake_image_bytes")
    return mock_file

# --- Testes para predict_from_image_and_save ---

@patch('routers.detection_router.logger')
# --- CORREÇÃO: Usar AsyncMock para uma função que é "awaited" ---
@patch('routers.detection_router.run_in_threadpool', new_callable=AsyncMock)
@patch('routers.detection_router.preprocess_image')
async def test_predict_new_patient_happy_path(
    mock_preprocess, mock_run_in_threadpool, mock_logger,
    mock_db_session, mock_image_model_assets, mock_current_user, mock_upload_file
):
    """
    Testa o caminho feliz:
    1. Paciente NÃO existe -> é criado.
    2. Imagem é processada e predita.
    3. Análise é salva no DB.
    """
    # --- Arrange ---
    session, query_mock, filter_mock = mock_db_session
    # 1. Paciente NÃO existe
    filter_mock.first.return_value = None 
    
    # Mocks dos serviços
    mock_processed_image = np.random.rand(1, 260, 260, 3) # Array processado
    mock_preprocess.return_value = mock_processed_image
    
    # Mockamos o *retorno* do await run_in_threadpool
    prediction_array = mock_image_model_assets.model.predict.return_value
    mock_run_in_threadpool.return_value = prediction_array
    
    # --- Act ---
    response = await predict_from_image_and_save(
        file=mock_upload_file,
        full_name="Paciente Novo",
        date_of_birth=date(1980, 1, 1),
        medical_record_number="MRN789",
        cpf="12345678901",
        db=session,
        assets=mock_image_model_assets,
        current_user=mock_current_user
    )
    
    # --- Assert ---
    # 1. Verificações do Paciente
    # --- CORREÇÃO AQUI ---
    filter_mock.first.assert_called_once() # Procurou o paciente
    assert session.add.call_count == 2 # 1 para Patient, 1 para ImageAnalysis
    assert session.commit.call_count == 2 # 1 para Patient, 1 para ImageAnalysis
    session.refresh.assert_called_once() # Chamado para o novo paciente
    
    # 2. Verificações do Processamento
    mock_upload_file.read.assert_awaited_once()
    mock_preprocess.assert_called_once_with(b"fake_image_bytes", ANY, ANY)
    
    # --- CORREÇÃO: Usar assert_awaited_once_with ---
    # Verificamos se run_in_threadpool foi "awaited" com os argumentos corretos
    mock_run_in_threadpool.assert_awaited_once_with(
        mock_image_model_assets.model.predict,
        mock_processed_image
    )
    
    # 3. Verificações da Resposta (baseado no mock de predict [[0.1, 0.9, 0.0]])
    assert isinstance(response, ImagePredictionResponse)
    assert response.predicted_class == "Hemorragia"
    assert response.confidence == 0.9
    assert response.has_stroke is True
    assert response.all_probabilities["Normal"] == 0.1
    
    session.rollback.assert_not_called()


@patch('routers.detection_router.logger')
# --- CORREÇÃO: Usar AsyncMock para uma função que é "awaited" ---
@patch('routers.detection_router.run_in_threadpool', new_callable=AsyncMock)
@patch('routers.detection_router.preprocess_image')
async def test_predict_existing_patient_happy_path(
    mock_preprocess, mock_run_in_threadpool, mock_logger,
    mock_db_session, mock_image_model_assets, mock_current_user, mock_upload_file
):
    """
    Testa o caminho onde o paciente JÁ existe.
    1. Paciente é encontrado.
    2. Análise é salva (commit único).
    """
    # --- Arrange ---
    session, query_mock, filter_mock = mock_db_session
    mock_patient = Mock(spec=Patient, id=123)
    # 1. Paciente JÁ existe
    filter_mock.first.return_value = mock_patient
    
    mock_processed_image = np.random.rand(1, 260, 260, 3)
    mock_preprocess.return_value = mock_processed_image

    # Mockamos o *retorno* do await run_in_threadpool
    prediction_array = mock_image_model_assets.model.predict.return_value
    mock_run_in_threadpool.return_value = prediction_array
    
    # --- Act ---
    await predict_from_image_and_save(
        file=mock_upload_file,
        full_name="Paciente Existente", date_of_birth=date(1980, 1, 1),
        medical_record_number="MRN123", cpf="12345678901",
        db=session, assets=mock_image_model_assets, current_user=mock_current_user
    )
    
    # --- Assert ---
    # --- CORREÇÃO AQUI ---
    filter_mock.first.assert_called_once()
    assert session.add.call_count == 1 # Apenas ImageAnalysis
    assert session.commit.call_count == 1 # Apenas ImageAnalysis
    session.refresh.assert_not_called() # Paciente não foi criado
    session.rollback.assert_not_called()
    
    # --- CORREÇÃO: Usar assert_awaited_once_with ---
    mock_run_in_threadpool.assert_awaited_once_with(
        mock_image_model_assets.model.predict,
        mock_processed_image
    )


async def test_predict_model_not_loaded(mock_db_session, mock_current_user, mock_upload_file):
    """Testa se levanta 503 se os assets não estiverem carregados."""
    with pytest.raises(HTTPException) as exc_info:
        await predict_from_image_and_save(
            file=mock_upload_file,
            full_name="Test", date_of_birth=date(1980, 1, 1),
            medical_record_number="MRN123", cpf="12345678901",
            db=mock_db_session, assets=None, current_user=mock_current_user
        )
    assert exc_info.value.status_code == 503
    assert "Modelo de imagem não está disponível" in exc_info.value.detail

async def test_predict_invalid_file_type(mock_db_session, mock_image_model_assets, mock_current_user, mock_upload_file):
    """Testa se levanta 400 se o arquivo não for uma imagem."""
    mock_upload_file.content_type = "application/pdf" # Tipo inválido
    
    with pytest.raises(HTTPException) as exc_info:
        await predict_from_image_and_save(
            file=mock_upload_file,
            full_name="Test", date_of_birth=date(1980, 1, 1),
            medical_record_number="MRN123", cpf="12345678901",
            db=mock_db_session, assets=mock_image_model_assets, current_user=mock_current_user
        )
    assert exc_info.value.status_code == 400
    assert "não é uma imagem válida" in exc_info.value.detail

@patch('routers.detection_router.logger')
@patch('routers.detection_router.preprocess_image')
async def test_predict_processing_exception(
    mock_preprocess, mock_logger,
    mock_db_session, mock_image_model_assets, mock_current_user, mock_upload_file
):
    """Testa se uma exceção genérica (ex: falha no preprocessamento) levanta 500 e faz rollback."""
    # --- Arrange ---
    session, query_mock, filter_mock = mock_db_session
    filter_mock.first.return_value = None # Paciente novo
    
    # Simula falha no 'preprocess_image'
    error_message = "Falha ao processar imagem"
    mock_preprocess.side_effect = Exception(error_message)
    
    # --- Act & Assert ---
    with pytest.raises(HTTPException) as exc_info:
        await predict_from_image_and_save(
            file=mock_upload_file,
            full_name="Test", date_of_birth=date(1980, 1, 1),
            medical_record_number="MRN123", cpf="12345678901",
            db=session, assets=mock_image_model_assets, current_user=mock_current_user
        )
    
    assert exc_info.value.status_code == 500
    assert error_message in exc_info.value.detail
    
    # Garante que o DB fez rollback na transação (do 'db.add(patient)')
    session.rollback.assert_called_once()
    
    # O commit é chamado 1x (para o novo paciente) ANTES da exceção
    session.commit.assert_called_once() 


# --- Testes para visualize_prediction ---

@patch('routers.detection_router.logger')
@patch('routers.detection_router.Response') # Mockamos a classe de Resposta
# --- CORREÇÃO: Usar AsyncMock para uma função que é "awaited" ---
@patch('routers.detection_router.run_in_threadpool', new_callable=AsyncMock)
@patch('routers.detection_router.get_visual_analysis')
async def test_visualize_happy_path(
    mock_get_visual_analysis, mock_run_in_threadpool, mock_response_class, mock_logger,
    mock_image_model_assets, mock_upload_file
):
    """
    Testa o caminho feliz da visualização Grad-CAM.
    """
    # --- Arrange ---
    fake_gradcam_bytes = b"fake_gradcam_image_bytes"
    
    # Mockamos o retorno do 'get_visual_analysis'
    mock_run_in_threadpool.return_value = fake_gradcam_bytes
    
    # Mock da resposta final
    mock_response_instance = Mock(spec=Response)
    mock_response_class.return_value = mock_response_instance
    
    # --- Act ---
    response = await visualize_prediction(
        file=mock_upload_file,
        assets=mock_image_model_assets
    )
    
    # --- Assert ---
    mock_upload_file.read.assert_awaited_once()
    
    # 1. Verifica se 'run_in_threadpool' foi "awaited" corretamente
    # (passando 'get_visual_analysis' como primeiro argumento)
    mock_run_in_threadpool.assert_awaited_once_with(
        mock_get_visual_analysis, 
        model=mock_image_model_assets.model, 
        original_image_bytes=b"fake_image_bytes",
        class_names=mock_image_model_assets.class_names
    )
    
    # 2. Verifica se a Resposta FastAPI foi criada corretamente
    mock_response_class.assert_called_once()
    # Pega os argumentos da chamada ao construtor da Response
    call_args = mock_response_class.call_args
    assert call_args.kwargs['media_type'] == "image/jpeg"
    # O 'content' é um BytesIO lido, então verificamos o resultado
    assert call_args.kwargs['content'] == fake_gradcam_bytes
    
    # 3. Verifica se a instância da resposta foi retornada
    assert response == mock_response_instance

async def test_visualize_model_not_loaded(mock_upload_file):
    """Testa se levanta 503 se os assets não estiverem carregados."""
    with pytest.raises(HTTPException) as exc_info:
        await visualize_prediction(
            file=mock_upload_file,
            assets=None
        )
    assert exc_info.value.status_code == 503
    assert "Modelo de imagem não está disponível" in exc_info.value.detail

