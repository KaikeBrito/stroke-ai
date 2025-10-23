from fastapi import APIRouter, Depends, HTTPException

from entities.model_loader import ModelLoader
from utils.dependencies import get_model_assets
from schemas.schemas import HealthStatus

router = APIRouter()

@router.get("/health", response_model=HealthStatus)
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
            "explainer": bool(assets.explainer),
        },
    }