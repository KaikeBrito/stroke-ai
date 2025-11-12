import pytest
from unittest.mock import Mock, patch, AsyncMock, ANY
from fastapi import HTTPException, BackgroundTasks, status
from sqlalchemy.orm import Session

# Importar as entidades e schemas necessários para os testes
from entities.user import User, UserRole
from schemas.schemas import UserCreate, UserLogin, PasswordResetRequest, PasswordReset

# --- CORREÇÃO SQLAlchemy ---
# Pré-carrega TODAS as entidades relacionadas ANTES de importar o router
# para que o SQLAlchemy possa construir os 'relationships'
from entities.patient import Patient
from entities.clinical_prediction import ClinicalPrediction
from entities.image_analysis import ImageAnalysis
# --- Fim da Correção ---

# Importar as funções do router que queremos testar
# (Assumindo que 'routers' está em 'src/api' como os outros)
from routers.auth_router import (
    create_user,
    verify_email,
    login_for_access_token,
    forgot_password,
    reset_password,
    get_clinical_history,
    get_image_history,
    read_users_me
)

# Marcamos todos os testes como assíncronos, pois 'forgot_password' é async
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
def mock_bg_tasks():
    """Mock do BackgroundTasks do FastAPI."""
    return Mock(spec=BackgroundTasks)

@pytest.fixture
def mock_user_create_dto():
    """Um DTO (Data Transfer Object) válido para criar um usuário."""
    return UserCreate(
        username="newuser",
        email="new@example.com",
        password="ValidPass!123",
        full_name="New User",
        role=UserRole.DOCTOR
    )

# --- Testes para create_user ---

@patch('routers.auth_router.safe_send_verification_email', new_callable=AsyncMock)
@patch('routers.auth_router.create_verification_token')
@patch('routers.auth_router.get_password_hash')
@patch('routers.auth_router.validate_password_strength')
async def test_create_user_happy_path(
    mock_validate, mock_get_hash, mock_create_token, mock_send_email,
    mock_db_session, mock_bg_tasks, mock_user_create_dto
):
    """
    Testa o caminho feliz do registro de usuário.
    """
    # Arrange
    session, query_mock, filter_mock = mock_db_session
    filter_mock.first.return_value = None # Nenhum usuário existente
    
    mock_get_hash.return_value = "hashed_password_123"
    mock_create_token.return_value = "fake-verify-token"
    
    # Act
    response = create_user(mock_user_create_dto, mock_bg_tasks, session)
    
    # Assert
    assert query_mock.filter.call_count == 2 # 1 para username, 1 para email
    mock_validate.assert_called_once_with("ValidPass!123")
    mock_get_hash.assert_called_once_with("ValidPass!123")
    session.add.assert_called_once()
    session.commit.assert_called_once()
    session.refresh.assert_called_once()
    mock_create_token.assert_called_once()
    mock_bg_tasks.add_task.assert_called_once_with(
        mock_send_email, "new@example.com", "fake-verify-token"
    )
    assert response == {"message": "Registro bem-sucedido! Por favor, verifique seu e-mail para ativar sua conta."}


async def test_create_user_username_exists(mock_db_session, mock_bg_tasks, mock_user_create_dto):
    """
    Testa a falha de registro se o username já existir.
    """
    # Arrange
    session, query_mock, filter_mock = mock_db_session
    filter_mock.first.return_value = Mock(spec=User) # Usuário encontrado
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        create_user(mock_user_create_dto, mock_bg_tasks, session)
        
    assert exc_info.value.status_code == 400
    assert "Username já registrado" in exc_info.value.detail


@patch('routers.auth_router.validate_password_strength')
async def test_create_user_weak_password(
    mock_validate, mock_db_session, mock_bg_tasks, mock_user_create_dto
):
    """
    Testa a falha de registro se a senha for fraca.
    """
    # Arrange
    session, query_mock, filter_mock = mock_db_session
    filter_mock.first.return_value = None # Usuário não existe
    
    # Simula a falha da validação
    error_message = "A senha deve conter pelo menos um número."
    mock_validate.side_effect = ValueError(error_message)
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        create_user(mock_user_create_dto, mock_bg_tasks, session)
        
    assert exc_info.value.status_code == 400
    assert error_message in exc_info.value.detail

# --- Testes para verify_email ---

@patch('routers.auth_router.verify_verification_token')
async def test_verify_email_happy_path(mock_verify_token, mock_db_session):
    """
    Testa o caminho feliz da verificação de e-mail.
    """
    # Arrange
    session, query_mock, filter_mock = mock_db_session
    mock_user = Mock(spec=User, is_verified=False)
    filter_mock.first.return_value = mock_user
    mock_verify_token.return_value = "verified@example.com"
    
    # Act
    response = verify_email("fake-token", session)
    
    # Assert
    # --- CORREÇÃO Mocking ---
    mock_verify_token.assert_called_once_with("fake-token", ANY)
    query_mock.filter.assert_called_once()
    assert mock_user.is_verified is True
    session.commit.assert_called_once()
    assert "E-mail verificado com sucesso" in response["message"]

@patch('routers.auth_router.verify_verification_token')
async def test_verify_email_already_verified(mock_verify_token, mock_db_session):
    """
    Testa o caso em que o usuário já estava verificado.
    """
    # Arrange
    session, query_mock, filter_mock = mock_db_session
    mock_user = Mock(spec=User, is_verified=True) # <-- Já verificado
    filter_mock.first.return_value = mock_user
    mock_verify_token.return_value = "verified@example.com"
    
    # Act
    response = verify_email("fake-token", session)
    
    # Assert
    session.commit.assert_not_called() # Não deve comitar
    assert "Sua conta já foi verificada" in response["message"]

# --- Testes para login_for_access_token ---

@patch('routers.auth_router.create_access_token')
@patch('routers.auth_router.verify_password')
async def test_login_happy_path(mock_verify_pass, mock_create_token, mock_db_session):
    """
    Testa o caminho feliz do login.
    """
    # Arrange
    session, query_mock, filter_mock = mock_db_session
    mock_user = Mock(spec=User, id=1, is_verified=True, is_active=True, hashed_password="hashed_pass")
    mock_user.update_last_login = Mock() # Mockamos o método
    filter_mock.first.return_value = mock_user
    
    mock_verify_pass.return_value = True # Senha correta
    mock_create_token.return_value = "fake-access-token"
    
    creds = UserLogin(username="testuser", password="password123")
    
    # Act
    response = login_for_access_token(creds, session)
    
    # Assert
    mock_verify_pass.assert_called_once_with("password123", "hashed_pass")
    mock_user.update_last_login.assert_called_once()
    session.commit.assert_called_once()
    mock_create_token.assert_called_once_with(data={"sub": "1"})
    assert response == {"access_token": "fake-access-token", "token_type": "bearer"}

@patch('routers.auth_router.verify_password')
async def test_login_wrong_password(mock_verify_pass, mock_db_session):
    """
    Testa a falha de login com senha incorreta.
    """
    # Arrange
    session, query_mock, filter_mock = mock_db_session
    mock_user = Mock(spec=User, hashed_password="hashed_pass")
    filter_mock.first.return_value = mock_user
    mock_verify_pass.return_value = False # <-- Senha incorreta
    
    creds = UserLogin(username="testuser", password="wrong_password")
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        login_for_access_token(creds, session)
        
    assert exc_info.value.status_code == 401
    assert "Username ou senha incorretos" in exc_info.value.detail

async def test_login_user_not_verified(mock_db_session):
    """
    Testa a falha de login se o e-mail do usuário não foi verificado.
    """
    # Arrange
    session, query_mock, filter_mock = mock_db_session
    # Simulamos que a senha está correta (o mock de verify_password não é necessário)
    # Mas o usuário não está verificado
    mock_user = Mock(spec=User, is_verified=False) # <-- Não verificado
    filter_mock.first.return_value = mock_user
    
    # Patchamos 'verify_password' inline para retornar True
    with patch('routers.auth_router.verify_password', return_value=True):
        creds = UserLogin(username="testuser", password="password123")
        
        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            login_for_access_token(creds, session)
            
    assert exc_info.value.status_code == 403
    assert "Seu e-mail ainda não foi verificado" in exc_info.value.detail

# --- Testes para forgot_password ---

@patch('routers.auth_router.safe_send_password_reset_email', new_callable=AsyncMock)
@patch('routers.auth_router.create_password_reset_token')
async def test_forgot_password_user_exists(
    mock_create_token, mock_send_email, mock_db_session, mock_bg_tasks
):
    """
    Testa 'forgot_password' quando o usuário existe.
    """
    # Arrange
    session, query_mock, filter_mock = mock_db_session
    mock_user = Mock(spec=User, email="user@example.com", is_active=True, is_verified=True)
    filter_mock.first.return_value = mock_user
    mock_create_token.return_value = "fake-reset-token"
    
    request = PasswordResetRequest(email="user@example.com")
    
    # Act
    response = await forgot_password(request, mock_bg_tasks, session)
    
    # Assert
    mock_create_token.assert_called_once_with(data={"sub": "user@example.com"})
    mock_bg_tasks.add_task.assert_called_once_with(
        mock_send_email, "user@example.com", "fake-reset-token"
    )
    assert "link para redefinição de senha foi enviado" in response["message"]

@patch('routers.auth_router.safe_send_password_reset_email', new_callable=AsyncMock)
@patch('routers.auth_router.create_password_reset_token')
async def test_forgot_password_user_not_exists(
    mock_create_token, mock_send_email, mock_db_session, mock_bg_tasks
):
    """
    Testa 'forgot_password' quando o usuário NÃO existe.
    Deve retornar a mesma mensagem de sucesso por segurança.
    """
    # Arrange
    session, query_mock, filter_mock = mock_db_session
    filter_mock.first.return_value = None # <-- Usuário não encontrado
    
    request = PasswordResetRequest(email="ghost@example.com")
    
    # Act
    response = await forgot_password(request, mock_bg_tasks, session)
    
    # Assert
    # Garante que NENHUM token foi criado e NENHUM e-mail foi enviado
    mock_create_token.assert_not_called()
    mock_bg_tasks.add_task.assert_not_called()
    
    # A resposta deve ser a mesma
    assert "link para redefinição de senha foi enviado" in response["message"]
    
# --- Testes para reset_password ---

@patch('routers.auth_router.get_password_hash')
@patch('routers.auth_router.validate_password_strength')
@patch('routers.auth_router.verify_password_reset_token')
async def test_reset_password_happy_path(
    mock_verify_token, mock_validate, mock_get_hash, mock_db_session
):
    """
    Testa o caminho feliz da redefinição de senha.
    """
    # Arrange
    session, query_mock, filter_mock = mock_db_session
    mock_user = Mock(spec=User)
    filter_mock.first.return_value = mock_user
    
    mock_verify_token.return_value = "user@example.com"
    mock_get_hash.return_value = "new_hashed_password"
    
    request = PasswordReset(token="fake-reset-token", new_password="NewStrongPass!1")
    
    # Act
    response = reset_password(request, session)
    
    # Assert
    # --- CORREÇÃO Mocking ---
    mock_verify_token.assert_called_once_with("fake-reset-token", ANY)
    mock_validate.assert_called_once_with("NewStrongPass!1")
    mock_get_hash.assert_called_once_with("NewStrongPass!1")
    assert mock_user.hashed_password == "new_hashed_password"
    session.commit.assert_called_once()
    assert "senha foi redefinida com sucesso" in response["message"]

# --- Testes para Rotas de Usuário (/me, /history) ---

async def test_get_clinical_history():
    mock_user = Mock(spec=User)
    mock_user.clinical_predictions = [{"id": 1, "risk": "High"}, {"id": 2, "risk": "Low"}]
    
    result = get_clinical_history(mock_user)
    
    assert result == [{"id": 1, "risk": "High"}, {"id": 2, "risk": "Low"}]

async def test_get_image_history():
    mock_user = Mock(spec=User)
    mock_user.image_analyses = [{"id": 1, "class": "Stroke"}, {"id": 2, "class": "Normal"}]
    
    result = get_image_history(mock_user)
    
    assert result == [{"id": 1, "class": "Stroke"}, {"id": 2, "class": "Normal"}]

async def test_read_users_me():
    mock_user = Mock(spec=User, id=1, username="testuser")
    
    result = read_users_me(mock_user)
    
    assert result == mock_user

