# api/detection.py
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
import numpy as np
import traceback

from utils.image_model_loader import ImageModelLoader
from utils.dependencies import get_image_model_assets
from schemas.schemas import ImagePredictionResponse
from services.image_processing import preprocess_image
from config.config import IMG_WIDTH, IMG_HEIGHT

router = APIRouter()

@router.post(
    "/detection/image", 
    response_model=ImagePredictionResponse, 
    tags=["Image Detection"]
)
async def predict_from_image(
    file: UploadFile = File(..., description="Arquivo de imagem para análise."),
    assets: ImageModelLoader = Depends(get_image_model_assets)
):
    """
    Recebe uma imagem, a pré-processa e retorna a classe prevista com a confiança.
    """
    if not assets or not assets.model:
        raise HTTPException(status_code=503, detail="Modelo de imagem não está disponível.")

    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="O arquivo enviado não é uma imagem válida.")

    try:
        image_bytes = await file.read()
        
        processed_image = preprocess_image(image_bytes, IMG_WIDTH, IMG_HEIGHT)
        
        prediction = await run_in_threadpool(assets.model.predict, processed_image)
        
        prediction_array = prediction[0]
        predicted_index = np.argmax(prediction_array)
        confidence = float(prediction_array[predicted_index])
        predicted_class = assets.class_names[predicted_index]
        has_stroke = predicted_class in ["Bleeding", "Ischemia"]
        stroke_type = predicted_class if has_stroke else "N/A"

        all_probabilities = {assets.class_names[i]: float(prediction_array[i]) for i in range(len(prediction_array))}

        return {
            "predicted_class": predicted_class,
            "confidence": confidence,
            "all_probabilities": all_probabilities,
            "has_stroke": has_stroke,
            "stroke_type": stroke_type 
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"❌ Ocorreu um erro inesperado no endpoint /detection/image: {e}")
        traceback.print_exc()
        
        raise HTTPException(status_code=500, detail="Ocorreu um erro interno inesperado. Verifique os logs do servidor.")