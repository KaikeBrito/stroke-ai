# api/routers/detection_router.py
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException, Response
from fastapi.concurrency import run_in_threadpool
import io
import numpy as np

from utils.image_model_loader import ImageModelLoader
from utils.dependencies import get_image_model_assets
from schemas.schemas import ImagePredictionResponse
from services.image_processing import preprocess_image, get_visual_analysis
from config.config import IMG_WIDTH, IMG_HEIGHT
from config.logging_config import logger

router = APIRouter()

@router.post(
    "/detection/image", 
    response_model=ImagePredictionResponse, 
    tags=["Image Detection"]
)
async def predict_from_image(
    file: UploadFile = File(..., description="Arquivo de imagem para análise."),
    assets: ImageModelLoader = Depends(get_image_model_assets)
) -> ImagePredictionResponse:
    """
    Recebe uma imagem e retorna a classe prevista e as probabilidades.
    Este endpoint é otimizado para velocidade e confiabilidade.
    """
    logger.info(f"Nova requisição recebida para /detection/image: '{file.filename}'")
    if not assets or not assets.model:
        raise HTTPException(status_code=503, detail="Modelo de imagem não está disponível.")
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="O arquivo enviado não é uma imagem válida ou o cabeçalho Content-Type está ausente.")

    try:
        image_bytes = await file.read()
        processed_image = preprocess_image(image_bytes, IMG_WIDTH, IMG_HEIGHT)
        
        prediction = await run_in_threadpool(assets.model.predict, processed_image)
        
        prediction_array = prediction[0]
        predicted_index = np.argmax(prediction_array)
        confidence = float(prediction_array[predicted_index])
        predicted_class = assets.class_names[predicted_index]

        response_data = {
            "predicted_class": predicted_class,
            "confidence": confidence,
            "all_probabilities": {assets.class_names[i]: float(prediction_array[i]) for i in range(len(prediction_array))},
            "has_stroke": predicted_class != "Normal",
            "stroke_type": predicted_class if predicted_class != "Normal" else "N/A",
        }
        return ImagePredictionResponse(**response_data)
        
    except Exception as e:
        logger.error("❌ Erro inesperado no endpoint /detection/image", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Ocorreu um erro interno: {e}")

@router.post("/detection/image/visualize", tags=["Image Detection"])
async def visualize_prediction(
    file: UploadFile = File(..., description="Arquivo de imagem para visualização Grad-CAM."),
    assets: ImageModelLoader = Depends(get_image_model_assets)
):
    """
    Recebe uma imagem e retorna uma nova imagem com a análise Grad-CAM sobreposta.
    """
    logger.info(f"Nova requisição recebida para /detection/image/visualize: '{file.filename}'")
    if not assets or not assets.model:
        raise HTTPException(status_code=503, detail="Modelo de imagem não está disponível.")

    image_bytes = await file.read()
    
    final_image_bytes = await run_in_threadpool(
        get_visual_analysis, 
        model=assets.model, 
        original_image_bytes=image_bytes,
        class_names=assets.class_names
    )
    
    return Response(content=io.BytesIO(final_image_bytes).read(), media_type="image/jpeg")