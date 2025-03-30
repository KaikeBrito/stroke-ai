from fastapi import APIRouter, status, Body, HTTPException
from api.models.stroke_model import StrokeModel
from api.schemas.stroke_schema import PatientData, PredictionResult


class StrokeController:
    @staticmethod
    def router():
        router = APIRouter(prefix="/api/v1", tags=["Stroke Prediction"])
        model = StrokeModel()

        @router.post(
            "/predict-stroke",
            response_model=PredictionResult,
            status_code=status.HTTP_200_OK,
            summary="Predict stroke risk",
        )
        async def predict_stroke(data: PatientData = Body(...)):
            try:
                return model.predict(data)
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

        return router
