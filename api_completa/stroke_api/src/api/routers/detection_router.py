# api/routers/detection_router.py
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException, Response, Form
from fastapi.concurrency import run_in_threadpool
import io
import numpy as np
from datetime import date

from utils.image_model_loader import ImageModelLoader
from utils.dependencies import get_image_model_assets
from schemas.schemas import ImagePredictionResponse # O schema de resposta não muda
from services.image_processing import preprocess_image, get_visual_analysis
from configuration.app_config import IMG_WIDTH, IMG_HEIGHT
from configuration.logging_config import logger

from sqlalchemy.orm import Session
from utils.database import get_db
from entities.user import User
from entities.patient import Patient
from entities.image_analysis import ImageAnalysis
from services.security import get_current_user

router = APIRouter()

@router.post(
    "/detection/image", 
    response_model=ImagePredictionResponse, 
    tags=["Image Detection"]
)
async def predict_from_image_and_save(
    file: UploadFile = File(..., description="Arquivo de imagem para análise."),
    full_name: str = Form(..., description="Nome completo do paciente."),
    date_of_birth: date = Form(..., description="Data de nascimento (AAAA-MM-DD)."),
    medical_record_number: str = Form(..., description="Número do prontuário (MRN)."),
    cpf: str = Form(..., description="CPF do paciente."),
    db: Session = Depends(get_db),
    assets: ImageModelLoader = Depends(get_image_model_assets),
    current_user: User = Depends(get_current_user)
) -> ImagePredictionResponse:
    """
    Recebe uma imagem E os dados do paciente, realiza a detecção de AVC,
    e salva o resultado no histórico do paciente.
    """
    logger.info(f"Nova requisição de detecção para o paciente MRN: '{medical_record_number}'")
    if not assets or not assets.model:
        raise HTTPException(status_code=503, detail="Modelo de imagem não está disponível.")
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="O arquivo enviado não é uma imagem válida.")

    try:
        # ETAPA 1: Gerenciar o Paciente (mesma lógica da predição clínica)
        patient = db.query(Patient).filter(Patient.medical_record_number == medical_record_number).first()
        if not patient:
            patient = Patient(
                full_name=full_name,
                date_of_birth=date_of_birth,
                medical_record_number=medical_record_number,
                cpf=cpf,
                created_by_user_id=current_user.id
            )
            db.add(patient)
            db.commit()
            db.refresh(patient)

        # ETAPA 2: Processar e Analisar a Imagem
        image_bytes = await file.read()
        processed_image = preprocess_image(image_bytes, IMG_WIDTH, IMG_HEIGHT)
        prediction = await run_in_threadpool(assets.model.predict, processed_image)
        
        prediction_array = prediction[0]
        predicted_index = np.argmax(prediction_array)
        confidence = float(prediction_array[predicted_index])
        predicted_class = assets.class_names[predicted_index]
        has_stroke = predicted_class != "Normal"
        stroke_type = predicted_class if has_stroke else "N/A"
        all_probabilities = {assets.class_names[i]: float(prediction_array[i]) for i in range(len(prediction_array))}

        # ETAPA 3: Salvar o Histórico da Análise de Imagem
        image_identifier = f"user_{current_user.id}/patient_{patient.id}/{file.filename}"

        new_analysis = ImageAnalysis(
            user_id=current_user.id,
            patient_id=patient.id,
            image_identifier=image_identifier,
            predicted_class=predicted_class,
            confidence=confidence,
            has_stroke=has_stroke,
            stroke_type=stroke_type,
            all_probabilities=all_probabilities
        )
        db.add(new_analysis)
        db.commit()

        # ETAPA 4: Retornar a Resposta
        response_data = {
            "predicted_class": predicted_class,
            "confidence": confidence,
            "all_probabilities": all_probabilities,
            "has_stroke": has_stroke,
            "stroke_type": stroke_type,
        }
        return ImagePredictionResponse(**response_data)
        
    except Exception as e:
        db.rollback()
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

    