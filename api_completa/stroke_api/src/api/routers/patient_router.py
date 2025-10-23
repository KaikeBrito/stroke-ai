# api/routers/patient_router.py

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from sqlalchemy import or_

from utils.database import get_db
from schemas.schemas import PatientPublic
from entities.patient import Patient
from services.security_service import get_current_user
from entities.user import User

router = APIRouter(
    prefix="/patients",
    tags=["Patients"]
)

@router.get("/search", response_model=List[PatientPublic])
def search_patients(
    query: str = Query(..., min_length=2, description="Nome ou MRN do paciente para buscar"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Busca pacientes pelo nome ou número de prontuário (MRN).
    """
    search_term = f"%{query}%"
    patients = (
        db.query(Patient)
        .filter(
            or_(
                Patient.full_name.ilike(search_term),
                Patient.medical_record_number.ilike(search_term)
            )
        )
        .limit(10)
        .all()
    )
    return patients