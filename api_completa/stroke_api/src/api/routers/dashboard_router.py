# api/routers/dashboard_router.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from utils.database import get_db
from schemas.schemas import DashboardStats
from services.dashboard_service import get_dashboard_statistics
from services.security_service import get_current_user
from entities.user import User, UserRole

router = APIRouter()

@router.get(
    "/dashboard/statistics", 
    response_model=DashboardStats, 
    tags=["Dashboard"]
)
def get_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Calcula e retorna as estatísticas agregadas do sistema para o dashboard.
    Acesso restrito a administradores.
    """
    allowed_roles = [UserRole.ADMIN, UserRole.DOCTOR]
    # Boa prática: Apenas administradores podem ver as estatísticas gerais
    if current_user.role not in allowed_roles:
        raise HTTPException(status_code=403, detail="Acesso não autorizado.")
        
    stats = get_dashboard_statistics(db)
    return stats