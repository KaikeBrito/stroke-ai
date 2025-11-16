# api/services/sendgrid_web_api.py
import os
import logging
from typing import Optional
from pydantic import EmailStr
import httpx

logger = logging.getLogger("sendgrid_web_api")

SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
MAIL_FROM = os.getenv("MAIL_FROM", "no-reply@example.com")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
SENDGRID_URL = "https://api.sendgrid.com/v3/mail/send"

HEADERS = {
    "Authorization": f"Bearer {SENDGRID_API_KEY}" if SENDGRID_API_KEY else "",
    "Content-Type": "application/json"
}

async def _post_sendgrid(payload: dict) -> httpx.Response:
    async with httpx.AsyncClient(timeout=httpx.Timeout(10.0)) as client:
        resp = await client.post(SENDGRID_URL, json=payload, headers=HEADERS)
        return resp

async def send_verification_email(email: EmailStr, token: str, subject: Optional[str] = None):
    if not SENDGRID_API_KEY:
        logger.error("SENDGRID_API_KEY não encontrado. Abortando envio de verificação.")
        return

    verification_url = f"{FRONTEND_URL}/verify-email?token={token}"
    html_content = f"""
    <html>
      <body>
        <h2>Bem-vindo ao Stroke AI!</h2>
        <p>Clique no botão abaixo para verificar seu e-mail e ativar sua conta:</p>
        <p><a href="{verification_url}" style="padding:10px 18px;background:#007bff;color:#fff;text-decoration:none;border-radius:6px;">Verificar E-mail</a></p>
        <p>Se você não se registrou, ignore este e-mail.</p>
      </body>
    </html>
    """

    payload = {
        "personalizations": [{"to": [{"email": str(email)}], "subject": subject or "Health AI - Verificação de Conta"}],
        "from": {"email": MAIL_FROM},
        "content": [{"type": "text/html", "value": html_content}]
    }

    try:
        resp = await _post_sendgrid(payload)
        if 200 <= resp.status_code < 300:
            logger.info("E-mail de verificação enviado para %s (status=%s)", email, resp.status_code)
        else:
            logger.error("SendGrid retornou status %s: %s", resp.status_code, resp.text)
    except Exception as e:
        logger.exception("Erro ao enviar e-mail de verificação para %s: %s", email, e)


async def send_password_reset_email(email: EmailStr, token: str, subject: Optional[str] = None):
    if not SENDGRID_API_KEY:
        logger.error("SENDGRID_API_KEY não encontrado. Abortando envio de reset.")
        return

    reset_url = f"{FRONTEND_URL}/reset-password?token={token}"
    html_content = f"""
    <html>
      <body>
        <h2>Stroke AI - Redefinição de Senha</h2>
        <p>Recebemos uma solicitação para redefinir sua senha. Se foi você, clique abaixo:</p>
        <p><a href="{reset_url}" style="padding:10px 18px;background:#dc3545;color:#fff;text-decoration:none;border-radius:6px;">Redefinir Senha</a></p>
        <p>Este link é válido por 15 minutos. Se você não solicitou, ignore.</p>
      </body>
    </html>
    """

    payload = {
        "personalizations": [{"to": [{"email": str(email)}], "subject": subject or "Health AI - Redefinição de Senha"}],
        "from": {"email": MAIL_FROM},
        "content": [{"type": "text/html", "value": html_content}]
    }

    try:
        resp = await _post_sendgrid(payload)
        if 200 <= resp.status_code < 300:
            logger.info("E-mail de redefinição enviado para %s (status=%s)", email, resp.status_code)
        else:
            logger.error("SendGrid retornou status %s: %s", resp.status_code, resp.text)
    except Exception as e:
        logger.exception("Erro ao enviar e-mail de redefinição para %s: %s", email, e)
