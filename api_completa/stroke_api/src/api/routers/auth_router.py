# api/routers/auth_router.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from utils.database import get_db
from entities.user import User
from schemas.schemas import UserCreate, UserPublic, Token, ClinicalPredictionPublic, ImageAnalysisPublic, UserLogin
from services.security import get_password_hash, create_access_token, get_current_user, verify_password

router = APIRouter()

@router.post("/register", response_model=UserPublic, status_code=status.HTTP_201_CREATED, tags=["Authentication & Users"])
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Cria um novo usuário no sistema."""
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username já registrado")
    
    db_user_email = db.query(User).filter(User.email == user.email).first()
    if db_user_email:
        raise HTTPException(status_code=400, detail="Email já registrado")
    
    hashed_password = get_password_hash(user.password)
    new_user = User(
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        hashed_password=hashed_password,
        role=user.role

    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login", response_model=Token, tags=["Authentication & Users"])
def login_for_access_token(
    user_credentials: UserLogin, 
    db: Session = Depends(get_db)
):
    """Autentica um usuário via JSON e retorna um token JWT."""
    user = db.query(User).filter(User.username == user_credentials.username).first()
    
    if not user or not verify_password(user_credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )    
    user.update_last_login()
    db.commit()

    access_token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": access_token, "token_type": "bearer"}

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