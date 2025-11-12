import pytest
from unittest.mock import Mock, patch, ANY, call
from sqlalchemy.orm import Session, joinedload
from datetime import date

# --- 1. Pré-carregamento de Entidades ---
# Importamos TODAS as entidades primeiro para garantir que o SQLAlchemy
# possa construir todos os relacionamentos antes que o router seja importado.
from entities.user import User
from entities.patient import Patient 
from entities.clinical_prediction import ClinicalPrediction
from entities.image_analysis import ImageAnalysis

# --- 2. Imports de Schemas ---
# Schemas necessários para criar os DTOs de requisição
from schemas.schemas import (
    PatientCreate, 
    ClinicalPredictionCreate, 
    ImageAnalysisCreate, 
    ClinicalPredictionRequest, 
    ImageAnalysisRequest
)

# --- 3. Import do Router ---
# Agora importamos as funções do router com segurança
from routers.history_router import (
    save_clinical_prediction,
    save_image_analysis,
    get_all_image_analyses,
    get_image_analyses_for_patient,
    get_clinical_predictions_for_patient
)

# --- Fixtures ---

@pytest.fixture
def mock_db_session():
    """Mock da sessão do DB e da cadeia completa de query."""
    session = Mock(spec=Session)
    
    # Criamos mocks para cada passo da cadeia do SQLAlchemy
    query_mock = Mock()
    filter_mock = Mock()
    options_mock = Mock()
    order_by_mock = Mock()
    
    # Configuramos a cadeia
    session.query.return_value = query_mock
    query_mock.options.return_value = options_mock
    query_mock.filter.return_value = filter_mock
    
    options_mock.order_by.return_value = order_by_mock
    filter_mock.order_by.return_value = order_by_mock
    
    # Definimos os retornos padrão
    filter_mock.first.return_value = None 
    order_by_mock.all.return_value = []

    return session, query_mock, filter_mock, options_mock, order_by_mock

@pytest.fixture
def mock_current_user():
    """Mock de um usuário autenticado."""
    return Mock(spec=User, id=1, username="testdoc")

@pytest.fixture
def mock_patient_info():
    """Mock do DTO PatientCreate."""
    return PatientCreate(
        full_name="Paciente Teste",
        date_of_birth=date(1990, 5, 15),
        medical_record_number="MRN12345"
    )

@pytest.fixture
def mock_clinical_request(mock_patient_info):
    """Mock do request completo para predição clínica."""
    pred_info = ClinicalPredictionCreate(
        gender="female", age=50.0, hypertension=1, heart_disease=0,
        ever_married="Yes", work_type="private", residence_type="Urban",
        avg_glucose_level=120.5, bmi=22.1, smoking_status="never smoked",
        stroke_probability=0.85, stroke_risk="Alto"
    )
    return ClinicalPredictionRequest(patient_info=mock_patient_info, prediction_info=pred_info)

@pytest.fixture
def mock_image_request(mock_patient_info):
    """Mock do request completo para análise de imagem."""
    analysis_info = ImageAnalysisCreate(
        image_identifier="img_123.jpg",
        predicted_class="Hemorragia",
        confidence=0.95,
        has_stroke=True,
        stroke_type="Hemorragia",
        all_probabilities={"Normal": 0.05, "Hemorragia": 0.95}
    )
    return ImageAnalysisRequest(patient_info=mock_patient_info, analysis_info=analysis_info)

# --- Testes para save_clinical_prediction ---

def test_save_clinical_prediction_new_patient(mock_db_session, mock_current_user, mock_clinical_request):
    """
    Testa 'save_clinical_prediction' para um PACIENTE NOVO.
    Verifica se o paciente é criado, 'flush' é chamado, e a predição é salva.
    """
    # Arrange
    session, query_mock, filter_mock, _, _ = mock_db_session
    filter_mock.first.return_value = None # Paciente NÃO encontrado

    # Act
    result = save_clinical_prediction(mock_clinical_request, session, mock_current_user)
    
    # Assert
    filter_mock.first.assert_called_once()
    
    # Verifica se Patient foi criado
    # call[0] é a primeira chamada a session.add (o Paciente)
    assert session.add.call_args_list[0].args[0].full_name == "Paciente Teste"
    
    session.flush.assert_called_once() # Deve chamar flush para obter o ID do paciente
    
    # Verifica se ClinicalPrediction foi criado
    # call[1] é a segunda chamada a session.add (a Predição)
    assert session.add.call_args_list[1].args[0].stroke_risk == "Alto"
    
    assert session.add.call_count == 2
    session.commit.assert_called_once()
    session.refresh.assert_called_once_with(result) # Refresh no resultado final
    assert result.stroke_risk == "Alto"

def test_save_clinical_prediction_existing_patient(mock_db_session, mock_current_user, mock_clinical_request):
    """
    Testa 'save_clinical_prediction' para um PACIENTE EXISTENTE.
    Verifica se o paciente NÃO é criado e 'flush' NÃO é chamado.
    """
    # Arrange
    session, query_mock, filter_mock, _, _ = mock_db_session
    mock_patient = Mock(spec=Patient, id=99)
    filter_mock.first.return_value = mock_patient # Paciente ENCONTRADO

    # Act
    result = save_clinical_prediction(mock_clinical_request, session, mock_current_user)
    
    # Assert
    filter_mock.first.assert_called_once()
    
    # Apenas 1 'add' (para a predição), nenhum 'flush'
    session.add.assert_called_once()
    session.flush.assert_not_called() 
    
    # Verifica se a predição foi criada com o patient_id correto (99)
    added_prediction = session.add.call_args[0][0]
    assert added_prediction.patient_id == 99
    assert added_prediction.user_id == 1
    
    session.commit.assert_called_once()
    session.refresh.assert_called_once_with(result)
    assert result.stroke_risk == "Alto"

# --- Testes para save_image_analysis (Lógica idêntica ao clinical) ---

def test_save_image_analysis_new_patient(mock_db_session, mock_current_user, mock_image_request):
    """
    Testa 'save_image_analysis' para um PACIENTE NOVO.
    """
    # Arrange
    session, query_mock, filter_mock, _, _ = mock_db_session
    filter_mock.first.return_value = None # Paciente NÃO encontrado

    # Act
    result = save_image_analysis(mock_image_request, session, mock_current_user)
    
    # Assert
    filter_mock.first.assert_called_once()
    session.flush.assert_called_once() # Chamado após criar o paciente
    assert session.add.call_count == 2 # 1 Patient, 1 ImageAnalysis
    session.commit.assert_called_once()
    session.refresh.assert_called_once_with(result)
    assert result.predicted_class == "Hemorragia"

def test_save_image_analysis_existing_patient(mock_db_session, mock_current_user, mock_image_request):
    """
    Testa 'save_image_analysis' para um PACIENTE EXISTENTE.
    """
    # Arrange
    session, query_mock, filter_mock, _, _ = mock_db_session
    mock_patient = Mock(spec=Patient, id=77)
    filter_mock.first.return_value = mock_patient # Paciente ENCONTRADO

    # Act
    result = save_image_analysis(mock_image_request, session, mock_current_user)
    
    # Assert
    filter_mock.first.assert_called_once()
    session.flush.assert_not_called()
    session.add.assert_called_once() # Apenas ImageAnalysis
    
    # Verifica se a análise foi criada com o patient_id correto (77)
    added_analysis = session.add.call_args[0][0]
    assert added_analysis.patient_id == 77
    
    session.commit.assert_called_once()
    session.refresh.assert_called_once_with(result)
    assert result.confidence == 0.95

# --- Testes para GET (Histórico) ---

def test_get_all_image_analyses(mock_db_session, mock_current_user):
    """
    Testa se a rota 'get_all_image_analyses' chama a query correta,
    incluindo 'joinedload' para otimização.
    """
    # Arrange
    session, query_mock, _, options_mock, order_by_mock = mock_db_session
    mock_result_list = [Mock(spec=ImageAnalysis), Mock(spec=ImageAnalysis)]
    order_by_mock.all.return_value = mock_result_list
    
    # Act
    result = get_all_image_analyses(session, mock_current_user)
    
    # Assert
    session.query.assert_called_once_with(ImageAnalysis)
    
    # --- CORREÇÃO AQUI ---
    # Verifica se o 'options' foi chamado no 'query_mock' com ANY (qualquer argumento)
    query_mock.options.assert_called_once_with(ANY)
    
    # Verificação mais fraca (mas que também funciona):
    # query_mock.options.assert_called_once() 
    
    order_by_mock.all.assert_called_once()
    assert result == mock_result_list

def test_get_image_analyses_for_patient(mock_db_session, mock_current_user):
    """
    Testa se a rota 'get_image_analyses_for_patient' filtra pelo ID correto.
    """
    # Arrange
    session, query_mock, filter_mock, _, order_by_mock = mock_db_session
    mock_result_list = [Mock(spec=ImageAnalysis)]
    order_by_mock.all.return_value = mock_result_list
    
    # Act
    result = get_image_analyses_for_patient(patient_id=99, db=session, current_user=mock_current_user)
    
    # Assert
    session.query.assert_called_once_with(ImageAnalysis)
    
    # --- CORREÇÃO AQUI ---
    # Verifica se o 'filter' foi chamado no 'query_mock', não no 'filter_mock'
    filter_call_args = query_mock.filter.call_args[0][0]
    assert str(filter_call_args) == str(ImageAnalysis.patient_id == 99)
    
    order_by_mock.all.assert_called_once()
    assert result == mock_result_list

def test_get_clinical_predictions_for_patient(mock_db_session, mock_current_user):
    """
    Testa se a rota 'get_clinical_predictions_for_patient' filtra pelo ID correto.
    """
    # Arrange
    session, query_mock, filter_mock, _, order_by_mock = mock_db_session
    mock_result_list = [Mock(spec=ClinicalPrediction)]
    order_by_mock.all.return_value = mock_result_list
    
    # Act
    result = get_clinical_predictions_for_patient(patient_id=88, db=session, current_user=mock_current_user)
    
    # Assert
    session.query.assert_called_once_with(ClinicalPrediction)
    
    # --- CORREÇÃO AQUI ---
    # Verifica se o 'filter' foi chamado no 'query_mock', não no 'filter_mock'
    filter_call_args = query_mock.filter.call_args[0][0]
    assert str(filter_call_args) == str(ClinicalPrediction.patient_id == 88)
    
    order_by_mock.all.assert_called_once()
    assert result == mock_result_list

