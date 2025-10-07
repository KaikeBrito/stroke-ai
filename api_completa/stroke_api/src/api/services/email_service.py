# utils/email_service.py
import os
from dotenv import load_dotenv
from pydantic import EmailStr

# Importações específicas do SendGrid
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

load_dotenv()

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
SENDGRID_API_KEY = os.getenv("MAIL_PASSWORD") 
MAIL_FROM = os.getenv("MAIL_FROM")

async def send_verification_email(email: EmailStr, token: str):
    """
    Envia um e-mail de verificação para o usuário com um link contendo o token,
    utilizando a API Web do SendGrid.
    """
    if not SENDGRID_API_KEY or not MAIL_FROM:
        print("ERRO: Variáveis de ambiente SENDGRID_API_KEY e MAIL_FROM devem ser definidas.")
        return

    verification_url = f"{FRONTEND_URL}/verify-email?token={token}"

    html_content = f"""
    <html>
    <body>
        <h2>Bem-vindo ao Health AI!</h2>
        <p>Obrigado por se registrar. Por favor, clique no link abaixo para verificar seu e-mail e ativar sua conta:</p>
        <a href="{verification_url}" style="padding: 10px 20px; color: white; background-color: #007bff; text-decoration: none; border-radius: 5px;">
            Verificar E-mail
        </a>
        <p>Se você não se registrou, por favor ignore este e-mail.</p>
    </body>
    </html>
    """

    # Cria o objeto da mensagem
    message = Mail(
        from_email=MAIL_FROM,
        to_emails=email,
        subject='Health AI - Verificação de Conta',
        html_content=html_content
    )

    try:
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        print(f"A tentar enviar e-mail para {email} através da API Web do SendGrid...")
        response = await sg.send(message) # A chamada de envio agora é assíncrona
        print(f"E-mail enviado! Status Code: {response.status_code}")
    except Exception as e:
        print(f"Falha ao enviar e-mail através da API do SendGrid: {e}")


async def send_password_reset_email(email: EmailStr, token: str):
    """
    Envia um e-mail de redefinição de senha para o usuário,
    utilizando a API Web do SendGrid.
    """
    if not SENDGRID_API_KEY or not MAIL_FROM:
        print("ERRO: Variáveis de ambiente SENDGRID_API_KEY e MAIL_FROM devem ser definidas.")
        return

    reset_url = f"{FRONTEND_URL}/reset-password?token={token}"

    html_content = f"""
    <html>
    <body>
        <h2>Health AI - Redefinição de Senha</h2>
        <p>Recebemos uma solicitação para redefinir a senha da sua conta. Se foi você, clique no link abaixo para criar uma nova senha:</p>
        <a href="{reset_url}" style="padding: 10px 20px; color: white; background-color: #dc3545; text-decoration: none; border-radius: 5px;">
            Redefinir Senha
        </a>
        <p>Este link é válido por 15 minutos. Se você não solicitou uma redefinição de senha, por favor ignore este e-mail.</p>
    </body>
    </html>
    """
    
    message = Mail(
        from_email=MAIL_FROM,
        to_emails=email,
        subject='Health AI - Solicitação de Redefinição de Senha',
        html_content=html_content
    )

    try:
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        print(f"A tentar enviar e-mail de redefinição para {email} através da API Web do SendGrid...")
        response = await sg.send(message)
        print(f"E-mail de redefinição enviado! Status Code: {response.status_code}")
    except Exception as e:
        print(f"Falha ao enviar e-mail de redefinição através da API do SendGrid: {e}")