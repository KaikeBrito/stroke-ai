import pytest
from unittest.mock import Mock, patch, ANY, call
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from datetime import date
import numpy as np
from pydantic import ValidationError
from freezegun import freeze_time

# --- 1. Pré-carregamento de Entidades ---
# Importamos TODAS as entidades primeiro para garantir que o SQLAlchemy
# possa construir todos os relacionamentos antes que o router seja importado.
from entities.user import User, UserRole
from entities.patient import Patient 
from entities.clinical_prediction import ClinicalPrediction
# --- CORREÇÃO: Adicionamos a entidade que faltava para o Mapper[User] ---
from entities.image_analysis import ImageAnalysis 

# --- 2. Imports de Schemas ---
from schemas.schemas import (
    ClinicalAssessmentRequest, 
    PatientCreate, 
    PatientInfo,
    ClinicalData, 
    PatientData,
    PredictionResponse
)
from entities.model_loader import ModelLoader

# --- 3. Import do Router ---
from routers.predict_router import predict_and_save_assessment

# Vamos manter os testes síncronos, já que a rota é síncrona.
# pytestmark = pytest.mark.asyncio 


# --- Fixtures ---

@pytest.fixture
def mock_db_session():
# ... (código existente sem alterações) ...
    """Mock da sessão do DB e da cadeia completa de query."""
    session = Mock(spec=Session)
    
    query_mock = Mock()
    filter_mock = Mock()
    
    session.query.return_value = query_mock
    query_mock.filter.return_value = filter_mock
    
    filter_mock.first.return_value = None # Padrão: paciente não encontrado

    return session, query_mock, filter_mock

@pytest.fixture
def mock_current_user():
# ... (código existente sem alterações) ...
    """Mock de um usuário autenticado."""
    # --- CORREÇÃO: Retornamos um objeto User real (desanexado) ---
    # A lógica do SQLAlchemy falha ao tentar processar um Mock
    # em um construtor de relationship().
    return User(
        id=1, 
        username="testdoc",
        email="test@doc.com",
        hashed_password="hashed_password",
        is_active=True,
        is_verified=True,
        role=UserRole.DOCTOR 
    )

@pytest.fixture
def mock_model_assets():
# ... (código existente sem alterações) ...
    """Mock dos assets do modelo de predição (tabular)."""
    assets = Mock(spec=ModelLoader)
    
    # Mock do modelo
    assets.model = Mock()
    assets.model.predict_proba.return_value = np.array([[0.2, 0.8]]) # 80% de risco
    
    # Mock do explicador SHAP
    assets.explainer = Mock()
    assets.explainer.shap_values.return_value = [np.array([
        [0.1, -0.2, 0.5, 0.3] # Mock de 4 valores shap
    ])]
    
    # Mocks de flags (para 'bool(assets.explainer)' etc.)
    assets.features_expected = ['age', 'bmi', 'hypertension', 'gender_male']
    assets.scaler = Mock()
    assets.imputer = Mock()
    assets.encoder = Mock()
    
    return assets

@pytest.fixture
def mock_patient_info_dict():
# ... (código existente sem alterações) ...
    """Cria um DICIONÁRIO de info de paciente válido."""
    return {
        "full_name": "Paciente de Teste",
        "date_of_birth": date(1980, 10, 31),
        "medical_record_number": "MRN555",
        "cpf": "11122233344"
    }

@pytest.fixture
def mock_clinical_data_dto():
# ... (código existente sem alterações) ...
    """Cria um DTO de dados clínicos válido."""
    return ClinicalData(
        gender="female",
        hypertension=1,
        heart_disease=0,
        ever_married="Yes",
        work_type="private",
        residence_type="Urban",
        avg_glucose_level=150.0,
        bmi=29.0,
        smoking_status="smokes"
    )

@pytest.fixture
def mock_request_data(mock_patient_info_dict, mock_clinical_data_dto):
# ... (código existente sem alterações) ...
    """Cria um DTO de requisição válido."""
    # Passamos um dict para patient_info 
    # Isso evita o erro de validação de tipo (PatientInfo vs PatientCreate)
    # que estava causando a falha no setup da fixture.
    return ClinicalAssessmentRequest(
        patient_info=mock_patient_info_dict,
        clinical_data=mock_clinical_data_dto
    )

# --- Testes ---

@freeze_time("2025-10-31") # Fixa a data para o cálculo da idade
@patch('routers.predict_router.process_shap_values')
@patch('routers.predict_router.preprocess_data')
def test_predict_new_patient_happy_path(
# ... (código existente sem alterações) ...
    mock_preprocess, mock_process_shap,
    mock_db_session, mock_model_assets, mock_current_user, mock_request_data
):
    """
    Testa o caminho feliz:
    1. Paciente NÃO existe -> é criado.
    2. Predição e SHAP são calculados.
    3. Paciente e Predição são salvos no DB.
    """
    # --- Arrange ---
    session, query_mock, filter_mock = mock_db_session
    filter_mock.first.return_value = None # Paciente não encontrado
    
    mock_preprocessed_df = Mock() # Simula o DataFrame processado
    mock_preprocess.return_value = mock_preprocessed_df
    
    mock_risk_factors = {"positive": ["alta_glicose"]}
    mock_process_shap.return_value = mock_risk_factors
    
    # --- Act ---
    response = predict_and_save_assessment(
        data=mock_request_data,
        db=session,
        assets=mock_model_assets,
        current_user=mock_current_user
    )
    
    # --- Assert ---
    # 1. Verificação do Paciente
    filter_mock.first.assert_called_once()
    
    # 2. Verificação do Pré-processamento e Predição
    preprocess_call_args = mock_preprocess.call_args[0][0]
    assert preprocess_call_args['age'] == 45
    assert preprocess_call_args['gender'] == 'female'
    mock_preprocess.assert_called_once()
    
    mock_model_assets.model.predict_proba.assert_called_once_with(mock_preprocessed_df)
    mock_model_assets.explainer.shap_values.assert_called_once_with(mock_preprocessed_df)
    mock_process_shap.assert_called_once()
    
    # 3. Verificação do DB
    assert session.add.call_count == 2 # 1 para Patient, 1 para ClinicalPrediction
    session.commit.assert_called_once()
    assert session.refresh.call_count == 2
    session.rollback.assert_not_called()
    
    # 4. Verificação da Resposta
    assert isinstance(response, dict)
    assert response['stroke_probability'] == 0.8
    assert response['stroke_risk'] == "Alto Risco"
    assert response['risk_factors'] == mock_risk_factors

@freeze_time("2025-10-31")
@patch('routers.predict_router.process_shap_values')
@patch('routers.predict_router.preprocess_data')
def test_predict_existing_patient_happy_path(
# ... (código existente sem alterações) ...
    mock_preprocess, mock_process_shap,
    mock_db_session, mock_model_assets, mock_current_user, mock_request_data
):
    """
    Testa o caminho feliz com um paciente existente.
    Verifica se o paciente NÃO é criado (db.add só é chamado 1 vez).
    """
    # --- Arrange ---
    session, query_mock, filter_mock = mock_db_session
    
    # --- CORREÇÃO: Usamos um objeto Patient REAL, não um Mock ---
    mock_patient = Patient(
        id=99,
        full_name="Paciente Existente",
        date_of_birth=date(1970, 1, 1),
        medical_record_number="MRN_EXISTENTE",
        cpf="99988877766"
    )
    filter_mock.first.return_value = mock_patient # Paciente ENCONTRADO
    
    mock_preprocess.return_value = Mock()
    mock_process_shap.return_value = {}
    
    # --- Act ---
    response = predict_and_save_assessment(
        data=mock_request_data,
        db=session,
        assets=mock_model_assets,
        current_user=mock_current_user
    )
    
    # --- Assert ---
    filter_mock.first.assert_called_once()
    
    # Apenas 1 'add' (para a predição), pois o paciente já existia
    session.add.assert_called_once() 
    session.commit.assert_called_once()
    assert session.refresh.call_count == 2
    
    saved_prediction = session.add.call_args[0][0]
    assert saved_prediction.patient == mock_patient

def test_predict_assets_not_loaded(mock_db_session, mock_current_user, mock_request_data):
# ... (código existente sem alterações) ...
    """
    Testa a falha 503 se os assets (modelo) não estiverem carregados.
    """
    # --- Arrange ---
    assets_sem_modelo = Mock(spec=ModelLoader, model=None, explainer=None) # Modelo está None
    
    # --- Act & Assert ---
    with pytest.raises(HTTPException) as exc_info:
        predict_and_save_assessment(
            data=mock_request_data,
            db=mock_db_session,
            assets=assets_sem_modelo,
            current_user=mock_current_user
        )
        
    assert exc_info.value.status_code == 503
    assert "Modelo de predição ou explicador não está disponível" in exc_info.value.detail

@patch('routers.predict_router.preprocess_data') # Mockamos para simular falha
def test_predict_general_exception_rolls_back(
# ... (código existente sem alterações) ...
    mock_preprocess,
    mock_db_session, mock_model_assets, mock_current_user, mock_request_data
):
    """
    Testa se o db.rollback() é chamado se qualquer etapa (ex: preprocessamento) falhar.
    """
    # --- Arrange ---
    session, query_mock, filter_mock = mock_db_session
    filter_mock.first.return_value = None # Paciente novo
    
    error_message = "Erro de pré-processamento"
    mock_preprocess.side_effect = Exception(error_message)
    
    # --- Act & Assert ---
    with pytest.raises(HTTPException) as exc_info:
        predict_and_save_assessment(
            data=mock_request_data,
            db=session,
            assets=mock_model_assets,
            current_user=mock_current_user
        )
        
    assert exc_info.value.status_code == 500
    
    session.rollback.assert_called_once()
    session.commit.assert_not_called()
    session.refresh.assert_not_called()

@freeze_time("2025-10-31")
@patch('routers.predict_router.PatientData')
def test_predict_pydantic_validation_fails(
# ... (código existente sem alterações) ...
    mock_patientdata_schema,
    mock_db_session, mock_model_assets, mock_current_user, 
    mock_patient_info_dict, mock_clinical_data_dto # <-- Usamos as fixtures base
):
    """
    Testa se uma falha de validação do Pydantic é capturada e causa um rollback.
    """
    # --- Arrange ---
    session, query_mock, filter_mock = mock_db_session
    filter_mock.first.return_value = None 
    
    real_validation_error = None
    try:
        # Criamos um erro real passando um 'gender' inválido
        PatientData(gender='invalid', age=1, hypertension=1, heart_disease=1, ever_married='Yes', 
                    work_type='private', residence_type='Urban', avg_glucose_level=1, 
                    bmi=1, smoking_status='smokes')
    except ValidationError as e:
        real_validation_error = e
        
    assert real_validation_error is not None # Garante que o erro foi criado
    mock_patientdata_schema.side_effect = real_validation_error
    
    # Criamos o request_data aqui, pois a fixture principal não é usada
    request_data = ClinicalAssessmentRequest(
        patient_info=mock_patient_info_dict,
        clinical_data=mock_clinical_data_dto
    )
    
    # --- Act & Assert ---
    with pytest.raises(HTTPException) as exc_info:
        predict_and_save_assessment(
            data=request_data,
            db=session,
            assets=mock_model_assets,
            current_user=mock_current_user
        )
        
    assert exc_info.value.status_code == 500
    session.rollback.assert_called_once()
    session.commit.assert_not_called()

