# tests/services/test_email_service.py

import pytest
import httpx
import json
import logging
import importlib  # <--- 1. IMPORTE O IMPORTLIB

# Importa o módulo que vamos testar
from api.services import email_service as sendgrid_web_api

# Marca todos os testes neste arquivo para serem executados com asyncio
pytestmark = pytest.mark.asyncio


@pytest.fixture(autouse=True)
def mock_env_vars(monkeypatch):
    """
    Fixture que roda automaticamente para CADA teste,
    configurando as variáveis de ambiente necessárias.
    """
    # 2. Define as variáveis de ambiente FALSAS
    monkeypatch.setenv("SENDGRID_API_KEY", "TEST_KEY_123")
    monkeypatch.setenv("MAIL_FROM", "sender@test.com")
    monkeypatch.setenv("FRONTEND_URL", "http://test.frontend.com")
    
    # 3. Força o módulo a recarregar.
    # Isso fará com que as linhas `... = os.getenv(...)` 
    # sejam executadas NOVAMENTE, mas desta vez pegando
    # os valores falsos que acabamos de definir.
    importlib.reload(sendgrid_web_api)

    # (Removemos todas as linhas 'monkeypatch.setattr' daqui)


async def test_send_verification_email_success(httpx_mock, caplog):
    """
    Testa o envio bem-sucedido do e-mail de verificação.
    """
    caplog.set_level(logging.INFO)
    
    # 1. Configuração do Mock: Simula uma resposta 202 (Accepted) do SendGrid
    httpx_mock.add_response(
        url=sendgrid_web_api.SENDGRID_URL,
        status_code=202
    )

    test_email = "test@example.com"
    test_token = "token-verificacao-123"

    # 2. Execução: Chama a função
    await sendgrid_web_api.send_verification_email(test_email, test_token)

    # 3. Verificação (Asserts):
    
    # Verifica o log
    assert "E-mail de verificação enviado para test@example.com" in caplog.text
    assert "status=202" in caplog.text

    # Verifica se a requisição HTTP foi feita corretamente
    requests = httpx_mock.get_requests()
    assert len(requests) == 1
    
    request_data = json.loads(requests[0].content)
    
    # Verifica o payload enviado para o SendGrid
    assert request_data["from"]["email"] == "sender@test.com"
    assert request_data["personalizations"][0]["to"][0]["email"] == "test@example.com"
    assert request_data["personalizations"][0]["subject"] == "Health AI - Verificação de Conta"
    
    # Verifica se o link de verificação está correto no HTML
    html_content = request_data["content"][0]["value"]
    expected_url = "http://test.frontend.com/verify-email?token=token-verificacao-123"
    assert expected_url in html_content
    assert 'href="http://test.frontend.com/verify-email?token=token-verificacao-123"' in html_content


async def test_send_password_reset_email_success(httpx_mock, caplog):
    """
    Testa o envio bem-sucedido do e-mail de redefinição de senha.
    """
    caplog.set_level(logging.INFO)

    # 1. Configuração do Mock
    httpx_mock.add_response(
        url=sendgrid_web_api.SENDGRID_URL,
        status_code=202
    )

    test_email = "reset@example.com"
    test_token = "token-reset-abc"

    # 2. Execução
    await sendgrid_web_api.send_password_reset_email(test_email, test_token, subject="Assunto Customizado")

    # 3. Verificação
    assert "E-mail de redefinição enviado para reset@example.com" in caplog.text
    
    requests = httpx_mock.get_requests()
    assert len(requests) == 1
    
    request_data = json.loads(requests[0].content)
    
    # Verifica o payload
    assert request_data["personalizations"][0]["to"][0]["email"] == "reset@example.com"
    assert request_data["personalizations"][0]["subject"] == "Assunto Customizado" 
    
    # Verifica o link de redefinição
    html_content = request_data["content"][0]["value"]
    expected_url = "http://test.frontend.com/reset-password?token=token-reset-abc"
    assert expected_url in html_content
    assert 'href="http://test.frontend.com/reset-password?token=token-reset-abc"' in html_content


async def test_send_email_no_api_key(monkeypatch, caplog, httpx_mock):
    """
    Testa se a função retorna imediatamente se a SENDGRID_API_KEY não estiver definida.
    """
    # 1. Configuração: Define a API key como None
    monkeypatch.delenv("SENDGRID_API_KEY")
    # Recarrega o módulo para ele pegar o valor None
    importlib.reload(sendgrid_web_api)

    # 2. Execução
    await sendgrid_web_api.send_verification_email("test@example.com", "token")

    # 3. Verificação
    assert "SENDGRID_API_KEY não encontrado" in caplog.text
    
    # Nenhuma requisição HTTP foi feita
    requests = httpx_mock.get_requests()
    assert len(requests) == 0


async def test_sendgrid_api_error(httpx_mock, caplog):
    """
    Testa o que acontece se o SendGrid retornar um erro (ex: 401 Unauthorized).
    """
    # 1. Configuração: Simula uma resposta de erro 401
    httpx_mock.add_response(
        url=sendgrid_web_api.SENDGRID_URL,
        status_code=401,
        text='{"errors": [{"message": "Permission denied"}]}'
    )

    # 2. Execução
    await sendgrid_web_api.send_verification_email("test@example.com", "token")

    # 3. Verificação
    assert "SendGrid retornou status 401" in caplog.text
    assert '{"errors": [{"message": "Permission denied"}]}' in caplog.text
    assert "E-mail de verificação enviado" not in caplog.text


async def test_sendgrid_network_exception(httpx_mock, caplog):
    """
    Testa o que acontece se houver um erro de rede (ex: Timeout).
    """
    # 1. Configuração: Simula uma exceção de rede
    httpx_mock.add_exception(
        httpx.ConnectTimeout("Simulated connection timeout"),
        url=sendgrid_web_api.SENDGRID_URL
    )

    # 2. Execução
    await sendgrid_web_api.send_verification_email("test@example.com", "token")

    # 3. Verificação
    assert "Erro ao enviar e-mail de verificação" in caplog.text
    assert "Simulated connection timeout" in caplog.text