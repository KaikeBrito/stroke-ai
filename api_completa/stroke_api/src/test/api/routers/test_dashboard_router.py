import pytest
from unittest.mock import Mock, patch
from fastapi import HTTPException
from sqlalchemy.orm import Session

# Importar as entidades e schemas necessários para os testes
from entities.user import User, UserRole
from schemas.schemas import DashboardStats, StatCard

# Importar a função do router que queremos testar
# (Assumindo que 'routers' está em 'src/api' como os outros)
from routers.dashboard_router import get_stats

# --- Fixtures ---

@pytest.fixture
def mock_db_session():
    """Mock da sessão do DB."""
    return Mock(spec=Session)

@pytest.fixture
def mock_dashboard_stats():
    """Cria um objeto de stats de dashboard falso para o serviço retornar."""
    return DashboardStats(
        assessments_performed=StatCard(value=100, change_percent=10.0),
        images_analyzed=StatCard(value=50, change_percent=-5.0),
        high_risk_detected=StatCard(value=20, change_percent=0.0),
        normal_cases=StatCard(value=30, change_percent=25.0)
    )

# --- Testes ---

@patch('routers.dashboard_router.get_dashboard_statistics')
def test_get_stats_happy_path_admin(mock_get_stats_service, mock_db_session, mock_dashboard_stats):
    """
    Testa o caminho feliz: um usuário ADMIN pode acessar as estatísticas.
    """
    # Arrange
    mock_admin_user = Mock(spec=User, role=UserRole.ADMIN)
    mock_get_stats_service.return_value = mock_dashboard_stats
    
    # Act
    result = get_stats(db=mock_db_session, current_user=mock_admin_user)
    
    # Assert
    # 1. Verifica se o serviço foi chamado com o DB
    mock_get_stats_service.assert_called_once_with(mock_db_session)
    # 2. Verifica se o resultado do serviço foi retornado
    assert result == mock_dashboard_stats

@patch('routers.dashboard_router.get_dashboard_statistics')
def test_get_stats_happy_path_doctor(mock_get_stats_service, mock_db_session, mock_dashboard_stats):
    """
    Testa o caminho feliz: um usuário DOCTOR também pode acessar as estatísticas.
    (Baseado na lógica `allowed_roles` do seu router)
    """
    # Arrange
    mock_doctor_user = Mock(spec=User, role=UserRole.DOCTOR)
    mock_get_stats_service.return_value = mock_dashboard_stats
    
    # Act
    result = get_stats(db=mock_db_session, current_user=mock_doctor_user)
    
    # Assert
    # 1. Verifica se o serviço foi chamado
    mock_get_stats_service.assert_called_once_with(mock_db_session)
    # 2. Verifica se o resultado foi retornado
    assert result == mock_dashboard_stats

@patch('routers.dashboard_router.get_dashboard_statistics')
def test_get_stats_sad_path_unauthorized(mock_get_stats_service, mock_db_session):
    """
    Testa o caminho triste: um usuário com um papel não autorizado (ex: 'patient')
    recebe um erro 403 Forbidden.
    """
    # Arrange
    # Simula um usuário com um papel que não está em [ADMIN, DOCTOR]
    mock_patient_user = Mock(spec=User, role="patient") 
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        get_stats(db=mock_db_session, current_user=mock_patient_user)
        
    # 1. Verifica o código de status e o detalhe do erro
    assert exc_info.value.status_code == 403
    assert "Acesso não autorizado" in exc_info.value.detail
    
    # 2. Garante que o serviço de estatísticas NUNCA foi chamado
    mock_get_stats_service.assert_not_called()
