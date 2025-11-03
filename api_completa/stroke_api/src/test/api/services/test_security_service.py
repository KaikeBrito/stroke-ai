import pytest
from unittest.mock import Mock, patch
from datetime import datetime, timedelta, timezone
from jose import JWTError
from fastapi import HTTPException, status
from freezegun import freeze_time
from sqlalchemy.orm import Session

# --- CORREÇÃO AQUI ---
# Importa do arquivo de serviço correto: 'security_service.py'
from services.security_service import (
    verify_password,
    get_password_hash,
    validate_password_strength,
    create_access_token,
    create_password_reset_token,
    verify_password_reset_token,
    get_current_user
)
# Precisamos das entidades/schemas para os testes de dependência
from entities.user import User
from schemas.schemas import TokenData

# --- 1. Testes para Hashing de Senha ---

# --- CORREÇÃO AQUI ---
# O patch deve apontar para o módulo correto: 'services.security_service'
@patch('services.security_service.pwd_context')
def test_verify_password(mock_pwd_context):
    """
    Testa se a função 'verify_password' chama o 'pwd_context.verify'.
    """
    # Arrange
    mock_pwd_context.verify.return_value = True
    
    # Act
    result = verify_password("plain_pass", "hashed_pass")
    
    # Assert
    mock_pwd_context.verify.assert_called_once_with("plain_pass", "hashed_pass")
    assert result is True

# --- CORREÇÃO AQUI ---
@patch('services.security_service.pwd_context')
def test_get_password_hash(mock_pwd_context):
    """
    Testa se a função 'get_password_hash' chama o 'pwd_context.hash'.
    """
    # Arrange
    mock_pwd_context.hash.return_value = "hashed_password_123"
    
    # Act
    result = get_password_hash("plain_pass")
    
    # Assert
    mock_pwd_context.hash.assert_called_once_with("plain_pass")
    assert result == "hashed_password_123"

# --- 2. Testes para Validação de Força da Senha ---

def test_validate_password_strength_valid():
    """
    Testa o caminho feliz: uma senha forte não deve levantar erro.
    """
    try:
        validate_password_strength("ValidPass!123")
    except ValueError:
        pytest.fail("validate_password_strength levantou ValueError inesperadamente")

@pytest.mark.parametrize("invalid_password, error_message", [
    ("curta", "pelo menos 8 caracteres"),
    ("semmaiuscula1!", "letra maiúscula"),
    ("SEMMINUSCULA1!", "letra minúscula"),
    ("SemNumero!", "pelo menos um número"),
    ("SemEspecial1", "pelo menos um caractere especial"),
])
def test_validate_password_strength_invalid(invalid_password, error_message):
    """
    Testa todos os casos de falha da validação de senha.
    """
    with pytest.raises(ValueError) as exc_info:
        validate_password_strength(invalid_password)
    
    assert error_message in str(exc_info.value)

# --- 3. Testes para Criação de Token ---

# --- CORREÇÃO AQUI ---
@freeze_time("2025-01-01T12:00:00Z")
@patch('services.security_service.jwt')
def test_create_access_token(mock_jwt, monkeypatch):
    """
    Testa a criação de um token de acesso com expiração padrão.
    """
    # Arrange
    monkeypatch.setattr("services.security_service.SECRET_KEY", "test_secret")
    monkeypatch.setattr("services.security_service.ALGORITHM", "HS256")
    monkeypatch.setattr("services.security_service.ACCESS_TOKEN_EXPIRE_MINUTES", 30)
    mock_jwt.encode.return_value = "fake.access.token"
    
    data = {"sub": "user@test.com"}
    
    # Act
    token = create_access_token(data)
    
    # Assert
    expected_expiry = datetime(2025, 1, 1, 12, 30, 0, tzinfo=timezone.utc)
    expected_payload = {"sub": "user@test.com", "exp": expected_expiry}
    
    mock_jwt.encode.assert_called_once_with(expected_payload, "test_secret", algorithm="HS256")
    assert token == "fake.access.token"

# --- CORREÇÃO AQUI ---
@freeze_time("2025-01-01T12:00:00Z")
@patch('services.security_service.jwt')
def test_create_password_reset_token(mock_jwt, monkeypatch):
    """
    Testa a criação de um token de redefinição de senha com escopo.
    """
    # Arrange
    monkeypatch.setattr("services.security_service.SECRET_KEY", "test_secret")
    monkeypatch.setattr("services.security_service.ALGORITHM", "HS256")
    mock_jwt.encode.return_value = "fake.reset.token"
    
    data = {"sub": "user@test.com"}
    
    # Act
    token = create_password_reset_token(data)
    
    # Assert
    # Expira em 15 minutos, como definido na função
    expected_expiry = datetime(2025, 1, 1, 12, 15, 0, tzinfo=timezone.utc)
    expected_payload = {"sub": "user@test.com", "exp": expected_expiry, "scope": "password_reset"}
    
    mock_jwt.encode.assert_called_once_with(expected_payload, "test_secret", algorithm="HS256")
    assert token == "fake.reset.token"

# --- 4. Testes para Verificação de Token ---

@pytest.fixture
def credentials_exception():
    """Um mock da exceção padrão do FastAPI."""
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

# --- CORREÇÃO AQUI ---
@patch('services.security_service.jwt')
def test_verify_password_reset_token_happy_path(mock_jwt, credentials_exception, monkeypatch):
    """
    Testa a verificação de um token válido de redefinição de senha.
    """
    # Arrange
    monkeypatch.setattr("services.security_service.SECRET_KEY", "test_secret")
    monkeypatch.setattr("services.security_service.ALGORITHM", "HS256")
    payload = {"sub": "user@test.com", "scope": "password_reset"}
    mock_jwt.decode.return_value = payload
    
    # Act
    email = verify_password_reset_token("fake.token", credentials_exception)
    
    # Assert
    mock_jwt.decode.assert_called_once_with("fake.token", "test_secret", algorithms=["HS256"])
    assert email == "user@test.com"

# --- CORREÇÃO AQUI ---
@patch('services.security_service.jwt')
def test_verify_password_reset_token_jwt_error(mock_jwt, credentials_exception, monkeypatch):
    """
    Testa se uma JWTError (token expirado, inválido) levanta a exceção.
    """
    # Arrange
    monkeypatch.setattr("services.security_service.SECRET_KEY", "test_secret")
    monkeypatch.setattr("services.security_service.ALGORITHM", "HS256")
    mock_jwt.decode.side_effect = JWTError("Token expirado")
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        verify_password_reset_token("fake.token", credentials_exception)
    
    assert exc_info.value.status_code == 401

# --- CORREÇÃO AQUI ---
@patch('services.security_service.jwt')
def test_verify_password_reset_token_wrong_scope(mock_jwt, credentials_exception, monkeypatch):
    """
    Testa se um token com escopo incorreto (ex: 'access_token') falha.
    """
    # Arrange
    monkeypatch.setattr("services.security_service.SECRET_KEY", "test_secret")
    monkeypatch.setattr("services.security_service.ALGORITHM", "HS256")
    payload = {"sub": "user@test.com", "scope": "access"} # Escopo errado
    mock_jwt.decode.return_value = payload
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        verify_password_reset_token("fake.token", credentials_exception)
    
    assert exc_info.value.status_code == 401

# --- CORREÇÃO AQUI ---
@patch('services.security_service.jwt')
def test_verify_password_reset_token_no_sub(mock_jwt, credentials_exception, monkeypatch):
    """
    Testa se um token válido mas sem o 'sub' (email) falha.
    """
    # Arrange
    monkeypatch.setattr("services.security_service.SECRET_KEY", "test_secret")
    monkeypatch.setattr("services.security_service.ALGORITHM", "HS256")
    payload = {"scope": "password_reset"} # Sem 'sub'
    mock_jwt.decode.return_value = payload
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        verify_password_reset_token("fake.token", credentials_exception)
    
    assert exc_info.value.status_code == 401

# --- 5. Testes para a Dependência get_current_user ---

@pytest.fixture
def mock_db():
    """Cria um mock de sessão do SQLAlchemy com a cadeia de query."""
    session = Mock(spec=Session)
    query_mock = Mock()
    filter_mock = Mock()
    
    session.query.return_value = query_mock
    query_mock.filter.return_value = filter_mock
    # .first() será definido no teste
    
    return session, filter_mock

# --- CORREÇÃO AQUI ---
@patch('services.security_service.jwt')
def test_get_current_user_happy_path(mock_jwt, mock_db, monkeypatch):
    """
    Testa o caminho feliz de 'get_current_user'.
    """
    # Arrange
    monkeypatch.setattr("services.security_service.SECRET_KEY", "test_secret")
    monkeypatch.setattr("services.security_service.ALGORITHM", "HS256")
    
    db_session, filter_mock = mock_db
    mock_user = Mock(spec=User, id=123, is_active=True)
    filter_mock.first.return_value = mock_user
    
    payload = {"sub": "123"}
    mock_jwt.decode.return_value = payload
    
    # Act
    user = get_current_user(token="fake.token", db=db_session)
    
    # Assert
    mock_jwt.decode.assert_called_once_with("fake.token", "test_secret", algorithms=["HS256"])
    db_session.query.assert_called_once_with(User)
    # A verificação do filtro é um pouco mais complexa, mas podemos pular
    filter_mock.first.assert_called_once()
    assert user == mock_user

# --- CORREÇÃO AQUI ---
@patch('services.security_service.jwt')
def test_get_current_user_user_not_found(mock_jwt, mock_db, monkeypatch):
    """
    Testa se um user_id válido no token, mas não encontrado no DB, falha.
    """
    # Arrange
    monkeypatch.setattr("services.security_service.SECRET_KEY", "test_secret")
    monkeypatch.setattr("services.security_service.ALGORITHM", "HS256")
    
    db_session, filter_mock = mock_db
    filter_mock.first.return_value = None # Usuário não encontrado
    
    payload = {"sub": "123"}
    mock_jwt.decode.return_value = payload
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        get_current_user(token="fake.token", db=db_session)
    
    assert exc_info.value.status_code == 401

# --- CORREÇÃO AQUI ---
@patch('services.security_service.jwt')
def test_get_current_user_inactive_user(mock_jwt, mock_db, monkeypatch):
    """
    Testa se um usuário encontrado mas inativo (user.is_active = False) falha.
    """
    # Arrange
    monkeypatch.setattr("services.security_service.SECRET_KEY", "test_secret")
    monkeypatch.setattr("services.security_service.ALGORITHM", "HS256")
    
    db_session, filter_mock = mock_db
    mock_user = Mock(spec=User, id=123, is_active=False) # Usuário inativo
    filter_mock.first.return_value = mock_user
    
    payload = {"sub": "123"}
    mock_jwt.decode.return_value = payload
    
    # Act & Assert
    with pytest.raises(HTTPException) as exc_info:
        get_current_user(token="fake.token", db=db_session)
    
    assert exc_info.value.status_code == 400
    assert "Usuário inativo" in exc_info.value.detail

