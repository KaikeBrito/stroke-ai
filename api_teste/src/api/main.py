# app.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, validator
import pandas as pd
import numpy as np
import joblib
from typing import Optional
import uvicorn

# Initialize FastAPI app
app = FastAPI(
    title="Stroke Prediction API",
    description="API for predicting stroke risk based on patient data",
    version="1.0.0",
)

# Load the model and preprocessors
try:
    # Carregar o modelo principal
    model = joblib.load("../api_teste/src/models/xgb_model_melhorado.pkl")

    # Carregar componentes de pré-processamento
    scaler = joblib.load("../api_teste/src/models/numeric_scaler.pkl")

    # Tentar carregar o imputer com diferentes nomes possíveis
    try:
        imputer = joblib.load("../api_teste/src/models/imputer_median_numeric.pkl")
    except:
        try:
            imputer = joblib.load("../api_teste/src/models/numeric_imputer.pkl")
        except:
            print("Não foi possível carregar o imputer. Usando SimpleImputer padrão.")
            from sklearn.impute import SimpleImputer

            imputer = SimpleImputer(strategy="median")

    # Tentar carregar o encoder com diferentes nomes possíveis
    try:
        encoder = joblib.load("../api_teste/src/models/onehot_encoder.pkl")
    except:
        try:
            encoder = joblib.load("../api_teste/src/models/categorical_encoder.pkl")
        except:
            print("Não foi possível carregar o encoder. Usando OneHotEncoder padrão.")
            from sklearn.preprocessing import OneHotEncoder

            encoder = OneHotEncoder(sparse_output=False, handle_unknown="ignore")

except Exception as e:
    print(f"Erro ao carregar arquivos do modelo: {e}")
    # A API ainda será iniciada, mas as previsões não funcionarão


# Define input data model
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


# Define prediction response model
class PredictionResponse(BaseModel):
    stroke_probability: float
    stroke_risk: str
    prediction: int


# Preprocess function
def preprocess_data(patient_data: PatientData):
    """Transform the input data to match the format expected by the model"""
    # Convert to dataframe
    data_dict = patient_data.dict()
    df = pd.DataFrame([data_dict])

    try:
        # 1. Lidar com valores ausentes no BMI
        if df["bmi"].isnull().any():
            # Usando o imputer para preencher BMI faltante
            df_for_imputation = df[["age", "avg_glucose_level", "bmi"]]
            df["bmi"] = imputer.transform(df_for_imputation)[:, 2]  # índice 2 é o BMI

        # 2. Binary encoding para campos sim/não
        df["ever_married"] = df["ever_married"].map({"No": 0, "Yes": 1})
        df["Residence_type"] = df["Residence_type"].map({"Rural": 0, "Urban": 1})

        # 3. Garantir que campos de texto estejam formatados corretamente
        df["work_type"] = df["work_type"].str.strip().str.lower()
        df["smoking_status"] = df["smoking_status"].str.strip().str.lower()
        df["gender"] = df["gender"].str.strip().str.lower()

        # 4. Lidar com features numéricas
        numeric_cols = ["age", "avg_glucose_level", "bmi"]
        binary_cols = [
            "ever_married",
            "Residence_type",
            "hypertension",
            "heart_disease",
        ]

        # 5. One-hot encode para campos categóricos
        categorical_cols = ["gender", "work_type", "smoking_status"]

        # Verificando se as colunas categóricas existem no DataFrame
        missing_cols = [col for col in categorical_cols if col not in df.columns]
        if missing_cols:
            raise ValueError(f"Colunas ausentes no DataFrame: {missing_cols}")

        try:
            encoded_cats = encoder.transform(df[categorical_cols])
            feature_names = encoder.get_feature_names_out(categorical_cols)
            encoded_df = pd.DataFrame(
                encoded_cats,
                columns=feature_names,
                index=df.index,
            )
        except Exception as e:
            print(f"Erro durante one-hot encoding: {e}")
            # Fallback para encoding manual caso falhe
            encoded_dfs = []
            for col in categorical_cols:
                dummies = pd.get_dummies(df[col], prefix=col)
                encoded_dfs.append(dummies)
            encoded_df = pd.concat(encoded_dfs, axis=1)

        # 6. Combinar todas as features processadas
        df = pd.concat([df.drop(columns=categorical_cols), encoded_df], axis=1)

        # 7. Escalar features numéricas
        try:
            df[numeric_cols] = scaler.transform(df[numeric_cols])
        except Exception as e:
            print(f"Erro durante a normalização: {e}")
            # Em caso de erro, não escalar
            pass

        return df

    except Exception as e:
        print(f"Erro durante o pré-processamento: {e}")
        raise


@app.post("/predict", response_model=PredictionResponse)
async def predict_stroke(patient_data: PatientData):
    """
    Predict stroke risk based on patient data
    """
    try:
        # Pré-processar dados
        processed_data = preprocess_data(patient_data)

        # Verificar se há features faltando no modelo
        print(f"Formato dos dados processados: {processed_data.shape}")
        print(f"Colunas: {processed_data.columns.tolist()}")

        # Fazer previsão
        prediction_reg = model.predict(processed_data)[0]
        prediction_proba = 1 / (
            1 + np.exp(-prediction_reg)
        )  # Aplicar sigmoid para probabilidade
        prediction_binary = int(prediction_proba >= 0.5)

        # Determinar nível de risco
        if prediction_proba < 0.2:
            risk = "Baixo"
        elif prediction_proba < 0.5:
            risk = "Moderado"
        elif prediction_proba < 0.7:
            risk = "Alto"
        else:
            risk = "Muito Alto"

        return {
            "stroke_probability": float(prediction_proba),
            "stroke_risk": risk,
            "prediction": prediction_binary,
        }

    except Exception as e:
        import traceback

        error_details = traceback.format_exc()
        print(f"Erro detalhado: {error_details}")
        raise HTTPException(status_code=500, detail=f"Erro na previsão: {str(e)}")


@app.get("/health")
async def health_check():
    """Endpoint para verificar se a API está funcionando corretamente"""
    try:
        # Verificar se o modelo foi carregado
        if model is None:
            return {"status": "error", "message": "Modelo não carregado"}

        return {
            "status": "online",
            "model_loaded": model is not None,
            "preprocessors_loaded": {
                "scaler": scaler is not None,
                "imputer": imputer is not None,
                "encoder": encoder is not None,
            },
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.get("/")
async def root():
    return {
        "message": "Bem-vindo à API de Previsão de AVC. Use o endpoint /predict para obter previsões.",
        "docs": "/docs",
        "health": "/health",
    }


if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
