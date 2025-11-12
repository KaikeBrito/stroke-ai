import pytest
from unittest.mock import Mock, patch, ANY, call
from sqlalchemy.orm import Session
from sqlalchemy import or_  # Importamos para verificação, embora ANY seja mais robusto

# --- 1. Pré-carregamento de Entidades ---
# Importamos as entidades primeiro para o SQLAlchemy
from entities.user import User
from entities.patient import Patient 

# --- 2. Import do Router ---
from routers.patient_router import search_patients

# --- Fixtures ---

@pytest.fixture
def mock_db_session():
    """Mock da sessão do DB e da cadeia completa de query."""
    session = Mock(spec=Session)
    
    query_mock = Mock()
    filter_mock = Mock()
    limit_mock = Mock()
    
    # Configuramos a cadeia
    session.query.return_value = query_mock
    query_mock.filter.return_value = filter_mock
    filter_mock.limit.return_value = limit_mock
    
    # Definimos os retornos padrão
    limit_mock.all.return_value = [] # Retorna lista vazia por padrão

    return session, query_mock, filter_mock, limit_mock

@pytest.fixture
def mock_current_user():
    """Mock de um usuário autenticado."""
    return Mock(spec=User, id=1, username="testdoc")

# --- Testes para search_patients ---

@patch('routers.patient_router.or_') # Mockamos o 'or_' para verificar sua chamada
def test_search_patients_happy_path(
    mock_or, mock_db_session, mock_current_user
):
    """
    Testa o caminho feliz da busca de pacientes.
    Verifica se a query é construída com filter (usando 'or_'), limit e all.
    """
    # --- Arrange ---
    session, query_mock, filter_mock, limit_mock = mock_db_session
    
    # Lista de pacientes mock que esperamos que a query retorne
    mock_patient_list = [
        Mock(spec=Patient, full_name="Paciente Teste 1"),
        Mock(spec=Patient, full_name="Paciente Teste 2")
    ]
    limit_mock.all.return_value = mock_patient_list
    
    # Mock para o `ilike`
    mock_name_ilike = Mock()
    mock_mrn_ilike = Mock()
    
    # Patchamos dinamicamente os atributos da classe Patient
    with patch.object(Patient, 'full_name', new_callable=Mock) as mock_name_attr, \
         patch.object(Patient, 'medical_record_number', new_callable=Mock) as mock_mrn_attr:
        
        # Configuramos o que o .ilike() retorna
        mock_name_attr.ilike.return_value = mock_name_ilike
        mock_mrn_attr.ilike.return_value = mock_mrn_ilike
        
        # Configuramos o que o or_() retorna
        mock_or.return_value = "fake_or_clause"
        
        # --- Act ---
        search_query = "Test"
        result = search_patients(
            query=search_query, 
            db=session, 
            current_user=mock_current_user
        )
    
    # --- Assert ---
    
    # 1. Verificações da Query
    session.query.assert_called_once_with(Patient)
    
    # 2. Verificações do Filtro (ilike e or_)
    search_term = f"%{search_query}%"
    mock_name_attr.ilike.assert_called_once_with(search_term)
    mock_mrn_attr.ilike.assert_called_once_with(search_term)
    
    # Verifica se 'or_' foi chamado com os resultados do 'ilike'
    mock_or.assert_called_once_with(
        mock_name_ilike,
        mock_mrn_ilike
    )
    
    # Verifica se 'filter' foi chamado com o resultado do 'or_'
    query_mock.filter.assert_called_once_with("fake_or_clause")
    
    # 3. Verificações de Limit e All
    filter_mock.limit.assert_called_once_with(10)
    limit_mock.all.assert_called_once()
    
    # 4. Verificação do Resultado
    assert result == mock_patient_list

# --- CORREÇÃO AQUI ---
@patch('routers.patient_router.or_') # Adicionamos o patch para 'or_'
def test_search_patients_no_results(mock_or, mock_db_session, mock_current_user): # Adicionamos 'mock_or' aos argumentos
    """
    Testa se a busca retorna uma lista vazia quando o DB não encontra nada.
    """
    # --- Arrange ---
    session, query_mock, filter_mock, limit_mock = mock_db_session
    
    # limit().all() já retorna [] por padrão (definido na fixture)
    
    # Configuramos o mock 'or_' para que a chamada 'filter' funcione
    mock_or.return_value = "fake_or_clause_no_results"
    
    # --- Act ---
    # Patchamos os atributos da classe Patient para evitar erros no 'ilike'
    with patch.object(Patient, 'full_name'), patch.object(Patient, 'medical_record_number'):
        result = search_patients(
            query="Inexistente", 
            db=session, 
            current_user=mock_current_user
        )
    
    # --- Assert ---
    # Verificamos se o filtro foi chamado com o resultado do 'or_'
    query_mock.filter.assert_called_once_with("fake_or_clause_no_results")
    limit_mock.all.assert_called_once()
    assert result == []

