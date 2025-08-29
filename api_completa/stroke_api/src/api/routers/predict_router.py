from fastapi import APIRouter, Depends, HTTPException

from utils.model_loader import ModelLoader
from schemas.schemas import PatientData, PredictionResponse
from services.processing import preprocess_data, process_shap_values
from utils.dependencies import get_model_assets

router = APIRouter()

@router.post("/predict", response_model=PredictionResponse, tags=["Prediction"])
async def predict(data: PatientData, assets: ModelLoader = Depends(get_model_assets)):
    """Recebe os dados do paciente, pré-processa e retorna a predição completa com análise SHAP."""
    if not all([assets, assets.model, assets.explainer]):
        raise HTTPException(status_code=503, detail="Modelo ou explicador SHAP não está disponível.")

    try:
        X = preprocess_data(data, assets)
        
        raw_proba = assets.model.predict_proba(X)[0][1]
        proba = round(float(raw_proba), 4)
        
        shap_values = assets.explainer.shap_values(X)
        risk_factors = process_shap_values(shap_values[0], X)
        
        threshold = 0.3
        prediction = 1 if proba >= threshold else 0
        risk = "Alto Risco" if prediction == 1 else "Baixo Risco"

        return {
            "stroke_probability": proba,
            "stroke_risk": risk,
            "prediction": prediction,
            "risk_factors": risk_factors
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ocorreu um erro inesperado: {str(e)}")