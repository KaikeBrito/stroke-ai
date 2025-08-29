from fastapi import APIRouter, File, UploadFile, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
import numpy as np
import traceback

from utils.model_loader import ModelLoader
from schemas.schemas import FeaturesResponse

router = APIRouter()

model_assets = ModelLoader()
def get_model_assets():
    return model_assets

@router.get("/features", response_model=FeaturesResponse)
async def get_features(assets: ModelLoader = Depends(get_model_assets)):
    """Retorna a lista de features que o modelo espera."""
    if not assets or not assets.features_expected:
         raise HTTPException(status_code=404, detail="Lista de features não encontrada.")
    return {"expected_features": assets.features_expected}
