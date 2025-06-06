import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, validator
import pandas as pd
import numpy as np
import joblib
from typing import Optional, List
import uvicorn

# --- 1) Diretório de modelos (local vs Docker) ---
docker_model_dir = Path("/app/models")
local_model_dir = Path(__file__).parent.parent / "models"
MODEL_DIR = docker_model_dir if docker_model_dir.exists() else local_model_dir

# --- 2) Carregamento do modelo e pré-processadores ---
FEATURES_EXPECTED = None  # Lista global de features esperadas

try:
    model = joblib.load(MODEL_DIR / "xgb_model_classification_real.pkl")
    
    # Obter features esperadas do modelo
    if hasattr(model, 'feature_names_in_'):
        FEATURES_EXPECTED = list(model.feature_names_in_)
    elif hasattr(model, 'get_booster') and hasattr(model.get_booster(), 'feature_names'):
        FEATURES_EXPECTED = model.get_booster().feature_names
    
    # Carregar pré-processadores
    scaler = joblib.load(MODEL_DIR / "numeric_scaler.pkl")
    
    try:
        imputer = joblib.load(MODEL_DIR / "imputer_median_numeric.pkl")
    except FileNotFoundError:
        from sklearn.impute import SimpleImputer
        imputer = SimpleImputer(strategy="median")
    
    try:
        encoder = joblib.load(MODEL_DIR / "onehot_encoder.pkl")
    except FileNotFoundError:
        from sklearn.preprocessing import OneHotEncoder
        encoder = OneHotEncoder(sparse_output=False, handle_unknown="ignore")
        
    # Se não conseguiu obter features do modelo, carregar de arquivo
    if FEATURES_EXPECTED is None:
        FEATURES_EXPECTED = joblib.load(MODEL_DIR / "model_features.pkl")
    
    print(f"✅ Features esperadas: {len(FEATURES_EXPECTED)} colunas")
    print(FEATURES_EXPECTED)

except Exception as e:
    print(f"Erro ao carregar arquivos do modelo: {e}")
    model = scaler = imputer = encoder = None
    FEATURES_EXPECTED = []

# --- 3) Inicializa o FastAPI ---
app = FastAPI(
    title="Stroke Prediction API",
    description="API for predicting stroke risk based on patient data",
    version="1.0.0",
)

# --- 4) Schemas ---
class PatientData(BaseModel):
    gender: str = Field(..., example="female")
    age: float = Field(..., example=67.0)
    hypertension: int = Field(..., ge=0, le=1)
    heart_disease: int = Field(..., ge=0, le=1)
    ever_married: str = Field(..., example="Yes")
    work_type: str = Field(..., example="private")
    Residence_type: str = Field(..., example="Urban")
    avg_glucose_level: float = Field(..., example=228.69)
    bmi: Optional[float] = Field(None, example=36.6)
    smoking_status: str = Field(..., example="formerly smoked")

    @validator("gender")
    def validate_gender(cls, v):
        allowed = ["male", "female", "other"]
        v = v.lower()
        if v not in allowed:
            raise ValueError(f"gender must be one of {allowed}")
        return v

    @validator("ever_married")
    def validate_ever_married(cls, v):
        allowed = ["Yes", "No"]
        if v not in allowed:
            raise ValueError(f"ever_married must be one of {allowed}")
        return v

    @validator("work_type")
    def validate_work_type(cls, v):
        allowed = ["private", "self-employed", "govt_job", "children", "never_worked"]
        v = v.lower().replace(" ", "_")
        if v not in allowed:
            raise ValueError(f"work_type must be one of {allowed}")
        return v

    @validator("Residence_type")
    def validate_residence_type(cls, v):
        allowed = ["Urban", "Rural"]
        if v not in allowed:
            raise ValueError(f"Residence_type must be one of {allowed}")
        return v

    @validator("smoking_status")
    def validate_smoking_status(cls, v):
        allowed = ["formerly smoked", "never smoked", "smokes", "unknown"]
        v = v.lower()
        if v not in allowed:
            raise ValueError(f"smoking_status must be one of {allowed}")
        return v


class PredictionResponse(BaseModel):
    stroke_probability: float = Field(..., example=0.9757)
    stroke_risk: str = Field(..., example="Alto")
    prediction: int = Field(..., example=1)

# --- 5) Pré-processamento ---
def preprocess_data(data: PatientData) -> pd.DataFrame:
    # Converter para DataFrame
    df = pd.DataFrame([data.dict()])
    
    # 1. Tratar valores ausentes (BMI)
    if df["bmi"].isnull().any():
        df[["age", "avg_glucose_level", "bmi"]] = imputer.transform(
            df[["age", "avg_glucose_level", "bmi"]]
        )
    
    # 2. Mapear variáveis binárias
    df["ever_married"] = df["ever_married"].map({"No": 0, "Yes": 1})
    df["Residence_type"] = df["Residence_type"].map({"Rural": 0, "Urban": 1})
    
    # 3. Normalizar strings
    df["gender"] = df["gender"].str.lower().str.strip()
    df["work_type"] = df["work_type"].str.lower().str.strip().str.replace(" ", "_")
    df["smoking_status"] = df["smoking_status"].str.lower().str.strip()
    
    # 4. One-Hot Encoding
    categorical_cols = ["gender", "work_type", "smoking_status"]
    
    # Garantir todas as categorias esperadas
    for col in categorical_cols:
        if col in encoder.feature_names_in_:
            expected_categories = encoder.categories_[list(encoder.feature_names_in_).index(col)]
            df[col] = df[col].apply(lambda x: x if x in expected_categories else "unknown")
    
    # Aplicar transformação
    encoded_data = encoder.transform(df[categorical_cols])
    encoded_cols = encoder.get_feature_names_out(categorical_cols)
    encoded_df = pd.DataFrame(encoded_data, columns=encoded_cols, index=df.index)
    
    # 5. Juntar com dados numéricos
    numeric_cols = ["age", "hypertension", "heart_disease", "ever_married", 
                    "Residence_type", "avg_glucose_level", "bmi"]
    final_df = pd.concat([df[numeric_cols], encoded_df], axis=1)
    
    # 6. Escalonamento numérico
    scaler_cols = ["age", "avg_glucose_level", "bmi"]
    final_df[scaler_cols] = scaler.transform(final_df[scaler_cols])
    
    # 7. Alinhar com features esperadas pelo modelo
    for feature in FEATURES_EXPECTED:
        if feature not in final_df.columns:
            final_df[feature] = 0  # Adiciona coluna faltante com valor 0
    
    # Selecionar apenas as colunas esperadas e na ordem correta
    final_df = final_df[FEATURES_EXPECTED]
    
    return final_df

# --- 6) Endpoints ---
@app.post("/predict", response_model=PredictionResponse)
async def predict(data: PatientData):
    if not all([model, scaler, imputer, encoder]) or not FEATURES_EXPECTED:
        raise HTTPException(
            status_code=500, 
            detail="Model or preprocessors not loaded correctly"
        )
    
    try:
        X = preprocess_data(data)
        
        # Verificação final
        if list(X.columns) != FEATURES_EXPECTED:
            raise ValueError(
                f"Feature mismatch! "
                f"Expected: {FEATURES_EXPECTED}, "
                f"Got: {list(X.columns)}"
            )
            
        raw_proba = model.predict_proba(X)[0][1]
        proba = round(float(raw_proba), 4)
        
        # Threshold adaptativo (mais sensível para AVC)
        pred = 1 if proba >= 0.3 else 0
        risk = "Alto" if pred == 1 else "Baixo"
        
        return {
            "stroke_probability": proba,
            "stroke_risk": risk,
            "prediction": pred
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Erro na previsão: {str(e)}")


@app.get("/health")
async def health():
    return {
        "status": "online" if model else "error",
        "model_loaded": bool(model),
        "features_loaded": bool(FEATURES_EXPECTED),
        "preprocessors_loaded": {
            "scaler": bool(scaler),
            "imputer": bool(imputer),
            "encoder": bool(encoder),
        },
    }


@app.get("/features")
async def get_features():
    return {"expected_features": FEATURES_EXPECTED}


@app.get("/")
async def root():
    return {
        "message": "Stroke Prediction API", 
        "docs": "/docs", 
        "health": "/health",
        "features": "/features"
    }


if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)