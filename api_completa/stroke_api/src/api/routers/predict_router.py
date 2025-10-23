import traceback
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import date
from dateutil.relativedelta import relativedelta

from utils.database import get_db
from utils.dependencies import get_model_assets 

from schemas.schemas import ClinicalAssessmentRequest, PatientData, PredictionResponse
from services.security_service import get_current_user
from services.processing_service import preprocess_data, process_shap_values

from entities.user import User
from entities.patient import Patient 
from entities.clinical_prediction import ClinicalPrediction
from entities.model_loader import ModelLoader

router = APIRouter()

@router.post("/predict", response_model=PredictionResponse, tags=["Clinical Prediction"])
def predict_and_save_assessment(
    data: ClinicalAssessmentRequest, 
    db: Session = Depends(get_db),
    assets: ModelLoader = Depends(get_model_assets),
    current_user: User = Depends(get_current_user)
):
    """
    Realiza uma predição de risco de AVC, gerencia o registro do paciente,
    e salva um histórico completo da avaliação.
    """
    if not all([assets, assets.model, assets.explainer]):
        raise HTTPException(status_code=503, detail="Modelo de predição ou explicador não está disponível.")

    try:
        patient_info = data.patient_info
        patient = db.query(Patient).filter(Patient.medical_record_number == patient_info.medical_record_number).first()
        
        if not patient:
            patient = Patient(
                full_name=patient_info.full_name,
                date_of_birth=patient_info.date_of_birth,
                medical_record_number=patient_info.medical_record_number,
                cpf=patient_info.cpf,
                created_by_user_id=current_user.id
            )
            db.add(patient)

        age = relativedelta(date.today(), patient_info.date_of_birth).years
        model_input_dict = { "age": age, **data.clinical_data.model_dump() }
        validated_data = PatientData(**model_input_dict)
        
        X = preprocess_data(validated_data.model_dump(), assets)
        raw_proba = assets.model.predict_proba(X)[0][1]
        proba = round(float(raw_proba), 4)
        risk = "Alto Risco" if (proba >= 0.3) else "Baixo Risco"
        shap_values = assets.explainer.shap_values(X)
        risk_factors = process_shap_values(shap_values[0], X)


        new_assessment = ClinicalPrediction(
            patient=patient,
            user=current_user,
            
            stroke_probability=proba,
            stroke_risk=risk,
            **validated_data.model_dump()
        )
        db.add(new_assessment)

        # --- ETAPA 5: Commit da Transação ---
        db.commit()
        db.refresh(patient)
        db.refresh(new_assessment)

        # --- ETAPA 6: Retornar Resposta (Sem alterações) ---
        return {
            "patient": patient,
            "stroke_probability": proba,
            "stroke_risk": risk,
            "prediction": 1 if proba >= 0.3 else 0,
            "risk_factors":risk_factors
        }

    except Exception as e:
        db.rollback()
        print("--- INÍCIO DO TRACEBACK DETALHADO ---")
        traceback_str = traceback.format_exc()
        print(traceback_str)
        print("--- FIM DO TRACEBACK DETALHADO ---")
        
        raise HTTPException(
            status_code=500, 
            detail=("Ocorreu um erro inesperado no servidor. Verifique os logs para o traceback.")
        )
