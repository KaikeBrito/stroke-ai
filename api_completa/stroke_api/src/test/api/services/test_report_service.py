import pytest
from unittest.mock import Mock, patch, ANY
from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import datetime

# Importa a função a ser testada
# Assumindo que o pytest.ini tem '.../src/api' no pythonpath
from entities.patient import Patient

# --- ✅ CORREÇÃO AQUI ---
# Importe TODAS as entidades PRIMEIRO, para que o Base.metadata do SQLAlchemy
# seja populado ANTES que o serviço (e seus joinedloads) sejam importados.
from entities.clinical_prediction import ClinicalPrediction
from entities.image_analysis import ImageAnalysis
from entities.user import User # <--- ADICIONADO PARA CORRIGIR O 'KeyError: User'
# --- Fim da Correção ---

# Agora importe o serviço, que depende das entidades acima
from services.report_service import generate_patient_report_pdf


# --- Fixtures ---

@pytest.fixture
def mock_db_session():
    """Cria um mock de sessão do SQLAlchemy com a cadeia de query."""
    session = Mock(spec=Session)
    query_mock = Mock()
    options_mock = Mock()
    filter_mock = Mock()
    
    session.query.return_value = query_mock
    query_mock.options.return_value = options_mock
    options_mock.filter.return_value = filter_mock
    # O .first() será definido dentro de cada teste
    
    return session, filter_mock

@pytest.fixture
def mock_patient_data():
    """Cria um mock de Paciente com históricos de predição e imagem desordenados."""
    patient = Mock(spec=Patient)
    patient.id = 1
    patient.full_name = "Paciente Teste"
    patient.date_of_birth = "1980-01-01"
    
    # Histórico desordenado para testar a lógica de ordenação
    pred_1 = Mock(created_at=datetime(2025, 1, 15))
    pred_2 = Mock(created_at=datetime(2025, 3, 10)) # Mais recente
    patient.clinical_predictions = [pred_1, pred_2]
    
    img_1 = Mock(created_at=datetime(2025, 2, 1)) # Mais recente
    img_2 = Mock(created_at=datetime(2025, 1, 5))
    patient.image_analyses = [img_1, img_2]
    
    return patient

# --- Testes ---

@patch('services.report_service.pisa')
@patch('services.report_service.Environment')
@patch('services.report_service.FileSystemLoader')
@patch('services.report_service.datetime')
def test_generate_patient_report_pdf_happy_path(
    mock_datetime, mock_loader, mock_env, mock_pisa, 
    mock_db_session, mock_patient_data
):
    """
    Testa o caminho feliz: paciente encontrado, PDF gerado com sucesso.
    """
    # --- Arrange ---
    
    # 1. Configurar DB Mock
    session, filter_mock = mock_db_session
    filter_mock.first.return_value = mock_patient_data
    
    # 2. Configurar Mocks de Data e Hora
    mock_datetime.now.return_value = datetime(2025, 11, 3, 10, 0)
    
    # 3. Configurar Mocks do Jinja2
    mock_template = Mock()
    mock_template.render.return_value = "<html><body>Relatório Falso</body></html>"
    mock_env_instance = Mock()
    mock_env_instance.get_template.return_value = mock_template
    mock_env.return_value = mock_env_instance
    
    # 4. Configurar Mock do Pisa (Gerador de PDF)
    # Simulamos que ele escreve bytes no arquivo de destino
    def mock_create_pdf(html_io, dest):
        dest.write(b"fake_pdf_bytes")
        status = Mock()
        status.err = None # Sem erro
        return status
        
    mock_pisa.CreatePDF.side_effect = mock_create_pdf

    # --- Act ---
    pdf_bytes = generate_patient_report_pdf(session, patient_id=1)
    
    # --- Assert ---
    
    # 1. Verificações do DB
    session.query.assert_called_once_with(Patient)
    filter_mock.first.assert_called_once()
    
    # 2. Verificações do Jinja2
    mock_loader.assert_called_once_with(ANY) # Verifica se o loader foi criado
    mock_env.assert_called_once_with(loader=mock_loader.return_value)
    mock_env_instance.get_template.assert_called_once_with("report_template.html")
    
    # 3. Verificação do Contexto (MAIS IMPORTANTE)
    # Captura os argumentos passados para o template.render
    render_call_args = mock_template.render.call_args
    
    # --- ✅ CORREÇÃO AQUI ---
    # O contexto é o *primeiro argumento posicional* (índice [0])
    # e não um argumento de palavra-chave (índice [1])
    context = render_call_args[0][0] 
    # --- Fim da Correção ---
    
    assert context['patient'] == mock_patient_data
    assert context['current_date'] == "03/11/2025"
    # Verifica se a lógica de ordenação funcionou
    assert context['clinical_predictions'][0].created_at > context['clinical_predictions'][1].created_at
    assert context['image_analyses'][0].created_at > context['image_analyses'][1].created_at
    
    # 4. Verificações do Pisa
    mock_pisa.CreatePDF.assert_called_once()
    
    # 5. Verificação do Resultado
    assert pdf_bytes == b"fake_pdf_bytes"

def test_generate_patient_report_pdf_patient_not_found(mock_db_session):
    """
    Testa se uma HTTPException 404 é lançada se o paciente não for encontrado.
    """
    # --- Arrange ---
    session, filter_mock = mock_db_session
    filter_mock.first.return_value = None # Paciente não encontrado
    
    # --- Act & Assert ---
    with pytest.raises(HTTPException) as exc_info:
        generate_patient_report_pdf(session, patient_id=999)
        
    assert exc_info.value.status_code == 404
    assert "Paciente não encontrado" in exc_info.value.detail

@patch('services.report_service.pisa')
@patch('services.report_service.Environment')
@patch('services.report_service.FileSystemLoader')
@patch('services.report_service.datetime')
def test_generate_patient_report_pdf_pisa_error(
    mock_datetime, mock_loader, mock_env, mock_pisa, 
    mock_db_session, mock_patient_data
):
    """
    Testa se uma RuntimeError é lançada se o pisa.CreatePDF falhar.
    """
    # --- Arrange ---
    
    # 1. Configurar DB (paciente é encontrado)
    session, filter_mock = mock_db_session
    filter_mock.first.return_value = mock_patient_data
    
    # 2. Configurar Mocks de Data e Jinja (necessários para chegar ao pisa)
    mock_datetime.now.return_value = datetime(2025, 11, 3, 10, 0)
    mock_template = Mock()
    mock_template.render.return_value = "<html></html>"
    mock_env.return_value.get_template.return_value = mock_template
    
    # 3. Configurar Pisa para FALHAR
    status_com_erro = Mock()
    status_com_erro.err = True # <--- O ERRO
    mock_pisa.CreatePDF.return_value = status_com_erro
    
    # --- Act & Assert ---
    with pytest.raises(RuntimeError) as exc_info:
        generate_patient_report_pdf(session, patient_id=1)
        
    assert "Erro ao gerar o PDF com xhtml2pdf" in str(exc_info.value)

