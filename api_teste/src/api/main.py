# api/main.py

import uvicorn
from fastapi import FastAPI, HTTPException, Depends

# Importações de outros módulos do seu pacote
from api.schemas import PatientData, PredictionResponse, HealthStatus, FeaturesResponse
from api.model_loader import ModelLoader
from api.processing import preprocess_data

# --- Função de Dependência ---
# Esta função é responsável por fornecer os assets do modelo.
# FastAPI gerencia o cache desta dependência para que não seja recarregada a cada request.
model_assets = ModelLoader()
def get_model_assets():
    return model_assets

# --- Inicializa o FastAPI ---
app = FastAPI(
    title="Stroke Prediction API",
    description="API para prever o risco de AVC com base nos dados do paciente.",
    version="1.3.0",
)

# --- Endpoints ---

@app.get("/")
async def root():
    """Endpoint raiz com informações básicas da API."""
    return {"message": "Bem-vindo à API de Predição de AVC"}

@app.get("/health", response_model=HealthStatus)
async def health(assets: ModelLoader = Depends(get_model_assets)):
    """Verifica a saúde da API e o status do carregamento dos modelos."""
    if not assets:
        raise HTTPException(status_code=503, detail="Model assets não foram carregados.")
    return {
        "status": "online" if assets.model else "error",
        "model_loaded": bool(assets.model),
        "features_loaded": bool(assets.features_expected),
        "preprocessors_loaded": {
            "scaler": bool(assets.scaler),
            "imputer": bool(assets.imputer),
            "encoder": bool(assets.encoder),
        },
    }

@app.get("/features", response_model=FeaturesResponse)
async def get_features(assets: ModelLoader = Depends(get_model_assets)):
    """Retorna a lista de features que o modelo espera."""
    if not assets or not assets.features_expected:
         raise HTTPException(status_code=404, detail="Lista de features não encontrada.")
    return {"expected_features": assets.features_expected}

@app.post("/predict", response_model=PredictionResponse)
async def predict(data: PatientData, assets: ModelLoader = Depends(get_model_assets)):
    """Recebe os dados do paciente, pré-processa e retorna a predição de risco de AVC."""
    if not assets or not assets.model:
        raise HTTPException(status_code=503, detail="Modelo não está disponível.")

    try:
        X = preprocess_data(data, assets)
        raw_proba = assets.model.predict_proba(X)[0][1]
        proba = round(float(raw_proba), 4)
        threshold = 0.3
        prediction = 1 if proba >= threshold else 0
        risk = "Alto" if prediction == 1 else "Baixo"

        return {
            "stroke_probability": proba,
            "stroke_risk": risk,
            "prediction": prediction
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ocorreu um erro inesperado: {str(e)}")
