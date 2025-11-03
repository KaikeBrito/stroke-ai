# api/services/email_wrappers.py
import logging
from pydantic import EmailStr
from services.email_service import send_verification_email as _send_verif, send_password_reset_email as _send_reset

logger = logging.getLogger("email_wrappers")

async def safe_send_verification_email(email: EmailStr, token: str):
    try:
        await _send_verif(email, token)
    except Exception as e:
        logger.exception("Falha segura no envio de verificação para %s: %s", email, e)

async def safe_send_password_reset_email(email: EmailStr, token: str):
    try:
        await _send_reset(email, token)
    except Exception as e:
        logger.exception("Falha segura no envio de reset para %s: %s", email, e)
