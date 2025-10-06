from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from pydantic import EmailStr
import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do ficheiro .env (para desenvolvimento local)
load_dotenv()

# --- LÊ A URL DO FRONTEND A PARTIR DAS VARIÁVEIS DE AMBIENTE ---
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")


# --- CONFIGURAÇÃO DE CONEXÃO PARA SERVIÇOS SMTP (PREPARADO PARA SENDGRID) ---
conf = ConnectionConfig(
    MAIL_USERNAME=os.getenv("MAIL_USERNAME"),
    MAIL_PASSWORD=os.getenv("MAIL_PASSWORD"),
    MAIL_FROM=os.getenv("MAIL_FROM"),
    MAIL_PORT=int(os.getenv("MAIL_PORT", 465)),
    MAIL_SERVER=os.getenv("MAIL_SERVER"),
    MAIL_STARTTLS=False,
    MAIL_SSL_TLS=True,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True
)

async def send_verification_email(email: EmailStr, token: str):
    """
    Envia um e-mail de verificação para o utilizador.
    """
    verification_url = f"{FRONTEND_URL}/verify-email?token={token}"

    html_content = f"""
    <html>
    <body>
        <h2>Bem-vindo ao Health AI!</h2>
        <p>Obrigado por se registar. Por favor, clique no link abaixo para verificar o seu e-mail e ativar a sua conta:</p>
        <a href="{verification_url}" style="padding: 10px 20px; color: white; background-color: #007bff; text-decoration: none; border-radius: 5px;">
            Verificar E-mail
        </a>
    </body>
    </html>
    """

    message = MessageSchema(
        subject="Health AI - Verificação de Conta",
        recipients=[email],
        body=html_content,
        subtype="html"
    )

    fm = FastMail(conf)
    
    # --- LOG FINAL ---
    print(f"A tentar enviar e-mail de verificação para {email} através de {conf.MAIL_SERVER}:{conf.MAIL_PORT}")
    
    await fm.send_message(message)
    
    print("Tentativa de envio de e-mail concluída.")


async def send_password_reset_email(email: EmailStr, token: str):
    """
    Envia um e-mail de redefinição de senha para o utilizador.
    """
    reset_url = f"{FRONTEND_URL}/reset-password?token={token}"

    html_content = f"""
    <html>
    <body>
        <h2>Health AI - Redefinição de Senha</h2>
        <p>Recebemos uma solicitação para redefinir a senha da sua conta. Se foi você, clique no link abaixo para criar uma nova senha:</p>
        <a href="{reset_url}" style="padding: 10px 20px; color: white; background-color: #dc3545; text-decoration: none; border-radius: 5px;">
            Redefinir Senha
        </a>
    </body>
    </html>
    """

    message = MessageSchema(
        subject="Health AI - Solicitação de Redefinição de Senha",
        recipients=[email],
        body=html_content,
        subtype="html"
    )

    fm = FastMail(conf)
    
    # --- LOG FINAL ---
    print(f"A tentar enviar e-mail de redefinição de senha para {email} através de {conf.MAIL_SERVER}:{conf.MAIL_PORT}")
    
    await fm.send_message(message)
    
    print("Tentativa de envio de e-mail concluída.")

