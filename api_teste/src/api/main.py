# src/api/main.py
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field, validator
from typing import Dict, Optional, List, Union
import pandas as pd
import numpy as np
import joblib
import sys
import os
from pathlib import Path
import traceback
import logging

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("api.log")],
)
logger = logging.getLogger("stroke-api")

# Importações relativas - ajustar conforme necessário
try:
    from src.data.preprocessing import DataPreprocessor
    from src.models.predict import StrokePredictionModel
except ImportError:
    # Adicionar caminho do projeto ao path
    current_file = Path(__file__).resolve()
    project_root = current_file.parent.parent.parent
    sys.path.append(str(project_root))

    # Tentar importar novamente
    from src.data.preprocessing import DataPreprocessor
    from src.models.predict import StrokePredictionModel

# Inicializar FastAPI app
app = FastAPI(
    title="Stroke Prediction API",
    description="API for predicting stroke risk using XGBoost model",
    version="1.0.0",
)

# Paths para os arquivos de modelo
MODEL_DIR = "../api_teste/src/models"
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.pkl")
ENCODER_PATH = os.path.join(MODEL_DIR, "encoder.pkl")
FEATURE_COLUMNS_PATH = os.path.join(MODEL_DIR, "feature_columns.pkl")
MODEL_PATH = os.path.join(MODEL_DIR, "xgb_model.pkl")

# Verificar se os arquivos existem
for path in [SCALER_PATH, ENCODER_PATH, FEATURE_COLUMNS_PATH, MODEL_PATH]:
    if not os.path.exists(path):
        logger.error(f"Arquivo não encontrado: {path}")

# Carregar componentes de pré-processamento e modelo
try:
    preprocessor = DataPreprocessor.load(
        scaler_path=SCALER_PATH,
        encoder_path=ENCODER_PATH,
        feature_columns_path=FEATURE_COLUMNS_PATH,
    )
    logger.info("Preprocessor carregado com sucesso")

    prediction_model = StrokePredictionModel.load(model_path=MODEL_PATH)
    logger.info("Modelo de predição carregado com sucesso")
except Exception as e:
    logger.error(f"Erro ao carregar componentes: {str(e)}")
    logger.error(traceback.format_exc())
    # Não falhar completamente, permitir que a API inicie mesmo com erro
    preprocessor = None
    prediction_model = None


# Definir modelo de request para predição
class StrokeDataInput(BaseModel):
    gender: str = Field(..., description="Gender: 'Male', 'Female', or 'Other'")
    age: float = Field(..., description="Age in years")
    hypertension: int = Field(
        ..., description="0: No hypertension, 1: Has hypertension"
    )
    heart_disease: int = Field(
        ..., description="0: No heart disease, 1: Has heart disease"
    )
    ever_married: str = Field(..., description="'Yes' or 'No'")
    work_type: str = Field(
        ...,
        description="Type of work: 'children', 'govt_job', 'never_worked', 'private', 'self-employed'",
    )
    Residence_type: str = Field(..., description="'Urban' or 'Rural'")
    avg_glucose_level: float = Field(..., description="Average glucose level in blood")
    bmi: float = Field(..., description="Body Mass Index")
    smoking_status: str = Field(
        ..., description="'formerly smoked', 'never smoked', 'smokes', or 'unknown'"
    )

    @validator(
        "gender", "ever_married", "work_type", "Residence_type", "smoking_status"
    )
    def normalize_string_fields(cls, v):
        if isinstance(v, str):
            return v.lower().strip()
        return v

    @validator("hypertension", "heart_disease")
    def validate_binary_fields(cls, v):
        if v not in [0, 1]:
            raise ValueError(f"Binary field must be 0 or 1, got {v}")
        return v


class PredictionResponse(BaseModel):
    stroke_probability: float
    stroke_risk: str
    prediction: int
    diagnostic_info: Optional[Dict] = None


@app.get("/")
def read_root():
    return {
        "message": "Welcome to the Stroke Prediction API",
        "status": "operational" if preprocessor and prediction_model else "degraded",
    }


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Middleware para registrar requisições e respostas."""
    logger.info(f"Request: {request.method} {request.url.path}")
    response = await call_next(request)
    logger.info(f"Response status: {response.status_code}")
    return response


@app.post("/predict", response_model=PredictionResponse)
def predict_stroke(data: StrokeDataInput):
    if not preprocessor or not prediction_model:
        raise HTTPException(
            status_code=503,
            detail="Service not fully operational. Check logs for details.",
        )

    try:
        # Converter dados de entrada para dicionário
        input_data = data.dict()

        logger.info(f"Received prediction request: {input_data}")

        # Diagnóstico inicial
        diagnostic_info = {"input_data": input_data}

        # Processar dados de entrada
        processed_data = preprocessor.process_input_data(input_data)

        # Adicionar informações de diagnóstico
        diagnostic_info["processed_shape"] = processed_data.shape
        diagnostic_info["processed_columns"] = processed_data.columns.tolist()

        # Fazer predição
        probability = float(prediction_model.predict(processed_data)[0])
        prediction = int(probability >= 0.5)

        # Determinar categoria de risco
        risk_category = (
            "High" if probability >= 0.7 else "Medium" if probability >= 0.3 else "Low"
        )

        logger.info(f"Prediction result: {probability:.4f}, risk: {risk_category}")

        return {
            "stroke_probability": probability,
            "stroke_risk": risk_category,
            "prediction": prediction,
            "diagnostic_info": diagnostic_info,
        }
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@app.get("/health")
def health_check():
    """Endpoint para verificar a saúde da API."""
    components_status = {
        "preprocessor": preprocessor is not None,
        "model": prediction_model is not None,
    }

    if all(components_status.values()):
        return {"status": "healthy", "components": components_status}
    else:
        return {"status": "degraded", "components": components_status}


# Exemplo de uso para testar a API
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
