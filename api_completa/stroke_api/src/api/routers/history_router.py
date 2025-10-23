# api/routers/history_router.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from utils.database import get_db
from schemas.schemas import (
    ClinicalPredictionCreate, 
    ImageAnalysisCreate, ClinicalPredictionPublic, 
    ImageAnalysisPublic, PatientCreate, 
    ImageAnalysisRequest, ClinicalPredictionRequest
)
from services.security_service import get_current_user
from sqlalchemy.orm import joinedload
from typing import List 

from entities.user import User
from entities.patient import Patient 
from entities.clinical_prediction import ClinicalPrediction
from entities.image_analysis import ImageAnalysis

router = APIRouter(
    prefix="/history",
    tags=["History"]
)

@router.post("/clinical", status_code=status.HTTP_201_CREATED, response_model=ClinicalPredictionPublic)
def save_clinical_prediction(
    request_data: ClinicalPredictionRequest, # << MUDANÇA: Recebe o novo schema de requisição
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Salva o resultado de uma avaliação de risco clínico, associando-a a um paciente.
    A lógica "Get or Create" é usada para o paciente.
    """
    patient_info = request_data.patient_info
    prediction_info = request_data.prediction_info

    db_patient = db.query(Patient).filter(Patient.medical_record_number == patient_info.medical_record_number).first()

    if not db_patient:
        db_patient = Patient(**patient_info.dict())
        db.add(db_patient)
        db.flush()

    new_prediction = ClinicalPrediction(
        user_id=current_user.id,
        patient_id=db_patient.id,
        **prediction_info.dict() 
    )
    
    db.add(new_prediction)
    db.commit()
    db.refresh(new_prediction)
    return new_prediction


@router.post("/image", status_code=status.HTTP_201_CREATED, response_model=ImageAnalysisPublic)
def save_image_analysis(
    request_data: ImageAnalysisRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Salva o resultado de uma análise de imagem, associando-a a um paciente.
    A lógica "Get or Create" é usada para o paciente.
    """
    patient_info = request_data.patient_info
    analysis_info = request_data.analysis_info

    db_patient = db.query(Patient).filter(Patient.medical_record_number == patient_info.medical_record_number).first()

    if not db_patient:
        db_patient = Patient(**patient_info.dict())
        db.add(db_patient)
        db.flush() 
    
    new_analysis = ImageAnalysis(
        user_id=current_user.id,
        patient_id=db_patient.id,
        **analysis_info.dict()   
    )
    
    db.add(new_analysis)
    db.commit()
    db.refresh(new_analysis)
    return new_analysis

@router.get("/image/all", response_model=List[ImageAnalysisPublic])
def get_all_image_analyses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retorna uma lista de todas as análises de imagem salvas,
    com os dados do paciente associado incluídos.
    """
    history = (
        db.query(ImageAnalysis)
        .options(joinedload(ImageAnalysis.patient))
        .order_by(ImageAnalysis.created_at.desc())
        .all()
    )
    return history


@router.get("/patient/{patient_id}", response_model=List[ImageAnalysisPublic])
def get_image_analyses_for_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retorna o histórico de análises de imagem para um paciente específico.
    """
    history = (
        db.query(ImageAnalysis)
        .filter(ImageAnalysis.patient_id == patient_id)
        .order_by(ImageAnalysis.created_at.desc())
        .all()
    )
    return history

@router.get("/clinical/patient/{patient_id}", response_model=List[ClinicalPredictionPublic])
def get_clinical_predictions_for_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retorna o histórico de avaliações de risco clínico para um paciente específico.
    """
    # A consulta busca as predições clínicas para o ID do paciente informado,
    # ordenando pela mais recente.
    history = (
        db.query(ClinicalPrediction)
        .filter(ClinicalPrediction.patient_id == patient_id)
        .order_by(ClinicalPrediction.created_at.desc())
        .all()
    )
    return history