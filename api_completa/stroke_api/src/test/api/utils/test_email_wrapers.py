import pytest
import logging
from unittest.mock import patch, AsyncMock

# Importa as funções a serem testadas
# Assumindo que o pytest.ini tem '.../src/api' no pythonpath
from utils.email_wrapers import (
    safe_send_verification_email,
    safe_send_password_reset_email
)

# Marcamos todos os testes neste módulo como assíncronos
pytestmark = pytest.mark.asyncio

# --- Testes para safe_send_verification_email ---

@patch('utils.email_wrapers.logger', autospec=True)
@patch('utils.email_wrapers._send_verif', new_callable=AsyncMock)
async def test_safe_send_verification_email_happy_path(mock_send_verif, mock_logger):
    """
    Testa o caminho feliz: a função de envio é chamada e nenhum erro é logado.
    """
    # Arrange
    email = "test@example.com"
    token = "fake-token-123"
    
    # Act
    await safe_send_verification_email(email, token)
    
    # Assert
    # 1. Verifica se a função de envio real foi chamada (awaited)
    mock_send_verif.assert_awaited_once_with(email, token)
    # 2. Verifica se nenhum erro foi logado
    mock_logger.exception.assert_not_called()

@patch('utils.email_wrapers.logger', autospec=True)
@patch('utils.email_wrapers._send_verif', new_callable=AsyncMock)
async def test_safe_send_verification_email_sad_path(mock_send_verif, mock_logger):
    """
    Testa o caminho triste: a função de envio falha, o erro é logado
    e a exceção NÃO é relançada (o teste não deve falhar).
    """
    # Arrange
    email = "fail@example.com"
    token = "fake-token-456"
    error = ConnectionError("Servidor de email offline")
    
    # Simula a falha da função de envio
    mock_send_verif.side_effect = error
    
    # Act
    try:
        await safe_send_verification_email(email, token)
    except Exception:
        pytest.fail("A função 'safe_send_verification_email' relançou uma exceção que deveria ter sido capturada.")
        
    # Assert
    # 1. Verifica se a função de envio foi chamada
    mock_send_verif.assert_awaited_once_with(email, token)
    # 2. Verifica se o erro foi logado
    mock_logger.exception.assert_called_once_with(
        "Falha segura no envio de verificação para %s: %s", email, error
    )

# --- Testes para safe_send_password_reset_email ---

@patch('utils.email_wrapers.logger', autospec=True)
@patch('utils.email_wrapers._send_reset', new_callable=AsyncMock)
async def test_safe_send_password_reset_email_happy_path(mock_send_reset, mock_logger):
    """
    Testa o caminho feliz: a função de envio de reset é chamada.
    """
    # Arrange
    email = "reset@example.com"
    token = "reset-token-123"
    
    # Act
    await safe_send_password_reset_email(email, token)
    
    # Assert
    mock_send_reset.assert_awaited_once_with(email, token)
    mock_logger.exception.assert_not_called()

@patch('utils.email_wrapers.logger', autospec=True)
@patch('utils.email_wrapers._send_reset', new_callable=AsyncMock)
async def test_safe_send_password_reset_email_sad_path(mock_send_reset, mock_logger):
    """
    Testa o caminho triste: a função de envio de reset falha, o erro é logado
    e a exceção é capturada.
    """
    # Arrange
    email = "fail_reset@example.com"
    token = "reset-token-456"
    error = RuntimeError("Falha de autenticação SMTP")
    
    mock_send_reset.side_effect = error
    
    # Act
    try:
        await safe_send_password_reset_email(email, token)
    except Exception:
        pytest.fail("A função 'safe_send_password_reset_email' relançou uma exceção que deveria ter sido capturada.")
        
    # Assert
    mock_send_reset.assert_awaited_once_with(email, token)
    mock_logger.exception.assert_called_once_with(
        "Falha segura no envio de reset para %s: %s", email, error
    )
