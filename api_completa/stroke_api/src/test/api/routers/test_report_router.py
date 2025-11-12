import pytest
import io
from unittest.mock import Mock, patch, ANY
from fastapi import HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

# --- 1. Pré-carregamento de Entidades ---
# Importamos TODAS as entidades primeiro para garantir que o SQLAlchemy
# possa construir todos os relacionamentos antes que o router seja importado.
# (Baseado no service, sabemos que User, Patient, ClinicalPrediction e ImageAnalysis são necessários)
from entities.user import User, UserRole
from entities.patient import Patient 
from entities.clinical_prediction import ClinicalPrediction
from entities.image_analysis import ImageAnalysis

# --- 2. Import do Router ---
from routers.report_router import get_patient_report

# --- Fixtures ---

@pytest.fixture
def mock_db_session():
    """Mock da sessão do DB."""
    return Mock(spec=Session)

@pytest.fixture
def mock_current_user():
    """Mock de um usuário autenticado (a dependência 'get_current_user' o fornece)."""
    return Mock(spec=User)

# --- Testes ---

@patch('routers.report_router.StreamingResponse')
@patch('routers.report_router.generate_patient_report_pdf')
def test_get_patient_report_happy_path(
    mock_generate_pdf, 
    mock_streaming_response, 
    mock_db_session, 
    mock_current_user
):
    """
    Testa o caminho feliz: o PDF é gerado e retornado como um StreamingResponse.
    """
    # --- Arrange ---
    # 1. Configurar o serviço para retornar bytes de PDF falsos
    fake_pdf_bytes = b"%PDF-1.4...fake_pdf_content...EOF"
    mock_generate_pdf.return_value = fake_pdf_bytes
    
    # 2. Configurar o mock da classe StreamingResponse para retornar uma instância
    mock_response_instance = Mock(spec=StreamingResponse)
    mock_streaming_response.return_value = mock_response_instance
    
    patient_id = 123
    
    # --- Act ---
    result = get_patient_report(
        patient_id=patient_id,
        db=mock_db_session,
        current_user=mock_current_user
    )
    
    # --- Assert ---
    # 1. Verifica se o serviço de geração de PDF foi chamado
    mock_generate_pdf.assert_called_once_with(mock_db_session, patient_id)
    
    # 2. Verifica se a StreamingResponse foi criada corretamente
    mock_streaming_response.assert_called_once()
    
    # Captura os argumentos da chamada ao construtor da StreamingResponse
    call_args = mock_streaming_response.call_args
    call_kwargs = call_args.kwargs
    
    # 3. Verifica o conteúdo (deve ser um io.BytesIO)
    content_arg = call_args[0][0] # O primeiro argumento posicional
    assert isinstance(content_arg, io.BytesIO)
    assert content_arg.read() == fake_pdf_bytes # Verifica se o conteúdo está correto
    
    # 4. Verifica os kwargs (media_type e headers)
    assert call_kwargs['media_type'] == "application/pdf"
    
    expected_filename = f"Relatorio_Paciente_{patient_id}.pdf"
    expected_headers = {
        'Content-Disposition': f'attachment; filename="{expected_filename}"'
    }
    assert call_kwargs['headers'] == expected_headers
    
    # 5. Verifica se a instância da resposta foi retornada
    assert result == mock_response_instance

@patch('routers.report_router.generate_patient_report_pdf')
def test_get_patient_report_handles_service_http_exception(
    mock_generate_pdf, mock_db_session, mock_current_user
):
    """
    Testa se uma HTTPException (ex: 404 Paciente Não Encontrado)
    levantada pelo serviço é re-levantada (passed through) corretamente.
    """
    # --- Arrange ---
    # Simula o serviço falhando porque o paciente não foi encontrado
    service_exception = HTTPException(status_code=404, detail="Paciente não encontrado")
    mock_generate_pdf.side_effect = service_exception
    
    # --- Act & Assert ---
    with pytest.raises(HTTPException) as exc_info:
        get_patient_report(
            patient_id=404,
            db=mock_db_session,
            current_user=mock_current_user
        )
        
    # Verifica se a exceção original do serviço foi a que saiu
    assert exc_info.value == service_exception
    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "Paciente não encontrado"

@patch('routers.report_router.generate_patient_report_pdf')
def test_get_patient_report_handles_generic_exception(
    mock_generate_pdf, mock_db_session, mock_current_user
):
    """
    Testa se uma exceção genérica (ex: erro na geração do PDF)
    é capturada e convertida em uma HTTPException 500.
    """
    # --- Arrange ---
    # Simula uma falha inesperada no serviço
    error_message = "Erro inesperado do pisa"
    service_exception = RuntimeError(error_message)
    mock_generate_pdf.side_effect = service_exception
    
    # --- Act & Assert ---
    with pytest.raises(HTTPException) as exc_info:
        get_patient_report(
            patient_id=500,
            db=mock_db_session,
            current_user=mock_current_user
        )
        
    # Verifica se uma *nova* exceção 500 foi criada
    assert exc_info.value.status_code == 500
    assert "Erro ao gerar o relatório" in exc_info.value.detail
    assert error_message in exc_info.value.detail # Garante que a mensagem original foi incluída
