# api/routers/auth_router.py

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from utils.email_wrapers import safe_send_password_reset_email, safe_send_verification_email
from utils.database import get_db
from entities.user import User
from schemas.schemas import PasswordReset, PasswordResetRequest, UserCreate, UserPublic, Token, ClinicalPredictionPublic, ImageAnalysisPublic, UserLogin
from services.security_service import create_password_reset_token, create_verification_token, get_password_hash, create_access_token, get_current_user, validate_password_strength, verify_password, verify_password_reset_token, verify_verification_token 
from services.email_service import send_password_reset_email, send_verification_email
router = APIRouter()

@router.post("/register", status_code=status.HTTP_201_CREATED, tags=["Authentication & Users"])
def create_user(user: UserCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Cria um novo usuário no sistema."""
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username já registrado")
    
    db_user_email = db.query(User).filter(User.email == user.email).first()
    if db_user_email:
        raise HTTPException(status_code=400, detail="Email já registrado")
    try:
        validate_password_strength(user.password)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    
    hashed_password = get_password_hash(user.password)
    new_user = User(
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        hashed_password=hashed_password,
        role=user.role,
        is_verified=False 
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    verification_token = create_verification_token(data={"sub": new_user.email})
    background_tasks.add_task(safe_send_verification_email, new_user.email, verification_token)
    
    return {"message": "Registro bem-sucedido! Por favor, verifique seu e-mail para ativar sua conta."}


@router.get("/verify-email", tags=["Authentication & Users"])
def verify_email(token: str, db: Session = Depends(get_db)):
    """
    Verifica o token enviado por e-mail e ativa a conta do usuário.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token de verificação inválido ou expirado.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    email = verify_verification_token(token, credentials_exception)
    
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    if user.is_verified:
        return {"message": "Sua conta já foi verificada. Você pode fazer login."}
    
    user.is_verified = True
    db.commit()
    
    return {"message": "E-mail verificado com sucesso! Você já pode fazer login."}


@router.post("/login", response_model=Token, tags=["Authentication & Users"])
def login_for_access_token(user_credentials: UserLogin, db: Session = Depends(get_db)):
    """Autentica um usuário e retorna um token JWT."""
    user = db.query(User).filter(User.username == user_credentials.username).first()
    
    if not user or not verify_password(user_credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # ## ADICIONADO: Bloqueia o login se o e-mail não foi verificado ##
    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Seu e-mail ainda não foi verificado. Por favor, verifique sua caixa de entrada."
        )
        
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Usuário inativo")
        
    user.update_last_login()
    db.commit()

    access_token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/forgot-password", status_code=status.HTTP_200_OK, tags=["Authentication & Users"])
async def forgot_password(
    request: PasswordResetRequest, 
    background_tasks: BackgroundTasks, 
    db: Session = Depends(get_db)
):
    """
    Inicia o fluxo de redefinição de senha.
    Envia um e-mail se o usuário existir, mas sempre retorna sucesso para evitar enumeração de e-mails.
    """
    user = db.query(User).filter(User.email == request.email).first()

    # Ponto de segurança CRÍTICO:
    # Se o usuário existir e estiver ativo/verificado, enviamos o e-mail.
    # Se não existir, não fazemos nada. Em AMBOS os casos, retornamos a mesma mensagem de sucesso.
    # Isso impede que um invasor use esta rota para descobrir quais e-mails estão cadastrados no sistema.
    if user and user.is_active and user.is_verified:
        password_reset_token = create_password_reset_token(data={"sub": user.email})
        background_tasks.add_task(safe_send_password_reset_email, user.email, password_reset_token)

    return {"message": "Se uma conta com este e-mail existir, um link para redefinição de senha foi enviado."}


# ## NOVO ENDPOINT: Confirmar a redefinição de senha ##
@router.post("/reset-password", status_code=status.HTTP_200_OK, tags=["Authentication & Users"])
def reset_password(request: PasswordReset, db: Session = Depends(get_db)):
    """
    Verifica o token e atualiza a senha do usuário.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token inválido ou expirado. Por favor, solicite uma nova redefinição de senha.",
    )
    
    email = verify_password_reset_token(request.token, credentials_exception)
    
    user = db.query(User).filter(User.email == email).first()
    if not user:
        # Isso não deve acontecer se o token for válido, mas é uma segurança extra.
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")

    # Valida a força da nova senha
    try:
        validate_password_strength(request.new_password)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    # Atualiza a senha no banco de dados
    user.hashed_password = get_password_hash(request.new_password)
    db.commit()

    return {"message": "Sua senha foi redefinida com sucesso."}

@router.get("/history/clinical", response_model=List[ClinicalPredictionPublic], tags=["History"])
def get_clinical_history(current_user: User = Depends(get_current_user)):
    """Retorna o histórico de predições clínicas para o usuário autenticado."""
    return current_user.clinical_predictions

@router.get("/history/image", response_model=List[ImageAnalysisPublic], tags=["History"])
def get_image_history(current_user: User = Depends(get_current_user)):
    """Retorna o histórico de análises de imagem para o usuário autenticado."""
    return current_user.image_analyses

@router.get("/me", response_model=UserPublic, tags=["Authentication & Users"])
def read_users_me(current_user: User = Depends(get_current_user)):
    """Retorna as informações do usuário autenticado."""
    return current_user