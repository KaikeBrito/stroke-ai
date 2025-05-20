# app.py
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, validator
import pandas as pd
import numpy as np
import joblib
from typing import Optional
import uvicorn

# --- 1) Determinar diretório de modelos (local vs Docker) ---
docker_model_dir = Path("/app/models")
local_model_dir = Path(__file__).parent.parent / "models"
MODEL_DIR = docker_model_dir if docker_model_dir.exists() else local_model_dir

# --- 2) Carregamento do modelo e pré-processadores ---
try:
    # Modelo principal
    model = joblib.load(MODEL_DIR / "xgb_model_precision_best.pkl")
    # Escalonador
    scaler = joblib.load(MODEL_DIR / "numeric_scaler.pkl")

    # Imputer (tenta dois nomes e faz fallback)
    try:
        imputer = joblib.load(MODEL_DIR / "imputer_median_numeric.pkl")
    except FileNotFoundError:
        try:
            imputer = joblib.load(MODEL_DIR / "numeric_imputer.pkl")
        except FileNotFoundError:
            print("Não carregou imputer, usando SimpleImputer padrão.")
            from sklearn.impute import SimpleImputer

            imputer = SimpleImputer(strategy="median")

    # Encoder (tenta dois nomes e faz fallback)
    try:
        encoder = joblib.load(MODEL_DIR / "onehot_encoder.pkl")
    except FileNotFoundError:
        try:
            encoder = joblib.load(MODEL_DIR / "categorical_encoder.pkl")
        except FileNotFoundError:
            print("Não carregou encoder, usando OneHotEncoder padrão.")
            from sklearn.preprocessing import OneHotEncoder

            encoder = OneHotEncoder(sparse_output=False, handle_unknown="ignore")

except Exception as e:
    print(f"Erro ao carregar arquivos do modelo: {e}")
    model = scaler = imputer = encoder = None  # garante que existam as variáveis

# --- 3) Inicializa o FastAPI ---
app = FastAPI(
    title="Stroke Prediction API",
    description="API for predicting stroke risk based on patient data",
    version="1.0.0",
)


# --- 4) Schema de entrada e validações ---
class PatientData(BaseModel):
    gender: str = Field(..., example="female")
    age: float = Field(..., example=67.0)
    hypertension: int = Field(..., example=0, ge=0, le=1)
    heart_disease: int = Field(..., example=1, ge=0, le=1)
    ever_married: str = Field(..., example="Yes")
    work_type: str = Field(..., example="private")
    Residence_type: str = Field(..., example="Urban")
    avg_glucose_level: float = Field(..., example=228.69)
    bmi: Optional[float] = Field(None, example=36.6)
    smoking_status: str = Field(..., example="formerly smoked")

    @validator("gender")
    def validate_gender(cls, v):
        allowed = ["male", "female", "other"]
        if v.lower() not in allowed:
            raise ValueError(f"gender must be one of {allowed}")
        return v.lower()

    @validator("ever_married")
    def validate_ever_married(cls, v):
        allowed = ["Yes", "No"]
        if v not in allowed:
            raise ValueError(f"ever_married must be one of {allowed}")
        return v

    @validator("work_type")
    def validate_work_type(cls, v):
        allowed = ["private", "self-employed", "govt_job", "children", "never_worked"]
        if v.lower() not in [x.lower() for x in allowed]:
            raise ValueError(f"work_type must be one of {allowed}")
        return v.lower()

    @validator("Residence_type")
    def validate_residence_type(cls, v):
        allowed = ["Urban", "Rural"]
        if v not in allowed:
            raise ValueError(f"Residence_type must be one of {allowed}")
        return v

    @validator("smoking_status")
    def validate_smoking_status(cls, v):
        allowed = ["formerly smoked", "never smoked", "smokes", "unknown"]
        if v.lower() not in [x.lower() for x in allowed]:
            raise ValueError(f"smoking_status must be one of {allowed}")
        return v.lower()


class PredictionResponse(BaseModel):
    stroke_probability: float
    stroke_risk: str
    prediction: int


# --- 5) Função de pré-processamento ---
def preprocess_data(patient_data: PatientData) -> pd.DataFrame:
    data_dict = patient_data.dict()
    df = pd.DataFrame([data_dict])

    # 1. Preenchimento de BMI
    if df["bmi"].isnull().any():
        df_for_imp = df[["age", "avg_glucose_level", "bmi"]]
        df["bmi"] = imputer.transform(df_for_imp)[:, 2]

    # 2. Binary encoding
    df["ever_married"] = df["ever_married"].map({"No": 0, "Yes": 1})
    df["Residence_type"] = df["Residence_type"].map({"Rural": 0, "Urban": 1})

    # 3. Limpeza de strings
    df["work_type"] = df["work_type"].str.strip().str.lower()
    df["smoking_status"] = df["smoking_status"].str.strip().str.lower()
    df["gender"] = df["gender"].str.strip().str.lower()

    # 4–5. One-hot para variáveis categóricas
    categorical_cols = ["gender", "work_type", "smoking_status"]
    encoded_cats = encoder.transform(df[categorical_cols])
    feature_names = encoder.get_feature_names_out(categorical_cols)
    encoded_df = pd.DataFrame(encoded_cats, columns=feature_names, index=df.index)

    # 6. Concatenar tudo
    df = pd.concat([df.drop(columns=categorical_cols), encoded_df], axis=1)

    # 7. Escalonar numéricas
    numeric_cols = ["age", "avg_glucose_level", "bmi"]
    df[numeric_cols] = scaler.transform(df[numeric_cols])

    return df


# --- 6) Endpoints ---
@app.post("/predict", response_model=PredictionResponse)
async def predict_stroke(patient_data: PatientData):
    if model is None:
        raise HTTPException(status_code=500, detail="Modelo não carregado")

    try:
        df_proc = preprocess_data(patient_data)
        reg = model.predict(df_proc)[0]
        proba = 1 / (1 + np.exp(-reg))
        binary = int(proba >= 0.5)

        if proba < 0.4:
            risk = "Baixo"
        elif proba < 0.7:
            risk = "Moderado"
        else:
            risk = "Alto"

        return {
            "stroke_probability": float(proba),
            "stroke_risk": risk,
            "prediction": binary,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na previsão: {e}")


@app.get("/health")
async def health_check():
    return {
        "status": "online" if model is not None else "error",
        "model_loaded": model is not None,
        "preprocessors_loaded": {
            "scaler": scaler is not None,
            "imputer": imputer is not None,
            "encoder": encoder is not None,
        },
    }


@app.get("/")
async def root():
    return {
        "message": "Bem‑vindo à Stroke Prediction API",
        "docs": "/docs",
        "health": "/health",
    }


# --- 7) Rodar localmente ---
if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
