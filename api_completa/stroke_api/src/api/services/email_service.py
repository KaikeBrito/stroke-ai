# utils/email_service.py
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from pydantic import EmailStr
from typing import List
import os
from dotenv import load_dotenv

load_dotenv()

# --- LÊ A URL DO FRONTEND A PARTIR DAS VARIÁVEIS DE AMBIENTE ---
# Isto permite que você use 'http://localhost:5173' em desenvolvimento
# e a sua URL real em produção (ex: https://seu-site.com)
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")


# --- CONFIGURAÇÃO DE CONEXÃO PARA SERVIÇOS SMTP ---
# Esta configuração está preparada para a porta 465 (SSL/TLS), que é a
# mais fiável em ambientes de nuvem.
conf = ConnectionConfig(
    MAIL_USERNAME=os.getenv("MAIL_USERNAME"),
    MAIL_PASSWORD=os.getenv("MAIL_PASSWORD"),
    MAIL_FROM=os.getenv("MAIL_FROM"),
    # Lê a porta da variável de ambiente, com 465 como valor padrão
    MAIL_PORT=int(os.getenv("MAIL_PORT", 465)),
    MAIL_SERVER=os.getenv("MAIL_SERVER"),
    # As configurações abaixo são específicas para a porta 465 (SSL/TLS)
    MAIL_STARTTLS=False,
    MAIL_SSL_TLS=True,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True
)

async def send_verification_email(email: EmailStr, token: str):
    """
    Envia um e-mail de verificação para o usuário com um link contendo o token.
    """
    # Você deve substituir a URL base pela URL do seu frontend
    verification_url = f"{FRONTEND_URL}/verify-email?token={token}"

    # Crie um template HTML bonito para seu e-mail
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

    message = MessageSchema(
        subject="Health AI - Verificação de Conta",
        recipients=[email],
        body=html_content,
        subtype="html"
    )

    fm = FastMail(conf)
    print(f"A tentar enviar e-mail de verificação para {email} através de {conf.MAIL_SERVER}:{conf.MAIL_PORT}")
    await fm.send_message(message)
    print("Tentativa de envio de e-mail de verificação concluída.")

async def send_password_reset_email(email: EmailStr, token: str):
    """
    Envia um e-mail de redefinição de senha para o usuário.
    """
    # A URL deve apontar para a PÁGINA DO SEU FRONTEND de redefinição de senha
    reset_url = f"{FRONTEND_URL}/reset-password?token={token}"

    html_content = f"""
    <html>
    <body>
        <h2>Health AI - Redefinição de Senha</h2>
        <p>Recebemos uma solicitação para redefinir a senha da sua conta. Se foi você, clique no link abaixo para criar uma nova senha:</p>
        <a href="{reset_url}" style="padding: 10px 20px; color: white; background-color: #dc3545; text-decoration: none; border-radius: 5px;">
            Redefinir Senha
        </a>
        <p>Este link é váliAdo por 15 minutos. Se você não solicitou uma redefinição de senha, por favor ignore este e-mail.</p>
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
    print(f"A tentar enviar e-mail de redefinição de senha para {email} através de {conf.MAIL_SERVER}:{conf.MAIL_PORT}")
    await fm.send_message(message)
    print("Tentativa de envio de e-mail de redefinição de senha concluída.")